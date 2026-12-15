# T5 independent reproduction: notes

Written only from `/home/claude/t5/spec/*.md`, `/home/claude/t5/inputs.json` and the task's definitions 1-10.
I did not read or import any other code.

## Files
- `ca.c` / `libca.so`: forward/backward stepper on a byte array ring (gcc -O3, called through ctypes).
- `core.py`: vacuum, seeding, placement, orbit test, clustering, mover erasure, comparisons.
- `cases.py`: AB/BA cases, touched, ORDER-003 timing and read-back, elasticity v2.
- `selfcheck.py` -> `selfcheck.json`; `test_basic.py`; `vslot.py`; `main.py` + `runner.py` (2 workers) ->
  `raw_cases.json`, `raw_elastic.json`; `finalize.py` -> `results.json`.

## Implementation choices
- Step: (p,c) -> (c, f(c) xor p). Inverse: (p,c) -> (f(p) xor c, p). Ring N = 32768. f(l,c,r) = bit 4l+2c+r of w.
- Vacuum: V0=V1=0, V[n+2] = f(V[n+1],V[n+1],V[n+1]) xor V[n]; pv = smallest k>=1 with (V[k],V[k+1])=(0,0).
  pv: 147, 201 = 4; 5, 123 = 3; all silent rules (22, 26, 58, 82, 114, 250, 254, 242, 146, 222) = 1.
- Seeding: bits 0-7 of the seed flip p cells x..x+7, bits 8-15 flip c cells, XORed onto (V[k], V[k+1]) with k = the
  species' phase. That is the object's state at time tau (asserted tau = phase mod pv).
- Placement: each object is evolved alone on its own 32768 ring back from tau to 0 (computed at a reference position and
  rolled to x, exact by translation invariance). Its time-0 deviation (both layers) is XORed onto the time-0 vacuum.
  Extent = [first, last] deviating cell. Invalid iff two extents are at distance <= 4 cells (distance = gap between
  the intervals). Ambiguity ("within 4 cells": <= 4 or < 4) does not matter here: the smallest distance in any case,
  read-back world or elasticity collision was 17.
- Readout deviation code = (p xor V[T mod pv]) | ((c xor V[T mod pv + 1]) << 1). Clusters = runs of deviating cells,
  split only where >= 3 vacuum cells separate them (handled cyclically).
- Orbit test: a cluster of width <= 16 is cut out (the 2-cell margin is vacuum by construction) and placed on a
  1024-cell vacuum ring at the same vacuum phase; evolved up to 240 ticks; the first t with t = 0 mod pv at which the
  whole two-layer deviation equals the original pattern translated is the period; the translation is the shift.
  Species identity = the set over one period of (absolute vacuum phase mod pv, translation-normalised two-layer
  pattern), hashed. (For pv = 1 this is just the set of patterns.) Movers: shift != 0; erased with a 2-cell margin.
  Still oscillators, wide (>16) clusters and non-orbits stay in the background.
- Movers equal iff the multisets of (species, direction) are equal. Background equal iff both empty, or the full
  32768-cell two-layer code arrays (movers erased) are cyclic translates of each other (exact, via bytes in doubled
  bytes). Differ = movers differ or background differs; background-only = movers equal and background differs.
- Readouts: Delta + 1600, Delta + 2400, Delta + 3200 (read-back: 2 Delta + 1600, + 2400, + 3200).
- touched_AB: code(AB world at Delta+1600) != code(X + alpha in slot 1) xor code(beta alone from slot 2), cell by
  cell, both layers; touched_BA the same with the readers swapped; touched = both.
- Also reported (not requested): written_persistent (background present in both orders and different at all 3
  readouts) and gate_persistent (background present in exactly one order at all 3 readouts).

## ORDER-003 conventions
- Target direction = -side, reader direction = +side (asserted for every species used: sign(v_X) = -side,
  sign(v_alpha) = sign(v_beta) = side).
- tdir_ok at a readout: sorted (species, leftmost deviating cell) of target-direction movers equal in AB and BA.
  A stricter variant that also requires the same orbit-phase pattern gave identical results in all 300 cases.
