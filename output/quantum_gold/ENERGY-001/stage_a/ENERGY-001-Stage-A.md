# ENERGY-001 | Can three coherences capture and release a pair?

**Stage A feasibility review · Iota · 1 January 2027**

**An experiment is feasible on kinematic grounds. A receiver clock change alone is inconclusive.** The frozen rule admits candidates for both directions in all six settings. Five supply one development input and two distinct confirmation inputs on both ring sizes. The sixth supplies only two inputs total. This clears the cohort minimum in the test plan.

**The key risk is a false positive.** For every one of the 35 packet candidates I can write down an alternative with three free outputs, the same total momentum and signed clock sum, and a nearby receiver clock. The Stage B test would have to distinguish a persistent held state from two free coherences travelling together. The test also needs an independent receiver measurement.

No three-coherence encounter was run or inspected. There are no capture or breakup probabilities here. A further conservation law or a vanishing coupling could still make the transition impossible. No rule, parameter, repository file or stage authorization changed. No energy was supplied. No handoff was made.

## A worked example

Take μ = 0.35, θ = 0.3π, m = 8. Two positive-branch free packets approach a stationary positive-branch packet. In the nominal geometry the centers start at −90, 0 and +90 cells. Their momenta are +π/2, 0 and −π/2. They would meet near tick 96 under isolated propagation. All clocks below are phase angles in radians per tick.

| Quantity | Predicted value |
|---|---:|
| Initial moving clocks, each | 1.570796 |
| Stationary reference clock | 0.357571 |
| Total signed clock | 3.499164 |
| Candidate pair at momentum +1.727694 | 1.781468 |
| Candidate outgoing single at −1.727694 | 1.717695 |
| Change relative to the initial stationary channel | +1.360124 |
| Reciprocal change | −1.360124 |

Compare a second possible final configuration. Three free momenta +0.912001, +0.787001 and −1.699002 have the same total momentum and signed clock sum, to rounding. The last clock would be about 1.690852. Its separation from the target receiver is **0.026843**, compared with a nominal joint design resolution of **0.147945**. The other two have similar velocities. They can look like a pair in a short observation. This construction establishes an alternative allowed by the balances. Its actual probability is unknown.

### What part of the shift distinguishes binding?

Let ω(k) be the positive free clock and Ω(K) the positive node-pair clock. Compare a moving pair with the bottom of the two-positive-free continuum at the **same total momentum K**. For 0 < K < π this threshold is 2ω(K/2). Extremizing ω(q) + ω(K−q) gives equal group velocities at q = K/2 and q = K/2 + π, with the first being the minimum. The script independently checked the thresholds with a 131,072-point sweep.

For the selected geometry, zero-winding balance gives

    Δreceiver = ω(K) − ω(0) = 2ω(p) − Ω(K)
              = [2ω(p) − 2ω(K/2)] + [2ω(K/2) − Ω(K)].

The first bracket compares the incident moving channels with the matched free threshold, including the change of total pair momentum. The second is the separation of the bound branch from that threshold. In this example they are **1.308175 and 0.051950** respectively. Only 3.8% of the nominal receiver shift is the same-momentum positive-branch gap. This is a decomposition of a prediction. It cannot apportion the causes of an observed transfer. The rest-pair formula would give 0.080858 and does not apply to this moving channel.

| Setting (μ, θ/π) | Development m | Shift vs stationary | Shift vs moving | Positive gap | Nearest signed free continuum |
|---|---:|---:|---:|---:|---:|
| 0.35, 0.3 | 8 | 1.3601 | 0.1469 | 0.0519 | 0.0519 |
| 0.35, 0.6 | 8 | 1.4178 | 0.2046 | 0.1651 | 0.0852 |
| 0.35, 0.8 | 8 | 1.4499 | 0.2367 | 0.2284 | 0.0235 |
| 0.65, 0.3 | 8 | 1.1165 | 0.2533 | 0.2055 | 0.2055 |
| 0.65, 0.6 | 8 | 1.3464 | 0.4832 | 0.6632 | 0.2939 |
| 0.65, 0.8 | 7 | 1.2962 | 0.5818 | 0.8580 | 0.0809 |

These are **additional diagnostics after selection**. They did not change eligibility, the mesh or the roles.

