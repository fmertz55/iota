# MIR-REVERSIBLE-STRESS-001: result (2026-12-16)

Contract v0.1, tag `mir-reversible-stress-001-v0.1-frozen` (c18cd95). Runs: rule 97, break 52, order 246, big 95 jobs,
all complete, no errors (`run.log`). Verdicts applied by `stress1_verdicts.py` (`RESULT.json`); T5 by hand
(`t5/RESULT_T5.md`); T6 passed 2026-12-16 (below); T7 not started.

## T6: literature gate, passed
`scripts/prior_art.py` sweep, snowball and report for ORDER, BREAK and REACH (OpenAlex with key, arXiv, Semantic
Scholar from cache; pool 3,927 papers; ranking all-MiniLM-L6-v2). Every top-10 candidate of the three targets carries a
verdict in `prior_art/triage.yaml`: 82 first-read verdicts (titles and abstracts) and 6 by DC after full-text reading.
No candidate was judged `same` or `generalizes`, so no claim is killed or narrowed by the literature. Full reads:
Lopez-Piqueres et al. 2022 (differs: transport, not records), Lizier et al. 2010 (differs), Adamatzky & Durand-Lose 2012
(differs: stationary localizations, not a background record of collision order), Paletta & Prosen 2026 (background:
integrability-preserving deformations), Lamacraft 2013 (background; cite in the introduction).

## Validity: all pass
Reproduction of the parents exact (V_re: BREAK-002 per job, ORDER-002 case by case); integrable controls silent under
the sham (V_C_T1); conserved-quantity count finds RCA54's charges (V_Q); RCA54 exact on the 65,536-cell ring.

## Verdicts
| Claim | Verdict | Deciding numbers |
|---|---|---|
| C1 integrable zero | **stands** | T5: 200/200 integrable cases order-blind in an independent implementation; T6: known integrable case, cited |
| C2 order memory tracks integrability breaking | **narrowed** | order half survives every test; background half fails K2bg (below) |
| C3 background holds order | **stands** | background-only count 823 (WMOV 16), 813 (24), 805 (32) |
| C4 later travellers read it back | **stands**, with a persistence note | 107 of 588 lost by +6400 ticks (18.2%; rule: narrow above 20%) |

## T1: is it just chaos?
- **Order is special.** Delaying the second collision by one period (sham) changes the outcome far less often than
  swapping the order: median S/O over the 15 classes 0.00 (8 classes never respond to the sham); background
  S_bg/O_bg median 0.18. K1 (reframe as "history") not triggered. In the shadow pairs O = 0.82-0.99 against
  S = 0.02-0.33.
- **K2, order half:** partial Spearman of order on elasticity controlling for damage spreading = -0.64, 95% bootstrap
  interval [-0.951, -0.001]. Excludes 0, by a hair: C2 not killed.
- **K2bg, background half:** partial = -0.52, interval [-0.905, +0.126]. Includes 0: **the background half of C2 is
  narrowed.** Across these rules, how much order the background holds cannot be separated from ordinary damage
  spreading; elasticity and damage spreading move together (the classes 50, 126, 127 and 179, all with e >= 0.3, spread damage
  to 0.001 or less).

## T2: statistics over symmetry classes (15 classes)
rho(e, order) = -0.70, permutation p = 0.0049; rho(e, background) = -0.71, p = 0.0041; leave-one-class-out largest
p = 0.016; within the inelastic regime (10 classes) rho = -0.44. Not killed, not narrowed. (T2 was seen before
freezing; disclosed in the contract.)

## T3: circularity and an independent integrability measure
- Background-blind elasticity e_sp still predicts background bits: rho = -0.71, p = 0.0037. The background relation is
  not a by-product of how elasticity v2 is defined.
- Conditional background share (given a background exists, how often it differs by order) does not track elasticity:
  rho = -0.05. **Inelasticity predicts whether a record is made, not how order-sensitive it is once made.**
- Conserved quantities (Q_4): 10 classes Q > 0, 5 classes Q = 0. Q > 0 classes record **less** order
  (one-sided p = 0.016; the kill direction, more order, p = 0.99). The integrability framing survives a
  collision-free measure of integrability. Elastic rules carry many conserved densities (50: 20, 179: 19, 126 and
  127: 8).

## T4: readout
- Mover detector: background-only counts 823 / 813 / 805 at widths 16 / 24 / 32. Width 12 is invalid (the integrable
  controls show order or background at that width, as ORDER-001 found at 8).
- Coarser background: with background reduced to present/absent, background-only cases = 0 (both orders always leave
  a background; the order is written in its content). Reduced to the number of components: 202.
- Ring and time (588 cases): on the 65,536-cell ring at the original readouts, 0 lost and 0 readout differences (no
  finite-size effect). Out to +6400 ticks, 107 lost (18.2%), under the 20% narrowing rule. Per detector width at the
  original readouts: 10 (24) and 18 (32) lost.

## What the paper can now claim
1. Integrable rules are exactly order-blind (C1), confirmed by independent code.
2. Every rule that breaks integrability nearby records the order of two collisions, and order matters far more than
   timing (sham).
3. The less elastic the collisions, and the fewer conserved quantities the rule has, the more order is recorded:
   this survives class-level statistics, a background-blind elasticity, a collision-free integrability measure and
   a damage-spreading control.
4. The background's share follows inelasticity because inelastic collisions make backgrounds; it is not separable from
   general chaos (damage spreading) with these rules, and once a background exists its order sensitivity does not
   track elasticity. State it that way, not as "the background share tracks integrability breaking".
5. Background-only records exist (C3) and are read back by later travellers (C4), robust to detector width and ring
   size; 18% of read-back cases change or fade by +6400 ticks.
6. Disclose: timing_ok rests on target-side movers (no reader-side movers survive in the sampled read-back cases);
   coarse background counts are lower bounds (T5).
