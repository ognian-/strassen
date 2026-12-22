# Reproducing Campaign XXXVIII

[Results](../campaign38.md) · [Proofs](../campaign38_proofs.md) · [Tests](../../test_composition38.py) · [Evidence](../../artifacts/campaign38) · [Next scope](../campaign39_plan.md)

## Checking the archive

Run at repository root with Python 3.14 and g++ supporting C++20 and OpenMP. Keep assertions enabled.

~~~sh
python -B -m unittest -q test_composition38 test_frontier
python -B -m composition.frontier
~~~

The tests read all 61 JSON files. They use the checked-in inputs to verify the integer delay induction, fold propagation, signed dependencies, harmonic colourings, reader and multiplication schedules, book prices, periodic rotation witnesses, area bounds, residual rays and forced reset trees. They repeat the graph, dispatch, wire and chiral searches. The frontier checker verifies identifier coverage. A quick individual replay is `python -B -m composition.campaign38 fold`.

Run the generators below to repeat the larger enumeration and optimization steps, including the SAT reader lower bound, harmonic support exhaustion, integer digit exclusions, ternary kernel screen, Jones boxes, interval arithmetic and the three-stage versions search. A verified construction and a freshly reproduced lower bound are separate checks. Runtime varies substantially. The archived replay took about four minutes on this host. The longest individual generators took tens of minutes.

## Fresh runs

The [runner](../campaign38.py) writes JSON on standard output. Use `--inputs` for new prerequisites and `--seconds` for separate machine measurements. The default prerequisites are this campaign's archive. Historical inputs always come from earlier archives. Different solver versions can select different tied witnesses. Some kernels use population-count instructions. The dependency list below is the one used for this run.

Read the [previous protocol](../thirtyseven/protocol.md#fresh-runs) and [input paths](../thirtythree/protocol.md#external-inputs) for the read-only phylogenetic inputs. Set `A15` to a checkout at `360f9a98cb1b62ea9716de5ceb2a6390d524c96a` for `display` and `readers`. Use `A17` at `fa46b020d03ff3e9cead194228a2b38401a58702` with the R21 and A13 results for `meta`. Set `PHYLO_RESULTS` to the results root. The `founders` panel reads the A18 memory and rewire tables under `larch3-A18-B18.gDtsiCTc/founder`. The [archive](../../artifacts/campaign38/founders.json) records digests. All four source-dependent panels ran with those data.

An unset external source variable below selects the corresponding archived input explicitly. This supports local replay of downstream panels. The script writes into a fresh directory.

~~~sh
set -e
out=$(mktemp -d)
python -m venv "$out/venv"
py="$out/venv/bin/python"
"$py" -m pip install highspy==1.16.1 numpy==2.5.5 mpmath==1.4.1 python-sat==1.9.dev27
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
for p in $("$py" -B - <<'PY'
from composition.campaign38 import PANELS
first = ['nine', 'lower', 'forced', 'replay', 'eleventh',
         'windows', 'policies', 'readers', 'reader_bound',
         'fox', 'rays', 'links', 'metric', 'witness', 'meta',
         'angles', 'steering', 'tariffs']
print(*first, *(p for p in PANELS if p not in first))
PY
)
do
    src=local
    case "$p" in
      display|readers) src=${A15:-} ;;
      meta) src=${A17:-} ;;
      founders) src=${PHYLO_RESULTS:-} ;;
    esac
    if [ -z "$src" ]; then
        echo "Using archived $p"
        cp "artifacts/campaign38/$p.json" "$out/"
        continue
    fi
    OGI_PHYLO="$src" "$py" -B -m composition.campaign38 "$p" --inputs "$out" \
        --seconds "$out/$p.time" > "$out/$p.json"
done
echo "$out"
~~~

## Reading the evidence

* **Joint assignments.** `fold` contains the entire transition table, its five reachable relations and each final output domain. `dispatch` stores lower-bound histograms by arm and the winning incoming choices. In `readers` a plan row gives a clade, newly possible owner numbers and private tests on the positive branch. `reader_bound` rebuilds the relaxed Boolean cover with CaDiCaL.
* **Physical library.** `digits` stores sufficient pairs, exclusion statistics and triangle orbits. Its two panels and pooled panel use their own optional inequality indices. The incumbent price-85 solutions and first failed vectors come from [XXXVII](../../artifacts/campaign37/digits.json). The additional integer exclusion trees are checked during generation. In `transport` the fourth entry of a repaired code is the extra physical mask. The library comparison includes the union of all purchased row supports, using the old prefix charges. It compares the constructed extensions. It does not exhaust solutions of every affine mask equation.
* **Schedules.** Each `compiler` entry names its canonical row. Read the order and log there. In `walsh` each record has unsigned dependencies, a date-membership bit mask and all signed prefixes for that graph. Read twelve six-bit fields from the low end and subtract 24 from each to recover six signed pairs. A date index includes its precedence setting. Occupancy and legality depend only on unsigned uses. Signed coefficients still distinguish physical executions.
* **Search bounds.** `jones` is the full six-insertion run at 216. `signatures` replays the previous 208 split experiment so the disagreement population stays fixed. `nine` through `eleventh` extend the prior rank-nine sample independently of the two-factor supplier edits. In `recovery` 999 means no feasible plan within the tested ceiling. The flag comparison adds one paid retransmission to a successful one-bit plan. The proof notes justify optimality for a pure public return erasure. A shared fault budget remains open.
* **Measurements.** The two controls in `steering` use the same held groups, with zero and three feature reads per candidate. The single-feature training stage requires a nonzero feature, and the previous abstention policy remains a separate control. The gate uses the lifetime sum when the group has at least 32 members. `tariffs` prices the index and measurement weights separately. It also recomputes matched left and right conditional rates for the three-label and four-label events. Event size four means an optimum can avoid any proper subset but cannot avoid all four labels. The angle solver checks this by direct recomputation on three deleted prefixes.
* **Display measurements.** `layers` stores part count, suffix sets, total elements, shallow container bytes and maximum retained output width. The warm order was immediate, paired, paired, immediate on each of eight inputs. Summed elapsed times by position were 213.16, 269.53, 136.92 and 121.65 seconds. Maximum traced allocations across inputs were 48,493,596 bytes for immediate and 48,493,508 for paired. The measurements include concurrent load. Use the per-run timing output for new comparisons. Only the structural logs and answers enter the JSON archive.
* **External tests.** The additional tree generator uses seed 38126 and 120,000 attempts. Only complete legal trees enter the counts. Alternating rows of one rewire family give a retrospective split. The bank scan cannot replace independent starts or establish an out-of-family ranking result.
