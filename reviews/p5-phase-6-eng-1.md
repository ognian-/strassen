# Plan 5 Phase 6 engineering review — round 1

Review ID: `P5A-P6-ENG-1`  
Reviewer: `/root/phase6_impl/track_a_audit`  
Deliverable: `P5A-CLASSIFICATION-ASSEMBLIES`  
Outcome: **NOT CLEAR**  
Counts: 0 blockers, 3 majors, 0 minors

## Independence disclosure

I did not implement or edit the Phase-6 production code, registries, status,
coverage ledger, or evidence.  Before this review I performed a narrowly
scoped, read-only Track-A algorithm audit and independently recomputed the
tangent presentation-stabilizer data.  During that earlier audit I initially
reported a wrong common-invariant generator from an ad-hoc RREF helper, then
retracted it and confirmed the implementation's corrected masks
`0x6bb138` / `0x6bd6dbd6dbb6dd6b6b000` with the repository nullspace routine.
That work changed no file.  This memo is based on a fresh inspection and
execution of the current frozen candidate rather than on the earlier audit.

## Findings

- `P5A6-ENG-001` (major): the JSON/hash and binary-certificate readers do not
  detect a same-inode mutation after bytes have been consumed, so a public
  verifier can return a digest and theorem summary that no longer describe
  the file at the supplied path.  `classification_common.py:121-154` performs
  `lstat`, open, and one pre-read `fstat`, but returns the buffered bytes
  without a post-read metadata reconciliation.  `file_sha256()` uses the same
  helper.  Similarly, `gf2_exhaustion.py:191-224` reconciles the descriptor
  only before streaming the 33,245,482-byte certificate; after the header or
  a record has been read it is never checked again.  The committed race tests
  at `p5_phase6_checks.py:404-423` and `:624-639` cover only replacement of the
  pathname before `os.open`, not mutation of the already-open inode.

  Two read-only temporary-directory probes demonstrate the gap.  In the JSON
  probe, a patched first `os.read` returned the original `{"x":1}` bytes and
  then rewrote the same inode, at the same size, to `{"x":2}`.  `load_json()`
  returned `{'x': 1}` while the path contained `{"x":2}`.  In the production
  binary probe, the first certificate read returned the valid header and then
  flipped its first on-disk byte on the same inode.  The complete verifier
  still accepted all 36 solutions and reported certificate SHA-256
  `af37b05f4e3caf8b386c5d8fa59d21c3a5d95bb1a56c7a7c414acd208ff58720`,
  while the file at return had SHA-256
  `e5ce67f4baf1bdc6cfabe39cc892e60bf24c1e268009b77b2d0633efbb8ba37c`.
  Later top-level frozen-file pins catch an ordinary persistent mutation, but
  that defense does not repair the standalone verifier's false file identity
  and can itself be raced because it reopens the path.

  Fix every Phase-6 descriptor reader by retaining the opened metadata and
  comparing a post-read `fstat` before accepting the snapshot, including
  device, inode, exact size, and change-sensitive metadata such as
  `st_mtime_ns` and `st_ctime_ns`; normalize read/fstat failures to the module's
  declared error type.  Bind parsing and hashing to the same admitted byte
  snapshot instead of reopening the path for a second identity claim.  Add
  normal and optimized same-inode mutations after the first JSON chunk, after
  the certificate header, and after a certificate record.  Re-review must
  show deterministic rejection and must retain all current omit/reorder/
  duplicate/corrupt/truncate/append/oversize/symlink cases.

- `P5A6-ENG-002` (major): the canonical report/coverage write path follows a
  hostile destination symlink and writes non-atomically.  At
  `classification_assemblies.py:300-304`, `_write_json()` calls
  `Path.mkdir()` and then `Path.write_text()` directly.  A temporary probe
  made `out.json` a symlink to a victim containing `DO NOT OVERWRITE`; calling
  `_write_json(out, {"safe": True})` left the symlink in place and replaced
  the victim contents with the canonical JSON.  The same direct truncating
  write can also leave a partial frozen report after interruption.  This is
  the production path used by `classification_assemblies.py --write` for both
  committed JSON artifacts, so the otherwise strict read-side symlink tests
  do not make generation safe.

  Replace this with a bounded canonical-byte writer that validates an exact
  concrete path and real nonsymlink parent, refuses a symlink/nonregular
  destination, writes a same-directory exclusive temporary regular file,
  flushes and `fsync`s it, and atomically installs it with race-aware cleanup.
  The byte limit should be checked before opening the destination.  Add
  normal/optimized hostile fixtures for a destination symlink, symlinked
  parent, directory/FIFO target, destination swap, injected short/write
  failure, and interruption before replacement; each must preserve the
  victim and previous canonical artifact.  Re-review must regenerate both
  JSON files byte-for-byte and show no temporary-file leakage.

