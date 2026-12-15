#!/usr/bin/env python3
"""Prior-art gate for the Iota lab.

Runs on an ordinary laptop with no paid services. The expensive work (indexing
the literature) has been done by OpenAlex, Semantic Scholar and arXiv; this
script only asks them questions, caches every answer, and ranks what comes back
against our own claims locally.

Subcommands
  sweep     run the declared queries and resolve seed papers   (network)
  snowball  one hop backward and forward from every seed paper   (network)
  report    rank the cached pool against every target, write reports (offline)
  check     gate: fail if a gated target has untriaged top candidates (offline)
  triage    record a verdict for one candidate                  (offline)
  status    what is cached, which keys are set                  (offline)

Typical use
  python3 scripts/prior_art.py sweep && python3 scripts/prior_art.py snowball
  python3 scripts/prior_art.py report
  python3 scripts/prior_art.py triage SHADOW doi:10.1016/... differs "they track particles; we track the background"
  python3 scripts/prior_art.py check            # exit 1 until the top candidates carry verdicts

Environment
  OPENALEX_API_KEY   free key from openalex.org/settings/api (strongly advised)
  S2_API_KEY         free key from semanticscholar.org/product/api (optional)
  PRIOR_ART_MAILTO   your e-mail, sent in the User-Agent as the APIs ask
  PRIOR_ART_CACHE    cache directory (default prior_art/cache)

Dependencies: Python 3.9+, numpy, pyyaml (already in requirements.txt).
Optional: sentence-transformers, for embedding ranking (--backend st).
Without it, ranking falls back to TF-IDF, which needs nothing else.

Searches must use ordinary field terminology (docs/literature/README.md); the
queries live in prior_art/targets.yaml, never in this file.
"""

from __future__ import annotations

import argparse
import csv
import datetime as _dt
import glob
import hashlib
import json
import math
import os
import re
import sqlite3
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from difflib import SequenceMatcher

try:
    import yaml
except ImportError:  # pragma: no cover
    sys.exit("prior_art: pyyaml is required (pip install pyyaml)")
try:
    import numpy as np
except ImportError:  # pragma: no cover
    sys.exit("prior_art: numpy is required (pip install numpy)")

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
PA_DIR = os.path.join(ROOT, "prior_art")
TARGETS_FILE = os.path.join(PA_DIR, "targets.yaml")
TRIAGE_FILE = os.path.join(PA_DIR, "triage.yaml")
REPORT_DIR = os.path.join(PA_DIR, "reports")
RECORD_DIR = os.path.join(PA_DIR, "records")
CLAIMS_FILE = os.path.join(ROOT, "evidence", "claims.yaml")

VERDICTS = ("same", "generalizes", "special_case", "differs", "background", "irrelevant")
VERDICT_HELP = {
    "same": "they already have this result; we cite it and do not claim it",
    "generalizes": "their result contains ours as a case; we cite and narrow our claim",
    "special_case": "ours contains theirs; we cite it as the known case",
    "differs": "close, but a stated difference keeps our claim (note says what)",
    "background": "relevant method or context, not a competing result",
    "irrelevant": "matched words, not the idea",
}

STOP = set(
    """a an and are as at be by for from has have in into is it its of on or that the their this to was were
    which with without we our not no can do does how what when where whether than then there these those under
    via between within over per each every one two only also more most such""".split()
)


# --------------------------------------------------------------------------- utils

def now_iso() -> str:
    return _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat()


def today() -> str:
    return _dt.date.today().isoformat()


def norm_title(t: str | None) -> str:
    t = (t or "").lower()
    t = re.sub(r"[{}\\$]", "", t)
    t = re.sub(r"[^a-z0-9]+", " ", t)
    return " ".join(t.split())


def norm_doi(d: str | None) -> str | None:
    if not d:
        return None
    d = d.strip().lower()
    d = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:)", "", d)
    if d.startswith("10.48550/arxiv."):
        return None  # arXiv DOIs are handled as arXiv ids
    return d or None


def norm_arxiv(a: str | None) -> str | None:
    if not a:
        return None
    a = a.strip()
    a = re.sub(r"^(https?://arxiv\.org/(abs|pdf)/|arxiv:)", "", a, flags=re.I)
    a = re.sub(r"(\.pdf)$", "", a)
    a = re.sub(r"v\d+$", "", a)
    return a.lower() or None


def arxiv_from_doi(d: str | None) -> str | None:
    if d and d.lower().startswith("10.48550/arxiv."):
        return norm_arxiv(d[len("10.48550/arxiv."):])
    return None


def short_oa(oid: str | None) -> str | None:
    if not oid:
        return None
    return oid.rstrip("/").split("/")[-1].upper()


def title_similarity(a: str, b: str) -> float:
    return SequenceMatcher(None, norm_title(a), norm_title(b)).ratio()


def log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)


# --------------------------------------------------------------------------- store

