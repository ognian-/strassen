# Plan 5 Phase 6 engineering re-review — round 11

Review ID: `P5A-P6-ENG-11`  
Reviewer: `/root/phase6_eng_round11`  
Role: `engineering`  
Deliverable: `P5A-CLASSIFICATION-ASSEMBLIES`  
Outcome: **NOT CLEAR**  
Counts: 0 blockers, 1 major, 0 minors  
Findings: `P5A6-ENG-012`  
Closes: `P5A6-ENG-011`

## Disposition

`P5A6-ENG-011` is resolved. In independent normal and optimized integrated
schedules, the first cached-recovery attempt completed the real exact
old-byte readback and named continuity check and then raised a pre-created
`KeyboardInterrupt` immediately before replacement. Recovery retained that
verified inode, restored the byte-identical old destination on attempt two,
verified its original `0640` mode, flushed the restored directory entry and
the retained-name cleanup, and only then propagated the identical exception
object (not merely the same type and message). Unrelated bytes were unchanged
and no internal name remained. An undisturbed terminal schedule also bounded
work at exactly three attempts and retained one exact, mode-preserved old-byte
artifact with a diagnostic naming it.

The retained artifact is not kept under a continuity obligation during later
attempts, however. A same-inode content change between attempts makes the
terminal diagnostic false and can eliminate the only exact old-byte recovery
state. This distinct defect opens `P5A6-ENG-012`, so Phase 6 remains
engineering-unclear.

## Finding

- `P5A6-ENG-012` (major): terminal deferred-fatal recovery trusts a stale
  snapshot of its retained fallback.

  `_restore_cached_rollback` records `retained_recovery` after the first
  fatal attempt's exact readback and named continuity. Later attempts do not
  revalidate that retained inode's complete snapshot or bytes. At bounded
  exhaustion, lines 959–966 return the original fatal after adding the claim
  that exact verified old bytes remain, without a final descriptor-relative
  named-identity/content check.

  In independent normal and optimized schedules, attempt one raised the exact
  pre-created `KeyboardInterrupt` after real continuity and retained its
  recovery inode. During attempt two, that same inode was reopened through the
  pinned directory and one byte was changed while preserving its size and
  mode; attempts two and three were then rejected before replacement. Both
  runs stopped at the three-attempt cap and propagated the identical fatal
  object. The destination still contained the failed candidate, while the
  sole retained `.restore` name contained the changed bytes rather than the
  cached old bytes. Nevertheless, the attached note asserted that “exact
  verified old bytes remain” at that name. Unrelated bytes stayed intact and
  no other temporary, backup, or recovery name remained; there was no exact
  rollback artifact left.

## Required remediation

Make retained recovery state subject to continuing identity, mode, complete-
snapshot, and exact bounded-content continuity. Before relying on or reporting
a retained fallback—and especially immediately before terminal fatal
propagation—descriptor-relatively reopen the named regular inode, require the
expected identity and mode, perform the exact cached-byte readback plus EOF
probe bracketed by complete snapshots, and reject stale provenance. If an old
fallback changed, rotate retention to a currently completely verified
old-byte attempt or otherwise preserve a newly verified exact artifact; never
claim that stale or changed bytes are safe recovery state. Keep work bounded
and preserve the original fatal only after exact restoration or demonstrably
current safe retention.

Add permanent normal and optimized terminal fixtures that mutate or replace a
retained fallback between attempts. They must require either exact durable old
destination restoration or a current exact/mode-preserved retained artifact,
truthful diagnostic provenance, the same fatal object after successful
rollback handling, bounded attempts, unrelated-entry preservation, and
ownership-safe cleanup. Retain the ENG006–ENG011 schedules.

## Checks completed

The implementation checkpoint exactly matched the implementer's reported
starting hashes. Direct ENG011 success, undisturbed terminal retention, and
the decisive retained-content mutation schedules were each run in normal and
optimized Python. The first two passed in both modes; the mutation reproduced
`P5A6-ENG-012` in both modes. `python p5_phase6_checks.py` passed, including
the retained ENG006–ENG011 schedules, deterministic report reconstruction,
frozen hashes, atomic-writer no-leak checks, and lifecycle mutations. `python
validate_claims.py`, `python -O validate_claims.py`, and `git diff --check`
also passed. Redundant long optimized Phase-6 and Phase-3–5 gates were not
counted after the normal/optimized decisive major was established.

The reviewed writer, contract, Phase-6 checker, central validator, status,
review registry, and finding ledger hashes were respectively
`d89e8578600dded8efed1213386ca7c7a72eac276ea254a634e1dfffc46129fd`,
`954d189b2636b4af9c73bd7463be7ddd04f968e0eb178282f1ecadd92515e0fe`,
`bb34c80fc4fd021fc7ca8ce18ea3d8e9d04e61ce9674ddb07bff40aa3b6e99fd`,
`c69b8f1c1a9d21e023834867fc9646460865345f3708cf925a60cc131707ae8b`,
`8c74ff8e9298fab834925ac89b97b3574f4b8867653c3ebb7b375aeaafe47113`,
`0c72212fc377567939f9034392d0d38bbbdc30af36bb83527964096a466ad932`,
and
`86277cd19a2b777cc66a5deb828cbfa154ef68aa015a2cb24f729f0a83849892`.
The Plan-5 and ENG10 memo hashes were
`9657d6add2c1603989c1742daa08e8b492700f7a3f970052a5f367442ab564a1`
and
`9b6efa97d594762c7cb8de30fb7096c26a1cf0bad3513ddf609bb4f6e0c61658`.
The frozen classification report, coverage ledger, withdrawn provisional
aggregate, and GF(2) certificate retained hashes
`98a22b7b3d769980726a8cb8c98722c2d1f403b39ddb78314dd4f86820d0b637`,
`31f4901fa73da807e55ee5104e514e1f1f0330b4d853a4d1222d89fc495fc2e6`,
`012fb5cbb2089a5f7d2e9d9308b97777babd047f638dd60417d140c50cb2b293`,
and
`af37b05f4e3caf8b386c5d8fa59d21c3a5d95bb1a56c7a7c414acd208ff58720`.

The unsigned lifecycle was exact at review start: ENG10 was registered
`not_clear`; events 74/75 closed `P5A6-ENG-010` and opened sole finding
`P5A6-ENG-011`; Phase 6 was `in_progress` with empty evidence/review IDs and
null waiver; Phase 7 was pending and empty; future final IDs were
`P5A-P6-MATH-3`, `P5A-P6-CERT-3`, and `P5A-P6-ENG-11`; and no premature
ENG11 registry record or status artifact existed. This memo closes ENG011 but
does not authorize Phase-6 completion while ENG012 remains unresolved.
