# MIR-REVERSIBLE-MIRROR-001: result (2026-12-16)

Contract v0.1, tag `mir-reversible-mirror-001-v0.1-frozen` (0b1917f). Run complete: 4 jobs (147, 22s, 26s, 82s),
15 cases. Verdicts by `mirror1.py verdicts` (`RESULT.json`).

| Check | Result |
|---|---|
| V_code: every exact reflection still misses | **15/15**: the engine is reflection-symmetric |
| H_P: design-built mirrors read the order back (>= 12/15) | **supported, 15/15** |

## Reading
The left/right asymmetry of FORM-001's late misses comes entirely from how cases are prepared, not from the physics.
Reflecting a failed experiment exactly reproduces the failure, as symmetry demands; building the mirrored experiment
the way the design builds it (catalogue seeds anchored at their leftmost cell, the mirror species' own phase) turns
every failure into a success. The design is handed: a "mirrored" case is a slightly different experiment, not the
mirror image. Effect on the paper: none on the claims (the 573/588 late read-back stands); a disclosure that the
case construction is not mirror-symmetric, with this test as its measure. Same source as SHADOW-007's "handed
preparation".
