# Plan 5 Phase 2 engineering review — round 3

Review ID: `P5A-P2-ENG-3`  
Reviewer: `/root/phase2_eng_final_review`  
Deliverable: `P5A-PROP-SIGNATURE`  
Outcome: **CLEAR**  
Counts: 0 blockers, 0 majors, 0 minors

## Final disposition

The frozen Phase-2 candidate is engineering-clear. This review found no new
defect and closes exactly the five recorded engineering findings:

- `P5A2-ENG-001`
- `P5A2-ENG-002`
- `P5A2-ENG-003`
- `P5A2-ENG-004`
- `P5A2-ENG-005`

No other finding is closed or reopened by this review.

## Finding closure

- `P5A2-ENG-001` is closed. Report verification uses duplicate-rejecting
  JSON, bounded integer parsing, rejection of floats and nonfinite constants,
  bounded depth and node counts, and exact recursive key, shape, and scalar
  type matching. Boolean/integer substitutions, missing and extra keys,
  malformed encoding/JSON, and excessive numeric or structural inputs are
  rejected in normal and optimized execution.
- `P5A2-ENG-002` is closed. The report loader requires a regular non-symlink
  file, checks the opened descriptor again, limits both declared size and the
  actual read to 64 KiB plus the rejection byte, and normalizes inspection,
  open, read, UTF-8, and JSON failures to `Phase2VerificationError`. The exact
  byte boundary is accepted; oversized files, symlinks, directories, missing
  paths, and FIFOs are rejected without opening a FIFO reader.
- `P5A2-ENG-003` is closed. Evaluation-certificate and rewrite serialization
  reconstruct and revalidate the full expression/rewrite objects. The formal
  distribution inverse reconstructs the supplied rewrite before consuming
  it. Independent post-init hub-incidence corruption, certificate corruption,
  missing generator-witness, and malformed-provenance probes are rejected.
- `P5A2-ENG-004` is closed. Hub admission validates the complete body and
  canonicalizes one exact local shell. Exact side, label, producer, feed,
  companion, and augmented-witness checks normalize the reviewed malformed
  cases to `GadgetPropError`; post-init-corrupted bodies are not admitted.
- `P5A2-ENG-005` is closed. Validation is an occurrence-based iterative
  postorder pass whose hub step consumes the already validated child
  presentation instead of invoking the public hub constructor recursively.
  Repeated object references are traversed and charged per syntax occurrence.
  The explicit validation-work recurrence is checked before hub-bearing syntax
  is admitted and is exposed, with its ceiling, only in the v2 resource
  profile so the exact hub-free v1 profile remains unchanged.

## Independent engineering evidence

- `python p5_phase2_checks.py` and `python -O p5_phase2_checks.py` both ended
  with `P5 PHASE 2 CHECKS PASS`.
- `python phase4_checks.py` and `python -O phase4_checks.py` both ended with
  `PHASE 4 CHECKS PASS`; `phase4_checks.py` has no worktree diff.
- `python validate_claims.py` and `python -O validate_claims.py` both ended
  with `claims/status/manifest: PASS (14 live claims)`.
- `python -m compileall -q .`, `git diff --check`, and the supplemental
  `python verify_all.py --suite full --mode both` run passed.
- Independent normal/optimized depth probes constructed all 127 hub levels at
  the supported AST depth 128. The final profile was exactly 128 nodes, depth
  128, evaluation work 509, and validation work 1,017; level 128 was rejected.
  Prefix construction made 127 validator calls and 8,128 local-hub and
  presentation calls, within a deterministic quadratic bound. One subsequent
  root profile operation made exactly one validator call and 127 local hub and
  presentation calls, demonstrating one linear postorder pass.
- A shared hub used twice was checked twice, evaluated as two ordered
  occurrences, and reported five occurrence-expanded AST nodes and validation
  work 21. Thus object identity does not collapse validation or work charges.
- A separate sparse large-format fixture admitted evaluation work 999,949 and
  validation work 999,977. Adding the next parallel node would leave
  evaluation work at 999,976 but raise validation work to 1,000,005; it was
  rejected specifically by the validation-work ceiling in normal and
  optimized modes.
- Independent strict-report probes accepted exactly 65,536 bytes and exactly
  4,096 JSON nodes, rejected the next byte/node, and rejected duplicate keys,
  Boolean-for-integer substitution, symlinks, and FIFOs. The full acceptance
  suite additionally covers floats, nonfinite constants, overlong integers,
  malformed UTF-8/JSON, missing/extra keys, excessive nesting, and directories.
- Exact hub-free Strassen literals retained the v1 evaluation-certificate,
  resource-profile, and directed left-distribution rewrite field sets and
  values, including `[FOUNDATIONAL THM P4-PROP-SOUNDNESS]`; legacy directed
  `reverse()` remained rejected in both modes.
- The final mathematics/scope review `P5A-P2-MATH-3` is CLEAR and reviewed the
  same four frozen artifact hashes. The implementation status remains
  deliberately unsigned/in-progress, the five engineering findings remain in
  the pre-registration OPEN ledger state, and every Phase-3-or-later Plan-5
  deliverable remains pending and empty.

## Frozen candidate authorization

The exact reviewed candidate hashes are:

- `bd9b24f2e08324ef9e73b83f2153c8633fd0e293dbc14eabacb16a53d2b23e67`
  (`gadget_prop.py`);
- `3e1419f753a6f788c68ca7a1562bec81d71512a63b07d27a794f62f8a4cdc844`
  (`gadget_prop.md`);
- `12c59b596ebf35f267a0acdec0d70035726667969ecedc05a48f70177bf1fda0`
  (`p5_phase2_checks.py`); and
- `1cbf800f45157b051fd8bb21a81c5f85f9a822600865e7aa7aa1e50112088be3`
  (`evidence/p5-phase-2-prop-signature.json`).

`P5A-P2-ENG-3` authorizes the final Phase-2 engineering signature for exactly
this frozen candidate. It does not mutate the lifecycle ledgers or status by
itself, and it does not authorize Phase 3 before the review is registered and
the remaining Phase-2 lifecycle gates are completed.