class Store:
    """SQLite cache: raw HTTP answers, papers, which query found what, embeddings."""

    def __init__(self, path: str):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.db = sqlite3.connect(path)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.executescript(
            """
            CREATE TABLE IF NOT EXISTS http (key TEXT PRIMARY KEY, url TEXT, status INTEGER,
                body TEXT, fetched TEXT);
            CREATE TABLE IF NOT EXISTS papers (key TEXT PRIMARY KEY, doi TEXT, arxiv TEXT, openalex TEXT,
                s2 TEXT, title TEXT, ntitle TEXT, abstract TEXT, year INTEGER, authors TEXT, venue TEXT,
                cited_by INTEGER, url TEXT, refs TEXT, updated TEXT);
            CREATE INDEX IF NOT EXISTS papers_doi ON papers(doi);
            CREATE INDEX IF NOT EXISTS papers_arxiv ON papers(arxiv);
            CREATE INDEX IF NOT EXISTS papers_oa ON papers(openalex);
            CREATE INDEX IF NOT EXISTS papers_nt ON papers(ntitle);
            CREATE TABLE IF NOT EXISTS hits (target TEXT, paper TEXT, source TEXT, how TEXT, query TEXT,
                rank INTEGER, found TEXT, PRIMARY KEY (target, paper, source, how, query));
            CREATE TABLE IF NOT EXISTS seeds (target TEXT, spec TEXT, paper TEXT, status TEXT,
                PRIMARY KEY (target, spec));
            CREATE TABLE IF NOT EXISTS emb (model TEXT, key TEXT, h TEXT, vec BLOB, PRIMARY KEY (model, key));
            """
        )
        self.db.commit()

    # -- http cache
    def http_get(self, key):
        r = self.db.execute("SELECT status, body FROM http WHERE key=?", (key,)).fetchone()
        return r

    def http_put(self, key, url, status, body):
        self.db.execute("INSERT OR REPLACE INTO http VALUES (?,?,?,?,?)", (key, url, status, body, now_iso()))
        self.db.commit()

    # -- papers
    def find(self, p: dict) -> str | None:
        for col in ("doi", "arxiv", "openalex", "s2"):
            v = p.get(col)
            if v:
                r = self.db.execute(f"SELECT key FROM papers WHERE {col}=?", (v,)).fetchone()
                if r:
                    return r[0]
        nt = norm_title(p.get("title"))
        if len(nt) > 25:
            r = self.db.execute("SELECT key, year FROM papers WHERE ntitle=?", (nt,)).fetchall()
            for key, year in r:
                if not p.get("year") or not year or abs(int(year) - int(p["year"])) <= 1:
                    return key
        return None

    def upsert(self, p: dict) -> str:
        p = dict(p)
        if not p.get("arxiv"):
            p["arxiv"] = arxiv_from_doi(p.get("doi"))
        p["doi"] = norm_doi(p.get("doi"))
        p["ntitle"] = norm_title(p.get("title"))
        key = self.find(p)
        if key is None:
            key = paper_key(p)
            cols = ["doi", "arxiv", "openalex", "s2", "title", "ntitle", "abstract", "year", "authors", "venue",
                    "cited_by", "url", "refs"]
            self.db.execute(
                f"INSERT OR IGNORE INTO papers (key,{','.join(cols)},updated) VALUES (?,{','.join('?' * len(cols))},?)",
                [key] + [_dbval(p.get(c)) for c in cols] + [now_iso()],
            )
        else:
            row = self.paper(key)
            merged = {}
            for c in ("doi", "arxiv", "openalex", "s2", "title", "year", "venue", "url"):
                if not row.get(c) and p.get(c):
                    merged[c] = p[c]
            if p.get("abstract") and len(p["abstract"]) > len(row.get("abstract") or ""):
                merged["abstract"] = p["abstract"]
            if p.get("authors") and not row.get("authors"):
                merged["authors"] = p["authors"]
            if p.get("cited_by") is not None and (row.get("cited_by") or 0) < p["cited_by"]:
                merged["cited_by"] = p["cited_by"]
            if p.get("refs") and not row.get("refs"):
                merged["refs"] = p["refs"]
            if merged.get("title"):
                merged["ntitle"] = norm_title(merged["title"])
            if merged:
                sets = ",".join(f"{c}=?" for c in merged)
                self.db.execute(f"UPDATE papers SET {sets}, updated=? WHERE key=?",
                                [_dbval(v) for v in merged.values()] + [now_iso(), key])
        self.db.commit()
        return key

    def paper(self, key: str) -> dict:
        cur = self.db.execute("SELECT * FROM papers WHERE key=?", (key,))
        r = cur.fetchone()
        if not r:
            return {}
        d = dict(zip([c[0] for c in cur.description], r))
        if d.get("authors"):
            try:
                d["authors"] = json.loads(d["authors"])
            except ValueError:
                d["authors"] = [d["authors"]]
        if d.get("refs"):
            try:
                d["refs"] = json.loads(d["refs"])
            except ValueError:
                d["refs"] = []
        return d

    def all_papers(self) -> list[dict]:
        keys = [r[0] for r in self.db.execute("SELECT key FROM papers")]
        return [self.paper(k) for k in keys]

    def hit(self, target, paper, source, how, query, rank):
        self.db.execute("INSERT OR IGNORE INTO hits VALUES (?,?,?,?,?,?,?)",
                        (target, paper, source, how, query, rank, now_iso()))

    def hits_for(self, target=None):
        q = "SELECT target, paper, source, how, query, rank FROM hits"
        args = ()
        if target:
            q += " WHERE target=?"
            args = (target,)
        return self.db.execute(q, args).fetchall()

    def seed(self, target, spec, paper, status):
        self.db.execute("INSERT OR REPLACE INTO seeds VALUES (?,?,?,?)", (target, spec, paper, status))
        self.db.commit()

    def seeds(self, target=None):
        q = "SELECT target, spec, paper, status FROM seeds"
        if target:
            return self.db.execute(q + " WHERE target=?", (target,)).fetchall()
        return self.db.execute(q).fetchall()


def _dbval(v):
    if isinstance(v, (list, dict)):
        return json.dumps(v)
    return v


def paper_key(p: dict) -> str:
    if p.get("doi"):
        return "doi:" + p["doi"]
    if p.get("arxiv"):
        return "arxiv:" + p["arxiv"]
    if p.get("openalex"):
        return "openalex:" + p["openalex"]
    if p.get("s2"):
        return "s2:" + p["s2"]
    return "title:" + hashlib.sha1(norm_title(p.get("title")).encode()).hexdigest()[:12]


# --------------------------------------------------------------------------- http

class Http:
    """GET with an on-disk cache, polite pacing, and retries. Keys never enter the cache key."""

    PACE = {"api.openalex.org": 0.12, "api.semanticscholar.org": 1.1, "export.arxiv.org": 3.1}

    def __init__(self, store: Store, offline=False, refresh=False):
        self.store = store
        self.offline = offline
        self.refresh = refresh
        self.last = {}
        mail = os.environ.get("PRIOR_ART_MAILTO", "")
        self.ua = "iota-prior-art/1.0" + (f" (mailto:{mail})" if mail else "")
        self.calls = Counter()
        self.cache_hits = 0
        self.failures = Counter()

    def get(self, url: str, headers=None, secret_params=None, ttl_days=None):
        """Return (status, text). secret_params are appended to the URL but not to the cache key."""
        key = url
        cached = self.store.http_get(key)
        if cached and not self.refresh and cached[0] == 200:
            self.cache_hits += 1
            return cached
        if self.offline:
            return (0, None)
        full = url
        if secret_params:
            sep = "&" if "?" in url else "?"
            full = url + sep + urllib.parse.urlencode(secret_params)
        host = urllib.parse.urlparse(url).netloc
        for attempt in range(5):
            gap = self.PACE.get(host, 0.5) - (time.time() - self.last.get(host, 0))
            if gap > 0:
                time.sleep(gap)
            self.last[host] = time.time()
            req = urllib.request.Request(full, headers={"User-Agent": self.ua, **(headers or {})})
            try:
                with urllib.request.urlopen(req, timeout=60) as r:
                    body = r.read().decode("utf-8", "replace")
                    self.calls[host] += 1
                    self.store.http_put(key, url, 200, body)
                    return (200, body)
            except urllib.error.HTTPError as e:
                code = e.code
                if code in (429, 500, 502, 503, 504):
                    wait = min(60, 2 ** attempt * (5 if code == 429 else 2))
                    log(f"  {host}: HTTP {code}, waiting {wait}s")
                    time.sleep(wait)
                    continue
                self.failures[host] += 1
                body = e.read().decode("utf-8", "replace")[:500] if hasattr(e, "read") else ""
                log(f"  {host}: HTTP {code} {body[:160]}")
                return (code, None)
            except (urllib.error.URLError, TimeoutError, OSError) as e:
                wait = 2 ** attempt * 2
                log(f"  {host}: {e}; retry in {wait}s")
                time.sleep(wait)
        self.failures[host] += 1
        return (-1, None)


