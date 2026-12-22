# Reproducing Campaign XXXVII

[Results](../campaign37.md) · [Proofs](../campaign37_proofs.md) · [Tests](../../test_composition37.py) · [Evidence](../../artifacts/campaign37) · [Next scope](../campaign38_plan.md)

## Checking the archive

Run at repository root with Python 3.14 and g++ supporting C++20 and OpenMP. Keep assertions enabled.

~~~sh
python -B -m unittest -q test_composition37 test_frontier
python -B -m composition.frontier
~~~

This path uses checked-in data. Tests reload all 58 JSON panels, verify the six integer delay bounds, reconstruct harmonic addresses and cliques, and check 60 integer exclusion trees against the physical digit menu. They also recompute the private fold obstruction, the plane exclusions, the two-arm dispatch bound and the bank search, and solve small chiral games independently. The shortest route to the fold result is `python -B -m composition.campaign37 fold`.

Some checks compare archived controls or check witnesses only. Reproduce the full runs for the harmonic SAT exclusions, the second incoming moves, signed interval enclosures, Jones enumeration and other searches. The frontier command checks identifier coverage only.

## Fresh runs

The [runner](../campaign37.py) writes a deterministic format to standard output. Use `--inputs` to select this campaign's prerequisites and `--seconds` for separate machine measurements. The default prerequisites are the checked-in panels. Historical inputs always come from earlier archives. Different solvers and platforms can select different tied witnesses or numerical search traces.

The external sources use the [previous protocol](../thirtysix/protocol.md#fresh-runs) and [input paths](../thirtythree/protocol.md#external-inputs). These are read-only inputs. Export `A15` pointing at revision `360f9a98cb1b62ea9716de5ceb2a6390d524c96a` for `display` and `readers`. Use `A17` at `fa46b020d03ff3e9cead194228a2b38401a58702` with the R21 and A13 results for `meta`. Set `PHYLO_RESULTS` to the results root. The `founders` panel reads the A18 memory and rewire tables under `larch3-A18-B18.gDtsiCTc/founder`. The [archive](../../artifacts/campaign37/founders.json) records the table digests. The fresh runs used all four source-dependent panels. No compatible new de novo starts were found.

The script writes to a new directory. Without an external source variable it explicitly substitutes the corresponding archive file. Allow several GiB of RAM and ample time for the union, disclosure and schedule searches. The compiler must support the population-count instructions used by the earlier kernels.

~~~sh
set -e
out=$(mktemp -d)
python -m venv "$out/venv"
py="$out/venv/bin/python"
"$py" -m pip install highspy==1.16.1 numpy==2.5.5 mpmath==1.4.1 python-sat==1.9.dev27
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
for p in $("$py" -B - <<'PY'
from composition.campaign37 import PANELS
first = ['nine', 'lower', 'forced', 'replay', 'tenth',
         'windows', 'policies', 'jones', 'signatures',
         'union', 'neighbours', 'clocks', 'planes']
print(*first, *(p for p in PANELS if p not in first))
PY
)
do
    src=local
    case "$p" in
      display|readers) src=${A15:-} ;;
      meta) src=${A17:-} ;;
      founders) src=${PHYLO_RESULTS:-} ;;
    esac
    if [ -z "$src" ]; then
        echo "Using archived $p"
        cp "artifacts/campaign37/$p.json" "$out/"
        continue
    fi
    OGI_PHYLO="$src" "$py" -B -m composition.campaign37 "$p" --inputs "$out" \
        --seconds "$out/$p.time" > "$out/$p.json"
done
echo "$out"
~~~

## Reading the evidence

* **Union.** The first panel identifies the common four vertices, whether exterior constraints can be removed, a possible one-edge obstruction, a relaxation flag and the ordered extension lists. Each list gives the first source, total further sources and the remaining IDs. `neighbours` deduplicates unordered pairs within a row and records the row index, distinct count and successful smaller assignments. Run both panels together after changing any packet rule.
* **Reading prices.** In `witness` the first two numbers identify the damaged probe and reply within an inherited family. They can repeat across families. Preserve row order. Each option records cap, inclusive weight endpoints, unscaled clean total, one-error total and masks. At zero weight an otherwise dominated line may tie. In `quotes` the first equality observation is included. Each further observation pays on the paths using it.
* **Schedules.** The Walsh runs use the historical date panel for their first five releases. The new pair is (27,54) or (28,54). Both are available independently, since immediate successors of the fifth require other operands outside this prefix. The four settings impose optional precedence constraints. The retained dependency groups use representative completions. A count of their date vectors cannot distinguish every signed realization. The compiler records the cheaper of two orders per schedule. Paid external copies remain valid until last use.
* **Physical and experimental limits.** A rejected binary supplier cannot yield an integer identity by reduction modulo two. A surviving binary candidate would still need signed replay. Reset failures are relative to the price ceiling. RDIC tests detaching one additional incoming block from a prior colour. The split return deadlines assign sorted identities in order. The angle rates are descriptive counts over matched named clades. The new tree generator is sampled. Training and validation of steering, rewire ranking and chart costs use separate populations.
* **Display.** The first six optimized constructions used order 3, 0, 4, 4, 0, 3. Elapsed seconds in this run were 46.81, 46.72, 46.83, 53.81, 74.14 and 89.79. Concurrent load and order effects preclude a speed claim. Compare traced bytes separately and preserve all 96 answers.
