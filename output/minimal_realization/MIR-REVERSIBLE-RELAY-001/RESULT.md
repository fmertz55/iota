# MIR-REVERSIBLE-RELAY-001: result (2026-12-26)

Contract v0.1, seal 5f3a451e... (18:13 UTC, before any test outcome). **Order of events:** the run started about one minute after the
seal; the git commit and tag (3ff9f79) followed at 13:34 EST, while it was running and before any outcome was read. Run: 237
jobs, 2 h 24 min, 4 workers, 0 chains lost. Verdicts by the sealed code; H1 and H3 reproduced by separate code.

## Frozen verdicts: VALID. H1, H2 and H3 all "supported". Two of the three do not mean what they say.
| Hypothesis | Frozen verdict | Number | Reading after audit |
|---|---|---|---|
| H1 fidelity predicts role lifetime | supported | median miss 0.06% (53 classes) | **Hollow.** 32 of 53 classes were still going at the 22-handover cap; in 26 the prediction was capped too, so the match is automatic |
| H2 the kind of carrier adds nothing | supported | error changes by -2% (bar 10%) | **Uninformative.** 50 of 53 records are growing, and a built-in 1.5x carrier effect would have been missed (cut 9.95%) |
| H3 copy number matters | supported | 13 of 14 classes; median miss 0.08 against 0.35 for fidelity alone | **Stands**, for differences between paired histories |

## Audit (after the verdicts; not pre-registered)
- **Where H1 could fail** (chosen on the prediction): predictions up to 11 handovers, 22 classes, median miss 10%; predictions of 4 to
  22, 10 classes, median miss at least 31%, and 6 of the 10 outlived the run. Lifetimes run longer than predicted in 20 of 27.
- **Fidelity is not one steady rate.** In most mid-range classes retention rises late in the chain (e.g. 0.79 early, 1.00 late):
  the lines that survive are the ones that copy well.
- **A lasting difference is not a lasting message.** 17 classes, 6 starting cases, 120 draws per history. A reader who does not
  know the random draws tells AB from BA with accuracy 0.56-0.89 after 1 handover, 0.49-0.64 after 4 and 0.50-0.59 after 8 (chance
  0.50), including classes with g near 1. In high-fidelity classes 25-127 travellers come out at each handover, so a small
  difference in a crowd persists without being readable. The reader is a simple lookup table; a better one might do better.

## What may be said
Records can write successor records with no shared material. With paired draws, two copies per record preserve a difference far
longer than one, close to the branching prediction. **It may not be said** that fidelity predicts role lifetime across carriers.

## Design faults to fix in a successor
1. The cap let undecided classes count as hits. 2. The role was read with the draws known (P7, local readers, was not honoured).
3. All outgoing travellers were moved, so messages grew into crowds. 4. Too few fixed records to test H2.
