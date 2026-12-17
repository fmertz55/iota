# ARROW: Order records and the loss of initial-state information share one cause in reversible cellular automata

Source: `targets.yaml`
Gated: yes · ranking: `sentence-transformers/all-MiniLM-L6-v2` · generated 2026-12-16

## Statement ranked against

> Order records and the loss of initial-state information share one cause in reversible cellular automata Across many reversible second-order cellular automata, the rules whose particle collisions leave a record of collision order in the background are the same rules in which a local observer loses the ability to tell apart different initial states, while integrable rules keep no order records and retain initial-state information locally. The strength of the order record and the rate of local loss of initial-state information are correlated across rules, beyond what damage spreading explains. Records of the past and the arrow of time from coarse-graining are two signatures of the same broken integrability.  Thermalization and its absence in integrable systems; generalized Gibbs ensembles; integrability breaking; Loschmidt echo and irreversibility in reversible dynamics; coarse-grained entropy production; memory of initial conditions; records and the thermodynamic arrow of time; Rule 54 and its deformations.

## Seeds

- `arxiv:2106.01292` → resolved: Prosen 2021: Reversible Cellular Automata as Integrable Interactions Round-a-Face: Deterministic, Stoch
- `arxiv:2603.25424` → resolved: Paletta & Prosen 2026: On the integrability structure of the deformed rule-54 reversible cellular automaton
- `title:Exact thermalization dynamics in the Rule 54 quantum cellular automaton` → resolved: Klobas et al. 2020: Exact Thermalization Dynamics in the "Rule 54" Quantum Cellular Automaton.
- `title:Integrability breaking in the Rule 54 cellular automaton` → resolved: Lopez-Piqueres et al. 2022: Integrability breaking in the Rule 54 cellular automaton
- `title:Memory systems, computation, and the second law of thermodynamics` → resolved: Wolpert 1992: Memory systems, computation, and the second law of thermodynamics

## Gate: 10 open in the top 10

Paste and edit under `verdicts:` in `prior_art/triage.yaml`, or use `python3 scripts/prior_art.py triage ...`:

```yaml
  ARROW:
    "doi:10.5281/zenodo.24112839": {verdict: TODO, note: ""}  # Lyoubi-Idrissi 2026: Irreversibility as a Law of Nature
    "doi:10.5281/zenodo.19611259": {verdict: TODO, note: ""}  # 黄 2026: The Settlement Origin of the Arrow of Time: Two-Phase Informat
    "doi:10.5281/zenodo.17943544": {verdict: TODO, note: ""}  # Richards 2025: No Commitment Without Loss: Irreversible Coarse-Grainin
    "doi:10.1007/978-3-642-74554-6_78": {verdict: TODO, note: ""}  # Takesue 1989: The Thermodynamic Behavior of Elementary Reversible Cell
    "arxiv:2603.22439": {verdict: TODO, note: ""}  # Nahum & Roy 2026: The damage spreading transition: a hierarchy of reno
    "arxiv:1905.10391": {verdict: TODO, note: ""}  # Costa & Melo 2019: Coarse Graining of Partitioned Cellular Automata
    "doi:10.1103/physrevlett.59.2499": {verdict: TODO, note: ""}  # Takesue 1987: Reversible Cellular Automata and Statistical Mechanics
    "doi:10.1007/bf01044442": {verdict: TODO, note: ""}  # Takesue 1989: Ergodic properties and thermodynamic behavior of element
    "arxiv:2109.09709": {verdict: TODO, note: ""}  # Ebtekar 2021: Information dynamics and the arrow of time
    "doi:10.13097/archive-ouverte/unige:96244": {verdict: TODO, note: ""}  # Chliamovitch 2017: Information theory and maximum entropy principles i
```

## Candidates

Verdicts: `same` they already have this result; we cite it and do not claim it; `generalizes` their result contains ours as a case; we cite and narrow our claim; `special_case` ours contains theirs; we cite it as the known case; `differs` close, but a stated difference keeps our claim (note says what); `background` relevant method or context, not a competing result; `irrelevant` matched words, not the idea

