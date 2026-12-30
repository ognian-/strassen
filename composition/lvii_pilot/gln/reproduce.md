# Reproducing the gln comparison

[Review](../../campaign57_gln.md) · [Verification and scope](verification.md) · [Graph interpretation](paths.md)

## Local mathematical panels

Run commands from the `strassen` repository root. The test scripts use Python 3, with assertions enabled. The recorded environment was CPython 3.14.10, NumPy 2.5.5, SciPy 1.18.1, SymPy 1.14.0, mpmath 1.3.0 and gmpy2 2.3.2. Exact results are integers, symbolic identities or finite records. The numerical wave comparisons use rounded floats and include high-precision spot checks. Byte replay of those JSON files is most portable with the same long-double arithmetic and libraries.

```bash
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B -m unittest discover -p 'test_composition57_gln*.py'
python3 -B -m composition.lvii_pilot.gln monodromy chambers flags
python3 -B -m composition.lvii_pilot.gln --poly-complex "$HOME/poly_complex/poly_complex"
```

Without a list the last command iterates through all mathematical panels, including the expensive ones. Omit `--poly-complex` to skip additional comparisons with the historical checkout. The default compares bytes against the archives, including the frozen inputs from earlier campaigns. Use `--out` with a separate directory to write a second set. No command above builds a Lean project or requires the large export. The research notes give the derivations and the limits of each experiment.

The [fixed-unit lattice panel](stable.md) has two reproduction routes. From scratch, request the `stable` panel. This executes the finite closures and can take considerably longer than the small tests. With the preserved pre-reboot files in `$H`, use the much shorter second command to reassemble the same archive. The second route checks the price assignments against the saved calculations without repeating the closures.

```sh
python3 -B -m composition.lvii_pilot.gln stable
python3 -B -m composition.lvii_pilot.gln.stable_receipt "$H"
```

## Source and build

Use a fresh scratch directory and trusted toolchains. None of the big files is needed for routine tests. I worked in copies, ran the Lean tools with isolated mounts and no network, pinned computation to a single logical CPU with a temperature guard and used no repository-wide parallel build. The commands below give the equivalent data flow without those host-specific wrappers.

```bash
export S="$PWD" G="$HOME/github/gln"
export D="$S/composition/lvii_pilot/gln" A="$S/artifacts/campaign57_pilot"
export PYTHONPATH="$S" LEAN_NUM_THREADS=1
W=$(mktemp -d)
export W
git -C "$G" rev-parse HEAD HEAD^
git -C "$G" diff-tree --name-status --no-commit-id HEAD^ HEAD
python3 -B -m composition.lvii_pilot.gln.source_scan "$G"
```

