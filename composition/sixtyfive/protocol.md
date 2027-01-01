# Reproducing Campaign LXV

[Report](../campaign65.md) · [Study index](../campaign65_index.md) · [Adopted scope](../campaign65_plan.md) · [Runner](../campaign65.py) · [Receipt](../../artifacts/campaign65_verification/inventory.json)

Use the project environment at repository root with assertions enabled. Start with a small independent replay in a new directory.

~~~bash
python -B -m composition.campaign65 --check
python -B -m composition.campaign65 --list
out=$(mktemp -d)
python -B -m composition.campaign65 --compare --out-dir "$out" subsets blinds pilots clocks
python -B -m pytest -q -p no:cacheprovider test_composition65_bridge.py
python -B -m composition.frontier
~~~

The hash check verifies the inventory and contents against the saved record. The selected replay computes new tables and compares bytes. The tests include alternative constructions, positive and negative witnesses and small controls. To run all campaign tests use

~~~bash
python -B -m pytest -q -p no:cacheprovider test_composition65*.py
~~~

The full two-tree check takes considerably longer. On a constrained host use the smaller selection as needed. The runner starts one producer at a time with the common numerical thread pools set to one. Preserve the repository layout. Producers may read existing earlier campaigns and intermediate data from the checked archive. The two trees compare independent executions of the same programs, sometimes using the same upstream data. These are reproducibility checks. They do not verify the geometry, the exhaustiveness of a mathematical reduction, the independence of a forecast, or the absence of a common implementation error.

~~~bash
set -e
base=$(mktemp -d)
mapfile -t panels < <(python -B -m composition.campaign65 --list)
for tree in a b; do
  python -B -m composition.campaign65 --compare --out-dir "$base/$tree" "${panels[@]}"
done
python -B -m composition.sixtyfive._receipt "$base/a" "$base/b"
~~~

The [recorder](_receipt.py) compares both trees with the archive. During publication it writes the inventory with `--out artifacts/campaign65_verification/inventory.json`. Use the read-only form above when checking an existing receipt.

## Environment and independent checks

Development used CPython 3.14.10 and GCC 16.2.1 on x86-64 Linux, with the [existing numerical and solver environment](../sixtyone/protocol.md#environment-and-full-comparison). Several producers compile C++20 programs into a temporary directory. The [varying-norm census](norms.py) needs the GMP development files including `gmpxx.h` and links `-lgmpxx -lgmp`. The [signed Jones study](stock.py) compiles for the local processor. See the [earlier dependency list](../sixtyfour/protocol.md) for numerical library versions. Preserve earlier campaign directories, in particular the LXIII C++ sources and the LXIV calibration, trade and motion tables.

[Marks.lean](Marks.lean) is independent of the Python reports. With Lean 4.34.1 and the matching Mathlib used for LVII on the search path run `lean -j1 composition/sixtyfive/Marks.lean`. Alternatively pass the absolute source path to `lake env lean -j1` there. The recovery theorem `LXV.protectedPanel` reported only `propext`, `Classical.choice` and `Quot.sound`. See the [mark study](../campaign65_marks.md#four-coordinates-and-finite-recovery) for the exact contract.

The [support argument](../campaign65_conormal.md) uses the finite-field left kernel computed by [mirror](mirror.py). The [companion](../campaign65_mirror.md) explains the additional characteristic-zero checks needed for a rank **loss**. The [finite angular proof](../campaign65_subsets.md) needs only a nine-node certificate and can be checked separately. Neither geometric argument is a Lean formalization.

Large enumeration and elimination jobs take longer than the small comparisons. The two production passes were split into individual jobs with thermal pacing. Temperature holds and scratch directories have no role in the mathematical results.

## Interactive angular certificate

Open [subsets.html](subsets.html) locally in a browser. Choose a missing block at each test or select **Closest case** to reach the largest surviving family. The data are embedded. The [Node check](check_subsets.cjs) traverses all 24 endings and compares the navigation and exclusions with the [archived tree](../../artifacts/campaign65/subsets.json).

~~~bash
node composition/sixtyfive/check_subsets.cjs
~~~

For the mathematical reduction from physical angular settings to the finite tree, read [the subset proof](../campaign65_subsets.md).