### 1. Irreversibility as a Law of Nature  
score 0.652 · Abderrahim Lyoubi-Idrissi · 2026 · Zenodo (CERN European Organization for Nuclear Research) · cited by 0  
key `doi:10.5281/zenodo.24112839` · https://doi.org/10.5281/zenodo.24112839  
**NEW** · found by: openalex/query

> The fundamental laws of physics are time-reversal invariant. The arrow of time and the definiteness of measurement outcomes are therefore usually attributed to assumptions outside the dynamics: coarse-graining with a low-entropy initial state, and a collapse postulate or an observer. We propose instead that irreversibility is itself a law of nature. Time evolution is a semigroup. An entry, once made, cannot be undone, and an earlier state can recur only through a new forward process, suppressed by $e^{-\Delta S/k_B}$. The entropy entered in the causal past forms a scalar memory field, which defines the direction of time at every event. We state the dynamical law without new dimensional constants. Entries occur where energy enters a quantum-chaotic subsystem and produces entropy. Their rate is bounded by the Thouless time. Free fields, integrable systems and matter in equilibrium are left …

### 2. The Settlement Origin of the Arrow of Time: Two-Phase Information Conservation and the Emergence of Irreversibility  
score 0.630 · 琼金 黄 · 2026 · Zenodo (CERN European Organization for Nuclear Research) · cited by 0  
key `doi:10.5281/zenodo.19611259` · https://doi.org/10.5281/zenodo.19611259  
**NEW** · found by: openalex/query

> AbstractThe origin of the arrow of time—why entropy always increases, why we can only remember the past—is one of the deepest puzzles in physics. Boltzmann’s statistical explanation attributes entropy increase to a low-entropy “past hypothesis,” but it does not explain the origin of this initial condition itself. Landauer’s principle reveals a quantitative connection between information erasure and heat dissipation, yet it does not answer why information erasure is fundamentally irreversible. This paper proposes a unified solution within the two-phase information conservation framework: the arrow of time is the macroscopic statistical manifestation of the irreversibility of information settlement between the material phase (Ξ) and the information phase (Ω). Each information settlement event simultaneously produces four outcomes: formation of an information record, local collapse of the m …

### 3. No Commitment Without Loss: Irreversible Coarse-Graining as a Necessary Condition for Persistent State-Dependent Significance  
score 0.625 · Samuel Richards · 2025 · Zenodo (CERN European Organization for Nuclear Research) · cited by 0  
key `doi:10.5281/zenodo.17943544` · https://doi.org/10.5281/zenodo.17943544  
**NEW** · found by: openalex/query; also retrieved for DESCRIBE

> Why do some distinctions matter long after they are formed, while others vanish without consequence? This paper argues that perfectly reversible systems can process information indefinitely, yet cannot commit to distinctions in ways that remain causally significant for their own future evolution. We establish a necessary-condition result: systems governed by bijective (fully reversible) dynamics admit no dynamically privileged partitions of state space. Without irreversible coarse-graining, distinctions cannot become persistently operative—even when information is perfectly preserved. The contribution is conceptual rather than thermodynamic bookkeeping. Irreversibility is shown to be required not merely as an energetic cost (à la Landauer), but as a structural prerequisite for depth of commitment—the stabilization of distinctions as causally entrenched features of a system’s ongoing dyna …

### 4. The Thermodynamic Behavior of Elementary Reversible Cellular Automata  
score 0.620 · Shinji Takesue · 1989 · Springer series in synergetics · cited by 0  
key `doi:10.1007/978-3-642-74554-6_78` · https://doi.org/10.1007/978-3-642-74554-6_78  
**NEW** · found by: not retrieved for this target; also retrieved for BREAK

### 5. The damage spreading transition: a hierarchy of renormalization group fixed points  
score 0.614 · Adam Nahum, Sthitadhi Roy · 2026 · arXiv · cited by 0  
key `arxiv:2603.22439` · https://arxiv.org/abs/2603.22439  
**NEW** · found by: not retrieved for this target; also retrieved for BREAK

