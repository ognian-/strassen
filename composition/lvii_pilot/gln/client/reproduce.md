# Reproducing the number-field substitution

[Result and interpretation](README.md) · [Earlier substitution](../group_ring/README.md) · [Environment and prerequisites](../reproduce.md)

Use the same pinned versions and a separate scratch directory. Set `PYTHONPATH` to the project root. As in the preceding experiment `W` is scratch, `G` the unmodified clone, `D` the directory containing the assessment and `A` the archive directory. This uses Bash, the four compiled readers, `terms.tsv` from the complete validated solution, `solution_stream` as defined in the reproduction guide, plus the first experiment's Lean modules through `Axis.olean`. Here the top-level Lean files are in the scratch working directory and it is on `LEAN_PATH`. Commands are the equivalent of the isolated single-CPU runs used in this review.

## Original dependencies

The optional prefix reader stops at a specified final theorem after the complete input has been authenticated. As in the earlier substitution only the upstream end of such a pipeline may exit by SIGPIPE. The prefixes are nested, so the common initial bytes need only be read once if space is limited.

```bash
set -eo pipefail
cd "$W"
export LC_ALL=C
function slice_tool() {
  python3 -B -m composition.lvii_pilot.gln.slices "$@"
}
function graft() {
  python3 -B -m composition.lvii_pilot.gln.client.graft "$@"
}
function check_export() {
  con-leche --jobs=1 --verified --progress=20000 "$1.ndjson" >"con$1.log" 2>&1
  grep accepted "con$1.log"
}
printf 'R\tSolubleTowers.step1\n' > s1.pick
printf 'R\tSolubleTowers.M.tpu\n' > tpu.pick
printf 'R\tAdmissibleClasses.T.step1G_of\n' > g1.pick
printf 'R\tSolubleTowers.N.sep1\n' > qb.pick
printf 'R\t%s\n' ClosedImplications.SO.M.assembled_auxiliary_statement \
  AdmissibleField.Cut.SO.M.s1 AdmissibleClasses.T.step1G \
  SolubleTowers.M.assembled_auxiliary_statement SolubleTowers.M.s1 >five.pick
for b in s1 tpu g1 qb five
do
  ./reach --pick "$b.pick" <terms.tsv >"$b.keep"
  set +o pipefail
  solution_stream | python3 -B -m composition.lvii_pilot.gln.group_ring.prefix \
     "$b.keep" >"$b.raw.ndjson"
  set -o pipefail
  ./prune mark "$b.keep" "$b.bin" . <"$b.raw.ndjson"
  ./prune write "$b.keep" "$b.bin" . <"$b.raw.ndjson" >"$b.ndjson"
  ./terms . <"$b.ndjson" >"$b.tsv"
  slice_tool validate terms.tsv "$b.keep" "$b.tsv"
  check_export "$b"
done
```

To reproduce the separate use count and the checks on terminal edges, run the following in the same directory.

```bash
python3 -B -m composition.lvii_pilot.gln.client.applications --requests app.pick
./reach --routes app.pick <terms.tsv >app.tsv
python3 -B -m composition.lvii_pilot.gln.client.applications --graph app.tsv --terms terms.tsv
```

## Selective reimport with checking

For the version of the re-export used in the control, omit only the post-replay `attribute [reducible]` block before building `Rebuilt`. It restores elaborator metadata needed by the new proof. Recompile the unmodified `Rebuilt.lean` before building `Direct`. The original declaration stream, including its kernel reducibility hints, is the same in both runs.

