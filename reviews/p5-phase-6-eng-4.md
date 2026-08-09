# Plan 5 Phase 6 engineering review — round 4

Review ID: `P5A-P6-ENG-4`  
Reviewer: `/root/phase6_eng_review4`  
Role: `engineering`  
Deliverable: `P5A-CLASSIFICATION-ASSEMBLIES`  
Outcome: **CLEAR**  
Counts: 0 blockers, 0 majors, 0 minors  
Findings: none  
Closes: `P5A6-ENG-001`, `P5A6-ENG-002`, `P5A6-ENG-003`,
`P5A6-ENG-004`, `P5A6-ENG-005`

## Independent disposition

The current Phase-6 candidate is engineering-clear. I inspected the complete
current implementations and the three preceding engineering reviews, then ran
the bounded writer matrix and a separate temporary-directory parent-relocation
probe in normal and optimized Python. No new finding was opened. This review
closes exactly the five engineering findings above and no other finding.

## Finding closure

- `P5A6-ENG-001` is closed. `classification_common.py` admits one bounded
  regular nonsymlink descriptor snapshot and reconciles device, inode, size,
  mtime, and ctime before and after reading and against the final pathname.
  Parsing and SHA-256 use those same admitted bytes. `gf2_exhaustion.py`
  retains the opened certificate identity, hashes the streamed bytes, checks
  exact EOF, and performs the same post-read descriptor/path reconciliation.
  Filesystem read and metadata failures are normalized to the modules'
  declared errors. The committed normal/optimized mutation coverage retains
  same-inode changes after the first JSON chunk, certificate header, and first
  certificate record, along with the earlier structural certificate cases.

- `P5A6-ENG-002` is closed. The JSON writer canonicalizes and enforces the
  byte cap before filesystem access, requires an exact named path and real
  nonsymlink parent, rejects nonregular destinations, completely writes and
  flushes an exclusive same-directory regular temporary, and publishes by a
  create-only hard link or event-reconciled atomic replacement. The focused
  matrix passed fresh/existing writes, symlink and nonregular destinations,
  parent substitution, short and failed writes, interruption, directory-flush
  failures, rollback, cleanup, and byte-for-byte report/coverage regeneration.
  It left no `.p5-phase6-*` entry.

- `P5A6-ENG-003` is closed. `plan-5.md` occurs exactly once in both the exact
  checker artifact tuple and the Phase-6 lifecycle artifact list, and its
  current SHA-256 equals the checker's pinned
  `9657d6add2c1603989c1742daa08e8b492700f7a3f970052a5f367442ab564a1`.
  The checker binds the corrected 1,296-map/order-36 statements, their
  negative 2,592/full-ambient counterparts, the Section-13 dispositions, and
  prohibited stale formulations. Omission and replacement of the plan entry
  are explicit lifecycle rejection cases.

- `P5A6-ENG-004` is closed. Existing-output installation runs with a
  fail-closed parent event watch and accepts only the matched temporary-name
  `MOVED_FROM` / destination-name `MOVED_TO` pair. Destination name changes
  and same-inode content changes injected from inside the replacement
  boundary are detected, the previous or intervening bytes are recovered as
  appropriate, and unrelated files are preserved. Rollback-link removal
  errors and removal no-ops both make the operation fail, restore the prior
  artifact, and leave no internal link; they cannot be reported as success.

- `P5A6-ENG-005` is closed. Fresh publication now opens the same event watch
  before its create-only link and repeatedly reconciles the requested parent
  pathname with the opened directory before linking, through flush and
  temporary cleanup, after event reconciliation, and after watch closure. In
  my separate callback probe, the verified parent was renamed during
  `os.link` and a replacement directory was created at the requested path.
  Normal and optimized execution both raised `AssemblyError`; `result.json`
  was absent from both the replacement requested directory and the renamed
  original directory, unrelated files in both directories were byte-exact,
  and the complete container had no `.p5-phase6-*` name.

## Lifecycle

Direct strict-JSON inspection found `P5A-CLASSIFICATION-ASSEMBLIES` exactly
`in_progress`, with empty evidence and review IDs and no waiver. It found
`P5A-INTEGRATION` exactly `pending`, with empty artifacts, evidence, and
review IDs and no waiver. This memo does not change either lifecycle record or
start Phase 7.

## Commands and results

Commands executed by this reviewer:

