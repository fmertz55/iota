# MIR-REVERSIBLE-RELAY-002: how long can someone who does not know the random draws still read the message? (v0.1)

Status: **requested and approved by the user 2026-12-26 ("Draft and do relay-002!"). Bars set by Claude on synthetic data and
exposed worlds. Frozen by the sha256 seal relay2_seal.json before any new rule was simulated. Git tag to be added by the user.**
Code: relay2.py; relay1.py and relay_engine.cpp imported unchanged. Parent: RELAY-001 (its audit found the faults fixed here).

## Lay version
One messenger carries a message into an empty world and leaves a footprint. A stranger walks across it, and that stranger alone
carries on. Nobody downstream knows how far apart, in what step, or who the strangers were. How many handovers until nobody can
tell which message was sent? Can we predict that from the footprints alone? And if two strangers read every footprint, and at the
end we take a vote, does the message last longer by the amount theory says: the square root of the number of copies?

## What changed from RELAY-001
1. **The reader does not know the draws** (premise P7). Signals compare whole distributions of outcomes, never paired runs.
2. **One traveller is passed on**, the foremost, not the crowd.
3. **An unfinished class is never a hit:** it is scored against the last handover and counted as a full miss.
4. **Fresh rules only.** H2 of RELAY-001 (kind of carrier) is dropped: this family has too few fixed records to test it.

## Rules and messages
Fresh double flips of embedded RCA54 at radius 2, one per symmetry class, none in FORM-002 or RELAY-001 (183 available; seed
20261228). The first 100 are screened: a calibration table (100 draws per state) picks the two catalogued right-moving messages
that are easiest to tell apart after 3 handovers, and the class is used if that separation is >= 0.12. First 30 such classes.
Calibration draws are never reused.

## One handover
Message (aged 0-7 vacuum periods) + random fresh target at distance 24-87 and random phase, 2400 ticks, travellers cleared: the
**record**. One random fresh traveller crosses it, 4000 ticks: all that comes out is the **role** outcome; the foremost onward
traveller (else reflected) is the next message. If nothing comes out, the next world starts with only a fresh traveller.

## Signals
2 AUC - 1 for telling message A from B (0 = guessing, 1 = certain), from scores learned on one half of the chains and tested on
the other half. Record: exact shape, width, left 32 cells, right 32 cells, scores added. Role: the exact set of travellers.
- **Fidelity g:** weighted slope of log record signal over handovers 2-4 (12000 chains per message). Record only.
- **Role lifetime:** handovers after the second until the role signal is 1/e of its value there (8000 separate chains, 10
  handovers). **Prediction:** -1 / ln g. No fitted constant.
- **Votes:** b readers per record, scores of all b^k readers added at depth k. b = 2: depth 5, 1000 trees per message. b = 3:
  depth 4, 400 trees. Scores learned on separate single chains.

## Validity
V_control: embedded RCA54 leaves no record in 2000 meetings. V_null: the same message against itself gives a signal beyond 0.052 in at
most 20% of classes. V_replay: fast engine equal to rad2.step on two runs per class.

## Hypotheses (fewer than 8 classes: inconclusive)
- **H1, the record predicts the reader:** median |predicted - observed| / observed <= 0.25, **and** mean log error at least 30%
  smaller than guessing every class has the average lifetime of the others. Scored classes: record signal >= 0.08 at handover 2,
  >= 0.04 at 3, above 0 at 4; role signal >= 0.08 at 2.
- **H2, copies count as their square root:** R = (vote fading rate, handovers 2-5, two copies) / (single-reader fading rate, same
  handovers), rates on the d-prime scale. Supported if the median R is between 2^(1/4) and 2^(3/4) (nearer sqrt 2 than 1 or 2) and
  its 95% bootstrap interval excludes 1 and 2. R = 1: copies do not help. R = 2: they count in full.
- Descriptive: three copies against sqrt 3; bias of H1; spread of lifetimes; record width.

## Power, on synthetic data (200 worlds each)
True effect: H1 passes 96%, H2 100%. Record unrelated to role: H1 0%. Two-speed fading: H1 2%. Copies useless or counting in
full: H2 0%.

## What may be said, and what may not
- H1: "in fresh rules, how faithfully a record is copied predicts how long an ordinary reader can use it." This is what a memoryless
  relay should do; the finding is that these lattices are such relays at the level of records. Not evidence of a new law.
- H2: a measured instance of the known vote-counting threshold, copies x fidelity^2 = 1 (Kesten and Stigum 1966; Mossel and Peres
  2003). It would amend ICP's "fidelity" to "fidelity x square root of copies" for readers who only see outcomes.
- Neither shows "whatever the carrier is made of". That needs text or a living system.

## Exposure
Pilots used 21 exposed classes only (17 from RELAY-001, 4 at radius 1); four of them shaped the measures. No new rule was simulated.
The prior_art.py gate has not been run for this target.
