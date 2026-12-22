# Campaign XXXVI reproduction

[Report](../campaign36.md) · [Proofs](../campaign36_proofs.md) · [Archive](../../artifacts/campaign36) · [Tests](../../test_composition36.py) · [Next scope](../campaign37_plan.md)

## Checking the evidence

At repository root use Python 3.14 and g++ with C++20 and OpenMP. Keep assertions enabled. These commands use the checked-in evidence without a sibling repository, SAT package or numerical optimizer.

~~~sh
python -B -m unittest -q test_composition36 test_frontier
python -B -m composition.frontier
~~~

For a short independent replay of the fixed-cover fold contradiction use `python -B -m composition.campaign36 certificate`. It checks every separating suffix, the forced later transitions and both constructive upper bounds. The slower tests also rebuild all six delay supersolutions with integer rounding, check the forty integer triangle proofs and common feasible vectors, replay signed programs and shared walks, and reload all 61 evidence files. The harmonic test reconstructs the disclosed graph, checks both colour assignments and verifies the learned cliques. The lower search for that panel needs the SAT run below. Likewise the archive checks do not redo the long Jones enumeration, all LP or integer searches, or every interval calculation.

## Fresh runs

The [runner](../campaign36.py) prints a single report to standard output. Its `--inputs` argument selects this campaign's prerequisite files. It defaults to the committed archive. Historical inputs stay fixed. `--seconds` keeps machine measurements out of the evidence. Equal-price witnesses and numerical search traces may vary across machines. Check constraints as well as objectives.

The four source-dependent panels use three external inputs. For full reproduction supply read-only source roots `A15` and `A17` and the `PHYLO_RESULTS` results directory.

* `display` and `readers` use A15 revision `360f9a98cb1b62ea9716de5ceb2a6390d524c96a` with the [earlier result directories](../thirtythree/protocol.md#external-inputs). The arithmetic `contact` panel runs locally.
* `meta` rechecks [the A17 projection](../campaign34_metasearch.md#replay-and-limits) at `fa46b020d03ff3e9cead194228a2b38401a58702` with the prior R21 and A13 results. The cross-mode ranking control in `ordering` uses the committed projection.
* `founders` reads dictionary, training, prices and events TSVs in `larch3-A18-B18.gDtsiCTc/founder`. The [four digests](../../artifacts/campaign36/founders.json) match the previous campaign. This run found one compatible price file and retained the memory task on thirty de novo histories.

This script regenerates the local panels in dependency order. For an unavailable source it copies the archived result, explicitly reporting the substitution. Use the same environment variables as the [prior protocol](../thirtyfive/protocol.md) for nonstandard data locations. Allow several GiB of RAM and several hours for a sequential run.

~~~sh
set -e
out=$(mktemp -d)
python -m venv "$out/venv"
py="$out/venv/bin/python"
"$py" -m pip install highspy==1.16.1 numpy==2.5.5 mpmath==1.4.1 python-sat==1.9.dev27
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
for p in $("$py" -B - <<'PY'
from composition.campaign36 import PANELS
first = ['nine', 'lower', 'forced', 'replay', 'ninth', 'residual', 'suppliers',
         'windows', 'policies', 'jones', 'signatures', 'codes', 'checkpoints',
         'fox', 'rays', 'links', 'pascal', 'packing', 'ordering']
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
        cp "artifacts/campaign36/$p.json" "$out/"
        continue
    fi
    OGI_PHYLO="$src" "$py" -B -m composition.campaign36 "$p" --inputs "$out" \
        --seconds "$out/$p.time" > "$out/$p.json"
done
echo "$out"
~~~

## Reading the experiments

**Harmonic search.** The field `degree` counts the allowed quadratic monomials. Each observed raw column can be represented up to complement, since a complemented product adds only affine terms. A global complement exchanges the two disclosed answers. The Boolean solver assigns all linear coefficients and a bounded number of quadratic coefficients. A rejected colour side supplies a graph that needs fourteen colours. Each side must omit at least one edge from it, even if a different address later supplies an edge. On the winning formula the reading tree may query its active inputs in any order. Weights count conflict triples, including repeated addresses. The bill compares the displayed functions, without claiming minimum reading cost over all formulas.

**Exchange.** The reverse shortest-path relaxation records improving costs at successive length bounds for every requested prefix. The pair objective orders maximum excess, sum of excesses and total moves. At equal length a cheaper completion dominates any more expensive one with that prefix and case. A prefix preserving the original optimum has a parent preserving it. The two move-only cases meet the full common-walk length bound by construction. For the other metrics the first premium holds the extendable parent menu fixed. The search did not hit the prefix guard on any of the six results.

**Mixed caches.** Compare like capacities with exact version keys. The first update has a budget of one or two new entries. Later updates may write one. Charge a header of sixteen and half the bit count rounded up for each new entry. The EML price counts mask changes before refreshes. The physical replay compares version identities on consecutive selected positions. The rotation comparison adds cold calendar loads and checks, or warm calendar loads, checks and one initial check per added ancestor. Both have the same initial additional slots. The 4,880 trials without an identical final tag assignment are excluded from the fixed-point comparison.

**Codes and paid ranks.** A checkpoint at depth d groups transmitting prefixes by the actual next symbol, charging one setup per unpaired prefix or pair. The checkpoint code leaves the original symbols, transitions and return-to-zero costs intact. The optimization is over checkpoint dates on six winning books. The founder stop and skip policies test at most five selected addresses. A quote that would overflow the cap is counted even when skipped. A tied fifth ranking can buy individual prices solely for that tie. A17 conditional rankings fit on the opposite mode and consult the marker only on a top frequency tie. Shared underlying boxes limit any transfer claim.

**Timing.** These single local runs sometimes overlapped. Long panels included `variations` at 1,718 seconds, `jones` at 975, `marks` at 711 and `clocks` at 226. The direct fold certificate replaced unfinished general-purpose searches. Their interrupted runs supply no lower bound. On the native tree chart, validation plus sharing took 0.508 seconds against 0.391 for the lazy baseline after a common 52.24-second projection. Rarity took 0.425 against 0.487. The number of saved edges alone gives no time guarantee.

The display timer executes the original full-column build, streaming build, prior build and truth table in that order. Peaks refer to traced Python allocations and exclude native allocations.

| Input | Original seconds | Stream seconds | Original bytes | Stream bytes |
| --- | ---: | ---: | ---: | ---: |
| Identified prefix 8 | 0.373 | 0.606 | 1,029,440 | 919,984 |
| Merged | 9.603 | 9.901 | 10,212,692 | 10,211,804 |
| Optimized | 80.247 | 53.142 | 48,491,932 | 48,492,820 |
