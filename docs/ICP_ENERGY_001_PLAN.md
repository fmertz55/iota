# ENERGY-001 — Does persistent organization produce transferable potential?

**Prospective test plan / handoff to Claudine — 2027-01-01, v0.1.**  
**Status:** proposed, not frozen, not run. No new experimental outcomes have been inspected in preparing this plan. Douglas approves the executable contract before the outcome stage is opened. This document authorizes no rule change, no parameter fitting, and no physical interpretation by fiat.

## 1. In plain language

We have demonstrated that information can persist after an interaction and that two coherences can hold together. Those are different achievements. The next question is whether the formation of a persistent organization also produces a quantity that can be handed to something else, and recovered when the organization is undone.

Imagine three travelers. Two arrive independently and become a held pair; the third goes away. Does the departing traveler carry the difference between the ticking of the independent travelers and the ticking of the pair? Can another encounter undo the pair and consume that same difference?

The third traveler is not a battery we invent for the test. It is a coherence made of the same node slots, obeying precisely the same rule. No energy field, energy budget, new clock, extra storage or imposed potential is allowed.

If a pair merely forms, or the third traveler changes direction, that is not enough. If a quantity measured independently of the capture event predicts the amount gained by the departing traveler, and a reciprocal encounter can consume it, we have a candidate bridge from informational organization to energy-like behavior. It would still be a result in this particular construction, not proof about our physical universe.

**My pick:** establish possible channels first; then test capture and release with three coherences in the unchanged node-only QCA. If the channels do not exist, report that result. Do not fix the rule to get the desired answer.

## 2. What is already known and what is not

| Parent | Relevant evidence | Boundary |
|---|---|---|
| [MIR-REVERSIBLE-BUDGET-001](../output/minimal_realization/MIR-REVERSIBLE-BUDGET-001/RESULT.md) and [write-up](BUDGET_LINE_WRITEUP_2026-11-09.md) | Whole records at zero measured window-2 budget in 8/14 pairs and zero full extracted window-3 budget in 7/14; 11 additional pairs in rules without nontrivial additive invariants through window 4. Aggregate budget cannot encode contact offset within an outcome/species class. | Does not imply all conceivable energy observables vanish, or that a signed zero total excludes internal structure. Classical second-order CA, not the QCA. |
| [GOLD-001](../output/quantum_gold/GOLD-001/RESULTS.md) / [QP-001](../output/quantum_gold/QP-001/RESULTS.md) | Earlier gravity-notebook and pocket constructions; QP-001 push-resistance tracked total ticking but drift did not. | Retired notebook, hand-set slope, mean-field and supplied vacuum pieces must not return. |
| [QP-002](../output/quantum_gold/QP-002/RESULTS.md) | 495 tested held-pair settings passed; clock law verified; size fit. | Exact two-coherence sector, empty vacuum. Prepared held eigenstates are not independently arriving coherences captured in an encounter. |
| [EXPLORE-QP-3](../output/minimal_realization/EXPLORE-QP-3/NOTES.md) | Filled-vacuum rule unchanged; observed mixing and persistence of global conserved counts, no held single extra slot or stable local shadow in tested cases. | No demonstrated quantum shadow in the same substrate as QP-002's held pairs. |
| [Construction ledger v0.3](ICP_CONSTRUCTION_LEDGER.md) | P1–P7, especially P3 (no hidden storage), P4 (no physics-driven rule selection), P5–P6 (reversible/unitary rule), P7 (local reader). | The Dirac node and both-full phase are counted outcome-chosen pieces; Section 9 re-derivation is open. Results here establish conditional sufficiency, not derivation from the premises. |

A conservation law is not necessarily energy. The classical BUDGET result is a reason **not** to identify an amount of record bits with an amount of energy. It does not establish that every organized record has zero energetic potential.

## 3. Research question and hypotheses

**Question:** Can the unchanged rule support spontaneous formation of a held informational organization whose independently measured change in clock spectrum is transferred to another coherence, and the reverse process in which the held organization is separated?

