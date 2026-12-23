# Reproducing Campaign XLIX

[Report](../campaign49.md) · [Proofs](../campaign49_proofs.md) · [Checks](../../test_composition49.py) · [Evidence](../../artifacts/campaign49) · [Next scope](../campaign50_plan.md)

## Fast checks

Run from the root with assertions enabled and prior archives in place.

~~~sh
python -B -m unittest -q test_composition49 test_composition48 test_composition47 test_compositionR test_composition46 test_composition45 test_frontier
python -B -m composition.frontier
~~~

There are 59 executable panels and 52 standing identifiers. Several questions share data. The tests independently expand all 20 binary parents, the two stacks and the delayed children, check the small dictionary directly, evaluate the rational family on nonconsecutive labels and recompute the rise counts of all the stored paths. Other checks include the exact successor words, activation and geometry witnesses, norm polarization, response derivatives and archive consistency. The frontier check enforces register coverage only.

## Rectangular experiments

The [input masks](_hosts.py) are a converted and sorted copy of 20 schemes from Google DeepMind's [AlphaTensor binary factorization data](https://github.com/google-deepmind/alphatensor/tree/main/algorithms). Copyright 2022 DeepMind Technologies Limited. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The module records the original file digest and row-major packing. A product is three masks on the legs ij, jk and ki. Numerical coefficients in the separate matched-site family use exact rational arithmetic.

~~~sh
out=$(mktemp -d)
for p in shapes growth families obstructions stacking
do
    python -B -m composition.campaign49 "$p" --inputs "$out" > "$out/$p.json"
done
~~~

In shapes the three counts on a route are survivors, cheapest intermediate and cheapest final length. A pair of cut masks supplies the two kernel generators. Growth records shape, cut axis, smaller reference length, zero-padding experiment and a histogram of raw length, merged length and multiplicity. The padding experiment gives retained count, face count, excess over parent and the exponent of the number of ordered lifts per nonzero product.

Each obstruction records the two cuts, losing axis, pairs of excess stock and final length, least excess recovering the delayed optimum, term indices, two subset prices, number of candidates examined and both intermediate and raw final factor lists. In stacking the last triple gives the two eager lengths and the delayed length, one delayed witness and the counts of parent terms, raw restricted terms and delayed optimal multisets. All product indices and bit offsets start at zero.

## Full regeneration

The generation host uses Linux, CPython 3.14 with headers, C++20 with popcount, OpenMP, GCC and GMP development libraries. The [prior protocol](../fortyeight/protocol.md#fresh-runs) gives the external display setup. The only fresh sibling data used here is the read-only display source pinned at revision 360f9a98cb1b62ea9716de5ceb2a6390d524c96a. Set A15 to its directory and provide the same LARCH_DATA and PHYLO_RESULTS environment as in that protocol for a fresh display benchmark. The recipe reuses its saved results if the checkout is absent. The founder panel reads the frozen A27 archive. The other topology tests use earlier saved inputs.

~~~sh
set -eu
out=$(mktemp -d)
python -m venv "$out/venv"
py="$out/venv/bin/python"
"$py" -m pip install highspy==1.16.1 numpy==2.5.5 mpmath==1.3.0 sympy==1.14.0 python-sat==1.9.dev27 Cython==3.3.2 scipy==1.18.1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=.
for p in $("$py" -c 'from composition.campaign49 import PANELS; print("shapes", "fox", *(x for x in PANELS if x not in ("shapes", "fox")))')
do
    if [ "$p" = display ] && [ -z "${A15:-}" ]
    then
        cp artifacts/campaign49/display.json "$out/"
        continue
    fi
    OGI_PHYLO="${A15:-.}" "$py" -B -m composition.campaign49 "$p" --inputs "$out" \
        --seconds "$out/$p.time" > "$out/$p.json"
done
echo "$out"
~~~

The explicit ordering builds shapes before obstructions and stacking, and fox before envelope. The default inputs directory is the checked-in XLIX archive. Other generations are addressed by their original campaign number. Several scans take many minutes and use process pools. Timing fields include local host load and serialization where indicated. Neither seeded optimization nor floating-point order guarantees byte-identical times, proposal points or tied witnesses on a different host.

## Interpreting the evidence

* **Compiler.** The rises panel independently minimizes joint cut cost by increase count and replays the minimizing orders. Policy verifies full prefix and suffix words. The EML tables count classes by their minimum worst-case number of ready bits, with and without a public successor reading. The retained word itself is a decision, not a free future observation.
* **Geometry.** Rerun geometry for the full outer cover. A null inner proposal at a particular width is inconclusive. The displayed metric minor is an outward interval. The star reconstruction uses the stated formulas and floating residuals. The separate interval checks certify the strict inequalities.
* **Search certificates.** Rerun banks for exact integer normals and the independent second SAT check, boxes and dispatch for the excluded budgets, and pins for the optimization bounds. Solver statuses do not come with separately archived formal proof logs. The 36 retained cuts need not be a minimal core. The word and physical endpoint closures are both checked in priority. The two columns of prices in links apply to the first inherited mask tariff.
* **Continuous optimization.** The seven-purchase search assumes the same list, direction domain and two erasures as XLVIII. The finite upper-bound panel uses exact fraction ranks. The lower-bound verification calls the existing continuous subdivision routine. The saved ties are candidates, with only the reported winner certified at the new value.
* **Charges.** Direct and cached exchange scans share input, the reverse table and memory for the comparison. The recorded setup counts the duplicate index construction. The aggregate timings do not establish an equal-peak-memory speedup. The hot-list control in meta pays for its frequency count on the full stream. The display benchmark uses three further prefixes of the pinned generator. No second external generator is implied.
