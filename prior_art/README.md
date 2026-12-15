# Prior-art gate

The point: hear "that's close to so-and-so et al." **before** a result is claimed, while it is
still cheap, and turn every overlap into a citation and a sharper claim.

Nothing here needs money or a big machine. OpenAlex, Semantic Scholar and arXiv have already
indexed the literature; `scripts/prior_art.py` asks them questions, caches every answer in SQLite,
and ranks what comes back against our own claims on the laptop.

## One-time setup (5 minutes)

1. Free OpenAlex key: make an account at openalex.org, copy the key from openalex.org/settings/api.
   Without it OpenAlex allows almost nothing.
2. Optional: free Semantic Scholar key (semanticscholar.org/product/api). Without one the
   tool still uses Semantic Scholar's shared public allowance and skips it when that is busy.
3. Put these in a file `~/.prior_art_env`, and add the line `. ~/.prior_art_env` to `~/.zshrc`:

   ```sh
   export OPENALEX_API_KEY=...        # required in practice
   export S2_API_KEY=...              # optional
   export PRIOR_ART_MAILTO=you@example.org
   ```

4. Optional, better ranking: `pip3 install sentence-transformers` (about 1 GB with PyTorch; runs fine on
   an 8 GB M1). The first `report` downloads `all-MiniLM-L6-v2` (~90 MB). Without it, ranking uses
   TF-IDF, which works but matches words more than ideas.

Check with `python3 scripts/prior_art.py status`.

## The loop

```sh
make prior-art          # sweep + snowball (network, minutes; cached, so reruns are nearly free) + report
make prior-art-check    # the gate: exit 1 while a gated target has untriaged top candidates
```

1. **Declare.** Before a finding or spec is frozen, add a target to `prior_art/targets.yaml`: a
   plain-words statement of what we would claim (written the way the competing abstract would
   be), ordinary-term queries, and any papers we already know are close as `seeds`.
   Claims in `evidence/claims.yaml` are added automatically; give them ordinary-term queries
   under `claims.overrides` (the report flags those still on glossary-generated queries).
2. **Sweep.** Queries run on OpenAlex, Semantic Scholar and arXiv. Seeds are resolved;
   unresolved or uncertain seeds are listed in the report.
3. **Snowball.** One hop of references and citers around every seed. Overlaps cluster: the next
   "so-and-so et al." is usually one citation away from the last one. **Whenever you hit a
   surprise overlap, add it as a seed and rerun.**
4. **Report.** Every target is ranked against the whole pool, not only its own hits, so a paper
   found for ORDER also surfaces for RESPONSE if it fits. `prior_art/reports/INDEX.md` lists each
   target; each target report shows candidates with abstracts, whether we already cite them
   (`CITED in paper/bibliography.bib`) or screened them in an earlier search record, and a ready
   YAML block for the open ones.
5. **Triage.** Read the open candidates (hand the report to Claude for a first read; judge the
   close ones from the full text), then record a verdict:

   ```sh
   python3 scripts/prior_art.py triage SHADOW doi:10.1016/... differs "they track particles; the record we read is in the background"
   ```

   Verdicts: `same`, `generalizes`, `special_case`, `differs`, `background`, `irrelevant`.
   The first four need a note. Scope `'*'` applies a verdict to every target.
6. **Gate.** `make prior-art-check` passes when the top `gate_top` (default 10) candidates of
   every gated target are cited, seeds, or carry a verdict. Run it before any finding moves to
   "supported" and before any paper (construction ledger rule 9).

`prior_art/records/<target>_<date>.md` holds the machine part of the search record that
`docs/literature/README.md` requires (databases, exact queries, counts, closest sources). Copy
it into `docs/literature/` and complete the hand-written fields.

## Sources the tool does not query: run these by hand and add hits as seeds

- **Theorem-level search** over arXiv, Stacks Project, ProofWiki and more:
  huggingface.co/spaces/uw-math-ai/theorem-search (finds a lemma, not just a paper).
- **zbMATH Open** for mathematics, including formula search.
- **Lean/Mathlib**: Loogle (pattern search), LeanSearch, LeanExplore (also covers PhysLean),
  Lean Finder; and `exact?` / `apply?` in the editor.

## Two Macs

Let one Mac do the slow part overnight; rate limits, not CPU, set the pace. Example crontab
line on that Mac (`crontab -e`; give Terminal/cron Full Disk Access if macOS asks):

```cron
15 2 * * * cd ~/iota && . ~/.prior_art_env && make prior-art >> prior_art/cron.log 2>&1
```

Reports and records are plain text: commit them and pull on the other Mac. The cache
(`prior_art/cache/`, git-ignored) stays on the machine that runs the sweep; point
`PRIOR_ART_CACHE` elsewhere if you want it outside the repo. Do not put the SQLite cache in
iCloud or Dropbox.

## Costs

Zero. A full sweep of the current targets is a few hundred OpenAlex list calls, well inside the
free key's daily allowance; repeat runs are served from the cache unless `--refresh`.