# --------------------------------------------------------------------------- sources

OA_SELECT = ("id,doi,title,display_name,publication_year,cited_by_count,authorships,abstract_inverted_index,"
             "primary_location,ids,referenced_works")


def oa_abstract(inv: dict | None) -> str | None:
    if not inv:
        return None
    pos = []
    for word, idxs in inv.items():
        for i in idxs:
            pos.append((i, word))
    pos.sort()
    return " ".join(w for _, w in pos) or None


def oa_parse(w: dict) -> dict:
    ids = w.get("ids") or {}
    loc = w.get("primary_location") or {}
    src = loc.get("source") or {}
    raw_doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", str(w.get("doi") or ids.get("doi") or "").lower())
    doi = norm_doi(raw_doi)  # None for arXiv DOIs
    arx = arxiv_from_doi(raw_doi)
    if not arx:
        for cand in (ids.get("arxiv"), loc.get("landing_page_url"), loc.get("pdf_url")):
            m = re.search(r"arxiv\.org/(?:abs|pdf)/([^\s?#]+)", str(cand or ""))
            if m:
                arx = norm_arxiv(m.group(1))
                break
    return {
        "openalex": short_oa(w.get("id")),
        "doi": doi,
        "arxiv": arx,
        "title": w.get("title") or w.get("display_name"),
        "abstract": oa_abstract(w.get("abstract_inverted_index")),
        "year": w.get("publication_year"),
        "authors": [((a.get("author") or {}).get("display_name")) for a in (w.get("authorships") or [])
                    if (a.get("author") or {}).get("display_name")],
        "venue": src.get("display_name"),
        "cited_by": w.get("cited_by_count"),
        "url": loc.get("landing_page_url") or (("https://doi.org/" + doi) if doi else w.get("id")),
        "refs": [short_oa(r) for r in (w.get("referenced_works") or [])],
    }


class OpenAlex:
    name = "openalex"
    BASE = "https://api.openalex.org"

    def __init__(self, http: Http):
        self.http = http
        self.key = os.environ.get("OPENALEX_API_KEY")

    def _get(self, path, params):
        url = f"{self.BASE}{path}?{urllib.parse.urlencode(params)}"
        sec = {"api_key": self.key} if self.key else None
        status, body = self.http.get(url, secret_params=sec)
        if status != 200 or not body:
            return None
        try:
            return json.loads(body)
        except ValueError:
            return None

    def search(self, query, n=50):
        d = self._get("/works", {"search": query, "per_page": min(n, 100), "select": OA_SELECT})
        return [oa_parse(w) for w in (d or {}).get("results", [])]

    def by_ids(self, oa_ids):
        out = []
        ids = [i for i in oa_ids if i]
        for i in range(0, len(ids), 50):
            chunk = ids[i:i + 50]
            d = self._get("/works", {"filter": "openalex:" + "|".join(chunk), "per_page": 50, "select": OA_SELECT})
            out += [oa_parse(w) for w in (d or {}).get("results", [])]
        return out

    def by_doi(self, doi):
        d = self._get("/works", {"filter": f"doi:{doi}", "per_page": 1, "select": OA_SELECT})
        res = (d or {}).get("results", [])
        return oa_parse(res[0]) if res else None

    def by_title(self, title):
        d = self._get("/works", {"filter": f"title.search:{title}", "per_page": 10, "select": OA_SELECT})
        cands = [oa_parse(w) for w in (d or {}).get("results", [])]
        if not cands:
            return None, 0.0
        best = max(cands, key=lambda c: (title_similarity(title, c.get("title") or ""), c.get("cited_by") or 0))
        return best, title_similarity(title, best.get("title") or "")

    def citing(self, oa_id, n=100):
        d = self._get("/works", {"filter": f"cites:{oa_id}", "per_page": min(n, 100),
                                 "sort": "cited_by_count:desc", "select": OA_SELECT})
        return [oa_parse(w) for w in (d or {}).get("results", [])]


S2_FIELDS = "title,abstract,year,externalIds,authors,venue,citationCount,url"


def s2_parse(p: dict) -> dict:
    ext = p.get("externalIds") or {}
    return {
        "s2": p.get("paperId"),
        "doi": norm_doi(ext.get("DOI")),
        "arxiv": norm_arxiv(ext.get("ArXiv")),
        "title": p.get("title"),
        "abstract": p.get("abstract"),
        "year": p.get("year"),
        "authors": [a.get("name") for a in (p.get("authors") or []) if a.get("name")],
        "venue": p.get("venue") or None,
        "cited_by": p.get("citationCount"),
        "url": p.get("url"),
    }


class SemanticScholar:
    name = "s2"
    BASE = "https://api.semanticscholar.org/graph/v1"

    def __init__(self, http: Http):
        self.http = http
        self.key = os.environ.get("S2_API_KEY")
        self.dead = False

    def _get(self, path, params):
        if self.dead:
            return None
        url = f"{self.BASE}{path}?{urllib.parse.urlencode(params)}"
        hdr = {"x-api-key": self.key} if self.key else None
        status, body = self.http.get(url, headers=hdr)
        if status in (401, 403):
            log("  s2: key refused; skipping Semantic Scholar for this run")
            self.dead = True
        if status != 200 or not body:
            return None
        try:
            return json.loads(body)
        except ValueError:
            return None

    def search(self, query, n=50):
        d = self._get("/paper/search", {"query": query, "limit": min(n, 100), "fields": S2_FIELDS})
        return [s2_parse(p) for p in (d or {}).get("data", []) or []]

    def neighbours(self, paper: dict, n=100):
        pid = paper.get("s2") or (f"DOI:{paper['doi']}" if paper.get("doi") else
                                  (f"ARXIV:{paper['arxiv']}" if paper.get("arxiv") else None))
        if not pid:
            return [], []
        f = "title,abstract,year,externalIds,authors,venue,citationCount,url"
        refs = self._get(f"/paper/{pid}/references", {"fields": f, "limit": min(n, 1000)})
        cits = self._get(f"/paper/{pid}/citations", {"fields": f, "limit": min(n, 1000)})
        r = [s2_parse(x.get("citedPaper") or {}) for x in (refs or {}).get("data", []) or []]
        c = [s2_parse(x.get("citingPaper") or {}) for x in (cits or {}).get("data", []) or []]
        return [x for x in r if x.get("title")], [x for x in c if x.get("title")]


ATOM = "{http://www.w3.org/2005/Atom}"


