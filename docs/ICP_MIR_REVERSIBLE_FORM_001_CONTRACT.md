# MIR-REVERSIBLE-FORM-001: records form where collisions are inelastic; what happens to them late (v0.1)

Status: **approved 2026-12-16; to be frozen at tag `mir-reversible-form-001-v0.1-frozen`. No outcome below has been
computed on the fresh rules.**
2026-12-16. Parent: STRESS-001 (tag `mir-reversible-stress-001-v0.1-frozen`), whose post hoc analyses (2026-12-16,
by the user and the agent, outside that contract) motivate this one. Engines imported unchanged: order2, order3,
break2, elastic2, inventory1, species1, collide2, vacuum_collide, stress1.

## Why
STRESS-001 narrowed claim C2: the share of the order held by the background could not be separated from ordinary
damage spreading. Post hoc, on the same 15 symmetry classes, a cleaner statement appeared:
- inelasticity predicts **whether a record forms** (rho(e_sp, formation) = -0.81; partial, controlling damage
  spreading, -0.70, 95% interval [-0.94, -0.23]);
- once a record exists, **how often it differs by order does not track elasticity** (rho = -0.05);
- the 107 late "losses" among the 588 read-back cases were all in one class (rules 58s and 114s), began at the
  4,800-tick readout, and in none of them was the read-back lost: target-side movers stopped matching (71) or reader
  timing became unassessable (36).
Seen post hoc, these are hypotheses, not findings. This contract tests them where they have not been seen: on rules
the study has never touched, and with a direct probe of the late events.

## Part F: formation on fresh rules
- **Rules:** neighbours of RCA54 (second-order 250) at table distance 4 whose symmetry class (mirror and complement,
  as STRESS-001) contains no rule used before; testable = both sides have reader pairs under SPECIES-001 acceptance and
  the BREAK sub-light filter. Pre-freeze count: 53 fresh rules in 25 symmetry classes; how many are testable is
  determined by the run (a pre-freeze count ran out of memory in the desktop sandbox; V_n below decides what happens
  if fewer than 8 classes are testable). Rule 250 rerun as the integrable control.
- **Cases:** break2 machinery unchanged; 100 cases per side drawn from the grid with seed [20261216, w, side + 1];
  readouts Delta + 1600, 2400, 3200; WMOV 16; ring 32768.
- **Per case:** AB and BA classified as order2 (persistent classes; touched in both orders); single collision X + alpha
  at Delta + 1600 for e_v2 (elastic2) and e_sp (movers exactly the two incoming species and directions, background
  ignored).
- **Per rule:** damage spreading D (stress1.damage: ring 4096, density 1/2, T 512, 32 seeds, seed [20261216, w]);
  Q_4 (stress1.nontrivial_Q), descriptive.
- **Per class** (mean of its testable rules): formation F = P(background present in either order at some readout),
  over valid touched cases; e_sp; order bits O; conditional share cbs = P(background words differ | background present).
- **Validity:** V_C: rule 250 order-blind with no background in every valid touched case, e_v2 >= 0.95. V_n: at least
  8 fresh testable classes, else Part F is **inconclusive** (no verdict either way).
