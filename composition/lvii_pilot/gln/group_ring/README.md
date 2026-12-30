# Replacing the proof of twist separation

[Mathematics](../separation.md) · [One conjugate](../diagonal.md) · [Machine record](../../../../artifacts/campaign57_pilot/gln_separation_audit.json) · [Environment and tools](../reproduce.md)

**What was checked.** The alternative proves the same `SolubleTowers.AlgebraicTwistSeparation` and the stronger, more economical statements in [Identify.lean](Identify.lean). The source of [the original proof](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/AutomorphicForms/SolubleTransfers/GroupRingCancellation.lean#L1558-L1579) was checked separately. I also inserted the new proof under the old name with the **actual type and all shared declarations from the published proof export**. A separate verified kernel accepted the resulting closed set. I made no edits to `gln`.

| Data set | Declaration records | Named constants | Check |
|---|---:|---:|---|
| Original proof, public slice | 11,437 | 12,392 | Kernel accepted |
| Both arguments and the tests of intermediate results | 20,751 | 22,059 | Kernel accepted |
| New proof, isolated original interface | 17,997 | 19,234 | Kernel accepted |
| New proof installed in the public slice | 17,997 | 19,234 | Kernel accepted |
| Three-reading theorem | 18,043 | 19,283 | Kernel accepted |

An inductive, its constructors and its eliminators can share one record. All five exports use exactly `propext`, `Classical.choice` and `Quot.sound` as axioms. The new closure is **larger** here. The improvement is in the information needed for separation. Sizes include library lemmas and depend on implementation.

## Where the proofs differ

* [prepare.py](prepare.py) insists on the source hash for revision `9924a35`. It uses line 1 and lines 12–573 as `TwistPrefix`, omitting ten project imports. The first closed section suffices for [Moments](Moments.lean). The group actions and earlier lemmas also occur in subsequent arguments. Lines 1225–1236 give the original proposition, lines 1558–1579 give its proof. The first eight laws and their consequences are copied from 204–209, 238–256 and 260–403, with the structure renamed `Readings`. The two stronger input laws are absent from this structure.
* [PowerPanel](PowerPanel.lean) changes the bound in a finite moment argument. An independent experiment `LinearKey` changes the name, order bound and cancellation lemma in the original 507–544. This is a local improvement. The main alternative uses [coefficient extraction](Separate.lean), [integration of a difference](Cocycle.lean), [splitting](Split.lean) and [list identification](LocalOrder.lean).
* The value and type closure of `Readings.assembly` has 9,707 names. It does not contain `LocalPowers`. `Readings.full` has 19,189. The closure of `LVII.Twists.alternative` has 19,233 names. Each includes the new pairwise selection and splitting arguments. None includes the original proof or a declaration of the old ten-law structure. [Substitute](Substitute.lean) installs the alternative under the original name in a separate module. [Check](Check.lean) is the comparison module, loaded in a different process to avoid a name conflict.
* [Three](Three.lean), [Target](Target.lean) and [Axis](Axis.lean) recover just the requested diagonal pair. Their closure also omits `LocalPowers`.

The fresh export of the original proof and the public slice agree on all names and declaration kinds. On the [structural comparison](../verification.md) 12,375 pairs also agree on the level parameter lists and the compared expressions. For the other 17, recursively erasing only binder visibility on top of that comparison gives equality. These are annotations such as instance implicit. None of the 17 is in `SolubleTowers`. The proposition and theorem agree **before** that erasure.

[Join](join.py) keeps the public declaration stream through the last theorem's input expressions. It maps names, levels and expression references in the new proof, emits needed additional declarations and uses the old final type ID with the new proof. Pruning removes unused dependencies. Against the 12,392 original names, 531 leave the closure, 11,860 match, and **only the theorem body changes** among the names in common. There are 7,373 additional names. No erased annotation is needed to compare the 11,860. This test is specific to the proof and its dependency set. It does not run every downstream proof in the entire solution.

## Reproduction

Use the environment in [reproduce.md](../reproduce.md), including the original `terms.tsv`, the four compiled readers, `solution_stream` and a fresh scratch directory with the pinned Mathlib on `LEAN_PATH`. Commands below give the equivalent calls without host-specific isolation. All files created by the commands belong in scratch. The `lean4export` binary here is v3.1.0 built with the same Lean as the source, the independent `con-leche` here is from the specified v4.37.0-rc2 toolchain.


```bash
set -eo pipefail
cd "$W"
export LEAN_PATH="$W:$LEAN_PATH"
python3 -B -m composition.lvii_pilot.gln.group_ring.prepare "$G" "$W"
cp "$D"/group_ring/*.lean .
for m in TwistPrefix OriginalClaim Readings OriginalProof Moments PowerPanel LinearKey \
         Separate Cocycle Split LocalOrder Identify Check Substitute Three Target Axis
do
  lean -j1 "$m.lean" -o "$m.olean"
done
theorem=SolubleTowers.algebraicTwistSeparation_holds
rr=SolubleTowers.GroupRingCancellation.Readings
printf 'R\t%s\n' "$theorem" > twist.pick
lean4export OriginalProof -- "$theorem" > twist.ndjson
lean4export Substitute -- "$theorem" > replacement.ndjson
mapfile -t roots < <(awk '/^#print axioms /{print $3}' Check.lean)
test "${#roots[@]}" = 16
lean4export Check -- "${roots[@]}" > strength.ndjson
lean4export Axis -- LVII.Twists.three LVII.Twists.three_total \
  "$rr.target" "$rr.axis_target" > axis.ndjson
for w in twist replacement strength axis
do
  ./terms . < "$w.ndjson" > "$w.tsv"
done
./reach --pick twist.pick < terms.tsv > twist.keep
```

[Prefix](prefix.py) offers an optional space saving once the source has been validated. The decompressor can receive SIGPIPE when the last needed record has been copied. Alternatively give both pruning passes the full solution stream. That would retain extra unused names and levels and would change the file hashes in this experiment.

```bash
set +o pipefail
solution_stream | python3 -B -m composition.lvii_pilot.gln.group_ring.prefix \
  twist.keep > twist-raw.ndjson
set -o pipefail
./prune mark twist.keep twist.bin . < twist-raw.ndjson
./prune write twist.keep twist.bin . < twist-raw.ndjson > twist-public.ndjson
./terms . < twist-public.ndjson > twist-public.tsv
python3 -B -m composition.lvii_pilot.gln.slices validate terms.tsv twist.keep twist-public.tsv
./compare twist.ndjson < twist-public.ndjson > twist-compare.tsv
./compare twist.ndjson < strength.ndjson > strength-match.tsv
./compare twist.ndjson < replacement.ndjson > replacement-match.tsv
printf 'R\tLVII.Twists.alternative\n' > alt.pick
printf 'R\t%s.assembly\n' "$rr" > assembly.pick
printf 'R\t%s.full\n' "$rr" > strongfull.pick
printf 'R\t%s.axis_target\n' "$rr" > axis.pick
for w in alt assembly strongfull
do
  ./reach --pick "$w.pick" < strength.tsv > "$w.keep"
done
./reach --pick axis.pick < axis.tsv > axis.keep
python3 -B -m composition.lvii_pilot.gln.group_ring.join \
  twist-public.ndjson replacement.ndjson joined.ndjson
./terms . < joined.ndjson > joined.tsv
./reach --pick twist.pick < joined.tsv > joined.keep
./prune mark joined.keep join.bin . < joined.ndjson
./prune write joined.keep join.bin . < joined.ndjson > applied.ndjson
./terms . < applied.ndjson > applied.tsv
python3 -B -m composition.lvii_pilot.gln.slices validate joined.tsv joined.keep applied.tsv
./compare twist-public.ndjson < applied.ndjson > applied-public.tsv
./compare replacement.ndjson < applied.ndjson > applied-replacement.tsv
for w in twist-public strength replacement axis applied
do
  log=$w
  if test "$w" = twist-public
  then
    log=pubtwist
  fi
  con-leche --jobs=1 --verified --progress=2000 "$w.ndjson" > "con$log.log" 2>&1
done
mkdir -p lab
cp *.lean lab/
python3 -B -m composition.lvii_pilot.gln.group_ring.audit \
  "$W" "$W" "$W/separation.json"
cmp separation.json "$A/gln_separation_audit.json"
```

The final audit is an independent consistency check on logs, names, theorem dependencies, comparisons, expression trees and hashes. The kernels do the type checking. Run with Python assertions enabled. Hash reproduction uses the stated export roots in the stated order.
