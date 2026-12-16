# Outline: Physical Review E submission (draft 1, 2026-12-16)

**Working title:** Breaking integrability makes reversible cellular automata remember the order of collisions, in
records that later particles read

**Author:** Douglas Clark, Independent Researcher

Changes from draft 0 (2026-11-23): claims restated after STRESS-001 (pre-registered attempt to kill them) and FORM-001;
C2 narrowed; C4 strengthened; new robustness section; formation finding added (post hoc, replication pending as
FORM-002); disclosures. Every number below is from a frozen run or labelled post hoc.

## One-sentence claim
In one-dimensional second-order reversible cellular automata, the integrable rules RCA54 and RCA201 are exactly blind to
the order of two collisions (the known Yang-Baxter result). Their non-integrable neighbours record it, and the less
elastic the collisions and the fewer local conserved quantities the rule has, the more they record, in two rule
families (radius 1 and radius 2). Where collisions leave background records, the records hold the order, sometimes
alone, and later particles, including ones sent in thousands of steps later, read it back.

## Abstract (about 200 words, to be written)
Problem: integrability breaking is studied through charges, thermalization and transport; what the dynamics remembers
of its own history is not measured. Approach: matched worlds that differ only in the order of two collisions (exact
space-time translates); pre-registered tests with exact integrable controls, an independent reimplementation and a
literature gate. Results: C1-C4. Order matters far more than timing; the trend survives a damage-spreading control and
a collision-free integrability measure; background records are read back by new particles after 6,400 steps.

## Claims and evidence (pre-registered unless marked; frozen tags in the repository)
- **C1 Integrable zero (known; control).** RCA54 (second-order 250) and RCA201 (second-order 5): 0 order in 772 and 778
  touched cases (ORDER-002); reproduced by independent code, 200/200 (STRESS-001 T5). Cite Bobenko et al. 1993;
  Ablowitz et al. 2004, 2005 (order invariance from Yang-Baxter).
- **C2 Order memory grows as integrability breaks (headline, as narrowed).** Rules within table distance 3 of RCA54,
  merged into 15 symmetry classes (mirror and complement): rho(elasticity, order) = -0.70, permutation p = 0.005,
  stable to dropping any class (max p 0.016) and within the inelastic regime (rho -0.44) (STRESS-001 T2).
  Survives a damage-spreading control (partial -0.64, 95% CI [-0.95, -0.001]) and a background-blind elasticity; classes
  with local conserved quantities record less order (p = 0.016) (T1, T3). Order is special: delaying the second
  collision by one period changes the outcome far less often than swapping the order (median sham/order 0.00) (T1).
  **Narrowed:** the background's share of the order does not survive the damage-spreading control (partial -0.52,
  CI [-0.90, 0.13]); it is not claimed to track integrability.
- **C2 replicated in a second rule family (FORM-002).** RCA54 embedded at radius 2 with 1-2 table bits flipped,
  85 symmetry classes, radius-2 engine validated against the radius-1 pipeline and T5: rho(background-blind
  elasticity, order) = -0.61, p < 10^-5; partial on damage spreading -0.64, 95% CI [-0.76, -0.47].
- **C2' Records hold the order once formed (confirmed); "inelastic collisions make records" (refuted out of family).**
  Post hoc at radius 1, formation tracked background-blind elasticity (rho -0.81). Pre-registered at radius 2 it does
  not (rho -0.04, p = 0.71; 26 of 85 classes form no record although their collisions change species: inelasticity can
  go into the particles). What does generalize: once a record forms it holds the order (median share 1.00 over 59
  classes), independently of elasticity (rho 0.01, CI [-0.22, 0.23]). Report the radius-1 formation result as a
  post hoc observation that failed replication.
- **C3 Background records hold the order, sometimes alone.** 7 shadow-forming rules: order in 0.82-0.99 of cases,
  background-only in 823 cases (ORDER-002); robust to the mover-detector width (813 and 805 at widths 24 and 32)
  (STRESS-001 T4). The order is written in the record's content: both orders always leave a background.
