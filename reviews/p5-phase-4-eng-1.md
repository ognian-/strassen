# Plan 5 Phase 4 engineering review — round 1

Review ID: `P5A-P4-ENG-1`  
Reviewer: `/root/phase4_eng_review`  
Deliverable: `P5A-SYNDROME-CENSUS`  
Outcome: **NOT CLEAR**  
Counts: 0 blockers, 0 majors, 1 minor

## Finding

- `P5A4-ENG-001` (minor): the Phase-4 report loader enforces the declared
  byte, nesting-depth, and node-count limits, but the committed mutation suite
  does not exercise any of those three rejection paths.  In
  `p5_phase4_checks.py`, `check_mutations()` covers duplicate keys, floats,
  oversized integer tokens, a symlink, hostile and Boolean inputs, the target
  syndrome, a cycle, a K2 term, the flattening rank, and an omitted coverage
  slice.  It never constructs an over-`MAX_REPORT_BYTES` or
  over-`MAX_COVERAGE_BYTES` regular file, a tree deeper than
  `MAX_JSON_DEPTH`, or a tree with more than `MAX_JSON_NODES`.  Read-only
  probes confirmed that `_bounded_regular_bytes` and `_exact_match` currently
  reject the first over-cap examples correctly, so this is a regression-
  coverage defect rather than evidence that the canonical reports are
  accepted unsafely.  Add normal/optimized `require_rejected` fixtures for an
  oversized regular report (and coverage file), depth `MAX_JSON_DEPTH + 1`,
  and node count `MAX_JSON_NODES + 1`; keep the fixtures bounded and
  timeout-free.  An explicit Boolean-for-integer frozen-report mutation should
  be added alongside them so exact primitive admission remains directly
  covered at the JSON-report boundary, rather than only through the census
  function's Boolean-target probe.

## Engineering audit disposition

Apart from `P5A4-ENG-001`, the frozen candidate is engineering-consistent:

- Both reports are bounded regular-file reads with pre-open and post-open
  inode/type/size checks, `O_NOFOLLOW` where available, bounded read loops,
  strict ASCII JSON, duplicate-key rejection, float/nonfinite rejection,
  capped integer tokens, canonical bytes, pinned SHA-256, and exact ordered
  recursive schema matching.  Direct probes rejected over-byte, over-depth,
  and over-node inputs with `Phase4VerificationError`.
- The report and ledger reproduce byte-for-byte from the primary computation.
  The report binds the ledger by its canonical SHA-256.  Mutation gates reject
  the syndrome, base cycle structure, K2 term ID, K2 flattening rank, hostile
  nested scalar, Boolean target, non-bijection, missing slice, duplicate key,
  float, 13-digit integer, and symlink cases already committed.
- The exact slice/domain cross-product is complete: the 20 slice records bind
  both acceptance commands and reference term domains containing the same 16
  G16 and 512 wreath term IDs generated from the theorem report.  Exact,
  capped-inconclusive, and open identity/nonidentity boundaries are explicit;
  K2 W4+, K1 W5+, and every K3+ level remain registered OPEN.  No per-term
  branch is silently dropped.
- `syndrome_census.py` is import-safe and exports no counts into a matroid,
  MacWilliams, or code module.  Its document, stdout, report, and coverage
  ledger declare `syndrome-valid coset` first.  `tower_meinardus.py` remains
  the separately typed `arbitrary-subset` family and names the exact K1/K2
  syndrome slices only in its disclaimer.
- The three chart-scoped live claims, terminal records, research table,
  taxonomy rows, historical backlinks, status row, validator, and manifest
  agree.  W5/W6 are `EXP_INCONCLUSIVE`, W7 is OPEN, every normative taxonomy
  row remains OPEN, and neither the weight-six chart exclusion, exact-value
  chart node, analytic parent, field-complete GF(2) value, nor any broader
  parent is promoted.
- The lifecycle-only `p5_phase3_checks.py` edit preserves the exact signed
  Phase-3 row and frozen theorem reports, indexes finding events 47--50 by
  sequence rather than requiring a global tail, permits only monotone Phase
  4--7 progression, rejects premature evidence/reviews and skipped
  prerequisites, and retains the general `validate_status` review-role and
  evidence binding.
- Imports of `syndrome_census`, `tower_meinardus`, and
  `p5_phase4_checks` were silent in normal and optimized interpreters.  No
  executable `assert` is used for acceptance.  JSON parsing, compilation, and
  `git diff --check` passed.

