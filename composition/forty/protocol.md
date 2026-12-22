# Reproducing Campaign XL

[Report](../campaign40.md) · [Deductions](../campaign40_proofs.md) · [Tests](../../test_composition40.py) · [Archive](../../artifacts/campaign40) · [Next scope](../campaign41_plan.md)

## Checking the archive

Run at repository root with assertions enabled. These checks use the archived results and do not require a sibling checkout.

~~~sh
python -B -m unittest -q test_composition40 test_frontier test_composition39 test_killing_pilot test_geometry_pilot
python -B -m composition.frontier
~~~

The new suite checks the file inventory and serialization, replays physical schedules, both initializers and private separations, verifies exact reader and distance bounds, checks all positive eight-input colourings and recomputes the signed join search. Other checks include tariffs, joint child assignments, selected storage versions, thresholds, graph paths and search counters. Full enumeration, timing and solver lower queries require regeneration. The frontier checker tests register coverage only.

## Fresh runs

The [runner](../campaign40.py) accepts a panel name and reads its current prerequisites from `--inputs`. By default it uses the checked-in XL archive. Earlier inputs come from their original campaigns. A single example is `python -B -m composition.campaign40 diameter`. Output goes to standard output. The optional time file includes hardware-dependent measurements. Use Python 3.14 on Linux with g++ supporting C++20 and OpenMP, x86 popcount and the GMP development libraries. Several panels take tens of minutes or over an hour. Some explicitly set their own thread or process counts. Tied solutions and floating-point results can vary across solver builds.

For full regeneration use the [read-only A15 layout](../thirtythree/protocol.md#external-inputs). Set `A15` to the checkout at `360f9a98cb1b62ea9716de5ceb2a6390d524c96a` and `LARCH_DATA` to its data directory. Set `PHYLO_SRC` to a checkout providing the digest-checked [A17 projection](../metasearch_pilot.py) and the A20 topology-family tests. The one used here was at `d30d1ec2e92942a88c4cd634801519154a90d05f`. Set `PHYLO_RESULTS` to the results root including R21, A13 and `larch3-A17-B17.qrfvZtIE/stems`. The [founders archive](../../artifacts/campaign40/founders.json) records table digests for `larch3-A18-B18.gDtsiCTc/founder`, `larch3-A19-B19.eMcgLgLA/temporal` and `larch3-A20-B20.Y4qyDlQF/temporal`. These external sources are separate from this repository. All external panels were run.

Use a new directory. Omitting the indicated external paths explicitly selects archived copies of those panels.

~~~sh
set -e
out=$(mktemp -d)
python -m venv "$out/venv"
py="$out/venv/bin/python"
"$py" -m pip install highspy==1.16.1 numpy==2.5.5 mpmath==1.4.1 python-sat==1.9.dev27
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
for p in $("$py" -B - <<'PY'
from composition.campaign40 import PANELS
first = ['nine', 'lower', 'forced', 'replay', 'eleventh',
         'windows', 'policies', 'readers', 'certificate', 'reader_bound',
         'jones', 'higher', 'witness', 'angles', 'tariffs', 'walsh', 'signs',
         'spacing', 'slopes', 'harmonics', 'preserve', 'clocks', 'boundary',
         'smooth', 'labels', 'fox', 'rays']
print(*first, *(p for p in PANELS if p not in first))
PY
)
do
    src=local
    case "$p" in
      display) src=$A15 ;;
      joins) src=$A15
             if [ -z "$PHYLO_RESULTS" ]; then src=; fi ;;
      meta|founders) src=$PHYLO_SRC
             if [ -z "$PHYLO_RESULTS" ]; then src=; fi ;;
    esac
    if [ -z "$src" ]; then
        echo "Using archived $p"
        cp "artifacts/campaign40/$p.json" "$out/"
        continue
    fi
    OGI_PHYLO="$src" "$py" -B -m composition.campaign40 "$p" --inputs "$out" \
        --seconds "$out/$p.time" > "$out/$p.json"
done
echo "$out"
~~~

## Reading the evidence

