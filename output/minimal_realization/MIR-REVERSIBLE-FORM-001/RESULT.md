# MIR-REVERSIBLE-FORM-001: result (2026-12-16)

Contract v0.1, tag `mir-reversible-form-001-v0.1-frozen` (eef9888). Runs complete: F 162, G 17, L 72 jobs, no errors.
Verdicts applied by `form1.py verdicts` (`RESULT.json`).

## Summary
| Part | Verdict | Deciding numbers |
|---|---|---|
| F formation on fresh rules | **inconclusive** (V_n failed) | only 5 of 25 fresh symmetry classes are testable; the frozen minimum is 8 |
| G late events = overtaking | **H_G supported, H_G2 supported** | contact at the failing readout in 71/71 target-side and 36/36 reader-side failures; 0 of the 20 passing 58s/114s cases |
| L late reader | **H_L supported** | a new traveller sent in after 6,400 ticks reads the order back in 573 of 588 cases (97.4%); RCA54 0 of 100 |

Validity: rule 250 order-blind with no background, elasticity >= 0.95 (V_C); RCA54 shows no late read-back.

## Part F: inconclusive
Of 53 fresh distance-4 rules (25 classes), 5 classes are testable. By the frozen rule no hypothesis is tested. For the
record only, and not as evidence: rho(e_sp, formation) = -0.90 (permutation p = 0.08 with 5 points), median
conditional share 0.86 over the 4 classes that form backgrounds, rho(e_sp, order) = -1.0 (p = 0.016). The directions
agree with the STRESS-001 post hoc analysis; the test lacks the classes to confirm it. **The formation statement stays
post hoc (exploratory) in the paper.** Disclosure: the fresh class of rule 147 was not in BREAK-002 but rule 147 itself
was one of the ORDER-002/003 shadow pairs.

## Part G: the late events are records overtaking outgoing movers
Contact (a background cell within 8 cells of a mover cluster, or a mover lost) at the first failing readout:
target side 71/71 failures, 0/20 passing; reader side 36/36 failures, 0/20 passing. A post-freeze check of the
per-readout records shows every contact was by proximity, none by a mover disappearing, so the test is not circular.
Target-side contacts begin at the 4,800-tick readout in most cases (of the first contacts in target-side failures,
32 of 37 in AB and 44 of 49 in BA come at that readout), when the failures begin. Reader-side proximity is often present from the first readout, so on that side the onset is less sharp.
**Reading:** in rules 58s and 114s the record keeps growing until it reaches the slower outgoing movers; the order then
shows up in them too. Ordinary geometry, not a re-expression of the record; the paper says so.

## Part L: the record stays readable
A reader sent in so that it meets the target after 6,400 + Delta ticks reads the order back in 573/588 cases:
22s 166/168, 201 73/73, 147 140/143, 114s 58/58, 58s 69/69, 82s 35/43, 26s 32/34. RCA54: 0/100.

## Addendum (post hoc, DC audit, 2026-12-16): all 15 late misses come from one side
The 15 cases without a late read-back all have side = +1 (readers approach from the left): 282/297 read back from
the left, 291/291 from the right. In every missed case all probes (160 in total) interacted in both orders; the
order simply did not change their outcome. Ten misses are in the mirror pair 26s/82s (2 in 26s, 8 in 82s), all with
side = +1. Cases: `form001_late_misses.csv` (DC's audit).
Note: the mirror image of a 26s case with side = +1 is an 82s case with side = -1, and the reverse. Misses on the same
lab side in both members of a mirror pair are not what a handed rule would produce; they point to something
handed in the setup (seed anchoring, offset placement, or side-specific case grids, the "handed preparation" source
found in SHADOW-007), unless it is sampling. The cases are not mirror-matched, so nothing is concluded.
**Research list:** an exact reflection test: for each miss, (a) its exact mirror image (whole configuration reflected,
mirror rule), which must miss by symmetry and checks the code; (b) the mirrored case as the design would build it
(mirror species re-seeded on side -1 with the same d, Delta, tau). (a) misses and (b) reads back: the asymmetry is in
the preparation, not the physics.

## Consequences for the paper
- C4 is strengthened: records are read back by new travellers long after they form (97.4%), and the 18% late
  "losses" of STRESS-001 are explained (records overtaking outgoing movers in one symmetry class), not fading.
- The formation statement ("inelasticity predicts whether a record forms; once formed, it holds the order whatever the
  elasticity") is reported as a post hoc finding with this inconclusive but directionally consistent replication.
  Confirming it needs more classes: neighbours at distance 5, or of the other integrable rule (RCA201).
