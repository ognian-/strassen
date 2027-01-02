# Reproducing Campaign LXVI

[Report](../campaign66.md) · [Study index](../campaign66_index.md) · [Adopted scope](../campaign66_plan.md) · [Runner](../campaign66.py) · [Receipt](../../artifacts/campaign66_verification/inventory.json)

Use the project environment at repository root with assertions enabled. Start with a small independent replay in a new directory.

~~~bash
python -B -m composition.campaign66 --check
python -B -m composition.campaign66 --list
out=$(mktemp -d)
python -B -m composition.campaign66 --compare --out-dir "$out" inverse fiftyfour stride germ marks twice attenuation multisets
python -B -m pytest -q -p no:cacheprovider test_composition66_bridge.py
python -B -m composition.frontier
~~~

The hash check verifies the inventory and contents against the saved record. The selected replay computes new tables and compares bytes. The tests include alternative constructions, positive and negative witnesses and small controls. To run all campaign tests use

~~~bash
python -B -m pytest -q -p no:cacheprovider test_composition66*.py
~~~

The full two-tree check takes considerably longer. On a constrained host use the smaller selection as needed. The runner starts one producer at a time with the common numerical thread pools set to one. Preserve the repository layout. Producers may read existing earlier campaigns and intermediate data from the checked archive. The two trees compare independent executions of the same programs, sometimes using the same upstream data. These are reproducibility checks. They do not verify the geometry, the exhaustiveness of a mathematical reduction, the independence of a forecast, or the absence of a common implementation error.

~~~bash
set -e
base=$(mktemp -d)
mapfile -t panels < <(python -B -m composition.campaign66 --list)
for tree in a b; do
  python -B -m composition.campaign66 --compare --out-dir "$base/$tree" "${panels[@]}"
done
python -B -m composition.sixtysix._receipt "$base/a" "$base/b"
~~~

The [recorder](_receipt.py) compares both trees with the archive. During publication it writes the inventory with `--out artifacts/campaign66_verification/inventory.json`. Use the read-only form above when checking an existing receipt.

## Environment and independent checks

Development used CPython 3.14.10 and GCC 16.2.1 on x86-64 Linux, with the [existing project environment](../sixtyone/protocol.md#environment-and-full-comparison) including NumPy, SymPy and Python-SAT with CaDiCaL. Keep the earlier campaign sources and archives. Several modules use temporary C++17 or C++20 builds, some with native instructions. In particular the [attenuation calculation](attenuation.py) uses the integer alignment code from LXIII, and [the quartic mixture](quartic_mixed.cpp) includes the old quartic code. Rechecking the latter's pairs and slices consumes the saved mixed table. The two production runs used thermal pacing on the shared machine. This is separate from the mathematical stopping criteria in the individual studies.

For the additional Lean check, use Lean 4.34.1 with the matching Mathlib on `LEAN_PATH` and run from the project root. Temporary output keeps the imported object outside the source tree.

~~~bash
set -e
objects=$(mktemp -d)
mkdir -p "$objects/composition/sixtyfive"
lean -j1 -o "$objects/composition/sixtyfive/Marks.olean" composition/sixtyfive/Marks.lean
LEAN_PATH="$objects:$LEAN_PATH" lean -j1 composition/sixtysix/Deleted.lean
~~~

Both `LXV.protectedPanel` and `LXVI.identify` reported only `propext`, `Classical.choice` and `Quot.sound`. The latter covers [an unknown deletion and per-block errors](../campaign66_marks.md#a-formal-anonymous-reader). The analytic and algebraic geometry arguments in the [action calculation](../campaign66_action.md) and [two branches](../campaign66_tangent.md) are written proofs. Reduction to finite fields is used there for nonzero minors or coefficients. The characteristic-zero dependencies require separate arguments. The [angular obstruction](../campaign66_multisets.md) has its own short proof trees. No claim of formal verification extends to these results.
