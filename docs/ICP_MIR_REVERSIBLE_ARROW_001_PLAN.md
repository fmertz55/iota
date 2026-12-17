# MIR-REVERSIBLE-ARROW-001 — plan (not a contract)
Version 0.1, 2026-12-16. Approved in direction by the user ("do it", 2026-12-16). Nothing here is frozen. The
contract, with thresholds, comes after step 2 and needs the user's approval before any test-class data are touched.

## 1. Why

The ORDER/BREAK/REACH paper becomes the foundation, and the paper's headline becomes a test of must M2
(docs/ICP_BRIDGE_STATEMENTS.md, Section 3): **an arrow of time appears only where integrability breaks, and it
appears in the same rules that keep records of history.** We test it now, before writing, because a wrong M2 would
change what the paper is about. Either outcome gives a paper: a supported link is the headline; a refuted one is a
pre-registered null on top of a foundation that stands.

**In plain terms.** We found that some grids remember who hit whom first and some don't. The bold claim is that the
grids that remember the past are the same grids in which time gets a direction. We'll seal the prediction first, then
look.

## 2. The claim, made sharp enough to fail

The plain integrable-versus-non-integrable contrast is known physics (integrable systems keep many conserved
quantities and do not thermalise; RCA54 and RCA201 are published integrable rules: Bobenko et al. 1993; Prosen,
arXiv:2106.01292). Reproducing it is a positive control, not the result. **The claim is the link across rules:**
over the same symmetry classes already measured, a rule's order memory O should rise with its arrow strength A, and
this should hold beyond damage spreading D.

**Arrow strength A (to be fixed in step 2).** By P7, an arrow means that a *local* reader loses the starting state.
Candidates, in the order they will be tried:

1. **Start memory (primary candidate).** Two ensembles of low-entropy starts that differ in a higher-order statistic
   but match in the rule's known conserved densities (Hattori–Takesue, as in STRESS-001). A is how fast the best
   classifier on a local window loses the ability to tell the two ensembles apart.
2. **Echo under a local reading.** Run forward T ticks, flip one bit in a reader's window (by M3, a reading costs at
   least a bit), run back T ticks. A is how far the coarse-grained state fails to return to the start.
3. **Coarse-entropy rise.** Block entropy from low-entropy starts, relative to random states in the same conserved
   sector.

**Selection rule, fixed now.** Each candidate is piloted only on rules outside the test set (step 2). The first
candidate in the order above that passes all four checks becomes A:

- **(a) Well-defined:** finite and stable across seeds.
- **(b) Positive control:** it separates RCA54 and RCA201 from a non-integrable pilot rule.
- **(c) Not just damage spreading:** |rho(A, D)| < 0.8 over the pilot rules.
- **(d) Affordable:** it runs within the compute budget.

If none passes, we stop and report.

## 3. Disclosure of data already seen

O (order memory), e_sp (background-blind elasticity) and D (damage spreading) are already known for all 100 test
classes: 15 at radius 1 (STRESS-001) and 85 at radius 2 (FORM-002). The FORM-002 result also reports partial
correlations on D. A is new and has not been computed for any test class. Because D is known and A may relate to it,
the primary hypothesis is stated beyond D.

## 4. Draft hypotheses (numbers to be fixed in the contract)

- **H_A0 controls (known physics):** RCA54 and RCA201 show A within the null band. The null is set by shuffling which
  ensemble each start came from.
- **H_A1 link (primary):** rho(O, A) > 0 over the 85 radius-2 classes, permutation p < 0.01. Radius 1 (15 classes)
  must agree in sign.
- **H_A2 beyond damage (primary):** partial rho(O, A | D) > 0, with a bootstrap 95% CI over classes that excludes 0.
- **H_A3 common cause (secondary):** rho(e_sp, A) < 0, so the arrow, like the records, tracks inelasticity.

**Kill.** If H_A1 or H_A2 is not supported, the link is refuted. The refutation is recorded in
ICP_BRIDGE_STATEMENTS.md Section 4, and the paper's headline reverts to ORDER/BREAK/REACH plus the reported null.

