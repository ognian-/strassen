# Reproducing Campaign LXIV

[Report](../campaign64.md) · [Study index](../campaign64_index.md) · [Adopted scope](../campaign64_plan.md) · [Runner](../campaign64.py) · [Receipt](../../artifacts/campaign64_verification/inventory.json)

Use the project environment at repository root with assertions enabled. Start with a small independent replay in a new directory.

~~~bash
python -B -m composition.campaign64 --check
python -B -m composition.campaign64 --list
out=$(mktemp -d)
python -B -m composition.campaign64 --compare --out-dir "$out" angles tori clock signs
python -B -m pytest -q -p no:cacheprovider test_composition64_context.py
python -B -m composition.frontier
~~~

The hash check verifies the inventory and contents against the saved record. The selected replay computes new tables and compares bytes. The tests include alternative constructions, positive and negative witnesses and small controls. To run all campaign tests use

~~~bash
python -B -m pytest -q -p no:cacheprovider test_composition64*.py
~~~

The full two-tree check takes considerably longer. On a constrained host use the smaller selection as needed. The runner starts one producer at a time with the common numerical thread pools set to one. Preserve the repository layout. Producers may read existing earlier campaigns and intermediate data from the checked archive. The two trees compare independent executions of the same programs, sometimes using the same upstream data. These are reproducibility checks. They do not verify the geometry, the exhaustiveness of a mathematical reduction, the independence of a forecast, or the absence of a common implementation error.

~~~bash
set -e
base=$(mktemp -d)
mapfile -t panels < <(python -B -m composition.campaign64 --list)
for tree in a b; do
  python -B -m composition.campaign64 --compare --out-dir "$base/$tree" "${panels[@]}"
done
python -B -m composition.sixtyfour._receipt "$base/a" "$base/b"
~~~

The [recorder](_receipt.py) compares both trees with the archive. During publication it writes the inventory with `--out artifacts/campaign64_verification/inventory.json`. Use the read-only form above when checking an existing receipt.

Versions on this host were CPython 3.14.10, GCC 16.2.1, NumPy 2.5.5, SymPy 1.14.0, SciPy 1.18.1, python-sat 1.9.dev27 and pytest 9.2.0 on x86-64 Linux. See also the [LXI environment](../sixtyone/protocol.md#environment-and-full-comparison) for inherited imports. C++ helpers need g++ with C++20 and the GNU integer extensions used in the minor tests. Numerical checks can be sensitive to library and platform changes. Exact rational or integral arguments and the displayed illustrative decimals have different roles. Forecasts were recorded as working notes, without an external timestamping service.

## Additional checks

Open [the angle experiment](offsets.html) locally in a browser. The second panel uses fixed values independent of the sliders in the first. With Node.js available, run `node composition/sixtyfour/check_offsets.cjs` from the repository root. This checks all 300 displayed partitions against the archived masks, samples 572 actual choices and verifies 297 width and timing settings in a minimal document model. The geometric proof is in [the angle study](../campaign64_angles.md).

[Marks.lean](Marks.lean) is independent of the Python reports. Using the Lean 4.34.1 toolchain with the matching Mathlib used for LVII on the search path, run `lean -j1 composition/sixtyfour/Marks.lean`. Alternatively pass the absolute source path to `lake env lean -j1` there. The kernel identity `LXIV.recover` reported only `propext`, `Classical.choice` and `Quot.sound`. The [mark study](../campaign64_marks.md#formal-boundary) explains which assumptions are external to this proof.

Some evidence is chained. In particular `retire` uses the archived `uneven` list even when the new replay directory differs. The [indices](../campaign64_index.md) link the drivers and results. The [period certificate](../campaign64_motion.md) explains why exact computations in one residue field imply the characteristic-zero assertion. In contrast the wave and numerical studies have their own error and model restrictions.

A full replay includes long discrete searches. Check available memory, run one copy at a time and allow for thermal throttling. On the development host the two production passes were spread over many local jobs with a temperature-based pacing wrapper. Its timing and the temporary working directories are external to the mathematical inputs.