def arxiv_parse(xml_text: str) -> list[dict]:
    out = []
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return out
    for e in root.findall(f"{ATOM}entry"):
        aid = (e.findtext(f"{ATOM}id") or "").strip()
        title = " ".join((e.findtext(f"{ATOM}title") or "").split())
        if not title or "arxiv.org/api/errors" in aid:
            continue
        pub = (e.findtext(f"{ATOM}published") or "")[:4]
        doi = None
        for child in e:
            if child.tag.endswith("doi"):
                doi = child.text
        out.append({
            "arxiv": norm_arxiv(aid),
            "doi": norm_doi(doi),
            "title": title,
            "abstract": " ".join((e.findtext(f"{ATOM}summary") or "").split()) or None,
            "year": int(pub) if pub.isdigit() else None,
            "authors": [" ".join((a.findtext(f"{ATOM}name") or "").split()) for a in e.findall(f"{ATOM}author")],
            "venue": "arXiv",
            "url": aid,
        })
    return out


class Arxiv:
    name = "arxiv"
    BASE = "http://export.arxiv.org/api/query"

    def __init__(self, http: Http):
        self.http = http

    @staticmethod
    def build_query(q: str) -> str:
        phrases = re.findall(r'"([^"]+)"', q)
        rest = re.sub(r'"[^"]+"', " ", q)
        terms = [t for t in re.findall(r"[A-Za-z0-9\-]+", rest) if t.lower() not in STOP and len(t) > 1]
        parts = [f'all:"{p}"' for p in phrases] + [f"all:{t}" for t in terms]
        return " AND ".join(parts) if parts else f"all:{q}"

    def search(self, query, n=50):
        params = {"search_query": self.build_query(query), "start": 0, "max_results": min(n, 100),
                  "sortBy": "relevance"}
        status, body = self.http.get(f"{self.BASE}?{urllib.parse.urlencode(params)}")
        if status != 200 or not body:
            return []
        return arxiv_parse(body)


# --------------------------------------------------------------------------- known set

BIB_ENTRY = re.compile(r"@\w+\s*\{\s*([^,]+),(.*?)\n\}", re.S)
BIB_FIELD = re.compile(r"(\w+)\s*=\s*(\{(?:[^{}]|\{[^{}]*\})*\}|\"[^\"]*\")", re.S)
DOI_RX = re.compile(r"\b(10\.\d{4,9}/[^\s\"<>`)\]]+)", re.I)
ARX_RX = re.compile(r"arxiv(?:\.org/(?:abs|pdf)/|:\s*)([0-9]{4}\.[0-9]{4,5}|[a-z\-]+(?:\.[A-Z]{2})?/[0-9]{7})", re.I)


class Known:
    """What the lab has already cited (bib files) or already screened (search records)."""

    def __init__(self):
        self.cited = {}     # id -> where
        self.screened = {}  # id -> where
        self.cited_titles = {}
        self.screened_titles = {}

    def _add(self, kind, ids, title, where):
        bag = self.cited if kind == "cited" else self.screened
        tbag = self.cited_titles if kind == "cited" else self.screened_titles
        for i in ids:
            if i:
                bag.setdefault(i, where)
        nt = norm_title(title)
        if len(nt) > 25:
            tbag.setdefault(nt, where)

    def load(self, root: str, extra_globs=()):
        skip = ("/.venv/", "/tmp/", "/build/", "/prior_art/cache/")
        for path in glob.glob(os.path.join(root, "**", "*.bib"), recursive=True):
            if any(s in path for s in skip):
                continue
            rel = os.path.relpath(path, root)
            text = open(path, encoding="utf-8", errors="replace").read()
            for m in BIB_ENTRY.finditer(text + "\n"):
                fields = {k.lower(): v[1:-1] for k, v in BIB_FIELD.findall(m.group(2))}
                d = (fields.get("doi") or "").lower()
                ids = [_id_doi(d), _id_arx(fields.get("eprint"))]
                if "10.48550/arxiv." in d:
                    ids.append(_id_arx(d.split("10.48550/arxiv.")[-1]))
                for m2 in ARX_RX.finditer(fields.get("url", "") + " " + fields.get("note", "")):
                    ids.append(_id_arx(m2.group(1)))
                self._add("cited", ids, fields.get("title"), f"{rel}:{m.group(1).strip()}")
        lit = [os.path.join(root, "docs", "literature", "*.md"),
               os.path.join(root, "specs", "**", "literature_basis.md"),
               os.path.join(root, "specs", "**", "VERIFICATION_LOG.md")] + list(extra_globs)
        for pat in lit:
            for path in glob.glob(pat, recursive=True):
                rel = os.path.relpath(path, root)
                text = open(path, encoding="utf-8", errors="replace").read()
                ids = [_id_doi(d.rstrip(".,;")) for d in DOI_RX.findall(text)]
                ids += [_id_arx(a) for a in ARX_RX.findall(text)]
                for i in ids:
                    if i:
                        self.screened.setdefault(i, rel)
        for path in glob.glob(os.path.join(root, "docs", "literature", "*.csv")):
            rel = os.path.relpath(path, root)
            with open(path, encoding="utf-8", errors="replace", newline="") as f:
                for row in csv.DictReader(f):
                    row = {(k or "").lower(): (v or "") for k, v in row.items()}
                    ids = [_id_doi(row.get("doi")), _id_oa(row.get("openalex_id"))]
                    self._add("screened", ids, row.get("title"), rel)
        return self

    def status(self, p: dict):
        ids = [_id_doi(p.get("doi")), _id_arx(p.get("arxiv")), _id_oa(p.get("openalex"))]
        for i in ids:
            if i and i in self.cited:
                return "cited", self.cited[i]
        nt = norm_title(p.get("title"))
        if nt in self.cited_titles:
            return "cited", self.cited_titles[nt]
        for i in ids:
            if i and i in self.screened:
                return "screened", self.screened[i]
        if nt in self.screened_titles:
            return "screened", self.screened_titles[nt]
        return None, None


def _id_doi(d):
    d = norm_doi(d)
    return ("doi:" + d) if d else None


def _id_arx(a):
    a = norm_arxiv(a)
    return ("arxiv:" + a) if a else None


def _id_oa(o):
    o = short_oa(o)
    return ("openalex:" + o) if o else None


# --------------------------------------------------------------------------- targets