**Null H0:** Within eligible, predeclared scattering channels, the receiver's outgoing clock/propagation changes cannot establish a nontrivial transferable potential associated with formation of a held pair, beyond ordinary scattering, conserved counts, finite-size effects or the identities of a discrete unitary spectrum.

**H1 (capture):** Three initially separated free coherences, prepared entirely in the existing degrees of freedom, produce an outgoing held pair plus a separated free coherence with non-negligible probability under autonomous forward ticks.

**H2 (transfer):** For the capture channel, independent calibration of free and held clock branches predicts a nonzero change of the receiver's clock spectrum. Measured outgoing receiver spectrum, pair spectrum and independently resolved propagation momenta agree with the predicted channel and close the balance. This must be more than a global eigenphase invariant or a residual defined to force closure.

**H3 (release):** Independently prepared held pair plus free coherence, in a predeclared eligible reciprocal channel, evolves forward under the same rule into three separated free coherences. The same spectral difference is supplied/redistributed with the reciprocal sign, within the predeclared uncertainty. An adjoint round trip is a validity control, not H3.

**H4 (local readout):** The captured pair and the transferred receiver change can be distinguished from matched controls through bounded-region, operationally accessible observations. At minimum show a local signature and its dependence on the encounter. Full-state tomography or a global projector alone is not a reader and does not satisfy P7. A later legitimate local reader must itself obey the rule.

**H5 (transportability):** The preregistered calibration and detector predict the outcome in held-out eligible input families without retuning branches, gates, thresholds, constants or selection rules.

**Separate later hypothesis H-SHADOW (not part of the primary verdict):** A genuinely persistent, locally readable interaction record in the same substrate can store or mediate such potential. This is the hypothesis needed to connect ICP's shadow results to the energy-like result. A held pair alone cannot establish it.

## 4. The rule is fixed — hard guardrail

Use the frozen QP-002 rule, tag `qp-002-v0.1-frozen` (commit `f8f8940`), contract [ICP_QP_002_CONTRACT.md](ICP_QP_002_CONTRACT.md), implementation [qp002.py](../src/quantum_gold/qp002.py).

- 1D periodic ring of N nodes; node x has two existing slots R_x and L_x.
- Edge exchange on (L_x, R_{x-1}): the single-occupation block is [[-i mu, n], [n, -i mu]], with n = sqrt(1 - mu²). Empty and both-full edge states are unchanged.
- On-node exchange swaps R_x and L_x; both-full phase is exp(i theta). Empty state unchanged.
- One tick is exactly the original edge layer followed by the original on-node layer.
- Use the same hard-core slot convention (no inserted fermionic sign); same constants, phases, boundary convention, schedule and vacuum as the frozen rule.
- Extend the **representation** to the exact three-occupation sector by applying those same local gates. This is not a new dynamical law. Three coherences are an initial configuration, not a new degree of freedom.
- All preparations occur at tick zero; after that, only autonomous U ticks. No injection, resetting, erasure, carrier deletion, forced kick, postselection-driven evolution, local gate pulse, external slope, bath, notebook, hidden state, fields or supplied energy.
- Analysis projectors/reduced states are readouts only, never feedback into evolution. Do not assign an energy variable as part of the node state or impose an energy conservation law.
- Constants mu and theta already exist in the ledger and were not derived from the premises. This plan introduces no additional rule constant. Numerical resolutions, ring sizes, preparation widths and analysis tolerances are experimental choices, not substrate parameters; list them and seal them.

Characterize the six previously frozen QP-002 LAW combinations (mu in {0.35, 0.65}, theta/pi in {0.3, 0.6, 0.8}) without changing them. The nine existing SIZE combinations are optional predeclared refinement/characterization, not a rescue cohort. No search for the best theta or mu. A finding at one setting is not a universal law.

Keep existing simulation source, contracts and tags unchanged. Proposed new analysis implementation: `src/quantum_gold/energy001.py`; new test/output directory only. Any proposed change of rule is outside ENERGY-001 and requires a separate decision and ledger entry.

## 5. Candidate quantitative bridge (no energy put in by hand)

