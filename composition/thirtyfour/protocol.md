# Campaign XXXIV reproduction

[Report](../campaign34.md) · [Proofs](../campaign34_proofs.md) · [Metered search](../campaign34_search.md) · [Archive](../../artifacts/campaign34) · [Tests](../../test_composition34.py)

There are 50 runnable panels and the metasearch projection. A panel may answer several questions. Public replay of saved certificates requires no sibling checkout. The tests below use the original case names. Run from the repository root with Python 3.14 and a C++20 compiler.

~~~sh
python -B -m unittest -q test_composition34 test_metasearch_pilot test_frontier
python -B -m composition.frontier
python -B -m composition.campaign34 links > /tmp/xxxiv-links.json
cmp /tmp/xxxiv-links.json artifacts/campaign34/links.json
~~~

## Fresh computation

The digits panel uses HiGHS for the connected three-bank problems. Use a disposable environment. Numerical solver versions can select different tied banks. The saved masks are checked with plain integer operations in the tests. The other panels use the same local setup as [XXXIII](../thirtythree/protocol.md). The transport search needs several GiB for its subset transform. Keep the larger panels sequential where necessary. Timing and heap observations are written separately from the evidence.

For full regeneration supply `A15` and `A17` as paths to separate read-only source trees and `PHYLO_RESULTS` as the results root. The [earlier pin](../thirtythree/protocol.md#external-inputs) is 360f9a98cb1b62ea9716de5ceb2a6390d524c96a for readers, display and contact. For meta use the [A17 pins](../campaign34_metasearch.md#replay-and-limits) including the A17 stems results and checked script digests. Native mode uses all used coordinates. Control banks use the active coordinates after invariant contributions cancel. Preserve the A13 and R21 results as in the pilot. With no external inputs the script below reuses those four results and the public projection. It still regenerates every other panel.

~~~sh
set -e
out=$(mktemp -d)
python -m venv "$out/venv"
py="$out/venv/bin/python"
"$py" -m pip install highspy==1.16.1 numpy==2.5.5
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
if [ -n "${A17:-}" ]; then
    OGI_PHYLO="$A17" "$py" -m composition.metasearch_pilot --rebuild > "$out/metasearch_pilot.json"
else
    "$py" -m composition.metasearch_pilot > "$out/metasearch_pilot.json"
fi
cmp "$out/metasearch_pilot.json" artifacts/campaign34/metasearch_pilot.json
for p in $("$py" - <<'PY'
from composition.campaign34 import PANELS
first=['nine','lower','forced','replay','seventh','links','walsh',
       'residual','suppliers','windows','policies','jones','signatures']
print(*first,*(p for p in PANELS if p not in first))
PY
)
do
    src=local
    case "$p" in
      display|readers|contact) src=${A15:-} ;;
      meta) src=${A17:-} ;;
    esac
    if [ -z "$src" ]; then
        cp "artifacts/campaign34/$p.json" "$out/"
        continue
    fi
    OGI_PHYLO="$src" "$py" -m composition.campaign34 "$p" --inputs "$out" \
      --seconds "$out/$p.time" > "$out/$p.json"
    cmp "$out/$p.json" "artifacts/campaign34/$p.json"
done
~~~

## Evidence conventions

* **Prices and policies.** In disclosure the fee for the last purchase has a surcharge on even bit positions. The two unused charts can be visited in all eight words of length three. Rows retain the start, capacity, tariff, two values, individual minima, size of common optimum, common example, opposed branch indices, their full policies, first arrival and alphabet. A priced optional contract substitutes one fixed rate for one directional switch. It leaves service identities, ordinary cost and the other switch unchanged. In optics the two changes visit distinct consecutive physical regimes, regimes zero and one sharing a preferred action. Compare a free initial preset to a preset fixed at the actual starting preference. A paid bit reveals the current preferred class. Each history has its own accumulated loss. This is a binary model with mismatch cost ten.
* **Travel.** Each [route](routes.py) can use any surviving discrepancy component, at the registered minimax ceiling and pair movement budget. Reverse distances prune only infeasible states. For each first move and layer store the least cost per graph vertex, visit flag and discrepancy component. Every nontrivial return needs at least two moves. Keep strict fee improvements as depth grows. The two routes share their initial edge and pass the designated goal. Selection by a surviving component is the first allowed physical reading. Archive the feasible sums and full winning paths. The optional state bit is tested on ambiguous replies only.
* **Digits and transport.** For each connected layout use public positions, one installation variable per bank and raw address, and one read variable per arm and address. A clause needs a public hit or an arm read. Public positions count at every arm. In the physical model a read requires at least one incident installation. In the relaxation an installed cover and a separate read cover must each hit every clause using the same public positions. Unpaired arms get private banks. Solve first without a binding ceiling and then from 18 up to the first attainment of that floor. A solver optimal return and a matching numerical dual bound are required. The exact mask replay proves feasibility independently. The [transport library](transport.py) prices every choice of saved front representative across eleven cases. Sharing uses the host, edge mask and raw offset before deletion. Equal bit numbers in different quotients get separate installations. Arbitrary alternative witnesses of equal individual cost could improve the joint offer.
* **RDIC.** The new objective sums intersections over unordered block pairs with the four labels kept separate. Recolour the current arrival groups at minimum width using the occupied colours and at most one new colour. The partial overlap is monotone. Later packets are regenerated. The minima are conditional on preceding choices. The smooth extension compares costs at both ends of a restricted continuation set, then current minimizing names and the labelled successor tuples. Four leading monomials with positive unit coefficients cannot carry in base five. The base test bounds the previous three terms by three copies of their largest monomial.
* **Decoding.** In witness the first observation is sunk. Each subsequent list starts with immediate stopping, then gives the alphabet cap, additional bits, probe mask and one continuation for each count. Equal-price plateaus retain their smallest cap. In recovery the local reply chooses a single return symbol as a function of its legal view. The distant side must accept the union over every compatible local reply. In packing use the same hidden row and residual fault through both trees. Phase, wire and knot tests use different fault models.
* **Bounded searches.** The static packet search fixes one initial literal cover or a single split before pursuing the two insertions and two final arbitrary letters. A repeated state and letter must have one target at all depths. Trace forced arrivals back to assigned transitions when a descendant has no destination, and skip decisions outside the conflicting set. The visit limit applies separately to each run. Expiration proves no lower bound. The rank tests propagate necessary inequalities. Signatures group only the reachable comparisons before later cuts. The wide supplier search uses the registered resident slots and a single widened leg. No sampled failure excludes a general decomposition.
* **Transfer.** Contact holds out the entire time family or founder lineage. Distances use five neighbours or all available if fewer, with seeded tie order independent of the target. Errors are sums of absolute deviations multiplied by 60 to clear denominators. Arithmetic keys are distinct counts at times 8 and 17. Add counts at 4, 12 and 16, then three blocks of contacts and first meetings with recency weights 1, 2 and 3. Reverse or permute both block orders together. The final control adds only unweighted contacts. For founders fix the first action and two direct gains, then add the second name, graph deletion features, reversed-pair gains, shuffled gains or both graph and reverse features. These are retrospective diagnostics, without a new prospective family.
