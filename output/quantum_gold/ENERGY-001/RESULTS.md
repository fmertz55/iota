# ENERGY-001 | Does forming a held pair transfer a clock change?

**Stage B · development complete · NOT SUPPORTED under the frozen thresholds**

All 24 development runs passed the numerical checks. All 48 readouts fell below the predeclared 0.1% of total probability in the specified capture or reciprocal release channel. Even the largest individual readout, 0.087414% on release at tick 182, missed the threshold. The largest final capture weight was **0.077764%** and the largest final reciprocal release weight was **0.083924%**. No setting qualified for confirmation. We stopped before the 11 held-out inputs, with no substitutions, retuning or Stage C run.

The detector found a small component on the independently calibrated bound-pair branch. Its propagation matched the isolated pair as it moved away from the free packet. Its signed clock changes agree with the predictions within the joint resolution. On reciprocal launches a small component reached the predicted three-free channel. The evidence falls short of the registered transferable-potential test. A clock change on a selected spectral channel is conditional on that channel and cannot by itself establish a source of physical energy.

[Plan](../../../docs/ICP_ENERGY_001_PLAN.md) · [Stage A](stage_a/ENERGY-001-Stage-A.md) · [Frozen Stage B protocol](../../../docs/ICP_ENERGY_001_CONTRACT.md) · [Reproduce](REPRODUCE.md) · [Implementation](../../../src/quantum_gold/energy001/)

## How much reached the specified channel?

Entries are final, **absolute probabilities as percentages** of the complete input state. The cutoff is 0.100000% in each direction at each readout. Each geometry has a separate pair-plus-single launch for release. A small number here can coexist with much larger probability for other processes.

| μ | θ/π | m | Capture 768 | Capture 960 | Release 768 | Release 960 |
|---:|---:|---:|---:|---:|---:|---:|
| 0.35 | 0.3 | 8 | 0.002726% | 0.002526% | 0.002469% | 0.002423% |
| 0.35 | 0.6 | 8 | 0.000783% | 0.000725% | 0.000715% | 0.000700% |
| 0.35 | 0.8 | 8 | 0.000364% | 0.000339% | 0.000335% | 0.000329% |
| 0.65 | 0.3 | 8 | 0.077764% | 0.066332% | 0.083924% | 0.073073% |
| 0.65 | 0.6 | 8 | 0.045270% | 0.038619% | 0.049238% | 0.042650% |
| 0.65 | 0.8 | 7 | 0.006782% | 0.005794% | 0.007425% | 0.006446% |

Here 768 and 960 are ring sizes. The spatial packet scale changes from 8 to 10 cells and the momentum width from 0.0625 to 0.0500. The comparison tests both changes together. Every target weight decreased on refinement. The ratio of refined to nominal weight ranges from 0.853 to 0.984. Neither ring supplies the required weight. The simulation calculates probabilities directly from the wavefunction. Finite-size scaling matters even when the conditional spectra are close.

## What the controls distinguish

The experiment uses the unchanged QP-002 edge and on-node circuit. Nothing in it was given an energy variable, force, kick, source, bath or feedback path. The third coherence belongs to the same three-occupation state. The stationary channel serves as the reference. Identical travelers cannot be tagged.

- **Proximity versus binding.** Nearby free comparisons from Stage A were symmetrized and stripped of the three calibrated held components in the isolated two-body basis. Between 7.3% and 25.6% of their remaining weight lies within three cells. Yet at most 2.69e-16 projected onto the held branches through the 48-cell aperture. This is a detector calibration on deliberately constructed continuum states. It does not bound every possible interacting false positive.
- **Preparation and sham.** The known node-pair templates gave a minimum isolated recovery of 0.9999999998. For actual development launches the largest recorded initial leakage allowance is 3.95e-09. The noncontact control has a minimum causal gap of 254 cells on the larger control ring, beyond the 48-cell aperture. Its zero capture follows by disjoint support. The worst sham inverse error is 6.4e-15. The sham uses the exact factorization of disjoint propagation.
- **Persistence versus a transient.** At ticks 182 and 192, or 228 and 240 on the larger ring, the detector first assigns a unique close pair and requires separation from the spectator. It projects the pair on the momentum-resolved bound subspaces. Node and the two signed edge branches are separate. The minimum normalized propagation fidelity for the resolved capture component is 0.999999999984. The maximum absolute difference between mirror target weights is 1.08e-19. Fidelity measures agreement in shape. Absolute weight measures abundance.
- **Signed readout.** The single's clock comes from its own spinor and momentum spectrum. The observed node-pair spectrum is read independently. The gate also checks their joint support and phase and momentum residuals. All 24 signed tests passed. The largest absolute departure from the predicted change was 0.009435 rad/tick. The minimum fraction of node-pair weight in the capture target at final readout was 99.512%. Spectral selection and the calibrated clock laws constrain this agreement. It is inadequate evidence on its own.

### What would a looser test have counted?

These are nominal N = 768 final probabilities. The second column counts any two within three cells on a capture launch. The third includes every detected bound branch. The fourth is the actual node-pair target. On a separately prepared release launch, the fifth counts triples with both neighboring gaps above 48. The final column requires the specified positions, signs and momenta. The columns overlap and must not be added.

