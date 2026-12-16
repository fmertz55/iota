# MIR-REVERSIBLE-FORM-002: result (2026-12-16)

Contract v0.1, tag `mir-reversible-form-002-v0.1-frozen` (0b1917f). Family: RCA54 embedded at radius 2 with 1 or 2
table bits flipped (128 rules). Run complete: 387 jobs, no errors. Verdicts by `form2.py verdicts` (`RESULT.json`).
Engine `rad2.py`, validated before freezing (species identical to break2 at r = 1; T5's 300 cases 0 disagreements;
BREAK-002 elasticity exact on 3 rules).

## Validity: all pass
Embedded RCA54 order-blind with no background, e_v2 >= 0.95 (V_C); every slot check exact (V_slot); 85 testable
symmetry classes (V_n, minimum 8).

## Verdicts
| Hypothesis | Verdict | Numbers (85 classes) |
|---|---|---|
| H_F formation tracks background-blind inelasticity | **not supported** | rho(e_sp, F) = -0.04, permutation p = 0.71 |
| H_FD ... beyond damage spreading | **not supported** | partial -0.12, 95% CI [-0.33, 0.10] |
| H_R records hold the order once formed | **supported** | median conditional share 1.00 over the 59 classes that form records |
| H_C ... whatever the elasticity | **supported** | rho(e_sp, share) = 0.01, 95% CI [-0.22, 0.23] |
| H_O order memory tracks inelasticity (secondary) | **supported** | rho(e_sp, O) = -0.61, p < 10^-5; partial on damage spreading -0.64, CI [-0.76, -0.47] |

## Reading
- **The post hoc formation finding does not replicate.** In this family whether a background record forms is unrelated
  to how often collisions keep their species. 26 of the 85 classes form no background at all, although their
  collisions almost always change species: inelasticity can go entirely into the outgoing particles.
  The radius-1 finding (rho -0.81) is therefore a property of that family, not a general law; the paper reports it as
  a post hoc observation that failed a pre-registered replication.
- **Once a record forms, it holds the order**, in nearly every case and independently of elasticity (median share 1.00;
  no relation). This confirms the second half of the reframe in a new family.
- **The headline replicates out of family.** Order memory grows as collisions become less elastic, across 85 classes of
  a different rule family, and survives the damage-spreading control by a wide margin. In radius 1 this control was
  passed only narrowly (interval ending at -0.001).

## Descriptive (post-verdict, not tested)
Background-blind elasticity is low throughout this family (median 0.09, maximum 0.71); damage spreading varies little
(0.048-0.083). With elasticity v2, which counts background as inelastic by definition, formation correlates
(rho -0.66) and order correlates strongly (rho -0.85); the first is partly definitional.
