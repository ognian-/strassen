# Reproducing Campaign XLII

[Report](../campaign42.md) · [Deductions](../campaign42_proofs.md) · [Tests](../../test_composition42.py) · [Archive](../../artifacts/campaign42) · [Next scope](../campaign43_plan.md)

## Checking the archive

Run at repository root with assertions enabled. These checks use the archived results and do not require a sibling checkout.

~~~sh
python -B -m unittest -q test_composition42 test_frontier test_composition41 test_composition40 test_composition34 test_killing_pilot test_geometry_pilot
python -B -m composition.frontier
~~~

The suite checks the archived inventory and serialization, replays the original and reassociated arithmetic, verifies that peak sixteen fails, checks the reader dual, separates named trees, reconstructs the Walsh corrections and verifies the price cells and outage counts. With SymPy installed it also regenerates the rational elimination and block tests. The frontier checker tests register coverage only. Recomputing exhaustive searches, external tree construction and timings requires the generators.

## Fresh runs

The [runner](../campaign42.py) accepts a panel name and reads its current prerequisites from `--inputs`. By default it uses the checked-in XLII archive. Earlier inputs come from their original campaigns. A single example is `python -B -m composition.campaign42 diameter`. Output goes to standard output. The optional time file includes hardware-dependent measurements. Use Python 3.14 on Linux with g++ supporting C++20 and OpenMP, x86 popcount and the GMP development libraries. Some searches took tens of minutes on the generation machine. Some explicitly set their own thread or process counts. Tied solutions and floating-point results can vary across solver builds.

For full regeneration use the [read-only A15 layout](../thirtythree/protocol.md#external-inputs). Set `A15` to the checkout at `360f9a98cb1b62ea9716de5ceb2a6390d524c96a` and `LARCH_DATA` to its data directory. Set `PHYLO_SRC` to a checkout providing the digest-checked [A17 projection](../metasearch_pilot.py) and the topology-family founder routines. The one used here was at `f30f6122dd4c23e60edb8821be465d9139ff98b7`. Set `PHYLO_RESULTS` to the results root with R21, A13, `larch3-A14-B14.nva7PCJK/replay` and `larch3-A17-B17.qrfvZtIE/stems`. The [founders archive](../../artifacts/campaign42/founders.json) records table digests for `larch3-A18-B18.gDtsiCTc/founder`, `larch3-A19-B19.eMcgLgLA/temporal`, `larch3-A20-B20.Y4qyDlQF/temporal`, `larch3-A21-B21.zMYXFzug/temporal` and `larch3-A23-B23.7YViPMG3/temporal`. These sources are separate from this repository. All external panels were run.

Use a new directory. Omitting the indicated external paths explicitly selects archived copies of those panels.

~~~sh
set -e
out=$(mktemp -d)
python -m venv "$out/venv"
py="$out/venv/bin/python"
"$py" -m pip install highspy==1.16.1 numpy==2.5.5 mpmath==1.3.0 sympy==1.14.0 python-sat==1.9.dev27
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
for p in $("$py" -B - <<'PY'
from composition.campaign42 import PANELS
first = ['nine', 'lower', 'forced', 'replay', 'eleventh',
         'windows', 'policies', 'readers', 'certificate', 'reader_bound',
         'sites', 'joins', 'joint', 'pins', 'walsh', 'signs',
         'wires', 'blocks', 'compiler', 'avoid']
print(*first, *(p for p in PANELS if p not in first))
PY
)
do
    src=local
    case "$p" in
      display) src=$A15 ;;
      joins|joint|pins) src=$A15
             if [ -z "$PHYLO_RESULTS" ]; then src=; fi ;;
      meta|founders) src=$PHYLO_SRC
             if [ -z "$PHYLO_RESULTS" ]; then src=; fi ;;
    esac
    if [ -z "$src" ]; then
        echo "Using archived $p"
        cp "artifacts/campaign42/$p.json" "$out/"
        continue
    fi
    OGI_PHYLO="$src" "$py" -B -m composition.campaign42 "$p" --inputs "$out" \
        --seconds "$out/$p.time" > "$out/$p.json"
