# Reproducing Campaign LXIII

[Report](../campaign63.md) · [Study index](../campaign63_index.md) · [Adopted scope](../campaign63_plan.md) · [Runner](../campaign63.py) · [Receipt](../../artifacts/campaign63_verification/inventory.json)

Use the project environment at repository root with assertions enabled. Start with a small independent replay in a new directory.

~~~bash
python -B -m composition.campaign63 --check
python -B -m composition.campaign63 --list
out=$(mktemp -d)
python -B -m composition.campaign63 --compare --out-dir "$out" rootlaw pascal frame carry
python -B -m unittest test_composition63_marks test_composition63_transfers
python -B -m composition.frontier
~~~

The hash check verifies the inventory and contents against the saved record. The selected replay computes new tables and compares bytes. The tests include alternative constructions, positive and negative witnesses and small controls. To run all campaign tests use

~~~bash
python -B -m pytest -q -p no:cacheprovider test_composition63*.py
~~~

The full two-tree check takes considerably longer. On a constrained host use the smaller selection as needed. The runner starts one producer at a time with the common numerical thread pools set to one. Preserve the repository layout. Producers may read existing earlier campaigns and intermediate data from the checked archive. The two trees compare independent executions of the same programs, sometimes using the same upstream data. These are reproducibility checks. They do not verify the geometry, the exhaustiveness of a mathematical reduction, the independence of a forecast, or the absence of a common implementation error.

~~~bash
set -e
base=$(mktemp -d)
mapfile -t panels < <(python -B -m composition.campaign63 --list)
for tree in a b; do
  python -B -m composition.campaign63 --compare --out-dir "$base/$tree" "${panels[@]}"
done
python -B -m composition.sixtythree._receipt "$base/a" "$base/b"
~~~

The [recorder](_receipt.py) compares both trees with the archive. During publication it writes the inventory with `--out artifacts/campaign63_verification/inventory.json`. Use the read-only form above when checking an existing receipt.

Versions on this host were CPython 3.14.10, GCC 16.2.1, NumPy 2.5.5, SymPy 1.14.0, SciPy 1.18.1, python-sat 1.9.dev27 and pytest 9.2.0 on x86-64 Linux. See also the [LXI environment](../sixtyone/protocol.md#environment-and-full-comparison) for inherited imports. C++ helpers need g++ with C++20 and the GNU integer extensions used in the minor tests. Numerical checks can be sensitive to library and platform changes. Exact rational or integral arguments and the displayed illustrative decimals have different roles. Forecasts were recorded as working notes, without an external timestamping service.

## Additional checks

[Marks.lean](Marks.lean) is independent of the Python runs. With a Lean 4.34.1 toolchain and the matching Mathlib used for the LVII GLₙ study on the search path, run `lean -j1 composition/sixtythree/Marks.lean`. Alternatively use `lake env lean -j1` on the absolute file path in that Mathlib environment. The two inverse theorems report `propext` and `Quot.sound`. The two dimension estimates also use `Classical.choice`. [The study](../campaign63_marks.md) identifies which conclusions are proved there.

Some tables are deliberately chained. The integrity check covers both producer outputs and stored downstream results. For instance, `integral` and `survive` consume the saved `trades` census, then `fresh` consumes `survive`. The test on the 24 triple failures also checks the physical matrices after deleting the indicated addresses. The role of the two runs is to detect reproduction errors. Run them with the archived inputs in place. C++ helpers use temporary executables. Exact enumerations can be slow and use more memory than the small demonstration. In particular the trade join sorts nearly fifteen million half lists. For long local runs monitor heat, leave enough memory and avoid concurrent copies.
