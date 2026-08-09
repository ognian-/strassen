# Plan 5 Phase 6 engineering re-review — round 12

Review ID: `P5A-P6-ENG-12`  
Reviewer: `/root/phase6_eng_round12`  
Role: `engineering`  
Deliverable: `P5A-CLASSIFICATION-ASSEMBLIES`  
Outcome: **NOT CLEAR**  
Counts: 0 blockers, 1 major, 0 minors  
Findings: `P5A6-ENG-013`  
Closes: `P5A6-ENG-012`

## Disposition

`P5A6-ENG-012` is resolved. Independent normal and optimized integrated
schedules raised one pre-created fatal object after the real exact named
recovery-continuity check, then changed the retained state while forcing the
remaining bounded replacement attempts to fail. A same-inode content change
was detected through complete-snapshot and exact byte-plus-EOF revalidation;
the stale owned name was discarded and retention rotated to one current,
exact, original-mode fallback. Replacing the retained name with a different
inode left that replacement entry untouched and likewise rotated retention to
a separately verified exact fallback. Both schedules stopped at exactly three
attempts, propagated the identical fatal object with a truthful note naming
the current fallback, and preserved the control entry.

The no-safe-state schedules also passed in normal and optimized Python. After
every retained and current candidate was invalidated, the externally visible
`_CachedRecoveryFailure` had the exact pre-created deferred object as its
direct cause for both `KeyboardInterrupt` and an ordinary `Exception` case,
carried the original publication-transaction context note, bounded recovery
at three attempts, made no stale exact-state claim, and left no owned recovery
name.

A distinct name-removal consistency race remains in the cleanup primitive.
This opens `P5A6-ENG-013`, so Phase 6 remains engineering-unclear.

## Finding

- `P5A6-ENG-013` (major): `_discard_owned_recovery_artifact` can remove a
  replacement directory entry after checking a different, writer-owned inode.

  The helper first obtains `_directory_entry_status(recovery_name)` and accepts
  the entry when its device/inode pair equals `expected_identity`. It then
  performs a separate `os.unlink(recovery_name, dir_fd=directory_fd)`. The
  removal operation is not conditional on the identity observed by the prior
  status call. If the directory entry is replaced between those operations,
  the unlink applies to the replacement entry rather than the inode whose
  ownership was checked. The following absence check cannot distinguish that
  schedule, so the helper returns `True` and reports successful owned cleanup.

  I reproduced this first at the cleanup primitive and then through the full
  cached-rollback path in both normal and optimized Python. In the integrated
  schedule, attempt one raised a pre-created `KeyboardInterrupt` after exact
  named continuity and established the retained fallback. Attempt two changed
  that fallback in place, causing the real retained-state revalidation to
  reject it. Between the cleanup helper's accepted identity observation and
  its name removal, the fixture replaced the retained name with a separately
  created, different-inode entry. The helper removed the replacement and
  returned success. Recovery still bounded work at three attempts and rotated
  to another exact, mode-preserved fallback with truthful fatal provenance,
  but the independently created replacement entry's path, identity, and
  content were lost. Thus the ENG012 content/provenance repair is effective,
  while the documented identity-changed-entry preservation and ownership-safe
  cleanup claim is not true at the removal boundary.

## Required remediation

Use a deletion protocol that cannot remove a directory entry unless ownership
is established at the removal linearization point. If the available filesystem
interface cannot provide that conditional removal, adopt an explicit
non-destructive retention or quarantine protocol whose contract does not claim
conditional deletion. Do not rely on a status-then-unlink pair as an ownership
condition.

Add permanent normal and optimized integrated fixtures that replace a stale
retained recovery name specifically between the cleanup identity observation
and name removal. They must preserve the replacement entry's exact path,
identity, mode, and bytes; retain or rotate to demonstrably current exact old
state when available; keep attempt and cleanup work bounded; maintain truthful
fatal/recovery-failure provenance; and retain all ENG006–ENG012 schedules.

## Checks completed

The reviewed checkpoint exactly matched the independently recomputed starting
hashes. `python p5_phase6_checks.py` and `python -O p5_phase6_checks.py` both
passed, including deterministic report reconstruction, frozen hashes,
lifecycle mutations, the retained ENG006–ENG011 matrix, the new ENG012
same-inode mutation and different-inode replacement cases, and both no-safe
cause-provenance cases. Independent focused ENG012 schedules passed in normal
and optimized Python. The decisive primitive and integrated
status-to-name-removal race schedules reproduced `P5A6-ENG-013` in both modes.
No further redundant long gates were run after the major was established.

The reviewed writer, contract, Phase-6 checker, central validator, status,
review registry, and finding ledger hashes were respectively
`362ef113491e58f68cb281258bc03f2a18866eb7b7fdc718075b211846166f9b`,
`72d76ae88fb4e1189dbc61a9cfc66ea27a37ac03c15972ff3bec88e63a3f2375`,
`c90649aca07de3ef46dbd18d90b05e490b4830d481c8e073271423a1705783e2`,
`de5a2fa725dbd3ef875407369ef7d2134beed199ed46b4396e208d9d390c4d52`,
`8fe5efa43773543541af9a36f93e38015e28ff3d950c83dadc556feff7319bc3`,
`cd9298cd5465d2b3ef31d29fe2d296f4580ed4174dfd433695f30a9b8623ab61`,
and
`a27841504df29a4f7dc60fedae6fffbc69a66bc895e42341fcdaeeb66815f368`.
The Plan-5 and ENG11 memo hashes were
`9657d6add2c1603989c1742daa08e8b492700f7a3f970052a5f367442ab564a1`
and
`f69537cb0c4b869c07bbf057e0dfa892fd010e1aa0bd7d319710262e2c367d72`.
The frozen classification report, coverage ledger, withdrawn provisional
aggregate, and GF(2) certificate retained hashes
`98a22b7b3d769980726a8cb8c98722c2d1f403b39ddb78314dd4f86820d0b637`,
`31f4901fa73da807e55ee5104e514e1f1f0330b4d853a4d1222d89fc495fc2e6`,
`012fb5cbb2089a5f7d2e9d9308b97777babd047f638dd60417d140c50cb2b293`,
and
`af37b05f4e3caf8b386c5d8fa59d21c3a5d95bb1a56c7a7c414acd208ff58720`.

The unsigned lifecycle was exact at review start: ENG11 was registered
`not_clear`; events 76/77 closed `P5A6-ENG-011` and opened sole finding
`P5A6-ENG-012`; Phase 6 was `in_progress` with empty evidence/review IDs and
null waiver; Phase 7 was `pending` with empty artifacts, evidence, and review
IDs; future final IDs were `P5A-P6-MATH-3`, `P5A-P6-CERT-3`, and
`P5A-P6-ENG-12`; and no premature ENG12 review record or status artifact
existed. This memo closes ENG012 but does not authorize Phase-6 completion
while ENG013 remains unresolved.
