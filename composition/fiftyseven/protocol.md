# Reproducing Campaign LVII

[Report](../campaign57.md) · [Study index](../campaign57_index.md) · [Plan](../campaign57_plan.md) · [Panel results](../../artifacts/campaign57) · [Receipt](../../artifacts/campaign57_verification/inventory.json)

## Check the saved evidence

Run at repository root with assertions enabled. These commands check the register, read the receipt and test the campaign interfaces without launching a long enumeration.

~~~sh
python -B -m composition.frontier
python -B -m composition.fiftyseven._repeat
python -B -m unittest test_composition57_repeat
~~~

The [driver](../campaign57.py) discovers the panel names. Its `ORDER` resolves each literal `REQUIRES` against the other LVII panels. Earlier archives remain read-only. Files beginning with an underscore and the listed helper modules are implementation details. For instance the nine helpers for `observations` jointly implement one saved result. The [checker](_repeat.py) rejects an unknown panel, a missing archived result, a cycle, an out-of-order prerequisite, a change to any saved byte or an incomplete accounting of either collection. The inventory includes SHA-256 digests of the published files. Only a new execution tests whether the programs still reproduce them.

The A and B collections were accumulated in stages across resumes. A match means a nonempty result file from that collection agrees byte for byte with the published panel. Some first results were built by completing calculations on already saved enumerations. The `staged` lists record explicit flags in the side records. A missing flag gives no guarantee of a fresh traversal. Some collections have no time file for a result. In particular no time is inferred for the second `sevenplus` result or for the earlier calibration outputs without a timer. The added families use the same [renderer](../fiftysix/_output.py) for the returned values of both evaluations. Equality checks serialization, arithmetic and witness selection together. A repeated implementation can repeat its own mistake. The distinct controls, legal populations and proof arguments appear in the chapters.

## Select a calculation

For a short example, choose an unused temporary directory. Save the wall time outside the result. A single calculation reads its prerequisites from the archive by default.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
tmp=$(mktemp -d)
python -B -m composition.campaign57 contextdate --seconds "$tmp/contextdate.time" > "$tmp/contextdate.json"
cmp "$tmp/contextdate.json" artifacts/campaign57/contextdate.json
python -B -m composition.fiftyseven._series --compare --inputs artifacts/campaign57 "$tmp/second" contextdate flatmenus
python -B -m unittest test_composition57_context test_composition57_flatmenus
~~~

For an independent chain omit `--inputs` from the [series runner](_series.py) and give it all the required panels in order. It reads from its own destination. Use `--inputs DIR` with the single-panel driver to read a previous chain. This is how to inspect dependencies without executing the modules.

~~~sh
python -B - <<'PY'
from composition.campaign57 import ORDER, REQUIRES
for name in ORDER:
    print(name, *REQUIRES.get(name, ()))
PY
~~~

For a new whole-campaign comparison, produce two separate trees with the same result names, using `--compare` on each run. Only when intentionally refreshing the repository receipt run `python -B -m composition.fiftyseven._repeat --record "$first" "$second"`. This writes the tracked inventory. It records missing comparisons explicitly and rejects different output. Never populate a repeat tree from the archive. Keep incomplete files outside the repeat trees.

## Environment and costs

The closing environment was Gentoo Linux on x86-64, Python 3.14.10 and GCC 16.2.1. The native programs use C++17 or C++20 with 128-bit integer operations, and some need AVX2, GMP or OpenMP. Compiler choices are local to the individual programs. The numerical and solver environment included Cython 3.3.2, gmpy2 2.3.2, highspy 1.16.1, mpmath 1.3.0, networkx 3.6.1, numpy 2.5.5, pytest 9.2.0, python-sat 1.9.dev27, scipy 1.18.1, sympy 1.14.0 and z3-solver 5.5.0.0. These are recorded versions, not minimum versions. The [interactive example](../context/driver/disclosure.html) opens locally. Its controller check uses Node.js. The [proof audit](../campaign57_gln.md) has its own source manifest and build boundary. The pilot scripts, Lean inspections and resource observations are separate from the panel inventory.

A full traversal is expensive. Some tests recompile native programs or redo searches. Use individual modules in the study index, even on a machine with many cores. The closing computations shared one logical CPU. On Linux the optional [pacing wrapper](_paced.py) requires a single CPU affinity and accepts a local temperature sensor in millidegrees. Set `cpu` to an available CPU and `sensor` to the correct readable sensor for the machine before using the example.

~~~sh
taskset -c "$cpu" python -B -m composition.fiftyseven._paced --duty 8 \
    --temperature "$sensor" --receipt "$tmp/pacing.json" -- \
    python -B -m composition.fiftyseven._series --compare --inputs artifacts/campaign57 "$tmp/paced" contextdate
~~~

Duty cycling does not guarantee a maximum temperature. A hot host led to interrupted trials and additional holds. The [display study](../campaign57_display.md) identifies the conditions of its two retained observations. The [earlier completion record](../../artifacts/campaign57_verification/completion.json) covers the outstanding LVI replays. Preserve the observed pricing inputs for those experiments. No comparison of machine speeds follows from the run times here. For the limits of the physical search, see [early caps](../campaign57_earlycaps.md), [preview](../campaign57_preview.md), [pending revisions](../campaign57_pending.md), [mixed games](../campaign57_zerofour.md) and the [closing disclosure](../campaign57.md#research-omissions-and-constraints).
