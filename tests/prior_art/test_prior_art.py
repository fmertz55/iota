"""Offline tests for scripts/prior_art.py: parsers, merging, known-set, and the full
sweep -> snowball -> report -> check -> triage cycle against canned API answers."""

import importlib.util
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
import urllib.parse
from contextlib import redirect_stdout, redirect_stderr

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir, os.pardir))
spec = importlib.util.spec_from_file_location("prior_art", os.path.join(ROOT, "scripts", "prior_art.py"))
pa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pa)


def oa_work(wid, title, abstract, year=2001, doi=None, refs=(), cites=10, arxiv=None):
    words = abstract.split()
    inv = {}
    for i, w in enumerate(words):
        inv.setdefault(w, []).append(i)
    return {
        "id": f"https://openalex.org/{wid}",
        "doi": (f"https://doi.org/{doi}" if doi else (f"https://doi.org/10.48550/arxiv.{arxiv}" if arxiv else None)),
        "title": title, "publication_year": year, "cited_by_count": cites,
        "authorships": [{"author": {"display_name": "Ada Lovelace"}}, {"author": {"display_name": "Alan Turing"}}],
        "abstract_inverted_index": inv,
        "primary_location": {"landing_page_url": "https://example.org", "source": {"display_name": "Physica D"}},
        "ids": {}, "referenced_works": [f"https://openalex.org/{r}" for r in refs],
    }


W_CA = oa_work("W1", "Computational mechanics of cellular automata: An example",
               "domains walls and particles in cellular automata collisions of particles leave domains",
               1997, doi="10.1016/s0167-2789(96)00145-x", refs=["W3"], cites=200)
W_SOL = oa_work("W2", "A soliton cellular automaton",
                "a box ball cellular automaton with solitons whose collisions produce phase shift memory",
                1990, doi="10.1143/jpsj.59.3514", cites=500)
W_REF = oa_work("W3", "Statistical mechanics of cellular automata",
                "cellular automata as simple models of complex systems statistical mechanics", 1983,
                doi="10.1103/RevModPhys.55.601", cites=5000)  # cited in paper/bibliography.bib
W_CITER = oa_work("W4", "Background memory of glider collisions in reversible automata",
                  "reversible cellular automata glider collisions leave a record in the background that a probe reads",
                  2024, arxiv="2401.00001", cites=1)
W_DIRAC = oa_work("W5", "Dirac quantum walk continuum limit",
                  "quantum walk converges to the Dirac equation fermion doubling", 2014,
                  doi="10.1103/physreva.90.000001", cites=40)

S2_DUP = {"paperId": "s2abc", "externalIds": {"DOI": "10.1143/JPSJ.59.3514"}, "title": "A Soliton Cellular Automaton",
          "abstract": "A box-ball cellular automaton with solitons. Collisions between solitons produce phase shifts "
                      "that act as a memory of the collision order, and the background keeps nothing.",
          "year": 1990, "authors": [{"name": "D. Takahashi"}, {"name": "J. Satsuma"}], "venue": "JPSJ",
          "citationCount": 520, "url": "https://www.semanticscholar.org/paper/s2abc"}

ARXIV_XML = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom" xmlns:arxiv="http://arxiv.org/schemas/atom">
 <entry>
  <id>http://arxiv.org/abs/2401.00001v2</id>
  <published>2024-01-01T00:00:00Z</published>
  <title>Background memory of glider
     collisions in reversible automata</title>
  <summary>Reversible cellular automata glider collisions leave a record in the background that a later probe reads,
  and the record outlives the gliders.</summary>
  <author><name>Grace Hopper</name></author>
 </entry>
 <entry>
  <id>http://arxiv.org/abs/hep-lat/9901001v1</id>
  <published>1999-01-01T00:00:00Z</published>
  <title>Lattice fermions</title>
  <summary>Fermion doubling on the lattice.</summary>
  <author><name>K. Wilson</name></author>
  <arxiv:doi>10.1000/fake.1</arxiv:doi>
 </entry>