* **Geometric prices.** In `geometry` the subset indices are masks. The endpoints have exact formal coefficients and distance intervals. `diameter` uses a different final pair, with the exact collinearity handled before interval comparisons. The `links` records contain paths for ordinary transport, then paths for each auxiliary copy position. Lower and upper path sums are integers in units of $10^{-24}$. An edge can carry zero cost. `labels` stores exact examples on the rays, including the updated last fraction and its Gamma ratio.
* **Programs.** `compiler` charges absence duration at cuts, `eml` tracks live versions, and `fold` permits order dependence only in the two initial arrays. In `dispatch` the last satisfiable choice is replayed independently. Re-run the SAT model for the strict lower test. The rank-nine search retains the original point IDs and checks the previous sample prefixes before adding new masks.
* **Exact screening.** The eight-input screen extends the [seven-input kernel](../thirtynine/screen.cpp) to four untouched linear terms in the suffix. Constant terms are redundant under exchanging outcomes. Each parity probe uses an odd number of observations for one edge, so a failed necessary test cannot remove a valid formula. Full edge masks and colouring decide the survivors. `higher` checks its 224 prerequisite before running 232. The box cap applies to individual calls.
* **Predictions.** `steering` keeps the two generators separate. `founders` stores all three orderings per source and every quoted gain with the no-op available. The `meta` order is lazy, shared, full prefix, third use, then third use with discovery paid on construction. For validation reads sum `validation_coordinates`, `index_reads` and `discovery`. Other counters remain separate. The held suffix sets are disjoint from all original sets as unordered keys. Source boxes can recur. The 512-draw limit creates a selected panel.
* **Adaptive prices.** `tariffs` includes both the transfer between clade families and each adjacent pair of intervals where the optimal cap changes. `policies` stores training and held totals separately. For a shared threshold pair each stream gives the unshared final sum, the saved setup on that final sum and the shared seven-horizon bill. In `rival` a vertex records side, residue and clock bin, and the two witnesses include their literal endpoints and opposite-sign images.

## Display measurements

Each cell gives the sum of two CPU times and the sum of two elapsed times in seconds, in that order. The full runs use threshold order 16, 32, 64, disabled, disabled, 64, 32, 16 after a reference traversal. The full result is compared to the reference each time. These measurements were taken under concurrent load.

| Panel | Disabled | 16 | 32 | 64 |
| --- | ---: | ---: | ---: | ---: |
| prefix-8 | 0.019 / 0.060 | 0.017 / 0.051 | 0.018 / 0.058 | 0.018 / 0.065 |
| prefix-8-identified | 0.048 / 0.189 | 0.051 / 0.188 | 0.050 / 0.173 | 0.049 / 0.158 |
| address | 0.003 / 0.020 | 0.003 / 0.009 | 0.002 / 0.010 | 0.003 / 0.013 |
| edited | 0.003 / 0.023 | 0.003 / 0.023 | 0.003 / 0.013 | 0.003 / 0.020 |
| guard-8 | 0.220 / 0.734 | 0.230 / 0.690 | 0.226 / 0.732 | 0.223 / 0.759 |
| full | 0.169 / 0.506 | 0.172 / 0.523 | 0.177 / 0.534 | 0.181 / 0.545 |
| merged | 1.545 / 4.604 | 1.641 / 5.028 | 1.634 / 5.032 | 1.609 / 4.900 |
| optimized | 46.185 / 132.772 | 16.626 / 50.588 | 16.109 / 39.084 | 15.548 / 40.266 |

The [layer histogram](../../artifacts/campaign40/display.json) rules out attributing the large optimized-panel contrast to batching. Its widest list has only 13 entries. Only three panels have lists of length at least 16. For each such list repeat 32 copies and drains in each of four blocks, plain, paired, paired, plain. Require identical object order. Total CPU seconds for plain and paired construction are 0.00014 and 0.00047 for guard-8, 0.01145 and 0.04502 for full, 0.01281 and 0.05328 for merged. This isolates list construction only. It cannot resolve end-to-end effects from retaining fewer objects.