def load_targets(path=None, claims_path=None) -> tuple[list[dict], dict]:
    path = path or TARGETS_FILE
    claims_path = claims_path or CLAIMS_FILE
    with open(path, encoding="utf-8") as f:
        cfg = yaml.safe_load(f) or {}
    settings = cfg.get("settings") or {}
    glossary = cfg.get("glossary") or {}
    targets = []
    seen = set()
    for t in cfg.get("targets") or []:
        t = dict(t)
        t.setdefault("gate", True)
        t.setdefault("queries", [])
        t.setdefault("seeds", [])
        t["origin"] = "targets.yaml"
        targets.append(t)
        seen.add(t["id"])
    ccfg = cfg.get("claims") or {}
    if ccfg.get("include", True) and os.path.exists(claims_path):
        claims = (yaml.safe_load(open(claims_path, encoding="utf-8")) or {}).get("claims") or []
        overrides = ccfg.get("overrides") or {}
        gate_rx = re.compile(ccfg.get("gate_status_pattern", r"^supported"), re.I)
        for c in claims:
            if c["id"] in seen:
                continue
            ov = overrides.get(c["id"]) or {}
            auto = []
            if not ov.get("queries"):
                auto = [q for q in [glossary_rewrite(c.get("title", ""), glossary)] if q]
            targets.append({
                "id": c["id"],
                "title": c.get("title", ""),
                "statement": " ".join(str(x) for x in [c.get("title", ""), c.get("statement", "")]),
                "queries": ov.get("queries") or auto,
                "auto_queries": not ov.get("queries"),
                "seeds": ov.get("seeds") or [],
                "gate": ov.get("gate", bool(gate_rx.search(str(c.get("status", ""))))),
                "status": c.get("status"),
                "origin": "evidence/claims.yaml",
            })
    return targets, settings


def glossary_rewrite(text: str, glossary: dict) -> str:
    """Replace project-local words with ordinary field terms; drop the rest of the jargon."""
    out = text
    for term, field in sorted(glossary.items(), key=lambda kv: -len(kv[0])):
        out = re.sub(rf"\b{re.escape(term)}\b", str(field), out, flags=re.I)
    words = [w for w in re.findall(r"[A-Za-z][A-Za-z\-]+", out) if w.lower() not in STOP]
    return " ".join(words[:10])


def parse_seed(spec) -> tuple[str, str]:
    if isinstance(spec, dict):
        for k in ("doi", "arxiv", "openalex", "title"):
            if spec.get(k):
                return k, str(spec[k])
    s = str(spec).strip()
    m = re.match(r"^(doi|arxiv|openalex|title)\s*:\s*(.+)$", s, re.I)
    if m:
        return m.group(1).lower(), m.group(2).strip()
    if s.lower().startswith("10."):
        return "doi", s
    if re.match(r"^\d{4}\.\d{4,5}(v\d+)?$", s):
        return "arxiv", s
    return "title", s


# --------------------------------------------------------------------------- commands

class Ctx:
    def __init__(self, args):
        cache = os.environ.get("PRIOR_ART_CACHE") or os.path.join(PA_DIR, "cache")
        self.store = Store(os.path.join(cache, "prior_art.sqlite"))
        self.http = Http(self.store, offline=getattr(args, "offline", False), refresh=getattr(args, "refresh", False))
        self.targets, self.settings = load_targets()
        only = getattr(args, "target", None)
        if only:
            wanted = set(only)
            self.targets = [t for t in self.targets if t["id"] in wanted]
            missing = wanted - {t["id"] for t in self.targets}
            if missing:
                sys.exit(f"prior_art: unknown target(s): {', '.join(sorted(missing))}")
        srcs = getattr(args, "sources", None) or self.settings.get("sources") or ["openalex", "s2", "arxiv"]
        self.sources = []
        for s in srcs:
            if s == "openalex":
                self.sources.append(OpenAlex(self.http))
            elif s == "s2":
                self.sources.append(SemanticScholar(self.http))
            elif s == "arxiv":
                self.sources.append(Arxiv(self.http))
        self.oa = OpenAlex(self.http)
        self.s2 = SemanticScholar(self.http)


def resolve_seed(ctx: Ctx, kind: str, value: str):
    oa = ctx.oa
    if kind == "doi":
        p = oa.by_doi(norm_doi(value))
        return (p, "resolved") if p else ({"doi": norm_doi(value), "title": None}, "unresolved")
    if kind == "openalex":
        r = oa.by_ids([short_oa(value)])
        return (r[0], "resolved") if r else (None, "unresolved")
    if kind == "arxiv":
        a = norm_arxiv(value)
        p = oa.by_doi("10.48550/arxiv." + a)
        if p:
            p["arxiv"] = a
            return p, "resolved"
        status, body = ctx.http.get(f"{Arxiv.BASE}?{urllib.parse.urlencode({'id_list': a})}")
        got = arxiv_parse(body) if body else []
        return (got[0], "resolved") if got else ({"arxiv": a, "title": None}, "unresolved")
    best, sim = oa.by_title(value)
    if best and sim >= 0.9:
        return best, "resolved"
    if best and sim >= 0.75:
        return best, f"uncertain title match ({sim:.2f}): check"
    return None, "unresolved"


def cmd_sweep(args):
    ctx = Ctx(args)
    if not os.environ.get("OPENALEX_API_KEY") and not args.offline:
        log("note: OPENALEX_API_KEY is not set; OpenAlex's keyless allowance is tiny. "
            "A free key: openalex.org/settings/api")
    n = args.n or ctx.settings.get("results_per_query", 50)
    for t in ctx.targets:
        if not t.get("queries") and not t.get("seeds"):
            continue
        log(f"[{t['id']}] {len(t['queries'])} queries, {len(t['seeds'])} seeds")
        for q in t["queries"]:
            for src in ctx.sources:
                try:
                    res = src.search(q, n)
                except Exception as e:  # a broken source must not stop the sweep
                    log(f"  {src.name}: {e}")
                    res = []
                for rank, p in enumerate(res):
                    if not p.get("title"):
                        continue
                    k = ctx.store.upsert(p)
                    ctx.store.hit(t["id"], k, src.name, "query", q, rank)
                ctx.store.db.commit()
        for spec in t.get("seeds") or []:
            kind, val = parse_seed(spec)
            p, status = resolve_seed(ctx, kind, val)
            if p and (p.get("title") or p.get("doi") or p.get("arxiv")):
                k = ctx.store.upsert(p)
                ctx.store.hit(t["id"], k, "seed", "seed", f"{kind}:{val}", 0)
                ctx.store.seed(t["id"], f"{kind}:{val}", k, status)
            else:
                ctx.store.seed(t["id"], f"{kind}:{val}", None, status)
            if status != "resolved":
                log(f"  seed {kind}:{val[:70]} -> {status}")
        ctx.store.db.commit()
    _summary(ctx)


