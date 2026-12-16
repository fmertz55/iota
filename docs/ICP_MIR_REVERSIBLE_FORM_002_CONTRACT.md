# MIR-REVERSIBLE-FORM-002: do inelastic collisions make records in a new rule family? (v0.1)

Status: **approved with the plan of 2026-12-16 ("exact replication of FORM-001 Part F"); frozen at tag
`mir-reversible-form-002-v0.1-frozen`. No outcome in this family has been computed.** Code `src/minimal_realization_reversible/form2.py`, engine `rad2.py`, family `fam2.py`.
Parents: STRESS-001 (post hoc formation finding), FORM-001 (Part F inconclusive: 5 testable classes < 8). The
radius-1 rule family has no unused testable classes left (all 88 symmetry classes probed), so the replication moves
to a new family.

## Family
RCA54 (second-order 250) embedded at radius 2 (F(a,b,c,d,e) = f_250(b,c,d)), with 1 or 2 of its 32 table bits
flipped: all 32 single flips and 96 double flips drawn with seed 20261216 (128 rules, 105 symmetry classes under
mirror, reversing the 5-cell neighbourhood, and complement). The embedded RCA54 is the integrable control.
**Pre-freeze count (outcome-free): 103 rules testable (reader pairs on both sides), in 85 classes.**

## Engine and readout (validated before freezing)
`rad2.py` generalizes the frozen pipeline to radius r: table of 2^(2r+1) entries; species by break2.species's
acceptance with the radius entering only where light speed does (deviation width <= 8r, active-vacuum drift
2 < |d| < 120r - 4); worlds, slots, touched and readout times as order2; T5's exact readout (clusters merge across
gaps < 2r + 1, movers = exact-orbit clusters of width <= 16r, erased with a 2r margin; background compared up to
translation). Validation at r = 1: the species finder reproduces break2.species exactly for rules 250, 147 and 26; the
engine reproduces T5's 300 independent cases exactly (300 valid, 0 disagreements on touched, order, background-only
and order at any readout) and BREAK-002's stored elasticity counts exactly for rules 242 (37/200), 146 (146/200) and
123 (2/200) (2026-12-16, `rad2_validate.py`). Q_4 (conserved quantities) is not computed: its
code is radius-1 only.

## Measures and hypotheses (FORM-001 Part F, unchanged)
Per testable rule: 100 cases per side (seed [20261216, w, side + 1]), slot check on the first 10 per job; single
collision X + alpha at Delta + 1600 for e_sp (movers exactly the two incoming species and directions) and e_v2;
damage spreading D (ring 4096, density 1/2, T 512, 32 seeds, seed [20261216, w], radius-2 dynamics). Per class
(mean of its testable rules): formation F = P(background present in either order at some readout); order O
(persistent); conditional share cbs = P(background differs | background present).
- **Validity:** V_C: embedded RCA54 order-blind with no background in every valid touched case, e_v2 >= 0.95; V_slot:
  every slot check exact; V_n: at least 8 classes (else inconclusive).
- **H_F:** rho(e_sp, F) <= -0.5 and permutation p < 0.01 (10^5, seed 20261216).
- **H_FD:** partial Spearman of F on e_sp controlling D < 0, 95% bootstrap interval (B = 4000) excluding 0.
- **H_R:** median cbs over classes with F > 0 >= 0.5.
- **H_C:** 95% bootstrap interval of rho(e_sp, cbs) over classes with F > 0 includes 0.
- **H_O (secondary):** rho(e_sp, O) <= -0.5, p < 0.01, and partial on D with interval excluding 0.

## What the paper may say
Formation ("inelastic collisions make records") as confirmed in a second rule family iff H_F and H_FD; "once
made, records hold order whatever the elasticity" iff H_R and H_C; order memory tracking inelasticity beyond radius 1
iff H_O. Otherwise the radius-1 finding stays exploratory and the failure is reported.

## Differences from FORM-001 (declared)
Radius 2; exact background readout instead of coarse INVENTORY words (finer: it can only find more background
differences); no Q_4. Thresholds unchanged.

## Run
Smoke test 2026-12-16 (timing only): one 100-case job 346 s with other work sharing the machine, one damage job 1.6 s;
387 jobs (129 rules incl. the control: one damage job and two case jobs each; untestable sides return at once).
Estimated 4-5 h on 4 workers. The user restarts the Mac, then seals, commits, tags and runs it in Terminal.

## Exposure
Known: everything about the radius-1 family, the testable count above, the species counts. Not known: any case,
elasticity or damage value in this family.

## Lay version
We found that rough collisions leave marks that remember the order of events, but we noticed it after looking, and
the worlds we had left were too few to check it fairly. So we built a new family of worlds: the same perfect world as
before, but where each cell also feels cells two steps away, with small changes to its rules. There are 85 kinds of
these worlds we can test, none of which anyone has looked at. Same questions, same pass marks, written down first.
