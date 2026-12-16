# Prior-art triage notes, STRESS-001 T6 (first read, 2026-12-15)

Search: `scripts/prior_art.py` sweep (OpenAlex with key, arXiv; Semantic Scholar from the earlier cache), snowball and
report for ORDER, BREAK, REACH. Pool 3,927 papers. Ranking TF-IDF (word matching; sentence-transformers not installed).

First read (titles and abstracts) found **no candidate that already has the result**: order of two collisions held
by the background and read back by later particles, growing as rules leave integrability. 64 verdicts of
`background`, `irrelevant` or `special_case` are written to `triage.yaml` (marked "claude-first-read; to be confirmed
by DC"). Change any you disagree with by re-running `scripts/prior_art.py triage`.

## Left open: read in full before the gate (proposed verdict in brackets)
1. **Paletta & Prosen 2026**, On the integrability structure of the deformed rule-54 reversible cellular automaton
   (arXiv:2603.25424; J. Phys. A). Quantum and stochastic deformations of RCA54, studied for their integrability
   (the line of work keeps integrability while breaking superintegrability). Check: do they ever take deterministic
   integrability-breaking neighbours of RCA54, or any order dependence? [background]
2. **Lopez-Piqueres, Gopalakrishnan & Vasseur 2022**, Integrability breaking in the Rule 54 cellular automaton
   (J. Phys. A, doi:10.1088/1751-8121/ac6b66). Backscattering perturbation; thermalization and diffusion. Check: any
   history/order observable? [differs: transport, not records]
3. **Lamacraft 2013**, Diffractive scattering of three particles in one dimension: weak violations of the
   Yang-Baxter equation (PRA, doi:10.1103/physreva.87.012707). Closest physics analogue of "order matters when
   Yang-Baxter fails". [background; cite in the introduction]
4. **Adamatzky & Durand-Lose 2012**, Collision-Based Computing (doi:10.1007/978-3-540-92910-9_58), and Adamatzky 2002,
   New Media for Collision-Based Computing (doi:10.1007/978-1-4471-0129-1_14). Memory in stationary localizations
   read by later gliders. The difference must be stated sharply: our record is a background region left by two
   collisions, holding their order, read and reused by successive travellers, with exact integrable nulls.
   [differs]
5. **Lizier, Prokopenko & Zomaya 2010**, Information modification and particle collisions in distributed computation
   (Chaos, doi:10.1063/1.3486801). Local storage/transfer/modification at collisions; no order record read back.
   [differs]

## Added as seeds (snowball again)
ORDER: Prosen 2021 (arXiv:2106.01292), Lamacraft 2013, Lopez-Piqueres 2022. BREAK: Paletta & Prosen 2026, Prosen 2021,
Lopez-Piqueres 2022, Lamacraft 2013, Bagnoli-Rechtman-Ruffo 1992. REACH: Lizier 2010, Collision-Based Computing 2012.

## For STRESS-001 T3
Takesue 1987 (PRL 59, 2499), 1989, 1990 and 1997 classify and analyse the elementary reversible CA and their additive
conserved quantities: the reference for checking Q_k. Prosen 2021 reports that the deformed rule 54 model generically
has no local conserved quantity besides the net soliton current.