</feed>"""


def fake_get(self, url, headers=None, secret_params=None, ttl_days=None):
    """Serve canned answers keyed by URL shape, and cache them as the real client does."""
    status, body = _canned(url)
    self.calls[urllib.parse.urlparse(url).netloc] += 1
    if status == 200:
        self.store.http_put(url, url, status, body)
    return status, body


def _canned(url):
    q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
    if "api.openalex.org" in url:
        f = (q.get("filter") or [""])[0]
        s = (q.get("search") or [""])[0]
        if f.startswith("title.search:"):
            t = f.split(":", 1)[1].lower()
            res = [w for w in (W_CA, W_SOL, W_REF) if t[:20] in w["title"].lower()]
        elif f.startswith("openalex:"):
            ids = f.split(":", 1)[1].split("|")
            res = [w for w in (W_CA, W_SOL, W_REF, W_CITER, W_DIRAC) if w["id"].split("/")[-1] in ids]
        elif f.startswith("cites:"):
            res = [W_CITER] if f.endswith("W1") else []
        elif f.startswith("doi:"):
            d = f.split(":", 1)[1].lower()
            res = [w for w in (W_CA, W_SOL, W_REF, W_CITER, W_DIRAC) if (w["doi"] or "").lower().endswith(d)]
        elif "dirac" in s:
            res = [W_DIRAC]
        else:
            res = [W_CA, W_SOL]
        return 200, json.dumps({"results": res})
    if "semanticscholar" in url:
        if "/paper/search" in url:
            return 200, json.dumps({"data": [S2_DUP]})
        return 200, json.dumps({"data": []})
    if "arxiv.org" in url:
        return 200, ARXIV_XML
    return 404, None


TARGETS = """
settings: {sources: [openalex, s2, arxiv], gate_top: 3, report_top: 10}
targets:
  - id: SHADOW
    title: collision records in the background
    statement: reversible cellular automata glider collisions leave a record in the background read by a probe
    queries: [glider collisions background record]
    seeds: ["title:Computational mechanics of cellular automata: An example", "title:A paper that does not exist anywhere"]
  - id: DIRAC
    title: Dirac walk
    statement: quantum walk Dirac equation fermion doubling
    queries: [dirac walk]
    gate: false
