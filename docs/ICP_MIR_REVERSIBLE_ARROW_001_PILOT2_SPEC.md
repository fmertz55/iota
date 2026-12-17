# MIR-REVERSIBLE-ARROW-001 — design pilot 2: drift (handedness) memory
Version 0.1, 2026-12-17. Written after pilot 1 (output/minimal_realization/EXPLORE-ARROW-PILOT/NOTES.md, no candidate
passed) and before this candidate was computed on any rule. Same rules as pilot 1: RCA54 (250), RCA201 (5) and the 71
non-test radius-1 classes; no test-set rule is simulated. Code: src/minimal_realization_reversible/arrow_pilot2.py.
Approved in direction by the user ("we should explore the alternative before calling it quits", 2026-12-17).

## Why a new candidate
Pilot 1's starts matched in every conserved density of up to 4 cells. RCA54 then forgot them as fast as chaotic rules:
an integrable rule only remembers what its charges carry. So a start that can separate integrable from chaotic rules
must differ in something the integrable rule conserves and a generic rule does not. **Handedness** does this with no
rule-specific fitting: RCA54 conserves its counts of right- and left-movers separately; a generic reversible rule has
no conserved momentum, so a net drift should relax.

This departs from the plan's wording ("match in the rule's known conserved densities"): the two starts match in every
mirror-symmetric statistic but differ in handed ones. That is the point of the candidate and is disclosed here.

## Start ensembles (common to all rules)
- **E_R (drift right):** p iid uniform; c[i] = p[i-1] XOR n_i with n_i iid Bernoulli(eps), eps = 0.25.
  At eps = 0 this is a pattern shifted one cell to the right between the two time layers: everything drifting right.
- **E_L (drift left):** the exact mirror image: c[i] = p[i+1] XOR n_i.
Both have uniform single-cell densities on both layers and identical mirror-symmetric statistics. Entropy per cell
is 1 + H(0.25) = 1.81 bits (low entropy, as the plan asks).

## Measure (candidate 4, drift memory)
Same reader as pilot 1: a window of 6 cells on both layers (12 bits), plug-in likelihood-ratio classifier, trained on
16 of 32 starts per ensemble, accuracy on the other 16. Starts are translation invariant, so every window position is
used (no phases). m(t) = accuracy - 1/2 at t = 0, 8, ..., 256. **A4 = 1 - m(256)/m(0)** (m(0) depends on eps only,
the same for every rule). Null band: 50 label shuffles, 99th percentile of m(256).

## Diagnostic: handed conserved quantities (computed, not used for selection)
For each rule, the additive conserved densities on windows of up to 4 cells (constraint rows from random rings, as in
STRESS-001's nontrivial_Q). The rule **has a handed charge** if some conserved density has a different expectation
under E_R and E_L; window frequencies under E_R and E_L are computed exactly. A rule with a handed charge is expected
to keep drift memory whether or not it is integrable; this is reported beside A4.

## Selection checks (as pilot 1, with one change, disclosed)
- **(a) Stable:** A4 finite for every rule and max |A4_A - A4_B| <= 0.05 across two independent seed sets.
  *Change from pilot 1:* pilot 1 also required Spearman >= 0.90 across seed sets; that failed for pilot 1's start
  memory because most chaotic rules sit at A = 0.99-1.00, where noise reorders them even though values agree to 0.008.
  A rank test is the wrong stability test for a saturating measure. The Spearman is still reported. The absolute
  bound is tightened from 0.10 to 0.05 to compensate.
- **(b) Positive control:** for both RCA54 and RCA201, A4 (set A) is below the A4 of at least 90% of the non-integrable
  pilot rules (non-linear, D >= 0.01), and m(256) lies above its null band.
- **(c) Not just damage spreading:** |Spearman(A4, D)| < 0.8 over all 71 pilot classes (D from pilot 1).
- **(d) Affordable:** projected test run under 4 hours single-threaded on the Mac VM.
If A4 passes all four it becomes A for the contract. If not, stop and report; a further candidate needs its own spec.
