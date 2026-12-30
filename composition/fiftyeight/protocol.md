# Reproducing Campaign LVIII

[Report](../campaign58.md) · [Study index](../campaign58_index.md) · [Plan](../campaign58_plan.md) · [Panel results](../../artifacts/campaign58) · [Receipt](../../artifacts/campaign58_verification/inventory.json)

## Check the saved evidence

Run at repository root with assertions enabled. These commands check the register, read the receipt and test the campaign interfaces without launching a long enumeration.

~~~sh
python -B -m composition.frontier
python -B -m composition.fiftyeight._repeat
python -B -m unittest test_composition58_repeat
~~~

The [driver](../campaign58.py) discovers every public Python panel. Its order respects literal local prerequisites. Earlier campaign archives, supplied tables, native receipts and historical inputs are separate. See the [inventory code](_repeat.py) and [handoff tests](../../test_composition58_repeat.py).

Two collections of **81** results were computed in separate destinations during the campaign, sharing the same code, inputs and any prerequisite records identified in each chapter. Both match the archive byte for byte. No time file flags a staged result. This comparison checks the saved observations including witness selection. It cannot certify a paper proof, an external repository, solver completeness, independence of repeated pseudorandom trials or the truth of a shared input. The [study index](../campaign58_index.md) links the additional mathematical and computational controls.

For the ninth cycle, the panel consumes three saved enumeration receipts. Rebuild and compare all three separately with `python -B -m composition.fiftyeight.orients`. We also checked that second native traversal. GCC warns about falling through a renamed legacy entry point inherited from LVII. That entry is never called. The [physical search](../campaign58_resets.md) includes limited pilots outside the JSON inventory. Their explicit stop records stay separate. A cost cap reached by a solver never certifies a negative answer.

## Select a calculation

For a short example, choose an unused temporary directory. Save the wall time outside the result. A single calculation reads its prerequisites from the archive by default.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
tmp=$(mktemp -d)
python -B -m composition.campaign58 acquisition --seconds "$tmp/acquisition.time" > "$tmp/acquisition.json"
cmp "$tmp/acquisition.json" artifacts/campaign58/acquisition.json
python -B -m composition.fiftyeight._series --compare --inputs artifacts/campaign58 "$tmp/second" acquisition radial
python -B -m unittest test_composition58_acquisition test_composition58_radial
~~~

For an independent chain omit `--inputs` from the [series runner](_series.py) and give it all the required panels in order. It reads from its own destination. Use `--inputs DIR` with the single-panel driver to read a previous chain. This is how to inspect dependencies without executing the modules.

~~~sh
python -B - <<'PY'
from composition.campaign58 import ORDER, REQUIRES
for name in ORDER:
    print(name, *REQUIRES.get(name, ()))
PY
~~~

For a new whole-campaign comparison, produce two separate trees with the same result names, using `--compare` on each run. Only when intentionally refreshing the repository receipt run `python -B -m composition.fiftyeight._repeat --record "$first" "$second"`. This writes the tracked inventory. It records missing comparisons explicitly and rejects different output. Never populate a repeat tree from the archive. Keep incomplete files outside the repeat trees.

## Environment and costs

The experiments used a Linux x86-64 host with a Python environment, native compilers and exact and numerical solvers. Along with the packages listed in [LVII](../fiftyseven/protocol.md#environment-and-costs), some replays need native graph enumeration utilities or archived tables. The [new interactive example](../context/driver/acquisition.html) opens locally. Its JavaScript was checked with Node and its layout in Firefox. The [external proof review](../campaign58_geometry.md) documents exactly which source and build checks were possible.

The work shared one logical CPU for the main numerical jobs with single-thread limits and frequent thermal holds. Timings are intentionally excluded from the mathematical claims. The optional [earlier pacing tool](../fiftyseven/_paced.py) on Linux accepts a local CPU and a readable millidegree temperature sensor. Choose both for your own host if using it.

~~~sh
taskset -c "$cpu" python -B -m composition.fiftyseven._paced --duty 8 \
    --temperature "$sensor" --receipt "$tmp/pacing.json" -- \
    python -B -m composition.fiftyeight._series --compare --inputs artifacts/campaign58 "$tmp/paced" acquisition
~~~

Pacing is an aid to limiting load and provides no temperature guarantee. For full test replay use `python -B -m unittest discover -p 'test_composition58*.py'` at repository root or run the individual modules with the same environment. Native searches and repeated large tests can be expensive.
