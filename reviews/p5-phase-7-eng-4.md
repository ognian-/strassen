# Plan-5 Phase 7 engineering review -- round 4

- Review ID: `P5A-P7-ENG-4`
- Role: `engineering`
- Reviewer: `/root/phase7_eng_review_round4`
- Deliverable: `P5A-INTEGRATION`
- Date: 2026-08-08
- Outcome: **CLEAR**
- Counts: **0 blockers, 0 majors, 0 minors**
- Findings: none
- Prospective closes: `R2-1`, `R2-2A`, `R2-2B`, `R2-2C`, `R2-3`, `P5A7-ENG-001`, `P5A7-ENG-002`, `P5A7-ENG-003`, `P5A7-ENG-004`, `P5A7-ENG-005`, `P5A7-ENG-006`
- Prospective source-ledger close: `P5-R2`

## Decision

The frozen round-four candidate is engineering-clear.  The new immutable
unsigned snapshot closes the exact-prefix gap identified in round three: it
preserves the exact raw candidate bytes for the review, finding, and status
registries, binds each raw byte stream to its candidate SHA-256 pin, parses it
as strict JSON, binds its canonical object digest, and requires exact object
equality with the unsigned projection reconstructed from a completed state.
Central schema and lifecycle validation remains in force after that equality
check.

The Phase-6 predecessor bridge accepts only the exact live Phase-7 report
object and digest and delegates both unsigned and completed states to the same
Phase-7 validator.  The full verification manifest contains the ordered
Plan-5 Phase 0 through Phase 7 gate sequence.  Final memo bytes are reparsed
with exact independent reviewer metadata and candidate checkpoints.  A real
filesystem completion in a disposable copied tree passed focused Phase-6 and
Phase-7 gates and the complete manifest in normal and optimized modes.  The
source tree remains unsigned and `in_progress`; this memo registers no close
event and does not materialize the final transition.

No new finding is opened.  The prospective engineering partition is exactly
the five `P5-R2` findings plus the six engineering remediation findings, for
11 unique IDs.  Its only prospective source-ledger close is `P5-R2`.

## Frozen checkpoint and drift audit

Every supplied frozen hash matched before testing, after both completed-stage
runs, after the independent attack matrices, and immediately before this memo
was written.

| Artifact | SHA-256 |
|---|---|
| `plan-5.md` | `9657d6add2c1603989c1742daa08e8b492700f7a3f970052a5f367442ab564a1` |
| `registry_taxonomy.json` | `f948d2fa3c405e3409bcb27800a27b10669ae9d210fd3e698442035e927e0428` |
| `evidence/p5-phase-7-integration.json` | `61bc1f769fcdeac9407e58ec230080213e94f394c1f8105e25d8ddde76c06187` |
| `evidence/p5-phase-7-formulations.json` | `26bc5e4e1e3fbdc7183c64454bbfb6a29b10af718445f049f8cb387f90e8fa43` |
| `evidence/p5-phase-7-reviewed-sources.json` | `03fae9199fe200441d1de87913a43d7e763d5c7f97e915dc587d8a56360d5f98` |
| `evidence/p5-phase-7-unsigned-snapshot.json` | `16c6266a220f134b34b44688a29038267ab3c72668d66d3fb5dd9c8bdf25c471` |
| `p5_phase7_checks.py` | `4296d19243427807d75342a4ef3d2ea0f64a8db6fc09f40e2ec576236faad5a1` |
| `p5_phase6_checks.py` | `c2e9f8c6cbd43638094db0e86ea0712b4221f8890295b35c3aba7baf4651bd0b` |
| `p5_phase7_final_stage.py` | `e4b4b1d75bfe96e6df7bbe524a93e93137889c9e4355587a09e7ce42a5e2eec0` |
| `implementation_status.json` | `5a3e2503b4ee6321ba3975344a4a75031c5f5ebc5360782555704ecffde12852` |
| `reviews/reviews.json` | `bbff2d72b4e9864fc3643534d817e339930348b955eb45a0c9100d967bdc1b9f` |
| `reviews/finding-domains.json` | `c12259a4002c39a39632719bf4af851ad37df03652797add8e89d7556d9f764f` |
| `validate_claims.py` | `12f52d535c87d33e5dea5afe5535a6bc4921c3fab3f8bd3487bdb2ff12d1431f` |
| `verify_all.py` | `36dfdceeaebf92b58aaeae508665ac0c36eac020914ac16f37d0481843476d1f` |
| `research-registry.md` | `f22b5d58ff6061ab6796bfe47efc0a4708542cb0a1bde03d040269538ea07f00` |

