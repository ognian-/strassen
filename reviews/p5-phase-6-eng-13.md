# Plan 5 Phase 6 engineering re-review — round 13

Review ID: `P5A-P6-ENG-13`  
Reviewer: `/root/phase6_eng_round13`  
Role: `engineering`  
Deliverable: `P5A-CLASSIFICATION-ASSEMBLIES`  
Outcome: **NOT CLEAR**  
Counts: 0 blockers, 1 major, 0 minors  
Findings: `P5A6-ENG-014`  
Closes: `P5A6-ENG-013`

## Disposition

`P5A6-ENG-013` is resolved. I independently executed the normal and optimized
integrated schedule at the former owned-observation/removal boundary. After
the real `_observe_recovery_artifact` accepted the expected writer inode, the
fixture replaced that name with a pre-created different inode before repair.
The repair reopen rejected the changed identity before its first write; the
replacement retained its exact path, device/inode, mode, and bytes; recovery
stopped at exactly three attempts; and a distinct exact original-mode fallback
survived. The identical pre-created `KeyboardInterrupt` propagated with a note
that named the exact fallback and the untouched untrusted entry. The control
entry was unchanged and the writer performed no deletion.

The retained same-inode repair/reuse schedules, identity changes at the repair
reopen and terminal audit, both no-safe terminal cause schedules, and successful
recovery-name consumption also passed in both interpreter modes. Static AST and
source inspection found only the intended `os.link` publication and two
`os.replace` publication/restoration calls in the writer: there is no
`unlink`, `remove`, backup-name, or `.bak` path. Fresh publication retains one
same-inode exact committed alias, existing-output publication pins and caches
the old bytes without a backup pathname, and the permanent fixture ledger
records retained artifacts by role, device/inode, mode, size, and SHA-256 while
rejecting changed or unclassified recovery entries.

A distinct gap exists before a newly created temporary or recovery name enters
that ledger. This opens `P5A6-ENG-014`, so Phase 6 remains engineering-unclear.

## Finding

- `P5A6-ENG-014` (major): an exclusive internal name can survive a failure
  between successful `os.open(..., O_CREAT | O_EXCL, ...)` and the first
  successful `os.fstat`, without any runtime classification or ledger entry.

  In `_write_json`, `temporary_name` is assigned after the exclusive open, but
  `temporary_identity` is assigned only after `os.fstat` succeeds. If that
  `fstat` raises, `annotate_retained_temporary` returns immediately because the
  identity is still `None`. The mode-0600 writer-created `.tmp` remains, while
  the raised `AssemblyError` contains no note naming or classifying it.

  The cached-recovery path has the same gap. `_restore_cached_rollback` assigns
  `restore_name`, then calls `os.fstat`, and inserts the name into
  `recovery_records` only afterward. A failure at that `fstat` closes the
  descriptor, but `restore_identity` remains `None`, so neither per-attempt
  cleanup nor the terminal audit visits the surviving `.restore` name.

  I reproduced both paths independently in normal and optimized Python. The
  fresh-path fixture made the first regular-file `fstat` fail after the real
  exclusive open: one mode-0600, zero-byte `.tmp` survived and the exception
  had no notes. The full cached-rollback fixture forced a failure after the new
  candidate replaced an existing destination, then raised one pre-created
  `KeyboardInterrupt` from the first recovery file's `fstat`. A later bounded
  attempt restored the exact old bytes and original mode, the identical fatal
  object propagated, and the unrelated control remained exact; nevertheless,
  one mode-0600, zero-byte `.restore` survived. Its name was absent from the
  fatal's sole terminal note, whose artifact lists were empty. Thus the
  restoration and fatal semantics were sound, but the exceptional-artifact
  account was incomplete.

  This contradicts the contract's statement that every exclusive `.restore`
  name is recorded immediately after creation. The acceptance ledger cannot
  reject or hash an artifact it never registers, and its current fixtures do
  not exercise either post-open/pre-identity-capture boundary.

## Required remediation

