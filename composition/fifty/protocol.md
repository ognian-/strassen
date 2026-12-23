# Reproducing Campaign L

[Report](../campaign50.md) · [Proofs](../campaign50_proofs.md) · [Wire argument](../campaign50_wires.md) · [Checks](../../test_composition50.py) · [Archive](../../artifacts/campaign50) · [Next scope](../campaign51_plan.md)

## Checking the archive

Use the repository root with assertions enabled and earlier archives in place. The twenty Campaign L tests run with the system Python on the campaign host. For the combined suite, use the Python environment in [Full generation](#full-generation), including python-sat for earlier campaigns.

~~~sh
python -B -m unittest -q test_composition50
python -B -m unittest -q test_composition50 test_composition49 test_composition48 test_composition47 test_compositionR test_composition46 test_composition45 test_frontier
python -B -m composition.frontier
~~~

There are 20 new tests and 106 in this combined run. The tests independently check eager versus delayed costs, tensor entries, the peak schedules, reciprocal gains, nonuniform calendars, deletion fibres and routing. Other checks include the Fox H optimizer family, all 134 finite clock moves at two step sizes, joint moments, reader trees with a possible lie, the bank certificate, pricing and held cohorts. The frontier checker verifies coverage of the 52 names only.

[The driver](../campaign50.py) runs one of 55 named panels per invocation. It reads prerequisites from the archive by default. Write new results to a separate directory.

~~~sh
out=$(mktemp -d)
python -B -m composition.campaign50 growth --seconds "$out/growth.time" > "$out/growth.json"
cmp artifacts/campaign50/growth.json "$out/growth.json"
~~~

The rectangular panel uses the [twenty archived binary schemes](../fortynine/_hosts.py). These are converted, sorted masks from the [AlphaTensor binary factorizations](https://github.com/google-deepmind/alphatensor/tree/main/algorithms), copyright 2022 DeepMind Technologies Limited, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [XLIX](../fortynine/protocol.md#rectangular-experiments) for packing and provenance. All product indices, coordinates and bit positions start at zero.

## Full generation

The run used Linux, CPython 3.14 with development headers, GCC and C++20 with popcount, OpenMP and GMP development libraries. Several panels start process pools. Some individual scans take many minutes. The external display benchmark requires the [pinned topology checkout](../thirtytwo/larch.py) at revision 360f9a98cb1b62ea9716de5ceb2a6390d524c96a. Set `A15` to its directory. The [earlier layout](../fortyeight/protocol.md#fresh-runs) gives the sibling data conventions. The display run uses generated prefixes. The other cohort calculations read prior archives, including [A27](../../artifacts/campaign47/founders.json). No external cohort is downloaded.

~~~sh
set -eu
out=$(mktemp -d)
python -m venv "$out/venv"
py="$out/venv/bin/python"
"$py" -m pip install highspy==1.16.1 numpy==2.5.5 mpmath==1.3.0 sympy==1.14.0 python-sat==1.9.dev27 Cython==3.3.2 scipy==1.18.1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=.
for p in $("$py" -c 'from composition.campaign50 import PANELS; first=("coupling","banks","directions","spells"); print(*first,*(p for p in PANELS if p not in first))')
do
    if [ "$p" = display ] && [ -z "${A15:-}" ]
    then
        echo "Reusing the saved display measurement"
        cp artifacts/campaign50/display.json "$out/"
        continue
    fi
    OGI_PHYLO="${A15:-}" "$py" -B -m composition.campaign50 "$p" --inputs "$out" \
        --seconds "$out/$p.time" > "$out/$p.json"
done
"$py" -B -m composition.fifty._compare "$out"
echo "$out"
~~~

The first four panels write prerequisites. Growth and matrix use coupling. Certificates uses banks and directions. Intervals uses spells. A replay against the checked-in inputs can also run the panels independently. The [comparison script](_compare.py) ignores only the timing fields described below. Keep the time files separate. Full byte equality of measurements, tied solutions and numerical proposals is machine dependent. A saved display copy is a skipped benchmark.

## Reading the evidence

* **Rectangles.** In [coupling](coupling.py) an exchange has two term indices and an orientation. Component sizes are recorded for all three axes. [Growth](growth.py) checks the connecting exchange and both first-cut lists. [Minors](minors.py) counts cuts on the seven parents of volume at most 27. [Matrix](matrix.py) records length, number of shortest multisets and the minimum peak with a mask schedule at each batch size. A schedule witnesses attainability. The recursive search checks minimality within the stated rule.
* **Clocks and geometry.** Coordinate triples can recur across banks. Pair them in source order. The clock cells use rational endpoints and two flags for inclusion. The finite-step test re-sorts every form. [Metric](metric.py) stores a histogram by terminal depth and violated boundary entry. Regenerate the recursive cover to verify it. [Geometry](geometry.py) freezes one triangle per parameter box after numerical proposal and checks outward rational margins on every subbox.
* **Arithmetic support.** In [wires](wires.py) the 44 code denotes type 444 with repeated signs. Multiplicities count all completions of a rejected prefix. [Centres](centres.py) checks plane intersections, odd-direction ranks and deletion ranks. [Certificates](certificates.py) independently verifies the chosen eleven rows under all two-deletions and the small direction obstruction. Some optimizations use MILP or SAT. The archive has witnesses and reproducible searches, with no independent solver proof logs.
* **Disclosure.** [Digits](digits.py) rechecks both schedules returned by [the C++ enumeration](fibre.cpp). [Recovery](recovery.py) labels the three edges by zero, one and an invalid response. A terminal means all surviving hypotheses admit common decisions. The archive records the full trees. In [cohorts](cohorts.py) the fresh labelled trees are generated by repeatedly joining two uniformly drawn remaining clusters. The temporal rewards come from an older cohort. Neither group is a substitute for fresh time-labelled data.
* **Travel and prices.** [Links](links.py) enumerates legal prefixes using original orders, then a purchased crossing and suffix to a first receipt. Reuse additionally permits an immediate return. Travel is the purchase distance. Service uses union masks, both weight orders and the inherited integer quotes. A record retains the endpoints and both mask pairs. [Priority](priority.py) chooses a minimum-swap representative of each induced-order set and counts physical edges under given marks. These are different comparisons.
* **Measurement.** The exchange cache record stores setup nanoseconds in field 9, the direct and cached times with direct first in 10 and 11, and the same two times with cached first in 13 and 14. Field 12 counts peak auxiliary bytes. RDIC records feature and cold evaluation seconds. Slopes field 7 measures decoding time and meta field 6 measures the held pass. Simulated cache traffic and payload limits exclude Python container overhead. Display records compilation seconds, then trial number, load time, both build times and the net difference after loading. It verifies both complete results including a serialization round trip.

## Verification on the campaign host

All 55 panels ran again in fresh processes reading the archived prerequisites, including display. Fifty files were byte identical. The other five agreed after the timing fields above were removed. The [comparison helper](_compare.py) reads both directories without changing either archive. Exchange took 1.705 s direct versus 1.702 s including setup on the original measurements and 1.936 s versus 1.919 s on replay. The measured display savings after load remained positive in twelve trials, with compilation outside each trial rising from 11.21 to 14.67 s. The runs used different concurrent loads. These differences are too small or too dependent on amortization to justify a general performance claim.
