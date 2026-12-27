# Reproducing Campaign LIV

[Plan](../campaign54_plan.md) · [Registered tests](prospective.md) · [Compression protocol](compression_plan.md) · [Driver](../campaign54.py) · [Archive](../../artifacts/campaign54) · [Measured comparisons](../campaign54_repeat.md) · [Checks and counts](../../artifacts/campaign54_verification/checks.json)

## Check the saved evidence

Run at repository root with assertions enabled. Use the Python environment below for the full suite. The first command checks the two original physical passes. The second also checks both saved regenerations. Neither requires an external topology checkout.

~~~sh
python -B -m composition.fiftyfour._repeat --measured
python -B -m composition.fiftyfour._repeat
python -B -m unittest -q test_composition54_repeat test_composition54_machines
python -B -m unittest discover -p 'test_composition54*.py' -q
python -B -m unittest -q test_liv_pilot test_descent_pilot test_geometric_pilot test_flow_pilot test_frontier
python -B -m composition.frontier
~~~

The [scope experiments](../liv_pilot/README.md) have a separate archive and driver, `python -B -m composition.liv_pilot`. They include the pilot on moving spiral centres. The optional sibling comparison has its own instructions. Counts here cover the [LIV panel directory](.) only. The driver discovers panel names and computes `ORDER` from the same-run dependencies `REQUIRES`. Support modules have a leading underscore or the name `common`.

[The verifier](_repeat.py) distinguishes three kinds of data.

* Every ordinary result must match the archived file **byte for byte**, including solver choices, schedules, floats, hashes and tie order. This includes all 19 panels whose [original measurement receipts](../../artifacts/campaign54_repeat) contain timings or diagnostics alone.
* Seven result files carry measurements. [The physical checks](_repeat_physical.py) retain all chart jobs and work counters, verify three positive clocks for each, retain the exchange order, candidate counts, capacities, allocations in bytes, distances, hits and failed lookups, and reprice both pilots. They check the display build purchases, previous and current forecasts, process order, host counters and exact lengths of serialized outputs. They allow host thread counts, compiled binary sizes, clock readings and their consequences to vary. They recalculate the complete `installs` and `lifetimes` reports from each pass. The compact repeat directories use the byte-identical `obligations` input from the main archive.
* Every fresh panel supplies a separate `.time` file. The driver measures `total` in seconds around the panel call, including module import and excluding output formatting. Nested fields can include process time, nanoseconds, counts and peak memory in the units of the corresponding implementation. All readings must be finite and nonnegative with positive total. The two fresh collections must agree on field names, types and lengths. Additional checks include the `slices` counts, the rotated medians in `centroid` and cumulative clocks in `filtering`.

A saved comparison retains the seven changing files for each pass and [A](../../artifacts/campaign54_verification/a/seconds.json) and [B](../../artifacts/campaign54_verification/b/seconds.json) timing dictionaries. The verifier reconstructs each file list using the common archive for identical results. It checks a digest of sorted name and file-digest pairs, the timing dictionary digest and the recomputed comparisons. This checks consistency with the recorded runs. It cannot certify execution history. A fresh comparison reads every file from the new directory. Solver feasibility and optimality claims depending on exhaustive searches still require their original checks or a full rerun. The receipts supply no independent solver proofs.

## Fresh runs