```bash
cp "$D"/client/{Replay,Probe,Rebuilt}.lean .
cp s1.keep client.keep
lean -j1 Replay.lean -o Replay.olean
lean -j1 Probe.lean
./prune mark client.missing missing.bin . <s1.ndjson
./prune write client.missing missing.bin . <s1.ndjson >missing.ndjson
python3 -B -m composition.lvii_pilot.gln.client.encode missing.ndjson step.bin
sed '/^attribute \[reducible\]/,/^$/d' "$D/client/Rebuilt.lean" >Rebuilt.lean
lean -j1 Rebuilt.lean -o Rebuilt.olean > rebuilt1.log
lean4export Rebuilt -- SolubleTowers.step1 > rebuilt.ndjson
./terms . <rebuilt.ndjson >rebuilt.tsv
./compare s1.ndjson <rebuilt.ndjson >s1-rebuilt.tsv
./compare s1.ndjson --ignore-binder-info <rebuilt.ndjson >s1rebuiltflags.tsv
check_export rebuilt
cp "$D/client/Rebuilt.lean" .
lean -j1 Rebuilt.lean -o Rebuilt.olean > rebuilt2.log
python3 -B "$D/client/prepare.py" "$G" >Direct.lean
lean -j1 Direct.lean -o Direct.olean > direct7.log
lean4export Direct -- SolubleTowers.step1_replacement >direct.ndjson
./terms . <direct.ndjson >direct.tsv
./compare s1.ndjson --ignore-binder-info <direct.ndjson >s1direct.tsv
```

## The other tensor argument and the one-variable argument

These two readers start in the intervening `Rebuilt` environment. The second also needs `SingleTarget`. The two missing sets are computed independently against `Rebuilt`. They need not be disjoint.

```bash
for module in MarkOne Wheel SingleTarget
do
  cp "$D/group_ring/$module.lean" .
  lean -j1 "$module.lean" -o "$module.olean" >"$module.log"
done
cp "$D"/client/{GRebuilt,QRebuilt}.lean .
for b in g1 qb
do
  if [[ $b == g1 ]]
  then
    prefix=G
    file=Other
    name=other
    target=AdmissibleClasses.T.step1G_replacement
  else
    prefix=Q
    file=Single
    name=single
    target=SolubleTowers.N.sep1_replacement
  fi
  sed -e '1s/^import Axis/import Rebuilt/' -e "s/client\\./$b./g" \
    "$D/client/Probe.lean" >"$prefix"Probe.lean
  lean -j1 "$prefix"Probe.lean
  ./prune mark "$b.missing" "$b"mis.bin . <"$b.ndjson"
  ./prune write "$b.missing" "$b"mis.bin . <"$b.ndjson" >"$b"mis.ndjson
  python3 -B -m composition.lvii_pilot.gln.client.encode "$b"mis.ndjson "$b.bin"
  lean -j1 "$prefix"Rebuilt.lean -o "$prefix"Rebuilt.olean >"$prefix"Rebuilt.log
  python3 -B -m "composition.lvii_pilot.gln.client.$name" "$G" >"$file.lean"
  lean -j1 "$file.lean" -o "$file.olean" >"$name.log"
  lean4export "$file" -- "$target" >"$name.ndjson"
  ./terms . <"$name.ndjson" >"$name.tsv"
  ./compare "$b.ndjson" --ignore-binder-info <"$name.ndjson" >"$b$name.tsv"
done
```

## Keep the published types and shared definitions

The extra file is intentionally open. It is not accepted as a stand-alone proof. `graft suffix` remaps names and indices and preserves the exact original theorem type expression. The final pruned files are closed. The comparison with the published selection here retains binder visibility.

```bash
function combined() {
  head -c "$cutb" "$b.ndjson"
  cat "$w.suffix"
}
for b in s1 tpu g1 qb
do
  case $b in
    s1|tpu) source=direct ;;
    g1) source=other ;;
    qb) source=single ;;
  esac
  w="$b"alt
  graft select "$b.ndjson" "$source.ndjson" "$w.extra.keep"
  ./prune mark "$w.extra.keep" "$w.e.bin" . <"$source.ndjson"
  ./prune write "$w.extra.keep" "$w.e.bin" . <"$source.ndjson" >"$w.extra.ndjson"
  ./terms . <"$w.extra.ndjson" >"$w.extra.tsv"
  graft suffix "$b.ndjson" "$w.extra.ndjson" "$w.suffix" >"$w.json"
  cutb=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["cut"])' "$w.json")
  combined | ./terms . >"$w.raw.tsv"
  ./reach --pick "$b.pick" <"$w.raw.tsv" >"$w.keep"
  combined | ./prune mark "$w.keep" "$w.bin" .
  combined | ./prune write "$w.keep" "$w.bin" . >"$w.ndjson"
  ./terms . <"$w.ndjson" >"$w.tsv"
  slice_tool validate "$w.raw.tsv" "$w.keep" "$w.tsv"
  graft report "$w.ndjson"
  check_export "$w"
  ./compare "$b.ndjson" <"$w.ndjson" >"$w.diff.tsv"
done
```

