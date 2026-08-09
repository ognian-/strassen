# Plan 5 Phase 6 engineering re-review — round 14

Review ID: `P5A-P6-ENG-14`  
Reviewer: `/root/phase6_eng_round14`  
Role: `engineering`  
Deliverable: `P5A-CLASSIFICATION-ASSEMBLIES`  
Outcome: **NOT CLEAR**  
Counts: 0 blockers, 1 major, 0 minors  
Findings: `P5A6-ENG-015`  
Closes: `P5A6-ENG-014`

## Disposition

`P5A6-ENG-014` is resolved. The fresh writer records the selected temporary
name immediately after its successful exclusive open and before its first
`fstat`. Cached recovery likewise inserts every successfully created
`.restore` name into the provisional map before `fstat`, writing, mode change,
flush, or readback. Neither path claims ownership at that point. A temporary
identity is captured only from the descriptor, and a recovery candidate is
promoted to the owned map only after the descriptor and descriptor-relative
name have matching complete regular-file snapshots.

The new inspector reopens without following symlinks, uses only stat/open/read
operations, compares opened and named snapshots before and after its bounded
read, classifies absent and identity-changed names, and converts inspection
exceptions—including fatal `BaseException` objects—into an uninspectable
result after exactly three attempts. Independent normal and optimized probes
confirmed stable readable, absent, nonregular, replaced, changing-on-every-
attempt, and repeatedly uninspectable states. Full fresh and cached-recovery
probes also confirmed preservation of the original `OSError` cause or the
identical pre-created fatal object; later exact restoration; the no-safe
`_CachedRecoveryFailure` with that fatal as its direct cause; exact preservation
of unrelated and untrusted names; and the complete current identities, modes,
sizes, and digests under ordinary reads. The source remains deletion-free and
the acceptance ledger accounts for every surviving internal name by an exact
role and immutable device/inode/mode/size/SHA-256 snapshot.

The inspector does not, however, establish that the bytes it hashes have the
stable size it reports. This distinct defect opens `P5A6-ENG-015`, so Phase 6
remains engineering-unclear.

## Finding

- `P5A6-ENG-015` (major): provisional inspection can certify and report a
  false SHA-256 for a stable regular artifact because read length is not bound
  to the stable stat size.

  `_inspect_provisional_artifact_once` reads chunks until `os.read` returns
  empty and checks only that the accumulated length does not exceed the global
  cap. It then verifies stable opened/named snapshots, but never requires
  `len(payload) == opened_before.st_size` (or the equivalent final size) and
  never performs an exact extra-byte EOF probe after consuming that size.
  Stable metadata therefore cannot detect a short or overlong result returned
  by the read interface itself.

  I reproduced the gap independently in normal and optimized Python. With a
  stable 20-byte regular file and an expected matching device/inode, a patched
  first read returned early EOF. The helper classified the artifact as
  `provisional-verified-current`, reported `size=20`, but emitted the empty
  digest
  `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`
  instead of the file's actual digest
  `0cae70931bb30ab2e6ae07ffd38ea0783a66bb12af0328f4bf4b816da3ce5285`.
  Conversely, a five-byte stable file whose EOF read returned one phantom
  byte was accepted as verified-current with `size=5` and the digest of the
  six-byte value (`EXACTX`),
  `fe859cc37d1729b290f55bc709f6037f258cee418905b5bc37d0fa11f8a84842`,
  rather than the digest of the five-byte file.

  The same defect is externally visible through the full post-open/pre-`fstat`
  failure path. An injected `OSError` replaced the just-created temporary name
  with an exact 28-byte, mode-0604 untrusted inode before identity capture;
  provisional inspection then received early EOF. The resulting failure note
  preserved the correct path, device, inode, mode, and size and did not claim
  writer ownership, but reported the empty digest rather than the replacement's
  actual digest
  `005b87d84faf6184558d18869e18015a377423d9717331c3ca3b81cc1d05a4d8`.
  The original `OSError` remained the direct cause, and the replacement and
  unrelated control bytes remained exact in both modes, isolating the false
  digest as the failure.

  This contradicts the contract that a readable provisional artifact receives
  its exact current SHA-256 and undermines a ledger intended to reject mutated
  survivors. It is also inconsistent with this same checker’s hostile
  canonical-readback fixtures, which already require rejection of both an
  early empty read and an extra byte at EOF. The provisional fixtures exercise
  name races and inspection exceptions but omit those two decisive read-shape
  cases.