- The coherences are indistinguishable. The stationary mode defines a reproducible reference, with no claim that a particular traveler emerged. Relative to a moving input, none of the 35 differences exceeds five times the joint design scale at both sizes.
- Only the two inputs at (0.65, 0.8) exceed that scale by a factor of five for the positive gap. The mixed-sign continuum comes closer in this setting. Its upper edge is acos[(1−μ²)cos K + μ²]. The nearest free distance is the smaller of the positive gap and Ω minus this edge, accounting for one-tick phase periodicity. Across the 35 centers it ranges from 0.02345 to 0.29743. None clears five times the joint scale. This comparison is conservative. A dedicated pair detector has its own resolution.
- For every candidate I also solved ω(q/2+ε) + ω(q/2−ε) + ω(q) = 2ω(p) + ω(0), taking ε = 0 and ε = σk. The split example avoids identical outgoing momenta. The single at −q differs from the predicted single by at most 3.03 joint resolution units on the nominal ring and 3.79 on the larger ring. These are continuous packet centers, not exact finite-ring eigenvalues. This is a stress test of clock-only inference, not a measurement of misclassification.

## Census and prospective inputs

Every setting uses the original QP-002 LAW parameters. The broad screen counts an incoming triple once if any calibrated held-plus-free branch has a matching root, regardless of its usefulness as a packet. The fine mesh has 45,760 unordered signed triples per setting. The packet screen uses 15 symmetric triples per setting. Its two directions are checked together.

| ID | μ | θ/π | Broad open | Broad closed | Eligible m | Development | Confirmation |
|---:|---:|---:|---:|---:|---|---:|---|
| 0 | 0.35 | 0.3 | 35,072 | 10,688 | 5–13 | 8 | 7, 9 |
| 1 | 0.35 | 0.6 | 34,724 | 11,036 | 5–12 | 8 | 7, 9 |
| 2 | 0.35 | 0.8 | 35,692 | 10,068 | 5–12 | 8 | 7, 9 |
| 3 | 0.65 | 0.3 | 25,496 | 20,264 | 6–10 | 8 | 7, 9 |
| 4 | 0.65 | 0.6 | 23,688 | 22,072 | 6–8 | 8 | 7, 6 |
| 5 | 0.65 | 0.8 | 27,712 | 18,048 | 6–7 | 7 | 6 only |

Of 90 geometries, 21 have no interior positive zero-winding solution in this family. Another 34 fail the receiver resolution or window separation requirements. The remaining 35 give 6 development inputs, 11 confirmation inputs and 18 reserves. Order by distance of m from 8, smaller m first on ties. Reserves cannot replace failures. Setting 5 lacks a second confirmation input. Its m = 8 and 9 fail pair/single separation, m = 1–5 fail free separation and/or resolution, and m = 10–15 have no interior root. The full list includes every failed setting and input. Confirmation inputs are distinct, separately prepared momentum centers. Their finite packet supports can overlap. They are not independent statistical draws.

**Broad method.** Use exp(i k x − i ω t). The signed free clocks are ±acos(n cos k), where n = √(1−μ²). Each incoming signed momentum is on a 16-point mesh per band, then 32. At fixed total momentum P, solve Ω(K) + ωᵣ(P−K) = Σωᵢ − 2πℓ for every supported pair branch and both single signs. Use equal-velocity stationary points to split K into monotone intervals. Compare 256 and 1,024 bracketing intervals and all shared inputs across meshes. The largest root discrepancy on the unit circle was 4.01 × 10⁻¹⁴ or less. The one-tick phase and reversed momentum residuals were below 1.3 × 10⁻¹⁴ and 1.8 × 10⁻¹⁵. The 32 mesh gave 1,002,608 branch roots, including opposite orientations, equal-velocity cases and winding solutions. These are neither independent experiments nor a continuum completeness proof. A closed entry means no matching root in the enumerated branches at that input.

**Prepared subset.** Use (+p, −p, 0), p = 2πm/32, all positive, and target (+K, −K) with a positive node pair and a positive single, 0 < K < π. The solution has zero winding on the calibrated signed branches. The total phase can exceed π. Compare the phase product on the circle as well as this prechosen sum. For release use independently calibrated incoming (−K, +K) and solve back for p with the stationary reference. All recovered p values agree within 10⁻¹⁰. The reciprocal transfer has the opposite sign. The reflected orientation is a control.

## What the frozen rule establishes

