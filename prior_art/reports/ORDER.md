# ORDER: Interaction order retained only by the background and read back by a later particle

Source: `targets.yaml`
Gated: yes · ranking: `sentence-transformers/all-MiniLM-L6-v2` · generated 2026-12-16

## Statement ranked against

> Interaction order retained only by the background and read back by a later particle When two collisions happen in different orders, the outgoing particles can be identical in species, position and timing while the background lattice differs. A later particle crossing the region carries away a different result depending on the order, so the order of past interactions remains causally effective through the background alone. In integrable controls the order leaves no such trace.  Non-commuting collisions; order dependence; Yang-Baxter relation; integrable versus non-integrable cellular automata; Rule 54; time shifts of solitons; hidden history.

## Seeds

- `title:On two integrable cellular automata` → resolved: Bobenko et al. 1993: On two integrable cellular automata
- `title:Rule 54: exactly solvable model of nonequilibrium statistical mechanics` → resolved: Buča et al. 2021: Rule 54: exactly solvable model of nonequilibrium statistical mechanics

## Gate: 9 open in the top 10

Paste and edit under `verdicts:` in `prior_art/triage.yaml`, or use `python3 scripts/prior_art.py triage ...`:

```yaml
  ORDER:
    "doi:10.1088/1367-2630/18/9/093020": {verdict: TODO, note: ""}  # Oreshkov & Giarmatzi 2016: Causal and causally separable processes
    "doi:10.1088/1751-8121/ac1dbf": {verdict: TODO, note: ""}  # Pozsgay 2021: A Yang–Baxter integrable cellular automaton with a four 
    "doi:10.1088/1751-8121/ac6b66": {verdict: TODO, note: ""}  # Lopez-Piqueres et al. 2022: Integrability breaking in the Rule 54 cell
    "arxiv:0707.0755": {verdict: TODO, note: ""}  # Jabeen & Gupte 2007: A cellular automaton identification of the univer
    "doi:10.3233/fi-222129": {verdict: TODO, note: ""}  # Redeker 2019: Number Conservation via Particle Flow in One-dimensional
    "doi:10.22331/q-2021-08-03-515": {verdict: TODO, note: ""}  # Perinotti 2021: Causal influence in operational probabilistic theories
    "doi:10.1103/physrevlett.122.250603": {verdict: TODO, note: ""}  # Alba et al. 2019: Operator Entanglement in Interacting Integrable Quan
    "doi:10.1103/physreve.104.054123": {verdict: TODO, note: ""}  # Gombor & Pozsgay 2021: Integrable spin chains and cellular automata wi
    "doi:10.1007/s11047-010-9222-0": {verdict: TODO, note: ""}  # Formenti et al. 2010: On the hierarchy of conservation laws in a cellu
```

## Candidates

Verdicts: `same` they already have this result; we cite it and do not claim it; `generalizes` their result contains ours as a case; we cite and narrow our claim; `special_case` ours contains theirs; we cite it as the known case; `differs` close, but a stated difference keeps our claim (note says what); `background` relevant method or context, not a competing result; `irrelevant` matched words, not the idea

### 1. Causal and causally separable processes  
score 0.551 · Ognyan Oreshkov, Christina Giarmatzi · 2016 · New Journal of Physics · cited by 259  
key `doi:10.1088/1367-2630/18/9/093020` · https://doi.org/10.1088/1367-2630/18/9/093020  
**NEW** · found by: not retrieved for this target; also retrieved for GC-004, GC-005

> The idea that events are equipped with a partial causal order is central to our understanding of physics in the tested regimes: given two pointlike events A and B , either A is in the causal past of B , B is in the causal past of A , or A and B are space-like separated. Operationally, the meaning of these order relations corresponds to constraints on the possible correlations between experiments performed in the vicinities of the respective events: if A is in the causal past of B , an experimenter at A could signal to an experimenter at B but not the other way around, while if A and B are space-like separated, no signaling is possible in either direction. In the context of a concrete physical theory, the correlations compatible with a given causal configuration may obey further constraints. For instance, space-like correlations in quantum mechanics arise from local measurements on joint  …

### 2. A Yang–Baxter integrable cellular automaton with a four site update rule  
score 0.517 · B. Pozsgay · 2021 · Journal of Physics A Mathematical and Theoretical · cited by 40  
key `doi:10.1088/1751-8121/ac1dbf` · https://doi.org/10.1088/1751-8121/ac1dbf  
**seen in docs/literature/order_break_search_records_2026-11-23.csv · untriaged** · found by: openalex/query, s2/query, snowball/forward; also retrieved for BREAK, INFO-FIRST, SHADOW