The live `P5A-INTEGRATION` status row remained exactly `in_progress`, with
the unsigned artifact list, empty evidence and review-ID arrays, and null
waiver.  The six earlier Phase-7 review records and 13 remediation findings
remain the complete pre-final lifecycle domain.  `P5A-P7-MATH-4` appeared as
the expected peer review memo during this audit, but no central review record,
finding close, status completion, or final aggregate appeared.

One preliminary default-stage invocation overlapped that peer memo creation.
The source-immutability postcheck detected the new file and rejected that run.
I stopped it, removed its isolated leftover temporary directory, rechecked all
frozen pins, and reran after the peer memo was stable.  The clean rerun passed
the full matrix.  This was a coordination event outside the supplied frozen
hash domain, not checkpoint drift.  The final temporary-stage scan was empty.

## Deep audit of `P5A7-ENG-006`

### Immutable raw snapshot

`evidence/p5-phase-7-unsigned-snapshot.json` has the exact schema
`P5-PHASE-7-UNSIGNED-SNAPSHOT-V1`, exactly three entries in the required order,
and self-hash
`27644e80842fb6b7a46728493e47b96a7d891fecee711f8d491e1216eeb9b634`.
Its entry-level audit was:

| Frozen path | Raw bytes | Raw SHA-256 | Canonical-object SHA-256 |
|---|---:|---|---|
| `reviews/reviews.json` | 36,885 | `bbff2d72b4e9864fc3643534d817e339930348b955eb45a0c9100d967bdc1b9f` | `5e283c07083c939859ae7aa56113decd832157330cab09a03755a5f8f39e19f2` |
| `reviews/finding-domains.json` | 27,850 | `c12259a4002c39a39632719bf4af851ad37df03652797add8e89d7556d9f764f` | `9e7df36ef7e4900b9f82aa90c73eb399a5da45da77a740fcf0bdd2f9b3b250b4` |
| `implementation_status.json` | 16,532 | `5a3e2503b4ee6321ba3975344a4a75031c5f5ebc5360782555704ecffde12852` | `f89017daeb6d5b8e20eb70de007e10b1a7d94791fb10859e242d4ff915c745cd` |

Each base64 value decodes with strict validation and round-trips to the exact
same canonical base64 spelling.  Decoded size and raw digest match the entry,
the review/finding digests match the integration artifact bindings, and the
status digest matches `unsigned_lifecycle_binding`.  Each decoded byte stream
passes the duplicate-key, floating-scalar, oversized-integer, UTF-8, and JSON
syntax rules before its canonical digest is checked.  The three parsed objects
then compare exactly with the unsigned reviews/findings/status reconstructed
by removing only the two authorized round-four review records and events and
restoring only the exact unsigned Phase-7 row.

The snapshot file is itself pinned by the Phase-7 checker constant and the
integration artifact list.  It is also present in the unsigned and final
status artifact domains, every final memo checkpoint list, and the final
aggregate checkpoint list.  A completed transition must leave it unchanged.
Phase 6 verifies the exact integration object/digest and delegates to this
same snapshot-aware successor path.

### Hostile snapshot and prefix tests

The built-in gate and an independent normal/optimized object matrix rejected
missing, duplicate, reordered, malformed, and oversized entries; invalid,
noncanonical, and oversized base64; wrong sizes; raw digest changes; canonical
digest changes; duplicate-key or malformed embedded JSON; and mutations to
each reconstructed review, finding, and status object.

