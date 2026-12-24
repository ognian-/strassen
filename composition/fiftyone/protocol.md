# Reproducing Campaign LI

[Report](../campaign51.md) · [Proofs](../campaign51_proofs.md) · [Wires](../campaign51_wires.md) · [Source deductions](../campaign51_readings.md) · [Tests](../../test_composition51.py) · [Archive](../../artifacts/campaign51) · [LII](../campaign52_plan.md)

## Checking the archive

Run from the root with assertions enabled. Keep the existing campaign archives in place. The [driver](../campaign51.py) discovers 49 panels. The [source pilot](../campaign51_pilot.py) has its own output because the four extensions arose in the assessment. The tests use the environment below. They include an independent two-block enumeration, comparisons on partially simplified rectangles, explicit label allocations, forward enumeration against reverse minima, the four-date calendar, the faulty reader under every one-error script, a price certificate for the weighted bank, and clock comparison and exclusion.

~~~sh
python -B -m unittest -q test_composition51
python -B -m unittest -q test_composition51 test_composition50 test_composition49 test_composition48 test_composition47 test_compositionR test_composition46 test_composition45 test_frontier test_retention_pilot test_rival_pilot test_collatz_pilot
python -B -m composition.frontier
out=$(mktemp -d)
python -B -m composition.campaign51_pilot > "$out/pilot.json"
cmp "$out/pilot.json" artifacts/campaign51_connections.json
python -B -m composition.campaign51 triangle > "$out/triangle.json"
cmp "$out/triangle.json" artifacts/campaign51/triangle.json
~~~

There are 19 new tests and 148 in the combined suite. The frontier checker verifies only identifier coverage. A test of stored rows is separate from reconstructing the experiment. Several optimizations use SAT or linear arithmetic. We provide reproducible searches and arithmetic checks on witnesses. We did not export independent solver proof logs.

## Generating all panels

The host used Linux, CPython 3.14 with development headers, GCC with C++20, OpenMP and GMP development libraries. Keep the [earlier directory conventions](../fortyeight/protocol.md#fresh-runs) for the external display test. In particular set `A15` to the topology checkout at `360f9a98cb1b62ea9716de5ceb2a6390d524c96a`. Several panels start process pools. Some scans take tens of minutes. The command below uses a clean directory for measurements. The display benchmark uses generated prefixes from the pinned checkout. The A27 fallback reads the historical ledger. The scripts do not fetch external manuscripts.

~~~sh
set -eu
out=$(mktemp -d)
python -m venv "$out/venv"
py="$out/venv/bin/python"
"$py" -m pip install highspy==1.16.1 numpy==2.5.5 mpmath==1.3.0 sympy==1.14.0 python-sat==1.9.dev27 Cython==3.3.2 scipy==1.18.1 z3-solver==5.5.0.0
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=.
"$py" -B -m composition.campaign51_pilot > "$out/pilot.json"
cmp "$out/pilot.json" artifacts/campaign51_connections.json
for p in $("$py" -c 'from composition.campaign51 import PANELS; first=("persistent","phase","banks"); print(*first,*(p for p in PANELS if p not in first))')
do
    if [ "$p" = display ] && [ -z "${A15:-}" ]
    then
        echo "Reusing the saved display measurement"
        cp artifacts/campaign51/display.json "$out/"
        continue
    fi
    OGI_PHYLO="${A15:-}" "$py" -B -m composition.campaign51 "$p" --inputs "$out" \
        --seconds "$out/$p.time" > "$out/$p.json"
done
"$py" -B -m composition.fiftyone._compare "$out"
echo "$out"
~~~

The three prerequisites supply [path](path.py), [regions](regions.py) and [triangle](triangle.py) respectively. For individual experiments the default input directory is the saved archive. [Comparison](_compare.py) ignores timings and the timing-dependent stopping lengths in display. An alternative tied optimizer, SAT witness or numerical proposal can change the output across solver versions. Inspect such changes before accepting an archive. All addresses, masks and row indices use zero-based numbering unless the panel explicitly reports a length, exponent or service date.

## Reading the evidence

* **Rectangles.** The 40 terms come from the second stack in [L's coupling archive](../../artifacts/campaign50/coupling.json), using the binary host collection in [XLIX](../fortynine/protocol.md#rectangular-experiments). The underlying [AlphaTensor binary factorizations](https://github.com/google-deepmind/alphatensor/tree/main/algorithms) are copyright 2022 DeepMind Technologies Limited, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Persistent](persistent.py) checks all reachable shapes and pivot operands. [Path](path.py) compares actual output masks for a path and star. The peak numbers for a repeated schedule are upper bounds. The star lower bound is separate.
* **Clocks and prices.** Repeated coordinate triples in [clocks](clocks.py) require the source order. The first coordinate of each job key is its filtered position. Radius and trial store a strict lower endpoint, a failing endpoint and a job key. The 68 fixed probes are a certificate chosen after search. [Phase](phase.py) packs multiplicity pairs into index $4i+j$. Negative entries mark absence and are excluded from price expressions. In [chiral](chiral.py), the two returned witnesses are for the unbounded and bounded tariff problems. In [fox](fox.py) the list and the witnesses use the earlier pool's row numbering.
* **Probes and prices.** [Banks](banks.py) prices rows by summing input bit lengths with a minimum of one per coefficient, following [XLV](../fortyfive/variations.py). It recomputes every normal's hit mask and verifies the rank after every two erasures. [Triangle](triangle.py) checks the finite list of cheaper candidates without calling an optimizer. In [Jones](jones.py), a mask identifies all differing positions in a sorted row summary, within a collision class of surviving column readings. The reported minima concern that family of summaries.
* **Service and search.** The [clock allocation](allocation.py) uses one edge per unit of flow, consuming two distinct starts. The tuple on each positive arc is source cell, target cell, layer and multiplicity. For the [reverse test](histories.py), cases outside the two-lag condition are recorded separately. Cyclic coefficients use the sum over distinct rotations. An absent witness means only that the degree cap was reached. [Reader](protocols.py) scripts charge a stop before exhaustion. [Stores](stores.py) treats the old triple as a specified retained stock. [Versions](versions.py) moves whole acquisitions and tracks the full set of minimizing dates.
* **Validation populations.** [Cohorts](cohorts.py) reports every named tree edit including those producing duplicate trees. The optimization adds up to the first three distinct-tree failures from each training group. The held score includes the original group and the failures of the old bank. [Learning](learning.py) constructs a fourth root while holding the two internal edits fixed. [RDIC](rdic.py) scores the supplied trials without child outcomes. The generator also evaluates all alternatives to label this benchmark. [Policies](policies.py) caps exploratory choices at four and keeps the fixed period. The single-date regret bound for a given seed is the range of its dated costs plus the switching fee and one on exploration dates. The observed loss numbers in the register come from the actual decisions.
* **Timing.** These are measurements on a shared host with other panels active. Exchange reports nanoseconds for setup, direct and cached passes with both orders. Charge setup once across orders. Display reports compilation, loader fees and cumulative seconds through the first break-even or 512 calls, including a serialization check. A later reversal is possible. Slopes times decoding and simulation together. RDIC lists parent scoring and a cold replay separately. Meta charges 36 bytes per training key and 41 per retained key including its replacement links in a packed representation. It times the direct and policy passes after generation. The dictionary charge is storage, and its offline construction is outside the times. None of the byte caps purports to measure interpreter resident memory.