For the optional `--record "$W/record"` argument, retain the two relative files [check-gln/Results-con-leche-compare/log](https://math.mit.edu/~drew/gln/record/check-gln/Results-con-leche-compare/log) and [build-gln3/final/patch/patch.diff](https://math.mit.edu/~drew/gln/record/build-gln3/final/patch/patch.diff) under that directory. The source check also runs without them.

For Lean compilation use the pinned [manifest](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/lake-manifest.json), Lean v4.34.1, and [lean4export at 076e8e57](https://github.com/leanprover/lean4export/tree/076e8e57707e813375e8f9da8bf989799ace9680) compiled under the same Lean. Use the [ordered export list](https://math.mit.edu/~drew/gln/challenge/names-Results.txt). Copy `Challenge.lean` to the scratch project containing the pinned Mathlib dependency. Use a separate source root for solution modules. In the solution root, compile [the selected closures](verification.md) in import order with `lean -j1 -DautoImplicit=false -Dlinter.all=false path.lean -o path.olean`. Use the Mathlib and project object directories on `LEAN_PATH`. Build the challenge without the two option overrides. Set `LEAN_PATH` in the examples below to the appropriate object directories, including the scratch directory. The lean4export and con-leche executable names below stand for those specific builds.

The new `.lean` files reside in `$D`. Compile from copies at the top level, preserving their basenames. Dependencies include `Local → Factors → Dictionary`, `Third → ProjectorUse → FromResult`, and `Wave → WaveAt`. `ProjectorUse` is the challenge-based comparison. Files using actual solution modules are built without importing the challenge.

```bash
cd "$W"
set -eo pipefail
lean -j1 Challenge.lean -o Challenge.olean
mapfile -t roots < names-Results.txt
lean4export Challenge -- "${roots[@]}" > ours.ndjson
lean4export OneRay -- LVII.OneRay.nearSpan_singleton LVII.OneRay.cancellation > sample.ndjson
sha256sum ours.ndjson sample.ndjson
```

The expected hashes are in [verification](verification.md) and [the sample control](../../../artifacts/campaign57_pilot/gln_graph_controls.json). Separate volume-intensive work starts below. The [MIT export and checksums](https://math.mit.edu/~drew/gln/) are external inputs. The raw solution is about 100 GB. The reader and the pruner can stream it. Their binary scratch mapping needs a filesystem supporting large files and enough free space for the touched pages. A memory cap or a lack of disk space must be reported as a failed run.

## Independent readers

The C++ programs use C++20 with simdjson. Tested with GCC 16.2.1 and simdjson 5.4.1 on 64-bit Linux. Compile each with its documented optimization level. Use an empty scratch location. The examples below keep the compressed input as one file. This review streamed verified consecutive ranges of that file.

```bash
cd "$W"
c++ -std=c++20 -O2 "$D/terms.cpp" -lsimdjson -o terms
c++ -std=c++20 -O2 "$D/reach.cpp" -o reach
c++ -std=c++20 -O3 "$D/compare.cpp" -lsimdjson -o compare
c++ -std=c++20 -O2 "$D/prune.cpp" -lsimdjson -o prune
python3 -B -m composition.lvii_pilot.gln.graph_controls ./terms ./reach sample.ndjson > samplegraph.json
python3 -B -m composition.lvii_pilot.gln.compare_controls ./compare sample.ndjson > samplecompare.json
cmp samplegraph.json "$A/gln_graph_controls.json"
cmp samplecompare.json "$A/gln_compare_controls.json"
solution_stream() { zstd -qd -c -T1 Results-solution.ndjson.zst; }
sha256sum Results-solution.ndjson.zst
solution_stream | sha256sum
./terms . < ours.ndjson > expected.tsv
solution_stream | ./terms . > terms.tsv
./compare ours.ndjson < ours.ndjson > ref.tsv
solution_stream | ./compare ours.ndjson > compare.tsv
python3 -B -m composition.lvii_pilot.gln.type_alignment "$G" expected.tsv ref.tsv compare.tsv
python3 -B -m composition.lvii_pilot.gln.trace_export "$G" --requests probes.tsv --names names-Results.txt
./reach probes.tsv < terms.tsv > paths.tsv
python3 -B -m composition.lvii_pilot.gln.trace_export "$G" --graph paths.tsv
```

Check both hashes against [the reference](https://math.mit.edu/~drew/gln/exports/SHA256SUMS) before interpreting the outputs. The two large readers use different algorithms. One walks the expression graph for each declaration, deduplicating each reference. The other interns the challenge trees exactly and assigns each solution node either a challenge key or a nonmatch. The graph reader includes recursor rules. The structural comparator checks their types only. `trace_export` checks the stored archives by default. Give `--out` a separate directory for an independent copy. For `type_alignment` the corresponding `--out` argument is a file and `--log` accepts the external comparison log.

## Checking alternative paths and whole declarations

`reach` without an option computes paths from the requests. To reproduce the separate finite tests for multiple internally disjoint paths use the same `terms.tsv`.

```bash
python3 -B -m composition.lvii_pilot.gln.routes --requests corridor.pick
./reach --routes corridor.pick < terms.tsv > corridor.tsv
python3 -B -m composition.lvii_pilot.gln.routes --graph corridor.tsv
```

Use `--pick` for a **different operation**. It follows types, values and whole inductive and quotient packages for kernel rechecking. A request file contains tab-separated `R` or `A` and the exact printed name. A selection contains the first three columns of the original term table. The program [prune.cpp](prune.cpp) accepts a selection. Its first pass marks the transitive subexpressions of the retained declarations. Its second pass copies names and levels and renumbers the selected expression indices consecutively. It changes no binder, type, value or rule on purpose. The final validation step checks **all retained references** against the original table. It cannot certify typing. The kernel run is separate.

```bash
slice_tool() { python3 -B -m composition.lvii_pilot.gln.slices "$@"; }
prune_file() {
    local input=$1 table=$2 selection=$3 out=$4
    ./prune mark "$selection" "$out.bin" . < "$input"
    ./prune write "$selection" "$out.bin" . < "$input" > "$out.ndjson"
    ./terms . < "$out.ndjson" > "$out.tsv"
    slice_tool validate "$table" "$selection" "$out.tsv"
}
slice_tool select challenge . "$G" compare.tsv expected.tsv
slice_tool select candidate . "$G" compare.tsv terms.tsv
cmp challenge.pick candidate.pick
prune_file ours.ndjson expected.tsv challenge.keep delta
./reach --pick candidate.pick < terms.tsv > core.keep
{ sed -n '19p;25,29p' probes.tsv; printf 'R\tGaussianFoundations.Main.riemann\n'; } > small.pick
./reach --pick small.pick < terms.tsv > small.keep
slice_tool merge both.keep terms.tsv core.keep small.keep
slice_tool merge union.keep terms.tsv both.keep candidate.keep
solution_stream | ./prune mark union.keep all.bin .
solution_stream | ./prune write union.keep all.bin . > union.ndjson
prune_file union.ndjson terms.tsv candidate.keep delta2
prune_file union.ndjson terms.tsv core.keep core
prune_file union.ndjson terms.tsv both.keep both
```

Expected sizes are 189 names on each diagnostic side, 186,468 in `core.keep`, 374,887 in `small.keep`, 399,847 in `both.keep` and 399,870 in `union.keep`. During the original run I included a redundant projector selection in the last union, already contained in the core. The two `delta` files and the union are **open selections**, unsuitable for stand-alone checking. They are used for diagnostics, with the union also serving as a smaller source of closed selections. The checker should only receive closed selections or a challenge with its solution.

## Public types, including the negative control

The six public entry points in `small.pick` have numbers 19 and 25–29 in [the coverage table](coverage.md). In addition the solution side includes the whole ordinary zeta theorem. The extra theorem examples in `FromResult` treat the smooth proper result as a premise. The file `panel.names` has 4,333 entries. The source of the resulting 493 directly admitted names is the 487 auxiliary holes plus the six entries.

```bash
{ cut -f2 challenge.pick; head -6 small.pick | cut -f2
  printf '%s\n' LVII.Third.from_result LVII.Third.geometric_reverse; } > panel.names
mapfile -t roots < panel.names
lean4export FromResult -- "${roots[@]}" > panel.ndjson
./terms . < panel.ndjson > panel.tsv
python3 -B -m composition.lvii_pilot.gln.conversion "$G" delta.ndjson delta2.ndjson compare.tsv conversion.json \
    --append-to panel.ndjson --append-to both.ndjson
cmp conversion.json "$A/gln_conversion.json"
python3 -B -m composition.lvii_pilot.gln.interface . conversion.json interface.json
cmp interface.json "$A/gln_interface.json"
cat both.ndjson both.bridge > bothbridged.ndjson
cat panel.ndjson panel.bridge > panelbridged.ndjson
con-leche --jobs=1 --verified --compare panelbridged.ndjson bothbridged.ndjson
python3 -B -m composition.lvii_pilot.gln.conversion "$G" delta.ndjson delta2.ndjson compare.tsv bad.json \
    --append-to core.ndjson --corrupt
cat core.ndjson core.bad > bad.ndjson
if con-leche --jobs=1 --verified bad.ndjson > bad.log 2>&1; then exit 1; fi
grep LVIITypeCheck17Forward bad.log
```

The generator actually writes lambda terms using the two type expressions from the exports. It reads them back into its interning table and checks the direction and expressions of every proof. Its normal and deliberately broken suffixes use fresh declaration names. The broken test replaces the codomain of the forward map for row 17 with `False` and still returns its input unchanged. Require failure at the changed declaration. A process kill or unrelated parse failure would be inconclusive.

## Proof comparisons using the local solution build

```bash
mapfile -t audit_roots < <(awk '/^#print axioms /{print $3}' "$D/Audit.lean")
lean4export Audit -- "${audit_roots[@]}" > audit.ndjson
./terms . < audit.ndjson > audit.tsv
con-leche --jobs=1 --verified audit.ndjson
printf 'R\tGaussianFoundations.Main.riemann\n' > riemann.pick
./reach --pick riemann.pick < audit.tsv > riem_local.keep
./reach --pick riemann.pick < terms.tsv > riem_pub.keep
prune_file audit.ndjson audit.tsv riem_local.keep riem_local
prune_file union.ndjson terms.tsv riem_pub.keep riem_pub
con-leche --jobs=1 --verified riem_pub.ndjson
./compare riem_local.ndjson < riem_pub.ndjson > riem.tsv
./compare riem_local.ndjson --ignore-binder-info < riem_pub.ndjson > riem_flags.tsv
sha256sum riem_flags.tsv
```

The last digest in the review was `47b7e5092a6503727757600f458ac1d205c3978b8ded21b70db83ee0d8c6d6a0`. [The alternative separation proof](group_ring/README.md) has its own instructions for compiling, merging and checking. Check a replacement in the environment with the published shared declarations, including its exact type, as well as running the local Lean compiler.

## The Chapter 6 comparison

The small graph extraction uses the complete solution's existing typed table and the `--routes` option of [the reader](reach.cpp). The missing-name records are retained and checked. To validate a saved route table, only the last command is needed.

```bash
python3 -B -m composition.lvii_pilot.gln.toric > shun.pick
./reach --routes shun.pick < terms.tsv > shun.tsv
python3 -B -m composition.lvii_pilot.gln.toric shun.tsv
```

Compile [the pinned toric modules](https://github.com/constantterm/gln/tree/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/Toric) in order `Defs Basic Chow` under their relative source paths. Place the scratch directory and pinned dependency directories on `LEAN_PATH` and copy the new lattice files into scratch. Use the actual toric module imports, without importing `Challenge` from that chain.

```bash
cd "$W"
mkdir -p GaussianModel/AllRanks/Toric
for k in Defs Basic Chow
do
    t=GaussianModel/AllRanks/Toric/$k
    cp "$G/$t.lean" "$t.lean"
    lean -j1 -DautoImplicit=false -Dlinter.all=false "$t.lean" -o "$t.olean"
done
for k in Support Union Hull IntegralActions PolarCounts
do
    cp "$D/lattice/$k.lean" .
    lean -j1 "$k.lean" -o "$k.olean"
done
```

For each `#print axioms` check the output against the standard three names or a subset. For [the following conditional chain](jacobian.md) the requirements differ. Start with `Challenge.olean`, `FromResult.olean` and `PolarCounts.olean` as above. Inspect the admissions and keep the application level explicit.

```bash
for k in PeriodSlope PeriodUse Jacobian Roots Consequences
do
    cp "$D/lattice/$k.lean" .
    lean -j1 "$k.lean" -o "$k.olean"
done
lean4export Consequences -- LVII.Third.from_result LVII.Jacobian.one_choice \
    LVII.Jacobian.via_transfer LVII.Jacobian.from_pairs > derived.ndjson
./terms . < derived.ndjson > derived.tsv
```

## Attaching the period application to the real proof

This is an unfinished test. The `period` selection is a full package closure of `Results.periodRings`. The extension adds 14 names, taking the total from 69,512 to 69,526 in the recorded run. The prefix contains the original solution's proofs. The [merger](lattice/period.py) appends references to these published declarations. It discards the specification's `sorryAx` and keeps no extra axioms. The kernel still has to accept the result. Run in fresh scratch, since the suffix writer refuses to overwrite a file.

```bash
printf 'R\tResults.periodRings\n' > period.pick
./reach --pick period.pick < terms.tsv > period.keep
prune_file union.ndjson terms.tsv period.keep period
lean4export PeriodUse -- LVII.PeriodReading.reading \
    LVII.PeriodReading.crystalline > reading.ndjson
./terms . < reading.ndjson > reading.tsv
function extension() { python3 -B -m composition.lvii_pilot.gln.lattice.period "$@"; }
extension select
./prune mark reading.extra.keep reading.e.bin . < reading.ndjson
./prune write reading.extra.keep reading.e.bin . < reading.ndjson > reading.extra.ndjson
./terms . < reading.extra.ndjson > reading.extra.tsv
extension extend
cat period.ndjson reading.suffix > realperiod.ndjson
./terms . < realperiod.ndjson > realperiod.tsv
con-leche --jobs=1 --verified --progress=10000 realperiod.ndjson >conrealperiod.log 2>&1
extension report --log conrealperiod.log > period-report.json
```

The [number-field client recipe](client/reproduce.md) covers the selected alternative proofs, direct applications and the still-open joint check. [The dated receipt](../../../artifacts/campaign57_pilot/gln_checkpoint.json) covers the saved evidence up to the halt. Given a preserved run directory, log directory and unmodified source clone, `python3 -B -m composition.lvii_pilot.gln.checkpoint "$W" "$LOGS" "$G"` rechecks that receipt. The historical shape includes interrupted jobs and hashes of timestamped logs. A new complete run should instead use [checks.py](checks.py), [the client auditor](client/audit.py) and the period report with fresh verdicts.