> We present a one dimensional reversible block cellular automaton, where the time evolution is dictated by a period 3 cycle of update rules. At each time step a subset of the cells is updated using a four site rule with two control bits and two action bits. The model displays rich dynamics. There are three types of stable particles, left movers, right movers and ‘frozen’ bound states that only move as an effect of scattering with the left and right movers. Multi-particle scattering in the system is factorized. We embed the model into the canonical framework of Yang–Baxter integrability by rigorously proving the existence of a commuting set of diagonal-to-diagonal transfer matrices. The construction involves a new type of Lax operator.

### 3. Integrability breaking in the Rule 54 cellular automaton  
score 0.511 · Javier Lopez-Piqueres, Sarang Gopalakrishnan, Romain Vasseur · 2022 · Journal of Physics A Mathematical and Theoretical · cited by 18  
key `doi:10.1088/1751-8121/ac6b66` · https://doi.org/10.1088/1751-8121/ac6b66  
**seen in docs/literature/order_break_search_records_2026-11-23.csv · untriaged** · found by: arxiv/query, openalex/query, s2/query, snowball/forward; also retrieved for BREAK, DESCRIBE, INFO-FIRST, SHADOW

> Cellular automata have recently attracted a lot of attention as testbeds to explore the emergence of many-body quantum chaos and hydrodynamics. We consider the Rule 54 model, one of the simplest interacting integrable models featuring two species of quasiparticles (solitons), in the presence of an integrability-breaking perturbation that allows solitons to backscatter. We study the onset of thermalization and diffusive hydrodynamics in this model, compute perturbatively the diffusion constant of tracer particles, and comment on its relation to transport coefficients.

### 4. A cellular automaton identification of the universality classes of spatiotemporal intermittency  
score 0.466 · Zahera Jabeen, Neelima Gupte · 2007 · arXiv · cited by 0  
key `arxiv:0707.0755` · https://arxiv.org/abs/0707.0755  
**NEW** · found by: not retrieved for this target; also retrieved for DP-PERSIST

> The phase diagram of the coupled sine circle map lattice shows spatio-temporal intermittency of two distinct types: spatio-temporal intermittency of the directed percolation (DP) class, and spatial intermittency which does not belong to this class. These two types of behaviour are seen to be special cases of the spreading and non-spreading regimes seen in the system. In the spreading regime, each site can infect its neighbours permitting an initial disturbance to spread, whereas in the non-spreading regime no infection is possible. The two regimes are separated by a line which we call the infection line. The coupled map lattice can be mapped on to an equivalent cellular automaton which shows a transition from a probabilistic cellular automaton (PCA) to a deterministic cellular automaton (DCA) at the infection line. Thus the existence of the DP and non-DP universality classes in the same  …

### 5. Number Conservation via Particle Flow in One-dimensional Cellular Automata  
score 0.462 · Markus Redeker · 2019 · Fundamenta Informaticae · cited by 8  
key `doi:10.3233/fi-222129` · https://doi.org/10.3233/fi-222129  
**NEW** · found by: not retrieved for this target; also retrieved for BREAK, SHADOW

> A number-conserving cellular automaton is a simplified model for a system of interacting particles. This paper contains two related constructions by which one can find all one-dimensional number-conserving cellular automata with one kind of particle. The output of both methods is a "flow function", which describes the movement of the particles. In the first method, one puts increasingly stronger restrictions on the particle flow until a single flow function is specified. There are no dead ends, every choice of restriction steps ends with a flow. The second method uses the fact that the flow functions can be ordered and then form a lattice. This method consists of a recipe for the slowest flow that enforces a given minimal particle speed in one given neighbourhood. All other flow functions are then maxima of sets of these flows. Other questions, like that about the nature of non-determini …

### 6. Causal influence in operational probabilistic theories  
score 0.462 · Paolo Perinotti · 2021 · Quantum · cited by 12  
key `doi:10.22331/q-2021-08-03-515` · https://doi.org/10.22331/q-2021-08-03-515  
**NEW** · found by: not retrieved for this target; also retrieved for GC-004, GC-005