- `P5A6-ENG-003` (major): `plan-5.md` was changed by Phase 6 but is outside
  the Phase-6 changed-artifact and freeze domain.  The implementation handoff
  names the plan edit, and the current file contains the explicit
  Phase-6-only 1,296-action erratum at `plan-5.md:690-699` and tangent-scope
  correction at `:733-746`.  Nevertheless,
  `p5_phase6_checks.py:41-62` omits `plan-5.md` from the exact
  `PHASE6_ARTIFACTS` tuple, and the matching 20-item
  `P5A-CLASSIFICATION-ASSEMBLIES.artifacts` list in
  `implementation_status.json` omits it as well.  The checker positively
  requires that incomplete tuple, so this is not merely an undocumented file:
  a previously signed Phase-0 plan artifact has been modified without being
  brought into the Phase-6 review, hash, and lifecycle boundary.

  Add `plan-5.md` to both exact Phase-6 artifact domains and bind the two
  errata and their prohibited stale formulations in the Phase-6 checker.
  Freeze and review its current SHA-256, update any candidate provenance list
  that is intended to enumerate changed artifacts, and add lifecycle mutations
  that reject omission or replacement of the plan entry.  Re-review must
  confirm the plan's corrected 1,296/H=36 scopes, the negative 2,592/full-
  ambient-on-one-kernel dispositions, and that no unrelated plan section was
  silently changed.  Until then the unsigned-to-reviewed lifecycle provenance
  is incomplete even though the executable theorem calculations agree with
  the corrected text.

## Unaffected audited properties

- The frozen exhaustion certificate is exact-layout and complete: all 4,095
  quotient lines, 2,794,155 quotient planes, and 854,628 feasible quotient
  three-spaces are checked in canonical order with two independent GF(2) rank
  oracles.  Omitted, reordered, duplicated, rank-corrupted, truncated,
  appended, oversized, and static-symlink certificates are rejected.  The 36
  accepted rank-seven presentations exactly match the finite-normal-form
  orbit, while every rank-at-most-six branch is excluded.
- The current faithful target action has 1,296 distinct all-64-basis maps,
  orbit size 36, and presentation stabilizer 36.  The tangent implementation
  recomputes rank/nullity 61/23 over GF(2), verifies 36 distinct kernel maps
  and their complete composition table, obtains the registered fixed-space
  histogram, corrected one-dimensional invariant, and Burnside count 235,112,
  and supplies the exact full-ambient mover obstruction.
- K3,3 reconstruction covers all 36 classified cases, all six simultaneous
  automorphisms per case, every legal factor order, and complete 128-entry
  factor rank tables.  It keeps the bipartition unordered and explicitly
  rejects a canonical-rim promotion.
- All 36 GF(2) realization/scalar cases pass the typed realization and scalar
  verifiers with four projective pivot charts and the unique all-one solution.
  The rational sign cube checks all 2,187 assignments and 15,309 literal pivot
  evaluations.  The signed-Gram negative result is confined to its recorded
  sandwich orbit.  Finite-extension, U3, N3 source-gate, pairwise, tangent,
  and degeneration frontiers retain exact caps and unexplored branches; no
  unavailable N3 coefficient observation is promoted.
- JSON primitive typing rejects duplicate keys, floats, nonfinite values,
  129-digit integers, excessive depth, excessive byte size, subclasses,
  hostile equality/hash objects, and static symlinks.  Imports of every new
  Phase-6 module and checker are silent and write-free.  No acceptance path
  relies on executable `assert` statements, and normal and optimized outputs
  agree.
- Coverage contains exactly the 29 Phase-6 taxonomy rows and 90 declared
  branches with legal terminals and explicit frontiers.  The candidate report
  remains `in_progress`, has no review IDs, aggregate evidence, or waiver, and
  Phase 7 remains `pending` with empty artifacts/evidence/reviews.  No Phase-7
  work was started.

## Commands and results

- `python p5_phase6_checks.py` — PASS, ending in
  `P5 PHASE 6 CHECKS PASS`.
- `python -O p5_phase6_checks.py` — PASS with identical mutation groups.
- `python validate_claims.py` — PASS, reporting 29 live claims.
- `python -O validate_claims.py` — PASS, reporting 29 live claims.
- Silent import probe for all nine Phase-6 modules and the checker — PASS in
  normal mode with empty stdout/stderr; the central optimized import probe
  also passed.
- `python verify_all.py --suite full --mode both` — every one of the 21 normal
  and 21 optimized entries passed, including Phase 6 in 81.28 s / 81.03 s.
  The manifest then exited nonzero only because its unconditional no-write
  teardown detected two independently created review memos,
  `reviews/p5-phase-6-cert-1.md` and `reviews/p5-phase-6-math-1.md`, during the
  run.  Those concurrent review writes were outside the frozen production
  candidate; no production path changed.