An independent filesystem matrix materialized a completed repository and ran
15 attacks through both the Phase-7 successor and the exact Phase-6 bridge in
normal and optimized modes, for 60 rejected probes.  It included the prior
well-formed extra review/finding open-close cycle with a changed status goal,
independent prefix insertions, changed earlier rows/events, unexpected prefix
removals, snapshot removal and byte mutation, every structural/hash variant
above, a coupled forged snapshot binding, a forged final attestation, and a
stale live-hash checkpoint chase.  The accepted completed base and the source
repository were byte-identical before and after the matrix.

The repaired path therefore proves exact candidate identity instead of only
schema-valid predecessor semantics.  `P5A7-ENG-006` is supported for closure.

## Re-audit of earlier engineering findings

### `P5A7-ENG-001`

The Phase-6 successor bridge checks the 114-row Phase-7 taxonomy generation,
the exact live integration report object, its exact canonical digest and
self-hash, the supplied live Phase-7 status row, all artifact provenance, and
the predecessor-gate source manifest.  Only then does it delegate to
`validate_live_phase7_successor`.  Stripping lifecycle, nonclaim,
registration, review-history, source-ledger, final-contract, terminal-source,
coverage, or historical domains is rejected; forged supplied and self digests
are rejected.  The same delegation validates completed mode.  The direct
Phase-6 gate and signed-copy successor probes passed in both interpreter
modes.  `P5A7-ENG-001` is supported for closure.

### `P5A7-ENG-002`

`verify_all.py` contains exact `P5_PHASE0` through `P5_PHASE7` entries.  Their
order in `ALL_ENTRIES`, expected markers, deliverable/claim traceability, and
normal/optimized execution are centrally checked.  Omission, reordering, and
marker-loss fixtures for the Plan-5 Phase 0--2 entries remain active.  The
completed copied repository passed `verify_all.py --suite full --mode both`,
including all Plan-5 phases.  `P5A7-ENG-002` is supported for closure.

### `P5A7-ENG-003`

Unsigned validation calls central `validate_status` against the exact frozen
review object.  Completed validation reconstructs and centrally validates the
exact prerequisite row, centrally validates the live final status with an
aggregate override, and then requires the exact completed Phase-7 row.  Exact
snapshot comparison prevents unrelated but well-formed goal, review, event,
or prior-status changes.  Boolean phases, erased prerequisite evidence or
review IDs, duplicate rows, missing final evidence, and malformed lifecycle
objects reject.  `P5A7-ENG-003` is supported for closure.

### `P5A7-ENG-004`

Final memo files are read as stable raw bytes, must be byte-distinct, and are
reparsed independently.  Each has one exact positive outcome marker and one
ASCII attestation with its own ID, role, canonical reviewer identity, zero
counts, all 15 candidate checkpoints, all 34 finding IDs, and all three source
ledgers.  Registry records, memo hashes, parsed attestations, aggregate memo
bindings, audit domains, reviewer independence, and close partitions compare
exactly.  Negative-outcome, duplicate-byte, wrong-role/reviewer/count,
missing/forged checkpoint, missing audit ID, reordered record, and forged
aggregate cases reject.  `P5A7-ENG-004` is supported for closure.

### `P5A7-ENG-005`

Live successor validation branches on the strict Phase-7 state.  Completed
mode requires all three mutable live files to differ from their frozen raw
pins, reconstructs and verifies the exact frozen objects from the immutable
snapshot, validates final content and lifecycle centrally, reparses actual
memo bytes, and checks the exact only-authorized final delta.  It does not
apply the unsigned live-status digest to the completed status file.

`p5_phase7_final_stage.py --focused` and the default invocation both passed.
The helper materializes only inside a copied repository, uses a hidden
materialization mode to prevent command recursion, runs isolated child
interpreters, checks accepted-stage immutability before and after every attack
group, and checks source immutability on context exit.  Its default path passed
the full manifest in both modes.  Missing/reordered reviews, missing memos,
forged attestations, stale hash chasing, changed prefix objects, and removed
prefix objects reject.  Temporary stages clean up.  `P5A7-ENG-005` is
supported for closure.

## Commands and observed results