> We study the relation of causal influence between input systems of a reversible evolution and its output systems, in the context of operational probabilistic theories. We analyse two different definitions that are borrowed from the literature on quantum theory—where they are equivalent. One is the notion based on signalling, and the other one is the notion used to define the neighbourhood of a cell in a quantum cellular automaton. The latter definition, that we adopt in the general scenario, turns out to be strictly weaker than the former: it is possible for a system to have causal influence on another one without signalling to it. Remarkably, the counterexample comes from classical theory, where the proposed notion of causal influence determines a redefinition of the neighbourhood of a cell in cellular automata. We stress that, according to our definition, it is impossible anyway to hav …

### 7. Upper bound on the products of particle interactions in cellular automata  
score 0.461 · Wim Hordijk, Cosma Rohilla Shalizi, James P. Crutchfield · 2001 · Physica D Nonlinear Phenomena · cited by 56  
key `doi:10.1016/s0167-2789(01)00252-4` · https://doi.org/10.1016/s0167-2789(01)00252-4  
**CITED in paper/bibliography.bib:hordijk2001upper** · found by: not retrieved for this target; also retrieved for DESCRIBE, REACH, SHADOW

### 8. Operator Entanglement in Interacting Integrable Quantum Systems: The Case of the Rule 54 Chain  
score 0.448 · Vincenzo Alba, Jérôme Dubail, Marko Medenjak · 2019 · Physical Review Letters · cited by 179  
key `doi:10.1103/physrevlett.122.250603` · https://doi.org/10.1103/physrevlett.122.250603  
**seen in docs/literature/order_break_search_records_2026-11-23.csv · untriaged** · found by: openalex/query, s2/query, snowball/backward, snowball/forward; also retrieved for BREAK

> In a many-body quantum system, local operators in the Heisenberg picture O(t)=e^{iHt}Oe^{-iHt} spread as time increases. Recent studies have attempted to find features of that spreading which could distinguish between chaotic and integrable dynamics. The operator entanglement-the entanglement entropy in operator space-is a natural candidate to provide such a distinction. Indeed, while it is believed that the operator entanglement grows linearly with time t in chaotic systems, we present evidence that it grows only logarithmically in generic interacting integrable systems. Although this logarithmic growth has been previously established for noninteracting fermions, there has been no progress on interacting integrable systems to date. In this Letter we provide an analytical upper bound on operator entanglement for all local operators in the "Rule 54" qubit chain, a cellular automaton model …

### 9. Integrable spin chains and cellular automata with medium-range interaction  
score 0.447 · Tamás Gombor, Balázs Pozsgay · 2021 · Physical review. E · cited by 106  
key `doi:10.1103/physreve.104.054123` · https://doi.org/10.1103/physreve.104.054123  
**seen in docs/literature/order_break_search_records_2026-11-23.csv · untriaged** · found by: openalex/query, snowball/forward; also retrieved for BREAK, DESCRIBE, SHADOW

> We study integrable spin chains and quantum and classical cellular automata with interaction range ℓ≥3. This is a family of integrable models for which there was no general theory so far. We develop an algebraic framework for such models, generalizing known methods from nearest-neighbor interacting chains. This leads to a new integrability condition for medium-range Hamiltonians, which can be used to classify such models. A partial classification is performed in specific cases, including U(1)-symmetric three-site interacting models, and Hamiltonians that are relevant for interaction-round-a-face models. We find a number of models which appear to be new. As an application we consider quantum brickwork circuits of various types, including those that can accommodate the classical elementary cellular automata on light cone lattices. In this family we find that the so-called Rule150 and Rule1 …

### 10. On the hierarchy of conservation laws in a cellular automaton  
score 0.447 · Enrico Formenti, Jarkko Kari, Siamak Taati · 2010 · Natural Computing · cited by 15  
key `doi:10.1007/s11047-010-9222-0` · https://doi.org/10.1007/s11047-010-9222-0  
**NEW** · found by: not retrieved for this target; also retrieved for BREAK

### 11. The dynamical origin of the universality classes of spatiotemporal intermittency  
score 0.444 · Zahera Jabeen, Neelima Gupte · 2010 · Physics Letters A · cited by 13  
key `doi:10.1016/j.physleta.2010.09.007` · https://doi.org/10.1016/j.physleta.2010.09.007  
**NEW** · found by: not retrieved for this target; also retrieved for DP-PERSIST

> Studies of the phase diagram of the coupled sine circle map lattice have identified the presence of two distinct universality classes of spatiotemporal intermittency viz. spatiotemporal intermittency of the directed percolation class with a complete set of directed percolation exponents, and spatial intermittency which does not belong to this class. We show that these two types of behavior are special cases of a spreading regime where each site can infect its neighbors permitting an initial disturbance to spread, and a non-spreading regime where no infection is possible, with the two regimes being separated by a line, the infection line. The coupled map lattice can be mapped on to an equivalent cellular automaton which shows a transition from a probabilistic cellular automaton to a deterministic cellular automaton at the infection line. The origins of the spreading-non-spreading transiti …