Use a signed phase per tick (radians/tick), defined from a one-tick eigenvalue lambda = exp(-i omega). Label branches continuously from the independently calibrated spectrum. The clock magnitudes in the QP-002 result are not by themselves signed quasi-energy. Do not assume E = h-bar omega in physical units or assign a physical tick duration.

For isolated free coherences the existing one-coherence dispersion is:

```text
cos omega_1(k) = sqrt(1 - mu^2) cos k
```

For the tracked held-pair branch, QP-002 verified:

```text
cos omega_B(K) = (1 - mu^2) cos K - mu^2 cos theta
```

For two positive-frequency free coherences at rest versus the corresponding positive held branch at rest, 0 < mu < 1 and 0 < theta < pi:

```text
omega_FF(0,0) = 2 asin(mu)
omega_B(0)    = 2 asin(mu cos(theta/2))
Delta_0       = 2 asin(mu) - 2 asin(mu cos(theta/2))
```

The positive difference is a **candidate** binding clock gap, not an independently established energy or a proof that the pair is a stable bound channel against every branch. In particular, do not use this special rest-case formula to predict an arbitrary moving encounter. The actual scattering comparison must include all signed branches, lattice quasi-momenta, accessible symmetry sectors, packet widths and phase periodicity.

For an asymptotic channel 1 + 2 + 3 -> B + r, the test is:

```text
k1 + k2 + k3   = K_B + k_r               (mod 2 pi)
omega1 + omega2 + omega3 = omega_B + omega_r (mod 2 pi)

Delta_bind = omega1 + omega2 - omega_B
Delta_recv = omega_r - omega3
```

In a common independently chosen unwrapped branch, Delta_bind = Delta_recv. The signs can differ from the rest example; the sign and magnitude for each test must be recorded before collision outcomes. At minimum test phase products on the unit circle, not arbitrary choices of multiples of 2 pi. If there is no unambiguous common branch, report a modular phase balance only: no claim of an additive energy-like potential. There is no assumed distinguishable particle identity; 'receiver' means the separated outgoing free channel matched to the declared initial channel by geometry, spectra and symmetries. If assignments are ambiguous, report them and do not pick whichever produces closure.

## 6. Sequence of work and freeze gates

### Stage A: calibration and kinematic feasibility (no capture/release outcomes)

1. Reproduce the frozen QP-002 validity controls and parent clock laws on the tagged source. Check the exact three-occupation gate lift against an independently implemented full circuit at small N. Never import a modified gate to make a channel work.
2. Calibrate signed one-coherence bands from U1, group propagation from free packets, and pair branches from U2. Identify held candidates by localization and finite-size scaling **without using proximity to the predicted clock law to select the state**; compare the law afterwards. Enumerate any other localized branches (including the known edge-held candidate). Track degeneracies/subspaces, and do not treat near-degeneracy as a unique eigenvector.
3. At each of the six declared parameter settings, enumerate the allowed 3-free and held-plus-free channel combinations in fixed total quasi-momentum/occupation and applicable symmetry sectors. Include the two-tick staggered colour charge C (one-tick sign flip), all signed branches and one-tick phase checks; using U² alone would alias phases. Use deterministic momentum meshes with a predeclared refinement criterion. Enumerate all admissible channels and report closed channels too.
4. A channel is eligible only if it provides compatible in/out momentum, clock and conserved-count support, nonzero predicted transfer separated from zero by at least five times the predeclared spectral resolution, and relative propagation sufficiently separated to prepare and read isolated clusters before wraparound. Identify reciprocal release channels independently. Spectral and symmetry compatibility is necessary, not proof of a nonzero scattering matrix element.
5. Establish ring/packet feasibility without collision outcomes: account for wave-packet spectral width, tails, center separation, detector windows, and causal wrap; choose a larger ring and narrower packet check. Exact sector dimension is binomial(2N, 3); use sparse/matrix-free updates, not a dense many-body matrix. If the needed N or packet resolution cannot fit the compute budget, stop and report infeasibility. No hidden mean-field substitution.
6. Seal the eligible channel manifest; all ineligible settings and reasons remain in the report. Preselect development and independent confirmation inputs by deterministic indices/strata, not by capture success. Suggested minimum: at least three distinct eligible parameter combinations, each supplying at least two distinct input momentum/arrival geometries plus a larger-ring replication; reciprocal tests require their own eligibility. If this minimum is not reached, stop before outcome measurement (no widening after seeing count); a physically closed channel is reported as such, not a numerical failure.

