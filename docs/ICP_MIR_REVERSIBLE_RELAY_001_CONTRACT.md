# MIR-REVERSIBLE-RELAY-001: does a record's copying fidelity set how long its role lasts? (v0.1)

Status: **decisions and run approved by the user 2026-12-26 (spec "Iota test spec: does carrier fidelity set role
lifetime?", all four decisions ticked; "You are fully approved for the run"). Frozen by the sha256 seal relay1_seal.json
before any relay outcome was computed for a test class. The git tag is to be added by the user.**
Code: relay1.py, relay_engine.cpp. Engine family: rad2.py, fam2.py (FORM-002, unchanged).

## Lay version
A collision leaves a footprint. A passer-by reads it, walks into an empty world and leaves a new footprint there. Repeat.
We measure how much each handover garbles the message, using only the footprints. Then we ask whether that one number says
how long later passers-by can still tell what first happened, whatever kind of footprint it is. Then we let two passers-by
read each footprint and see whether the message lasts longer, as copy number says it should.

## Question (ICP revision, Section 9.1)
"The lifetime of a functional role is set by the per-generation fidelity with which its carrier is re-instantiated."
ICP's own content is that no term for the kind of carrier is needed (H2). H1 alone is ordinary memoryless decay.
H3 can amend the claim from "fidelity" to "fidelity and valence" (number of successors one record writes).

## One handover (relay1.handover)
1. The record alone (travellers cleared, rad2 readout) in an otherwise empty world.
2. One fresh catalogued traveller crosses it for 4000 ticks. The species and directions that come out are the **role** reading.
3. Only the travellers leaving in the onward direction (else the reflected ones) are moved to an empty world.
4. They meet one fresh catalogued target; after 2400 ticks travellers are cleared and the background left is the next **record**.
No cell of the old record is carried over. If nothing comes out, or nothing is left, the next record is empty, and the chain
goes on from an empty world. The two histories (orders AB and BA of the first collisions) get identical draws at each
handover: two distances (24-87), two phases (0-7 vacuum periods), traveller species, target species. A chain ends when the
two records are identical, since every later step is then identical.
**Construction note (for the ledger):** moving travellers into empty worlds is an intervention by hand, outcome-independent,
approved by the user.

## Classes and cases
- **Test set:** the 59 radius-2 symmetry classes with formation F > 0 in FORM-002, one rule each (smallest number).
- **Starting cases:** random grid cases (either side, Delta <= 6000), kept if both orders leave a background at Delta + 1600
  and the two differ up to translation. 192 per class, at most 4000 screened; under 96 usable means "not testable".
- **One copy:** 16 draws per case, up to 24 handovers. Even cases give fidelity, odd cases give lifetime.
- **Two and three copies:** 96 odd cases per class, depth 8, independent draws per copy: is any line still different?

## Measures
- **Fidelity g** = (D4 / D1)^(1/3), D_k = share of chains whose records still differ after handover k (even cases).
- **Role lifetime** = handovers after the second until the role signal is 1/e of its value at the second, log-linear between
  handovers (odd cases); capped at 22 if not reached. **Prediction** = -1 / ln g, same cap. No fitted constant.
- **Prediction for b copies:** x <- 1 - (1 - g x)^b, seven times from 1, then 1 - (1 - g1 x)^b, with g1 = D1.
- **Carrier description** (32 even starting records): width, growth speed over 1600 further ticks alone, growing (> 0.01).
- **Measurable class:** at least 50 differing chains at handover 1 (fidelity half) and at handover 2 (role, lifetime half).

## Validity (any failure: every verdict is "invalid")
- **V_control:** embedded RCA54 leaves no background in any placed case (at least 1000 of 4000 screened).
- **V_same:** the same history run twice never differs. **V_unread:** a traveller that reads nothing gives one identical record.
- **V_err:** at most 1% of chains lost to errors.

## Hypotheses (under 8 classes: "inconclusive")
- **H1:** median over measurable classes of |predicted - observed| / observed <= 0.25.
- **H2:** leave-one-class-out mean absolute error of log lifetime falls by less than 10% when growing, growth speed and log
  width are added to a line in log prediction. Declared power check, reported beside it: the cut that would be seen if growing
  records lasted 1.25, 1.5 or 2 times longer. If fewer than 3 measurable classes are growing, or fewer than 3 are not, H2
  speaks only to speed and width.
- **H3:** with two copies, over measurable classes with 0.5 <= g <= 0.9, survival at depth 8 is closer to the
  fidelity-and-valence prediction than to fidelity alone in at least 75%.
- Descriptive only: three copies; median errors; rank correlations; the per-class table.

## What may be said
- H1 and H2: "within one family of reversible lattices, copying fidelity predicts role lifetime with no term for the kind of
  record." Not "across unrelated carriers", and not "principle": those need text and a living system.
- H1 without H2: the kind of record matters; the cross-carrier claim fails here.
- H3: fidelity alone is not enough, and the ICP claim needs copy number.
- Iota is deterministic and fully known, so nothing here can beat a complete-state model.

## Exposure (disclosed)
- Known for the test classes: O, F, e_sp, D, handedness (FORM-002, ARROW-001). **Not known:** any relay outcome.
- Exploratory relay on the seven radius-1 rules (2026-12-26): why fidelity starts at handover 2, and the sample size.
- Timing runs on 5 test classes printed seconds only; no outcome was printed or kept.
- The starting cases here are broader than the exploratory ones (those needed ORDER-003's background-only read-back).

## Prior art (first read; the repository's prior_art.py gate has NOT been run for this target)
- Longevity, fecundity and copying fidelity as the properties of a replicator: Dawkins 1976, 1982. H3's "valence" is fecundity.
- "Fidelity x reproduction > 1" as a rule for any medium: G. T. Conti, web essay "Information Continuity Theory", 2025-12-31;
  no test reported. The criterion itself is standard branching-process theory.
- Thresholds on noisy trees: Evans, Kenyon, Peres, Schulman 2000. Error threshold: Eigen 1971. Informational closure: Rosas et
  al. 2024. No record-to-record relay in reversible cellular automata was found in two searches.
- So the possible contribution is the measurement and its verdict, not the idea or the mathematics.

## Checks before freezing
- Engine: 23 rules, 300 ticks, 0 mismatches with rad2.step. Readout: 600 states, 4723 travellers, 0 mismatches with rad2.
- Whole relay at radius 1: 728 chains, 0 mismatches with the independent exploratory code. (An earlier comparison found a
  lookup table shared between rules; fixed, and it could not have acted in a run, which opens one rule at a time.)
- Scorer: three synthetic worlds with known answers, all three classified correctly.