glossary: {coherence: localized structure}
claims: {include: false}
"""


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def write(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


class Parsers(unittest.TestCase):
    def test_openalex(self):
        p = pa.oa_parse(W_CITER)
        self.assertEqual(p["arxiv"], "2401.00001")
        self.assertIsNone(p["doi"])
        self.assertTrue(p["abstract"].startswith("reversible cellular automata glider"))
        self.assertEqual(pa.oa_parse(W_CA)["openalex"], "W1")
        self.assertEqual(pa.oa_parse(W_CA)["refs"], ["W3"])

    def test_s2_and_arxiv(self):
        s = pa.s2_parse(S2_DUP)
        self.assertEqual(s["doi"], "10.1143/jpsj.59.3514")
        xs = pa.arxiv_parse(ARXIV_XML)
        self.assertEqual([x["arxiv"] for x in xs], ["2401.00001", "hep-lat/9901001"])
        self.assertEqual(xs[0]["title"], "Background memory of glider collisions in reversible automata")
        self.assertEqual(xs[1]["doi"], "10.1000/fake.1")

    def test_helpers(self):
        self.assertEqual(pa.norm_doi("https://doi.org/10.1103/ABC"), "10.1103/abc")
        self.assertIsNone(pa.norm_doi("10.48550/arXiv.2401.00001"))
        self.assertEqual(pa.norm_arxiv("https://arxiv.org/abs/1212.2839v3"), "1212.2839")
        self.assertEqual(pa.parse_seed("arxiv:cond-mat/0001070"), ("arxiv", "cond-mat/0001070"))
        self.assertEqual(pa.parse_seed("10.1063/1.5021130"), ("doi", "10.1063/1.5021130"))
        self.assertEqual(pa.parse_seed("title:Conservative logic"), ("title", "Conservative logic"))
        q = pa.Arxiv.build_query('"box-ball system" soliton of the scattering')
        self.assertEqual(q, 'all:"box-ball system" AND all:soliton AND all:scattering')
        self.assertEqual(pa.glossary_rewrite("Coherence transport of the bridge", {"coherence": "localized structure"}),
                         "localized structure transport bridge")


class StoreMerge(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.store = pa.Store(os.path.join(self.tmp, "c.sqlite"))

    def tearDown(self):
        self.store.db.close()
        shutil.rmtree(self.tmp)

    def test_merge_across_sources(self):
        k1 = self.store.upsert(pa.oa_parse(W_SOL))
        k2 = self.store.upsert(pa.s2_parse(S2_DUP))
        self.assertEqual(k1, k2)
        p = self.store.paper(k1)
        self.assertIn("act as a memory", p["abstract"])      # longer abstract wins
        self.assertEqual(p["s2"], "s2abc")
        self.assertEqual(p["cited_by"], 520)
        k3 = self.store.upsert(pa.arxiv_parse(ARXIV_XML)[0])
        k4 = self.store.upsert(pa.oa_parse(W_CITER))
        self.assertEqual(k3, k4)
        self.assertEqual(k3, "arxiv:2401.00001")
        n = self.store.db.execute("SELECT COUNT(*) FROM papers").fetchone()[0]
        self.assertEqual(n, 2)


class KnownSet(unittest.TestCase):
    def test_repo_known(self):
        k = pa.Known().load(ROOT)
        self.assertGreater(len(k.cited), 20)
        st, where = k.status({"doi": "10.1063/1.5021130"})
        self.assertEqual(st, "cited")
        self.assertIn("bibliography.bib", where)
        st, _ = k.status({"arxiv": "1212.2839"})
        self.assertIn(st, ("cited", "screened"))


class EndToEnd(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.saved = {n: getattr(pa, n) for n in ("TARGETS_FILE", "TRIAGE_FILE", "REPORT_DIR", "RECORD_DIR")}
        pa.TARGETS_FILE = os.path.join(self.tmp, "targets.yaml")
        pa.TRIAGE_FILE = os.path.join(self.tmp, "triage.yaml")
        pa.REPORT_DIR = os.path.join(self.tmp, "reports")
        pa.RECORD_DIR = os.path.join(self.tmp, "records")
        write(pa.TARGETS_FILE, TARGETS)
        os.environ["PRIOR_ART_CACHE"] = os.path.join(self.tmp, "cache")
        self.real_get = pa.Http.get
        pa.Http.get = fake_get

    def tearDown(self):
        pa.Http.get = self.real_get
        for n, v in self.saved.items():
            setattr(pa, n, v)
        os.environ.pop("PRIOR_ART_CACHE", None)
        shutil.rmtree(self.tmp)

    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            rc = pa.main(list(argv))
        return rc, out.getvalue(), err.getvalue()

    def test_cycle(self):
        rc, _, err = self.run_cli("sweep")
        self.assertEqual(rc, 0)
        self.assertIn("A paper that does not exist anywhere", err)  # unresolved seed is reported
        rc, _, err = self.run_cli("snowball")
        self.assertIn("1 back, 1 forward", err)                       # W3 backward, W4 forward via OpenAlex
        rc, _, _ = self.run_cli("report", "--backend", "tfidf")
        rep = read(os.path.join(pa.REPORT_DIR, "SHADOW.md"))
        self.assertIn("Background memory of glider collisions", rep)
        self.assertIn("SEED", rep)
        self.assertIn("CITED in paper/bibliography.bib", rep)          # Wolfram 1983 found by snowball
        self.assertIn("unresolved", rep)
        idx = read(os.path.join(pa.REPORT_DIR, "INDEX.md"))
        self.assertIn("| [SHADOW](SHADOW.md) | yes |", idx)
        recs = os.listdir(pa.RECORD_DIR)
        self.assertTrue(any(r.startswith("SHADOW_") for r in recs))
        # the closest new paper ranks first for SHADOW
        first = rep.split("### 1. ")[1].splitlines()[0]
        self.assertIn("Background memory of glider collisions", first)

        rc, out, _ = self.run_cli("check", "--backend", "tfidf")
        self.assertEqual(rc, 1)
        self.assertIn("OPEN  SHADOW", out)
        self.assertNotIn("DIRAC", out)                                  # not gated
        # triage every open candidate, then the gate passes
        results, _ = pa.rank_all(type("A", (), {"backend": "tfidf", "model": None})(), pa.Ctx(type("A", (), {"target": ["SHADOW"]})()))
        open_keys = [r["paper"]["key"] for r in results["SHADOW"][:3] if pa.needs_triage(r)]
        self.assertTrue(open_keys)
        for k in open_keys:
            rc, _, _ = self.run_cli("triage", "SHADOW", k, "differs", "they track the gliders, not the background")
        rc, out, _ = self.run_cli("check", "--backend", "tfidf")
        self.assertEqual(rc, 0, out)
        # verdicts persisted with their notes; a note is required for 'differs'
        with self.assertRaises(SystemExit):
            self.run_cli("triage", "SHADOW", "doi:10.1/x", "differs")
        self.assertIn("they track the gliders", read(pa.TRIAGE_FILE))

    def test_offline_uses_cache_only(self):
        self.run_cli("sweep")
        pa.Http.get = self.real_get                                    # real network code path...
        rc, _, err = self.run_cli("sweep", "--offline")                # ...but offline: cache answers it
        self.assertEqual(rc, 0)
        self.assertIn("network calls: none", err)


if __name__ == "__main__":
    unittest.main()