Stage A may inspect free and pair calibrations, not three-coherence interacting encounter outputs (including capture amplitudes, time histories or numerical S-matrix elements). Preserve the manifest, calibration table, code hashes, exposure record, mesh and all choices.

### Stage B: autonomous capture and reciprocal release

- Prepare normalized, separated, symmetrized hard-core three-free wave packets with each branch, momentum bandwidth, initial region and timing frozen. Measure their initial localization and held-channel leakage. Avoid an initial superposition deliberately containing a held pair.
- Let U act. No intervention during the trajectory. At predeclared times inspect outgoing pair localization, distance from receiver, persistence across a separated propagation interval, reduced-state and channel projections. Resolve all outgoing channels including three-free elastic/inelastic, candidate B+r, other pair branches, unresolved and residual amplitude. Report absolute probabilities and normalization; do not show only successful captures.
- The held-pair detector must be independently calibrated on isolated held and matched free pairs, distinguish spatially adjacent transients from a persistent bound channel, and validate cluster separation. Project onto the precomputed localized-pair subspace in the asymptotic outgoing region; resolve leakage and other channels. A picture of two nearby slots is not capture.
- Predict receiver channel spectral/momentum support solely from prior calibrations and input support. Independently extract actual outgoing receiver signed phase and propagation using a local window, calibrated branch analysis and time series (or suitable local correlation/interferometric observable). Do not calculate receiver clock as input total minus pair clock. Compare the independent measurements with predicted support and with nonzero transfer.
- Prepare the reciprocal held-plus-free inputs independently, not by copying the final state of the forward run. Evolve forward using U; establish whether a channel with the required inverse exchange actually separates the pair. If U has a verified local time-reversal relabeling, use the appropriate mirrored/reversed channel as a control, not an assumed symmetry. U-dagger recovery is a separate numerical check only.
- Run the same frozen detector, equations, analyses and thresholds on withheld inputs and refinement rings. All probability and residual accounting must be reported without conditioning away failed or missing outcomes.

### Stage C (future contract, not opened by ENERGY-001)

A successful Stage B is not yet proof that a shadow holds energy. First demonstrate a locally readable record formed by an interaction in the same quantum substrate, using its own unchanged rule. Contrast history-dependent prepared states and no-record/sham states matched for total occupied slots, symmetry counts, incoming spectral content and known budgets, while differing in local record organization. A third/later coherence probes them through autonomous evolution.

Freeze criteria for record detection, record localization, spectral transfer, reciprocal exchange or repeatability, geometry-sensitive interaction potential and full accounting. If the record can reproducibly transfer calibrated potential, require compensating change elsewhere, and check whether the informational record itself persists, changes or is consumed. A static potential can redirect a probe without a net transfer after it exits; that is a distinct interaction-potential test, not proof of stored transferable energy. Do not erase a record or tune the vacuum to create positive examples. In the absence of a same-substrate record, stop and keep this link untested.

## 7. Controls and proposed acceptance thresholds

These are **proposed numerical gates**, not an executed or sealed preregistration. Claudine must record exact finite-grid, packet and uncertainty choices and any justified revisions from Stage A before Douglas approves and freezes Stage B. No post-outcome modification; thresholds are not physical constants.

