# Reproducing Campaign XLVI

[Report](../campaign46.md) · [Proofs](../campaign46_proofs.md) · [Tests](../../test_composition46.py) · [Archive](../../artifacts/campaign46) · [Next scope](../campaign47_plan.md)

## Checking the archive

Run at repository root with assertions enabled. These commands do not require a separate tree checkout.

~~~sh
python -B -m unittest -q test_composition46 test_composition45 test_composition44 test_composition43 test_frontier test_composition42 test_composition34 test_killing_pilot test_geometry_pilot
python -B -m composition.frontier
~~~

There are 52 recurring identifiers and 50 independently callable panels. Some share a generator or use more than one result. The tests replay the paid schedule and absence sets, recalculate signed counts by Boolean convolution, check the harmonic triples with the older independent coloring routine, verify the geometric certificates, test the exact Fox equality and recompute connectivity at the stated bound. Full enumeration, including the Fox upper sweep and continuous subdivision, uses the generators. To reproduce one panel with its archived inputs use `python -B -m composition.campaign46 fox`.

## Fresh runs

The generation host used CPython 3.14 on Linux with development headers, C++20, GMP development libraries, x86 popcount, OpenMP and unsigned 128-bit integers. Executables are built in temporary directories. The integer fallback for the Fox subdivision works without gmpy2. Use a single process per panel. Two of the longer computations on this machine were exchange at about 24 minutes and harmonics at about 17 minutes. Allow additional time for the other panels. Timings and tied solver witnesses can vary.

Use the read-only paths from the [XLV environment](../fortyfive/protocol.md#environment) for display, pins, meta and founders. This run used topology source `56fc0d5512fd350cb6c3f4f40b6fe4dd24686378` and pinned A15 source `360f9a98cb1b62ea9716de5ceb2a6390d524c96a`. Set PHYLO_SRC, PHYLO_RESULTS, A15 and LARCH_DATA as in [XLIV](../fortyfour/protocol.md#fresh-runs). Keep the A18 dictionary and history through A25, and add the native prefixes from `larch3-A26-B26.aSa3Lwr5/temporal` and `larch3-A27-B27.vrbzyRru/temporal`. The [founders archive](../../artifacts/campaign46/founders.json) includes the source and input digests. All four external panels ran. The recipe below explicitly copies their saved results if the corresponding paths are absent.

~~~sh
set -eu
out=$(mktemp -d)
python -m venv "$out/venv"
py="$out/venv/bin/python"
"$py" -m pip install highspy==1.16.1 numpy==2.5.5 mpmath==1.3.0 sympy==1.14.0 python-sat==1.9.dev27 Cython==3.3.2 gmpy2==2.3.2
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=.
for p in $("$py" -B -c 'from composition.campaign46 import PANELS; print(*PANELS)')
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
        cp "artifacts/campaign46/$p.json" "$out/"
        continue
    fi
    OGI_PHYLO="$src" "$py" -B -m composition.campaign46 "$p" --inputs "$out" \
        --seconds "$out/$p.time" > "$out/$p.json"
done
echo "$out"
~~~

The sorted order puts boxes before signed and compiler before residue. Those are the only dependencies within the new archive. Older inputs are always read from their own campaign directories. The separate timing files are optional and excluded from the archive. The display measurement stores elapsed times in the actual panel.

## Interpreting the records

* In [compiler](compiler.py) the empty edit is an unchanged control. A triple of 999 marks infeasibility at peak 17. Bills contain cut sum, openings and absent masks. In [residue](residue.py) each row gives the index, full size and three floors, the strongest three unmarked then three marked bounds and four cumulative group counts. Fourth-edit indices follow the 1,952 third edits in program order. In [eml](eml.py) the mark order is plain, parity, residues modulo 3, 4, 5 and 8, full sum, set of final reads and live identifiers. The common order locates releases without a peak constraint.
* In [split](split.py) each row after seed size gives first and second exchange counts, recompressions, distinct states first seen here, escapes, residual enumerations and wins. State deduplication is shared across seeds. In [signed](signed.py) the support table gives basis count, sign count and a least witness for sum of independent within-leg median distances plus absolute repair. This delivery price omits arithmetic setup. In [Walsh](walsh.py) a numeric endpoint gives the strict winning interval from zero up to that endpoint.
* In [geometry](geometry.py) each positive certificate is indexed by side from one. Exclusion logs report bins per boundary piece, largest reach minus one turn, and surviving starts. In [Fox](fox.py) the last entry contains the proof for the first purchase and residual checks for the other five after sharing. The three upper checks give one-based discovery point, input pool count, strictly excluded count, largest excluded ratio and number equal to the optimum there. Rational strings retain the full precision.
* In [harmonics](harmonics.py) layer zero is the root. Higher layers count tested sets, minimal failures and a sample of at most four failure masks. For [exchange](exchange.py) length is the number of common edges. The fourth and fifth fields give the cheapest witness and the total-fee versus combined-length frontier. Prefix expansion has a 500,000 candidate cutoff that was never reached. The third tariff stops deliberately at four common edges. The [path](paths.py) sentinel is at least a billion. In [dispatch](dispatch.py) the deletion-minimal conflict consists of frozen signed redirects with the first installed split still enforced.
* In [menus](menus.py) the replica calculation fixes one destination with a separate copy per site and tolerates a single failed site. It charges the selected services and omits installation fees. Movement chooses minimum sources then unit travel per table, with a deterministic tie rule. The two simultaneous traversals are a load on that route. No claim is made about balancing across other ties. The symbol-erasure code assumes an action is recovered from the routed identifier alone. In [witness](witness.py) both clean replacements must individually work and have disjoint masks and different induced partitions. Intermediate caps without such a pair are recorded.
* In [incidence](incidence.py) each observed fee pair buys a single action pair fixed across the group. Each cost vector counts calls, fixed action, old and per-call adaptive bills. The separate [learning](learning.py) quote summary credits only calls whose stored winning action matches the group selection. It is an exploratory statistic with fallback access. The fitted normal lower estimate is a selection heuristic. Sector decisions leave a full root out and pay for every sector observed.
* [Steering](steering.py) charges one count read per group. Large groups read either both operands per gate or the provided peak entries, with the separate maintenance record giving actual one-cut updates. Each accepted adjacent swap affects only the intermediate cut. The operand tally omits copying and bookkeeping. [Founders](founders.py) stores a unit-price prospective-count control, full admission and a two-depth rule. The depth estimate is checked against measured joins on these inputs. The depth-read price assumes the depths are supplied. [Meta](meta.py) compares validated answers in all three modes. Its setup field is only the number of error sets through size three, a lower accounting allowance before building any slice bases.
* In [rival](rival.py) each graph edge retains its first exclusive bound. Both fixed and truncated words charge one plus each valuation. In [bounds](bounds.py) endpoint vectors are the operator output before flooring. [Cohort](collatz.py) totals are weighted by the recorded encounter counts. No single family is used both to learn a price and to claim new cohort coverage.