| Setting (μ, θ/π) | Nearby | All pair branches | Capture target | Widely separated after release | Release target |
|---|---:|---:|---:|---:|---:|
| 0.35, 0.3 | 0.241982% | 0.006290% | 0.002726% | 0.333600% | 0.002469% |
| 0.35, 0.6 | 0.262188% | 0.002473% | 0.000783% | 0.503643% | 0.000715% |
| 0.35, 0.8 | 0.277712% | 0.002177% | 0.000364% | 0.173912% | 0.000335% |
| 0.65, 0.3 | 0.119240% | 0.114352% | 0.077764% | 2.343775% | 0.083924% |
| 0.65, 0.6 | 0.132820% | 0.129055% | 0.045270% | 2.032656% | 0.049238% |
| 0.65, 0.8 | 0.068784% | 0.063457% | 0.006782% | 1.545149% | 0.007425% |

At μ = 0.65 and θ = 0.3π, a proximity rule would count 0.119240% on the nominal ring. Even summing all held branches would give 0.114352%. The specified node-pair target reaches only 0.077764%. In the reverse arm 2.343775% had large spatial gaps, while 0.083924% satisfied the specified joint three-free measurement. These numbers use distinct measurements and cannot be interpreted as fractions of one another.

These comparisons explain why the criteria matter. Counting adjacent free packets, pooling different bound species, or crediting any three separated packets with reciprocal transfer can each change the apparent verdict. None was allowed as a replacement. Wide separation alone supplies no spectral identification.

## Clock comparison

Signed changes in radians per tick. Capture is measured relative to the initially stationary channel. The reciprocal prediction has the opposite sign. The last column is the same-momentum positive-branch clock gap averaged over the resolved nominal capture support. It compares the pair with the lowest two-positive-free clock at the same total momentum. The receiver shift also includes motion redistribution.

| Setting | Predicted ± magnitude | Capture 768 | Capture 960 | Release 768 | Release 960 | Gap 768 |
|---|---:|---:|---:|---:|---:|---:|
| 0.35, 0.3 | 1.36012 | +1.36300 | +1.36232 | -1.35130 | -1.35279 | 0.05204 |
| 0.35, 0.6 | 1.41778 | +1.41779 | +1.41829 | -1.40894 | -1.41043 | 0.16559 |
| 0.35, 0.8 | 1.44993 | +1.45204 | +1.45171 | -1.44113 | -1.44259 | 0.22896 |
| 0.65, 0.3 | 1.11654 | +1.11722 | +1.11708 | -1.10724 | -1.10957 | 0.20626 |
| 0.65, 0.6 | 1.34641 | +1.34899 | +1.34817 | -1.33697 | -1.33941 | 0.66689 |
| 0.65, 0.8 | 1.29617 | +1.29834 | +1.29773 | -1.28674 | -1.28914 | 0.86012 |

All 48 target weights cleared ten times the applicable leakage floor. Even the smallest final target-to-floor ratio exceeded 17,000. That ratio compares against the specific controls. It neither measures statistical significance nor excludes all other scattering explanations. The absolute probability gate failed in every case.

The full tables also retain the moving-channel comparison. For the nominal μ = 0.35, θ = 0.3π case, the observed single shifts by about +1.3630 relative to the resting channel but only +0.1498 relative to a moving channel. The matched gap is about 0.0520. Motion redistribution therefore matters to the interpretation. No allocation of actual energy among these terms is inferred.

## Frozen decisions

| Hypothesis | Verdict | Reason |
|---|---|---|
| H1 capture | NOT SUPPORTED | Persistent small components exist. None of the twelve capture runs reached the absolute threshold. |
| H2 binding-specific transfer | NOT SUPPORTED at the registered gate | H1 is required. Signed spectral agreement is present on a small conditional component. The energy interpretation remains unresolved. |
| H3 reciprocal release | NOT SUPPORTED | None of twelve independently launched release runs reached the required three-free target weight. |
| H4 local reader | INCONCLUSIVE / untested | An offline projection and spinor spectrum do not demonstrate a reader made from the same rule. |
| H5 independent confirmation | INCONCLUSIVE / not opened | Zero qualifying settings. The frozen futility stop preserves all confirmation inputs. |

The trial concerns this geometry, these branches, six existing settings, two packet widths and two times per size. It cannot exclude other binding mechanisms or infer a general impossibility. The null is not rejected. No evidence here establishes that a stored informational record supplies energy. That requires a separate same-substrate record comparison.

## Audit trail

The reference trial was frozen at [21201c4](https://github.com/fmertz55/iota/commit/21201c452af903e037b624a3808437e026384fca) before outcomes. A local Git tag and the [matching remote freeze branch](https://github.com/fmertz55/iota/tree/energy-001-b-v0.1-frozen) pinned the commit. The remote has a branch pin only. The initial full-buffer computation was interrupted for memory before its first readout. [Storage record](stage_b/STORAGE.md) documents how the verified streamed calculation retained every color sector and reassembled complex amplitudes. The two storage paths were checked before the resumed run. Peak reported process memory was 5.17 GiB. This exceeds the Stage A target for a different storage design. It does not include every process or all filesystem cache.

Maximum norm error was 2.28e-14, color error 2.22e-14, partition error 2.11e-14, tracked tail bound 1.48e-15, and unresolved probability 7.3e-05. The three-body reverse error allowance of 6.83e-12 is an estimate from roundoff and skipped tails. An explicit reverse traversal was checked only on the disjoint sham. No invalid runs were silently discarded.

[Input decisions](stage_b/cases.csv) · [Scores](stage_b/scores.csv) · [All 48 readouts](stage_b/readouts.csv) · [Raw outcomes](stage_b/cases/) · [Calibration](stage_b/controls.csv) · [No-contact controls](stage_b/sham.csv) · [Launch checks](stage_b/valid.log) · [Runtime log](stage_b/streams.log) · [Result checksums](stage_b/SHA256SUMS)