| ID | Control / gate | Proposed criterion |
|---|---|---|
| V1 | Frozen parent reproduction and independent small-ring three-sector lift | Parent V1–V4 pass; amplitude/matrix error <= 1e-12 in exact small-ring comparison. |
| V2 | Reversibility, norm and known occupation/colour symmetry | Norm and inverse-state error <= 1e-10 across each run; appropriate symmetry count exact up to 1e-10. No hidden reset, intervention or leakage out of sector. |
| V3 | Free baseline: isolated packet clocks/group propagation; pair positive detector; separated free negative detector | Spectrum/calibration residual <= 1e-8 where exact diagonalization is applicable; finite-width tolerances propagated independently. Pair held by localization and scaling, not law-selected eigenphase alone. |
| V4 | No-contact sham and timing/translation controls | Matched packets avoiding contact for the readout interval; no capture beyond calibrated leakage, clocks consistent with free evolution. Translate the entire preparation and reflect where the rule's symmetry is verified. Include opposite side and phase/colour classes to avoid the FORM-001 chirality preparation artifact. |
| V5 | Initial held overlap; channel partition | Initial held-channel probability <= 1e-6 (or documented detector floor if essential, fixed before outcomes); sum of exhaustive outgoing channel weights = 1 within 1e-6, with unresolved mass reported as a named channel; require unresolved <= 0.01 for a decisive test, and separately bound any detector misclassification/unresolved weight that could explain the claimed transfer to at most 10% of accepted capture-channel weight. |
| V6 | Resolution and ring-size replication | No supports meet through the ring boundary before readout; larger ring/narrower packet corroborates capture/transfer. Nominal margin > 5x predeclared spectral uncertainty for nonzero transfer. No change of branch or threshold at refinement. |
| V7 | Non-capture / off-channel comparison | Matched kinematically closed holds or ordinary free scattering control, with finite-packet overlap bounded from independent spectral support. Do not call a theta setting 'free' unless that is derived; theta=0 is not generically interaction-free. |
| H1 gate | Outgoing B+r capture in eligible families | Absolute capture probability >= 1e-3 and >= 10x calibrated no-contact/initial held leakage, stable on refinement (absolute difference <= max(1e-3, 20% of nominal probability)); persistence and separation checks pass. No capture-only selection. |
| H2 gate | Nontrivial calibrated transfer | Predicted and measured signed transfer agree within predeclared combined resolution; nonzero by > 5x that resolution, with phase-product and momentum closure checked independently. At least 90% of resolved capture-channel weight lies in precomputed joint outgoing support; report off-support mass, no post hoc branch winding. |
| H3 gate | Reciprocal forward release | Analogous >= 1e-3 and >= 10x control threshold for three separated free outgoing channel, with reciprocal predicted spectral transfer, valid independent preparation and refinement. |
| H4 gate | Local reader | Bounded local receiver signatures separate the matched outcomes by > 5x independently calibrated resolution; an explicitly identified reader mechanism in unchanged U must demonstrate extraction to claim operational observability under P7. Otherwise mark H4 provisional/not tested, even if full-state diagnostics pass. |
| H5 gate | Holdout confirmation | H1–H3 reproduce without retuning in at least three distinct eligible parameter combinations, at least two independent confirmation geometries/input families per combination, disjoint from development inputs; report numerator/denominator across all eligible settings, including failures. An honest narrower result is allowed but not a full PASS. |

The exact wave-packet uncertainty definition, unresolved-channel bound feasibility, leakage detector floor and larger-ring convergence test must be finalized prior to outcome exposure. Use spectral support intervals or weighted distributions rather than an unconditioned ensemble mean across multiple outgoing branches. Numerical uncertainty is not biological/statistical sampling error; no invented p-values for exact simulation probabilities. If a stochastic sampling estimator is used, its seed and confidence rule must be sealed separately; do not confuse it with the dynamics.

## 8. Kill criteria and interpretation