### 12. AN EXHAUSTIVE EXPERIMENTAL STUDY OF SYNCHRONIZATION BY FORCING ON ELEMENTARY CELLULAR AUTOMATA  
score 0.444 · Jean‐Baptiste Rouquier · 2008 · HAL · cited by 4  
key `openalex:W153135759` · https://hal.science/hal-00274006  
**NEW** · found by: not retrieved for this target; also retrieved for DP-PERSIST

> Abstract. We study a way of coupling two configurations of the same cellular automaton rule for all elementary cellular automata (ECA). We experimentally show that there are only two possible behaviors: either synchronization for all coupling strength, or a phase transition. This transition is shown to belong to the directed percolation universality class, even for a non chaotic rule and for rules with particles.

### 13. How local rules generate emergent structure in cellular automata  
score 0.444 · Manuel Marques-Pita · 2026 · arXiv · cited by 0  
key `arxiv:2604.00273` · https://arxiv.org/abs/2604.00273  
**CITED in paper/bibliography.bib:pita2026local** · found by: not retrieved for this target; also retrieved for DESCRIBE

> Cellular automata generate spatially extended, temporally persistent emergent structures from local update rules. No general method derives the mechanisms of that generation from the rule itself; existing tools reconstruct structure from observed dynamics. This paper shows that the look-up table contains a readable causal architecture and introduces a forward model to extract it. The key observation in elementary cellular automata (ECA) is that adjacent cells share input positions, so the prime implicants of neighbouring transitions overlap. That overlap can couple the transitions causally or leave them independent. We formalize each pairwise interaction as a tile. A finite-state, tiling transducer, $\mathcal{T}$, composes tiles across the CA lattice, tracking how coupling and independence propagate from one cell pair to the next. Structural properties of $\mathcal{T}$ are used to classi …

### 14. The Real-Imaginary Coupling Matrix: Bridging Generalized Ginzburg–Landau Equations and the Yang–Baxter Equation  
score 0.442 · Kai Huang · 2026 · Zenodo (CERN European Organization for Nuclear Research) · cited by 0  
key `doi:10.5281/zenodo.20347917` · https://doi.org/10.5281/zenodo.20347917  
**NEW** · found by: not retrieved for this target; also retrieved for BREAK

> The laws that govern a single collision between two microscopic particles, and the equations that describe the sprawling patterns of a macroscopic field, have long been treated as separate chapters of physics. This paper reveals that they are, in fact, two projections of the same underlying mathematical object. The generalized Ginzburg–Landau (GL) equations describe how macroscopic order—spiraling waves, stable solitons, turbulent patterns—emerges from a complex field. The Yang–Baxter equation is the microscopic consistency condition that ensures scattering processes between particles do not depend on the order in which they collide. We prove that both are unified by a single real–imaginary coupling matrix K. In the soliton sector of a GL equation, K reduces to the scattering matrix R, and the Yang–Baxter equation emerges as the necessary self‑consistency condition for R. Numerical exper …

### 15. BOX-BASKET-BALL SYSTEMS  
score 0.441 · Thomas Lam, Pavlo Pylyavskyy, Reiho Sakamoto · 2012 · Reviews in Mathematical Physics · cited by 9  
key `doi:10.1142/s0129055x12500195` · https://doi.org/10.1142/s0129055x12500195  
**NEW** · found by: not retrieved for this target; also retrieved for SHADOW

> Using the whurl relation of the first two authors, we define a new discrete solitonic system, which we call the box-basket-ball system, generalizing the box-ball system of Takahashi and Satsuma. In box-basket-ball systems, balls may be put either into boxes or into baskets. While boxes stay fixed, both balls and baskets get moved during time evolution. Balls and baskets behave as fermionic and bosonic particles, respectively. We classify the solitons of this system, and study their scattering.

### 16. Breakdown of Universality in Transitions to Spatiotemporal Chaos  
score 0.436 · Tomas Bohr, Martin van Hecke, René Mikkelsen, Mads Ipsen · 2001 · Physical Review Letters · cited by 57  
key `doi:10.1103/physrevlett.86.5482` · https://doi.org/10.1103/physrevlett.86.5482  
**NEW** · found by: not retrieved for this target; also retrieved for DP-PERSIST

