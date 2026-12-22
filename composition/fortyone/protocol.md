# Reproducing Campaign XLI

[Report](../campaign41.md) · [Deductions](../campaign41_proofs.md) · [Tests](../../test_composition41.py) · [Archive](../../artifacts/campaign41) · [Next scope](../campaign42_plan.md)

## Checking the archive

Run at repository root with assertions enabled. These checks use the archived results and do not require a sibling checkout.

~~~sh
python -B -m unittest -q test_composition41 test_frontier test_composition40 test_killing_pilot test_geometry_pilot
python -B -m composition.frontier
~~~

The suite checks all archived files and their serialization, replays the arithmetic schedules and the common reader, verifies the dual, checks the named trees, both extrema of the disclosure histogram, every distinct positive nine-input graph, tariff polygons and all reported budget witnesses. The frontier checker tests register coverage only. Full lower searches, the external tree reconstruction and timing require regeneration.

## Fresh runs

The [runner](../campaign41.py) accepts a panel name and reads its current prerequisites from `--inputs`. By default it uses the checked-in XLI archive. Earlier inputs come from their original campaigns. A single example is `python -B -m composition.campaign41 diameter`. Output goes to standard output. The optional time file includes hardware-dependent measurements. Use Python 3.14 on Linux with g++ supporting C++20 and OpenMP, x86 popcount and the GMP development libraries. Several panels take tens of minutes or over an hour. Some explicitly set their own thread or process counts. Tied solutions and floating-point results can vary across solver builds.

For full regeneration use the [read-only A15 layout](../thirtythree/protocol.md#external-inputs). Set `A15` to the checkout at `360f9a98cb1b62ea9716de5ceb2a6390d524c96a` and `LARCH_DATA` to its data directory. Set `PHYLO_SRC` to a checkout providing the digest-checked [A17 projection](../metasearch_pilot.py) and the A21 topology-family tests. The one used here was at `640b33460a94ab2bf9c3d7826653d01363885702`. Set `PHYLO_RESULTS` to the results root with R21, A13, `larch3-A14-B14.nva7PCJK/replay` and `larch3-A17-B17.qrfvZtIE/stems`. The [founders archive](../../artifacts/campaign41/founders.json) records table digests for `larch3-A18-B18.gDtsiCTc/founder` and `larch3-A21-B21.zMYXFzug/temporal`. These sources are separate from this repository. All external panels were run.

Use a new directory. Omitting the indicated external paths explicitly selects archived copies of those panels.

~~~sh
set -e
out=$(mktemp -d)
python -m venv "$out/venv"
py="$out/venv/bin/python"
"$py" -m pip install highspy==1.16.1 numpy==2.5.5 mpmath==1.4.1 python-sat==1.9.dev27
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
for p in $("$py" -B - <<'PY'
from composition.campaign41 import PANELS
first = ['nine', 'lower', 'forced', 'replay', 'eleventh',
         'windows', 'policies', 'readers', 'certificate', 'reader_bound',
         'sites', 'joins', 'joint', 'walsh', 'signs', 'delay', 'local']
print(*first, *(p for p in PANELS if p not in first))
PY
)
do
    src=local
    case "$p" in
      display) src=$A15 ;;
      joins|joint) src=$A15
             if [ -z "$PHYLO_RESULTS" ]; then src=; fi ;;
      meta|founders) src=$PHYLO_SRC
             if [ -z "$PHYLO_RESULTS" ]; then src=; fi ;;
    esac
    if [ -z "$src" ]; then
        echo "Using archived $p"
        cp "artifacts/campaign41/$p.json" "$out/"
        continue
    fi
    OGI_PHYLO="$src" "$py" -B -m composition.campaign41 "$p" --inputs "$out" \
        --seconds "$out/$p.time" > "$out/$p.json"
done
echo "$out"
~~~



## Reading the evidence

Start with the [geometric derivation](../campaign41_geometry.md) and [certificates](../campaign41_proofs.md). Panel names in the register match the runner, even when several panels serve a single question. Integer masks use the original indices. Rational prices are stored as strings or as integers with the common scale specified below.

