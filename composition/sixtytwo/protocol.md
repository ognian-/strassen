# Reproducing Campaign LXII

[Report](../campaign62.md) · [Study index](../campaign62_index.md) · [Adopted scope](../campaign62_plan.md) · [Runner](../campaign62.py) · [Receipt](../../artifacts/campaign62_verification/inventory.json)

Use the project environment at repository root with assertions enabled. Start with a small independent replay in a new directory.

~~~bash
python -B -m composition.campaign62 --check
python -B -m composition.campaign62 --list
out=$(mktemp -d)
python -B -m composition.campaign62 --compare --out-dir "$out" pi angular tie atc
python -B -m unittest test_composition62_angular test_composition62_product test_composition62_tie test_composition62_atc
python -B -m composition.frontier
~~~

The hash check verifies the inventory and contents against the saved record. The selected replay computes new tables and compares bytes. The tests include alternative constructions, positive and negative witnesses and small controls. To run all campaign tests use

~~~bash
python -B -m unittest discover -p 'test_composition62*.py'
~~~

The full two-tree check takes considerably longer. On a constrained host use the smaller selection as needed. The runner starts one producer at a time with the common numerical thread pools set to one. Preserve the repository layout. Producers may read existing earlier campaigns and intermediate data from the checked archive. The two trees compare independent executions of the same programs, sometimes using the same upstream data. These are reproducibility checks. They do not verify the geometry, the exhaustiveness of a mathematical reduction, the independence of a forecast, or the absence of a common implementation error.

~~~bash
set -e
base=$(mktemp -d)
mapfile -t panels < <(python -B -m composition.campaign62 --list)
for tree in a b; do
  python -B -m composition.campaign62 --compare --out-dir "$base/$tree" "${panels[@]}"
done
python -B -m composition.sixtytwo._receipt "$base/a" "$base/b"
~~~

The [recorder](_receipt.py) compares both trees with the archive. During publication it writes the inventory with `--out artifacts/campaign62_verification/inventory.json`. Use the read-only form above when checking an existing receipt. The [pilot](../lxii_hodge/README.md) contains four additional stored text controls, reproduced by `detection`. The original note and its code block are preserved separately.

Versions on this host were CPython 3.14.10, GCC 16.2.1, NumPy 2.5.5, SymPy 1.14.0, SciPy 1.18.1 and python-sat 1.9.dev27 on x86-64 Linux. See also the [LXI environment](../sixtyone/protocol.md#environment-and-full-comparison) for inherited imports. C++ helpers need g++ with C++20 and the GNU integer extensions used in the minor tests. Numerical checks can be sensitive to library and platform changes. Exact rational or integral arguments and the displayed illustrative decimals have different roles. Forecasts were recorded as working notes, without an external timestamping service.
