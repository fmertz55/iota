# Replaying ENERGY-001 Stage A

All files here are independent Stage A work and generated results. The source of record is [fmertz55/iota](https://github.com/fmertz55/iota). Use an unpacked copy in a new scratch directory. Keep an untouched archive for comparisons. No command below modifies the repository. Use standard Python with assertions enabled. The reference environment ran Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and pandas 2.2.3 with one BLAS thread. The parent and dense calibration are the slowest parts. Floating-point last digits and bases of repeated eigenspaces may vary.

## Verify and run

Start at the archive root. On macOS, `shasum -a 256 -c` can replace `sha256sum -c`. Supply the path to a local clone with the named tag and plan commit. Verify the input hashes before running code.

```sh
set -eu
sha256sum -c SHA256SUMS
REPO=/path/to/iota
TAG=qp-002-v0.1-frozen
PLAN=46798d634a014f1788bf0644411597af46521c65
git -C "$REPO" show "$TAG:src/quantum_gold/qp002.py" > qp002.py
git -C "$REPO" show "$TAG:docs/ICP_QP_002_CONTRACT.md" > QP002_CONTRACT.md
git -C "$REPO" show "$TAG:specs/icp_quantum_gold/qp002_seal.json" > seal.json
git -C "$REPO" show "$PLAN:docs/ICP_ENERGY_001_PLAN.md" > PLAN.md
sha256sum -c inputs.sha256
sha256sum -c design.sha256
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 qp002.py run > parent.log
python3 calibration.py > calibration.log
python3 census.py > census.log
python3 motions.py > motions.log
python3 packets.py > packets.log
python3 overlap.py > overlap.log
python3 sectors.py > sectors.log
python3 audit.py > audit.log
python3 free_comparison.py > free_comparison.log
```

The original preliminary two-body probe, optional `python3 probe.py`, predates DESIGN.md. The parent and calibration work began before the design was logged. The design hash was recorded before the first channel census. All analysis after the geometry count used the same selection, including the extra symmetry, competing branch, clock-reference and all-free diagnostics. No later comparison enters role assignment. There is no external timestamp. No interacting three-coherence output was generated. The small three-occupation checks compare one-tick operators only. The large-ring three-input norm calculation uses algebra at launch only. All isolated template evolutions use one- or two-occupation operators. The archive contains no three-body collision runner.

## Read the tables

- `qp002_out/` contains the local parent rerun. `lift.csv`, `sector_checks.csv`, `singles.csv` and `pair_block_validation.csv` record independent checks. `pair_counts.csv`, `localized.csv`, `degeneracies.csv` and `pair_calibration.csv` record discovery and paired-size checks. The sampled positive half-circle uses the parent's opposite plane-wave convention. Reflection covers the other half.
- `input_counts.csv` counts unique input triples. `census.csv` counts the six pair/single sign combinations separately, including failures, modular windings and equal-velocity roots. The last broad filtering count only asks whether some receiver designation clears the nominal scale. It does not assign roles. `sector_census.csv` resolves every total momentum bin, branch and compatible absolute staggered charge. Counts in the two charge columns overlap for edge channels.
- `roots/s{setting}_L{mesh}.npz` contains the full triple list and root records for each branch. Load with NumPy using allow_pickle=False. `triples` is a zero-based array of signed input indices. Index u denotes momentum 2π(u mod L)/L, positive sign for u < L and negative otherwise. P is their summed momentum modulo 2π. In each branch j, array i[j] gives the row of triples for each root, K[j] the pair momentum and ell[j] the integer in input sum minus output sum = 2πℓ. Keys are literal strings such as `i0`, `K0`, `ell0`. The single momentum is P−K modulo 2π. Triple rows absent from i[j] are closed in that branch. Branches 0 through 5 follow (node+, +), (node+, −), (edge+, +), (edge+, −), (edge−, +), (edge−, −). Total occupation is three throughout.
- `families.csv` contains 90 decisions. `packet_geometry.csv` gives two rows per geometry with an interior root. `manifest.csv` has 70 rows for 35 eligible families at the two sizes. Each contains both directions, the assigned role, predicted central phases, widths, centers, nearest-grid residual, initial color weight and isolated template tests. The key is (setting, m, N). A positive x_in gives the distance from the origin of both incident centers. `reverse_pair_k` and `reverse_free_k` are momenta for independently prepared reciprocal inputs. `transfer` references the resting channel. `change_vs_moving` is the alternative reference. The positive matched threshold minus the held phase is `same_K_gap`. The separation to the closest signed free continuum is `near_free_gap`.
- `packet_checks.csv` contains independent single and held templates. Fields prefixed out or bound refer to analytically specified templates. `pair_initial.csv` gives the three constituent pairs separately. Indices 1, 2 and 3 denote +p, −p and 0. `packet_modes.csv` checks the signed localized modes on each larger ring. `free_comparison.csv` records the two all-free alternatives per eligible row. `resources.csv` contains storage and operation estimates.
- `SHA256SUMS` binds the archived report, design, scripts, tables, logs and roots. `inputs.sha256` covers the four external inputs. Verify archive integrity before replay, then compare counts, decisions and tolerances across machines. Do not expect every regenerated byte to match after a different eigensolver or library build.

Expected counts are 306 stable signed pair calibrations, 45,760 fine inputs per setting, 1,002,608 fine branch roots overall, and 9, 8, 8, 5, 3, 2 eligible geometries. There are 17 selected geometries before doubling for the ring and direction. No capture or release probability appears in these files.
