# Reproducing Campaign XLIV

[Report](../campaign44.md) · [Deductions](../campaign44_proofs.md) · [Tests](../../test_composition44.py) · [Archive](../../artifacts/campaign44) · [Next scope](../campaign45_plan.md)

## Checking the archive

Run at repository root with assertions enabled. These checks use the archived results and do not require a sibling checkout.

~~~sh
python -B -m unittest -q test_composition44 test_composition43 test_frontier test_composition42 test_composition34 test_killing_pilot test_geometry_pilot
python -B -m composition.frontier
~~~

The XLIV checks independently replay physical steps, peak exclusion, lifted tensors, the support and word formulas, deletion witnesses and the question-bank lower bounds. They also contract unpaid bits on archived RDIC graphs. The external data are needed for fresh generation only. The frontier checker verifies coverage. The tests use the dependencies in the regeneration recipe.

## Fresh runs

The [runner](../campaign44.py) accepts a panel name and reads its current prerequisites from `--inputs`. By default it uses the checked-in XLIV archive. Earlier inputs come from their original campaigns. A single example is `python -B -m composition.campaign44 boundary`. Output goes to standard output. The optional time file includes hardware-dependent measurements. Use Python 3.14 on Linux with Python development headers, gcc, g++ supporting C++20 and OpenMP, x86 popcount and the GMP development libraries. Some searches took tens of minutes on the generation machine. Some explicitly set their own thread or process counts. Tied solutions and floating-point results can vary across solver builds.

For full regeneration use the [read-only A15 layout](../thirtythree/protocol.md#external-inputs). Set `A15` to the checkout at `360f9a98cb1b62ea9716de5ceb2a6390d524c96a` and `LARCH_DATA` to its data directory. Set `PHYLO_SRC` to a checkout providing the digest-checked [A17 projection](../metasearch_pilot.py) and the topology-family founder routines. The one used here was at `832759ed4f7ea9d7c5e9e90245458afd797061c5`. Set `PHYLO_RESULTS` to the results root with R21, A13, `larch3-A14-B14.nva7PCJK/replay` and `larch3-A17-B17.qrfvZtIE/stems`. The [founders archive](../../artifacts/campaign44/founders.json) records input table digests for `larch3-A18-B18.gDtsiCTc/founder` and `larch3-A25-B25.utnRMJaI/temporal`. Keep A19, A20, A21, A23 and A24 temporal history as in the [founder reader](../fortythree/founders.py). These sources are separate from this repository. All four external panels were run.

Use a new directory. Omitting the indicated external paths explicitly selects archived copies of those panels.

~~~sh
set -e
out=$(mktemp -d)
python -m venv "$out/venv"
py="$out/venv/bin/python"
"$py" -m pip install highspy==1.16.1 numpy==2.5.5 mpmath==1.3.0 sympy==1.14.0 python-sat==1.9.dev27 Cython==3.3.2
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
for p in $("$py" -B - <<'PY'
from composition.campaign44 import PANELS
first = ['compiler']
print(*first, *(p for p in PANELS if p not in first))
PY
)
do
    src=local
    case "$p" in
      display) src=$A15 ;;
      pins) src=$A15
             if [ -z "$PHYLO_RESULTS" ]; then src=; fi ;;
      meta|founders) src=$PHYLO_SRC
             if [ -z "$PHYLO_RESULTS" ]; then src=; fi ;;
    esac
    if [ -z "$src" ]; then
        echo "Using archived $p"
        cp "artifacts/campaign44/$p.json" "$out/"
        continue
    fi
    OGI_PHYLO="$src" "$py" -B -m composition.campaign44 "$p" --inputs "$out" \
        --seconds "$out/$p.time" > "$out/$p.json"
done
echo "$out"
~~~

## Reading the archive

Each file is the output of one invocation. Start with the [register](../campaign44.md) to find the appropriate panel and its generation module in this directory. The cross-panel prerequisites within XLIV are the two consumers of `compiler`, namely `shears` and `smooth`. Several XLIII routines and the earlier generator for steering now accept optional parameters. Defaults preserve the earlier trials. Regeneration is intended from the repository root, with one Python process per panel. External inputs were read only.

