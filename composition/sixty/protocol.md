# Reproducing Campaign LX

[Report](../campaign60.md) · [Studies](../campaign60_index.md) · [Scope](../campaign60_plan.md) · [Runner](../campaign60.py) · [Results](../../artifacts/campaign60) · [Comparison record](../../artifacts/campaign60_verification/inventory.json)

## Three different checks

Run from the repository root. Start small. These commands check the tables and the core Jones results, then actually rebuild the two-loss experiment in an empty directory.

```bash
python -B -m composition.campaign60 --check
python -B -m unittest -q test_composition60_upgrade test_composition60_sections
node --test composition/context/driver/{holes,warning}.test.cjs
out=$(mktemp -d)
python -B -m composition.campaign60 --out-dir "$out" --compare upgrade sections
```

* The first command checks the exact file list, reads every JSON value, and verifies each SHA-256 digest. It checks that both replay lists name all outputs. It does not execute the experiments.
* The tests compare the witnesses with their defining constraints. For example, the upgrade tests multiply the archived relation matrix by each actual population column and recompute the 77- and 78-position deletion criteria. The examples can also be opened locally in a browser. Try [a second warning bit](../context/driver/warning.html) and [two interior holes](../context/driver/holes.html).
* Running a named experiment executes its producer. The option `--compare` also requires equality with the retained bytes. The driver refuses to overwrite a table. Use `--list` to see every output name and `--show` with `--out-dir` to examine the commands in advance.

The main research tests and the register and handoff checks can be run together.

```bash
python -B -m unittest discover -s . -p 'test_composition60_*.py'
python -B -m composition.frontier
ruff check composition/campaign60.py composition/sixty test_composition60_*.py
ruff format --check composition/campaign60.py composition/sixty test_composition60_*.py
```

## What is compared

The [recorder](_receipt.py) reads the archived tables and two separately written result trees. For every output it checks that the archive and the two runs use three distinct files with the same hash. A link to the archive or to the other run fails this check. It also checks for a runnable entry point. The separate lists in the receipt record the matches. To check a pair of existing full runs without overwriting the receipt, give their two paths to `python -B -m composition.sixty._receipt`.

The evidence was collected panel by panel. Both executions use the same algorithms. A computation may depend on an already verified earlier table, including an LX table. The trees are repeats at the level of each panel, with those inputs fixed. They do not represent two independent implementations or two independent generations of every upstream input. Native executables or a common preparatory table were sometimes reused across jobs. For instance the three movement stages concerning two compulsory sets were evaluated from the same regenerated physical game data. Each command in the runner can be used on its own with the published prerequisites available.

The lists exclude [one supplied purchase certificate](../../artifacts/campaign60/cuts_witness.json). Its digest is pinned as an input. [The cut verifier](cuts.py) checks feasibility and lower bounds on the concrete support table. A new search for a witness may choose another minimizer. Early address searches, sat/optimization proposals, counterexample discovery and scheduling logs are distinct from these verifiers. A stopped branch is never charged as a completed exclusion. A matching numerical replay alone does not turn an estimate into an exact inequality.

## Large and external inputs

Use the [LVII environment](../fiftyseven/protocol.md#environment-and-costs) and [LIX instructions](../fiftynine/protocol.md). The reference host ran Gentoo Linux on x86-64, CPython 3.14.10, GCC 16.2.1, NumPy 2.5.5, SciPy 1.18.1, SymPy 1.14.0, gmpy2 2.3.2, mpmath 1.3.0, python-sat 1.9.dev27 and Node 26.15.1. Use a C++20 compiler and keep Python assertions enabled. Native helpers may require the instruction set or libraries listed in the earlier environment. The runner sets the usual BLAS and OpenMP thread counts to one. The tests and the producer commands can be expensive. Some need a compiler and sufficient space for intermediate graphs. Different solver versions, floating-point conventions and machine libraries can change exact byte comparisons.

* `clients` needs the [seven input tables and graft selection](../campaign60_clients.md) from the earlier proof work. Supply their directory using `--source`. Build the current LVII reader for the selection, since an older binary can reject `--pick`. The first call to that binary stopped before reading the census. The rebuilt reader selected 130,440 names and reproduced every byte of the earlier selection. One run used that fresh selection. Kernel acceptance is a separate [verification record](../fiftynine/protocol.md#six-support-sets-and-seven-separate-export-checks).
* `movement_double_games` rebuilds game data from the earlier physical table. The other two stages use the checked game record. Several programs read other historical studies by path. Retain the repository hierarchy. The runner compiles the necessary separate binaries in a temporary directory, sharing the binary only when the program is identical.
* For the two repeated trees the expensive jobs used a small number of worker slots and frequent thermal holds. Short calculations were also paced when necessary. These elapsed times are unsuitable for physical performance claims. [The display study](../campaign60_movement_display.md) uses the earlier receipts.

With all prerequisites and the extra space for two result trees, the following Bash commands compare all published outputs. Set `J` to the directory of the LVII inputs as above.

```bash
root=$(mktemp -d)
mapfile -t panels < <(python -B -m composition.campaign60 --list)
for tree in a b; do
  python -B -m composition.campaign60 --compare --source "$J" \
    --out-dir "$root/$tree" "${panels[@]}"
done
python -B -m composition.sixty._receipt "$root/a" "$root/b"
```
