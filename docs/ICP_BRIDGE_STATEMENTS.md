# ICP Bridge Statements — tying the lattice to the physics we know
Version 0.1 draft, 2026-12-16. Companion to `docs/ICP_CONSTRUCTION_LEDGER.md` (premises P1–P6, pieces C1–C9).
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

## 2. The bridges

| ID | Bridge | Rests on | Known physics it should reproduce | What it rules out | Status |
|---|---|---|---|---|---|
| B1 | Nothing is erased | P5 (P6 in the quantum line) | reversible (unitary) evolution; an arrow of time only from the starting state or coarse-graining | every rule that sends two states to one | Built in; supported by the shadow line |
| B2 | Reach is bounded | P2 | a finite top speed and causal structure | any rule that lets a change jump past a neighbour | Built in; checked |
| B3 | Motion and clock share one budget | C1–C4 (Dirac QCA; C4 is outcome-chosen) | relativistic dispersion; push-resistance equals total ticking rate | substrates whose objects keep a clock that is independent of their speed | Earned for lone coherences, on borrowed pieces |
| B4 | Coherences drift toward slow clocks | open | universal free fall (equivalence principle), including light | slow-clock regions supplied by hand (retired slope X2) | Half-built |

### B1. Nothing is erased

**Physics.** The tick is a bijection (classical reversible line) or a unitary map (quantum line). Information is never
destroyed, so a record of an interaction can remain in substrate state after its carriers have changed or left. Any
arrow of time has to come from the starting state or from what a given reader cannot see (the ledger's stated cost
of P5).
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

## 3. Tried and set aside

| Candidate | Why set aside |
|---|---|
| "Primes and pi set the geometry of reachable futures" (from 6/pi², the density of coprime lattice points, and Euler's phi counting new velocities) | Fails test 2: it holds for every rule on a 1+1 lattice, including the empty one. The constant depends on lattice dimension and parity (1/zeta(3) in 2+1; 4/pi² on the x+t-even sublattice). An exploratory ring-size side test (2026-12-16, revision 0b1917f, outside the lab record) found no prime-size effect in nonlinear rules. Linear rules showed the expected order-of-2 dependence. Rule 147's apparent effect followed the gap mod 14, set by the rule's own 7-tick centre and 4-ticks-per-cell edges. |

## 4. Open items

1. Write ICP's one-sentence statement that sits above B1–B4 (user).
2. Decide whether B3 survives the Section 9 re-derivation of the node.
3. Find a B4 construction in which the slow-clock region is substrate state, light falls, and composites fall
   fairly.
4. For each bridge, pin down the known number it must reproduce and the tolerance, before any test is run.