| Command or probe | Result |
|---|---|
| Supplied `sha256sum` checkpoint matrix, repeated at milestones | All supplied hashes exact; no frozen drift |
| `python p5_phase7_checks.py` | Pass |
| `python -O p5_phase7_checks.py` | Pass |
| `python p5_phase6_checks.py` | Pass |
| `python -O p5_phase6_checks.py` | Pass |
| `python validate_claims.py` | Pass |
| `python -O validate_claims.py` | Pass |
| Independent snapshot/object mutation matrix, normal and optimized | Pass; every hostile variant rejected |
| `python p5_phase7_final_stage.py --focused` | Pass |
| `python p5_phase7_final_stage.py` after peer-memo stabilization | Pass, including full normal/optimized manifest |
| Independent 15-attack filesystem matrix through P7 and P6, normal and optimized | Pass; 60 hostile probes rejected |
| Final `/tmp` stage scan and source hash comparison | No task-owned stage remained; source frozen bytes unchanged |

## Exact ordered 34-finding audit

The order below is exactly
`future_final_review_contract.each_review_audits_all_finding_ids`.  These are
review dispositions only; this memo itself records no close event.

| # | Finding ID | Round-four engineering audit |
|---:|---|---|
| 1 | `R1-B1` | Supported: the integration objective is finite and field-scoped; maximal rational/general classification parents remain explicit open research endpoints. |
| 2 | `R1-B2` | Supported: the cap-free GF(2) exhaustion, theta, realization, scalar/Brent, rank-at-most-six exclusion, exact-value, and assembly chain remain content-addressed Phase-6 terminals. |
| 3 | `R1-B3` | Supported: the affine goal coset, row code using `M(epsilon)`, and syzygy code using `M*(epsilon)` retain separate typed domains through registration. |
| 4 | `R1-B4` | Supported: the Tait terminal is restricted to the declared graphic convention and exact `F7` minor; broader link, cographic, checkerboard, and Reidemeister consequences remain nonclaims. |
| 5 | `R1-M1` | Supported: the pair-groupoid quotient and relation-cell tier, trivial categorical isotropy, relation faithfulness, and source-dependent coboundary remain certificate-bound. |
| 6 | `R1-M2` | Supported: constructor V1 remains a complete capped inconclusive terminal, correspondence is not activated, and no wider framework retirement is inferred. |
| 7 | `R1-M3` | Supported: finite attempts use only theorem, scoped negative theorem, or capped inconclusive terminals; registration and signed deferral remain nonexecution dispositions. |
| 8 | `R1-M4` | Supported structurally: every F-13 instrument has a typed child, exact attempt, strict formulation, or reviewed deferral. |
| 9 | `R1-M5` | Supported: incomplete chart weights remain inconclusive while the separate cap-free GF(2) value chain is exact; no chart or field transport occurs. |
| 10 | `R1-REC` | Supported: the finite-composition recommendation is implemented by the exact integration, review, and immutable candidate contracts. |
| 11 | `R2-1` | Supported: no maximal rational or general classification endpoint is promoted by Phase 7. |
| 12 | `R2-2A` | Supported: GF(2) discrete, realization, scalar, lower-bound, value, and global assembly children have exact Phase-6 terminals. |
| 13 | `R2-2B` | Supported: all six relation kinds close only the fixed U2/GF(2) relation-bridge child; the general parent remains open. |
| 14 | `R2-2C` | Supported structurally: signed-Gram, local-generation, finite-normal-form, substitution, exact-Q tangent, and analytical fronts have exact children, attempts, registrations, or deferrals. |
| 15 | `R2-3` | Supported: the canonical 114-row taxonomy gives each of 46 open parents an exact resolution, and global/manifest validators reject missing or reordered domains. |
| 16 | `R3-M1` | Supported: the corrected two-tier presentation keeps `A/K` isomorphic to `S`, categorical isotropy trivial, and the former 33,564-dimensional interpretation excluded. |
| 17 | `R3-M2` | Supported: characteristic-two Jacobian rank 61 and nullity 23 are recomputed exactly and are not imported from a rational computation. |
| 18 | `R3-M3` | Supported: Phase 6 distinguishes 2,592 descriptors from 1,296 faithful target-fixing maps and restricts equivalence to the certified stabilizer action. |
| 19 | `R3-M4` | Supported: signed integer atom lifts and integer-zero evaluation precede the capped saturated-kernel/torsion attempt, which remains honestly inconclusive where incomplete. |
| 20 | `R3-M5` | Supported: 120 anchored historical threads, 18 policy exclusions, the exact-word-distance row, and zero dangling research dispositions remain pinned. |
| 21 | `R3-M6` | Supported: `P5-R1`, `P5-R2`, and `P5-R3` resolve to exact central records and content-addressed source artifacts. |
| 22 | `P5A7-MATH-001` | Supported structurally: 16 registrations and 26 branches have closed typed fields, invariants, completion tests, source hashes, and prose-cannot-substitute enforcement. |
| 23 | `P5A7-MATH-002` | Supported structurally: 22 exact contexts and 22 content-addressed source bindings separate C, Q, Z, GF(2), real-PSD, and Z/4Z domains. |
| 24 | `P5A7-ENG-001` | Supported: the Phase-6 bridge requires exact report object/digest equality and delegates the full state-aware Phase-7 successor contract. |
| 25 | `P5A7-ENG-002` | Supported: the full manifest contains exact ordered Plan-5 Phase 0--7 gates with marker and traceability checks in both modes. |
| 26 | `P5A7-ENG-003` | Supported: central lifecycle/type validation and exact frozen projection comparison reject malformed or independently changed reviews, findings, and status. |
| 27 | `P5A7-ENG-004` | Supported: raw memo reparsing, exact independent attestations, byte distinction, registry equality, aggregate hashes, and audit-domain equality are enforced. |
| 28 | `P5A7-MATH-003` | Supported structurally: the quantum schema fixes the CVZ singleton functional, entropy convention, complete moment-polytope domain, variational equality, finite-degree boundary, and exact output certificate. |
| 29 | `P5A7-MATH-004` | Supported structurally: the rational module branch uses stable localized lattices, odd-denominator actions/maps, exact reduction maps, and explicit even-denominator rejection. |
| 30 | `P5A7-MATH-005` | Supported structurally: `W0`--`W6` use integer Boolean variables, bounded carries, 64 parity bridges, distinct characteristic-zero cardinality equations, and closed proof-rule sets. |
| 31 | `P5A7-MATH-006` | Supported structurally: the Vassiliev target is the framed 4T-only quotient; 1T and implicit deframing are excluded and the one-chord raw `gl_n` value is `n^2`. |
| 32 | `P5A7-ENG-005` | Supported: the real final filesystem transition, final-aware P6/P7 paths, memo/aggregate contract, recursion prevention, attacks, full manifest, and cleanup all passed. |
| 33 | `P5A7-MATH-007` | Supported structurally: the integral module branch now binds the exact five source modules, 80 source actions, three source chain maps, their integral lifts, and exact reduction squares. |
| 34 | `P5A7-ENG-006` | Supported: immutable raw snapshots, strict decoding, raw and canonical pins, exact reconstructed-object equality, both-mode P7/P6 attacks, and final checkpoint bindings close the exact-prefix gap. |

