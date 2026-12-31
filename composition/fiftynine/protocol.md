# Reproducing Campaign LIX

[Report](../campaign59.md) · [Study index](../campaign59_index.md) · [Agreed plan](../campaign59_plan.md) · [Panel results](../../artifacts/campaign59) · [Two-tree inventory](../../artifacts/campaign59_verification/inventory.json)

## Fast checks

Use repository root with Python assertions enabled. These commands check the register, read the inventory, test the handoffs and exercise all three interactive examples. They leave the large searches alone.

~~~sh
python -B -m composition.frontier
python -B -m composition.fiftynine._repeat
python -B -m unittest test_composition59_repeat
node --test composition/context/driver/{braid,bands,nodes}.test.cjs
python -B composition/context/green_check.py
~~~

Open [Bits in a braid](../context/driver/braid.html), [Two points in one ball](../context/driver/bands.html) and [Two curves, one count](../context/driver/nodes.html) locally. The first includes the phase dial. The second uses population quadrature in the panels, including the coarse cases that misclassify the intervention. The third counts points and exposes the effect of taking a power on branch cycles. The controller tests exercise the computations and check the embedded band data. Visual inspections used Firefox. These pages work without external services.

## One experiment

The [driver](../campaign59.py) loads a single panel by name and defaults to archived prerequisites. The [series runner](_series.py) uses a separate output directory and reads prerequisites there unless given `--inputs`. Earlier campaign data and retained source tables are separate inputs. Read the experiment's chapter for definitions and external controls. Here is a short return from a single threshold to the paired test.

~~~sh
tmp=$(mktemp -d)
python -B -m composition.campaign59 shortbands --seconds "$tmp/elapsed.json" > "$tmp/shortbands.json"
cmp "$tmp/shortbands.json" artifacts/campaign59/shortbands.json
python -B -m composition.fiftynine._series --compare --inputs artifacts/campaign59 \
  "$tmp/check" shortbands doubleball leak
python -B -m unittest test_composition59_shortbands test_composition59_leak
~~~

