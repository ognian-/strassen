# Plan 5 Phase 6 engineering re-review — round 16

Review ID: `P5A-P6-ENG-16`  
Reviewer: `/root/phase6_eng_round16`  
Role: `engineering`  
Deliverable: `P5A-CLASSIFICATION-ASSEMBLIES`  
Outcome: **CLEAR**  
Counts: 0 blockers, 0 majors, 0 minors  
Findings: none  
Closes: `P5A6-ENG-016`

## Disposition

`P5A6-ENG-016` is resolved. Each provisional payload read now captures the
precise count passed to `os.read` and accepts only a nonempty exact `bytes`
result whose length is no greater than that per-call count. Positive short
reads remain valid progress. The loop must consume exactly the stable opened
size, and a separate one-byte read must then return true EOF. Only after those
conditions, an exact total byte-count check, and matching opened/named regular-
file snapshots before and after the read can SHA-256 construction occur.

I independently reproduced the former decisive shape with a stable 100,000-
byte regular file. On every attempt the first call requested 65,536 bytes and
the read interface returned 65,537 bytes—larger than the request but still
smaller than the total remaining size. Normal and optimized Python both
stopped after exactly three inspection attempts, classified the name as
bounded-uninspectable, and emitted neither the real digest nor a fabricated
digest. The permanent helper and integrated temporary/recovery fixtures use
the same stricter boundary and passed in both modes.

The complete independent helper matrix also covered an empty file; correct and
unknown/wrong expected identities; sound positive short reads; early EOF; a
phantom byte at the separate EOF probe; `bytearray`, `memoryview`, and a
`bytes` subclass; read `OSError` and fatal read exceptions; open and name
faults; before/after name and snapshot races; a size above the cap without a
read; a negative impossible mocked size; absence; and a nonregular name. The
empty and sound short-read cases reported their real stable digests. Every
malformed, racing, over-cap, or impossible regular-file case was retried no
more than three times and reported no digest. A fatal thrown by the inspection
itself was likewise converted into a three-attempt uninspectable annotation
without replacing the original transaction error or its direct cause.

Independent full-path fixtures reached both provisional name sites. In the
fresh path, an injected post-open/pre-`fstat` `OSError` left a stable mode-0604
100,000-byte replacement at the temporary name. Overlong reads produced no
digest, while honest short-progress reads produced the replacement's exact
SHA-256. In both cases the output remained absent, the original `OSError`
remained the direct cause, and the replacement and unrelated entry retained
their exact identities, modes, and bytes. In cached recovery, a pre-created
fatal interrupted the first recovery candidate before identity promotion and
left a stable mode-0604 replacement. The same three overlong attempts emitted
no digest, a later candidate restored the exact old destination bytes and
mode, and the identical fatal object propagated with the complete provisional
account. A separate three-attempt no-safe schedule preserved the fatal as the
direct cause of `_CachedRecoveryFailure`, retained the first provisional and
both identity-changed untrusted recovery entries, left their identities,
modes, and bytes exact, and made no pathname-deletion call.

The official writer matrix continues to cover the eight retained-artifact
ledger roles, immutable device/inode/mode/size/SHA snapshots, successful
fresh-alias and existing-output publication, exact restoration, same-inode
repair and reuse, repair-reopen and terminal identity changes, deferred-fatal
fallback and no-safe outcomes, bounded inspection failures, parent/name/event
races, and every ENG006–ENG015 regression. Source and AST inspection confirm
that the writer remains deletion-free: it has no `unlink`, `remove`, `rmdir`,
or `.bak` path. Its only pathname publication operations are one hard link and
two atomic replacements.

No engineering finding remains open after closing `P5A6-ENG-016`. This review
therefore clears the engineering role for the unchanged Phase-6 candidate.

## Checks completed

The reviewed checkpoint exactly matched every supplied starting hash. The
following commands all passed:

- `python p5_phase6_checks.py`
- `python -O p5_phase6_checks.py`
- `python p5_phase3_checks.py`
- `python -O p5_phase3_checks.py`
- `python p5_phase4_checks.py`
- `python -O p5_phase4_checks.py`
- `python p5_phase5_checks.py`
- `python -O p5_phase5_checks.py`
- `python validate_claims.py`
- `python -O validate_claims.py`

Normal and optimized in-memory reconstruction independently reproduced the
frozen classification report and coverage ledger byte-for-byte, with hashes
`98a22b7b3d769980726a8cb8c98722c2d1f403b39ddb78314dd4f86820d0b637`
and
`31f4901fa73da807e55ee5104e514e1f1f0330b4d853a4d1222d89fc495fc2e6`.
The official normal and optimized Phase-6 gates passed all certificate,
action/tangent/K3,3, rational/finite, N3, exact-taxonomy, lifecycle, schema,
hostile-JSON, and atomic-writer mutation groups.

In-memory compilation passed at normal and optimized compile levels for all 86
root Python files. All 39 workspace JSON files parsed. `git diff --check`
passed. No `.p5-phase6-*`, `.restore`, or `.bak` file leaked outside ephemeral
test directories. Rechecking after all independent and official probes showed
that every reviewed byte remained unchanged.

The writer, frozen publication contract, Phase-6 checker, central validator,
status, review registry, finding ledger, and ENG15 memo hashes were
respectively
`d02c6ea39ac8d7c5c0712b2a8f0fb12e4ce57599341d9e8eb056e15bcda1b1ec`,
`207310108823aca322dd12335b008d36a3cc0777afceb989bf00ae27433d5a0b`,
`163e3da65e4bec46bc09e35ed5e39e1947f0dd5c812d2d13de2ab97a9fd0750a`,
`d980664f3284d3c1693adae0cb4b1377965fb034b595f537d6aaf5dab5b8c3d3`,
`2c44ce7d7902db3717364a565e47790119878dae5d37fe0418050f9c376e87ec`,
`f4a6d12c5bcc068d3530cbbea31c1b957059190c437fb05b7f1d8547ef54f017`,
`b66e401931f7f172eb22e935a0de531ebd5c7d31dd97c28df86ff829ecb4ca2b`,
and
`c5aad36576e10f9135ac026266ab61b0b4167db87410c74766f7b66a7e564e9f`.
The Plan-5, frozen report, coverage ledger, historical withdrawn aggregate,
and GF(2) certificate hashes remained
`9657d6add2c1603989c1742daa08e8b492700f7a3f970052a5f367442ab564a1`,
`98a22b7b3d769980726a8cb8c98722c2d1f403b39ddb78314dd4f86820d0b637`,
`31f4901fa73da807e55ee5104e514e1f1f0330b4d853a4d1222d89fc495fc2e6`,
`012fb5cbb2089a5f7d2e9d9308b97777babd047f638dd60417d140c50cb2b293`,
and
`af37b05f4e3caf8b386c5d8fa59d21c3a5d95bb1a56c7a7c414acd208ff58720`.

The unsigned lifecycle was exact and untouched at review time. ENG15 was
registered `not_clear`; finding events 84/85 closed `P5A6-ENG-015` and opened
the sole remaining `P5A6-ENG-016`; Phase 6 was `in_progress` with empty
evidence and review IDs and a null waiver; Phase 7 was `pending` with empty
artifacts, evidence, and review IDs; and the future final review IDs were
`P5A-P6-MATH-3`, `P5A-P6-CERT-3`, and `P5A-P6-ENG-16`. No premature ENG16
review record, closure event, Phase-6 completion, or Phase-7 transition existed.
This memo closes ENG016 for subsequent registration; it does not itself mutate
the registries, status, aggregate evidence, or Phase 7.