| Observation | Decision |
|---|---|
| Rule changed, added energy or hidden storage, outcome-seeking parameter adjustment, invalid symmetry/normalization/parent replication, or outcome-dependent detector | INVALID. Quarantine results; no claim. No silent rerun or patch. |
| No kinematically open, resolvable, nonzero-transfer channels in the predeclared grid, or insufficient independent support | Stage A STOP: no eligible test in this construction/registered domain, or inconclusive feasibility if resolution/cohort is the obstacle. Do not widen or make a new rule within ENERGY-001. |
| Valid open channels but capture not above leakage/control, or no stability after separation and refinement | H1 not supported. Reject the registered capture claim; distinguish a transient close encounter from a bound outcome. |
| Capture exists but receiver change is zero, ordinary scattering alone explains it, predicted nonzero difference does not match independently measured transfer, or branch ambiguity makes the alleged balance arbitrary | H2 not supported or unresolved (state which). Kill the proposed transferable-potential interpretation in the eligible domain. |
| Phase closure follows solely from global U eigenphase conservation, no separate receiver readout, or all claimed signal obtained by definition/postselected residual | Kill interpretation as independently observed energy-like transfer, even if mathematical closure is exact. |
| Valid reciprocal channels but no release above controls, or no reciprocal transfer | H3 not supported. No demonstrated reversible storage/release bridge. If no eligible reciprocal channel, H3 untested, not passed. |
| No bounded local distinction or no in-substrate reader | H4 fails or remains untested as appropriate. Do not assert physically observable energy under P7. |
| Held-out inputs or larger ring fail the frozen gate | H5 fails. Narrow to explicitly supported cases, preserve negative results, no salvage by fitting. |
| H1–H3/H5 pass, H4 provisional | Conditional evidence for transferable **clock/quasi-energy** in the QP-002 construction, no P7 physical-observable or general energy claim. |
| H1–H5 pass | Candidate operational bridge: organized coherences acquire/release a measurable transferable clock potential in this construction. Not physical joules, universal energy law, proof of ICP as physics, gravitational energy, dark energy or a solution to the Hubble tension. |
| Same-substrate record absent | H-SHADOW remains untested, regardless of Stage B verdict. |
| Shadow later readably persists but contributes no differential transferable potential in a valid matched test | Reject that registered shadow-as-potential mechanism; the persistence/reachability result survives. |

An important mathematical guardrail: any finite unitary has a logarithm, but the generator is branch-dependent and need not be local, positive or additive across distant clusters. Calling it energy does not make it so. A clean phase balance is expected for suitable asymptotic scattering of any stationary U; the more interesting test is **nonzero, predicted, locally observable exchange associated with formation and release**. A further physics-grade bridge must establish a common local or coarse-grained conserved quantity/current, additivity for separated packets, a defensible low-frequency/continuum generator and stability across refinement. Those are follow-up work, not assumptions or pass-by-definition criteria.

## 9. Deliverables and workflow for Claudine

1. Stage A feasibility note (lay decision first), complete per-setting channel census, signed spectral calibration, independent rule-lift validation, compute estimate, exposure log and candidate manifest. No encounter outcomes.
2. Present the proposed freeze to Douglas: all preparation recipes, finite-size/packet resolutions, channel/projector definitions, eligibility and detector gates, reciprocal controls, exact development/holdout lists and explicit kill criteria. No Stage B run until approved.
3. After approval, write a separate executable contract (suggested `docs/ICP_ENERGY_001_CONTRACT.md`), seal/hash code, inputs and contract and have Douglas commit/tag the frozen version per repo workflow. This plan is not that seal. Never shift a tag or widen a cohort after seeing outcomes.
4. Suggested outputs: `output/quantum_gold/ENERGY-001/` with `RESULTS.md`, calibration/manifest/validity CSV or JSON, all case metrics (including negative and unresolved channels), full probability and spectral transfer tables, convergence checks, and replay commands. Separate exploratory work from frozen confirmation.
5. Report one of PASS / NOT SUPPORTED / INCONCLUSIVE / INVALID for every hypothesis and explain the strongest justified statement, including negative results. Keep Iota clock vocabulary in the main results, map to conventional quasi-energy terminology only for reviewers. Prior-art gate before a paper; no novelty claim here.

**One stone at a time:** first see whether the unchanged QP-002 rule admits a feasible capture/release channel. Then measure it. Do not build the answer into the rule.

## 10. The longer question

If ENERGY-001 succeeds and a later same-substrate shadow experiment succeeds, the program can ask whether structured inherited reachability predicts the local potential, not simply whether record bit count predicts it. The reachability object is a structured set/graph of possible continuations under constraints, not merely its cardinality. No physical input energy is required or allowed in the model. The central goal is to derive a relationship from the information dynamics and test its consequences; the present plan claims no physical mass–energy conversion or cosmological mechanism.

**Decision requested:** approve Stage A as a feasibility-only step under the existing rule. Stage B requires a separate outcome-free freeze and Douglas's approval.