## Replace the five applications simultaneously

This test has a different purpose from substituting a proof of the same strong lemma. It asks which part of the strong statement the actual callers need. Work from the **original** `five.ndjson` and the three direct local exports. Do not start with one of the files containing an earlier substitution. The changed terms invoke the reduced signatures. The original proof arguments other than the supplied separation theorem are retained. Run in fresh scratch since a pre-existing suffix is never overwritten.

```bash
function joint() {
  python3 -B -m composition.lvii_pilot.gln.client.joint "$@"
}
joint select
for source in direct other single
do
  b="joint.$source"
  ./prune mark "$b.keep" "$b.e.bin" . <"$source.ndjson"
  ./prune write "$b.keep" "$b.e.bin" . <"$source.ndjson" >"$b.ndjson"
  ./terms . <"$b.ndjson" >"$b.tsv"
done
joint make
joint emit | ./terms . >joint.raw.tsv
./reach --pick five.pick <joint.raw.tsv >joint.keep
joint emit | ./prune mark joint.keep joint.bin .
joint emit | ./prune write joint.keep joint.bin . >joint.ndjson
./terms . <joint.ndjson >joint.tsv
slice_tool validate joint.raw.tsv joint.keep joint.tsv
./compare five.ndjson <joint.ndjson >joint.diff.tsv
joint report
check_export joint
```

[The rewriter](joint.py) delays a declaration only if its body is to be replaced or its type or body mentions an earlier delayed declaration, transitively. It requires each delayed declaration to be a theorem. The extra expressions come before these declarations and old references must resolve by name. It recomputes the reachable set from the same five roots. `joint report` checks the retained types, unchanged shared bodies outside the five uses and the absence of the targeted helpers. The independent kernel run checks the proof terms, including the added bodies. A change to a type, failure to remove an expected dependency, rejection of a proof or a different number of modified shared bodies is a failed test.

## Reading the evidence

The complete client and context reports below require the finished joint test. They were **not** produced by the pre-reboot run. See [the dated two-application evidence](../../../../artifacts/campaign57_pilot/gln_checkpoint.json) for the subset that passed. These commands start after the five original and changed roots have complete exports, types and verified logs. `full.pick` names the 29 public roots, as in [the main reproduction guide](../reproduce.md). Use a reach executable built from the current source, including `--contexts`.

```bash
grep -E '^[RAK]' probes.tsv > full.pick
cat full.pick <(sed 's/^R/P/' five.pick) > context.pick
./reach --contexts context.pick < terms.tsv > context.tsv
cat five.pick <(sed 's/^R/P/' five.pick) > joint.context.pick
./reach --contexts joint.context.pick < joint.tsv > joint.context.tsv
python3 -B -m composition.lvii_pilot.gln.client.contexts "$W" --write contexts.json
python3 -B -m composition.lvii_pilot.gln.client.audit "$W" "$W" "$W" "$G" result.json
# Inspect contexts.json and result.json before recording a new baseline.
```

The first three arguments can be separate directories for exports, logs and Lean sources. The evidence records the generated sources, binary imports, checker verdicts, typed dependency lists and proof changes. Exact file hashes refer to the recorded toolchain and export order. If a rebuilt library gives different bytes, identify the differences in the structural comparisons and recheck in the kernel before using the result. The commands in this note require no edits in the original clone.