The generation host had Linux, 16 logical CPUs, CPython 3.14.10 with development headers, GCC 16.2, C++20 with 128-bit integer support, OpenMP, x86 popcount, GMP and GMP C++ development libraries, GNU tar and Zstandard. Use an executable temporary directory. The [whole-file controls](_filecontrols.py) pin zlib 1.4, bzip2 1.0.8, XZ 5.8.4 and Zstandard 1.6.0 via Python. Their byte counts depend on the versions. [The corpus](_files.py) reads earlier files with Git at `8bf4de459a409ae49642ba0c027a1db4914e79e6`. Keep this commit in the local repository, including when using a shallow checkout. Older archives and their data sources follow the [LIII conventions](../fiftythree/protocol.md#what-to-check-in-a-full-replay).

~~~sh
set -eu
out=$(mktemp -d)
echo "$out"
python3.14 -m venv "$out/venv"
py="$out/venv/bin/python"
"$py" -m pip install Cython==3.3.2 gmpy2==2.3.2 highspy==1.16.1 \
    mpmath==1.3.0 networkx==3.6.1 numpy==2.5.5 python-sat==1.9.dev27 \
    scipy==1.18.1 sympy==1.14.0 z3-solver==5.5.0.0 pytest==9.2.0
export PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
git cat-file -e 8bf4de459a409ae49642ba0c027a1db4914e79e6
"$py" -B -c 'from composition.fiftyfour._filecontrols import versions
print(versions())'
~~~

The topology inputs are external. Keep these paths absolute. A full comparison requires fresh output even for these panels.

| Variable | Required input |
|---|---|
| `A15` | Separate complete Git checkout at `360f9a98cb1b62ea9716de5ceb2a6390d524c96a` for `restarts`. The [loader](../thirtytwo/larch.py) checks HEAD and fresh workers import the suffix routines. |
| `PHYLO_SRC` | Topology checkout with the XLVII digest-checked founder routines and Git object `bb109b56fb7126b9d5843ad908562d48a402e06c`. [Filtering and refunds](_larch.py) extract pinned source in scratch. |
| `PHYLO_RESULTS` | Existing results tree including A4's founder `source.pb`, A13's `target-d10`, [earlier temporal inputs](../fortyfive/founders.py), [A27–31 and A33–34 tables](../fiftythree/founders.py), [A35–37](founders.py) and [A38](native38.py). A35 uses the nested temporal tree and A36–38 supply `packs/temporal.tar.zst`. Also retain the A31–37 unified input tables and A35's `unified/prices.bin`. |
| `LARCH_DATA` | The [historical Larch layout](../thirtythree/protocol.md#external-inputs), normally `~/matsen/larch/data`. |

For a single experiment, `"$py" -B -m composition.campaign54 ringcharge` uses the main archive for any current prerequisites. For complete fresh runs use the following loop in the same shell after defining the paths. It writes each output under a temporary name until the subprocess succeeds. It uses a fresh directory per pass. A serial pass takes many hours. The [recorded durations](../../artifacts/campaign54_verification/checks.json) sum per-panel elapsed times. The recorded passes ran across multiple batches with overlapping jobs and interruptions. In particular `thirdpatch` alone took about 51 and 58 minutes. Some native calls set their own thread counts.

~~~sh
export PHYLO_SRC PHYLO_RESULTS LARCH_DATA
test "$(git -C "$A15" rev-parse HEAD)" = 360f9a98cb1b62ea9716de5ceb2a6390d524c96a
git -C "$PHYLO_SRC" cat-file -e bb109b56fb7126b9d5843ad908562d48a402e06c
test -r "$PHYLO_RESULTS/larch3-A35-B35.uaa3dHT0/unified/prices.bin"
order=$("$py" -B -c 'from composition.campaign54 import ORDER
print(*ORDER)')
for run in a b
do
    dir="$out/$run"
    mkdir "$dir"
    for panel in $order
    do
        src="$PHYLO_SRC"
        if [ "$panel" = restarts ]
        then
            src="$A15"
        fi
        echo "$run $panel"
        OGI_PHYLO="$src" "$py" -B -m composition.campaign54 "$panel" \
            --inputs "$dir" --seconds "$dir/$panel.time" > "$dir/$panel.partial"
        mv "$dir/$panel.partial" "$dir/$panel.json"
    done
done
"$py" -B -m composition.fiftyfour._repeat "$out/a" "$out/b"
~~~

The final command also accepts one fresh directory. It rejects missing and unexpected result or time files, mismatched ordinary bytes and repeated copies of the measured results. If interrupted, retain completed results and times together and rerun incomplete panels and any dependants whose inputs changed. Changes to compilers, codecs, solvers, source files and hardware deserve investigation before attributing discrepancies to timing. For maintainers, adding `--record` to the last command replaces the two saved comparisons after validating both fresh directories. The report and regression tests describe these specific measurements, so review them before replacing a measured pass.