> Deterministic classical cellular automata can be in two phases, depending on how irreversible the dynamical rules are. In the strongly irreversible phase, trajectories with different initial conditions coalesce quickly, while in the weakly irreversible phase, trajectories with different initial conditions can remain different for a time exponential in the system volume. The transition between these phases is referred to as the damage-spreading transition (the "damaged" sites are those that differ between the trajectories). We develop a theory for this transition. In the simplest and most generic setting, the transition is known to be related to directed percolation, one of the best-studied nonequilibrium phase transitions. However, we show that full theory of the damage-spreading critical point is richer than directed percolation, and contains an infinite hierarchy of sectors of local ob …

### 6. Coarse Graining of Partitioned Cellular Automata  
score 0.610 · Pedro C. S. Costa, Fernando de Melo · 2019 · Macquarie University · cited by 11  
key `arxiv:1905.10391` · https://arxiv.org/abs/1905.10391  
**NEW** · found by: not retrieved for this target; also retrieved for DESCRIBE

> Partitioned cellular automata are known to be an useful tool to simulate linear and nonlinear problems in physics, specially because they allow for a straightforward way to define conserved quantities and reversible dynamics. Here we show how to construct a local coarse graining description of partitioned cellular automata. By making use of this tool we investigate the effective dynamics in this model of computation. All examples explored are in the scenario of lattice gases, so that the information lost after the coarse graining is related to the number of particles. It becomes apparent how difficult it is to remain with a deterministic dynamics after coarse graining. Several examples are shown where an effective stochastic dynamics is obtained after a deterministic dynamics is coarse grained. These results suggest why random processes are so common in nature.

### 7. Reversible Cellular Automata and Statistical Mechanics  
score 0.609 · Shinji Takesue · 1987 · Physical Review Letters · cited by 70  
key `doi:10.1103/physrevlett.59.2499` · https://doi.org/10.1103/physrevlett.59.2499  
**seen in docs/literature/order_break_search_records_2026-11-23.csv · untriaged** · found by: snowball/backward; also retrieved for BREAK, ORDER

> Reversible cellular automata are used to investigate the thermodynamic behavior of large systems. Additive conserved quantities are regarded as the energy of these models. By the consideration of a large system as the sum of a subsystem and a heat bath, it is numerically shown that a canonical distribution is realized under certain conditions concerning the conserved quantities.

### 8. Ergodic properties and thermodynamic behavior of elementary reversible cellular automata. I. Basic properties  
score 0.605 · Shinji Takesue · 1989 · Journal of Statistical Physics · cited by 30  
key `doi:10.1007/bf01044442` · https://doi.org/10.1007/bf01044442  
**NEW** · found by: not retrieved for this target; also retrieved for BREAK

### 9. Information dynamics and the arrow of time  
score 0.601 · Aram Ebtekar · 2021 · arXiv · cited by 3  
key `arxiv:2109.09709` · https://arxiv.org/abs/2109.09709  
**NEW** · found by: openalex/query, snowball/forward; also retrieved for DESCRIBE

> Why does time appear to pass irreversibly? To investigate, we introduce a class of partitioned cellular automata (PCAs) whose cellwise evolution is based on the chaotic baker's map. After imposing a suitable initial condition and restricting to a macroscopic view, we are left with a stochastic PCA (SPCA). When the underlying PCA's dynamics are reversible, the corresponding SPCA serves as a model of emergent time-reversal asymmetry. Specifically, we prove that its transition probabilities are homogeneous in space and time, as well as Markov relative to a Pearlean causal graph with timelike future-directed edges. Consequently, SPCAs satisfy generalizations of the second law of thermodynamics, which we term the Resource and Memory Laws. By subjecting information-processing agents (e.g., human experimenters) to these laws, we clarify issues regarding the Past Hypothesis, Landauer's principle …

