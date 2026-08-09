# Plan 5 Phase 6 engineering re-review — round 10

Review ID: `P5A-P6-ENG-10`  
Reviewer: `/root/phase6_eng_round10`  
Role: `engineering`  
Deliverable: `P5A-CLASSIFICATION-ASSEMBLIES`  
Outcome: **NOT CLEAR**  
Counts: 0 blockers, 1 major, 0 minors  
Findings: `P5A6-ENG-011`  
Closes: `P5A6-ENG-010`

## Disposition

`P5A6-ENG-010` is resolved. Cached recovery now allocates its exclusive
recovery file read/write, writes the bounded cached old bytes, applies the old
mode, and flushes the regular file. Before publication it performs an exact
bounded readback of the cached bytes plus one EOF probe, brackets that readback
with complete regular-file snapshots, requires byte equality and snapshot
stability, and carries the verified final snapshot into the named
pre-replacement continuity check. After replacement it boundedly reopens and
verifies the installed old bytes. The recovery loop has an explicit cap of
three attempts.

Independent normal and optimized integrated schedules forced cached recovery
after rollback-link removal, then introduced one change (a) immediately after
the first recovery-file flush and (b) at the named pre-replacement continuity
boundary. Each disturbance was detected, the second attempt restored the
byte-identical old destination, the overall write rejected with its original
transaction error, unrelated entries were unchanged, and no internal name
remained. A separate terminal audit forced all three pre-replacement attempts
to fail: the first two owned names were removed and the third completely
verified, mode-preserving old-byte artifact was retained exactly as documented.

The fatal-exception cleanup path does not preserve the same rollback
postcondition. This distinct defect opens `P5A6-ENG-011`, so Phase 6 remains
engineering-unclear.

## Finding

- `P5A6-ENG-011` (major): a fatal exception after recovery verification can
  discard the only verified old-byte artifact and leave the failed candidate
  bytes installed.

  `_restore_cached_rollback` records a non-`AssemblyError`/non-`OSError` as
  `fatal_error`, but its cleanup retains a verified recovery file only on the
  third bounded attempt. On an earlier attempt it unlinks that writer-owned
  file and re-raises the fatal exception. The enclosing replacement rollback
  then converts it to `AssemblyError`. Thus the code both masks the fatal
  exception and deliberately deletes an already exact recovery artifact while
  the destination still names the failed new candidate.

  In independent normal and optimized integrated schedules, cached recovery
  was forced after the rollback link and pinned descriptor had been removed.
  The real named continuity check first confirmed the completely verified old
  recovery file; an immediately following `KeyboardInterrupt` then exercised
  the fatal path. Both operations rejected as `AssemblyError`, but the
  destination contained the canonical new candidate rather than its exact old
  bytes, and the verified old-byte recovery name had been deleted. Unrelated
  bytes were preserved and no internal name remained; those facts do not cure
  the loss of fail-closed rollback state.

## Required remediation

Defer fatal-exception propagation until the bounded recovery protocol has
restored the exact cached old bytes, or safely retain an already completely
verified old-byte artifact when restoration cannot finish. An earlier-attempt
fatal path must not delete that artifact merely because it is not attempt
three. Preserve the original fatal exception's propagation semantics after
rollback handling, and make any rollback/retention failure explicit without
silently accepting the candidate bytes.

Add permanent normal and optimized integrated fixtures at a boundary after
exact recovery readback and named continuity but before replacement. They must
verify fatal-exception propagation, exact-old restoration or safe verified
retention, preservation of unrelated entries, bounded work, and ownership-safe
cleanup. Retain the ENG006–ENG010 schedules, including one-time retry and final-
attempt retention cases.

## Checks completed

The two ENG010 one-time recovery schedules and the terminal-retention audit
passed independently in normal and optimized Python. The fatal-exception
schedule reproduced `P5A6-ENG-011` in both modes. `python
p5_phase6_checks.py` passed, as did normal and optimized bytecode compilation;
the current acceptance suite does not contain the decisive fatal recovery
schedule. Further long optimized acceptance and repository-wide validators
were not counted after the major was established.

The frozen classification report and coverage ledger retain hashes
`98a22b7b3d769980726a8cb8c98722c2d1f403b39ddb78314dd4f86820d0b637`
and `31f4901fa73da807e55ee5104e514e1f1f0330b4d853a4d1222d89fc495fc2e6`.
The reviewed writer, contract, and Phase-6 checker hashes were respectively
`92ff14190821e734bf4a310dc5444cc7373ebd77bc2fd22ebdad122b325e0598`,
`bdedd0fe0bc69a6ac0682731a90cbaca2927235ce1c05d69de5ba863db60c546`,
and `38c79f9c8c723cc74b82e1bde1ab912ca5cc2ff7effb6c84eff0fff5be6ae542`.

The unsigned lifecycle was internally consistent at review time: exactly
`P5A6-ENG-010` was open, Phase 6 was `in_progress` with empty evidence and
review IDs, and Phase 7 remained `pending`. This memo closes ENG010 but cannot
authorize Phase-6 completion while ENG011 remains unresolved.