The [ENERGY-001 plan](https://github.com/fmertz55/iota/blob/46798d634a014f1788bf0644411597af46521c65/docs/ICP_ENERGY_001_PLAN.md) and [QP-002 tag](https://github.com/fmertz55/iota/tree/qp-002-v0.1-frozen) specify the test. The implementation and contract match the tag's SHA-256 seal. The hard-core two-slot rule, empty vacuum, edge exchange and on-node swap with the original both-full phase were used unchanged. There is no fermionic exchange sign.

- The four parent validity checks passed. Maximum errors for the circuit, unitarity, block spectrum and single clock were 0, 7.08 × 10⁻¹⁷, 1.38 × 10⁻¹⁴ and 5.70 × 10⁻¹⁵. The dimension matched. All 486 LAW and nine SIZE rows passed the parent held criterion. Maximum and median LAW errors were 1.33 × 10⁻⁹ and 3.57 × 10⁻¹⁵. The original spread and size checks passed. SIZE did not enter the cohort.
- A separate bit-string circuit on N = 4 and 6 at all six settings agreed with the three-occupation lift to 6.21 × 10⁻¹⁷. Leakage was zero. Unitarity error was 2.23 × 10⁻¹⁶ or less. The one- and two-occupation reductions agreed exactly with the parent. Translation, reflection, color flip and reversal passed at operator level. No three-occupation trajectory was computed.
- Both free signs were checked against the one-particle operator on N = 512, with 128 packet checks. Maximum eigenvector residual was 3.17 × 10⁻¹⁴ or less. Predicted and measured free packet velocities agreed within 1.23 × 10⁻¹⁵ cells/tick.
- The parent selected a pair by proximity to a clock law. This audit first selected by localization and stability across N = 128 and 256 within each color sector, excluding repeated eigenvalues and logging their subspaces. Only then were clocks compared. At 17 momenta including 0 and π, using reflection for the remaining 15, all 306 isolated modes were stable. There were 102 positive node modes and 102 modes for each edge sign. There was no additional isolated negative node branch under these criteria. The largest absolute clock discrepancy was below 1.87 × 10⁻¹⁴. The node clock is acos[(1−μ²)cos K − μ²cos θ]. Edge clocks are ±acos[(1−μ²)cos K/(1+μ²)]. This finding is restricted to the search and localization criteria.

**Staggered color.** Give each occupied slot the value (−1)^(x+s), with s = 0 for R and 1 for L. Their sum C changes sign each tick and under a one-site translation. C² is conserved. Using only two ticks would alias opposite one-tick eigenvalues. A node pair has C² = 0. With one extra single it can only sit in |C| = 1. Edge pairs have C² = 4 and can share either |C| = 1 or 3 with the free triple.

For a free signed mode the staggered sign operator maps (k, sign) to (k+π, opposite sign). In the symmetrized asymptotic triple, if b counts partner pairs among the three labels, the weight in |C| = 1 is (3−b)/4. This follows from the projector (9−C²)/8 and the fact that two sign flips on partner modes exchange their labels. Thus each triple has some common support. The finite prepared products were checked separately by summing their hard-core norms, including repeated-slot corrections. Their |C| = 1 weights are 0.75 to within 10⁻¹⁰. The remaining quarter cannot reach the node-pair target. Retain the full input norm in any later probability. A nonzero common sector is a necessary condition only.

**Reciprocity.** Write U = A B with A the on-node layer and B the edge layer. Both are symmetric unitary matrices in the slot basis. If J denotes complex conjugation, Θ = A J obeys Θ² = I and Θ U Θ⁻¹ = U⁻¹. This follows from A* = A⁻¹ and B* = B⁻¹. Θ reverses momentum and preserves the signed one-tick clock and site populations. Applied to isolated channel templates it specifies reciprocal inputs at tick zero. A future release test would evolve these separately prepared inputs forward. This identity supplies no evidence for nonzero capture or release.

## Packet and compute checks

| Quantity | Nominal | Refinement |
|---|---:|---:|
| Ring N | 768 | 960 |
| Nominal meeting T, read at 2T | 96, 192 | 120, 240 |
| Spatial scale σx and momentum width σk | 8, 0.0625 | 10, 0.0500 |
| Free and pair window radii, cells | 31, 48 | 39, 56 |
| Joint design resolution R, rad/tick | 0.147945 | 0.118358 |
| Smallest center shift divided by R | 5.327 | 6.659 |
| Largest isolated joint clock RMS | 0.115691 | 0.092503 |
| Largest nearest-grid phase mismatch, rad/tick | 0.007034 | 0.005837 |
| Minimum central causal wrap margin, cells | 58 | 76 |

R = √5 σk + 2π/N + 10⁻⁵ is a design scale for five independent isolated templates. Five times R is a selection margin without a statistical significance interpretation. Outgoing packet widths and correlations after an encounter remain unknown. The centers solved in the continuous band model are generally between finite-ring momenta. At the nearest grid K and −K, momentum still closes and the clock mismatches above are within R. Exact equality of discrete eigenvalues was not assumed.

Launch free centers at −x_in, +x_in, 0 with velocities toward the origin. Pair and single templates have centers x_B and x_free. For release reverse their velocities using Θ. Positions are rounded group velocity times T. Truncate Gaussian amplitudes at eight momentum standard deviations. Isolated profiles were propagated to the nominal meeting and an earlier window near 0.9T from it. Center misses were below 0.93 cell. At preparation or the earlier window the worst individual template probability outside its spatial window was below 1.52 × 10⁻⁴. Probability in the wrap-risk region was below 3.0 × 10⁻¹⁶ per template. Gaussian spatial tails are nonzero. Strict support separation would require an explicit tail allowance or new preparation validation before a run.

Every two-packet subset of the launch was projected separately onto the three isolated held branches. The largest summed held fraction was 5.94 × 10⁻¹⁰ or less. This is a useful check on the initial design. It does not establish V5 for a full three-body channel detector. The larger-ring pair bases were checked by small-ring comparisons and on-grid eigenvector residuals. The worst residual for the large-ring modes was below 10⁻¹⁴.

### Compute budget

The exact number of states is choose(2N,3). The chosen working target is 3 GiB on an 8 GB machine. A dense wavefunction alone would exceed it. Translation decomposition provides an exact storage route. Two translation orbits have length N/3 when 3 divides N, one per slot type with equal spacings. The rest have length N. The two short orbits occur only at momentum indices divisible by three. Sixty small one-tick blocks agreed with the full sector to within 1.23 × 10⁻¹⁵.

| N | States | Full complex128 vector | Largest block | Two vectors + compact transitions |
|---:|---:|---:|---:|---:|
| 768 | 602,800,640 | 8.98 GiB | 784,898 | 144 MiB |
| 960 | 1,177,805,440 | 17.55 GiB | 1,226,882 | 225 MiB |

Each column has at most eight transitions. The estimate assumes two 16-byte amplitudes plus eight 4-byte indices and eight 16-byte coefficients per orbit. Stream momentum blocks and recombine amplitudes coherently before calculating local probabilities. A localized experiment cannot be replaced by the zero-total-momentum block alone. A full saved snapshot would require the full-vector space on disk. Reconstruction can instead stream tiles. Indexing, scratch, storage and detector overhead need a benchmark. The core arrays fit by this estimate. At most 1.084 × 10¹⁴ sparse contributions would be needed for the 17 selected inputs in both directions at both sizes, before controls and readout. This is a work estimate. End-to-end memory and runtime have not been demonstrated.

## Decision before any Stage B freeze

Keep the candidate list fixed. Require a calibrated detector for the localized pair against co-moving free controls, other held branches and finite window leakage. Measure the separated single's signed clock and propagation independently. Report the stationary and moving references, the matched-momentum gap and all unresolved mass. A receiver shift inferred by subtracting the pair clock from the total cannot settle the hypothesis. If ordinary free channels remain indistinguishable at the accepted resolution, the transferable-potential interpretation stays unresolved.

The [plan's later gates](https://github.com/fmertz55/iota/blob/46798d634a014f1788bf0644411597af46521c65/docs/ICP_ENERGY_001_PLAN.md#7-controls-and-proposed-acceptance-thresholds) remain untested. These include true initial leakage, no-contact controls, absolute capture and reciprocal breakup probabilities, independent local readout, and confirmation. No conclusion follows about a history-dependent record, an energy unit, or a cosmological effect. Stage B needs its own approved outcome-free freeze.

The companion archive contains the calibration tables, all roots and closed-channel indexing, design and exposure record, scripts, hashes and a replay guide. The SHA-256 of the 70-row candidate manifest is `9dc127b1fc482453a6be8c52f2146ac4610e0bfbc3c969f0af1cb42b3ee623fe`. This is a local integrity seal, with no external timestamp or Stage B registration.
