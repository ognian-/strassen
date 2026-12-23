# Reproducing Campaign XLV

[Results](../campaign45.md) · [Deductions](../campaign45_proofs.md) · [Initial experiments](pilots/reproduce.md) · [Tests](../../test_composition45.py) · [Archive](../../artifacts/campaign45) · [Next scope](../campaign46_plan.md)

## Checking the archive

Run at repository root with assertions enabled in the environment below. No sibling checkout is needed for these checks.

~~~sh
python -B -m unittest -q test_composition45 test_composition44 test_composition43 test_frontier test_composition42 test_composition34 test_killing_pilot test_geometry_pilot
python -B -m composition.frontier
~~~

There are 52 recurring identifiers, 52 independently callable panels and 12 pilot records. The mapping is many-to-many. Follow the links in the register to identify inputs and results. An individual panel runs with `python -B -m composition.campaign45 flags`. By default this reads prerequisites from the archive. The optional time file includes hardware-dependent measurements. The tests replay the common physical schedule including every operand and absence, check the Walsh examples, test starting dual evaluations, check the marked match counts and verify arithmetic progressions against an independent iteration. Full verification of the large closures and the two-test impossibility uses the generation commands below.

## Environment

The generation host used CPython 3.14 on Linux with development headers, C++20, OpenMP, GMP development libraries, x86 popcount and compiler support for unsigned 128-bit integers. Run sequentially with space for the large family in memory and about 200 MB of temporary state exports. Fast paths compile into temporary directories. Different solvers and builds can choose different tied witnesses. Only the display timing experiment depends on observed elapsed times for its conclusions.

Use the [XLIV layout](../fortyfour/protocol.md#fresh-runs) for the read-only external inputs. Set A15 to the pinned A15 source, LARCH_DATA to its data directory, PHYLO_SRC to the topology-family source and PHYLO_RESULTS to the results directory. This run used source revision `56fc0d5512fd350cb6c3f4f40b6fe4dd24686378` for the current topology routines and the earlier A15 revision `360f9a98cb1b62ea9716de5ceb2a6390d524c96a` for the pinned reader. The [founder digests](../../artifacts/campaign45/founders.json) include the A18 dictionary, history through A25 and native prefix tables for `larch3-A26-B26.aSa3Lwr5/temporal`. All four external panels were executed. If these separate inputs are unavailable, the recipe explicitly reuses their archived records.

~~~sh
set -eu
out=$(mktemp -d)
python -m venv "$out/venv"
py="$out/venv/bin/python"
"$py" -m pip install highspy==1.16.1 numpy==2.5.5 mpmath==1.3.0 sympy==1.14.0 python-sat==1.9.dev27 Cython==3.3.2
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=.
export PILOT_DATA="$out"
for p in verify origin crossings panel fresh replay shared contractions closure orbits large short
do
    name=$p
    if [ "$p" = verify ]; then name=check; fi
    "$py" -B "composition/fortyfive/pilots/$p.py" > "$out/$name.json"
done
for p in $("$py" -B - <<'PY'
from composition.campaign45 import PANELS
first = ['third', 'quotes']
print(*first, *(p for p in PANELS if p not in first))
PY
)
do
    src=local
    case "$p" in
      display) src=${A15:-}
               if [ -z "${LARCH_DATA:-}" ]; then src=; fi ;;
      pins) src=${A15:-}
            if [ -z "${PHYLO_RESULTS:-}" ]; then src=; fi ;;
      meta|founders) src=${PHYLO_SRC:-}
            if [ -z "${PHYLO_RESULTS:-}" ]; then src=; fi ;;
    esac
    if [ -z "$src" ]; then
        echo "Using archived $p"
        cp "artifacts/campaign45/$p.json" "$out/"
        continue
    fi
    OGI_PHYLO="$src" "$py" -B -m composition.campaign45 "$p" --inputs "$out" \
        --seconds "$out/$p.time" > "$out/$p.json"
done
echo "$out"
~~~

## Reading the evidence

* The [pilot guide](pilots/reproduce.md) maps the 12 initial records and gives source versions. The paper comparison is preserved as the pre-campaign assessment. The full third-edit search and tests of the new move extend those controls.
* In [third](third.py) each program stores peak-legal state and arc counts, then eight rows of state count, two separate floors and the joint floor. The rows use a histogram, natural order, three fixed renamings, two marked renamings and the full graph. An empty table means peak 17 is impossible. In [flags](flags.py) codes 19–66 denote individual pending gates. Code 67 tests 21 and 33 jointly. Code 68 adds gates 51–66 to that pair. Codes 69–134 test whether value 1–66 respectively is live. Saved entries index the original list of misses from zero. The current-run dependencies are fresh before third, third before flags and smooth, large before duals and quotes before learning.
* In [duals](duals.py) each row gives walk, axis, generator count including a possible zero padding value, lower bound, forced-generator count, masks, residual counts, search visits and solver log. The second solver checks the only two-mask rejection without the symmetry restriction. The three-mask upper bound uses the whole family, independently of the generated clause subset.
* In [incidences](incidences.py) each relation list precedes multiplicity and one record per tested ratio. Each record compares paired and circuit line classes. Entries contain the largest edge count before matching and a maximum matching. The two maxima may use different line classes.
* In [rival](rival.py) the last two components of a representative are the positive steps in the two input coordinates. The edge list is reduced to first representatives by the left and right residues and exact left clock. The full residue enumeration is recomputed before comparison to the direct scan.
* In [paths](paths.py) costs at least a billion denote infeasibility. In [clocks](clocks.py) the last row with zero in column one uses the free-coordinate strip. The other rows give the denominator of the relative charge. In [variations](variations.py) price −1 is exhaustion. In [Fox](fox.py) the direction vector in a failed continuous certificate is homogeneous. Each price used in the upper envelope comes from an exact point evaluation.
* The workload studies count different resources. The comparison scripts use charged block lengths, the steering test assumes the initial cut statistic is available, and the founder test treats a join-count quote as observable before admission. Rejected actions do not pay an additional quote in that model. A unit probe on each rejected family would erase the five-unit gain at rate eight. In the display panel arrival order and service times are recorded alongside the compilation and load times.