def cmd_snowball(args):
    ctx = Ctx(args)
    n = args.n or ctx.settings.get("snowball_per_direction", 100)
    for t in ctx.targets:
        rows = [r for r in ctx.store.seeds(t["id"]) if r[2]]
        if not rows:
            continue
        log(f"[{t['id']}] snowballing {len(rows)} seeds")
        for _, spec, pkey, _ in rows:
            p = ctx.store.paper(pkey)
            back, fwd = [], []
            if p.get("openalex"):
                if not p.get("refs"):
                    got = ctx.oa.by_ids([p["openalex"]])
                    if got:
                        ctx.store.upsert(got[0])
                        p = ctx.store.paper(pkey)
                back = ctx.oa.by_ids((p.get("refs") or [])[:200])
                fwd = ctx.oa.citing(p["openalex"], n)
            if "s2" in [s.name for s in ctx.sources]:
                r2, c2 = ctx.s2.neighbours(p, n)
                back += r2
                fwd += c2
            for how, lst in (("backward", back), ("forward", fwd)):
                for rank, q in enumerate(lst):
                    if q.get("title"):
                        k = ctx.store.upsert(q)
                        ctx.store.hit(t["id"], k, "snowball", how, spec, rank)
            ctx.store.db.commit()
            log(f"  {spec[:60]}: {len(back)} back, {len(fwd)} forward")
    _summary(ctx)


def _summary(ctx):
    n = ctx.store.db.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
    calls = ", ".join(f"{h} {c}" for h, c in ctx.http.calls.items()) or "none"
    log(f"done: {n} papers cached; network calls: {calls}; cache hits {ctx.http.cache_hits}")
    if ctx.http.failures:
        log("failures: " + ", ".join(f"{h} {c}" for h, c in ctx.http.failures.items()))


# --------------------------------------------------------------------------- ranking

TOKEN = re.compile(r"[a-z][a-z0-9\-]{1,}")


def tokens(text: str) -> list[str]:
    ws = [w for w in TOKEN.findall((text or "").lower()) if w not in STOP]
    return ws + [a + "_" + b for a, b in zip(ws, ws[1:])]


class TfIdf:
    name = "tfidf"

    def fit(self, docs: list[str]):
        self.vocab = {}
        df = Counter()
        toks = [tokens(d) for d in docs]
        for ts in toks:
            df.update(set(ts))
        n = len(docs)
        self.vocab = {w: i for i, (w, c) in enumerate(df.items()) if c >= 1}
        self.idf = np.zeros(len(self.vocab), dtype=np.float32)
        for w, i in self.vocab.items():
            self.idf[i] = math.log((1 + n) / (1 + df[w])) + 1.0
        self.doc_vecs = self._vecs(toks)
        return self

    def _vecs(self, toks):
        m = np.zeros((len(toks), len(self.vocab)), dtype=np.float32)
        for r, ts in enumerate(toks):
            for w, c in Counter(ts).items():
                i = self.vocab.get(w)
                if i is not None:
                    m[r, i] = (1 + math.log(c)) * self.idf[i]
        norms = np.linalg.norm(m, axis=1, keepdims=True)
        norms[norms == 0] = 1
        return m / norms

    def query(self, texts: list[str]):
        return self._vecs([tokens(t) for t in texts])


class SentenceEmb:
    def __init__(self, model_name, store: Store):
        from sentence_transformers import SentenceTransformer  # noqa: optional dependency
        self.name = model_name
        self.model = SentenceTransformer(model_name)
        self.store = store

    def fit(self, docs: list[str], keys: list[str]):
        vecs = [None] * len(docs)
        todo = []
        for i, (k, d) in enumerate(zip(keys, docs)):
            h = hashlib.sha1(d.encode()).hexdigest()[:16]
            r = self.store.db.execute("SELECT h, vec FROM emb WHERE model=? AND key=?", (self.name, k)).fetchone()
            if r and r[0] == h:
                vecs[i] = np.frombuffer(r[1], dtype=np.float32)
            else:
                todo.append((i, k, h, d))
        if todo:
            log(f"embedding {len(todo)} papers with {self.name} ...")
            enc = self.model.encode([d for _, _, _, d in todo], batch_size=32, show_progress_bar=False,
                                    normalize_embeddings=True)
            for (i, k, h, _), v in zip(todo, enc):
                v = np.asarray(v, dtype=np.float32)
                vecs[i] = v
                self.store.db.execute("INSERT OR REPLACE INTO emb VALUES (?,?,?,?)", (self.name, k, h, v.tobytes()))
            self.store.db.commit()
        self.doc_vecs = np.vstack(vecs) if vecs else np.zeros((0, 1), np.float32)
        return self

    def query(self, texts):
        return np.asarray(self.model.encode(texts, normalize_embeddings=True), dtype=np.float32)


def paper_text(p: dict) -> str:
    return f"{p.get('title') or ''}. {p.get('abstract') or ''}"


def target_text(t: dict) -> str:
    return " ".join(str(x) for x in [t.get("title", ""), t.get("statement", ""), t.get("context", "")] if x)


def make_ranker(args, store, papers):
    docs = [paper_text(p) for p in papers]
    backend = getattr(args, "backend", None) or "auto"
    if backend in ("auto", "st"):
        try:
            model = getattr(args, "model", None) or "sentence-transformers/all-MiniLM-L6-v2"
            return SentenceEmb(model, store).fit(docs, [p["key"] for p in papers])
        except ImportError:
            if backend == "st":
                sys.exit("prior_art: --backend st needs: pip install sentence-transformers")
        except Exception as e:  # model download failure etc.
            if backend == "st":
                raise
            log(f"note: embedding backend unavailable ({e}); using TF-IDF")
    return TfIdf().fit(docs)


def load_triage(path=None) -> dict:
    path = path or TRIAGE_FILE
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        d = yaml.safe_load(f) or {}
    return d.get("verdicts") or {}


def triage_lookup(triage: dict, target: str, p: dict):
    """A verdict applies to its target; a verdict under '*' applies to all targets."""
    ids = {p.get("key"), _id_doi(p.get("doi")), _id_arx(p.get("arxiv")), _id_oa(p.get("openalex"))}
    ids.discard(None)
    for scope in (target, "*"):
        for k, v in (triage.get(scope) or {}).items():
            if k in ids:
                return v
    return None


def rank_all(args, ctx):
    papers = [p for p in ctx.store.all_papers() if p.get("title")]
    if not papers:
        sys.exit("prior_art: the cache is empty; run `sweep` first (needs network)")
    known = Known().load(ROOT)
    triage = load_triage()
    ranker = make_ranker(args, ctx.store, papers)
    tvecs = ranker.query([target_text(t) for t in ctx.targets])
    sims = tvecs @ ranker.doc_vecs.T
    found_by = defaultdict(lambda: defaultdict(set))
    for tid, pk, src, how, q, rank in ctx.store.hits_for():
        found_by[pk][tid].add(f"{src}/{how}")
    seed_keys = defaultdict(set)
    for tid, spec, pk, status in ctx.store.seeds():
        if pk:
            seed_keys[tid].add(pk)
    results = {}
    for ti, t in enumerate(ctx.targets):
        rows = []
        for pi, p in enumerate(papers):
            kstat, kwhere = known.status(p)
            rows.append({
                "paper": p, "score": float(sims[ti, pi]), "known": kstat, "known_where": kwhere,
                "verdict": triage_lookup(triage, t["id"], p),
                "found_here": sorted(found_by[p["key"]].get(t["id"], [])),
                "found_elsewhere": sorted(x for x in found_by[p["key"]] if x != t["id"]),
                "is_seed": p["key"] in seed_keys[t["id"]],
            })
        rows.sort(key=lambda r: -r["score"])
        results[t["id"]] = rows
    return results, ranker.name


