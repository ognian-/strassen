# Reproducing Campaign LII

[Report](../campaign52.md) · [Scope](../campaign52_plan.md) · [Driver](../campaign52.py) · [Tests](../../test_composition52.py) · [Archive](../../artifacts/campaign52) · [Repeated measurements](../../artifacts/campaign52_repeat) · [Next scope](../campaign53_plan.md)

## Checking the archive

Run at repository root with assertions enabled and earlier campaign archives in place. The regression tests use the scientific packages below and the saved measurements. They do not need the external topology checkouts. The campaign register maps 52 research lines onto 52 executable panels. Several calculations serve more than one line. The [frontier check](../frontier.py) verifies both inheritance and the [required closing disclosure](../AGENTS.md#permanent-end-of-campaign-disclosure). Substantive completeness is a separate manual review.

~~~sh
python -B -m unittest -q test_composition52
python -B -m unittest -q test_composition52 test_composition51 test_composition50 test_composition49 test_composition48 test_composition47 test_compositionR test_composition46 test_composition45 test_frontier test_retention_pilot test_rival_pilot test_collatz_pilot
python -B -m unittest -q test_composition43 test_composition44
python -B -m composition.frontier
out=$(mktemp -d)
python -B -m composition.campaign52 robust > "$out/robust.json"
cmp "$out/robust.json" artifacts/campaign52/robust.json
python -B -m composition.campaign43 stock > "$out/stock43.json"
cmp "$out/stock43.json" artifacts/campaign43/stock.json
python -B -m composition.campaign51 split > "$out/split51.json"
cmp "$out/split51.json" artifacts/campaign51/split.json
~~~

All 52 panels were rerun. The 47 deterministic outputs matched byte for byte. The five timed outputs passed the [comparison](_compare.py) on all retained fields. [Repeated records](../../artifacts/campaign52_repeat) preserve the duration changes as well. The original XLIII stock and LI split generators also reproduced their archived data byte for byte with their default arguments.

All 187 checks in the main regression run and all 23 additional XLIII and XLIV checks passed. The 38 LII tests include unsplit 80-product calculations, explicit label swaps, graph width lower checks, exact minors and residuals, dual prices, comparisons with fixed information sets, and arithmetic checks on the measured decisions. They also check that the report and the next plan link to every experiment. They do not repeat every solver search. For example, rerun [chiral](chiral.py) and [regions](regions.py) for the full rational infeasibility tests. We did not export independent SAT or linear-arithmetic proof logs. The price certificates in [calendar](calendar.py) use integer arithmetic after a numerical search. The [lottery](policies.py) uses a floating-point linear program and discrete support checks.

## Fresh runs

The host used Linux, CPython 3.14.10 with development headers, GCC 16.2, C++20 with 128-bit integers, OpenMP, x86 popcount and GMP development libraries. Use a clean output directory. Some panels launch subprocesses and some require tens of minutes. Printouts contain the experiment. The optional time file is separate. Only [separation](separation.py) consumes another LII file, the unobserved grouping lists in [secants](secants.py). The default input directory is the saved archive. The loop writes in dependency order, feeding freshly generated candidates to the second pass.

The two external runs follow the [XLIV layout](../fortyfour/protocol.md#fresh-runs). Set `A15` to the topology checkout at `360f9a98cb1b62ea9716de5ceb2a6390d524c96a` for display. Set `PHYLO_SRC` to the topology source for founders. The run used revisions `fc4de6cd8c1ce8978a35f2630e226ff9dc1a5540` and `426619868a08eba248f0254ef2b0f85ec879108b` with identical hashes for the three checked routines. Set `PHYLO_RESULTS` and `LARCH_DATA` to the read-only result and Larch data directories. The founder reader uses the historical A18 through A26 tables specified in [XLV](../fortyfive/founders.py) plus the recorded temporal tables under A27, A28 and A29 in [the new replay](founders.py). [Input digests](../../artifacts/campaign52/founders.json) are under `pins`. No external checkout or unpublished raw tree set is included in this repository. The recipe explicitly reports reuse of either external panel if its paths are absent.

~~~sh
set -eu
out=$(mktemp -d)
python -m venv "$out/venv"
py="$out/venv/bin/python"
"$py" -m pip install highspy==1.16.1 numpy==2.5.5 mpmath==1.3.0 sympy==1.14.0 python-sat==1.9.dev27 Cython==3.3.2 scipy==1.18.1 z3-solver==5.5.0.0 gmpy2==2.3.2
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=.
export PHYLO_RESULTS LARCH_DATA
for p in $("$py" -c 'from composition.campaign52 import PANELS; print("secants",*(p for p in PANELS if p!="secants"))')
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
        cp "artifacts/campaign52/$p.json" "$out/"
        continue
    fi
    OGI_PHYLO="$src" "$py" -B -m composition.campaign52 "$p" \
        --inputs "$out" --seconds "$out/$p.time" > "$out/$p.json"
done
"$py" -B -m composition.fiftytwo._compare "$out"
echo "$out"
~~~

The [comparator](_compare.py) checks the exchange forecast against the underlying timings before omitting both. It checks display order and horizon after verifying monotonically growing cumulative times. It drops duration fields for RDIC, Pascal and metasearch. Other records are compared as parsed JSON, including solver-selected witnesses. An equally good tied solution or a change in numerical precision may alter an archive on another build. Inspect such changes before accepting a new record.

## Reading the evidence

- **Products.** [Seams](seams.py), [path](path.py) and [robust](robust.py) use the second stack in [L's coupling archive](../../artifacts/campaign50/coupling.json), from [XLIX's binary hosts](../fortynine/protocol.md#rectangular-experiments). The [AlphaTensor binary factorizations](https://github.com/google-deepmind/alphatensor/tree/main/algorithms) are copyright 2022 DeepMind Technologies Limited, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The programs change basis, combine copies and exchange terms over the two-element field. The first path and the graph construction have separate prices. The order of costs is inner first, column first, deferred. For the graph records an edge has two endpoints and a colour. The displayed peak for a chosen order is an upper bound. The graph lower bound applies to all orders. In the torus records only the observed width of a specific order is reported. The [generator](_torus.py) includes the extension to nonsquare sizes. The [proof](../campaign52_proofs.md#explicit-graphs-from-four-shears) supplies a Fourier estimate and identifies the external spectral input for the stronger constant. [Split](split.py) uses a new optional callback on [LI's list generator](../fiftyone/split.py), leaving its earlier return value unchanged.
- **Rational restriction.** Run [planes](planes.py) for observed repeated signs and cancelling pairs. The [kernel elimination](secants.py) records the check length, observed flag, decision counts, number of remaining linear bases, examples and pending groupings. Check 444 denotes two parity equations on five positions. [Separation](separation.py) gives both the surviving normalized conic and the outside minors for all sign choices. [Dualcheck](dualcheck.py) enumerates complete partitions independently in column coordinates. Its two count dictionaries measure symmetry classes and physical partitions. The finite elimination and the deduction using the remaining ten slots are both needed.
- **Trajectories.** In [histories](histories.py), the prefix test stores a maximizing offset and positions of earlier odd departures. The original strict guard of 54 is retained for comparison. [Guard](guard.py) gives the sharp bound 70, a table of 67 base cases and positive integer pairs. Tests outside the new bound are counted separately. In [allocation](allocation.py) the quotas are cumulative. A physical start is used once across all layers, endpoints and dates. The affine control has a different release rule. [Rival](rival.py) counts the address pair outside the twenty-bit code. [Marked](marked.py) uses distinct cyclic rotations and records the induced action on puncture names separately from the coefficient.
- **Boundary experiments.** In [clocks](clocks.py) positions follow the filtered source order. The integer arrays and rational brackets determine the algebraic numbers. In [geometry](geometry.py) the enclosing triangles, impossibility certificates and wheel bounds are separate. [Fox](fox.py) uses the row numbering of the earlier pool and [banks](banks.py) uses normals from LI. [Regions](regions.py) rescales the archived table from its original denominator. The rational segments in [chiral](chiral.py) are open on the left.
- **Information and witnesses.** [Digits](digits.py) counts deletion histories with multiplicity. [Protocols](protocols.py) counts the clean script and every one-error script, including a planned later error when an earlier stop has already occurred. The totals depend on the date cap. [Fold](fold.py) independently verifies the two-origin conflicts after the solver search. The [witness](witness.py) optimum counts installed sites in a model allowing overlapping count channels. The [marks](marks.py) archive distinguishes arbitrary choices from physically retainable bits. [Transfer](transfer.py) tests role cuts, activation costs and the two Work2 coordinate conventions.
- **Stock and corrections.** [The inherited XLIII generator](../fortythree/stock.py) retains its raw default. With `normalize=True` it canonicalizes the complement before the inverse is proposed. [Stock](stock.py) compares both populations. Its first two fields are the raw control. The last field records consistent signs. In `terms` the four indices are number of joins, number of changed reversals, a changed third reversal and use of the overflow slot. The next fields count histories and original words reached. [The physical verifier](_canonical.py) records distinct orders by peak. In `values` signed integers denote signed basis entries at one-based indices. The other indices are zero-based. [Stock history](stock_history.py) calls the earlier search procedures, collects proposals and applies height and witness checks independently. The stored interval keys are lag, outside peak and inside peak. Each order in the compact examples contains a list of input and output index sets.
- **Repeated measurements.** The five measured panels have [second records](../../artifacts/campaign52_repeat). Exchange uses nanoseconds and compares both passes on the same path IDs. Pilot time is counted once per implementation. Display includes compilation, one loader per process and a serialization round trip per build. [Slopes](slopes.py) separately times packing, reconstruction and cache simulation. [RDIC](rdic.py) separates snapshot scoring and cold verification. In [meta](meta.py) the direct time includes packing keys while cache trials receive packed keys. Compare charged payloads and hits before interpreting seconds. The host was shared and several experiments ran concurrently. These records establish reproducibility of the decisions and workload counts, with forecasts and speed comparisons conditional on the timings.