## Required remediation

For a regular provisional artifact, bind the read to the stable descriptor
size: reject a size above the cap, read exactly that many bytes with forward
progress, require a separate one-byte EOF probe to return empty, and retain the
opened/named complete-snapshot comparisons around the operation. Equivalently,
a through-EOF loop must at minimum require the accumulated byte count to equal
the stable size and reject any extra byte. Any mismatch must remain
uninspectable and bounded; it must never produce a verified-current or
observed-unverified digest.

Add permanent normal and optimized fixtures for early EOF and a phantom byte
after EOF at the helper boundary and through both post-open temporary and
recovery diagnostics. Require the exact real digest when reads are sound,
bounded uninspectable classification when they are not, preservation of the
original recoverable/fatal exception contract, and final-ledger rejection of
every false digest, mutated survivor, or unregistered internal name. Retain
all ENG006–ENG014 race, recovery, no-deletion, and lifecycle fixtures.

## Checks completed

The reviewed checkpoint exactly matched every supplied starting hash.
`python p5_phase6_checks.py` and `python -O p5_phase6_checks.py` both passed,
including deterministic report/coverage reconstruction, frozen hashes,
lifecycle mutations, all ENG006–ENG014 schedules, and the final eight-role
retained-artifact audit. `python validate_claims.py` and its optimized mode
both passed. Plan-5 Phase 3, Phase 4, and Phase 5 checks passed independently
in normal and optimized modes. The independent ENG14 focused/adversarial
matrix passed in both modes before the early-EOF and extra-EOF probes
reproduced `P5A6-ENG-015` in both modes.

Static AST and source inspection found no `unlink`, `remove`, `rmdir`, `.bak`,
or other pathname-deletion path in the writer; only the intended hard-link
publication and two atomic replacements remain. JSON syntax, `git diff
--check`, and workspace leak checks passed. No `.p5-phase6-*`, `.restore`, or
`.bak` entry survived outside temporary test directories. The reviewed hashes
did not change during testing.

The writer, contract, Phase-6 checker, central validator, status, review
registry, finding ledger, and ENG13 memo hashes were respectively
`d057f621d2cbc82737b2a3d2bb7bf65b387d6709753129684eb4ff6768bfd396`,
`4b23b09f448849c62efee0706ead032b1eeea74870bbbe3563358df499a0b1df`,
`43285d8bb6ef2012c29359c4fd4129ff5988a196e5c594f26bfeedac5e5d6ea3`,
`e6d496cfe7194adb6b48d96d7c8e87b60e77599bf7f0e0fcc5b48b3d063d2695`,
`de9ff93548648ee371dc07b79e7722bc2f6e3b6b6223a6d617fd892ec9be637d`,
`db3cb6c3564101d9582c55b83867e43794b50969d2b0d4d51d87899268fb31fb`,
`4c1c4317ef3909caeaff873007b2d8fa39758802482c693813a2e684f282765c`,
and
`9f17d24d96df6a8c4c88300d3c22d2db8d0a32a7dad35b461ee4aa4d58cb1fab`.
The Plan-5, frozen classification report, coverage ledger, withdrawn
aggregate, and GF(2) certificate hashes were
`9657d6add2c1603989c1742daa08e8b492700f7a3f970052a5f367442ab564a1`,
`98a22b7b3d769980726a8cb8c98722c2d1f403b39ddb78314dd4f86820d0b637`,
`31f4901fa73da807e55ee5104e514e1f1f0330b4d853a4d1222d89fc495fc2e6`,
`012fb5cbb2089a5f7d2e9d9308b97777babd047f638dd60417d140c50cb2b293`,
and
`af37b05f4e3caf8b386c5d8fa59d21c3a5d95bb1a56c7a7c414acd208ff58720`.

The unsigned lifecycle was exact at review start: ENG13 was registered
`not_clear`; events 80/81 closed `P5A6-ENG-013` and opened sole finding
`P5A6-ENG-014`; Phase 6 was `in_progress` with empty evidence/review IDs and
null waiver; Phase 7 was `pending` with empty artifacts, evidence, and review
IDs; future final IDs were `P5A-P6-MATH-3`, `P5A-P6-CERT-3`, and
`P5A-P6-ENG-14`; and no premature ENG14 review record or status artifact
existed. This memo closes ENG014 but does not authorize Phase-6 completion
while ENG015 remains unresolved.