def needs_triage(r) -> bool:
    return not r["verdict"] and r["known"] != "cited" and not r["is_seed"]


def cmd_report(args):
    ctx = Ctx(args)
    results, backend = rank_all(args, ctx)
    top = args.top or ctx.settings.get("report_top", 25)
    gate_top = ctx.settings.get("gate_top", 10)
    os.makedirs(REPORT_DIR, exist_ok=True)
    os.makedirs(RECORD_DIR, exist_ok=True)
    index = [f"# Prior-art reports ({today()})", "",
             f"Ranking backend: `{backend}`. Pool: {len(next(iter(results.values())))} papers. "
             f"Gate: the top {gate_top} candidates of each gated target that are neither cited, seeds, "
             "nor triaged must get a verdict (`scripts/prior_art.py triage`).", "",
             "| target | gated | open in top %d | best new candidate |" % gate_top, "|---|---|---|---|"]
    for t in ctx.targets:
        rows = results[t["id"]]
        open_ = [r for r in rows[:gate_top] if needs_triage(r)]
        best = next((r for r in rows if needs_triage(r)), None)
        bt = f"{_short(best['paper'])} ({best['score']:.2f})" if best else "-"
        index.append(f"| [{t['id']}]({t['id']}.md) | {'yes' if t.get('gate') else 'no'} | {len(open_)} | {bt} |")
        _write_target_report(ctx, t, rows, top, gate_top, backend)
        _write_search_record(ctx, t, rows)
    open(os.path.join(REPORT_DIR, "INDEX.md"), "w", encoding="utf-8").write("\n".join(index) + "\n")
    log(f"wrote {REPORT_DIR}/INDEX.md and {len(ctx.targets)} target reports; search records in {RECORD_DIR}")


def _short(p):
    a = p.get("authors") or []
    who = (a[0].split()[-1] if a else "?") + (" et al." if len(a) > 2 else (f" & {a[1].split()[-1]}" if len(a) == 2 else ""))
    return f"{who} {p.get('year') or ''}: {(p.get('title') or '')[:90]}"


def _link(p):
    if p.get("doi"):
        return f"https://doi.org/{p['doi']}"
    if p.get("arxiv"):
        return f"https://arxiv.org/abs/{p['arxiv']}"
    return p.get("url") or ""


