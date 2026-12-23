# Reproducing Campaign XLVIII

[Results](../campaign48.md) · [Proofs](../campaign48_proofs.md) · [Tests](../../test_composition48.py) · [Archive](../../artifacts/campaign48) · [Next scope](../campaign49_plan.md)

## Checking the archive

Run at repository root with assertions enabled. These commands use the archived data and need no tree checkout.

~~~sh
python -B -m unittest -q test_composition48 test_composition47 test_compositionR test_composition46 test_composition45 test_frontier
python -B -m composition.frontier
~~~

There are 52 executable panels. The [register](../campaign48.md#recurring-lines) has 52 standing identifiers with a many-to-many link to their files. The first six investigations also use [coherence](coherence.py), [cuts](cuts.py), [substitution](substitution.py), [cubes](cubes.py) and [metric](metric.py). To repeat an individual calculation, for example the exact clock onset using the archived strip, run

~~~sh
python -B -m composition.campaign48 onset > /tmp/strassen-onset.json
cmp /tmp/strassen-onset.json artifacts/campaign48/onset.json
~~~

The tests include independent small sign fibres, recovery of the rational collinearity polynomials, the word conflict search, direct chain and circuit checks, the inner geometric witnesses, cardinalities and consistency of the saved intervals, signed return schedules and exact clock signs. The tests do not regenerate the entire archive. In particular rerun geometry for the full outer cover, clocks for the edge arrangement, Fox for the subdivision, and the SAT panels for their infeasible sublevels. The solver results have no separate proof logs. Alternate tied solutions, floating point last digits and elapsed times may vary.

## Fresh runs

The generation host used Linux, CPython 3.14.10 with development headers, C++20 with unsigned 128-bit integers, GMP development libraries, x86 popcount and OpenMP. Native programs and the Cython build use temporary directories. Run one panel at a time. Several use process pools internally, with up to eight workers in the clock scan. Some scans take several minutes each. Keep the prior campaign archives in place.

The external inputs follow the [XLIV layout](../fortyfour/protocol.md#fresh-runs). Set A15 to the pinned source at revision 360f9a98cb1b62ea9716de5ceb2a6390d524c96a for display. Set PHYLO_SRC to the topology source at 56fc0d5512fd350cb6c3f4f40b6fe4dd24686378 for meta. Set PHYLO_RESULTS to the read-only results directory and LARCH_DATA to the Larch data directory. Both external panels ran in this campaign. The recipe explicitly copies their saved records if those inputs are unavailable. The triplet and founder calculations read previous archives. Founders reuses the [A27 rows](../../artifacts/campaign47/founders.json).

~~~sh
set -eu
out=$(mktemp -d)
python -m venv "$out/venv"
py="$out/venv/bin/python"
"$py" -m pip install highspy==1.16.1 numpy==2.5.5 mpmath==1.3.0 sympy==1.14.0 python-sat==1.9.dev27 Cython==3.3.2 scipy==1.18.1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=.
export PHYLO_RESULTS LARCH_DATA
for p in $("$py" -c 'from composition.campaign48 import PANELS; print(*PANELS)')
do
    src=.
    case "$p" in
      display) src=${A15:-} ;;
      meta) src=${PHYLO_SRC:-} ;;
    esac
    case "$p" in
      display|meta)
        if [ -z "$src" ] || [ -z "${PHYLO_RESULTS:-}" ] || [ -z "${LARCH_DATA:-}" ]
        then
            echo "Reusing archived $p"
            cp "artifacts/campaign48/$p.json" "$out/"
            continue
        fi ;;
    esac
    OGI_PHYLO="$src" "$py" -B -m composition.campaign48 "$p" --inputs "$out" \
        --seconds "$out/$p.time" > "$out/$p.json"
done
echo "$out"
~~~

The runner lists panels alphabetically. This builds clocks before onset, which takes its strict witnesses from the new output directory. Without the inputs flag onset reads the archived clocks. The XLV exchange, dispatch, transport and RDIC readers have additional options for these runs. Their default depth, counter layout, sealing rule, callback arguments and trial limits remain intact. The XLVI geometric checker has a further optional refinement at 262,144 bins. The older schedules stop below it.

## Interpreting the panels

* **Witnesses.** In coherence the leaves and internal sums are reduced separately modulo sign, and the source tuples only modulo one global sign. Square and pentagon counts are counted per face and boundary. The bit histogram weights tree and orbit pairs. The separate prefix graph records component count, observed fibre size and number of such fibres across all menus at modulus six. In cuts, positions are zero-based and a mark reads all three signed vectors. The histograms and graft use unordered children.
* **Analytic and metric checks.** Substitution gives the two finite transforms in their common basis and an independent guarded EML evaluation. Cubes verifies the boundary and generator identities with integer matrices. The uniform section is the transpose of the projection divided by the number of forgotten vertex choices. Areas are recomputed by summing squared minors. Metric differentiates the disk in log radii, tests common scale, then compares the full and contracted Work2 Gram matrices. In geometry each interval ends with the boundary resolution, maximal three-step surplus and number of possible starts. A negative surplus excludes the whole box. Gaps record coarse inconclusive tests. The last inner certificate includes a permutation, rotation and a possible expanded point.
* **Costs.** In compiler the schedule is common to both capacities while the absence histories are separate. EML tracks the actual word through each projected merge. Smooth fits a first-step rejection on parent 19 and reports the other twelve separately. Each row orders the live walk, rejection walk, full arc count, square tie, first-step data, rejection rule, random and degree walks after the parent and oracle. Reported reads include failed prefixes. On RDIC use the same cold evaluator to verify picks by bill, source size and immediate child change. The child statistic uses changes from actual replays. Reading destinations alone does not price the recolouring work.
* **Physical delivery.** The exchange cache rows contain the case, prefix count and six counters produced by [the reader](extend.cpp). Distinct requested keys can be far fewer than the records constructed. The signed schedule panel uses a fixed first 43 positions and displacement four on the rest. The two-product matrix schedule counts issued products and unfinished output sums. In stock, the extra column survives only through the first failing read and only the inverse split is considered. In recovery a core lists the nested target, direction, privileged answer, probe pair, three local word masks and deletion witnesses. A mask uses bits 0, 1 and 2 for the two ordinary replies and the erasure. Each deletion lists the first answer, word, and one feasible first probe with its three conditional probes.
* **Breakpoints and diagnostics.** In phase every fixed history has slope zero through three in scaled fee. Against the candidate line of slope one it suffices to cut at all nonconstant relative crossings and evaluate the cuts and open cells. The other loss instance has four sampled fees. In clocks the signed row indices are zero-based and the reported failure threshold is an infimum. The nominal table compression in slopes prices each compressed entry as four bytes with one extra probe. The packing validation statistic is a selection rule. The periodic policy, tree timings and held-root comparisons apply to the stated samples.
* **Trees.** Pins uses a clade containing the first two bits and excluding the third. The same predicate applies across different leaf sets. Private off-plan fillers are counted by availability. Display runs six one-call and six two-call subprocesses, alternating order within pairs and rotating three input prefixes. Both methods round-trip their outputs through pickle. The compiled method pays its load fee once per process. The build is separate. Founders fits without the held lineage each time. In meta a repeated slice space avoids fifteen element tests but every support still pays for validation. Reported batch crossings assume unit cost and reuse of the same family. Timed compilation, measured execution and modeled read counts are separate quantities.
