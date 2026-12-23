# Reproducing Campaign XLIII

[Report](../campaign43.md) · [Deductions](../campaign43_proofs.md) · [Tests](../../test_composition43.py) · [Archive](../../artifacts/campaign43) · [Next scope](../campaign44_plan.md)

## Checking the archive

Run at repository root with assertions enabled. These checks use the archived results and do not require a sibling checkout.

~~~sh
python -B -m unittest -q test_composition43 test_frontier test_composition42 test_composition34 test_killing_pilot test_geometry_pilot
python -B -m composition.frontier
~~~

The XLIII suite checks serialization, the interval endpoints and width counts, linear obstructions, archive replays, physical schedules and bans, named question sets, price cells and the tensor of each shortened projection. Install python-sat for the optional ban lower-bound check. The XLII regressions include the paired families. The frontier checker verifies coverage only.

## Fresh runs

The [runner](../campaign43.py) accepts a panel name and reads its current prerequisites from `--inputs`. By default it uses the checked-in XLIII archive. Earlier inputs come from their original campaigns. A single example is `python -B -m composition.campaign43 diameter`. Output goes to standard output. The optional time file includes hardware-dependent measurements. Use Python 3.14 on Linux with Python development headers, gcc, g++ supporting C++20 and OpenMP, x86 popcount and the GMP development libraries. Some searches took tens of minutes on the generation machine. Some explicitly set their own thread or process counts. Tied solutions and floating-point results can vary across solver builds.

For full regeneration use the [read-only A15 layout](../thirtythree/protocol.md#external-inputs). Set `A15` to the checkout at `360f9a98cb1b62ea9716de5ceb2a6390d524c96a` and `LARCH_DATA` to its data directory. Set `PHYLO_SRC` to a checkout providing the digest-checked [A17 projection](../metasearch_pilot.py) and the topology-family founder routines. The one used here was at `f30f6122dd4c23e60edb8821be465d9139ff98b7`. Set `PHYLO_RESULTS` to the results root with R21, A13, `larch3-A14-B14.nva7PCJK/replay` and `larch3-A17-B17.qrfvZtIE/stems`. The [founders archive](../../artifacts/campaign43/founders.json) records input table digests for `larch3-A18-B18.gDtsiCTc/founder` and `larch3-A24-B24.zSsgzIxi/temporal`. These sources are separate from this repository. All four external panels were run.

Use a new directory. Omitting the indicated external paths explicitly selects archived copies of those panels.

~~~sh
set -e
out=$(mktemp -d)
python -m venv "$out/venv"
py="$out/venv/bin/python"
"$py" -m pip install highspy==1.16.1 numpy==2.5.5 mpmath==1.3.0 sympy==1.14.0 python-sat==1.9.dev27 Cython==3.3.2
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
for p in $("$py" -B - <<'PY'
from composition.campaign43 import PANELS
first = ['nine', 'lower', 'forced', 'replay', 'eleventh',
         'windows', 'policies', 'walsh', 'signs', 'crossing',
         'fox', 'insurance', 'separator', 'diameter', 'links',
         'compiler', 'transports', 'minor', 'cohorts']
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
        cp "artifacts/campaign43/$p.json" "$out/"
        continue
    fi
    OGI_PHYLO="$src" "$py" -B -m composition.campaign43 "$p" --inputs "$out" \
        --seconds "$out/$p.time" > "$out/$p.json"
done
echo "$out"
~~~

## Reading the evidence

* **Incidence.** In `wires` a weight of zero means the full cube. The histogram counts pruned prefixes, while `covered` counts all completions. `harmonics` stores winner, edge, square, failed square, ambiguous root, maximal and inconsistent root counts in width order. Match each row of `roots` to the same position of `maxima`. The two fixed masks are part of the interval address. For `jets` read each linear triple as coefficients of common price, first price and second price. Each vertex is a homogeneous ray with nonnegative integer coordinates.
* **Execution.** Each `compiler` entry has an edit and two capacity rows. Each row gives the capacity, opening trials and forbidden-set trials. Opening trials store budget, forbidden mask, duration bound, floor states, physical states and a successful path when one exists. Successful ban trials store forbidden mask, search states, absence support, initial absence and one five-hex-digit word per operation. The first two digits give the identifier, the last three index the support in increasing identifier order. A two-field trial is an infeasible ban. The `transports` panel records the peak-16 layer counts and the node maps. The `residual` panel has a separate cut model. In each decision record read duration, walk checks, order, overall checks, positive-regret count and sum. Its second graph is deliberately infeasible.
* **Metric checks.** `diameter` uses pair columns in lexicographic order on the supplied site list. Nonempty subset masks start at one. The two price records contain a trillionth enclosure, exact linear coefficients, active rows and sparse dual multipliers. `links` uses the integer price at the lower end of each supplied enclosure for route sensitivity. In `crossing` each signed result retains order, bill, repair cost, terms and signed residual. `insurance` records the purchase, bank, surviving additions, homogeneous counterexample and ratio, then cumulative work. `separator` reprices the original pool after rounding those witnesses.
* **Resource assumptions.** The `exchange` and `tariffs` panels differ only in ceilings and recorded price ranges. The shared prefix forbids a direct return to the preceding vertex. On `paths` the two uses have independent worst cases, and only the first returns. `union` permits a spare to instantiate any failed primary after its identity is known. In `stock` each intervention splits a compatible earlier donor and restores by joining one of its pieces. Only paths that are missing a column are expanded. The final signed column multiset is fixed. The negative result applies within this repair grammar.
* **Response tests.** `phase` charges one unit per retained class under the two loss endpoints. The three modes allow one, at most two and arbitrarily many classes on the reachable keys. `codes` records each distinct pair of worst calendar bills at word sums 157 and 158, including the representative conditional rule after every puncture. `marks` uses the previous peak plus one. `resets` guards the second read with either a mandatory reset or a ban. Empty plans denote infeasibility within that cap.
* **Held results.** `policies` uses the first paid batch comparison and one shared installation tick on the paired execution. All traversal windows remain historical workload checks. `meta` counts validation coordinates, index reads and the one decision per workload. The threshold is evaluated after one quarter of the workload. `cohorts` gives the single Kraft code and best partitioned decoder for each retained cohort. The rate and maximum weight at the end of each row identify the simultaneous bound used as a control. These do not imply that one decoder achieves the other model's guarantee.
* **Timing.** `display` measures CPU and wall time in the separate time file. The eight workloads each run the four arms in a permutation followed by its reverse. Sum CPU fields over both runs for the report. With the compiled arm already loaded, the measured totals in seconds were 8.809 and 8.666 in Python and 5.892 and 6.031 compiled, at thresholds zero and twelve respectively. Compilation and external data loading precede the timed region. The archive retains order, counts and output statistics. Timing comparisons are machine-specific.
