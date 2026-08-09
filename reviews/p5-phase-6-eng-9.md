# Plan 5 Phase 6 engineering re-review — round 9

Review ID: `P5A-P6-ENG-9`  
Reviewer: `/root/phase6_eng_round9`  
Role: `engineering`  
Deliverable: `P5A-CLASSIFICATION-ASSEMBLIES`  
Outcome: **NOT CLEAR**  
Counts: 0 blockers, 1 major, 0 minors  
Findings: `P5A6-ENG-010`  
Closes: `P5A6-ENG-009`

## Disposition

`P5A6-ENG-009` is resolved. The exclusive temporary is opened read/write.
After the canonical write and first real regular-file flush,
`_verified_temporary_snapshot` takes a complete regular-file snapshot, seeks
to the start, reads exactly the bounded in-memory payload and one exact EOF
probe, takes a second complete snapshot, requires snapshot stability and exact
byte equality, and returns the verified final snapshot. Both publication paths
carry that snapshot into the post-watch, pre-publication temporary-name check.

Independent normal and optimized schedules changed the fresh and existing
temporary content immediately after the first real regular-file flush. All
four writes rejected with `AssemblyError`. The fresh destination remained
absent, the existing destination retained its exact old bytes, unrelated bytes
were preserved, and no internal temporary, rollback, or recovery name leaked.
The focused readback requested exactly the payload length plus one EOF byte in
each run, confirming bounded work at this boundary.

The retained cached rollback path is not held to the same content-establishment
and continuity standard. This distinct recovery defect opens
`P5A6-ENG-010`, so the candidate is not engineering-clear.

## Finding

- `P5A6-ENG-010` (major): `_restore_cached_rollback` can discover changed
  recovery content only after that content has replaced the destination,
  leaving a failed operation without the promised exact old bytes.

  The writer-owned recovery file is opened `O_WRONLY`. After writing the
  bounded cached old bytes and flushing them, the pre-publication checks prove
  only regular-file type, size, device, and inode. They do not boundedly read
  the recovery inode back, compare it byte-for-byte with the cached old bytes,
  bracket that readback with complete stable snapshots, or carry a verified
  final snapshot through the replacement boundary. Exact byte comparison is
  deferred until `_open_cached_rollback` runs after `os.replace` has already
  published the recovery inode as the destination.

  In independent normal and optimized integrated recovery schedules, the
  existing-output transaction was forced into cached recovery after its
  rollback link had been removed. Changing the recovery inode immediately
  after its real flush passed the size and identity checks and was published.
  The later byte comparison raised `AssemblyError`, but the destination then
  contained the changed recovery bytes rather than the exact cached old bytes.
  Unrelated content remained unchanged and no internal name leaked; the defect
  is specifically late content establishment and loss of fail-closed old-byte
  restoration.

## Required remediation

Open the recovery temporary `O_RDWR`. Before it can replace the destination,
perform a bounded exact readback of the cached old bytes plus an exact EOF
probe, bracket the readback with complete regular-file snapshots, require full
snapshot stability and byte equality, and carry the verified final snapshot
through a defensible pre-publication continuity check. A detected recovery
change must fail closed while restoring the exact cached old content or retain
a recoverable old artifact; it must not leave changed bytes at the destination.

Add permanent normal and optimized integrated fixtures that mutate recovery
content immediately after its real flush and at the later continuity boundary.
They must prove rejection with exact-old destination bytes, preservation of
unrelated entries, bounded reads and writes, cleanup-failure propagation, and
zero internal-name leaks. Retain the ENG006–ENG009 schedules and the hostile
truncated, trailing-byte, zero-progress, and read-error cases.

## Checks completed

The focused ENG009 fresh/existing schedules passed in normal and optimized
Python. The integrated cached-recovery mutation reproduced `P5A6-ENG-010` in
both modes. Long Phase-6 acceptance and repository validators were not run
after the decisive major was established.

The frozen classification report and coverage ledger retain hashes
`98a22b7b3d769980726a8cb8c98722c2d1f403b39ddb78314dd4f86820d0b637`
and `31f4901fa73da807e55ee5104e514e1f1f0330b4d853a4d1222d89fc495fc2e6`.
The withdrawn historical aggregate retains hash
`012fb5cbb2089a5f7d2e9d9308b97777babd047f638dd60417d140c50cb2b293`.
Phase 6 remains unsigned and `in_progress`, with empty evidence and review
IDs; Phase 7 remains `pending` with empty artifacts, evidence, and review IDs.
Before this memo is registered, `P5A6-ENG-009` is the sole open Phase-6
finding.

## Exact reviewed hashes

- `classification_assemblies.py`: `78eb05209080d265511327a8e393037b1979f6f28d1730704a323e7034ead3ba`
- `classification_assemblies.md`: `5e424c79055d03769d3f1bfbd96dbc678f7722457a7f95f974ad7aa0350484b8`
- `p5_phase6_checks.py`: `f7b5df9d4cb5d348b0bbdc771d1040e57568182ed1158e9d658fdb470c0ec50d`
- `validate_claims.py`: `e47d17a2aa4f1cdc4dbf03430a323242b42d478f00fe953afa0a9e0e1676d309`
- `reviews/reviews.json`: `53afaeecc7f218ce780f2e105b8f7569440d3a5feac4fbff74e290e6f2f112f4`
- `reviews/finding-domains.json`: `3743f5bfd59aa6b83d0e92f47ed4b755ea1b425cf3ebbdcbf3218ca5d11a821e`
- `implementation_status.json`: `8c4cd6fc6916a1c8ea87e788b44377c992cfd4c64156bdbc809c184901db7024`

No implementation, registry, finding event, aggregate, or status object is
changed by this review memo.
