# MIR-REVERSIBLE-STRESS-001: try to kill the ORDER/BREAK/REACH paper before writing it (v0.1)

Status: **approved by the user 2026-12-15 ("Let's do it with your thresholds. I approve"); to be frozen at tag
`mir-reversible-stress-001-v0.1-frozen`.** Code `src/minimal_realization_reversible/stress1.py` (runs) and
`stress1_verdicts.py` (applies the rules below). Parents (all valid, all exposed): ORDER-002, ORDER-003, BREAK-002,
REACH-001, REACH-002. Paper under test: `paper_order/OUTLINE_PRE.md` (claims C1-C4).

## Why
Every claim in the paper was tested by us, on our code, with our readout and our proxy for integrability. This contract
fixes the strongest attacks we can think of, and the verdict each outcome forces, before any of them is run. Verdicts per
claim: **stands**, **narrowed** (restated to what survives), **killed** (dropped; if C2 is killed the paper is not written
in this form).

| Test | Objection | Claims at risk |
|---|---|---|
| T1 sham and chaos controls | "Any non-integrable rule is sensitive to its inputs; of course AB differs from BA." | C2, C3 |
| T2 statistics | "24 neighbouring rules are not 24 independent points; a few elastic rules carry the correlation." | C2 |
| T3 circularity, independent integrability measure | "Elasticity v2 counts collisions that leave no background, so it predicts background bits by definition." | C2 |
| T4 readout sensitivity | "Background-only is an artefact of the mover detector, the ring size or the readout times." | C3, C4 |
| T5 independent reproduction | "A solo author's code bug." | C1-C4 |
| T6 literature gate | "This is known." | C1-C4 |
| T7 outside reader | Anything we did not think of. | all |

## Common definitions (v0.1)
- **Engines unchanged.** order2, order3, break2, elastic2, inventory1, species1, collide2, vacuum_collide are imported as
  frozen. Only order2's module globals WMOV (mover detector width), N (ring) and X0 (centre) are set, where stated.
- **Symmetry classes.** Two second-order rules are one physical system if related by the left-right mirror
  f(l,c,r) -> f(r,c,l) or by conjugation f(l,c,r) -> f(not l, not c, not r) (complementing every cell maps the dynamics of
  one onto the other, vacuum to vacuum). Classes are the orbits of the group these generate. **Every correlation,
  median and group comparison below (T1, T2, T3) is computed over classes**, each class taking the mean of its testable
  member rules. This is stricter than the parents, which counted rules.
- **Testable broken rules:** BREAK-002's 24 testable rules other than 250, with their stored elasticity, order bits and
  background bits.
- **Reproduction check V_re (validity):** each part recomputes the parents' AB and BA worlds and must reproduce the stored
  values exactly: BREAK-002's per-job valid, touched, order, background, movers, background-only, elasticity counts;
  ORDER-002's coarse AB and BA readouts case by case. If V_re fails the run is invalid and no verdict is drawn.

## T1: sham perturbation and damage spreading
- **Cases:** exactly BREAK-002's cases (seed 20261119, 100 per side, same grid draw) and every valid touched ORDER-002 case
  in the 7 shadow pairs and the controls 250c (RCA54) and 5 (RCA201).
- **Sham world AB\*:** AB with slot 2 translated by g' = (v_X (Delta + L), Delta + L), L = lcm(pv, P_X) made integral in
  v_X L, as ORDER-001. Same species and order; only the time of the second event moves, by the smallest admissible step.
  Readouts at (Delta + L) + 1600, 2400, 3200. Touched as order2.case. A sham placement failure removes the case from the
  sham comparison only.
- **Rates per rule** over set A = valid cases touched in AB, BA and AB\*: O = P(AB != BA), S = P(AB != AB\*) (persistent
  at all three readouts, ORDER-002 coarse readout); O_bg, S_bg = the same for background words differing
  (background-only or both).
