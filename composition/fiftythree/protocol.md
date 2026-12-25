# Reproducing Campaign LIII

[Results](../campaign53.md) · [Plan](../campaign53_plan.md) · [Forecasts](prospective.md) · [Driver](../campaign53.py) · [Tests](../../test_composition53.py) · [Archive](../../artifacts/campaign53) · [Measured repeats](../../artifacts/campaign53_repeat)

## From the saved certificates

At repository root use a scientific Python environment as specified below. The short checks read saved schedules, algebraic certificates, source tables and measured decisions. They include independent witnesses, comparisons with earlier campaigns and some full small enumerations. Do a fresh run for the large searches.

~~~sh
python -B -m unittest test_frontier test_composition53 test_campaign53_pilot test_collatz_fractal test_collatz_decision
python -B -m composition.frontier
python -B -m composition.fiftythree._compare artifacts/campaign53_repeat --measured
~~~

The [three working figures](../campaign53_figures.html) are offline and use the exact signed six-product list and the 13 tail words with their accepted levels. The data are embedded for local use and the tests compare them with the archived values. The product view checks the full tensor after every choice, the Jones view uses the two height formulas, and the Collatz view computes the guard gap as an integer ratio. In Firefox I checked all 729 choices, the two shifts at the 36 archived bounds through 1,000, the 13 exact guard gaps and both endpoint choices on each tail. I checked layouts at widths of 320, 380, 736 and 1,120 pixels.

There are four additional pre-campaign controls. The reversible degree constructions in [Jones degree](../jones_degree.py) are exercised by the tests and the [degree panel](degree.py).

~~~sh
python -B -m composition.campaign53_pilot | diff -u artifacts/campaign53_jones.json -
python -B -m composition.collatz_fractal | diff -u artifacts/campaign53_fractal.json -
python -B -m composition.collatz_decision | diff -u artifacts/campaign53_decision.json -
python -B -m composition.collatz_portraits | diff -u artifacts/campaign53_portraits.json -
~~~

## Fresh runs

The driver covers 124 panels. The host used Linux, CPython 3.14.10 with development headers, GCC 16.2, C++20 with 128-bit integers, x86 popcount, OpenMP and GMP development libraries. Some experiments use multiprocessing, shared-memory threads or native compilation. The exact stock depth search alone took about 50 minutes on the campaign machine. Use a fresh directory, since some experiments read earlier results from the same run. The [driver](../campaign53.py) exposes a topological execution order. It reads earlier campaign controls from the repository. The optional time file separately records overall duration.

For the two external panels follow the [XLIV layout](../fortyfour/protocol.md#fresh-runs) and [LII conventions](../fiftytwo/protocol.md#fresh-runs). Set `A15` to the topology checkout at `360f9a98cb1b62ea9716de5ceb2a6390d524c96a` for display. Set `PHYLO_SRC` to the topology source for founders, `PHYLO_RESULTS` to the result directory and `LARCH_DATA` to the Larch data directory. The [founder replay](founders.py) checks historical routines against XLVII and records input digests. It needs A18 through A26 as in [XLV](../fortyfive/founders.py), then the native A27 through A31, A33 and A34 tables. The last two use a nested directory. A32 has no comparable prefix table. The other checkouts and unpublished raw trees are external. The commands below announce reuse of the archived panel when paths are unspecified. Such reuse checks the dependent results only.

~~~sh
set -eu
out=$(mktemp -d)
python -m venv "$out/venv"
py="$out/venv/bin/python"
"$py" -m pip install highspy==1.16.1 numpy==2.5.5 mpmath==1.3.0 sympy==1.14.0 python-sat==1.9.dev27 Cython==3.3.2 scipy==1.18.1 z3-solver==5.5.0.0 gmpy2==2.3.2
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=.
export PHYLO_RESULTS LARCH_DATA
for p in $("$py" -B -c 'from composition.campaign53 import ORDER; print(*ORDER)')
do
    src=.
    case "$p" in
      display) src=${A15:-} ;;
      founders)
        src=${PHYLO_SRC:-}
        if [ -z "${PHYLO_RESULTS:-}" ] || [ -z "${LARCH_DATA:-}" ]
        then
            src=
        fi ;;
    esac
    if [ -z "$src" ]
    then
        echo "Reusing saved $p due to absent external inputs"
        cp "artifacts/campaign53/$p.json" "$out/"
        continue
    fi
    OGI_PHYLO="$src" "$py" -B -m composition.campaign53 "$p" \
        --inputs "$out" --seconds "$out/$p.time" > "$out/$p.json"
