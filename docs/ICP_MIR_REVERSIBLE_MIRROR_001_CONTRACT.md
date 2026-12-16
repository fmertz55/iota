# MIR-REVERSIBLE-MIRROR-001: where does the left/right asymmetry of the late misses come from? (v0.1)

Status: **approved with the plan of 2026-12-16; frozen at tag `mir-reversible-mirror-001-v0.1-frozen`.** Code
`src/minimal_realization_reversible/mirror1.py`. Parent: FORM-001 (tag `mir-reversible-form-001-v0.1-frozen`).

## Why
DC's audit of FORM-001 Part L (post hoc, 2026-12-16): all 15 cases where a late reader did not read the order back
have side = +1 (readers arrive from the left): 282/297 read back from the left, 291/291 from the right. Five misses
are in rules that are their own mirror image (147, 22s), where the dynamics cannot tell left from right, and ten are in
the mirror pair 26s/82s on the same lab side. So the asymmetry must come from the setup (how cases are built: seeds
anchored at their leftmost cell, offsets, side-specific case grids) or from sampling. This test tells them apart.

## Design (the 15 misses, from FORM-001 Part L outputs)
- **(a) Exact reflection.** Every world of the case (AB and BA, with and without the late reader) is built exactly as in
  FORM-001, reflected cell by cell (i -> N - 1 - i, ring 65536) and run under the mirror rule (26s <-> 82s, 58s <->
  114s; 147, 201, 22s are their own mirror). The FORM-001 late read-back test is applied to the reflected runs.
  Reflection symmetry of the dynamics demands the same outcome: a miss.
- **(b) Design-built mirror.** The case the design itself builds for the mirrored situation: mirror rule, side -> -side,
  each species replaced by the catalogue species whose orbit is its mirror image (found by reflecting its seed and
  identifying the orbit), same d and Delta, tauX shifted by the change of catalogue phase; seeds placed by the usual
  leftmost-cell anchoring; late reader exactly as FORM-001 Part L (every reader-side species, stop at the first
  read-back).

## Validity and hypothesis
- **V_code:** all 15 reflected cases (a) miss. If not, the engine is not reflection-symmetric: stop and fix; no
  verdict.
- **H_P (handed preparation):** at least 12 of the 15 design-built mirrors (b) read the order back.
- **Verdicts:** H_P supported: the asymmetry is in how cases are prepared, not in the physics; the paper discloses it,
  and the design is documented as handed. H_P not supported: the misses follow the configuration into its mirror;
  the side asymmetry then came from which configurations were sampled on each side, and the paper says so. A case
  whose mirror species is missing from the catalogue is reported and counts against H_P.

## Run
Smoke test 2026-12-16 (timing and code paths only): finds the 15 misses (147: 3, 22s: 2, 26s: 2, 82s: 8); one case,
both arms, 87 s. About 15-20 min on 4 workers. Run after FORM-002 or alongside it.

## Exposure
Known: the 15 misses, their rules and sides (DC's audit). Not known: any reflected or mirrored run.

## Lay version
Fifteen times a late traveller failed to read the record, and every time it came from the left. In worlds that are
their own mirror image, physics cannot prefer a side, so something in how we set the experiments up must. We test it
directly: flip each failed experiment exactly, like a mirror, and it must fail again (if not, our code is wrong). Then
build the flipped experiment the way our recipe would build it. If the recipe's version succeeds, the recipe itself is
lopsided, and we say so in the paper.
