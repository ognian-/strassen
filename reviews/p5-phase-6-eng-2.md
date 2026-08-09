# Plan 5 Phase 6 engineering review — round 2

Review ID: `P5A-P6-ENG-2`  
Reviewer: `/root/phase2_impl`  
Role: `engineering`  
Deliverable: `P5A-CLASSIFICATION-ASSEMBLIES`  
Outcome: **NOT CLEAR**  
Counts: 0 blockers, 1 major, 0 minors  
Findings: `P5A6-ENG-004`  
Closes: none  
Remains open: `P5A6-ENG-002`

## Independence and scope

I did not implement or edit the Phase-6 production code, lifecycle files, or
registries.  I inspected the current frozen candidate and ran deterministic
probes only in temporary local directories.  I also served as the round-2
mathematics/scope and adversarial-certificate reviewer, but made no production
change in either role.  This disposition is strictly about local filesystem
correctness and durability.

## Finding

- `P5A6-ENG-004` (major): the repaired existing-output JSON installation can
  silently overwrite a destination-name update that occurs after its final
  identity check, and it can report success after failing to remove its
  rollback backup.

  For an existing destination, `_atomic_install_json` first makes a hard-link
  rollback copy, compares the destination with that copy, and calls
  `_require_destination_identity` at `classification_assemblies.py:490-491`.
  It then performs an unconditional `os.replace(temporary_name,
  destination_name)` at lines 493-496.  The check and replacement are separate
  filesystem operations; the replacement is not conditional on the name
  still designating the checked inode.

  I wrapped that exact `os.replace` call and, only after the final identity
  check had returned, changed the destination name to a different regular
  inode before invoking the real replacement.  In both normal and optimized
  Python, `_write_json` returned success, the writer payload replaced the
  intervening destination update, the post-install check accepted the
  temporary inode, and the rollback `.bak` link was removed.  The writer
  therefore neither prevents nor detects a lost concurrent name update at the
  inside-replacement boundary.  The existing test at
  `p5_phase6_checks.py:990-1020` injects a swap *before* the final check and is
  correctly rejected, but it does not exercise this check-to-install gap.

  Separately, the success-path backup cleanup at
  `classification_assemblies.py:530-535` catches `OSError` from
  `os.unlink(backup_name, ...)` and discards it.  I injected an error only for
  the rollback `.bak` unlink after an otherwise successful replacement.  In
  normal and optimized modes, `_write_json` again returned success, the new
  destination was installed, and exactly one internal `.bak` directory entry
  remained, containing the old canonical artifact.  Thus the API reports a
  clean successful operation when its own rollback artifact remains present.

  These are concrete gaps in the race-aware, cleanup-safe contract required
  to close round-1 `P5A6-ENG-002`.  The writer has substantially improved—its
  exclusive same-directory temporary, regular-file/symlink checks, bounded
  complete write, file and directory flushes, rollback attempt, and current
  failure fixtures are useful—but `P5A6-ENG-002` is not fully resolved while
  these paths remain.  `P5A6-ENG-004` records the newly demonstrated defects
  in that repair; it does not replace or close `P5A6-ENG-002`.

### Fix and re-review criteria

Close the existing-destination check-to-install gap with a supported
mechanism that makes the expected destination identity part of the install,
or redesign the writer around an honestly atomic/detectable concurrency
contract.  A separate pre-replacement metadata check followed by
unconditional `os.replace` is insufficient.

The writer must also never report cleanup success while a rollback backup is
left behind.  A backup-removal failure must be handled according to an
explicit, detectable recovery contract rather than suppressed.

Add deterministic fixtures in both normal and `-O` modes that:

1. change the destination name from inside the existing-output replacement
   boundary, after `_require_destination_identity` has succeeded; and
2. inject failure removing the rollback `.bak` entry after an otherwise
   successful install.

Re-review must show that the first update is not silently lost and that the
second operation cannot return success with an internal backup left behind,
while retaining all current symlink, nonregular target, short/failed write,
interruption, directory-fsync, rollback, and byte-for-byte regeneration
fixtures.

## Round-1 finding dispositions

Because this review is `NOT CLEAR`, the finding-domain lifecycle permits it
to open a new finding but not to record formal closures.  The repairs for
`P5A6-ENG-001` and `P5A6-ENG-003` are verified below; their formal closure is
deferred to the next `CLEAR` engineering re-review.

### `P5A6-ENG-001` — repair verified; formal closure deferred

The JSON/text/hash reader now binds bytes and digest to one descriptor
snapshot.  It compares device, inode, size, mtime, and ctime before open,
after open, after reading, and against the final pathname; parsing and hashing
consume the same reconciled bytes.  The GF(2) certificate verifier retains its
opened snapshot, reconciles the same metadata and pathname after exact EOF,
and computes its reported hash from that same streamed descriptor.  Read and
metadata failures normalize to the declared module errors.  The committed
same-inode JSON mutations and certificate mutations after both the header and
first record pass in normal and optimized Phase-6 runs.  This meets the
round-1 technical repair criterion, but this `NOT CLEAR` review records no
formal closure.