## 5. Steps

1. **You: bridge inventory on the link.** Target ARROW in prior_art/targets.yaml (added 2026-12-16), then triage the
   top 10. This is not a hunt for an unclaimed lane (revised 2026-12-16, guiding light: *caused by the same thing*).
   A published result is a bridge: a known thing our premises must reproduce. It is cited and becomes a reproduction
   target, not a reason to re-plan. The risk to guard against is that the premises do not entail the link, not that
   someone published it.
   **Status 2026-12-17:** run by the user (4,345 papers cached; 419 ranked). First-read verdicts on the top 10 are in
   triage.yaml (claude-first-read, to be confirmed by DC): no "same" or "generalizes". The closest are Ebtekar 2021
   (arrow of time from a coarse view of one chaotic reversible partitioned CA: differs) and Richards 2025 (bijective
   dynamics cannot make distinctions persistently operative without coarse-graining: differs, a conceptual
   counterpoint). Bridges to reproduce: Takesue 1987/1989 (which reversible CA thermalize).
2. **Design pilot (outcome-free).** Build candidates 1–3 on the radius-r engine (rad2.py). Pilot them on RCA54, RCA201
   and radius-1 classes outside the 15 testable ones. Apply the selection rule and report.
   **Status 2026-12-17:** pilot 1 (candidates 1–3): none passed; RCA54 forgets matched starts locally (a bridge:
   Klobas & Bertini 2021). Pilot 2 (candidate 4, drift memory; user: "explore the alternative before calling it
   quits"): passed all four checks; it is A. output/minimal_realization/EXPLORE-ARROW-PILOT/NOTES.md.
3. **Contract and lay version.** Write ARROW-001 with the chosen A, starts, window, T, seeds and thresholds. You review
   it and approve.
   **Status 2026-12-17:** draft v0.1 at docs/ICP_MIR_REVERSIBLE_ARROW_001_CONTRACT.md, smoke-tested on controls only.
4. **Foundation checks, in parallel:**
   - **SIZE-001** (own small contract): rerun the order measure at 2N and 4N on a fixed subset of classes.
   - **RCA201 integrability:** published (Bobenko et al. 1993; Prosen 2021). Check that our second-order 5 is their
     rule 201 and cite it.
   - **Worked collision:** one collision shown step by step, AB against BA, beside RCA54.
5. **You: seal, commit, tag, run.**
6. **Verdicts and paper:**
   - apply the frozen rules;
   - restructure paper_order/OUTLINE_PRE.md around M2;
   - add a table of every pre-registered hypothesis and its verdict, nulls included;
   - Zenodo DOI for the frozen tags.

## 6. Companion tests and order of work (revised 2026-12-17)

The edge map (docs/ICP_IOTA_EDGES.md) adds companions from the same one-cause hypothesis:

- **M5 (proof, done):** no possibility persists without a carrier. The first EDGE-NU design turned out to be an
  accounting identity under P3 and P5, so it is a theorem, not a test (docs/ICP_BRIDGE_STATEMENTS.md, M5).
- **Redundancy:** already measured descriptively in REACH-002 and SHADOW-009 (re-mined in
  output/minimal_realization/EXPLORE-REDUND/). Its cross-rule form is folded into WINDOW-001.
- **WINDOW-001:** record lifetime, reach and redundancy peak at intermediate mixing, and are scrambled into joint
  correlations at high mixing.

**Order of work:**

1. ARROW-001: bridge inventory, pilot, contract, run.
2. WINDOW-001, once a rule family spanning damage spreading is found.

All follow the same discipline: outcome-free pilot, contract with lay version, the user's approval, seal, run.

## 7. Prior-art command (your Mac, from ~/iota)

    source prior_art/.prior_art_env
    .venv/bin/python scripts/prior_art.py sweep -t ARROW --sources openalex arxiv
    .venv/bin/python scripts/prior_art.py snowball -t ARROW --sources openalex
    .venv/bin/python scripts/prior_art.py report -t ARROW
