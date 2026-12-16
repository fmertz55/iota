# BREAK: Memory of collision order grows as a reversible cellular automaton moves away from integrability

Source: `targets.yaml`
Gated: yes · ranking: `sentence-transformers/all-MiniLM-L6-v2` · generated 2026-12-16

## Statement ranked against

> Memory of collision order grows as a reversible cellular automaton moves away from integrability Starting from the integrable reversible cellular automaton Rule 54, which is exactly blind to the order of two collisions, every testable rule within three bits of it records the order. Across these rules, the less elastic the two-body collisions, the more order is recorded and the larger the share held by the background rather than by the outgoing particles. Fully elastic but non-integrable rules record order in the particles only.  Integrability breaking; deformations and perturbations of Rule 54; Yang-Baxter failure; inelastic soliton collisions; conserved quantities of reversible cellular automata; damage spreading; ergodicity classification.

## Seeds

- `doi:10.1111/j.1467-9590.2005.00320.x` → resolved: Ablowitz et al. 2005: Discrete Vector Solitons: Composite Solitons, Yang–Baxter Maps and Computation
- `doi:10.21468/scipostphys.12.3.102` → resolved: Gombor & Pozsgay 2022: Superintegrable cellular automata and dual unitary gates from Yang-Baxter maps
- `title:Additive conserved quantities in discrete-time lattice dynamical systems` → resolved: Hattori & Takesue 1991: Additive conserved quantities in discrete-time lattice dynamical systems
- `title:Ergodic behaviors in reversible 3-state cellular automata` → resolved: Sharipov et al. 2026: Ergodic behaviors in reversible 3-state cellular automata
- `title:Reversible cellular automata and statistical mechanics` → resolved: Takesue 1987: Reversible Cellular Automata and Statistical Mechanics
- `title:Rule 54: exactly solvable model of nonequilibrium statistical mechanics` → resolved: Buča et al. 2021: Rule 54: exactly solvable model of nonequilibrium statistical mechanics

## Gate: 5 open in the top 10

Paste and edit under `verdicts:` in `prior_art/triage.yaml`, or use `python3 scripts/prior_art.py triage ...`:

```yaml
  BREAK:
    "doi:10.1088/1751-8121/ac6b66": {verdict: TODO, note: ""}  # Lopez-Piqueres et al. 2022: Integrability breaking in the Rule 54 cell
    "doi:10.1007/s10955-017-1760-8": {verdict: TODO, note: ""}  # Menibus & Sablik 2016: Self-organisation in Cellular Automata with Coa
    "doi:10.1088/1751-8121/ac1dbf": {verdict: TODO, note: ""}  # Pozsgay 2021: A Yang–Baxter integrable cellular automaton with a four 
    "doi:10.1016/0375-9601(92)90585-a": {verdict: TODO, note: ""}  # Bruschi et al. 1992: Integrable cellular automata
    "doi:10.1007/s11047-010-9222-0": {verdict: TODO, note: ""}  # Formenti et al. 2010: On the hierarchy of conservation laws in a cellu
```

## Candidates

Verdicts: `same` they already have this result; we cite it and do not claim it; `generalizes` their result contains ours as a case; we cite and narrow our claim; `special_case` ours contains theirs; we cite it as the known case; `differs` close, but a stated difference keeps our claim (note says what); `background` relevant method or context, not a competing result; `irrelevant` matched words, not the idea

### 1. Conservation features in binary collisions for Rule 110 cellular automaton  
score 0.644 · Saucedo Solorio, J. Manuel · 2010 ·  · cited by 0  
key `s2:404d5db526a3a2c6acaef7c764492349421dddc3` · https://doi.org/10.1142/s0129183110015579  
**VERDICT background: conservation in Rule 110 binary collisions** · found by: not retrieved for this target; also retrieved for SHADOW

### 4. Integrability breaking in the Rule 54 cellular automaton  
score 0.622 · Javier Lopez-Piqueres, Sarang Gopalakrishnan, Romain Vasseur · 2022 · Journal of Physics A Mathematical and Theoretical · cited by 18  
key `doi:10.1088/1751-8121/ac6b66` · https://doi.org/10.1088/1751-8121/ac6b66  
**seen in docs/literature/order_break_search_records_2026-11-23.csv · untriaged** · found by: arxiv/query, openalex/query, snowball/forward; also retrieved for DESCRIBE, INFO-FIRST, ORDER, SHADOW

