# EXPLORE-ARROW-PILOT — ARROW-001 design pilot (plan step 2): result

2026-12-17. Spec: docs/ICP_MIR_REVERSIBLE_ARROW_001_PILOT_SPEC.md (written before any arrow measure was computed).
Code: src/minimal_realization_reversible/arrow_pilot.py. Data: pilot_rules.json (73 rules, both seed sets, all
memory curves). Run on the Mac Claude Science VM, 7.0 min. No test-set rule was simulated.

## Verdict: no candidate passes. Per the plan's selection rule, stop and report.

| Check | Candidate 1, start memory | Candidate 2, echo | Candidate 3, coarse entropy |
|---|---|---|---|
| (a) stable across seed sets (max diff <= 0.10, Spearman >= 0.90) | **fail**: max diff 0.008, Spearman 0.851 | pass: 0.0004, 0.992 | **fail**: 0.005, 0.886 |
| (b) controls below >= 90% of 32 non-integrable rules | **fail**: RCA201 0.767 (96.9% above), RCA54 0.993 (87.5% above) | **fail**: RCA54 (28.1% above) | **fail**: RCA54 (62.5% above) |
| (b, cand. 1 only) control memory m(256) above its null band | RCA201 0.116 > 0.041; **RCA54 0.0035 < 0.0040** | | |
| (c) \|rho(A, D)\| < 0.8 over 71 pilot classes | **fail**: 0.837 | **fail**: 0.981 | **fail**: 0.895 |
| (d) projected test run < 4 h | pass: about 0.1 h | pass | pass |

Numbers from the scoring cell on pilot_rules.json. 71 pilot classes (9 linear); 32 non-integrable (non-linear,
D >= 0.01).

## What it shows (plain)
- **RCA54 forgets as fast as the chaotic rules.** A 6-cell reader tells the even-parity and odd-parity starts apart
  perfectly at tick 0, at 0.013 above chance by tick 8, and at chance (inside the null band) from tick 32 on.
  RCA201 keeps a steady 0.10-0.12 at every time out to 256.
- **Every candidate is mostly damage spreading.** Echo is damage spreading by construction (rho 0.98). Start memory and
  coarse entropy are not much better (0.84, 0.89); rules with D below 0.001 keep part of the start, rules with larger
  D lose almost all of it.
- **Check (a) fails for a technical reason worth knowing.** Absolute agreement across seed sets is excellent (max
  difference 0.008), but most chaotic rules sit at A = 0.99-1.00, where seed noise reorders them. The Spearman
  threshold was the wrong stability test for a measure that saturates. It is recorded as a fail; not re-scored.

## Reading (inferred, not tested)
Integrability keeps the start's information, but in RCA54 it leaves in left- and right-movers that separate
ballistically, so a reader standing in one place loses it as fast as in a chaotic rule. Under P7 (what you can
observe is what you can read from where you stand), an integrable rule can show an arrow. That cuts against the first
clause of M2 as stated ("an arrow appears only where integrability breaks") for this kind of local reader. It does not
test the second clause (same rules as the records), because no A was selected. The test was one start statistic (a
5-cell parity), one window size (6 cells) and one horizon (256): a different start statistic tied to RCA54's own
charges could behave differently. A new candidate would be a new pilot, not a re-score of this one.

---

# Pilot 2 — drift (handedness) memory: result

2026-12-17. Spec: docs/ICP_MIR_REVERSIBLE_ARROW_001_PILOT2_SPEC.md (written after pilot 1, before this candidate was
computed). Code: src/minimal_realization_reversible/arrow_pilot2.py. Data: pilot2_rules.json. Same 73 rules, 3.6 min on
the Mac VM. No test-set rule was simulated.

## Verdict: candidate 4 (drift memory, A4) passes all four checks. Under the selection rule it becomes A.

| Check | Result |
|---|---|
| (a) stable: max \|A4_A - A4_B\| <= 0.05 | pass: 0.009 (Spearman across sets 0.913, so pilot 1's dropped rank test would also have passed) |
| (b) controls below >= 90% of 32 non-integrable rules, memory above null band | pass: RCA201 A4 = -0.018 (100% above), m(256) 0.296 > 0.109; RCA54 A4 = 0.072 (96.9% above), m(256) 0.270 > 0.090 |
| (c) \|rho(A4, D)\| < 0.8 over 71 pilot classes | pass: 0.673 |
| (d) projected test run < 4 h | pass: about 0.05 h |

## What it shows (plain)
Start the grid drifting right, or start it as the exact mirror image drifting left. A reader standing in one place
6 cells wide can tell which at tick 0 (0.29 above chance). Under RCA201 it still can at tick 256 (0.30); under RCA54
almost as well (0.27). Under almost every chaotic rule it can't: 31 of the 32 non-integrable pilot rules forget more
than RCA54 does. Integrable rules keep which way the world was moving; non-integrable ones lose it. That is the
positive control pilot 1 lacked.

## Caveats to carry into the contract
- **Damage spreading is still a strong partner.** rho(A4, D) = 0.673 passes the 0.8 bar, but among the 62 non-linear
  pilot rules it is 0.808 (reported only, not a check). The contract's primary hypothesis must stay stated beyond D,
  as the plan already does.
- **Rule 133 is an exception to watch.** It spreads damage (D = 0.044), has no handed charge on windows of up to 4 cells,
  yet keeps the drift (A4 = 0.027). Either it has a handed charge of larger support, or it is integrable and not
  known to us. Worth one look before the contract.
- **RCA201 has no handed charge of up to 4 cells** (19 non-trivial conserved densities, none handed at that size) yet keeps
  the drift perfectly. Its memory must ride on charges of larger support. A4 measures what the rule conserves, not
  what our 4-cell charge census sees.
- **Handed charges are rare among chaotic rules** (1 of 32 non-integrable pilot rules), so the separation is not just
  "has a small handed charge".
- **The label-shuffle null is inflated when real memory is present** (null99 about 0.09-0.11 at the controls, because
  shuffled groups still differ in their R/L mix). It is conservative for the controls; the contract should state the
  null for H_A0 as a shuffle at the late time, as here.
- **Check (a) was changed** after pilot 1 (absolute agreement <= 0.05 instead of rank agreement); disclosed in the spec.
  On these data the old rule would also have passed.

## Disclosed
- The spec's re-reading of H_A0 (null band on memory, not on A) and "outside the test set" = every non-test class.
- D here is a re-implementation of STRESS-001's definition with its own seed; it is used only within the pilot.