* **Disclosure.** In `harmonics` a winner has the linear mask, the two ordered product masks, the mask of removable singletons and an index into `graphs`. The latter is a pair of edge masks in `edges` order. `index` gives product sets, sets surviving the first consistency check and search nodes. `bands` uses the same elimination without cardinality bounds, with exact graph tests only in the two tails. A tail record gives width, number passing full clique checks, winning graph count and winning formulas. `extend` uses a set of triples and hashes their sorted Python tuple representation for compact comparison. The hashes play no role in the elimination.
* **Geometry.** `response` checks rational identities. In `diameter` the first two hit entries give the Pascal site, two odd numerators and a common denominator in coordinates scaled by the square root of 20. The limit rows bound the midpoint error by the sum of absolute coordinate errors divided by one minus an upper bound on squared radius. This follows by bounding the Klein length element on the straight segment. `links` records lower and upper path sums in units of $10^{-24}$ for a three-axis embedding and a separate two-axis projection in `quads`. Purchase trials in `copies` use lower rounded tariffs. Route identities refer to the selected paths with deterministic tie breaking. Four-site increments use the explicit planar perimeter model.
* **Arithmetic.** Each `compiler` row has four schedules in capacity and extra-opening order (14,0), (15,0), (14,1), (15,1). The fields are search counters and an ideal bound, exact duration, initial off-file mask, and operation plus post-cut mask. `guide` uses the first graph, with floating scores rounded for selection. It has a separate exact continuation calculation. `eleventh` reads the fresh `nine`, `lower`, `forced` and `replay` records and retains the inherited sample accounting.
* **Tables.** `rdic` compares two colourings each for one trace and a pool. In `union` the host permutation defines the count of redirected exterior packets for each local menu. Internal directed edges follow the stored core order. `fold` uses two initializers followed by a single table. In `recovery` the reduced experiments rerun the search with only one replacement symbol, first without and then with a clean probe. The sentinel 999 means no feasible plan within the original depth range. The probe is conditional on a flagged return failure.
* **Tariffs.** `clocks` compares a shared budget with the best unrestricted axis at fixed gains. `fox` tries the earlier worst direction on the same bank family, including failures of zero, one or two new instruments. A separating direction can rule out a price but cannot certify a floor. In `witness` each plane stores the intercept including the fee, two marginal coefficients, the cap and the plan. Polygons include boundaries. Dominated ties may be omitted. In `sites` the rows list design pairs, interpretation, number of joint totals and the two axes. The fourth value at a sample point is excess over the two independent minima. Candidate comparison walls include 0 and 1 as reference prices. The mesh need not include all changes of the minimizing assignment.
* **Tree replay.** `joint` uses the 83 main probes and every listed follow-up, and reports child order, two full named resolutions under each rule, per-child differences, replies and queries in the symmetric difference. The upper resolution is fixed. The fractional reader certificate is independently recomputed from integer inequalities. `joins` counts labelled completions with the indicated child state pinned. The external source trees and results remain read-only.
* **Navigation and timing.** `packing` stores both branches as population, original work, shortened continuation or null, and states inspected. Its last two fields give the terminal gate bill before and after charging one test at the original horizon. `policies` records actual changes separately from threshold activations. `meta` compares the sum of validation coordinates, index reads and sampled coordinates. Chart work is reported separately. Use `--seconds` for `display`. In this run the cold control and thresholds 8, 12 and 14 each had two full builds on each of eight inputs. CPU totals were 17.680, 60.572, 35.965 and 18.987 seconds. The materialized suffix microbenchmark had 4,304 records per arm with 32 repeats in each. Randomized mirrored order reduces order bias. These measurements do not establish portable timing ratios.
* **Finite dynamics.** `delay` uses the earlier upward-rounded integer recurrence with scale $10^{15}$. `local` independently evaluates all four lifts in Python, both on the new certificate and on the earlier weights at the tighter rate. A violated coordinate must be changed in any repair restricted to increasing weights by monotonicity of the operator. This does not exclude repairs involving decreases. `rival` retains the asymmetric residue cutoffs and isolated clock bins with literal witnesses.