```text
python -c '... c._atomic_writer_mutations(report, coverage) ...'
  PASS; FOCUSED WRITER NORMAL PASS
python -O -c '... c._atomic_writer_mutations(report, coverage) ...'
  PASS; FOCUSED WRITER OPTIMIZED PASS
python - <<'PY'  # independent fresh-parent relocation callback
  PASS; OWN FRESH-PARENT RELOCATION PASS
python -O - <<'PY'  # the same independent callback probe
  PASS; OWN FRESH-PARENT RELOCATION PASS
python - <<'PY'  # strict implementation_status.json lifecycle inspection
  PASS; LIFECYCLE PASS phase6=in_progress phase7=pending plan_count=1
sha256sum <the frozen files listed below>
  PASS; every digest matched the exact values below
```

The first draft of the independent callback probe looked for the old unrelated
file through the newly created replacement pathname and therefore exited with
`FileNotFoundError`. That was a probe-path bookkeeping error: after checking
the file through the renamed-original pathname, the unchanged probe operation
passed in both modes with all required postconditions above.

The implementer/root verification record, used here only as corroboration and
not represented as commands run by this reviewer, reports PASS for
`python p5_phase6_checks.py`, `python -O p5_phase6_checks.py`,
`python validate_claims.py`, and `python -O validate_claims.py`. The two
focused helper executions above independently reran the complete committed
writer mutation group in both modes.

## Frozen candidate hashes

```text
9657d6add2c1603989c1742daa08e8b492700f7a3f970052a5f367442ab564a1  plan-5.md
e6944fd73834074c9d4600d2a2cdbd83012e420c3c1d319027e0c4e0326a5909  reviews/p5-phase-6-eng-1.md
5a04a5ebe4d654fc864ec6f4559b9f960cd7b0c049d11fc9f64f3f8230718d33  reviews/p5-phase-6-eng-2.md
483d577ac9c4afa28c8f734faa9c9e8b198939e98d0dfce685cab31c6f08105f  reviews/p5-phase-6-eng-3.md
ee6378c0321fc458f00dbc1c67a20fc3b52d9485c823c745b547e52723cbd1db  classification_common.py
ece67d08a5b59b4508d99ca41fc515df1b309de6ad35e3e6f25a53709dec3d26  gf2_exhaustion.py
af37b05f4e3caf8b386c5d8fa59d21c3a5d95bb1a56c7a7c414acd208ff58720  gf2_exhaustion_certificate.bin
6f18a0280c10f28384f67753d66a1bf1b865cf49bb6f3680a769b97720817049  classification_assemblies.py
40b3136a3624cd932b438978a303b972e05463dc9426b32f737d3c8c5cae9dba  classification_assemblies.md
31f4901fa73da807e55ee5104e514e1f1f0330b4d853a4d1222d89fc495fc2e6  classification_coverage.json
4b71c6d7f8f1d40f80145253dd3e91b7d1e32bb4f061782049b7c86be076702e  p5_phase6_checks.py
98a22b7b3d769980726a8cb8c98722c2d1f403b39ddb78314dd4f86820d0b637  evidence/p5-phase-6-classification-assemblies.json
abdb95f414055454d6f52dfbe342703c105353522d99a8e6227c6ab57cbed5a0  implementation_status.json
6fd4bf0449ee4e5072c137cec0812ce5543c1efc7855763a9c8d841c92d3d2e6  validate_claims.py
56af65d48d8d7ba2cef96a007132ebf263094ecb6d8a5913081d958f31337e5d  verify_all.py
```

## Proposed central review record

```json
{
  "id": "P5A-P6-ENG-4",
  "phase": 6,
  "role": "engineering",
  "reviewer": "/root/phase6_eng_review4",
  "outcome": "clear",
  "counts": {"blockers": 0, "majors": 0, "minors": 0},
  "reviewed_deliverables": ["P5A-CLASSIFICATION-ASSEMBLIES"],
  "findings": [],
  "closes": [
    "P5A6-ENG-001",
    "P5A6-ENG-002",
    "P5A6-ENG-003",
    "P5A6-ENG-004",
    "P5A6-ENG-005"
  ]
}
```

`P5A-P6-ENG-4` grants the engineering-clear disposition for this exact
unsigned Phase-6 candidate. Registration and any later lifecycle transition
remain separate work.
