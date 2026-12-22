# Campaign XXXV reproduction

[Report](../campaign35.md) · [Proofs](../campaign35_proofs.md) · [Archive](../../artifacts/campaign35) · [Tests](../../test_composition35.py) · [Questions for XXXVI](../campaign36_plan.md)

## Checking the archive

Run at repository root with Python 3.14 and a C++20 compiler. The certificate checks use the committed data, including earlier campaigns. They need no sibling checkouts or optimization packages. The delay check can take several minutes. It recomputes all 68 supersolution inequalities in integer arithmetic. The inventory test checks formatting and panel coverage. It cannot certify the mathematics of each panel.

~~~sh
python -B -m unittest -q test_composition35 test_frontier
python -B -m composition.frontier
python -B -m composition.campaign35 dispatch > /tmp/xxxv-dispatch.json
cmp /tmp/xxxv-dispatch.json artifacts/campaign35/dispatch.json
~~~

## Fresh computation

The [runner](../campaign35.py) writes evidence to standard output. Its `--inputs` argument locates prerequisites produced in this campaign. Earlier archives remain fixed. In particular the union panel starts from the saved retained catalogues and the Walsh experiment uses the earlier physical schedule. `--seconds` records timings separately. For a single panel the default prerequisites are the archived ones. Do not use Python's `-O` flag, which disables evidence checks.

The script below regenerates the 55 panels in dependency order. Without external data it copies four archived results and runs the other 51 panels. Some solvers may select different tied witnesses. Compare objectives and recheck constraints before interpreting a changed witness. HiGHS and NumPy are used by `digits`, `knots`, `cliques` and `readers`. The interval evaluation in `pascal` uses mpmath. Allow several GiB for large tables and several hours for sequential regeneration.

For full regeneration supply `A15` and `A17` as two read-only paths to the phylogenetics source. Export `PHYLO_RESULTS` as the results root and set `LARCH_DATA` if the data directory differs from the earlier default.

* `display` and `contact` use the [A15 pin and results](../thirtythree/protocol.md#external-inputs) at `360f9a98cb1b62ea9716de5ceb2a6390d524c96a`.
* `meta` rechecks [the A17 projection](../campaign34_metasearch.md#replay-and-limits), including the older R21 and A13 inputs. This run used `fa46b020d03ff3e9cead194228a2b38401a58702`. It compares the projection with the saved pilot before timing any policy.
* `founders` reads only four TSVs under `larch3-A18-B18.gDtsiCTc/founder` in the results root. The [archive](../../artifacts/campaign35/founders.json) records SHA-256 digests of the dictionary, training, prices and events tables. The mixed reader experiment needs only the earlier committed interiors.

~~~sh
set -e
out=$(mktemp -d)
python -m venv "$out/venv"
py="$out/venv/bin/python"
"$py" -m pip install highspy==1.16.1 numpy==2.5.5 mpmath==1.4.1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
for p in $("$py" -B - <<'PY'
from composition.campaign35 import PANELS
first = ['nine', 'lower', 'forced', 'replay', 'eighth', 'residual',
         'suppliers', 'windows', 'policies', 'jones', 'signatures']
print(*first, *(p for p in PANELS if p not in first))
PY
)
do
    src=local
    case "$p" in
      display|contact) src=${A15:-} ;;
      meta) src=${A17:-} ;;
      founders) src=${PHYLO_RESULTS:-} ;;
    esac
    if [ -z "$src" ]; then
        cp "artifacts/campaign35/$p.json" "$out/"
        continue
    fi
    OGI_PHYLO="$src" "$py" -B -m composition.campaign35 "$p" --inputs "$out" \
        --seconds "$out/$p.time" > "$out/$p.json"
done
echo "$out"
~~~

## Reading costs and controls

**Named search.** The three records per bank in [meta](meta.py) hold the original chart, the lazy chart and the six-attempt shortcut with fallback. Each contains the bill and the mode, box, returned rank and chart calls per query. Test rank equality for the first two and actual success or certified absence for the third. The shortcut pays for scanning names, computing frequencies when needed and attempting joins. These are paired measurements on the existing five banks. There is no independent A17 forecast here.

**Temporal estimates.** In [contact](contact.py) remove all candidates in the query family after matching strata. Keep up to five nearest neighbours, using a fixed shuffle for ties. Divide each error numerator by 60 times the number of matched queries. Reversal and seeded permutation operate on the three time windows within each feature type. The arithmetic and pair-price experiments have different outcomes and units.

**Proposal transfer.** In [founders](founders.py) the 1,025 steps in 36 training histories define scores on the dictionary. For a history of length `n` weight gain by `1 + min(2, 3*k//n)`, taking `k` as step index, reversed index or a permutation seeded by the history name. Plain gain uses weight one. Break ties by ascending ID. Restrict each ordering to the available memory menu for each of the 30 disjoint de novo histories. Price and event labels enter only after ranking. Warm histories are excluded. This retrospective comparison tests the ranking on the available menus. It does not predict the cost of generating them.

The stored order is plain, late, early, shuffled. Each policy saves its top one and top five. Columns below sum the first event hit indicator, number of the first five events covered, best available gain among probes and joins over the 30 histories.

| Policy | Probes per history | First hits | Events covered | Sum of best gains | Joins |
|---|---:|---:|---:|---:|---:|
| Plain | 1 | 26 | 30 | 60 | 477 |
| Late | 1 | 0 | 0 | 30 | 403 |
| Early | 1 | 26 | 30 | 60 | 477 |
| Shuffled | 1 | 0 | 27 | 57 | 557 |
| Plain | 5 | 26 | 89 | 60 | 2,430 |
| Late | 5 | 21 | 23 | 52 | 2,297 |
| Early | 5 | 26 | 92 | 60 | 2,484 |
| Shuffled | 5 | 26 | 68 | 60 | 2,481 |

## Timing observations

These are single runs in seconds. Some ran concurrently. Traced Python heap peaks are in bytes and exclude native allocations. Neither wall time nor peak memory enters a proof.

* Building and checking the physical metasearch projection took 48.01 seconds. Once projected, native chart, lazy and shortcut took 0.519, 0.365 and 0.126 seconds respectively. The shortcut changes the answer contract. Rarity took 0.475, 0.446 and 0.553 seconds.
* In the separate abstract tree search, preparation and two batches took 0.041, 4.246 and 4.124 seconds for size six, then 0.450, 0.547 and 0.562 seconds for sampled size seven. Both depots are already available in the placement comparison.
* Longer panel times included `marks` 1,240, `lifts` 1,027, `returns` 741, `jones` 626, `variations` 452, `disclosure` 387 and `union` 342 seconds.

The display timer runs the original, selective, earlier and truth-table methods in order, checking exact equality. The table compares the first two.

| Input | Original seconds | Selective seconds | Original peak | Selective peak |
|---|---:|---:|---:|---:|
| Identified prefix 8 | 0.338 | 0.340 | 1,029,360 | 1,029,352 |
| Merged | 9.641 | 8.502 | 10,212,612 | 10,270,020 |
| Optimized | 49.648 | 57.997 | 48,491,852 | 48,498,924 |
