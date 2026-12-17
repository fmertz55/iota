# ICP Bridge Statements — tying the lattice to the physics we know
Version 0.2 draft, 2026-12-16 (v0.2: Section 3, necessary consequences, drafted by Claude at the user's request; clause 4 of the candidate wording entered the ledger as premise P7). Companion to `docs/ICP_CONSTRUCTION_LEDGER.md` (premises P1–P7, pieces C1–C9).
Status: working note, not a contract. Nothing here was run for this note; every result cited is already in the repo.

Each entry gives the physics statement first, then **In plain terms**.

---

## 1. Why bridge statements

**Physics.** The ledger counts what goes *into* the construction. This note lists the few statements that connect
what comes *out* of it to known physics. Every bridge has to pass two tests:

1. **It reproduces something we already know**, a law or a number, in some limit.
2. **It rules something out.** A statement that every lattice rule satisfies is a baseline, not a bridge.

**How this fits P4.** P4 says known physics is never a reason to choose or change a rule. Bridges do not select
rules. They are a scorecard: each rule, or each construction, is reported as passing or failing each bridge. A failure
is recorded as "does not reproduce this piece of known physics". It is never a reason to tune the rule.

**In plain terms.** Einstein's principles worked because each one could be checked and each one killed whole families
of theories. We want a handful of statements like that, linking the grid, the information it can carry, and the
physics we know works. We use them to grade our models, never to rig them.

**Above the bridges** sits ICP's own one-sentence statement (to be written by the user). Each bridge is meant to be
ICP applied to one quantity: information kept, reach, clock, drift.

**Candidate wording (draft from the 2026-12-16 discussion; the user's to accept or rewrite).**

*Physics.* Information is substrate; it is conserved; it moves at bounded speed; and what is observable is only what
a local reader can extract.

*In plain terms, Einstein-style:*

1. **The world is made of information.** Not information *about* things: the things themselves.
2. **Information is never created or destroyed.** It only moves and changes form.
3. **It has a speed limit.** No change gets anywhere faster than one step at a time.
4. **You only know what reaches you.** What you can observe is what you can read from where you stand.

Clauses 1–4 map onto ledger premises P1, P5, P2 and P7. Clause 4 had no premise until 2026-12-16; it is now declared as
P7 rather than left implicit.

*What must follow, if this is right (Section 3):*

- **Bumping is not remembering.** History is kept only where collisions leave a mark (M1).
- **Memory and time's arrow are one fact.** Where the world keeps history, a blurry view sees things get messier;
  where it doesn't, the mess stalls (M2).
- **Forgetting has a price.** Wiping a memory can only push it somewhere else (M3).
- **Nothing floats free.** A possibility lasts only as long as something holds it, or a copy of it (M5).
- **Moving and ticking share one budget.** The faster something moves, the slower its clock, and what is hard to
  push ticks fast (M4).

## 2. The bridges

| ID | Bridge | Rests on | Known physics it should reproduce | What it rules out | Status |
|---|---|---|---|---|---|
| B1 | Nothing is erased | P5 (P6 in the quantum line); the arrow-of-time clause rests on P7 | reversible (unitary) evolution; an arrow of time only from the starting state or coarse-graining | every rule that sends two states to one | Built in; supported by the shadow line |
| B2 | Reach is bounded | P2 | a finite top speed and causal structure | any rule that lets a change jump past a neighbour | Built in; checked |
| B3 | Motion and clock share one budget | C1–C4 (Dirac QCA; C4 is outcome-chosen) | relativistic dispersion; push-resistance equals total ticking rate | substrates whose objects keep a clock that is independent of their speed | Earned for lone coherences, on borrowed pieces |
| B4 | Coherences drift toward slow clocks | open | universal free fall (equivalence principle), including light | slow-clock regions supplied by hand (retired slope X2) | Half-built |

### B1. Nothing is erased

**Physics.** The tick is a bijection (classical reversible line) or a unitary map (quantum line). Information is never
destroyed, so a record of an interaction can remain in substrate state after its carriers have changed or left. Any
arrow of time has to come from the starting state or from what a given reader cannot see (the ledger's stated cost
of P5; "a given reader" is P7's local reader).
Evidence: the reversible shadow line (LEDGER-001, SHADOW-001 to SHADOW-009), in which background records outlast the
objects that wrote them.

**In plain terms.** The grid never forgets, so a footprint can outlast the foot. If time seems to have a direction,
it comes from where we started or from what we are unable to look at, not from the rule.

### B2. Reach is bounded

**Physics.** A change spreads at most one node per tick: a strict light cone. Checked directly in EXPLORE-QP-3
(cone strict at one node per tick; forward and backward runs exact). Caveat: a lattice breaks Lorentz symmetry at the
node scale. It can only be recovered in the smooth limit, which the Dirac walk does.

**In plain terms.** Nothing travels faster than one step per tick. That gives the grid a speed limit and a sense of
before and after. Up close the grid has a preferred grain, and the usual rules of relativity appear only when you
step back.

### B3. Motion and clock share one budget

**Physics.** Lone-coherence lattice law: cos(clock) = n cos k, with n = sqrt(1 − mu²). For small clock, k and mu this
becomes clock² ≈ mu² + k², the relativistic dispersion relation. Push-resistance = tan(own clock) on the lattice,
which tends to the clock itself in the smooth limit. In Iota's words, push-resistance equals total ticking rate (the
restatement of E = mc²).
Pairs: at theta = pi/2 a held pair obeys the same law with n replaced by n² (rings of 60 and 120 agree). At other
theta (e.g. 2pi/3) pairs stay held but break the law, with push-resistance / tan(clock) about 1.18–1.22
(EXPLORE-QP-2).
**Rules out:** the classical reversible substrate as a home for relativistic particles. There, objects have fixed
speeds and clocks independent of speed. Example (exploratory side test, 2026-12-16, revision 0b1917f, outside the lab
record): rule 37 carries five objects at one speed, one cell per three ticks, with cycles of 3, 6, 9, 12 and 15 ticks.
**Honesty note:** B3 currently rests on C1–C4, borrowed from the Dirac QCA, and mu (C4) is supplied by hand. The
bridge is earned for that construction, not derived from P1–P6. Re-deriving the node (ledger Section 9) decides
whether it survives.

**In plain terms.** A coherence has one budget, split between moving and ticking. The faster it moves, the slower its
own clock runs, which is time dilation. How hard it is to push equals how fast it ticks, which is E = mc² in our
words. The simple grid automata do not have this: there, an object's clock and its speed have nothing to do with
each other.

### B4. Coherences drift toward slow clocks

**Physics.** Rung-1 Dirac probe (turn angle eps·N(x), lapse only): free-fall acceleration a/g = eps·cot(eps), so fall
is universal only as eps → 0. Light (eps = 0) does not fall, because the lapse touches only the coin, not the shift;
the published curved-spacetime walks also vary the shift. Composites drift unfairly (EXPLORE-QP-1: stay-glue pocket
a/g 1.131 against the law's 0.987). Under P3 the slow-clock region must itself be substrate state. Marks that stay put
cannot slow a distant clock (gold rung 2), so this is open.

**In plain terms.** Falling should be things drifting toward places where clocks run slow, the same for everything,
light included. We have the drift for single coherences, but light does not fall yet, composites fall at the wrong
rate, and we have not yet found a way for the grid itself to make the slow-clock regions.

## 3. Necessary consequences

**Physics.** Following Einstein's split (1919) between principle theories and constructive theories: ICP is meant as
a principle theory, and each Iota rule is a constructive attempt. A *necessary consequence* ("must") is a statement
that every rule satisfying P1–P7 has to obey, whatever its details. Each one carries a kill condition. A single
compliant rule that breaks it kills the must, not the rule. Musts come in three grades:

1. **Theorem.** It follows from the premises by proof. A check on code is a check of our code, not of nature.
2. **Cross-construction.** It should hold in every compliant rule family. One counterexample kills it.
3. **Known physics recovered in a limit, with a number nobody put in.** This is the grade that made relativity
   convincing (for example, light bending by twice the Newtonian value).

Thresholds and tolerances for each test are fixed in its own contract, before any run (open item 4). Nothing below is
a frozen threshold.

**In plain terms.** Einstein's postulates were strong because they forced results nobody had asked for, and each
result could have failed. We want the same from ICP: a short list of things that *must* happen in any grid that
follows our ground rules, each with a way to be proved wrong.

| ID | Must | From | Known physics | Rules out | Grade | Status |
|---|---|---|---|---|---|---|
| M1 | Integrable rules leave no order record | P1, P2, P5, P7 | factorised (Yang–Baxter) scattering: outcome independent of collision order | integrable dynamics as a keeper of history | 2 | supported in two families; converse refuted |
| M2 | An arrow of time only where integrability breaks | P5, P7 (B1's stated cost) | second law from coarse-graining; integrable systems that do not thermalise | rules whose coarse entropy behaves the same, integrable or not | 2 | untested |
| M3 | Forgetting costs exactly what it hides | P5 | Landauer's principle, in counting form (no temperature) | every rule that sends two states to one | 1 | provable now; not yet written down |
| M4 | Push-resistance equals ticking in every P6 construction | P1–P7 via Section 9 | relativistic dispersion; E = mc² | P6 nodes whose clock is independent of their speed | 3 | holds only for the borrowed node (B3) |
| M5 | No possibility persists without a carrier | P3, P5 | information is physical (Landauer); the quantum no-hiding theorem (Braunstein–Pati 2007; to verify in the prior-art gate) | models that keep opened possibilities off the substrate (the basic triggering urn, whose lost set is empty by construction) | 1 | proof below; not yet checked by an outside reader |

### M1. Integrable rules leave no order record

**Physics.** When collisions are factorised (every collision only shifts the carriers' timing), the order in which
carriers met is held only in those timing shifts. It is never left in the background after the carriers leave.
Breaking integrability is *necessary* for history to become a substrate record. It is not sufficient.
Evidence: RCA54 (second-order 250) and RCA201 (second-order 5) give 0 order in 772 and 778 touched cases
(ORDER-002), reproduced by independent code (STRESS-001 T5). Among rules that break integrability, order memory rises
with inelasticity at radius 1 (15 classes, rho -0.70, permutation p 0.0049; STRESS-001 T2) and at radius 2
(85 classes, rho -0.61, p < 1e-5, partial on damage spreading -0.64 [-0.76, -0.47]; FORM-002 H_O). Where records form
they hold the order (median share 1.00 over 59 classes; FORM-002 H_R).
**Kill condition.** A rule whose collisions are all elastic at the frozen measure leaves an order-dependent background
in any case at the frozen read-out.
**Rejected half.** "Inelastic collisions make records" was refuted (Section 4).

**In plain terms.** If collisions only nudge things in time, the grid cannot remember who hit whom first. To keep
history, collisions have to leave a mark. But leaving a mark is not enough on its own: sometimes the leftover goes
into new particles rather than a record.

### M2. An arrow of time only where integrability breaks

**Physics.** B1 says any arrow must come from the starting state or from coarse-graining. Its sharp form: from
low-entropy starts, a coarse reader of a rule that breaks integrability sees coarse entropy approach the maximum
allowed by the rule's few local conserved quantities. An integrable rule stays measurably below that maximum, held by
its extensive set of conserved quantities. If M2 holds alongside M1, the same broken integrability gives both history
and time's direction.
**Test plan.** RCA54 and RCA201 against the radius-1 and radius-2 families, with conserved quantities found by the
Hattori–Takesue method already in use. Coarse block entropy over time from fixed low-entropy starts.
**Before the contract.** Run the prior-art gate. Non-thermalisation of integrable systems (generalised Gibbs states)
is established physics, and RCA54 has been studied in this light. The new part, if any, is the link to M1.

**In plain terms.** The grid's rules run equally well backwards, so time's direction must come from how we look. The
prediction: in grids that keep history, a blurry view shows things getting messier. In grids that don't keep history,
the mess stalls. If so, remembering the past and time having a direction are one fact, not two.

### M3. Forgetting costs exactly what it hides

**Physics.** Split the world into a reader R of k bits and the rest E. If any run of a reversible rule resets R to
one fixed state from all 2^k starting values of R, with E's start fixed, the 2^k runs must end in 2^k different states
of E. This follows from injectivity alone (P5): at least k bits are written into E. For the second-order rules the
world's state is the pair (x[t], x[t-1]).
**Test plan.** A one-paragraph proof, plus an exhaustive check on small rings as a check of the code.

**In plain terms.** The grid can't destroy information, so a reader that wipes its memory must push the wiped bits
out into its surroundings. Physicists know this as the price of erasing (Landauer). Here it comes free from the
"nothing is erased" rule.

### M5. No possibility persists without a carrier

**Physics.** Let the world's state at tick t be s = (r, e), with r a region (the record) and e the rest of the
substrate. By P3 there is nothing else: no data held off the nodes. Let h be a history variable, such as collision
order or offset, so that s = s(h). The intervention resets r to a reference configuration v. The rule is
deterministic, so every later state is a function of (v, e). Any later local reader's outcome Y (P7) is then a
function of e alone, and I(h; Y) <= I(h; e) (data processing). In particular:

- If nothing about h was copied into e (I(h; e) = 0), then every history gives the same futures after removal, those
  of the reference world. Every possibility h opened is closed.
- If some of it was copied, then exactly the possibilities that the copies can still tell apart survive.

P5 guarantees that nothing about h was destroyed before the removal, so r and e are the only places it can be. A
model in which opened possibilities persist after their carrier is removed must hold them somewhere else. The basic
triggering urn holds them in the urn's composition, a bag of data off the substrate, which is what P3 forbids.
This is ICP's adjacent-possible discriminator (The Constrained Future, nu_C) derived from the premises, not
observed. It needs only determinism, P3 and P5. The quantum version (P6) is expected to be the no-hiding theorem:
information that leaves a system must be found in the rest of the world, not in correlations alone.

**Consequence for experiments (biology included).** If a possibility persists after its known carrier is removed,
there is a carrier not yet found. Persistence after removal is a detector of hidden carriers, not evidence against
ICP. (A note for later work. The Constrained Future is submitted and under review, and its text is unchanged.)

**Empirical part.** How much survives removal is how far the record was copied. That is redundancy in
quantum-Darwinism terms, tested across rules in WINDOW-001 (docs/ICP_IOTA_EDGES.md).

**In plain terms.** A possibility can't float free. If you remove everything that holds it, it's gone, unless
someone already made a copy. So if something seems to survive the removal of its holder, look for the copy you
missed.

### M4. Push-resistance equals ticking in every P6 construction

**Physics.** B3 lifted from one construction to all of them. Every node derived from the premises in Section 9 must
give a lone coherence a dispersion law that reduces to clock² ≈ mu² + k², with push-resistance tending to the clock,
in the smooth limit.
**Kill condition.** A Section 9 node derived from P1–P7 alone, without the borrowed pieces, that fails this law.

**In plain terms.** Today "heavier means slower-ticking" holds only for the node we borrowed. If it is truly a
consequence of our ground rules, every node built from them must show it.

### The gap

No grade-3 must exists yet. M4 is the candidate, but its number is still put in by hand (mu, C4). Until something
delivers a number we did not supply, ICP has consequences but no surprise.

## 4. Tried and set aside

| Candidate | Why set aside |
|---|---|
| "Primes and pi set the geometry of reachable futures" (from 6/pi², the density of coprime lattice points, and Euler's phi counting new velocities) | Fails test 2: it holds for every rule on a 1+1 lattice, including the empty one. The constant depends on lattice dimension and parity (1/zeta(3) in 2+1; 4/pi² on the x+t-even sublattice). An exploratory ring-size side test (2026-12-16, revision 0b1917f, outside the lab record) found no prime-size effect in nonlinear rules. Linear rules showed the expected order-of-2 dependence. Rule 147's apparent effect followed the gap mod 14, set by the rule's own 7-tick centre and 4-ticks-per-cell edges. |
| "Inelastic collisions make records" (the converse of M1) | Refuted under pre-registration (FORM-002 H_F): background-blind inelasticity does not predict whether a record forms (rho -0.04, p 0.71); 26 of 85 classes formed none. FORM-001 was inconclusive (5 classes, fewer than the 8 required). Inelasticity can go into new particles instead of records. |
| "Records are handed" (all 15 late misses in FORM-001 came from one side) | Traced to how cases were built, not to the rule (MIRROR-001): exact reflections reproduce all 15 misses, and design-built mirrors read back 15/15. The lattice dynamics are mirror-symmetric; our preparation was not. |

## 5. Open items

1. Write ICP's one-sentence statement that sits above B1–B4 (user). Candidate wording in Section 1; its clause 4
   is now ledger premise P7.
2. Decide whether B3 survives the Section 9 re-derivation of the node.
3. Find a B4 construction in which the slow-clock region is substrate state, light falls, and composites fall
   fairly.
4. For each bridge and each must, pin down the known number it must reproduce and the tolerance, before any test is
   run.
5. M2: run the prior-art gate, then write its contract (measure, starts, thresholds) before any run. Plan:
   docs/ICP_MIR_REVERSIBLE_ARROW_001_PLAN.md.
6. M3: write the proof and the exhaustive small-ring check.
7. Find a grade-3 candidate: a number that falls out of the premises rather than going in.