def _write_target_report(ctx, t, rows, top, gate_top, backend):
    L = [f"# {t['id']}: {t.get('title', '')}", ""]
    L += [f"Source: `{t.get('origin')}`" + (f" · status: {t['status']}" if t.get("status") else ""),
          f"Gated: {'yes' if t.get('gate') else 'no'} · ranking: `{backend}` · generated {today()}", ""]
    L += ["## Statement ranked against", "", "> " + target_text(t).strip().replace("\n", " "), ""]
    if t.get("auto_queries"):
        L += ["**Queries were generated from the claim title through the glossary. Replace them with "
              "ordinary field terms under `claims.overrides` in `prior_art/targets.yaml`.**", ""]
    seeds = ctx.store.seeds(t["id"])
    if seeds:
        L += ["## Seeds", ""]
        for _, spec, pk, status in seeds:
            p = ctx.store.paper(pk) if pk else {}
            L.append(f"- `{spec}` → {status}" + (f": {_short(p)}" if p.get("title") else ""))
        L.append("")
    open_rows = [r for r in rows[:gate_top] if needs_triage(r)]
    L += [f"## Gate: {len(open_rows)} open in the top {gate_top}", ""]
    if open_rows:
        L += ["Paste and edit under `verdicts:` in `prior_art/triage.yaml`, or use "
              "`python3 scripts/prior_art.py triage ...`:", "", "```yaml", f"  {t['id']}:"]
        for r in open_rows:
            L.append(f"    \"{r['paper']['key']}\": {{verdict: TODO, note: \"\"}}  # {_short(r['paper'])[:70]}")
        L += ["```", ""]
    L += ["## Candidates", "",
          "Verdicts: " + "; ".join(f"`{k}` {v}" for k, v in VERDICT_HELP.items()), ""]
    shown = 0
    for i, r in enumerate(rows):
        if shown >= top:
            break
        p = r["paper"]
        if r["verdict"] and (r["verdict"].get("verdict") == "irrelevant"):
            continue
        shown += 1
        tags = []
        if r["is_seed"]:
            tags.append("SEED")
        if r["known"] == "cited":
            tags.append(f"CITED in {r['known_where']}")
        elif r["known"] == "screened":
            tags.append(f"seen in {r['known_where']}")
        if r["verdict"]:
            tags.append(f"VERDICT {r['verdict'].get('verdict')}: {r['verdict'].get('note', '')}")
        elif needs_triage(r):
            tags.append("NEW" if not r["known"] else "untriaged")
        how = ", ".join(r["found_here"]) or "not retrieved for this target"
        if r["found_elsewhere"]:
            how += f"; also retrieved for {', '.join(r['found_elsewhere'][:4])}"
        L.append(f"### {i + 1}. {p.get('title')}  ")
        L.append(f"score {r['score']:.3f} · {', '.join((p.get('authors') or [])[:4])}"
                 f"{' et al.' if len(p.get('authors') or []) > 4 else ''} · {p.get('year') or '?'} · "
                 f"{p.get('venue') or ''} · cited by {p.get('cited_by') if p.get('cited_by') is not None else '?'}  ")
        L.append(f"key `{p['key']}` · {_link(p)}  ")
        L.append(f"**{' · '.join(tags)}** · found by: {how}")
        ab = (p.get("abstract") or "").strip()
        if ab:
            L.append("")
            L.append("> " + (ab[:900] + (" …" if len(ab) > 900 else "")))
        L.append("")
    open(os.path.join(REPORT_DIR, f"{t['id']}.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")


def _write_search_record(ctx, t, rows):
    """Machine part of the search record docs/literature/README.md requires."""
    hits = ctx.store.hits_for(t["id"])
    by_q = defaultdict(lambda: Counter())
    for _, pk, src, how, q, _ in hits:
        by_q[(how, q)][src] += 1
    L = [f"# Search record (automatic part): {t['id']}", "",
         f"- generated: {now_iso()}",
         "- status: fill in (pre-outcome, post-outcome, or update)",
         "- researcher: fill in",
         f"- databases: {', '.join(s.name for s in ctx.sources)} (+ snowball via OpenAlex/Semantic Scholar)",
         "- date and language limits: none applied by the tool", "",
         "## Exact queries and results returned", "", "| kind | query / seed | per source |", "|---|---|---|"]
    for (how, q), c in sorted(by_q.items()):
        L.append(f"| {how} | {q} | {', '.join(f'{k} {v}' for k, v in sorted(c.items()))} |")
    L += ["", "## Closest sources by ranking (for full-text inspection)", ""]
    for r in rows[:15]:
        L.append(f"- {r['score']:.3f} {_short(r['paper'])} — {_link(r['paper'])}"
                 + (f" [{r['known']}]" if r["known"] else ""))
    L += ["", "## To complete by hand", "",
          "- inclusion and exclusion criteria;", "- mapping from project terms to field terms;",
          "- sources excluded after full-text inspection and why;", "- effect on the claim;",
          "- bibliography keys added;", "- unresolved coverage gaps (e.g. TheoremSearch, Loogle, LeanSearch run by hand).",
          ""]
    open(os.path.join(RECORD_DIR, f"{t['id']}_{today()}.md"), "w", encoding="utf-8").write("\n".join(L))


def cmd_check(args):
    ctx = Ctx(args)
    results, backend = rank_all(args, ctx)
    gate_top = args.top or ctx.settings.get("gate_top", 10)
    failed = 0
    unswept = []
    for t in ctx.targets:
        if not t.get("gate"):
            continue
        if not ctx.store.hits_for(t["id"]):
            unswept.append(t["id"])
        open_ = [r for r in results[t["id"]][:gate_top] if needs_triage(r)]
        if open_:
            failed += 1
            print(f"OPEN  {t['id']}: {len(open_)} untriaged in top {gate_top}")
            for r in open_[:3]:
                print(f"        {r['score']:.3f} {r['paper']['key']}  {_short(r['paper'])[:80]}")
        else:
            print(f"ok    {t['id']}")
    if unswept:
        print(f"note: no searches recorded yet for {', '.join(unswept)} (ranked against the shared pool only)")
    print(f"{failed} gated target(s) open (ranking: {backend})")
    return 1 if failed else 0


def cmd_triage(args):
    if args.verdict not in VERDICTS:
        sys.exit(f"prior_art: verdict must be one of {', '.join(VERDICTS)}")
    if args.verdict in ("differs", "generalizes", "special_case", "same") and not args.note:
        sys.exit("prior_art: say why in a note (it becomes part of the record)")
    d = {}
    if os.path.exists(TRIAGE_FILE):
        d = yaml.safe_load(open(TRIAGE_FILE, encoding="utf-8")) or {}
    d.setdefault("verdicts", {})
    d["verdicts"].setdefault(args.target_id, {})
    d["verdicts"][args.target_id][args.key] = {"verdict": args.verdict, "note": args.note or "",
                                               "date": today(), "by": args.by or os.environ.get("USER", "")}
    header = ("# Prior-art verdicts. Scope is a target id, or '*' for every target.\n"
              "# Verdicts: " + ", ".join(VERDICTS) + "\n")
    with open(TRIAGE_FILE, "w", encoding="utf-8") as f:
        f.write(header)
        yaml.safe_dump(d, f, sort_keys=True, allow_unicode=True, width=110)
    print(f"{args.target_id} {args.key}: {args.verdict}")


def cmd_status(args):
    ctx = Ctx(args)
    s = ctx.store.db
    print(f"papers cached: {s.execute('SELECT COUNT(*) FROM papers').fetchone()[0]}")
    print(f"with abstract: {s.execute('SELECT COUNT(*) FROM papers WHERE abstract IS NOT NULL').fetchone()[0]}")
    print(f"http answers cached: {s.execute('SELECT COUNT(*) FROM http').fetchone()[0]}")
    print(f"OPENALEX_API_KEY {'set' if os.environ.get('OPENALEX_API_KEY') else 'NOT set'}; "
          f"S2_API_KEY {'set' if os.environ.get('S2_API_KEY') else 'not set'}; "
          f"PRIOR_ART_MAILTO {'set' if os.environ.get('PRIOR_ART_MAILTO') else 'not set'}")
    known = Known().load(ROOT)
    print(f"known from repo: {len(known.cited)} cited ids, {len(known.screened)} screened ids")
    try:
        import sentence_transformers  # noqa: F401
        print("ranking: sentence-transformers available")
    except ImportError:
        print("ranking: TF-IDF (pip install sentence-transformers for embedding ranking)")
    for t in ctx.targets:
        h = len(ctx.store.hits_for(t["id"]))
        print(f"  {t['id']:<14} queries {len(t['queries']):>2}  seeds {len(t['seeds']):>2}  hits {h:>5}"
              f"  {'gated' if t.get('gate') else ''}{'  (auto queries)' if t.get('auto_queries') else ''}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p, net=False):
        p.add_argument("--target", "-t", action="append", help="limit to this target id (repeatable)")
        if net:
            p.add_argument("--sources", nargs="+", choices=["openalex", "s2", "arxiv"])
            p.add_argument("-n", type=int, help="results per query / per snowball direction")
            p.add_argument("--refresh", action="store_true", help="ignore the cache and ask again")
            p.add_argument("--offline", action="store_true", help="use cached answers only")
        else:
            p.add_argument("--backend", choices=["auto", "st", "tfidf"], default="auto")
            p.add_argument("--model", help="sentence-transformers model (default all-MiniLM-L6-v2)")
            p.add_argument("--top", type=int)

    common(sub.add_parser("sweep", help="run queries, resolve seeds"), net=True)
    common(sub.add_parser("snowball", help="one hop out from every seed"), net=True)
    common(sub.add_parser("report", help="rank and write reports"))
    common(sub.add_parser("check", help="gate; exit 1 if open"))
    tp = sub.add_parser("triage", help="record a verdict")
    tp.add_argument("target_id", help="target id, or '*' for every target")
    tp.add_argument("key", help="paper key as shown in the report, e.g. doi:10.1103/...")
    tp.add_argument("verdict", choices=VERDICTS)
    tp.add_argument("note", nargs="?", default="")
    tp.add_argument("--by")
    sub.add_parser("status", help="cache and configuration")
    args = ap.parse_args(argv)
    if args.cmd == "status":
        args.target = None
    rc = {"sweep": cmd_sweep, "snowball": cmd_snowball, "report": cmd_report, "check": cmd_check,
          "triage": cmd_triage, "status": cmd_status}[args.cmd](args)
    return rc or 0


if __name__ == "__main__":
    sys.exit(main())
