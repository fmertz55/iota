# MIR-REVERSIBLE-ARROW-001: does the arrow of time live in the same rules that keep records of history? (v0.1)

Status: **approved by the user 2026-12-17 ("OK, let's do it"); frozen at tag `mir-reversible-arrow-001-v0.1-frozen`. No arrow value has been computed for any test class.**
Plan: docs/ICP_MIR_REVERSIBLE_ARROW_001_PLAN.md. Pilots: output/minimal_realization/EXPLORE-ARROW-PILOT/NOTES.md.
Code: src/minimal_realization_reversible/arrow1.py (imports arrow_pilot.py and arrow_pilot2.py unchanged; statistics
from stress1_verdicts.py unchanged). Tag on freezing: `mir-reversible-arrow-001-v0.1-frozen`.

## Question (must M2, docs/ICP_BRIDGE_STATEMENTS.md)
Records of history and the arrow of time share one cause. Across rules, the rules that remember the order of collisions
(order memory O) should be the same rules in which a local reader loses the direction the world started moving in
(arrow strength A), beyond what ordinary damage spreading D explains.

## Arrow measure A (selected by the pilots, outcome-free)
Pilot 1 tried the plan's three candidates; none passed (the integrable control RCA54 forgets a start that matches all
its charges as fast as chaotic rules do: a bridge to Klobas & Bertini 2021, exact local relaxation to Gibbs states in
Rule 54). Pilot 2's candidate passed all four selection checks and is A:
- **Starts:** E_R: p iid uniform, c[i] = p[i-1] XOR n_i, n_i ~ Bernoulli(0.25) (drifting right); E_L its exact mirror
  image. Ring 20480 cells, 32 starts per side, seed sets A and B (arrow_pilot2.drift_starts, seed 20261217).
- **Reader:** a window of 6 cells on both layers; plug-in likelihood-ratio classifier trained on 16 starts per side,
  accuracy on the other 16; m(t) = accuracy - 1/2.
- **A = 1 - m(256)/m(0)** (0: the reader still tells left from right; 1: it cannot). Set A is primary; set B is for
  stability only. Per class, A is the mean over the class's testable rules (as O, D and e_sp were).
- Radius 2 uses the same starts and reader; only the update reads 5 cells (index as rad2.py).

## Rules
- **Controls:** RCA54 (second-order 250), RCA201 (5), RCA54 embedded at radius 2 (fam2.BASE).
- **Test set:** the 100 classes already measured: 15 radius-1 classes (24 rules, STRESS-001 per_rule) and 85 radius-2
  classes (103 rules, FORM-002 per_rule). O, D and e_sp are taken from the stored RESULT.json files, not recomputed.

## Validity (all must pass, else every hypothesis is inconclusive)
- **V_rep:** the radius-1 controls reproduce pilot 2's stored values (pilot2_rules.json) within 1e-9.
- **V_ctrl (= H_A0, known physics, restated):** for each of the 3 controls, m(256) lies above the 99th percentile of 50
  label shuffles at t = 256. (The plan put the controls' *A* in the null band; with A defined as memory lost, the null
  band belongs to the memory m. The shuffle null is conservative when memory is present.)
- **V_stab:** max |A_setA - A_setB| <= 0.05 over all 130 rules.
- **V_fin:** A finite everywhere. **V_cls:** rules collapse onto exactly the stored 15 and 85 classes.

## Hypotheses (85 radius-2 classes primary; radius 1 must agree in sign)
- **H_A1 link (primary):** Spearman rho(O, A) > 0 with permutation p < 0.01 (stress1_verdicts.perm_p, 10^5
  permutations, two-sided, seed 20261217), **and** rho(O, A) > 0 over the 15 radius-1 classes.
- **H_A2 beyond damage (primary):** partial Spearman rho(O, A | D) > 0 with the 95% bootstrap interval (B = 4000 class
  resamples) entirely above 0.
- **H_A3 common cause (secondary):** rho(e_sp, A) < 0 with permutation p < 0.01 (the arrow, like the records, tracks
  inelasticity).