> Cellular automata have recently attracted a lot of attention as testbeds to explore the emergence of many-body quantum chaos and hydrodynamics. We consider the Rule 54 model, one of the simplest interacting integrable models featuring two species of quasiparticles (solitons), in the presence of an integrability-breaking perturbation that allows solitons to backscatter. We study the onset of thermalization and diffusive hydrodynamics in this model, compute perturbatively the diffusion constant of tracer particles, and comment on its relation to transport coefficients.

### 5. Glider Collisions in Hybrid Cellular Automaton with Memory Rule (43, 74)  
score 0.612 · Bo Chen, Fang-Yue Chen, G. Juárez Martínez · 2017 · International Journal of Bifurcation and Chaos in Applied Sciences and Engineering · cited by 2  
key `doi:10.1142/s0218127417500821` · https://doi.org/10.1142/s0218127417500821  
**seen in docs/literature/order_break_search_records_2026-11-23.csv · VERDICT background: memory here is a rule feature, not a record left by collisions** · found by: not retrieved for this target; also retrieved for ORDER

### 7. Self-organisation in Cellular Automata with Coalescent Particles: Qualitative and Quantitative Approaches  
score 0.600 · Benjamin Hellouin de Menibus, M. Sablik · 2016 · Journal of statistical physics · cited by 6  
key `doi:10.1007/s10955-017-1760-8` · https://doi.org/10.1007/s10955-017-1760-8  
**seen in docs/literature/order_break_search_records_2026-11-23.csv · untriaged** · found by: not retrieved for this target; also retrieved for SHADOW