### 10. Information theory and maximum entropy principles in non-equilibrium statistical physics  
score 0.597 · Gregor Chliamovitch · 2017 · Archive ouverte UNIGE (University of Geneva) · cited by 1  
key `doi:10.13097/archive-ouverte/unige:96244` · https://doi.org/10.13097/archive-ouverte/unige:96244  
**NEW** · found by: openalex/query

> Complexity is often envisaged as the impossibility of reconstructing the whole of a system from the knowledge of its parts. When a probabilistic description is in order, a mathematically rigorous way to formalize this intuition is to rely on the principle of maximum entropy as a tool to infer probability distributions from structural or observational constraints. This thesis aims at evaluating this heuristic criterion in three different contexts. First, we consider the case where the transition matrix generating a discrete and finite Markov process has to be rebuilt from observed autocorrelation, with an emphasis on short historical samples. Second, we examine how maximum entropy methods and information theory can be linked to complexity as usually expressed in the particular context of cellular automata. The last part reconsiders key assumptions underlying kinetic theory of gases from t …

### 11. Cellular automata reversible over limit set  
score 0.593 · Siamak Taati · ? ·  · cited by 3  
key `openalex:W2400729886` · http://citeseerx.ist.psu.edu/viewdoc/summary?doi=10.1.1.98.6077  
**NEW** · found by: not retrieved for this target; also retrieved for BREAK

> Reversibility of dynamics is a fundamental feature of nature, as it is currently believed that all physical processes are reversible in the ultimate microscopic scale. In this paper, we consider cellular automata (CA) whose dynamics are reversible when restricted to the limit set; i.e., those that obey reversibility in equilibrium. We exploit standard topological and combinatorial arguments to show that the limit set, in this case, is a mixing subshift of finite type (SFT), and is reached in finite time. In one dimensional case, any mixing SFT which contains at least one homogeneous configuration, may arise this way. We also discuss the decidability of two related algorithmic questions.

### 12. Transfer entropy in physical systems and the arrow of time  
score 0.588 · Richard E. Spinney, Joseph T. Lizier, Mikhail Prokopenko · 2016 · Physical review. E · cited by 56  
key `doi:10.1103/physreve.94.022135` · https://doi.org/10.1103/physreve.94.022135  
**NEW** · found by: not retrieved for this target; also retrieved for REACH

> Recent developments have cemented the realization that many concepts and quantities in thermodynamics and information theory are shared. In this paper, we consider a highly relevant quantity in information theory and complex systems, the transfer entropy, and explore its thermodynamic role by considering the implications of time reversal upon it. By doing so we highlight the role of information dynamics on the nuanced question of observer perspective within thermodynamics by relating the temporal irreversibility in the information dynamics to the configurational (or spatial) resolution of the thermodynamics. We then highlight its role in perhaps the most enduring paradox in modern physics, the manifestation of a (thermodynamic) arrow of time. We find that for systems that process information such as those undergoing feedback, a robust arrow of time can be formulated by considering both t …

### 13. Coarse-graining of cellular automata, emergence, and the predictability of complex systems  
score 0.588 · Navot Israeli, Nigel D. Goldenfeld · 2006 · Physical Review E · cited by 118  
key `doi:10.1103/physreve.73.026203` · https://doi.org/10.1103/physreve.73.026203  
**NEW** · found by: not retrieved for this target; also retrieved for DESCRIBE

> We study the predictability of emergent phenomena in complex systems. Using nearest-neighbor, one-dimensional cellular automata (CA) as an example, we show how to construct local coarse-grained descriptions of CA in all classes of Wolfram's classification. The resulting coarse-grained CA that we construct are capable of emulating the large-scale behavior of the original systems without accounting for small-scale details. Several CA that can be coarse-grained by this construction are known to be universal Turing machines; they can emulate any CA or other computing devices and are therefore undecidable. We thus show that because in practice one only seeks coarse-grained information, complex physical systems can be predictable and even decidable at some level of description. The renormalization group flows that we construct induce a hierarchy of CA rules. This hierarchy agrees well with app …