- **Descriptive (no verdict):** rho(A, D) and rho(O, D) at radius 2; partial and rho(e_sp, A) at radius 1; pooled
  100-class rho(O, A) and partial.

**Kill.** If validity passes and H_A1 or H_A2 is not supported, the link is refuted: recorded in
ICP_BRIDGE_STATEMENTS.md Section 4, and the paper's headline reverts to ORDER/BREAK/REACH plus this pre-registered null.

## What the paper may say
- H_A1 and H_A2 supported: "the rules that record the order of events are the rules in which a local reader loses
  the direction of the start, beyond damage spreading" (M2's link, at radius 1 and 2).
- H_A3 adds "both track inelasticity". Any failure is reported as a pre-registered null with its numbers.
- In every case: integrable rules can show an arrow to a local reader for starts that match their charges (pilot 1;
  Klobas & Bertini 2021). So M2's first clause is restated: the arrow that separates integrable from non-integrable
  rules is the loss of what integrable rules conserve (here, handedness), not the loss of any start.

## Exposure (disclosed)
- Known for all 100 test classes: O, e_sp, D and FORM-002's partials on D (the reason H_A2 is primary).
- Known from the pilots (71 non-test radius-1 classes): rho(A, D) = 0.673 (0.808 among non-linear rules), so D is a
  strong partner of A. Ties among chaotic rules near A = 1 are broken by seed noise, which can only weaken rho(O, A).
- Rule 133 (non-test) keeps drift memory to 2048 ticks with no handed charge up to 5 cells: an integrable candidate not
  in the published classification. Not used here; flagged for follow-up.
- Not known: A for any test class.

## Run (the user seals, commits, tags and runs)
Smoke test 2026-12-17 (controls only): pilot 2 reproduced bit-exact on a second machine; radius-2 control 4.7 s per
seed set. Estimated total about 20 minutes. First put pilot_rules.json and pilot2_rules.json into
output/minimal_realization/EXPLORE-ARROW-PILOT/ (pilot2_rules.json is sealed).

    cd ~/iota && P=/Users/douglasclark/.claude-science/conda/envs/python/bin/python && \
    $P src/minimal_realization_reversible/arrow1.py digest > specs/icp_minimal_realization_reversible/arrow1_seal.json && \
    git add docs/ICP_MIR_REVERSIBLE_ARROW_001_*.md src/minimal_realization_reversible/arrow*.py \
        output/minimal_realization/EXPLORE-ARROW-PILOT specs/icp_minimal_realization_reversible/arrow1_seal.json && \
    git commit -m "ARROW-001: pilots, contract v0.1, code, seal" && git tag mir-reversible-arrow-001-v0.1-frozen && \
    mkdir -p output/minimal_realization/MIR-REVERSIBLE-ARROW-001 && \
    caffeinate -dimsu $P src/minimal_realization_reversible/arrow1.py run > output/minimal_realization/MIR-REVERSIBLE-ARROW-001/run.log 2>&1 && \
    $P src/minimal_realization_reversible/arrow1.py verdicts >> output/minimal_realization/MIR-REVERSIBLE-ARROW-001/run.log 2>&1

## Lay version
We found earlier that some grid worlds remember who hit whom first and some don't. The bold idea is that the worlds
that remember the past are the same worlds in which time gets a direction.

To test it we need a fair way to see "time getting a direction". Our first try failed in an instructive way: even the
perfectly orderly world forgot where it started, because its tidy particles carry the information away in two
directions at once, and someone standing in one spot can't see it any more. Physicists have proved this happens in
that world, so it was the right answer, just not a useful measuring stick.

The second try works. We start each world with everything drifting to the right, or the exact mirror image drifting to
the left, and ask a reader standing in one place, seeing six cells, whether it can still tell which way things were
moving after 256 ticks. Orderly worlds keep that memory; messy worlds lose it. That loss is our arrow of time.

Now the test, written down before we look: across the 100 kinds of worlds we have already measured, do the worlds that
remember collision order most also lose the left-right memory most, and does that still hold after we allow for how
messy each world is in general? If yes, records and the arrow of time share a cause. If no, we say so, and the paper
stands on its foundation with a reported null.