done
echo "$out"
~~~

## Reading the evidence

Each register link names a panel. Masks retain the labels of the parent campaign. Exact rational coordinates use integer ratios or strings. In the [proofs](../campaign42_proofs.md) and [geometric checks](../campaign42_geometry.md) the hypotheses are part of each result.

* **Products and deletions.** In `harmonics` each width row contains the screen count, winner count, zero-parent exceptions above six, unreachable winners, and minimum and maximum parent counts. The sentinel minimum 100 means no winner. Each largest record contains the linear mask, the two product masks and all reachable roots. In `wires` the partition entries give pattern indices, with parity relation size three or four. `blocks` checks the surviving proportionalities by exact polynomial operations.
* **Execution.** Each schedule has eight records in capacity order 14 then 15, with two through five extra openings per capacity. A record gives the search information, duration, initial absence mask and the operation and post-cut mask at each step. `avoid` forbids one value for the entire execution. `residual` orders the original graph first, followed by the infeasible and then the feasible edit. Its online rows give expansions, arcs, hits, transport comparisons and updated colours. Policy rows record probes, failed choices, finite mistakes, finite regret, probes on the complete attempt, its cost or null, and the walk. The `eleventh` sample carries forward XLI and reads four fresh panels.
* **Geometry.** In `diameter` the first four fields are upper coordinates and increments. The fifth counts consecutive passing endpoint checks. For two passes the last field contains finite height records. Otherwise it is empty or gives the first accepted slope numerator and the records. Each finite row contains the height, two lattice sites and a deficit bound. `links` records costs in units of $10^{-24}$ for both independent and accumulated charges, each with lower and upper rounding. `clocks` gives the axis budget, active line count, segment count and failure count. Zero budget needs no segment checks.
* **Placement and transport.** In `crossing` each frontier record starts with term count, correction support, routed traffic and cancellation. The last two fields give the selected factors or Strassen mask and corrections. `knots` keeps the first-reply compression separate from the independent phase and word controls. Each phase record gives the periods, independent choices, common period, link count, surviving shifts and isolated forward and shortest distances. The word rows give shift, distance, reduced length and Magnus counts by degree.
* **Shared capacity.** In `union` each local row gives the vertex, bank size, number of private obligations per primary, best common reserve and best uncovered count per failure if selected separately. Common choices minimize failed scenarios, missing external arrivals and uncovered maximal demands lexicographically. Only the local outgoing preimages are imposed against the other primary banks. The count excludes repairs to incoming internal arcs at a failed destination, so failure of this necessary test rules out a full repair with these banks. A passing individual test alone would require a separate joint replay. `rdic` uses actual overlaps and recomputed pair and triple lower bounds at each colouring. `marks` counts renewals over the reachable tree subject to the inherited path bounds.
* **Tree readers.** `sites` intersects the two individual winner arrangements with the joint one. Each cell has the three affine triples, their chosen assignments, excess triple and rational vertices including the excess at each. `joint` uses the earlier 83-question schedule for the reserved internal question. `pins` uses the current 84-question schedule and the new price cells. `readers` and `relax` distinguish the actual chronology and its relaxation. `reader_bound` verifies the scaled multipliers in `certificate` using integer arithmetic.
* **Timing.** The `display` archive contains input lengths and repeat counts. The time file holds raw samples. Each arm has 4,304 mirrored records with 32 invocations per record. Sum CPU fields over suffix records by arm to reproduce the comparison. The four measured totals in seconds were 0.190 for Python, 0.375 for a prepacked native reversal, 1.040 with materialization and 2.184 including packing. The input objects remain live for all borrowed pointers. Random order and reverse order use identical inputs. Each timed result is checked against the reference by identity. No portable timing ratio or new switch threshold is assumed.
* **Finite dynamics.** `minor` compares the previous and current weights at one rate, records partial reductions and logs monotone lower bounds at powers of two. Its final two lists identify forced and changed coordinates. `cohorts` charges separately for selecting a decoder by offset. `rival` retains finite cutoffs and records both signs. The historical `windows` data support traversal comparisons only.
