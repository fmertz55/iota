# MIR-REVERSIBLE-RELAY-002: result (2026-12-26)

Contract v0.1, seal a0070a8c... (21:25 UTC, recorded in the spec doc before any new rule was simulated). Run 21:26 to 00:33 UTC, 57
jobs, no failures. The git commit of the contract had not been made when these results were read; the seal and the dated doc entry
are the evidence of order.

## Frozen verdicts: VALID run; H1 and H2 both INCONCLUSIVE
Only 5 of 14 classes carried a message long enough to score H1, and only 2 to score H2. The contract requires 8.

| Class | Fidelity g (record only) | Predicted lifetime | Observed lifetime (reader) | R, 2 copies |
|---|---|---|---|---|
| 4157407196 | 0.65 | 2.4 [1.9, 3.1] | 2.4 [1.9, 3.1] | 1.30 |
| 4283236292 | 0.60 | 2.0 [1.7, 2.2] | 2.2 [1.8, 2.5] | 1.34 |
| 4291592132 | 0.53 | 1.6 [1.4, 1.8] | 1.5 [1.3, 1.7] | - |
| 4291623900 | 0.42 | 1.2 [1.0, 1.5] | 1.4 [0.9, 2.1] | - |
| 4258066380 | 0.38 | 1.0 [0.9, 1.1] | 0.6 [0.3, 1.0] | - |

Lifetimes are handovers after the second. Ranges: test noise only. Not a verdict: median miss 10%, errors 62% smaller than guessing
the average. Three copies: R = 1.45 and 1.39 where sqrt 3 = 1.73 was expected.

## Audit
- Separate rescoring gives the same values. The best class repeated with 6000 fresh chains per message: role 0.44 0.23 0.14 0.10 0.07
  against 0.45 0.21 0.14 0.10 0.05.
- **Why so few classes:** the screening picked the best-looking pair from a noisy table (100 draws per state). The four classes with a
  lasting role signal at handover 3 (>= 0.10) had 53-84 message states. The ten without had 136-722 states, where chance alone makes
  some pair look different (screened separation 0.12-0.24, true signal 0.03 or less).
- The power calculation assumed every screened class carried a lasting message. That was wrong.
- Raw chains were not stored, only signals, so rescoring starts from the signals.

## What may be said
Nothing about H1 or H2 as hypotheses. As observation: in 5 fresh classes the record's fading predicted the reader's to within 15% in four and missed by 60% in the shortest-lived one.
In most of the family, a one-traveller message is unreadable to an uninformed reader within 2-3 handovers.

## For a successor (new contract; this test is not to be widened after its count was seen)
Confirm each candidate pair on fresh chains before it enters; screen many more rules; store the raw outcomes; expect R somewhat below
sqrt b at these depths and derive the finite-depth prediction in advance.
