# MIR-REVERSIBLE-ARROW-001 — design pilot specification (step 2 of the plan)
Version 0.1, 2026-12-17. Written before any arrow measure was computed on any rule. Outcome-free with respect to the
test set: no rule in the 100 test classes is simulated. Code: src/minimal_realization_reversible/arrow_pilot.py.

## Rules
- **Excluded (test set).** The 15 radius-1 STRESS-001 classes, closed under mirror and complement: 39 rule numbers
  (26, 50, 58, 73-79, 82, 88, 89, 91-94, 114, 122, 123, 126, 127, 143, 146, 151, 154, 171, 178, 179, 186, 205, 210,
  213, 218, 222, 233, 241, 242, 254). The 85 radius-2 FORM-002 classes: none of their 103 rules is a radius-1 rule in
  disguise (checked: no table ignores both outer cells), so no radius-1 pilot rule touches them.
- **Controls.** RCA54 = second-order 250 (order2.CONTROL); RCA201 = second-order 5.
- **Pilot set.** One representative (smallest number) of every other radius-1 symmetry class (mirror, complement),
  the control classes excluded. Linear (affine over GF(2)) rules are flagged.
- **Non-integrable pilot rules** (for check b only): non-linear pilot rules with damage spreading D >= 0.01.

## Engine
Second-order radius-1, x_{t+1}[i] = F(x_t[i-1], x_t[i], x_t[i+1]) XOR x_{t-1}[i], index 4l + 2c + r (rad2.py, r = 1).
Ring N = 20480 cells (a multiple of 5), times t = 0, 8, 16, 32, 64, 128, 256. No wrap: the light cone stays far
inside the ring.

## Start ensembles (shared by all rules: common random starts)
The two-layer state is read as one bit string p0 c0 p1 c1 ... and cut into blocks of 10 bits (5 cells, both layers).
- **E_even:** every block is uniform among the 512 blocks of even parity. **E_odd:** the same with odd parity.
- **E_unif:** iid uniform bits (the invariant measure of every reversible rule; reference for candidate 3).
In E_even and E_odd any 9 consecutive bits are iid uniform, so every window of up to 4 cells (8 bits) has exactly the
same distribution in both. Every additive conserved density of support <= 4 cells (the Q_4 of STRESS-001) therefore
has the same expectation in both, for every rule, with no rule-specific fitting. Both are low-entropy starts (1 bit
less per block than uniform) and they differ only in a 5-cell statistic.

## Candidate 1: start memory
A local reader sees a window of 6 cells (12 bits) at one of the 5 phases relative to the block grid. Classifier:
plug-in likelihood ratio on the full 12-bit pattern (add-1/2 smoothing), trained on 16 of 32 starts per ensemble,
accuracy measured on the other 16 (held out, so unbiased). Memory m(t) = max over phases of (accuracy - 1/2);
m(0) = 1/2 by construction. **A1 = 1 - 2 m(256)** (0 = no loss of the start, 1 = the local reader cannot tell).
Null band: 50 label shuffles of the 64 starts, same procedure; band = 99th percentile of m.

## Candidate 2: echo under a local reading
From E_even: run forward T = 128, flip the c-layer bit at the ring centre (a reading costs at least a bit, M3), run
back 128. **A2** = fraction of 5-cell blocks whose coarse value (number of 1s over both layers, 0..10) differs from the
start.

## Candidate 3: coarse-entropy rise
Plug-in entropy H of the 10-bit pattern in 5-cell windows at each phase, from E_even and from E_unif (same sample
size, so estimator bias cancels). Deficit Delta(t) = max over phases of H_unif - H_even. **A3 = 1 - Delta(256)/Delta(0).**

## Damage spreading D
STRESS-001's definition, re-implemented: ring 4096, random start, flip the centre c bit, 512 ticks, fraction of
c-layer cells that differ, mean over 32 seeds.

## Selection checks (the plan's four, made operational here before any outcome)
For each candidate, on seed set A and an independent seed set B:
- **(a) Well-defined:** A finite for every pilot and control rule; across seed sets, max |A_A - A_B| <= 0.10 and
  Spearman(A_A, A_B) >= 0.90 over the pilot rules.
- **(b) Positive control:** for both RCA54 and RCA201, A (set A) is below the A of at least 90% of the non-integrable
  pilot rules. For candidate 1, also: each control's m(256) lies above its null band.
- **(c) Not just damage spreading:** |Spearman(A, D)| < 0.8 over all pilot rules.
- **(d) Affordable:** the projected cost of running the measure on the 100 test classes (15 at radius 1, 85 at
  radius 2, same sizes) is under 4 hours single-threaded on the Mac VM.
The first candidate in the order 1, 2, 3 that passes all four becomes A. If none passes, stop and report.

## Disclosed deviations from the plan's wording
- H_A0 says the controls show A "within the null band". With A1 as defined, an integrable rule keeps its start, so the
  null band applies to memory m, not to A. The contract must restate H_A0 this way.
- "Rules outside the test set" is read as every non-test radius-1 class, not a hand-picked subset.