## Source-ledger audit and prospective close partition

- `P5-R1` binds `reviews/p5-review-1.md` and its exact ten finding IDs,
  normalization, central record, content hash, and dispositions.  It is audited
  in full but belongs prospectively to `P5A-P7-MATH-4`.
- `P5-R2` binds `reviews/p5-review-2.md` and exactly `R2-1`, `R2-2A`,
  `R2-2B`, `R2-2C`, `R2-3`, including exact lowercase source-ID
  normalization.  It is audited in full and belongs prospectively to this
  engineering review.
- `P5-R3` binds `reviews/p5-review-3.md` and its exact six finding IDs,
  normalization, central record, content hash, and dispositions.  It is audited
  in full but belongs prospectively to `P5A-P7-MATH-4`.

The prospective close partition for `P5A-P7-ENG-4` is exactly:

1. `R2-1`
2. `R2-2A`
3. `R2-2B`
4. `R2-2C`
5. `R2-3`
6. `P5A7-ENG-001`
7. `P5A7-ENG-002`
8. `P5A7-ENG-003`
9. `P5A7-ENG-004`
10. `P5A7-ENG-005`
11. `P5A7-ENG-006`

This memo does not alter `reviews/reviews.json`,
`reviews/finding-domains.json`, `implementation_status.json`, or final
evidence.  Registration and closure remain a separate reviewed transition.

