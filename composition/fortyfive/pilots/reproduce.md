# Reproduction

The [assessment](assessment.md) and [geometric argument](geometry.md) use the tracked Strassen data at [1f8c9690ed028e3436acf873d0e7c34aa3fd5be8](https://github.com/ognian-/strassen/tree/1f8c9690ed028e3436acf873d0e7c34aa3fd5be8). The scripts run from that checkout's root. They read the archives and use the repository's existing Python modules and cut solver. No sibling checkout, downloads of the papers or additional data generation are needed. The pilots were run with CPython 3.14.10 in the campaign environment on Linux and g++ 16.2.1 supporting C++20 and unsigned 128-bit integers. Keep assertions enabled. See also the [campaign environment](https://github.com/ognian-/strassen/blob/1f8c969/composition/fortyfour/protocol.md).

Run this loop from the current repository root to regenerate the pilot records in a temporary directory. Identical-cost witnesses can in general depend on implementation order.

~~~sh
set -eu
export PYTHONPATH=. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
export PILOT_DATA="$D"
P=composition/fortyfive/pilots
for name in verify origin crossings panel fresh replay shared contractions closure orbits large short
do
    result=$name
    if [ "$name" = verify ]
    then
        result=check
    fi
    python -B "$P/$name.py" > "$D/$result.json"
    python -B -c 'import json,sys
a,b = [json.load(open(p)) for p in sys.argv[1:]]
assert a == b, sys.argv[1]' "artifacts/campaign45/$result.json" "$D/$result.json"
done
~~~

## Reading the files

* `verify.py` and `origin.py` check strict geometric signs. The infinite arguments and price construction are in [geometry.md](geometry.md). `check.json` contains 402 positive witnesses and the seven-cut checks. `origin.json` contains 62 positive and six limiting cases.
* `crossings.py` computes the interval lower bounds after viability filtering. The five additional quotient rows use live count, histogram, ordered word in dictionary order, live mask and full remaining program. Each stores the state and arc counts followed by the two bills. The stage variant retains the status of gates 62 and 63.
* `panel.py` and `fresh.py` compile `ordered.cpp`. Each program record holds the peak-legal state and arc counts followed by summaries for histogram, natural order, renamings 1 through 3, and the full graph. Each summary holds the state count and floors for capacities 14 and 15. An empty list means no complete peak-17 route.
* `replay.py` rebuilds fresh row 7 using the existing edits and runs the existing exact cut solver. In each trial the last entry, when present, gives the union of absent masks, the initial mask, and ordered pairs of gate and next absent mask. `shared.py` tests both saved orders at both capacities and computes the joint optimum. Its mask sequences include the initial cut.
* `contractions.py` derives rank-one constraints and span tests. `closure.py` follows exchanges preserving the span and checks the first exits. Each row gives walk, axis, states, internal moves, exits, compatible exits and the list of distinct cross terms.
* `orbits.py` is the first traversal. Each row gives walk, axis, discoveries and attempted moves. Null moves mean a discovery limit was hit. Complete rows add the term-count histogram, distinct outer pairs, count of common rank-one separators, a smallest such witness, a general common dual if one exists, a list of sufficient local duals and exact hits. The local lists need not be minimum.
* `large.py` independently traverses **all 18** cases in `large.cpp`, compares the completed controls, and asserts empty queues at the end. The output includes all 159 shorter presentations packed with the three rotated 9-bit factors starting at bits 0, 9 and 18. The two walks with these presentations both use axis zero and killed vector 16.
* `short.py` checks the projected tensors and recomputes all 1,302,528 binary lift ranks on these 159 presentations from the original tensor slices. Histograms are indexed by residual rank beginning at zero.

## Source versions

The [primitive record v3](https://zenodo.org/records/25506930) and [satellite record v2](https://zenodo.org/records/25506943) are both dated 21 December 2026. These are the files consulted and their Zenodo MD5 values. The bundle contains the independent scripts and reports only.

| File | MD5 |
| --- | --- |
| jaswal-mandelbrot-primitive-copies.pdf | `8da491de68901b45dd205a279fc20ce6` |
| jaswal-mandelbrot-primitive-copies-constants.pdf | `df243de85b86c7da82cde9d2898ae843` |
| jaswal-unbounded-denominators.pdf | `a9895bc4117782e777276f67b0f349f8` |
