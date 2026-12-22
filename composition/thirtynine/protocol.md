# Reproducing Campaign XXXIX

[Report](../campaign39.md) · [Proofs](../campaign39_proofs.md) · [Tests](../../test_composition39.py) · [Archive](../../artifacts/campaign39) · [Next scope](../campaign40_plan.md)

## Checking the archive

Run at repository root with assertions enabled. Use Python 3.14 and g++ with C++20 and OpenMP. The environment used for generation is below. No sibling checkout is needed for these checks.

~~~sh
python -B -m unittest -q test_composition39 test_killing_pilot test_frontier
python -B -m composition.frontier
~~~

The tests check the inventory and serialization, selected fresh enumerations, and witnesses including the joint automaton, both disclosure colourings, the scaled reader bound, compiler logs and the shared-price constraints. They do not repeat every lower-bound search. The frontier checker verifies coverage of permanent identifiers. Use `python -B -m composition.campaign39 fold` for a single panel. The separate `test_composition38` suite exercises the previous defaults of shared search and replay routines.

## Fresh runs

The [runner](../campaign39.py) takes new prerequisites from `--inputs`. Its default is the checked-in XXXIX archive. Historical inputs always come from earlier archives. Different solver versions can select different tied witnesses or perturb the last digits of floating-point results. Times and allocation logs are separate from mathematical results. Several panels take tens of minutes or over an hour. Allow for internal parallelism even with a single OpenMP thread by default.

For full regeneration use the [read-only A15 input layout](../thirtythree/protocol.md#external-inputs). Set `A15` to the checkout at `360f9a98cb1b62ea9716de5ceb2a6390d524c96a`. For `meta` set `A17` to a checkout containing the digest-checked [A17 projection](../metasearch_pilot.py), available at `fa46b020d03ff3e9cead194228a2b38401a58702`. This run used the sibling's matching A17 source. Set `PHYLO_RESULTS` to the results root including R21, A13 and `larch3-A17-B17.qrfvZtIE/stems`. The [founders panel](../../artifacts/campaign39/founders.json) also records digests of the tables read from `larch3-A18-B18.gDtsiCTc/founder` and `larch3-A19-B19.eMcgLgLA/temporal`. A18 supplied the rule, A19 the new starts. All external panels were run. These sources are not bundled.

Use a new directory. Leaving an external variable unset selects archived results for the corresponding panels explicitly.

~~~sh
set -e
out=$(mktemp -d)
python -m venv "$out/venv"
py="$out/venv/bin/python"
"$py" -m pip install highspy==1.16.1 numpy==2.5.5 mpmath==1.4.1 python-sat==1.9.dev27
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
for p in $("$py" -B - <<'PY'
from composition.campaign39 import PANELS
first = ['nine', 'lower', 'forced', 'replay', 'eleventh',
         'windows', 'policies', 'readers', 'certificate', 'reader_bound',
         'fox', 'rays', 'links', 'metric', 'motion', 'witness', 'meta',
         'angles', 'steering', 'tariffs', 'union', 'exterior', 'smooth', 'killing', 'geometry', 'overlap']
print(*first, *(p for p in PANELS if p not in first))
PY
)
do
    src=local
    case "$p" in
      display|trees|sites|joins) src=$A15 ;;
      meta) src=$A17 ;;
      founders) src=$PHYLO_RESULTS ;;
    esac
    if [ -z "$src" ]; then
        echo "Using archived $p"
        cp "artifacts/campaign39/$p.json" "$out/"
        continue
    fi
    OGI_PHYLO="$src" "$py" -B -m composition.campaign39 "$p" --inputs "$out" \
        --seconds "$out/$p.time" > "$out/$p.json"
done
echo "$out"
~~~

## Reading the evidence