- **Hypotheses (over fresh classes):**
  - **H_F** formation tracks inelasticity: rho(e_sp, F) <= -0.5 and two-sided permutation p < 0.01 (10^5 permutations,
    seed 20261216).
  - **H_FD** not general chaos: partial Spearman of F on e_sp controlling for D < 0, with 95% bootstrap interval
    (over classes, B = 4000, seed 20261216) excluding 0.
  - **H_R** records hold order once formed: median cbs over classes with F > 0 is >= 0.5.
  - **H_C** order sensitivity once formed does not track elasticity: the 95% bootstrap interval of rho(e_sp, cbs) over
    classes with F > 0 includes 0. (A test for no relation cannot prove its absence; "supported" means "consistent with
    none at this size".)
  - **H_O** (secondary) the order half replicates: rho(e_sp, O) <= -0.5 with p < 0.01, and partial on D excluding 0.
- **What the paper may then say:** formation as a confirmed finding iff H_F and H_FD; "records hold order whatever the
  elasticity" iff H_R and H_C; the order half beyond distance 3 iff H_O. A failed hypothesis leaves the corresponding
  STRESS-001 post hoc result reported as exploratory only.

## Part G: what happens at 4,800 ticks? (overtaking probe)
- **Cases:** the 588 ORDER-003 read-back cases on ring 65536, readouts (event) + 1600, 2400, 3200, 4800, 6400, as
  STRESS-001's big part.
- **Measure, per case, world (AB and BA) and readout:** target-direction mover clusters and reader-direction mover
  clusters (order2.readout, WMOV 16); the background = all remaining non-vacuum cells. **Contact** for a mover:
  the nearest background cell lies within 3 cells of the mover's cluster (they would merge into one cluster), or the
  mover present at the previous readout has no exact-orbit match at this one.
- **Hypothesis H_G (overtaking):** among the 71 target-side failures, the record contacts a target-direction mover (in
  AB or BA) at the first failing readout in >= 90% of cases, and the contact rate among the passing 58s/114s cases at
  the same readout is at least 0.4 lower. Same test for the 36 reader-timing cases with reader-direction movers
  (**H_G2**).
- **Verdicts:** H_G (H_G2) supported: the late events are records overtaking outgoing movers (growing records reach
  slower movers); the paper says so. Not supported: the order reached the movers without contact; reported as a
  candidate "re-expression" effect for a separate study, and no mechanism is claimed.

## Part L: can a new traveller read the record late?
- **Cases:** the 588 and the 100 RCA54 cases of ORDER-003, ring 65536.
- **Late reader:** each reader-side species gamma in slot k = slot 1 translated by k*g, k = the smallest integer with
  k*Delta >= 6400 + Delta (it meets X, alone, exactly as in slot 1). Read-back iff gamma is touched in both orders and
  the mover species multisets differ at k*Delta + 1600, 2400, 3200.
- **Validity:** RCA54 shows no late read-back.
- **H_L:** a late reader reads the order back in >= 80% of the 588 cases. **Verdict:** supported: the record stays
  readable by new travellers after 6,400 ticks; not supported: the paper states the fraction as a persistence limit.

## Run
Code `src/minimal_realization_reversible/form1.py` (parts F, G, L; `verdicts` applies the rules above). Smoke test
2026-12-16 (timing only, no outcome printed): one Part F job 339 s (with other work sharing the machine), one Part G
case 3.3 s, one Part L case 8.3 s; 162 F jobs (53 rules plus 250, two sides, plus one rule-level job each), 17 G jobs,
72 L jobs. Estimated on 4 workers: F up to about 2 h, G a few minutes, L under 1 h. The user seals, commits, tags
`mir-reversible-form-001-v0.1-frozen` and runs it, as STRESS-001. Approved by the user 2026-12-16 ("love the
contract"), thresholds unchanged.

Precision of Part G, fixed here: contact = a background cell within 8 cells of a mover cluster's ends, or fewer movers
in that direction than at the previous readout; the comparison readout for passing cases is the 4,800-tick readout
(where every late event in STRESS-001 began).

## Exposure (disclosed)
Seen before this contract: everything in STRESS-001, including the post hoc numbers above, and the per-rule labels of
the 107 late events. Not seen: any outcome on the fresh rules, any contact measurement, any late reader.

## Lay version
Yesterday's tests left one claim smaller and one surprise. Looking again, you noticed something cleaner: rough
collisions are what leave a mark in the ground, and once a mark is there it remembers the order of events about
equally well, however rough the collisions were. But we noticed this after looking at the data, which is exactly when
people fool themselves. So we write down now what would confirm it, then test it on rule-worlds we have never run.
Two more questions: in one family of worlds the order showed up in the travellers late on. Is that the mark growing
until it catches them, which would be ordinary, or the mark passing its memory outward, which would be interesting?
And can a brand-new traveller, sent in long afterwards, still read the order from the mark?