> In this Letter we show that the transition from laminar to active behavior in extended chaotic systems can vary from a continuous transition in the universality class of Directed Percolation with infinitely many absorbing states to what appears as a first order transition. The latter occurs when {\em finite} lifetime non-chaotic structures, called ``solitons'', dominate the dynamics. We illustrate this scenario in an extension of the deterministic Chaté--Manneville coupled map lattice model and in a soliton including variant of the stochastic Domany-Kinzel cellular automaton.

### 17. Crossovers from parity conserving to directed percolation universality  
score 0.435 · Géza Ódor, Nóra Menyhárd · 2008 · Physical Review E · cited by 12  
key `doi:10.1103/physreve.78.041112` · https://doi.org/10.1103/physreve.78.041112  
**NEW** · found by: not retrieved for this target; also retrieved for DP-PERSIST

> The crossover behavior of various models exhibiting phase transition to absorbing phase with parity conserving class has been investigated by numerical simulations and cluster mean-field method. In case of models exhibiting Z_2 symmetric absorbing phases (the cellular automaton version of the nonequilibrium kinetic Ising model (NEKIMCA) and a stochastic cellular automaton invented by Grassberger, Krause, and von der Twer [J. Phys. A 17, L105 (1984)]) the introduction of an external symmetry breaking field causes a crossover to kink parity conserving models characterized by dynamical scaling of the directed percolation (DP) and the crossover exponent: 1/phi approximately equal to 0.53(2) . In the case of a branching and annihilating random walk model with an even number of offspring (dual to NEKIMCA) the introduction of spontaneous particle decay destroys the parity conservation and resul …

### 18. An order-preserving property of additive invariants for Takesue-type reversible cellular automata  
score 0.432 · Gianluca Caterina, Bruce M. Boghosian · 2010 · Theoretical Computer Science · cited by 0  
key `doi:10.1016/j.tcs.2010.07.011` · https://doi.org/10.1016/j.tcs.2010.07.011  
**NEW** · found by: not retrieved for this target; also retrieved for BREAK

### 19. Factorization, reduction and embedding in integrable cellular automata  
score 0.432 · Atsuo Kuniba, Таичиро Такаги, Akira Takenouchi · 2004 · Journal of Physics A Mathematical and General · cited by 8  
key `doi:10.1088/0305-4470/37/5/015` · https://doi.org/10.1088/0305-4470/37/5/015  
**seen in docs/literature/order_break_search_records_2026-11-23.csv · untriaged** · found by: openalex/query, s2/query

> Factorized dynamics in soliton cellular automata with quantum group symmetry is identified with a motion of particles and anti-particles exhibiting pair creation and annihilation. An embedding scheme is presented showing that the D^{(1)}_n-automaton contains, as certain subsectors, the box-ball systems and all the other automata associated with the crystal bases of non-exceptional affine Lie algebras. The results extend the earlier ones to higher representations by a certain reduction and to a wider class of boundary conditions.

### 20. Persistence at the onset of spatio-temporal intermittency in coupled map lattices  
score 0.427 · G I Menon, Sudeshna Sinha, P Ray · 2003 · Europhysics Letters (EPL) · cited by 41  
key `doi:10.1209/epl/i2003-00240-x` · https://doi.org/10.1209/epl/i2003-00240-x  
**NEW** · found by: not retrieved for this target; also retrieved for DP-PERSIST

> We study persistence in coupled circle map lattices at the onset of spatiotemporal intermittency, an onset which marks a continuous transition, in the universality class of directed percolation, to a unique absorbing state. We obtain a local persistence exponent of theta_l = 1.49 +- 0.02 at this transition, a value which closely matches values for theta_l obtained in stochastic models of directed percolation. This result constitutes suggestive evidence for the universality of persistence exponents at the directed percolation transition. Given that many experimental systems are modelled accurately by coupled map lattices, experimental measurements of this persistence exponent may be feasible.

### 21. Solutions of a Two-Particle Interacting Quantum Walk  
score 0.427 · Alessandro Bisio, Giacomo Mauro D’Ariano, Nicola Mosco, Paolo Perinotti et al. · 2018 · Entropy · cited by 22  
key `doi:10.3390/e20060435` · https://doi.org/10.3390/e20060435  
**NEW** · found by: not retrieved for this target; also retrieved for DIRAC-QCA