For a source comparison of the [128 arrows](../campaign59_twisted.md) also supply the historical checkout as indicated there. The standard calculation retains the actual matrices. The [local arithmetic chapter](../campaign59_local.md#8-proof-status-and-return-tests) distinguishes numerical and source comparisons from independent checks of exported declarations. The Lean environment, frozen exports and external checkers are separate from the Python inventory.

## Replay order and verification

The driver reads each literal `REQUIRES` tuple before importing its numerical code. To inspect the order and dependencies, run

~~~sh
python -B - <<'PY'
from composition.campaign59 import ORDER, REQUIRES
for name in ORDER:
    print(name, *REQUIRES.get(name, ()))
PY
~~~

To replay the full chain in a fresh directory, use the same reported order with no `--inputs`. A separate process per panel also works and limits cumulative memory. Native searches can be expensive. In bash the following sequential loop stops at the first discrepancy.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
python -B -c 'from composition.campaign59 import ORDER; print(*ORDER, sep="\n")' > "$tmp/order"
for tree in first second; do
  while read -r panel; do
    python -B -m composition.fiftynine._series --compare "$tmp/$tree" "$panel" || exit 1
  done < "$tmp/order"
done
python -B -m unittest discover -p 'test_composition59*.py'
~~~

The [receipt checker](_repeat.py) records missing comparisons and rejects different output. It writes the repository inventory only when explicitly given `--record "$tmp/first" "$tmp/second"`. A fresh comparison needs two directories of actual calculations. Copying an archive does not constitute a replay. Time files are kept outside the result comparison.

The two recorded trees were computed during the campaign, in batches. They use the same code, inputs and archived prerequisites where identified. Equality checks witness selection and saved numerical results. It cannot certify a paper proof, an external repository, solver completeness, independence of repeated pseudorandom trials or the truth of a shared input. The [study index](../campaign59_index.md) links the additional mathematical and computational controls. Timed-out or capped searches and floating point proposals are kept distinct from completed exclusions.

## Environment and load

The host was Linux x86-64 using Python 3.14.10 and GCC 16.2.1, with the [LVII solver environment](../fiftyseven/protocol.md#environment-and-costs). C++20 and the numerical and exact packages used there are relevant for the larger jobs. The main calculations shared one logical CPU and used thermal holds. After the host became exclusive, the last three independent kernel jobs ran on separate physical cores with temperature holds, one worker per job. The commands below run the same checks sequentially. This makes elapsed times unsuitable for comparing implementations. On Linux the optional [earlier pacing tool](../fiftyseven/_paced.py) accepts a CPU affinity and a local millidegree sensor. Pacing limits load and provides no temperature guarantee. The largest stock jobs also need several gigabytes of free memory. For a small entry point the tests for `hiddenfv` recover the curvature by independent implicit differentiation, and the tests for `serial` include positive and negative signed paths on a small directed graph.

## Six support sets and seven separate export checks

The [six proof selections](../campaign59_supports.md) use the LVII [solution inputs](../lvii_pilot/gln/reproduce.md) and [client exports](../lvii_pilot/gln/client/reproduce.md). The small [support table](../../artifacts/campaign59_verification/gln/supports.json) and the [input manifest](../../artifacts/campaign59_verification/gln/exports.json) are separate from the 190 computational panels. The first command below replays the finite menu searches. The tests verify each distance, including the cyclic lower bounds, and exercise log parsing with success and failure controls.

~~~sh
python -B -m composition.fiftynine._supports
python -B -m unittest test_composition59_supports test_composition59_exports
~~~

For a full reconstruction let `J` name the preserved LVII run directory. The programs use the existing names and hard links under `ck` for verifying the same inputs. They require the earlier checker, the frozen control in `review-notes/verification`, the name tables and conversion suffixes. The new comparison uses the [same expression reader](../lvii_pilot/gln/compare.cpp) compiled from source. Choose a fresh scratch directory. These jobs can use substantial memory.

~~~sh
W=$(mktemp -d)
for f in tpu.tsv tpualt.tsv tpualt.json tpualt.ndjson; do
  ln -s "$J/$f" "$W/$f"
done
g++ -std=c++20 -O3 composition/lvii_pilot/gln/compare.cpp -lsimdjson -o "$W/compare"
"$W/compare" "$J/tpu.ndjson" <"$J/tpualt.ndjson" >"$W/tpualt.diff.tsv"
python -B -m composition.fiftynine._supports --source "$J" --compare "$W"
python -B -m composition.fiftynine._exports --source "$J"
~~~

The [manifest reader](_exports.py) hashes the declarations and auxiliary tables, checks the two sets of appended maps and reads the old negative control. For fresh proof checking use the pinned con-leche from Lean 4.37.0-rc2 with one worker and assertions in the log reader. The commands below assume a compatible runtime for that distribution. The recorded host used the same local dynamic loader and libraries as the earlier checker. Stop on failure and inspect that job before drawing any conclusion.

~~~sh
(
  set -e
  cd "$J/ck"
  checker="$J/lean-4.37.0-rc2-linux/bin/con-leche"
  for key in g1 qb realperiod tpu tpualt five; do
    "$checker" --jobs=1 --verified --progress=10000 "$key.ndjson" >"$W/$key.txt" 2>&1
  done
  "$checker" --jobs=1 --verified --progress=10000 --compare \
    panelbridged.ndjson bothbridged.ndjson >"$W/both.txt" 2>&1
)
cp artifacts/campaign59_verification/gln/exports.json "$W/"
python -B -m composition.fiftynine._exports --logs "$W" --out "$W/verdicts.json"
~~~

All seven [recorded verdicts](../../artifacts/campaign59_verification/gln/verdicts.json) now pass. Run `python -B -m composition.fiftynine._exports` with no arguments to compare the archived logs, input inventory and frozen progress against those records. The [final comparison](../campaign59_local.md#completion-of-the-seven-independent-checks) describes the two checked inputs on the paired job. Its 493 names must match, even if a different list has the right size.

For the [period report](../../artifacts/campaign59_verification/gln/period.json) run the LVII [period reader](../lvii_pilot/gln/lattice/period.py) from the export directory with `report --log "$W/realperiod.txt"`.

Fresh logs carry timings, so compare accepted counts and the justified names separately from the digests of the logs. The comparison reader tests the whole set of 493 names. A prefix, even when close to completion, provides no verdict. A structural replacement of a particular proof does not formalize any new mathematical argument in the current campaign.