- `git diff --check` — PASS.
- Same-inode JSON post-read mutation — **ACCEPTED stale bytes** while the path
  held different same-size JSON (`P5A6-ENG-001`).
- Same-inode binary post-header mutation — **ACCEPTED**, returned 36 solutions
  and the old pinned digest while the path had a different digest
  (`P5A6-ENG-001`).
- JSON destination-symlink generation probe — **OVERWROTE the symlink target**
  (`P5A6-ENG-002`).
- Changed-artifact audit — `plan-5.md` contains Phase-6 errata but is absent
  from both exact 20-item artifact domains (`P5A6-ENG-003`).

## Frozen candidate

The exact reviewed SHA-256 values are:

- `9657d6add2c1603989c1742daa08e8b492700f7a3f970052a5f367442ab564a1`
  (`plan-5.md`, currently omitted from the Phase-6 artifact domain);
- `2b56da6ab55238d706975ebb92e735393e5a879714da758823e5e615eeb2dae8`
  (`classification_common.py`);
- `6b9af6a7650757d19cb0b6eebdb4e6d038cd9c5143c3aaaa4054564a0d7d75b4`
  (`gf2_exhaustion.py`);
- `af37b05f4e3caf8b386c5d8fa59d21c3a5d95bb1a56c7a7c414acd208ff58720`
  (`gf2_exhaustion_certificate.bin`);
- `0a2a67753a6ca5fe2cb542c2a1dd7e977e5b7c9b90d53ad1ac2e4f1aec1c59ae`
  (`gf2_tangent_stabilizer.py`);
- `ae40e5e93184d2e0552448103dcb4a6f53af86165d5b6718455c194f0796d84c`
  (`k33_reconstruction.py`);
- `dfd059e240d2f7ac75a100376c976bfe354418025f7ff1da1ac6157420146923`
  (`q_classification_attempts.py`);
- `42b14fff20323da3a485669bdc4986bc71242e95f56c8d3a901a2e73db9d4fbb`
  (`n3_cross_corpus.py`);
- `618135d814e46c631a945ba39681d2ec2af476638537797c45664b688cc77910`
  (`n3_degeneration_probe.py`);
- `4ceb5516ed9c74d18df0f190e41eb095251b793ded4f3c6ad07d32b901146a59`
  (`classification_assemblies.py`);
- `b3161a96c1a49cde62f9b6624c71898daf7c4b6a76129843c8cc77067e3c3cb4`
  (`classification_assemblies.md`);
- `c48c036f9e4f72682f257e116e3827e90d574e802adc10b2156359285ddb2762`
  (`classification_coverage.json`);
- `205b47fc4d0d3e297d0992a4e646cfa820a3bf466f97d3e5895b68ccfd7426c5`
  (`p5_phase6_checks.py`);
- `5f2b60e5e9ba47904a2a159fdcafa83ecd51d171f79ee820075d4fe77ce65bc1`
  (`evidence/p5-phase-6-classification-assemblies.json`);
- `bb3d154dceeb562ea360061b7c0aa15d0307c6a6cd0d9e00d58d422aa11122c5`
  (`claims_registry.json`);
- `04d06dce2ac584a41ba687800efe93b5ed82c6053b7569d22f7beb07d791efd2`
  (`registry_taxonomy.json`);
- `fa4bee61a83f925b9273dfd85d535834f2ab8505e39f89f9bb208b0c94006967`
  (`research-registry.md`);
- `1f141856ae0846846ed06b771587214b23b0361b795010fb6a0434e97fa0715e`
  (`historical_threads.json`);
- `15cb8bf2ccbede81b0b57b3886277a1fe0efb0e86b462e4512d05bc112cb6d48`
  (`implementation_status.json`);
- `6fd4bf0449ee4e5072c137cec0812ce5543c1efc7855763a9c8d841c92d3d2e6`
  (`validate_claims.py`); and
- `56af65d48d8d7ba2cef96a007132ebf263094ecb6d8a5913081d958f31337e5d`
  (`verify_all.py`).

## Proposed central review record

```json
{
  "id": "P5A-P6-ENG-1",
  "phase": 6,
  "role": "engineering",
  "reviewer": "/root/phase6_impl/track_a_audit",
  "outcome": "not_clear",
  "counts": {"blockers": 0, "majors": 3, "minors": 0},
  "reviewed_deliverables": ["P5A-CLASSIFICATION-ASSEMBLIES"],
  "findings": ["P5A6-ENG-001", "P5A6-ENG-002", "P5A6-ENG-003"],
  "closes": []
}
```

No Phase-6 engineering approval is granted.  All three major findings require
implementation repair and independent engineering re-review before Phase 7
starts.