### 14. Is Time Real? Entropy, Relativity, and the Human Experience of Time: A Theoretical and Computational Exploration of the Arrow of Time  
score 0.587 · Bassel Hamada Ibrahim Alsayed Abouhashem · 2026 · Zenodo (CERN European Organization for Nuclear Research) · cited by 0  
key `doi:10.5281/zenodo.20436073` · https://doi.org/10.5281/zenodo.20436073  
**NEW** · found by: openalex/query

> This preprint investigates whether the directional flow of time is a fundamental feature of reality or an emergent phenomenon arising from entropy increase, physical records, and memory. The paper reviews time in classical mechanics, special relativity, general relativity, thermodynamics, and philosophy of time, then develops a simple one-dimensional binary mixing simulation to illustrate macroscopic irreversibility. The computational model begins in a highly ordered state and evolves through random reversible pairwise swaps. Local block entropy and an order parameter are tracked over time. The results show that an initially ordered configuration rapidly evolves toward a high-entropy mixed state, supporting the idea that the arrow of time can emerge statistically from low-entropy initial conditions rather than from a fundamental time-asymmetric microscopic rule. This work is shared as a  …

### 15. Structured Fluctuations and the Information Dynamics of Self-Maintenance in Growing Neural Cellular Automata  
score 0.586 · Atsushi Masumori, Hiroki Sato, Takashi Ikegami · 2026 · Entropy · cited by 1  
key `doi:10.3390/e28080893` · https://doi.org/10.3390/e28080893  
**NEW** · found by: not retrieved for this target; also retrieved for REACH

> Growing Neural Cellular Automata (GNCA) are capable of robust self-maintenance and self-repair, yet the internal dynamical mechanisms that support these capabilities remain poorly understood. Here, we investigate the role of internal fluctuations-temporal micro-variability of hidden channel states-in a trained GNCA model, hypothesizing that they constitute a functional component of the dynamics rather than merely residual stochastic noise. We analyzed the trained model through dynamical-systems analysis (low-dimensional embedding and recurrence analysis of collective state trajectories) and information-theoretic analysis (transfer entropy and partial information decomposition), including its response to localized damage and to suppression of small-magnitude updates. These analyses show that internal fluctuations are spatially structured, dynamically coupled to an attracting collective st …

### 16. Foundations of algorithmic thermodynamics.  
score 0.579 · Aram Ebtekar, Marcus Hutter · 2023 · Physical Review E · cited by 14  
key `doi:10.1103/physreve.111.014118` · https://doi.org/10.1103/physreve.111.014118  
**NEW** · found by: not retrieved for this target; also retrieved for PERSIST

> Gács's coarse-grained algorithmic entropy leverages universal computation to quantify the information content of any given physical state. Unlike the Boltzmann and Gibbs-Shannon entropies, it requires no prior commitment to macrovariables or probabilistic ensembles, rendering it applicable to settings arbitrarily far from equilibrium. For measure-preserving dynamical systems equipped with a Markovian coarse graining, we prove a number of fluctuation inequalities. These include algorithmic versions of Jarzynski's equality, Landauer's principle, and the second law of thermodynamics. In general, the algorithmic entropy determines a system's actual capacity to do work from an individual state, whereas the Gibbs-Shannon entropy gives only the mean capacity to do work from a state ensemble that is known a priori.

### 17. Memory, the fork asymmetry, and the initial state  
score 0.579 · Athamos Stradis · 2021 · Synthese · cited by 11  
key `doi:10.1007/s11229-021-03214-4` · https://doi.org/10.1007/s11229-021-03214-4  
**NEW** · found by: snowball/forward

> Why do we have records of the past and not the future? Entropic explanations for this ‘record asymmetry’ have been popular ever since Boltzmann. Foremost amongst these is Albert and Loewer’s account, which explains the record asymmetry using a low-entropy initial macrostate (the ‘Past Hypothesis’) plus an initial probability distribution. However, the details of how this initial state underpins the record asymmetry are not fully specified. In this paper I attempt to plug this explanatory gap in two steps. First, I suggest the record asymmetry is more immediately explained by the ‘fork asymmetry’, which their picture omits. Second, by relating the fork asymmetry to an initial state that’s metaphysically similar to theirs, I clarify how this ultimately underpins the record asymmetry.