> This article introduces new tools to study self-organisation in a family of simple cellular automata which contain some particle-like objects with good collision properties (coalescence) in their time evolution. We draw an initial configuration at random according to some initial shift-ergodic measure, and use the limit measure to describe the asymptotic behaviour of the automata. We first take a qualitative approach, i.e. we obtain information on the limit measure(s). We prove that only particles moving in one particular direction can persist asymptotically. This provides some previously unknown information on the limit measures of various deterministic and probabilistic cellular automata: 3 and 4-cyclic cellular automata [introduced by Fisch (J Theor Probab 3(2):311–338, 1990; Phys D 45(1–3):19–25, 1990)], one-sided captive cellular automata [introduced by Theyssier (Captive Cellular A …

### 8. A Yang–Baxter integrable cellular automaton with a four site update rule  
score 0.595 · B. Pozsgay · 2021 · Journal of Physics A Mathematical and Theoretical · cited by 40  
key `doi:10.1088/1751-8121/ac1dbf` · https://doi.org/10.1088/1751-8121/ac1dbf  
**seen in docs/literature/order_break_search_records_2026-11-23.csv · untriaged** · found by: openalex/query, snowball/backward, snowball/forward; also retrieved for INFO-FIRST, ORDER, SHADOW

> We present a one dimensional reversible block cellular automaton, where the time evolution is dictated by a period 3 cycle of update rules. At each time step a subset of the cells is updated using a four site rule with two control bits and two action bits. The model displays rich dynamics. There are three types of stable particles, left movers, right movers and ‘frozen’ bound states that only move as an effect of scattering with the left and right movers. Multi-particle scattering in the system is factorized. We embed the model into the canonical framework of Yang–Baxter integrability by rigorously proving the existence of a commuting set of diagonal-to-diagonal transfer matrices. The construction involves a new type of Lax operator.

### 9. Integrable cellular automata  
score 0.591 · M. Bruschi, Paolo Maria Santini, O. Ragnisco · 1992 · Physics Letters A · cited by 47  
key `doi:10.1016/0375-9601(92)90585-a` · https://doi.org/10.1016/0375-9601(92)90585-a  
**NEW** · found by: not retrieved for this target; also retrieved for ORDER

### 10. On the hierarchy of conservation laws in a cellular automaton  
score 0.576 · Enrico Formenti, Jarkko Kari, Siamak Taati · 2010 · Natural Computing · cited by 15  
key `doi:10.1007/s11047-010-9222-0` · https://doi.org/10.1007/s11047-010-9222-0  
**NEW** · found by: snowball/forward

### 11. Phenomenology of glider collisions in cellular automaton Rule 54 and associated logical gates  
score 0.575 · Genaro J. Martínez, Andrew Adamatzky, Harold V. McIntosh · 2005 · Chaos Solitons & Fractals · cited by 73  
key `doi:10.1016/j.chaos.2005.05.013` · https://doi.org/10.1016/j.chaos.2005.05.013  
**seen in docs/literature/shadow_prior_art_review_2026-11-04.md · VERDICT background: glider collisions in first-order ECA rule 54 and logic gates** · found by: not retrieved for this target; also retrieved for ORDER, SHADOW

### 12. COMPLEX DYNAMICS OF THE ELEMENTARY CELLULAR AUTOMATON RULE 54  
score 0.575 · Junbiao Guan · 2012 ·  · cited by 1  
key `doi:10.1142/s0129183112500520` · https://doi.org/10.1142/s0129183112500520  
**VERDICT background: dynamics of first-order ECA rule 54 (not RCA54)** · found by: not retrieved for this target; also retrieved for ORDER

### 13. Conservation Laws in Cellular Automata  
score 0.573 · Siamak Taati · 2012 · Springer eBooks · cited by 11  
key `doi:10.1007/978-3-540-92910-9_8` · https://doi.org/10.1007/978-3-540-92910-9_8  
**seen in docs/literature/order_break_search_records_2026-11-23.csv · untriaged** · found by: openalex/query, snowball/forward; also retrieved for DESCRIBE, SHADOW

### 14. Reversible Cellular Automata  
score 0.572 · Kenichi Morita · 2017 ·  · cited by 63  
key `doi:10.1007/978-4-431-56606-9_10` · https://doi.org/10.1007/978-4-431-56606-9_10  
**VERDICT background: reversible CA monograph** · found by: not retrieved for this target; also retrieved for SHADOW

### 15. The complexity of reversible cellular automata  
score 0.571 · Klaus Sutner · 2004 · Theoretical Computer Science · cited by 24  
key `doi:10.1016/j.tcs.2004.06.011` · https://doi.org/10.1016/j.tcs.2004.06.011  
**seen in docs/literature/order_break_search_records_2026-11-23.csv · VERDICT background: complexity of reversible CA** · found by: not retrieved for this target; also retrieved for SHADOW

### 16. Damage spreading and Lyapunov exponents in cellular automata  
score 0.568 · Franco Bagnoli, Raúl Rechtman, Stefano Ruffo · 1992 · Physics Letters A · cited by 101  
key `doi:10.1016/0375-9601(92)90185-o` · https://doi.org/10.1016/0375-9601(92)90185-o  
**seen in docs/literature/order_break_search_records_2026-11-23.csv · VERDICT background: damage spreading and Lyapunov exponents: the method of STRESS-001 T1** · found by: snowball/forward

### 17. Cellular automata reversible over limit set  
score 0.568 · Siamak Taati · ? ·  · cited by 3  
key `openalex:W2400729886` · http://citeseerx.ist.psu.edu/viewdoc/summary?doi=10.1.1.98.6077  
**NEW** · found by: snowball/forward

> Reversibility of dynamics is a fundamental feature of nature, as it is currently believed that all physical processes are reversible in the ultimate microscopic scale. In this paper, we consider cellular automata (CA) whose dynamics are reversible when restricted to the limit set; i.e., those that obey reversibility in equilibrium. We exploit standard topological and combinatorial arguments to show that the limit set, in this case, is a mixing subshift of finite type (SFT), and is reached in finite time. In one dimensional case, any mixing SFT which contains at least one homogeneous configuration, may arise this way. We also discuss the decidability of two related algorithmic questions.

### 18. Computing Ability of Reversible and Conservative Cellular Automata (Languages, Algebra and Computer Systems)  
score 0.568 · Kenichi Morita, Katsunobu Imai · 1999 · Kyoto University Research Information Repository (Kyoto University) · cited by 0  
key `openalex:W1750597755` · http://hdl.handle.net/2433/63249  
**NEW** · found by: not retrieved for this target; also retrieved for SHADOW

> We introduce a new model of cellular automaton called a one-dimensional number- conserving partitioned cellular automaton (NC-PCA). An NC-PCA is a system such that a state of a cell is represented by a triple of non-negative integers, and the total (i.e., sum) of integers over the configuration is conserved throughout its evolving (computing) process. It can be thought as a kind of modelization of the physical conservation law of mass (particles) or energy. We also define a reversible version of NC-PCA, and prove that a reversible NC-PCA is computation-universal. It is proved by showing that a reversible two-counter machine, which has been known to be universal, can be simulated by a reversible NC-PCA.

### 19. Upper bound on the products of particle interactions in cellular automata  
score 0.568 · Wim Hordijk, Cosma Rohilla Shalizi, James P. Crutchfield · 2001 · Physica D Nonlinear Phenomena · cited by 56  
key `doi:10.1016/s0167-2789(01)00252-4` · https://doi.org/10.1016/s0167-2789(01)00252-4  
**CITED in paper/bibliography.bib:hordijk2001upper** · found by: not retrieved for this target; also retrieved for DESCRIBE, REACH, SHADOW

### 20. Statistical mechanics of cellular automata  
score 0.568 · Stephen Wolfram · 1983 · Reviews of Modern Physics · cited by 3819  
key `doi:10.1103/revmodphys.55.601` · https://doi.org/10.1103/revmodphys.55.601  
**CITED in paper/bibliography.bib:wolfram1983statistical** · found by: snowball/backward

> Cellular automata are used as simple mathematical models to investigate self-organization in statistical mechanics. A detailed analysis is given of "elementary" cellular automata consisting of a sequence of sites with values 0 or 1 on a line, with each site evolving deterministically in discrete time steps according to definite rules involving the values of its nearest neighbors. With simple initial configurations, the cellular automata either tend to homogeneous states, or generate self-similar patterns with fractal dimensions \ensuremath{\simeq} 1.59 or \ensuremath{\simeq} 1.69. With "random" initial configurations, the irreversible character of the cellular automaton evolution leads to several self-organization phenomena. Statistical properties of the structures generated are found to lie in two universality classes, independent of the details of the initial state or the cellular auto …

### 21. Number Conservation via Particle Flow in One-dimensional Cellular Automata  
score 0.567 · Markus Redeker · 2019 · Fundamenta Informaticae · cited by 8  
key `doi:10.3233/fi-222129` · https://doi.org/10.3233/fi-222129  
**NEW** · found by: snowball/forward; also retrieved for SHADOW

> A number-conserving cellular automaton is a simplified model for a system of interacting particles. This paper contains two related constructions by which one can find all one-dimensional number-conserving cellular automata with one kind of particle. The output of both methods is a "flow function", which describes the movement of the particles. In the first method, one puts increasingly stronger restrictions on the particle flow until a single flow function is specified. There are no dead ends, every choice of restriction steps ends with a flow. The second method uses the fact that the flow functions can be ordered and then form a lattice. This method consists of a recipe for the slowest flow that enforces a given minimal particle speed in one given neighbourhood. All other flow functions are then maxima of sets of these flows. Other questions, like that about the nature of non-determini …

### 22. CELLULAR AUTOMATA AND SELF ORGANIZED CRITICALITY  
score 0.565 · Michael J. Creutz · 1997 · WORLD SCIENTIFIC eBooks · cited by 28  
key `doi:10.1142/9789812819420_0006` · https://doi.org/10.1142/9789812819420_0006  
**NEW** · found by: openalex/query

> Cellular automata provide a fascinating class of dynamical systems capable of diverse complex behavior. These include simplified models for many phenomena seen in nature. Among other things, they provide insight into self-organized criticality, wherein dissipative systems naturally drive themselves to a critical state with important phenomena occurring over a wide range of length and time scales.

### 23. CONSTRUCTION OF REVERSIBLE LATTICE MOLECULAR AUTOMATA  
score 0.563 · Takayuki Nozawa, Toshiyuki Kondo · 2009 · International Journal of Modern Physics C · cited by 2  
key `doi:10.1142/s0129183109014072` · https://doi.org/10.1142/s0129183109014072  
**NEW** · found by: not retrieved for this target; also retrieved for SHADOW

> Several cellular automata (CA) models have been developed to simulate self-organization of multiple levels of structures. However, they do not obey microscopic reversibility and conservation laws. In this paper, we describe the construction of a reversible lattice molecular automata (RLMA) model, which simulates molecular interaction and self-organization of higher-order structures. The model's strict reversibility entails physically relevant conservation laws, and thus opens a way to precise application and validation of the methods from statistical physics in studying the necessary conditions for such multiple levels of self-organization.

### 24. Evolving Memory: Logical Tasks for Cellular Automata  
score 0.562 · Luis Mateus Rocha · 2004 · The MIT Press eBooks · cited by 7  
key `doi:10.7551/mitpress/1429.003.0043` · https://doi.org/10.7551/mitpress/1429.003.0043  
**NEW** · found by: not retrieved for this target; also retrieved for DESCRIBE, ORDER

> We present novel experiments in the evolution of Cellular Automata (CA) to solve nontrivial tasks. Using a genetic algorithm, we evolved CA rules that can solve non-trivial logical tasks related to the density task (or majority classification problem) commonly used in the literature. We present the particle catalogs of the new rules following the computational mechanics framework. We know from Crutchfield et al (2002) that particle computation in CA is a process of information processing and integration. Here, we discuss the type of memory that emerges from the evolving CA experiments for storing and manipulating information. In particular, we contrast this type of evolved memory with the type of memory we are familiar with in Computer Science, and also with the type of biological memory instantiated by DNA. A novel CA rule obtained from our own experiments is used to elucidate the type  …

### 25. Number-Conserving Reversible Cellular Automata and Their Computation-Universality  
score 0.561 · Kenichi Morita, Katsunobu Imai · 2001 · RAIRO - Theoretical Informatics and Applications · cited by 29  
key `doi:10.1051/ita:2001118` · https://doi.org/10.1051/ita:2001118  
**seen in docs/literature/order_break_search_records_2026-11-23.csv · untriaged** · found by: not retrieved for this target; also retrieved for SHADOW

> We introduce a new model of cellular automaton called a one-dimensional number-conserving partitioned cellular automaton (NC-PCA). An NC-PCA is a system such that a state of a cell is represented by a triple of non-negative integers, and the total (i.e., sum) of integers over the configuration is conserved throughout its evolving (computing) process. It can be thought as a kind of modelization of the physical conservation law of mass (particles) or energy. We also define a reversible version of NC-PCA, and prove that a reversible NC-PCA is computation-universal. It is proved by showing that a reversible two-counter machine, which has been known to be universal, can be simulated by a reversible NC-PCA.

### 26. About the Reversibility of Elementary Cellular Automata with Rule Number 180  
score 0.561 · S. Llamazares-Elías, Á. D. del Rey · 2021 · International Symposium on Distributed Computing and Artificial Intelligence · cited by 0  
key `doi:10.1007/978-3-030-86887-1_12` · https://doi.org/10.1007/978-3-030-86887-1_12  
**NEW** · found by: s2/query

### 27. Circular Motion of Strings in Cellular Automata, and Other Surprises  
score 0.560 · Daniel B. Miller, Edward Fredkin · 2012 · arXiv · cited by 4  
key `arxiv:1206.2060` · https://arxiv.org/abs/1206.2060  
**NEW** · found by: not retrieved for this target; also retrieved for SHADOW

> A two-state, three-dimensional, deterministic, reversible cellular automaton is shown to be capable of approximately circular orbits, wavelike undulations, and particle-like configurations that decay in accordance with a half-life law.

### 28. The Most General Conservation Law for a Cellular Automaton  
score 0.557 · Enrico Formenti, Jarkko Kari, Siamak Taati · 2008 · Springer eBooks · cited by 7  
key `doi:10.1007/978-3-540-79709-8_21` · https://doi.org/10.1007/978-3-540-79709-8_21  
**NEW** · found by: snowball/forward