* **Shared machines.** `fold.join` contains both 512-entry initializers, the common table, all reachable layer products and the admissible output sets. `union` and `exterior` separate a compatible internal repair from the destination test on outside edges. In `compiler` each pair gives an operation and the next absence mask. The initial mask is charged as well. Peak and total absent time have distinct objectives.
* **Physical cost.** The extra variable in `transport` is a paid library row. Each coordinate deletion is tested independently. `digits` separates abstract permutations of constraints from physical column permutations. `wires` tests the necessary rank and line conditions after removing a coincident slot. The remaining cases require actual lifts. `recovery` charges a single public flag to the substitution allowance. The public return is protected. In `witness` the flagged second read consumes a reserved copy in addition to the prior disagreement convention.
* **Lower bounds.** `certificate` contains all scaled rows, `reader_bound` verifies the objective against the chronological plan, and `relax` is an independent integer search. `joins` retains counts and representative join masks for each split. `trees` uses a bounded interval search. `signatures` checks reduced comparisons at the old price before `jones` raises it. Read the last work entry and the unresolved boxes before drawing an exclusion.
* **Disclosure.** `harmonics` uses 24 linear parity checks per clique edge. The native kernel uses five threads and has both AVX2 and scalar paths. Each successful polynomial stores both prices and first reads, its terms and both graph certificates. `seventh` extends the old product choices in a separate loop. The two runs here reused the same materialized `signals` input. A fresh invocation rebuilds that input.
* **Geometry.** `geometry` indexes nonempty subsets in bit-mask order starting at one. Each LP extremum includes the whole price list. The tolerance on rechecked constraints is $10^{-8}$. The separate `overlap` panel gives exact endpoint lists under the triangle assumptions. Its coefficients refer to the ordered pair representatives in that row. The sign +1 selects the minimum. `metric` uses interval arithmetic for endpoint transports. `killing` records exact directional losses and readout changes. The marked half-plane embedding is a diagnostic on recorded gaps. The discrete continuation itself is stored in `smooth`.
* **Prediction.** `steering` prices the original frozen gate on two new seeds per generator. Treat `tariffs` as refitting on those observations. `meta` charges prefix discovery even on a validation miss. `founders` separates a successful ranking from the absolute sign of the selected gains.

## Display measurements

Variant 6 batches when the backward probe list reaches 32. Variant 4 uses paired eviction. Both runs use the order 6, 4, 4, 6 after warming. The traced run also has two separate controls. For an independent measurement set `OGI_PHYLO` to the A15 checkout and run `python -B -m composition.thirtynine._timing`. Here both untraced repetitions used `taskset -c 6`. The worker had a fixed affinity on a shared machine. No guarantee of idle hardware was available.

The table gives peak bytes and maximum retained block counts over the first four traced calls. Each time is **summed process CPU seconds for two calls** in the independent untraced series.

| Panel | Peak bytes | Blocks | First 6 | First 4 | Repeat 6 | Repeat 4 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| prefix-8 | 163,272 | 367 | 0.0193 | 0.0197 | 0.0202 | 0.0200 |
| prefix-8-identified | 919,984 | 3,039 | 0.0544 | 0.0545 | 0.0555 | 0.0541 |
| address | 37,720 | 163 | 0.0029 | 0.0030 | 0.0029 | 0.0028 |
| edited | 40,192 | 172 | 0.0031 | 0.0031 | 0.0033 | 0.0033 |
| guard-8 | 606,184 | 719 | 0.2425 | 0.2451 | 0.2399 | 0.2418 |
| full | 504,840 | 2,823 | 0.1995 | 0.1990 | 0.1945 | 0.1922 |
| merged | 10,212,628 | 6,939 | 1.5785 | 1.5637 | 1.4818 | 1.5735 |
| optimized | 48,493,596 | 19,025 | 60.3656 | 40.7743 | 61.3803 | 58.6765 |

On the optimized panel the summed wall times were 72.96 and 43.57 seconds for variants 6 and 4, then 76.94 and 78.40. With tracing they were 439.20 and 326.16. Both process CPU comparisons favour paired eviction on this panel. The elapsed-time ordering changed between repetitions.