### 18. Too Good to be True: Entropy, Information, Computation and the Uninformed Thermodynamics of Erasure  
score 0.577 · J. Norton · 2026 · Philosophia Scientiæ · cited by 1  
key `doi:10.1017/psa.2026.10221` · https://doi.org/10.1017/psa.2026.10221  
**NEW** · found by: not retrieved for this target; also retrieved for PERSIST

> The notion that theories of information and computation can augment and even complete thermodynamics has proven too enticing for many to resist, even though careful analysis has long shown that the notion fails. In so far as the results of this information-computation theoretic literature succeed, they are merely tendentious relabeling of mundane thermodynamics. When they go beyond it, they fail. The difficulties include an unsustainable conflation by Landauer’s principle of the dynamic probabilities of thermalization with the static probabilities of memory devices. The most serious failure is an enduring neglect of the import of thermodynamic fluctuations.

### 19. Boundary Maintenance and the Second Law under Finite Memory: Irreversible Record Reuse, Entropy Ledgers, and Operational Time Arrows  
score 0.577 · Yining Wu · 2026 · PhilPapers (PhilPapers Foundation) · cited by 4  
key `doi:10.5281/zenodo.20255128` · https://doi.org/10.5281/zenodo.20255128  
**NEW** · found by: openalex/query

> Official website: distinctiontheory.orgPublic portal for the start guide, papers, claim status, failure registry, prior-art boundary, and citation resources. Canonical GitHub repository:https://github.com/yiningwu-research/Distinction-Theory FDS-O3 develops the third paper in the Operational Trident. O1 treated observation as finite stable record formation, O2 treated register time as causally ordered irreversible update, and O3 treats the Second Law as an operational channel instantiated by finite-memory boundary maintenance. This paper does not rederive the Second Law from distinction alone. It does not claim that mathematical coarse-graining is heat, that every update dissipates kBT ln 2, that all irreversibility is Landauer erasure, or that topological invariants violate thermodynamics. Its narrower claim is conditional: in a physically realized active finite distinction system, fini …

### 20. Thermodynamic and logical reversibilities revisited  
score 0.575 · Takahiro Sagawa · 2014 · Journal of Statistical Mechanics Theory and Experiment · cited by 141  
key `doi:10.1088/1742-5468/2014/03/p03025` · https://doi.org/10.1088/1742-5468/2014/03/p03025  
**NEW** · found by: not retrieved for this target; also retrieved for PERSIST

> We review and investigate the general theory of the thermodynamics of computation, and derive the fundamental inequalities that set the lower bounds of the work requirement and the heat emission during a computation. These inequalities constitute the generalized Landauer principle, where the information contents are involved in the second law of thermodynamics. We discuss in detail the relationship between the thermodynamic and logical reversibilities; the former is related to the entropy production in the total system including a heat bath, while the latter is related to the entropy change only in the logical states of the memory. In particular, we clarify that any logically irreversible computation can be performed in a thermodynamically reversible manner in the quasi-static limit, which does not contradict the conventional Landauer principle. Our arguments would serve as the theoretic …

### 21. Algorithmic Entropy and Landauer’s Principle Link Microscopic System Behaviour to the Thermodynamic Entropy  
score 0.573 · S. Devine · 2018 · Entropy · cited by 1  
key `doi:10.3390/e20100798` · https://doi.org/10.3390/e20100798  
**NEW** · found by: not retrieved for this target; also retrieved for PERSIST

> Algorithmic information theory in conjunction with Landauer’s principle can quantify the cost of maintaining a reversible real-world computational system distant from equilibrium. As computational bits are conserved in an isolated reversible system, bit flows can be used to track the way a highly improbable configuration trends toward a highly probable equilibrium configuration. In an isolated reversible system, all microstates within a thermodynamic macrostate have the same algorithmic entropy. However, from a thermodynamic perspective, when these bits primarily specify stored energy states, corresponding to a fluctuation from the most probable set of states, they represent “potential entropy”. However, these bits become “realised entropy” when, under the second law of thermodynamics, they become bits specifying the momentum degrees of freedom. The distance of a fluctuation from equilib …

