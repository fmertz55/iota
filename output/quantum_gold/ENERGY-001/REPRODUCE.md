# ENERGY-001 replay

## What to read

1. [Stage A](stage_a/ENERGY-001-Stage-A.md) records the six-setting screen. The [replay guide](stage_a/REPLAY.md) covers that calculation in an isolated directory. The [manifest](stage_a/manifest.csv) is immutable input to Stage B.
2. The [Stage B contract](../../../docs/ICP_ENERGY_001_CONTRACT.md) is frozen at commit 21201c452af903e037b624a3808437e026384fca. The [seal](../../../specs/icp_quantum_gold/energy001_seal.json) covers the rule, analysis, decision functions, inputs and reference controls. [Storage notes](stage_b/STORAGE.md) cover the interruption and the replacement memory layout in d2c031c1c45dbae96c6d30a2a82860f7f3e4ffe0. The [storage code hashes](../../../specs/icp_quantum_gold/energy001_storage.sha256) supplement the freeze.
3. The [code](../../../src/quantum_gold/energy001/) lives in a separate directory. Stage B reads the tagged parent implementation from its original path. Do not overwrite the archived control files when regenerating calibration data.

## Running from the repository root

Use the repository revision that includes the storage implementation and reporting script. Dependencies on the reference machine were Linux, GCC 14.2 with OpenMP, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and pandas 2.2.3. Use double precision, assertions enabled, ample RAM and scratch storage. The large ring requires about 3 GB of temporary disk for the two output tensors in addition to the calibration cache. Process cases sequentially. Reuse a cache only when it came from this calibration and was checked.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=8 OMP_WAIT_POLICY=PASSIVE
src=src/quantum_gold/energy001
work=$(mktemp -d)
mkdir -p "$work/cal" "$work/out" "$work/tmp"
sha256sum -c specs/icp_quantum_gold/energy001_storage.sha256
sh "$src/build.sh"
sh "$src/build_shard.sh"
PYTHONPATH="$src" python3 -c 'from run import verify; verify()'
python3 "$src/kernel.py"
python3 "$src/streams.py" check
python3 "$src/calibrate.py" "$work/cal"
python3 "$src/sham.py" "$work/cal"
python3 "$src/validation.py" "$work/cal"
for i in $(seq 0 23)
do
    python3 "$src/streams.py" "$work/cal" "$work/out" --scratch "$work/tmp" --case "$i"
done
python3 "$src/report.py" "$work/out" "$work/cal"
```

The full-buffer run.py is the frozen reference and is imported by the streaming path. Directly running that full-buffer reference can exhaust memory. The original execution set OPENBLAS_NUM_THREADS and MKL_NUM_THREADS to one, with eight OpenMP workers for streams.py. Last digits of reductions, memory use and timing can vary. Each case writes atomically. On an infrastructure interruption, use the same files and commands to resume missing cases without substituting another input. Do not run confirmation when the development gate is closed.

## Interpreting the records

- Each JSON record contains one independent preparation and two observations. Norms are squared. The twelve initial entries are total, |C| = 1, mean C, any gap ≤3, both gaps >48, unresolved, unique close pair with distant spectator, paired spatial boxes, separated triple boxes, triple boxes before the gap cut, excluded outside the aperture, and mean overall span. The extra boxes and span are diagnostics.
- The exclusive partition sums wide_free, pair_continuum, node, edgeP, edgeM and unresolved. The three-free and node-plus-single target probabilities are separate measurements. They cannot be added to the partition. The broad pair continuum is the orthogonal remainder inside the specified aperture. It can include ordinary scattering, detector misses and transient proximity.
- The target field in receiver is the absolute weight on the tested capture channel. The mass field in three is its reciprocal three-free counterpart. Select the field for the arm under test. Signed clocks, positions and propagation comparisons reported on resolved support are conditional diagnostics. Tiny weights can yield accurate conditional clocks without passing a gate. Persistence is the normalized two-readout overlap for the node channel, including in release runs. Only capture uses it as a gate.
- The score script computes the predeclared thresholds and ring-size replication. The report script flattens the records, checks accounting, and groups the score outputs by the immutable candidate IDs. A missing result is untested. A small target probability constrains the nominated channel and packet family. It gives no general no-go theorem for all three-body processes.

## Checking the archived outcome

From the repository root, run the following checks without repeating the simulation. The audit reads the raw JSON, rebuilds the expected arms from the manifest and compares probabilities, clocks, thresholds and normalization with the reported verdict. This is specific to the archived outcome and separate from the prospective score code.

```sh
(cd output/quantum_gold/ENERGY-001/stage_b && sha256sum -c SHA256SUMS)
python3 src/quantum_gold/energy001/audit_results.py
```