done
"$py" -B -m composition.fiftythree._compare "$out"
echo "$out"
~~~

The [comparator](_compare.py) compares parsed JSON, including chosen schedules. It verifies the pilot-based exchange decisions on the original measurements before dropping times and their decisions. It checks ordered display experiment sizes, positive setup and run times, and serialized lengths, and the engine checks the reconstructed outputs. It checks RDIC choices, verification times and the number of metasearch orders. Those five panels have separate archived repetitions. The group is `addressesrd, display, exchange, metasearch, rdic`. All other fields must repeat exactly, including floating solver outputs where present. Inspect differences before attributing them to rounding or solver tie handling. The machines were shared. Performance comparisons are conditional on this workload and these measurements.

## What to check in a full replay

* [The original binary hosts](../fortynine/protocol.md#rectangular-experiments) use the [AlphaTensor binary factorizations](https://github.com/google-deepmind/alphatensor/tree/main/algorithms), copyright 2022 DeepMind Technologies Limited, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Lineage](lineage.py) changes basis, combines copies, exchanges and projects terms. [Barriers](barriers.py) rechecks fixed column orders in [_column_orders.json](_column_orders.json), with independent lower bounds. [The initial bounds](../campaign53_boxes.md) and [the sharp rank curve](../campaign53_tradeoff.md) include separate integer product checks. [Tradeoff](tradeoff.py) regenerates the observation costs, two-edge tests, exceptions and local charges by binary elimination and counting. It calls [the pairing checker](_pairing.py) for all 32 costs by label, 340 reconstructions and term-by-term integer lifts, the small binary product lists, an exact signed example and counts through eight pairs. The [classification](../campaign53_pairing.md) supplies the proof for arbitrary numbers and mixtures of corners.
* [The atlas](atlas.py) and [coordination](coordination.py) use the fixed signed ports in the same conventions as the [assessment](../campaign53_jones.md). [Erasures](erasures.py) and [the binary count channels](countcodes.py) have different price conventions. [Tariffs](tariffs.py) gives the physical information price with errors. [The chronological checks](../campaign53_collatz.md) keep every prescribed guard, integer intermediate and direction. Finite escape certificates, undecided boxes and proofs valid for whole parameter families are distinguished in that report.
* The [minimum-start proof](../campaign53_guard.md) uses [5,176 endings](spaced.py) with a direct test of every archived word. [The wire proof](../campaign53_wires.md) uses exact finite exclusions, with algebraic reductions in the text, and retains independent controls. [The boundary proofs](../campaign53_boundaries.md) and [metric argument](../campaign53_metric.md) identify where sign tests and interval enclosures certify a continuum. The LP and discrete support checks in [lottery](lottery.py) are separate. SAT, linear-arithmetic and optimization claims relying on solver termination require those solvers for a full replay. We have not exported proof logs for every infeasibility or search optimum.
* [Topology](topology.py) and [joint trees](jointtrees.py) check supplied compact witnesses [_treefit.json](_treefit.json) and [_treejoint.json](_treejoint.json). [The stock proof](../campaign53_stock.md) uses [_loans.json](_loans.json) for constructions and verifies them in original signs. [Depth](stockdepth.py) builds lower layers independently. [The schedule search](../campaign53_forests.md) separates infeasible roots, legal scheduling and price. Explanations of the proposed merge and physical conventions are in the individual reports.
* Earlier callers retain their defaults. LIII adds observations at [RDIC selection](../fortyfive/rdic.py), [the dispatch optimum](../fortyfive/dispatch.py), [physical releases](../fiftytwo/allocation.py), [policy windows](../fiftytwo/policies.py) and [Walsh prices](../fiftytwo/walsh.py). These hooks let the new tests use the original legality and billing code. The amended [LII return calculation](../campaign52_interactions.md) retains the original total with corrected summands.
