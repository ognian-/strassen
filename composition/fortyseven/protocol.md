# Reproducing Campaign XLVII

[Report](../campaign47.md) · [Proofs](../campaign47_proofs.md) · [Tests](../../test_composition47.py) · [Archive](../../artifacts/campaign47) · [Next scope](../campaign48_plan.md)

## Checking the archive

Run at repository root with assertions enabled. These commands do not require a separate tree checkout.

~~~sh
python -B -m unittest -q test_composition47 test_composition46 test_composition45 test_composition44 test_composition43 test_frontier test_composition42 test_composition34 test_killing_pilot test_geometry_pilot
python -B -m composition.frontier
~~~

The archive covers all 52 recurring identifiers with 53 callable panels. Some lines share a generator and others use a second independent replay. The checks include full integer side intervals, the simultaneous wire scan, signs on every shared support, the free-face traces, exact edge transports, physical cut schedules and the first-arrival witnesses. The regression suite checks the stored Fox result. Run the Fox panel to regenerate its full cover and the compiler panel for the unsatisfiable opening bounds.

## Fresh runs

The generation host used CPython 3.14 on Linux with development headers, C++20, GMP development libraries, x86 popcount, OpenMP and unsigned 128-bit integers. Executables are built in temporary directories. The integer fallback for the Fox subdivision works without gmpy2. Use a single process per panel. Two of the longer computations on this machine were the search sweep at about 14 minutes and the union, domain and context panel at about 6 minutes. Allow additional time for the other panels. Timings and tied solver witnesses can vary.