- **Damage spreading D:** ring 4096, both layers i.i.d. density 1/2, flip one cell of the current layer, fraction of
  differing cells at T = 512, mean of 32 seeds (seed [20261215, w]). Also from the rule's own vacuum (descriptive).
- **Validity V_C_T1:** rule 250 in BREAK, and 250c and 5 in ORDER: no order at any readout in AB vs BA and in AB vs AB\*.
- **Verdicts:**
  - **K1 reframe:** median over classes of S/O >= 0.8 (classes with O > 0): order is not special; C2 is restated as
    "integrability breaking makes the background record collision history (order and timing)", order being the
    Yang-Baxter instance; rho(e, S) is reported. Same with S_bg/O_bg for the background statement.
  - **K2 kill C2:** partial Spearman of order bits on elasticity, controlling for D, has a 95% bootstrap interval
    (over classes, B = 4000, seed 20261215) that includes 0.
  - **K2bg:** the same for background bits; if the interval includes 0, the background half of C2 is reported as general
    chaos (C2 narrowed).
  - Descriptive: O, S, O_bg-only, S_bg-only per shadow pair.

## T2: statistics of the headline (stored BREAK-002 values, over classes)
- Permutation p, two-sided, 10^5 permutations (seed 20261215), for rho(e, order) and rho(e, background).
- Leave-one-class-out: largest Spearman p for rho(e, order).
- Within the inelastic regime (class e < 0.5): rho(e, order).
- **Verdicts:** **kill C2** if the permutation p for rho(e, order) >= 0.01. **Narrow C2 to a two-regime split** if the
  leave-one-out p exceeds 0.05 for any class or the inelastic-regime rho is not <= -0.3. The split claim then reads: elastic
  rules record little or no order and none in the background; inelastic rules record order, partly in the background.

## T3: circularity and an independent integrability measure
- **e_sp:** fraction of BREAK-002's single collisions (X + alpha at Delta + 1600) whose movers are exactly the two incoming
  species and directions, background ignored. **Narrow the background half of C2** if rho(e_sp, background bits) > -0.5
  or its permutation p >= 0.01.
- **Conditional background share:** P(background words differ | background present in either order at some readout),
  touched BREAK-002 cases. Descriptive: rho(e, share).
