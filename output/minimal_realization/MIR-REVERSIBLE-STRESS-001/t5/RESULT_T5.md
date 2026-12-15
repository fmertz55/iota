# STRESS-001 T5: independent reproduction, result (2026-12-15)

Contract: docs/ICP_MIR_REVERSIBLE_STRESS_001_CONTRACT.md (v0.1), section T5. The reproducer was a separate agent that
read only the ORDER-001/002/003, SPECIES-001 and BREAK-001/002 contracts, `t5/inputs.json` (species as data, case
inputs) and ten written conventions (state, vacuum, seeding, placement, geometry, readout, comparison, readout times,
ORDER-003 timing/read-back, elasticity v2). It had no access to `src/` or to the expected values
(`t5/EXPECTED_do_not_share.json`, drawn from the stored ORDER-002/003 and BREAK-002 outputs, seed 20261215). Its code and
outputs are in `t5/repro/` (C stepper plus numpy; about 3.5 minutes on 2 cores).

## Verdict: PASS. No disagreement under the contract's definition. C1 not suspended; no claim suspended.
- **Self-checks:** all 862 species in the inputs are exact orbits with the stated velocity and period under the
  independent code; forward then backward steps are exact; V_slot 108/108.
- **Integrable zeros:** RCA54 (250c) 100/100 and RCA201 (5) 100/100 order-blind, no background ever; RCA54
  target-direction movers equal at every readout; reader timing never 'differ'.
- **40 of the 588 (ORDER-003 timing_ok with read-back):** 40/40 agree on order, background-only, timing_ok and any
  read-back; 250/250 (case, gamma) read-back verdicts agree.
- **60 ORDER-002 cases:** 1490 field comparisons over all 300 cases, 15 differ, all in 6 cases (26s 1045, 58s 776,
  58s 1146, 82s 126, 82s 1071, 114s 964). In every one the mover comparison agrees at every readout; the difference is
  at readouts where the stored coarse background words are equal and the independent raw comparison (exact deviation
  up to translation) differs. The contract defines this direction ("coarse equal, raw differs") as **not** a
  disagreement. Field-level agreement including these: 98.99%; case-level: 294/300.
- **Elasticity v2:** stored and independent counts identical for all six rules (250: 200/200, 254: 200/200, 242: 37/200,
  123: 2/200, 146: 146/200, 222: 152/200).

## Two conventions the reproducer had to choose (both resolved as the frozen code does)
1. Reader timing 'none' (no reader-direction mover in either order) counts as equal for timing_ok. ORDER-003's code
   treats both-none as equal; the contract text ("'equal' at all readouts") is ambiguous. **Disclose in the paper:** in
   all 40 sampled read-back cases no reader-direction mover survives, so timing_ok rests on the target-direction movers
   alone. On the literal reading timing_ok would be 0/40.
2. "Deviation-cell count, both layers" in elasticity v2 is the sum over both layers (the code's reading). The union
   reading would score RCA54 at 99/200 and fail BREAK-002's own control.

## Side finding
The finer background comparison finds persistent background-only order in 5 of the 60 sampled ORDER-002 cases that the
coarse readout misses, and persistent order in one more (82s 126). The coarse counts in the paper are lower bounds, as the ORDER-001 contract states.