Use the read-only paths from the [XLV environment](../fortyfive/protocol.md#environment) for display, pins, meta and founders. This run used topology source `56fc0d5512fd350cb6c3f4f40b6fe4dd24686378` and pinned A15 source `360f9a98cb1b62ea9716de5ceb2a6390d524c96a`. Set PHYLO_SRC, PHYLO_RESULTS, A15 and LARCH_DATA as in [XLIV](../fortyfour/protocol.md#fresh-runs). Keep the A18 dictionary and history through A25, and add the native prefixes from `larch3-A26-B26.aSa3Lwr5/temporal` and `larch3-A27-B27.vrbzyRru/temporal`. The [founders archive](../../artifacts/campaign47/founders.json) includes the source and input digests. All four external panels ran. The recipe below explicitly copies their saved results if the corresponding paths are absent.

~~~sh
set -eu
out=$(mktemp -d)
python -m venv "$out/venv"
py="$out/venv/bin/python"
"$py" -m pip install highspy==1.16.1 numpy==2.5.5 mpmath==1.3.0 sympy==1.14.0 python-sat==1.9.dev27 Cython==3.3.2 gmpy2==2.3.2
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=.
for p in $("$py" -B -c 'from composition.campaign47 import PANELS
first=("morse","rdic","curvature","search","eml","signed")
print(*first, *sorted(set(PANELS)-set(first)))')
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
        cp "artifacts/campaign47/$p.json" "$out/"
        continue
    fi
    OGI_PHYLO="$src" "$py" -B -m composition.campaign47 "$p" --inputs "$out" \
        --seconds "$out/$p.time" > "$out/$p.json"
done
echo "$out"
~~~

The ordered prefix builds the prerequisites. Both the curvature and disk panels require RDIC. Curvature also uses the Morse complex. Bridge reads curvature and Morse. Stores reads search. Route reads signed. Trace reads EML. All earlier-campaign files resolve relative to the repository. No run writes into a sibling checkout. Values and certificates are in the numbered archive. Temporary compiler output and generation timing files stay outside version control. The display measurement itself is archived.

## Reading the results

* **Geometric observations.** [RDIC](rdic.py) rows give the address, both reversed components, common channel-bits, three repriced states and mixed difference. The first 100 overlapping pairs end at an address boundary. Each prediction is the local mixed adjustment, predicted global total and observed total. The [Morse](morse.py) labels refer to a single colour representative. Collapse traces are unrestricted, outgoing-labelled and split-labelled in that order. The [edge trials](curvature.py) use numeric order, then shortest Forman, shortest transport, longest Forman and longest transport. [Bridge](bridge.py) gives degree ascending and descending, distance from quadratic minimizers ascending and descending, then fewest incident squares. The second member of each pair counts tied choices. [Disk](disk.py) gives additive, shared-bit, neighbour mean, flat before and after, and imputed before and after. Only the diagnostic stars use all four observed costs.
* **Compiler.** Empty edit denotes the unchanged control. Each opening witness contains both absent-mask sequences. The [EML](eml.py) variants use parity, modulo four, then parity with the pending gate-21 flag. Every row reports exact costs, then bounds with the plain and augmented words, then group counts for each of the two orders. Missing edit indices have an empty terminal frontier. In [trace](trace.py) the first two controls use parity, then the next two use modulo four. A join gives actual and borrowed residual masks, next gate, both live lists, availability of the next gate, and both true remaining bills. The gate-21 variant is a retrospective repair of the first control. The [smooth](smooth.py) model charges one feature check per first successor, in addition to the viability search. On a failed walk charge the whole graph arc count as fallback. The archived full graph remains the oracle.
* **Placement.** The two-domain fee is paid on top of the original commitment price. In [menus](menus.py) the peak precedes total edge count in the ordering, separately at each stock. The context result assumes the threshold is computed on the observed symbol before it disappears. The routing rule must be constant within each side of the threshold. In [stores](stores.py) the three sites of the first loose feasible triple are fixed. Every fourth site and balanced extra-capacity pair is tested. The radius-four result certifies feasibility by Hall inequalities only. In [dispatch](dispatch.py) the two sealed prefixes come from the same earlier installation. Reversing their installation order leaves the final constraints unchanged.
* **Circuits.** The [split search](split.py) tries additions of Hamming weight one or two to the middle leg and the first compatible last-leg split that hits all three masks. Direct merges require two equal legs. The [displacement](displacement.py) envelope combines the archived XLVI finalists, the unchanged schedule and the two-insertion probes. It is exact over that list. Each [fold](fold.py) branch uses two distinct arcs, one from each concrete conflict. Mandatory reachability is recomputed with both arcs removed. A missing destination or a fixed conflicting output closes the branch. A feasible destination pair would be replayed to suffix closure. The switch fee in [phase](phase.py) is an integer multiple of the inherited scale.
* **Physical prices.** In [witness](witness.py) bits numbered 0 and 1 belong to one failure domain, 2 and 3 to the next, and so on. The first feasible branch cap takes precedence over maximum width and total installation. In [exchange](exchange.py) the fee range is extracted from the older complete sweep. The new fifth-edge enumeration reports each case, prefix count, reverse states, states with a second successor and pool entries. Counts are cumulative across cases. In [rotations](rotations.py) the lowest named demanded tag expires at the intermediate wrap, its underlying resident record remains and the next wrap starts the complete clock again.
* **Statistical controls.** [Learning](learning.py) holds out entire generator ranges and roots. The nominal mean-minus-1.96-standard-error statistic is a selection heuristic. [Incidence](incidence.py) uses the odd offset of the every-eighth perturbed stream for generator 9. Each of its 80 blocks contains sixteen tariffs. [Policies](policies.py) starts at date six with a positive initial indicator. Positive preceding gain permits the learned date, negative gain chooses fifteen and zero retains the installed date. Price one observation per stream and the stated switching fee. The gain uses the paired fixed bill after processing. An implementation without that counterfactual would need a separate measurement. The rotation comparator maximizes total area across all offsets within each window. [Versions](versions.py) uses the realized feasible date menu as a retrospective guard with the second-block delay.
* **Trees and repeated work.** [Pins](pins.py) uses clade containment to test a rooted triplet. All trees outside the relevant leaf set use the same containment predicate. Menu counts aggregate nonscheduled clades unique to the chosen owner. For the second substitution we hold one representative first menu fixed. The [A27](founders.py) result orders starts by the inherited lineage order, fits on the first half and evaluates the rest. The A18 dictionary is unchanged. No later cohort was available. [Meta](meta.py) charges one space construction and fifteen nonzero element tests per support, one certificate lookup per batch and one saved trial per rejected support. The exact reuse threshold is conditional on these unit prices and a repeated identical support set. Online search work is tabulated separately.