> We study the solutions of an interacting Fermionic cellular automaton which is the analogue of the Thirring model with both space and time discrete. We present a derivation of the two-particle solutions of the automaton recently in the literature, which exploits the symmetries of the evolution operator. In the two-particle sector, the evolution operator is given by the sequence of two steps, the first one corresponding to a unitary interaction activated by two-particle excitation at the same site, and the second one to two independent one-dimensional Dirac quantum walks. The interaction step can be regarded as the discrete-time version of the interacting term of some Hamiltonian integrable system, such as the Hubbard or the Thirring model. The present automaton exhibits scattering solutions with nontrivial momentum transfer, jumping between different regions of the Brillouin zone that ca …

### 22. The crossover from a dynamical percolation class to a directed percolation class on a two dimensional lattice  
score 0.425 · M. Saif · 2023 · Journal of Statistical Mechanics: Theory and Experiment · cited by 0  
key `doi:10.1088/1742-5468/ad6975` · https://doi.org/10.1088/1742-5468/ad6975  
**seen in specs/icp_directed_percolation_persistence/v0.1-draft/literature_basis.md · untriaged** · found by: not retrieved for this target; also retrieved for DP-PERSIST

> We study the crossover phenomena from the dynamical percolation class (DyP) to the directed percolation class (DP) in the model of disease spreading, susceptible-infected-refractory-susceptible (SIRS) on a two-dimensional lattice. In this model, agents of three species S, I, and R on a lattice react as follows: S+I→I+I with probability λ, I→R after infection time τI and R→I after recovery time τR. Depending on the value of the parameter τR, the SIRS model can be reduced to the following two well-known special cases. On the one hand, when τR→0, the SIRS model reduces to the SIS model. On the other hand, when τR→∞ the model reduces to the SIR model. It is known that whereas the SIS model belongs to the DP universality class, the SIR model belongs to the DyP universality class. We can deduce from the model dynamics that SIRS will behave as the SIS model for any finite values of τR. The mode …

### 23. Hydrodynamics of operator spreading and quasiparticle diffusion in interacting integrable systems  
score 0.425 · Sarang Gopalakrishnan, David A. Huse, Vedika Khemani, Romain Vasseur · 2018 · Physical review. B./Physical review. B · cited by 339  
key `doi:10.1103/physrevb.98.220303` · https://doi.org/10.1103/physrevb.98.220303  
**seen in docs/literature/order_break_search_records_2026-11-23.csv · untriaged** · found by: snowball/backward, snowball/forward; also retrieved for BREAK

> We address the hydrodynamics of operator spreading in interacting integrable lattice models. In these models, operators spread through the ballistic propagation of quasiparticles, with an operator front whose velocity is locally set by the fastest quasiparticle velocity. In interacting integrable systems, this velocity depends on the density of the other quasiparticles, so equilibrium density fluctuations cause the front to follow a biased random walk, and therefore to broaden diffusively. Ballistic front propagation and diffusive front broadening are also generically present in nonintegrable systems in one dimension; thus, although the mechanisms for operator spreading are distinct in the two cases, these coarse-grained measures of the operator front do not distinguish between the two cases. We present an expression for the front-broadening rate; we explicitly derive this for a particul …

### 24. Cellular automata model for period-n synchronization: a new universality class  
score 0.423 · Divya D. Joshi, Prashant M. Gade · 2024 · Journal of Physics A Mathematical and Theoretical · cited by 3  
key `doi:10.1088/1751-8121/ad9e58` · https://doi.org/10.1088/1751-8121/ad9e58  
**NEW** · found by: not retrieved for this target; also retrieved for DP-PERSIST

> There are few known universality classes of absorbing phase transitions in one dimension and most models fall in the well-known directed percolation (DP) class. Synchronization is a transition to an absorbing state and this transition is often DP class. With local coupling, the transition is often to a fixed point state. Transitions to a periodic synchronized state are possible. We model those using a cellular automata model with states 1 to n. The rules are a) each site in state i changes to state i + 1 for i < n and 1 if i = n. b) After this update, it takes the value of either neighbour unless it is in state 1. With these rules, we observe a transition to synchronization with critical exponents different from those of DP for n > 2. For n = 2, a different exponent is observed.

### 25. Soliton-like behavior in automata  
score 0.423 · James K. Park, K. Steiglitz, W. Thurston · 1986 · Physica D Nonlinear Phenomena · cited by 154  
key `doi:10.1016/0167-2789(86)90068-0` · https://doi.org/10.1016/0167-2789(86)90068-0  
**seen in docs/literature/shadow_search_records_2026-11-04.csv · untriaged** · found by: snowball/backward; also retrieved for REACH, SHADOW

