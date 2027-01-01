# Reproducing Campaign LXI

[Report](../campaign61.md) · [Studies](../campaign61_index.md) · [Adopted scope](../campaign61_plan.md) · [Runner](../campaign61.py) · [Archive](../../artifacts/campaign61) · [Comparison](../../artifacts/campaign61_verification/inventory.json)

## Three checks with different purposes

Work at the repository root with Python assertions enabled. Start with a small example.

~~~bash
python -B -m composition.campaign61 --check
python -B -m unittest -v test_composition61_rulerframe test_composition61_single
node composition/context/pascal/check.cjs
out=$(mktemp -d)
python -B -m composition.campaign61 --out-dir "$out" --compare weave_support mellin
~~~

* The archive check verifies the file list, parses every table and compares SHA-256 digests and both coverage lists against the receipt. It runs no searches.
* The tests compare the results with their defining constraints. For example, the quartic tests check the changed equation on exactly the same polynomial observations. The [interactive Pascal reader](../context/pascal/index.html) works locally. Its Node checks cover 32 depth distributions and eleven height menus.
* The last command reruns two producers in a fresh directory. `--compare` requires the recorded bytes. The runner does not overwrite existing output names. Use `--list` to see choices and add `--show` to a replay command to inspect its invocations.

Run the LXI tests and the permanent register checks with

~~~bash
python -B -m unittest discover -s . -p 'test_composition61_*.py'
python -B -m composition.frontier
~~~

The campaign ran the 74 test files in two groups of 60 and 14, with 254 and 94 passing tests. The final group includes the unequal split and rival quartic added during review. Several studies also have separately written checks within their producers. See the [Hodge experiments](../campaign61_algebraic.md), the [original note record](../lxi_hodge/README.md) and the [steering pilots](../lxi_pilot/README.md) for what was supplied or reconstructed.

## What was rerun

The [recorder](_receipt.py) compares the checked archive with two separately written result trees. For each of the 251 published JSON outputs all three files must be distinct and have the same digest. The receipt contains their names and digests. Both runs used the individual producers, grouped by study. The central runner exposes those commands for reuse. The geometry in the chapters is mathematical argument. Byte equality does not check the proofs, the independence of a derivation or every precursor search.

Keep the repository hierarchy intact. Producers can read earlier tables, a retained witness, other campaign modules or an upstream result **from the archive**. Replaying a selection writes only those outputs, without replacing an upstream input. For example, the common-support test checks the actual marked scrolls. The [eight long cones](../campaign61_observations_live.md#the-eight-long-cones) were rebuilt cold once and the two normal runs use the resulting receipt. Follow that chapter to repeat the separate cold calculation. The external proof and display studies use existing records. No new proof-kernel build or quiet hardware measurement is implied.

## Environment and full comparison

The host ran Gentoo Linux on x86-64, CPython 3.14.10, GCC 16.2.1, NumPy 2.5.5, SciPy 1.18.1, SymPy 1.14.0, gmpy2 2.3.2, mpmath 1.3.0, networkx 3.6.1, highspy 1.16.1, python-sat 1.9.dev27 and Node 26.15.1. See also the [previous environment](../fiftyseven/protocol.md#environment-and-costs). Some producers compile temporary C++17 or C++20 programs using `c++` or `g++`, including host-specific optimizations. Allow temporary disk and memory for finite enumerations. Numeric libraries, solver versions and floating-point conventions can affect byte comparisons. The runner limits common BLAS, OpenMP and Rayon thread counts to one. The original task queue also used thermal pauses. Replay elapsed time is unsuitable as a physical cost comparison.

For a complete two-tree verification in Bash, with enough time for the expensive searches, use

~~~bash
set -e
root=$(mktemp -d)
mapfile -t panels < <(python -B -m composition.campaign61 --list)
for tree in a b; do
  python -B -m composition.campaign61 --compare --out-dir "$root/$tree" "${panels[@]}"
done
python -B -m composition.sixtyone._receipt "$root/a" "$root/b"
~~~

The last command checks the recorded receipt unchanged. The per-study forecasts and chapters give additional controls, including interrupted attempts and which estimates have exact certificates.