- **Q_k:** dimension of local densities on k-cell windows (both layers; k = 2, 3, 4) whose ring sum the rule conserves,
  minus the 4^(k-1) trivial dimensions (constants and telescoping terms) (method: Hattori & Takesue, Physica D 49 (1991)
  295; Takesue's densities on two cells of both layers are k = 2). Exact rank from random rings of 2k..2k+11 cells, 200
  each. Q = Q_4. **Validity V_Q:** rule 250 has Q >= 1 (checked before freezing: holds). The check against Takesue's
  published classification of elementary reversible CA (J. Stat. Phys. 56 (1989) 371) was **not** done: the paper was
  not accessed. If >= 4 classes have Q > 0 and >= 4 have Q = 0: one-sided Mann-Whitney, order bits greater in Q > 0
  classes, alpha 0.05; if significant, **the integrability framing of C2 is killed** (C2 narrowed to inelasticity).

## T4: readout sensitivity
- **Mover detector:** every case of T1's ORDER part is read at WMOV = 12, 16, 24, 32 from the same simulation (16 is
  frozen; 8 is ORDER-001's invalid value). Background-only count = persistent background-only touched cases in the 7
  pairs. A width is valid only if 250c and 5 show no order and no background at any readout.
  **Kill C3 and C4** if the count at a valid width 24 or 32 is below half the count at 16.
- **Ring and time:** ORDER-003's cases (823 background-only, 100 RCA54) on N = 65536, X0 = 32768, readouts at
  (event) + 1600, 2400, 3200, 4800, 6400; read-back readers and slots as ORDER-003. WMOV 12, 24, 32 are also read at the
  first three readouts (descriptive). A case of the **588** (ORDER-003's timing_ok cases with a read-back) is **lost** if,
  at WMOV 16 over all five readouts, timing is not ok (target-direction movers equal and reader timing equal, aggregated
  as ORDER-003) or no reader reads the order back (touched in both orders and mover species differ at every readout), or
  if it becomes invalid. **Narrow C4** (persistence limit stated) if more than 20% are lost, provided RCA54 stays exact
  (100 valid cases, target-direction equal at all readouts, no read-back). Descriptive: losses at the first three
  readouts on the larger ring (finite-size effect), and per width.
- **Coarser background readouts** (stored ORDER-002 rows, descriptive): background-only with background reduced to
  presence, or to the number of components.

## T5: independent reproduction
A separate agent implements the second-order dynamics, the swap design, touched, mover identification and read-back from
the ORDER-001/002/003, SPECIES-001 and BREAK-002 contracts only, with species given as data (seed bits, phase,
velocity, period) and no access to `src/`. Targets (seed 20261215): RCA54 and RCA201, 100 stored touched cases each; 60
ORDER-002 cases (stratified over the 7 pairs); 40 of the 588; elasticity on 6 rules' BREAK-002 single collisions.
Compared: touched; AB != BA; background-only; timing_ok; read-back. The independent background comparison is the raw
configuration after mover erasure, up to translation: "coarse differs, raw equal" is a disagreement, "coarse equal, raw
differs" is not. **Any disagreement on the integrable zeros suspends C1; agreement below 95% on the sampled cases
suspends all claims until each disagreement is explained.**

## T6: literature gate
`scripts/prior_art.py` with targets ORDER (existing), BREAK and REACH (added). `make prior-art-check` must pass. A "same"
verdict kills the claim it touches; "generalizes" narrows it.

## T7: outside reader
After T1-T6 and a full draft: one reader from reversible or integrable cellular automata. Objections are logged; any that
a test can settle gets a new pre-registered test.

## Verdict table (applied by stress1_verdicts.py; T5-T7 added by hand)
- **C1:** stands unless T5 or T6 says otherwise.
- **C2:** killed if T2 permutation p >= 0.01 or K2. Otherwise narrowed for each of: T2 split, K1, K1-background, K2bg,
  T3 background half, T3 integrability framing. Otherwise stands.
- **C3:** killed if T4's detector-width rule fires. Otherwise stands.
- **C4:** killed with C3; narrowed if T4's persistence rule fires.

## Run (the user, Terminal, overnight; 4 workers)
Estimated from timing on the desktop VM: rule a few minutes; break about 1.5 h; order about 3 h; big about 2 h.
Each part checkpoints per job and resumes if restarted. Parts can be split between the two Macs.

## Exposure (disclosed)
All parent outcomes are known. Not known when the thresholds were set: S, D, e_sp, conditional share, Q, any WMOV or
ring variant, the class-level statistics, and anything from T5 or T6. Pre-freeze checks: V_Q on rule 250 (holds);
timing of single cases (no outcome printed); reproduction of ORDER-002's coarse readouts for one 22s case on the larger
ring (identical). **While testing stress1_verdicts.py on synthetic random data, its T2 lines ran on the real stored
BREAK-002 values (T2 uses nothing else), with 2,000 permutations: T2 neither killed nor narrowed C2.** T2's thresholds
were approved before this and are unchanged; T2 is therefore a computed check, not a blind one.

## Lay version
We think we found something: in "perfect" worlds the order of two collisions leaves no trace, and in imperfect ones it
does, often stored in the ground rather than in the travellers, and later travellers pick it up. Before writing that up
we try hard to break it. Would any small change of history leave a trace just as often, so that "order" is nothing
special? Is our measure of imperfection secretly counting the thing it is supposed to predict? Are 24 related worlds
really 24 pieces of evidence? Does the result vanish if we draw the line between traveller and ground differently, use
a bigger world, or wait longer? Can code written by someone else, only from our descriptions, get the same answers? Has
someone already published it? For each question we wrote down in advance what answer would make us drop or shrink the
claim. If the main claim falls, we do not write this paper.