## Commands and results

- `python p5_phase3_checks.py` — PASS, ending in
  `P5 PHASE 3 CHECKS PASS`.
- `python p5_phase4_checks.py` — PASS, ending in
  `P5 PHASE 4 CHECKS PASS` (9.92 s observed).
- `python -O p5_phase4_checks.py` — PASS, ending in
  `P5 PHASE 4 CHECKS PASS` (9.33 s observed).
- `python validate_claims.py` — PASS, 21 live claims.
- `python -O validate_claims.py` — PASS, 21 live claims.
- `python -m compileall -q .` — PASS.
- Strict parse of every repository JSON file — PASS.
- `git diff --check` — PASS.
- Direct loader probes — oversized regular file, depth 42, and 100,002-node
  tree all REJECTED with `Phase4VerificationError`.
- Normal and optimized import-silence probes — PASS.
- `python verify_all.py --suite full --mode optimized` — PASS.  A separate
  full-both run completed every normal entry successfully, then the manifest's
  no-write teardown correctly detected the concurrently created independent
  mathematics review memo; it therefore stopped before its optimized pass.
  This was external review activity, not a candidate mutation.  The root
  coordinator separately reports a clean frozen full-both PASS.

## Frozen candidate

The exact reviewed SHA-256 values are:

- `a392c36d7221c03fd2501f9195136f8bb8a9b2e3680e301bbdbbd2456e0c9eda`
  (`syndrome_census.py`);
- `e4af54c2d1daf1af7d2bde2b764f84040ced2dfedd38eda6ff0969c29f906a4a`
  (`syndrome_census.md`);
- `e63052aece41ab6953e7655ec851d928361c2a54b7ddc3602be6a8d0841338ab`
  (`census_coverage.json`);
- `17370d2db666c2b29f6b96051613f1255f2a393708ffbf2fbca04e7122c04581`
  (`p5_phase4_checks.py`);
- `4177880c1950f82d09f211bed281d671a08dbf59548b1d39c4c2d7a77fbeaf9a`
  (`p5_phase3_checks.py`);
- `675f5227825278759aa3d405f0ab0992a567c869a13cb4e1c654ddf2fb12a001`
  (`evidence/p5-phase-4-syndrome-census.json`);
- `a56774fe3c6f74bc2d39e656b16ad7ee6210ae9691935355105adfe97e947495`
  (`tower_meinardus.py`);
- `46469f8ca39b6745201e6ac8e821659ca8247691ebbc379445f4391bd06dcadb`
  (`claims_registry.json`);
- `839b9b3b0e2d33a73d7868f3b3a3ab4c792a724c4f8ec8dbddd3f7d4664b1e9e`
  (`registry_taxonomy.json`);
- `73d068a4898789c139a04271091cd879a1e3607f88bc1130b558b93f67da562d`
  (`research-registry.md`);
- `2b0a826bd1aa345aee902400736661d50ad69d0990e898ec4f7d6bb9699055d5`
  (`historical_threads.json`);
- `6a3dcc0164c96b25151a436eb5354211a858d6c02cddfa0bc0c3e8d657567df6`
  (`implementation_status.json`);
- `8ae444d9b75bc78140b950e45a6cd13358e3cfdb09b489a9b97b84e65bd4f4f6`
  (`validate_claims.py`); and
- `a4991e92971991f267ea4cd9a0a66ec9d578d48dea1bc1b9a40596fed4c36ce0`
  (`verify_all.py`).

## Proposed central review record

```json
{
  "id": "P5A-P4-ENG-1",
  "phase": 4,
  "role": "engineering",
  "reviewer": "/root/phase4_eng_review",
  "outcome": "not_clear",
  "counts": {"blockers": 0, "majors": 0, "minors": 1},
  "reviewed_deliverables": ["P5A-SYNDROME-CENSUS"],
  "findings": ["P5A4-ENG-001"],
  "closes": []
}
```

Proposed finding-domain event:

```json
{
  "sequence": 51,
  "event": "opened",
  "phase": 4,
  "role": "engineering",
  "reviewed_deliverables": ["P5A-SYNDROME-CENSUS"],
  "review_id": "P5A-P4-ENG-1",
  "finding_ids": ["P5A4-ENG-001"],
  "disposition": "open"
}
```

No Phase-4 engineering approval is granted.  The minor finding requires a
targeted implementation repair and independent engineering re-review before
Phase 5 starts.