Record every successfully created candidate name before any fallible identity
capture. The provisional record may explicitly have an unknown identity; it
must not claim writer ownership until a descriptor/name identity comparison
succeeds. On every exit, re-inspect each provisional name descriptor-relatively
and classify it as verified writer-owned, untouched untrusted, absent, or
uninspectable. Include role, current identity when available, mode, size, and an
exact SHA-256 when readable; never silently drop an unverified created name.

Add permanent normal and optimized fixtures for both `.tmp` and `.restore`
creation boundaries. Cover recoverable `OSError` and fatal `BaseException`, a
name replacement before cleanup, repeated inspection failure, later successful
restoration, and no-safe terminal failure. Each fixture must preserve unrelated
and untrusted entries, keep work bounded, preserve the original fatal/cause
contract, perform no deletion, and require the final role/identity/mode/size/SHA
ledger to reject every mutation and every surviving unregistered internal name.

## Checks completed

The reviewed checkpoint exactly matched all supplied starting hashes. Both
`python p5_phase6_checks.py` and `python -O p5_phase6_checks.py` passed,
including deterministic report reconstruction, frozen hashes, lifecycle
mutations, the ENG006–ENG013 recovery matrix, and the final retained-artifact
audit. Both `python validate_claims.py` modes passed. Plan-5 Phase 3, Phase 4,
and Phase 5 checks passed independently in normal and optimized modes. JSON
syntax checks passed for status, review, finding, and aggregate records; report
and coverage regeneration remained byte-exact through the Phase-6 gate; the
reviewed hashes did not change during testing; and no `.p5-phase6-*`, `.restore`,
or `.bak` file leaked into the workspace. The focused post-open/pre-`fstat`
temporary, recoverable-recovery, and fatal-recovery schedules reproduced
`P5A6-ENG-014` in both modes.

The reviewed writer, contract, Phase-6 checker, central validator, status,
review registry, finding ledger, and ENG12 memo hashes were respectively
`6e282f4dc148c5d8a0ec8aea38bade34ec5a94c0c72aab5a96141ffcf5c6e366`,
`6a2279fdb8842c673c96e850a0966db4a86fdb9fcce731373e14c2cbe4097545`,
`717a256808e053b94510dde5da22cd2f83efe8a9125cb754262fc52b70086814`,
`4b1f2d798f6c218950689600fc6786c29b78abe252db56caebcb28005bbd7048`,
`212b90c6d1467c1e5cdb7b73f1888152ec47a3a817078717cedff6720bdf1a5a`,
`abbab21b131b0e7ffb8d3b3bf97ed7e264fb1dd77e819812ab27e666b9c9efe7`,
`155e47dbf2cae3327667528a359c1cb8b4bc27c6b0eac347a1ef874e1ae150b4`,
and
`5f6052397057403db17527f796e3d72eb88bc45a6db9905d9d0349dbfa710a72`.
The Plan-5, frozen classification report, coverage ledger, withdrawn
provisional aggregate, and GF(2) certificate hashes were
`9657d6add2c1603989c1742daa08e8b492700f7a3f970052a5f367442ab564a1`,
`98a22b7b3d769980726a8cb8c98722c2d1f403b39ddb78314dd4f86820d0b637`,
`31f4901fa73da807e55ee5104e514e1f1f0330b4d853a4d1222d89fc495fc2e6`,
`012fb5cbb2089a5f7d2e9d9308b97777babd047f638dd60417d140c50cb2b293`,
and
`af37b05f4e3caf8b386c5d8fa59d21c3a5d95bb1a56c7a7c414acd208ff58720`.

The unsigned lifecycle was exact at review start: ENG12 was registered
`not_clear`; events 78/79 closed `P5A6-ENG-012` and opened sole finding
`P5A6-ENG-013`; Phase 6 was `in_progress` with empty evidence/review IDs and
null waiver; Phase 7 was `pending` with empty artifacts, evidence, and review
IDs; future final IDs were `P5A-P6-MATH-3`, `P5A-P6-CERT-3`, and
`P5A-P6-ENG-13`; and no premature ENG13 review record or status artifact
existed. This memo closes ENG013 but does not authorize Phase-6 completion
while ENG014 remains unresolved.