## Machine-readable final attestation

P5-PHASE-7-FINAL-ATTESTATION-V2: {"audited_finding_ids":["R1-B1","R1-B2","R1-B3","R1-B4","R1-M1","R1-M2","R1-M3","R1-M4","R1-M5","R1-REC","R2-1","R2-2A","R2-2B","R2-2C","R2-3","R3-M1","R3-M2","R3-M3","R3-M4","R3-M5","R3-M6","P5A7-MATH-001","P5A7-MATH-002","P5A7-ENG-001","P5A7-ENG-002","P5A7-ENG-003","P5A7-ENG-004","P5A7-MATH-003","P5A7-MATH-004","P5A7-MATH-005","P5A7-MATH-006","P5A7-ENG-005","P5A7-MATH-007","P5A7-ENG-006"],"audited_source_ledgers":["P5-R1","P5-R2","P5-R3"],"checkpoint_bindings":[{"path":"plan-5.md","sha256":"9657d6add2c1603989c1742daa08e8b492700f7a3f970052a5f367442ab564a1"},{"path":"registry_taxonomy.json","sha256":"f948d2fa3c405e3409bcb27800a27b10669ae9d210fd3e698442035e927e0428"},{"path":"evidence/p5-phase-7-integration.json","sha256":"61bc1f769fcdeac9407e58ec230080213e94f394c1f8105e25d8ddde76c06187"},{"path":"evidence/p5-phase-7-formulations.json","sha256":"26bc5e4e1e3fbdc7183c64454bbfb6a29b10af718445f049f8cb387f90e8fa43"},{"path":"evidence/p5-phase-7-reviewed-sources.json","sha256":"03fae9199fe200441d1de87913a43d7e763d5c7f97e915dc587d8a56360d5f98"},{"path":"evidence/p5-phase-7-unsigned-snapshot.json","sha256":"16c6266a220f134b34b44688a29038267ab3c72668d66d3fb5dd9c8bdf25c471"},{"path":"research-registry.md","sha256":"f22b5d58ff6061ab6796bfe47efc0a4708542cb0a1bde03d040269538ea07f00"},{"path":"implementation_status.json","sha256":"5a3e2503b4ee6321ba3975344a4a75031c5f5ebc5360782555704ecffde12852"},{"path":"p5_phase7_checks.py","sha256":"4296d19243427807d75342a4ef3d2ea0f64a8db6fc09f40e2ec576236faad5a1"},{"path":"p5_phase7_final_stage.py","sha256":"e4b4b1d75bfe96e6df7bbe524a93e93137889c9e4355587a09e7ce42a5e2eec0"},{"path":"p5_phase6_checks.py","sha256":"c2e9f8c6cbd43638094db0e86ea0712b4221f8890295b35c3aba7baf4651bd0b"},{"path":"validate_claims.py","sha256":"12f52d535c87d33e5dea5afe5535a6bc4921c3fab3f8bd3487bdb2ff12d1431f"},{"path":"verify_all.py","sha256":"36dfdceeaebf92b58aaeae508665ac0c36eac020914ac16f37d0481843476d1f"},{"path":"reviews/reviews.json","sha256":"bbff2d72b4e9864fc3643534d817e339930348b955eb45a0c9100d967bdc1b9f"},{"path":"reviews/finding-domains.json","sha256":"c12259a4002c39a39632719bf4af851ad37df03652797add8e89d7556d9f764f"}],"counts":{"blockers":0,"majors":0,"minors":0},"deliverable_id":"P5A-INTEGRATION","outcome":"clear","record_type":"P5-PHASE-7-FINAL-ATTESTATION-V2","review_id":"P5A-P7-ENG-4","reviewer":"/root/phase7_eng_review_round4","role":"engineering","schema_version":2}