### 22. Transient fractality as a mechanism for emergent irreversibility in chaotic Hamiltonian dynamics  
score 0.570 · Yûto Murashita, Naoto Kura, Masahito Ueda · 2018 · arXiv · cited by 3  
key `arxiv:1802.10483` · https://arxiv.org/abs/1802.10483  
**NEW** · found by: openalex/query

> Understanding irreversibility in macrophysics from reversible microphysics has been the holy grail in statistical physics ever since the mid-19th century. Here the central question concerns the arrow of time, which boils down to deriving macroscopic emergent irreversibility from microscopic reversible equations of motion. As suggested by Boltzmann, this irreversibility amounts to improbability (rather than impossibility) of the second-law-violating events. Later studies suggest that this improbability arises from a fractal attractor which is dynamically generated in phase space in reversible dissipative systems. However, the same mechanism seems inapplicable to reversible conservative systems, since a zero-volume fractal attractor is incompatible with the nonzero phase-space volume, which is a constant of motion due to the Liouville theorem. Here we demonstrate that in a Hamiltonian syst …

### 23. Entropy augmentation through subadditive excess: information theory in irreversible processes  
score 0.568 · Jürgen T. Stockburger · 2025 · The European Physical Journal Special Topics · cited by 1  
key `doi:10.1140/epjs/s11734-025-01923-2` · https://doi.org/10.1140/epjs/s11734-025-01923-2  
**NEW** · found by: openalex/query

> Within its range of applicability, the Boltzmann equation seems unique in its capacity to accurately describe the transition from almost any initial state to a self-equilibrated thermal state. Using information-theoretic methods to rephrase the key idea of Maxwell and Boltzmann, the Stoßzahlansatz, a far more general, abstract ansatz is developed. An increase in the Gibbs–Shannon–von Neumann entropy results without the usual coarse-graining. The mathematical structure of the ansatz also provides avenues for efficient computation and simulation.

### 24. Dynamical reversibility and a new theory of causal emergence based on SVD  
score 0.566 · Jiang Zhang, Ruyi Tao, Keng Hou Leong, Mingzhe Yang et al. · 2025 · npj Complexity · cited by 25  
key `doi:10.1038/s44260-025-00028-0` · https://doi.org/10.1038/s44260-025-00028-0  
**NEW** · found by: openalex/query; also retrieved for GC-004, GC-005

> The theory of causal emergence (CE) with effective information (EI) posits that complex systems can exhibit CE, where macro-dynamics show stronger causal effects than micro-dynamics. A key challenge of this theory is its dependence on coarse-graining method. In this paper, we introduce a fresh concept of approximate dynamical reversibility derived from the singular value decomposition(SVD) of the Markov chain and establish a novel framework for CE based on this. We find that the essence of CE lies in the presence of redundancy, represented by irreversible and correlated information pathways within the Markov dynamics. Therefore, CE can be quantified as the potential maximal efficiency increase for dynamical reversibility or information transmission. We also demonstrate a strong correlation between the approximate dynamical reversibility and EI, establishing an equivalence between the SVD …

### 25. Reversible cellular automata in presence of noise rapidly forget everything  
score 0.559 · Siamak Taati · 2021 · International Workshop on Cellular Automata and Discrete Complex Systems · cited by 3  
key `doi:10.4230/oasics.automata.2021.3` · https://doi.org/10.4230/oasics.automata.2021.3  
**NEW** · found by: not retrieved for this target; also retrieved for SHADOW

> We consider reversible and surjective cellular automata perturbed with noise. We show that, in the presence of positive additive noise, the cellular automaton forgets all the information regarding its initial configuration exponentially fast. In particular, the state of a finite collection of cells with diameter n becomes indistinguishable from pure noise after O(log n) time steps. This highlights the seemingly unavoidable need for irreversibility in order to perform scalable reliable computation in the presence of noise.

