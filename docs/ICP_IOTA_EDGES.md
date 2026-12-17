# ICP and Iota — edges that may share one cause
Version 0.2 draft, 2026-12-17 (v0.2: E3 is a theorem, M5; the redundancy test folds into WINDOW-001). Working note, not a contract. Companion to docs/ICP_BRIDGE_STATEMENTS.md (premises,
bridges, musts) and docs/ICP_MIR_REVERSIBLE_ARROW_001_PLAN.md (the tests). Nothing was run for this note; every
result cited is already in the repo or in the ICP manuscript.

Each section gives the physics first, then **In plain terms**.

---

## 1. Why this note

**Physics.** ICP (The Constrained Future, BioSystems; the revision is submitted and under review) and the Iota lattice line were developed
separately. Many Iota results match known physics and match ICP's own definitions. Read abductively, such matches
suggest a hypothesis about a common cause. They are not evidence for it until each edge becomes a test that could
fail. This note lists the edges, states the one-cause hypothesis they point to, and names the tests that would decide.

**Guiding light (user, 2026-12-16):** *caused by the same thing.* Known results are not competition. Each one is a
bridge the premises must reproduce (bridges test 1). The novelty is the derivation and the unification, and what the
premises rule out (test 2). The risk is not priority. It is that the premises do not actually entail what we match.

**In plain terms.** We keep finding the same pattern in places that look unrelated: a simple grid, yeast memory, how
new possibilities open up. Either that is coincidence, or one thing causes all of it. This note writes down the
"one thing" and the experiments that could prove us wrong.

## 2. ICP's definition, realised

**Physics.** ICP: information is the physically instantiated constraint structure through which a system's history
shapes its accessible futures, persisting when that structure survives transformation. SHADOW-001/002 realise this
sentence in a fully known system. The carriers of a collision are erased, and the background left behind constrains a
later probe's reachable future: 3.84 bits in rule 37 (SHADOW-001), and dependence on the erased collision in 12/12
shadow rules (SHADOW-002). The probe reads back all the information that only the background held (capacity ratio 1.0
in 12/12). Clean rules give exactly 0.

**In plain terms.** ICP says history is kept as limits on what can happen next, and the limits outlast the things
that made them. On the grid we can watch exactly that: the particles are gone, the trace they left steers what
happens to the next one, and we can count every bit.

## 3. The edges

| # | ICP side | Iota side | Shared cause (candidate) | Status |
|---|---|---|---|---|
| E1 | History shapes accessible futures through a persisting constraint structure | SHADOW: the background after carriers are erased constrains the probe; capacity ratio 1.0 | A reversible world cannot destroy the collision's information, so it must sit somewhere | shown |
| E2 | Persistence through carrier turnover; the INO1 latency test (remove the expresser, keep the record, restore) | Erase carriers, keep background, launch a probe; the shadow-transplant design | The carrier of a constraint is not the thing that expresses it | shown in the lattice; proposed for INO1 |
| E3 | The adjacent-possible discriminator: removing the carrier closes the possibilities it opened (nu_C; lost set L non-empty), unlike urn models | Removing a record leaves only what was copied out of it into the rest of the substrate | No possibility persists without a carrier: there is nowhere else for it to be (P3) | theorem (M5); the empirical part is how far records are copied (Section 5) |
| E4 | Constraint transport needs a changing substrate | Integrable rules keep no order record (M1); Iota rig roles switch on with churn (none at r = 0); an empty vacuum holds objects but takes no record | No breaking means no writing | shown in three separate systems |
| E5 | Too much change destroys organisation | A busy filled vacuum takes a record, then mixes it into whole-ring correlations | Over-mixing scrambles what breaking wrote | seen once; untested as a law |
| E6 | Holding a constraint is free; changing it costs (QF1 draws on Landauer and Bennett) | BUDGET-001: records are budget-free; M3: forgetting must export bits | Reversibility: keeping is free, erasing is paid for | shown; provable |
| E7 | Persistence across many futures | REACH: successive readers reuse one record. ORDER visibility: RCA54 keeps superposed event orders interfering (V = 1.000); shadow rules destroy it (V = 0.000–0.048) | A record is which-way information: it decoheres alternative histories and becomes objective by redundancy (Zurek) | shown; the bridge to complementarity is known physics |
| E8 | — | Gold line, "heavy memory": records that slow clocks | Drift toward slow clocks becomes drift toward stored history | speculative; marks that stay put failed in gold rung 2 |

Caveat on E7: in a reversible system, V = 0 when the outgoing states differ is close to definitional. It counts as a
bridge, reproducing complementarity, not as a discovery.

**In plain terms.** Eight places where something we found in the grid lines up with something ICP says, and a guess
at the single reason for each. Some are shown, some are ready to test, one is a hunch.

## 4. The one-cause hypothesis

**Physics.** When a reversible, local world (P1, P2, P5) breaks integrability, it writes the history of its
interactions into the substrate as constraint. The following are claimed to be consequences of that one fact, read by
local readers (P7):

- records outlive their carriers (E1);
- records hold the order of events (M1);
- later readers reuse them (E7);
- alternative histories stop interfering (E7);
- *predicted:* time gets a direction (M2);
- *theorem (M5):* opened possibilities close when their record is removed, except what was copied into other
  substrate (E3).

Too little breaking writes nothing (E4). Too much scrambles what was written (E5).

**Window prediction.** Record lifetime and reach should be zero for integrable rules, peak at intermediate mixing,
and fall again when damage spreading is high. If ICP's persistent constraints are this phenomenon, living memory
(e.g. INO1) should sit in that window: persistent, but erasable.

**In plain terms.** A world that never forgets, and whose collisions are not perfectly clean, writes its own history
into itself. Memory, the order of events, shared facts, the direction of time and the growth of new possibilities may
all be that one act of writing, seen from different sides. Too little writing and nothing is kept. Too much and it
gets scrambled. Life, if this is right, lives in between.

## 5. Tests that decide

| Test | Edge | Prediction | What would kill it |
|---|---|---|---|
| M5 (proof, no run) | E3 | No possibility persists without a carrier; after a record is removed, what remains is bounded by what other substrate holds | A counterexample within P1–P7, which would mean the proof is wrong |
| ARROW-001 | M2 + E7 | Across rule classes, order memory rises with arrow strength, beyond damage spreading | No link, or the link is only damage spreading |
| WINDOW-001 | E4 + E5 + E7 | Record lifetime, reach and redundancy are non-monotonic in mixing. They peak at intermediate damage spreading, and at high mixing the record is scrambled into joint correlations that no single reader holds | Monotonic in mixing, or redundancy unrelated to mixing |

Design notes (revised 2026-12-17):

- **The first EDGE-NU design was dropped.** Removing the record and checking whether opened futures close is an
  accounting identity under P3 and P5 (M5), not a test.
- **Redundancy is already measured, descriptively, in two earlier results.** REACH-002 counts how many of 6 fresh
  travellers, each alone, reveal the order: 2.4–5.2 per pair. SHADOW-009 compares single readers with the whole
  reader bank. Re-mined in output/minimal_realization/EXPLORE-REDUND/. Those numbers are exposed, so redundancy is
  tested only across rules, in WINDOW-001, on a family not yet measured.
- **WINDOW-001** needs a rule family that spans damage spreading widely. FORM-002's range (0.048–0.083) is too
  narrow, and high-mixing rules may lack testable gliders.

**In plain terms.** One proof and two experiments. The proof says a possibility can't outlive everything that holds
it. The first experiment asks whether memory and time's arrow come together. The second asks whether memory lives
between too still and too stirred, and whether, when stirred too much, it hides in places no single reader can see.