- **C4 Records are causally live, reusable and durable.** With outgoing particles identical in species, position and
  delay, a later particle reads the order back in 588 cases (RCA54 0/1470) (ORDER-003); one record conditions 2.7-5.8
  of 6 successive encounters and persists in 97-100% (REACH-001/002); a new particle sent in after 6,400 steps still
  reads it in 573/588 cases (RCA54 0/100) (FORM-001 L). On a 4x larger ring nothing changes (T4). In one symmetry class
  (58/114) the growing record later overtakes the slower outgoing particles (FORM-001 G: contact in 107/107 late
  events, 0/20 controls), after which the order is visible in them as well.

## Sections
I. Introduction: integrability breaking in RCA54 and its observables (transport, thermalization, Lopez-Piqueres et al.
   2022); order invariance <=> Yang-Baxter (Ablowitz; continuum analogue: Lamacraft 2013, diffractive scattering); the
   open question: where does the history of collisions go when Yang-Baxter fails? One paragraph of motivation
   (records as physical constraints on later dynamics); no more.
II. Model and methods: second-order reversible ECA; convention table (our numbers vs Bobenko's RCA54/RCA201; our "201"
   pair is not RCA201); species catalogue (SPECIES-001); swap design and exact slot translation; coarse readout; touched
   criterion; elasticity (v2 and background-blind); symmetry classes; pre-registration, validity controls, kill rules.
III. Results: A. Integrable zero (C1). B. Order memory across the neighbourhood (C2). C. Records and where the order is
   held (C2', C3). D. Read-back, reuse and durability (C4).
IV. Robustness (new): sham timing control; damage spreading; conserved-quantity count; class-level statistics; detector
   width and ring size; independent reimplementation; literature gate. One table: each objection, test, outcome.
V. Discussion: why order and not timing; records vs particles (computational mechanics, collision-based computing:
   Adamatzky; information storage: Lizier); the narrowed background claim; growing records; limits (one family of
   rules, 1D, deterministic); outlook (redundancy of records, quantum switch analogues).
Appendix: A. Failed runs and fixes (ORDER-001 detector, BREAK-001 elasticity proxy, FORM-001 F underpowered).
   B. Sample sizes and validity per run. C. Code, data, contracts and tags.

## Figures (6)
1. Design: AB vs BA (and the sham) space-time diagrams, one shadow rule and RCA54.
2. Headline: order vs elasticity over symmetry classes, integrable zeros marked; inset sham/order.
3. Records: formation vs background-blind elasticity; conditional order share (C2').
4. Partition per rule: movers / background / background-only (C3).
5. Read-back: fraction read back, reach over 6 encounters, late reader at 6,400 steps (C4).
6. Robustness summary (or a table in IV).

## Disclosures (in Methods or the robustness section)
- STRESS-001's class-level T2 statistics were computed before freezing (during code testing).
- Timing checks rest on the target side: in the sampled read-back cases no reader-side particle survives.
- Coarse background counts are lower bounds (independent raw comparison finds more).
- C2' (formation) was found post hoc and failed its pre-registered replication (FORM-002); reported as such.
- The case construction is not mirror-symmetric (seeds anchored at their leftmost cell): all 15 late misses came from
  one side, exact reflections reproduce them 15/15 and design-built mirrors read back 15/15 (MIRROR-001).
- Rule 147's class was used in FORM-001 although rule 147 was an ORDER pair.

## Left out on purpose
CLOCK-001/002, SHADOW capacity (cite the Complex Systems paper), redshift, ICP beyond one paragraph.

## To do before prose
1. Done: FORM-002 (C2 replicated at radius 2; formation refuted; records hold order) and MIRROR-001.
2. Figure scripts (figure-style); recompute CIs at class level where figures use classes.
3. Check Bobenko et al. 1993 and the RCA201 identification against the original paper.
4. PRE length and format; arXiv endorsement.
5. Outside reader (STRESS-001 T7) on the full draft.
