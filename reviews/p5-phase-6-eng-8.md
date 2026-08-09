# Plan 5 Phase 6 engineering re-review — round 8

Review ID: `P5A-P6-ENG-8`  
Reviewer: `/root/phase6_eng_round8`  
Role: `engineering`  
Deliverable: `P5A-CLASSIFICATION-ASSEMBLIES`  
Outcome: **NOT CLEAR**  
Counts: 0 blockers, 1 major, 0 minors  
Findings: `P5A6-ENG-009`  
Closes: `P5A6-ENG-008`

## Disposition

`P5A6-ENG-008` is resolved. The temporary-file identity now includes device,
inode, size, mtime, and ctime, while the snapshot comparison separately
requires regular-file type. Both fresh and existing paths restate that complete
snapshot after the directory watch is successfully bound and reconciled and
immediately before their destination check and publication operation.

Independent focused runs in normal and optimized Python changed the temporary
file to different same-length content before watch binding and restored its
prior mtime. Both fresh runs rejected and left the destination absent. Both
existing runs rejected and retained the exact old bytes. All four runs
preserved unrelated files and leaked no internal temporary, rollback, or
recovery names.

The candidate is nevertheless not engineering-clear. The continuity snapshot
can originate from already noncanonical temporary content because the writer
does not establish exact payload equality before recording its first flushed
snapshot. This distinct earlier integrity boundary opens `P5A6-ENG-009`.

## Finding

- `P5A6-ENG-009` (major): the first complete temporary snapshot proves only
  continuity from whatever bytes occupy the inode at that moment; it does not
  prove that those bytes are the canonical payload.

  The writer emits the canonical payload, flushes the temporary descriptor,
  and then records the temporary status. There is no bounded exact readback or
  equivalent content comparison between the flush and that status becoming
  the authoritative snapshot.

  In both normal and optimized Python, the reviewer let the real flush complete,
  then changed the still-open writer-owned regular temporary descriptor to
  different same-length bytes, flushed those bytes, and allowed status capture
  to continue. Fresh and existing publication both returned success with the
  changed bytes. The new ctime was simply incorporated into the authoritative
  snapshot, so every subsequent ctime-aware continuity check passed. Unrelated
  files remained unchanged and no internal names leaked, confirming that the
  failure is canonical-content establishment rather than cleanup.

  This contradicts the documented guarantee that canonical new bytes occupy
  the destination at the publication linearization point.

## Required remediation

Before accepting the first authoritative temporary snapshot, perform a bounded
exact readback of the writer-owned regular temporary and require byte-for-byte
equality with the canonical payload, including exact end-of-file. Bracket that
readback with complete regular-file snapshots and require the snapshots to be
unchanged. The snapshot retained for the later post-watch check must be the
verified final snapshot. Preserve the existing post-watch continuity check,
directory-event reconciliation, rollback, byte cap, unrelated-file, cleanup,
and no-leak guarantees.

Add permanent normal and optimized fixtures for fresh and existing publication
that replace the temporary content with different same-length bytes after the
real payload flush but before the first authoritative snapshot. Both paths must
reject; a fresh destination must remain absent, an existing destination must
retain its exact old bytes, unrelated entries must remain unchanged, and no
internal name may leak.

## Checks completed

The independent ENG008 fresh/existing focused schedules passed in normal and
optimized Python. The complete atomic-writer mutation schedule also passed in
both modes, including the ENG006 early rollback and ENG007 pinned-directory
late-linearization cases. The focused ENG009 schedule reproduced the
noncanonical successful publication in all four fresh/existing and
normal/optimized combinations.

The long Phase-6 acceptance and repository validators were not rerun after the
new major defect was established. The frozen classification report, coverage
ledger, and withdrawn historical aggregate retain their expected hashes.
Phase 6 remains unsigned and `in_progress`, with empty evidence and review IDs;
Phase 7 remains pending and empty. Before this memo is registered,
`P5A6-ENG-008` is the sole open Phase-6 finding.

## Exact reviewed hashes

- `classification_assemblies.py`: `3e9c03b3e878402c6bc7a61d3ccf906d71ba94c23b87fdfdab07c4f3c365dff9`
- `classification_assemblies.md`: `e141b264e97494a2280bc95da08afcc41ab41d34ab6ea270d3a526895dfef756`
- `p5_phase6_checks.py`: `33acb2b7b1e1273750df7f918e9815e4a1dc430f31569e0223589c0a7bd1624a`
- `validate_claims.py`: `7fe8812645b59f896685c163ceb28b543f0e6cd9dbb17a709531276baec1fa26`
- `reviews/reviews.json`: `bcb1341ac2217fe3c8f6afec5fba7f73f436e3e53343fc078960fc5006c2ea1b`
- `reviews/finding-domains.json`: `16d6ff0dccbe738faa9f859ba877c77b81b087e9bf74300a2e0b38770f1f5965`
- `implementation_status.json`: `c7067e7f99302d4ed0b09d5a94bbf70ab51f5d9210ce81d4eaf06fd5306bd7b1`
- `evidence/p5-phase-6-classification-assemblies.json`: `98a22b7b3d769980726a8cb8c98722c2d1f403b39ddb78314dd4f86820d0b637`
- `classification_coverage.json`: `31f4901fa73da807e55ee5104e514e1f1f0330b4d853a4d1222d89fc495fc2e6`
- `evidence/p5-phase-6.json`: `012fb5cbb2089a5f7d2e9d9308b97777babd047f638dd60417d140c50cb2b293`

No implementation, registry, finding event, aggregate, or status object is
changed by this review memo.