* **Compiler.** Each entry is first edit, second edit, two signed changes, then the two capacities. The restricted trial comes before the unrestricted opening sweep. A trial gives opening limit, forbidden mask, floor, graph states, explored search entries and the witness or a compact success flag. A witness is union of missing identifiers, initial missing set and the list of gates with missing sets after execution. Identifier numbers are fixed to the representative chart. The four added gates in `shears` are actual operations. In `smooth` the row order is probe depth, walk examinations, walk, regret or null, nonterminal viable cuts, dead choices, aggregate finite regret and total examinations including the walk.
* **Incidence and signs.** The `wires` rows list side, singleton count, dependent size, independent slots with zero target coefficient, block sizes and factor ranks. Matrix rows have three basis vectors, rank and rejection flag for each of three axes, then multiplicity. For `lift` read the histogram of killed-slice ranks, one minimizing mask and the restored terms. In `triples` the multiplication counts are minimum parity distance, minimizing triples and disjoint minimizers. Walsh trials stop at the first witness, with the matching rank lower bound proved separately.
* **Questions and prices.** For the two deletion runs in `disclosure` the final line contains binary length, candidates visited at that length, marker position or zero and the six-label schedule. The harmonic records contain the predicted maximum and all rejected insertions with the two colour scores. The `jets` prices use neither new bit, the first, the second and both. In `fox` read each exact price, tied purchases, failure on the first purchase and the new point evaluated on all ties. The clocks use reciprocals of 3, 4 and 8 and list subdivision lines, signed segments and failures. The `witness` experiment retains the displayed representative per archived form when applying the fee. Reopening the entire plan pool might change the result.
* **Allocation.** The RDIC capture fixes each key's incoming groups and palette size. The graph check is conditional on those incoming groups, which can depend on earlier choices. The two bank outages in `menus` are revealed only at final service. Union placement takes a copy per stored payload and selected site. The fold lower bound fixes incoming arcs. Recovery assumes the originating site learns which conditional probe was chosen. The `cores` rows list depth, failed replies for each first probe and a minimum set blocking all of them. The `search` allocator reprices the first qualifying triple in lexicographic order at the maximum uniform quota.
* **Routes.** In `paths`, charge the same two services with or without a compulsory return between them. The other model in the total retains one service. In `links` the first four records are reversed routes, with the last record giving both closures. Priority masks denote removals from the archived sorted induced order list. The correction cap is per added edge. In `exchange` a suffix may revisit a vertex after more than two steps. The `knots` reader uses fixed arm labels and changes branch order. The `duplicate` control allows one split immediately before the collision and its inverse at any later gap.
* **Transfer.** In `learning` the incidence and angle tests hold out entire existing groups. The script statistic is in-sample, with a separate first-block restriction. The packing threshold is fit below index 1,000. The steering test uses generator tags on seed 49 with 35 and 39 moves. The execution test uses fresh seeds beginning at 44000 and charges one comparison-cache unit per stream plus each date change. The traversal rows give degree, start, frozen quote, hits, area difference and worst difference against the inactive quote. The only claim here concerns those fixed windows.
* **Trees.** In `pins` retain the last representative on ties instead of the first and cross-check pair separations. The owner substitution is a candidate clade family, with full schedule integration still open. In `founders` the A24 policy chooses its size cutoff before evaluating A25. Each net row reports value, quotes taken by family, gains and joins. The A17 `meta` row order is lazy, shared, indexed and frozen, with validation work separated from total runtime. It uses new six-item tails from existing source boxes. The display cases are generated prefixes. The startup timer includes Cython compilation, loading and the initial panel setup. Repeated builders run in shuffled then reversed order. The wall times and derived break-even estimates in `display.json` are machine-specific and will differ on rerun.
* **Clocks and geometry.** The `boundary` panel records rational determinant margins, finite interval endpoints in trillionths, signed coverage and the original fixed-clock changes. The five exclusive bounds in `rival` are repeated for fixed words, removal of padded rows and truncation at first one. Each cut stores both directional component tests. In `cohorts` the offset weight is the number of active trajectories before arrival, with maximum prefix length eight.