### `P5A6-ENG-003` — repair verified; formal closure deferred

`plan-5.md` is now in the exact Phase-6 artifact tuple and the matching
`P5A-CLASSIFICATION-ASSEMBLIES.artifacts` lifecycle list.  The checker pins
its SHA-256, requires the corrected 1,296-map and order-36 presentation-
stabilizer formulations, rejects the stale 2,592/full-ambient-on-one-kernel
formulations, and rejects lifecycle mutations that omit or replace the plan.
This meets the round-1 technical provenance criterion, but formal closure is
deferred to the next `CLEAR` engineering re-review.

### `P5A6-ENG-002` — remains open

The original direct, symlink-following, non-atomic write path has been
replaced, and many parts of the round-1 criterion now pass.  It is not closed
because the existing-output install still has the lost-update gap and hidden
cleanup failure described in `P5A6-ENG-004`.

## Lifecycle and regression status

The complete Phase-6 checker passed in normal and optimized modes on the
reviewed hashes.  Its certificate, action/tangent/K3,3, Q/finite, N3,
taxonomy/lifecycle, hostile-input, and current atomic-writer suites all pass.
The focused hostile-file, writer, plan-provenance, and lifecycle suites also
pass independently in normal and optimized modes; their success demonstrates
that the two new boundary cases are currently missing rather than already
covered.

The candidate remains unsigned and `in_progress`, with empty evidence and
review IDs and no waiver.  Plan-5 deliverable `P5A-INTEGRATION` remains
`pending` with empty artifacts, evidence, and reviews.  No Phase-7 work was
started by this review.

## Commands and results

```text
python p5_phase6_checks.py                       PASS; P5 PHASE 6 CHECKS PASS
python -O p5_phase6_checks.py                    PASS; P5 PHASE 6 CHECKS PASS
python validate_claims.py                        PASS (29 live claims)
python -O validate_claims.py                     PASS (29 live claims)
python -m compileall -q .                         PASS
git diff --check                                 PASS

normal focused hostile/writer/provenance suite   PASS
-O focused hostile/writer/provenance suite       PASS
normal inside-replacement destination update     ACCEPTED; update undetected
-O inside-replacement destination update         ACCEPTED; update undetected
normal rollback-backup unlink failure            SUPPRESSED; one .bak remains
-O rollback-backup unlink failure                SUPPRESSED; one .bak remains
```

The two failing probes used only temporary directories.  In each cleanup-
failure probe the leftover `.bak` entry exactly preserved the pre-install
canonical bytes; in each race probe `_write_json` returned normally and no
rollback entry remained.

## Frozen candidate hashes

```text
9657d6add2c1603989c1742daa08e8b492700f7a3f970052a5f367442ab564a1  plan-5.md
ee6378c0321fc458f00dbc1c67a20fc3b52d9485c823c745b547e52723cbd1db  classification_common.py
ece67d08a5b59b4508d99ca41fc515df1b309de6ad35e3e6f25a53709dec3d26  gf2_exhaustion.py
ff7613738199ca653c3b13a5899d9a655c89e0220e0cb319c94d063c2ea1a276  classification_assemblies.py
bc91ef7f0a58d10e090d51dcf626f89b9fffa4692ea93ee8f1c4e8249facc8d4  p5_phase6_checks.py
31f4901fa73da807e55ee5104e514e1f1f0330b4d853a4d1222d89fc495fc2e6  classification_coverage.json
98a22b7b3d769980726a8cb8c98722c2d1f403b39ddb78314dd4f86820d0b637  evidence/p5-phase-6-classification-assemblies.json
a0f72d528f2a3e17968b43c1f176de767ca725694c57934684697fc82e6723be  implementation_status.json
e6944fd73834074c9d4600d2a2cdbd83012e420c3c1d319027e0c4e0326a5909  reviews/p5-phase-6-eng-1.md
```

## Proposed central review record

```json
{
  "id": "P5A-P6-ENG-2",
  "phase": 6,
  "role": "engineering",
  "reviewer": "/root/phase2_impl",
  "outcome": "not_clear",
  "counts": {"blockers": 0, "majors": 1, "minors": 0},
  "reviewed_deliverables": ["P5A-CLASSIFICATION-ASSEMBLIES"],
  "findings": ["P5A6-ENG-004"],
  "closes": []
}
```

Phase-6 engineering approval is not granted.  `P5A6-ENG-002` and
`P5A6-ENG-004` require repair and another independent engineering review
before Plan-5 Phase 7 may begin.