- Reader timing: 'none' if no reader-direction movers in either order; 'unassessable' unless both orders have
  exactly one alpha-species and one beta-species reader-direction mover (or none); otherwise each reader's
  displacement is computed relative to its own free flight from the slot it was launched from (alpha: slot 1 in AB,
  slot 2 in BA; beta: slot 2 in AB, slot 1 in BA), as (j, delta): the interacted cluster equals the free cluster
  advanced j ticks (j in [0, P), j = 0 mod pv) and translated by delta. 'equal' iff both readers' (j, delta) agree in
  AB and BA. A simpler variant (leftmost-cell difference only) gave identical results in all cases.
- **Ambiguity (material): does reader timing 'none' count toward timing_ok?** The contract says timing_ok needs
  reader timing 'equal', but it also lists 'none' as assessable and excludes only 'unassessable' cases. In all 40
  read-back cases no reader-direction mover survives at any readout (rt = 'none' at all 120 readouts), and the
  target-direction movers are equal at every readout in all 40. So:
  - `timing_ok` (reported, 'none' counts as passing): 40/40.
  - `timing_ok_literal_equal_only`: 0/40.
  The caller must decide which reading the contract intends; the per-readout statuses are in `reader_timing`.
- Read-back: gamma = every species of the rule with sign(v) = side (gamma may equal alpha or beta), slot 3 = slot 1
  translated by 2g (seeded at time gamma.phase + 2 Delta at X0 - side*d + 2 v_X Delta). Gamma touched in an order iff
  code(world with gamma at 2 Delta + 1600) != code(same world without gamma) xor code(free gamma). Read-back iff touched
  in both orders and the (species, direction) mover multisets of AB+gamma and BA+gamma differ at all three readouts.
  All gamma worlds passed placement.

## Elasticity v2
World = X (tauX at X0) + alpha (slot 1: alpha.phase at X0 - side*d), read at T. Elastic iff no background and, for
each direction, the summed mass of the mover clusters moving that way equals the mass of the corresponding free
incoming object (X for -side, alpha for +side) evolved alone to T.
- **Ambiguity: "number of deviating cells (counting both layers)".** Primary reading: sum of set bits over both layers
  (p-deviation count + c-deviation count). Alternative: number of cells deviating in either layer. This matters:
  b250 200/200 (sum) vs 99/200 (union); b123 2/200 vs 7/200; other rules identical. The sum reading is the one
  consistent with the BREAK-002 pre-freeze check (250: 30/30) and V_C (elasticity >= 0.95 for 250).
- n_el in results.json = number of evaluated (valid) collisions; all 1200 were valid.

## Self-checks
- Stepper: one forward step equals a direct numpy formula; forward 137 then backward 137 returns the random start
  exactly (rules 147, 22, 250, 123).
- Species: all 862 species listed in inputs.json (15 rule labels) are exact orbits under this implementation, each with
  exactly the stated v and P, seeded at the stated phase. No failures. Within each rule all species ids give distinct
  orbits.
- V_slot: X + reader in slot 1 at t = 1600 vs X + reader in slot 2 at t + Delta, translated by v_X Delta: identical cell
  by cell (both layers) in 108/108 checks (first 6 cases of each of 9 rule labels, both readers).
- Integrable control 250c (100 cases): all valid and touched, zero order at any readout, no background ever,
  target-direction movers equal at every readout in all 100, reader timing never 'differ' (51 equal, 249
  unassessable readouts: readers leave as other packet species).
- Read-back cases: all 40 reproduce as persistent background-only (they were selected that way upstream).

## Other ambiguities resolved
- "Readout times Delta + 1600, 2400, 3200" read as Delta + {1600, 2400, 3200}.
- Background comparison follows definition 7 (exact deviation up to global translation), which is finer than the
  contracts' coarse INVENTORY words; a finer comparison can only find more background differences.
- Mover position = leftmost deviating cell of the cluster (either layer).
- Clusters touching both ring ends are merged across the wrap (never happened).
