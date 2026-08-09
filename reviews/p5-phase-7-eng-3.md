# Plan-5 Phase 7 engineering review — round 3

- Review ID: `P5A-P7-ENG-3`
- Role: `engineering`
- Reviewer: `/root/phase7_eng_review_round3`
- Deliverable: `P5A-INTEGRATION`
- Date: 2026-08-08
- Outcome: **NOT CLEAR**
- Counts: **0 blockers, 1 major, 0 minors**
- Findings: `P5A7-ENG-006`
- Closes: none

## Decision

The round-two final-lifecycle defect is repaired on the intended path.  The
Phase-7 validator now distinguishes the frozen candidate from the three live
files changed by completion, the Phase-6 predecessor delegates to that same
state-aware validator, raw review memo bytes are reparsed, and a filesystem-
faithful disposable completed stage passes both Phase-6 and Phase-7 gates in
normal and optimized modes.  The focused stage also rejects its declared
missing, reordered, forged, and stale transition fixtures without changing
the source repository.

The deliverable is nevertheless not engineering-clear.  Final mode does not
prove that the reconstructed unsigned review, finding, and status objects are
the exact candidate objects named by the three frozen SHA-256 pins.  A benign
in-memory unit mutation changed all three reconstructed objects while keeping
them valid under the central validators; both frozen-candidate validation and
final-transition validation accepted them.  Therefore the checkpoint hashes
listed in the final attestations are recorded but are not established against
the reconstructed pre-transition state.

No source finding, remediation finding, or source ledger is closed by this
review.  No final-clear attestation is present in this memo.

## Frozen unsigned checkpoint

All supplied pins matched before review, after the disposable-stage run, and
after the in-memory unit mutation.  No checkpoint drift was observed.

| Artifact | SHA-256 |
|---|---|
| `plan-5.md` | `9657d6add2c1603989c1742daa08e8b492700f7a3f970052a5f367442ab564a1` |
| `registry_taxonomy.json` | `f2ee8bd6de90f102a73f667dbe9e50c236a82a6e160556fb351f4a83cafd6d21` |
| `evidence/p5-phase-7-integration.json` | `c514b984f26fc78b21f195417d17da9ef8e84b7f4c222260e4003a48373fbe44` |
| `evidence/p5-phase-7-formulations.json` | `85aba55f0d4aba5defb1007de4b501c1a27a43a1a7fa597adfff43d20992bc36` |
| `evidence/p5-phase-7-reviewed-sources.json` | `332b7f3ee15f17b32503dc82dcf07d7521b462f428e7a1f5eb2476ac984a5015` |
| `p5_phase7_checks.py` | `4fdd29af3270984887e4f1e1c3ee00f15040b37fb310a26bba5029aea01261f2` |
| `p5_phase6_checks.py` | `56d32c2d0baec9e0f9e4744a605b1ae16548fd79219f9e6ae3a37665dab58d74` |
| `p5_phase7_final_stage.py` | `552afadaa844144385c0a371068f955b72eac058b05c519a774427300c2f6578` |
| `implementation_status.json` | `39a5bb8c23358e5cc433bb728997f7fc700467ace31ee0a4616b5fb6bbfc295e` |
| `reviews/reviews.json` | `3586304f3868f9ef0116674d4bb66a031c5aec20e22cf757dbc2717c36add030` |
| `reviews/finding-domains.json` | `4991dd0b83c08157b6578571c6d6d0a4bd703ad28ff0403569cc8c7188889574` |
| `validate_claims.py` | `957590cdb96b9208d77910def994ad830b90a9c4ed98ef97e68e3dbeb33fea43` |

The canonical normative-row digest recomputes to
`3d821621ac5ce9e9733cc935cd3d5f5ba1c4c1aa6ea6966df6152d2c2db98c73`
over exactly 114 rows.  The live `P5A-INTEGRATION` row remains exactly
`in_progress`, with empty evidence and review-ID arrays and a null waiver.
There are 99 registered reviews ending at `P5A-P7-ENG-2` and 91 finding
events ending at sequence 90.  Neither round-three review record, neither
round-three close event, nor the final aggregate is present in the live
registries.  The source repository remained in that unsigned state after the
disposable-stage test.

## Engineering remediation audit

### `P5A7-ENG-001` — repaired on the reviewed candidate

The Phase-6 taxonomy-successor bridge requires the exact integration report
object and raw digest, checks canonical self-identity, and delegates the full
successor contract to `validate_live_phase7_successor`.  The focused normal
and optimized Phase-6 runs exercised the stripped-domain and forged-digest
fixtures.  The predecessor uses the same state-aware validator in final mode;
it no longer applies an unsigned-only content contract to completed live
registries.

### `P5A7-ENG-002` — repaired

`verify_all.py` contains the exact ordered Plan-5 Phase 0 through Phase 7 gate
domain.  The Phase 0, 1, 2, and 7 deliverable mappings and markers are pinned,
and manifest traceability rejects omission, marker loss, and reordering.  No
Phase 0--2 acceptance gate is silently absent from the full Plan-5 manifest.

### `P5A7-ENG-003` — repaired for schema and lifecycle semantics

Unsigned validation calls central `validate_status`.  Final content first
constructs an in-progress prerequisite projection and centrally validates it;
final-transition validation centrally validates the completed status and the
same prerequisite projection.  The Boolean phase, erased evidence, erased
review-ID, duplicate-deliverable, and missing aggregate-evidence fixtures are
rejected.  The new finding below concerns exact candidate identity, not those
schema/type/lifecycle checks.

### `P5A7-ENG-004` — repaired

Live memo files are read as raw stable bytes and passed through the strict
memo-pair parser.  Each memo must contain one exact positive outcome line and
one strict ASCII JSON attestation bound to its own ID, role, canonical
reviewer, zero counts, candidate checkpoints, all 32 findings, and all three
source ledgers.  The pair must be byte-distinct.  Registry records, parsed
attestations, memo hashes, aggregate entries, and reviewer independence are
then compared exactly.  The negative-outcome, duplicate-byte, wrong-role,
wrong-reviewer, nonzero-count, missing/forged-checkpoint, and incomplete-audit
fixtures are rejected.

### `P5A7-ENG-005` — intended completed-stage path repaired, exact-prefix gap retained as a new finding

`validate_live_phase7_successor` now branches on the live Phase-7 state.  In
the completed branch it reconstructs unsigned objects, validates the frozen
candidate content with mutable live-hash checks disabled, requires each live
mutable file to differ from its frozen pin, validates the final content, and
validates the exact final records/events/status/aggregate.  `main` replays the
reconstructed frozen projection rather than comparing the completed live
status to the unsigned status hash.  Phase 6 delegates this same path.

`python p5_phase7_final_stage.py --focused` materialized real completed bytes
in a copied repository and passed Phase 6 and Phase 7 in both interpreter
modes.  It also passed the missing-memo, reordered-review, forged-attestation,
and stale-live-hash rejection cases.  The staging boundary snapshots the
closed source tree, runs materialization only in the nested process, executes
children with an isolated environment, checks the completed stage before and
after every test group, and checks the source tree again on context exit.
The stage lies outside the source tree, so its copy cannot recursively include
itself; the hidden materialization-only mode prevents command recursion, and
the temporary-directory contexts provide cleanup.

This repairs the three concrete round-two failures on the intended exact
fixture.  It does not repair the more general exact-projection omission
demonstrated below.

## Finding

### `P5A7-ENG-006` — major — final mode does not bind the reconstructed unsigned objects to the frozen candidate pins

`_unsigned_checkpoint_fixture` removes records and events whose review IDs are
the two round-three IDs and rewrites only the Phase-7 status row.  It leaves
every other live review, finding event, and status field untouched.

`validate_frozen_unsigned_phase7_report` then calls the ordinary content
validators with `frozen_checkpoint=True`.  In that mode:

- `_validate_artifact_bindings` deliberately skips live SHA equality for
  `reviews/reviews.json` and `reviews/finding-domains.json`;
- `_validate_unsigned_lifecycle` deliberately skips live SHA equality for
  `implementation_status.json`;
- no subsequent function serializes or content-addresses the three
  reconstructed unsigned objects and compares them with the corresponding
  frozen candidate bindings.

Final-transition validation constrains the last two review records, the last
two finding events, the exact Phase-7 row, and the aggregate.  Central review,
finding, and status validation ensures the remaining data are well formed,
but it does not establish that they are the same pre-transition data the
reviewers inspected.  In particular, a separate valid review/finding cycle or
a different nonempty status goal is outside the exact final delta while still
being semantically admissible.

### Benign unit reproduction

The reproduction used only in-memory copies returned by
`_final_transition_fixture`; it wrote no repository file.

1. Immediately before the two expected final reviews, insert a well-formed
   engineering `not_clear` review `P5A-P7-ENG-98` opening
   `P5A7-ENG-098`, followed by a well-formed clear review
   `P5A-P7-ENG-99` closing that one finding.
2. Immediately before the two expected final close events, insert the exact
   matching `opened` and `closed` events and renumber the event sequence.
3. Change only `implementation_status.json`'s nonempty `goal` text.
4. Call `_unsigned_checkpoint_fixture` and compare its three outputs with the
   three frozen parsed objects.  All three comparisons are false.
5. Call `validate_frozen_unsigned_phase7_report`, final content validation,
   and `_validate_final_transition` with these values.

All three validators returned normally and the probe printed
`BENIGN_CHANGED_UNSIGNED_PROJECTION_ACCEPTED`.  The canonical object digests
also prove that all three projected contents changed:

| Projection | Frozen canonical SHA-256 | Mutated projected canonical SHA-256 |
|---|---|---|
| review registry | `b27a18fd30fc377b26ec5745cdf8486ce7d374508cc69f1cc9ce732008d7eae8` | `53db85b5bb2b5ec54e257e57b5555eef6a4c14fc230bd6eec095955b77a2570` |
| finding registry | `a9d450973c976913a3b8e52043fd481f905030c71877896ce047572b830ee4b4` | `9977d352f6ba3399eda24b61c107e615feeb7c0ae9e68f57342bd641a2755698` |
| status registry | `c7d43e7ad22f18fa3493d7fc918f0fe7d61ab99c371c96d2e9190a67d016d1fd` | `76a243a5835d954db8771eff61a58401d94684b1fa8ff8d34f60c9edc91f4512` |

The frozen raw-file pins remain present in the report and final attestation
contract, but the accepted final state never proves that removing the exact
authorized final delta recovers objects matching those pins.  A final review
can therefore appear checkpoint-bound while final validation accepts a
different pre-transition registry/status prefix.  This violates the reviewed-
update and immutable-candidate contract and is a major acceptance defect.

### Required correction and acceptance criteria

1. Define an exact unsigned projection for all three mutable JSON domains:
   remove only the two authorized final review records and their two exact
   events, restore only the exact unsigned Phase-7 row, and preserve every
   other field and record.
2. Content-address that reconstructed projection and require equality with
   immutable candidate pins.  Because the existing pins address raw files
   with different renderings, use either exact frozen byte snapshots with an
   unambiguous delta/reconstruction procedure or explicit canonical-object
   digests committed into the candidate before the next reviews.  Merely
   checking that the live final hash differs from the old hash is insufficient.
3. Retain central semantic validation after the exact projection comparison;
   hash equality must not replace schema, lifecycle, review, or finding-domain
   checks.
4. Add independent final-mode rejection fixtures for an inserted otherwise-
   valid review, an inserted otherwise-valid finding cycle, a changed status
   goal, a changed earlier review/event/status row, and an unexpected removal
   from each frozen prefix.
5. Make the Phase-6 successor bridge delegate the corrected exact-projection
   validator, retaining its exact report-object/digest and stripped-domain
   checks.
6. Extend the disposable completed-stage tests so each changed-prefix fixture
   is rejected by Phase 6 and Phase 7 in normal and optimized modes, while the
   exact final delta still passes the complete manifest in both modes and the
   source repository remains byte-unchanged.

## Exact ordered 32-finding audit

Every ID in
`future_final_review_contract.each_review_audits_all_finding_ids` was audited
in the required order.  “Supported” below is an engineering audit result, not
a closure.  This review closes none.

| # | Finding ID | Engineering audit |
|---:|---|---|
| 1 | `R1-B1` | Supported: the objective is finite and field-scoped; full classification over `Q` and all 46 maximal taxonomy parents remain visibly `OPEN`. |
| 2 | `R1-B2` | Supported: Phase 6 binds the cap-free GF(2) exhaustion, theta survival, realization rigidity, scalar/Brent compatibility, rank-at-most-six exclusion, exact-value, and assembly chain. |
| 3 | `R1-B3` | Supported: the affine goal coset, row code with `M(epsilon)`, and syzygy code with `M*(epsilon)` remain separate typed domains through Phase 4, Phase 5, and the final registrations. |
| 4 | `R1-B4` | Supported: the Tait terminal uses only the declared graphic convention and exact `F7` minor; cographic, link, checkerboard, and Reidemeister consequences remain nonclaims. |
| 5 | `R1-M1` | Supported: the Phase-3 pair-groupoid and relation-cell tiers, trivial categorical isotropy, R1--R3 faithfulness, and source-dependent weight coboundary are certificate-bound. |
| 6 | `R1-M2` | Supported: constructor V1 remains `EXP_INCONCLUSIVE` with complete coverage; correspondence is not activated, and no broader knot or framework retirement is inferred. |
| 7 | `R1-M3` | Supported: attempt terminals are exactly `THM`, scoped `THM-NEG`, or `EXP_INCONCLUSIVE` with coverage; `REGISTERED` and signed deferral remain nonexecution dispositions. |
| 8 | `R1-M4` | Supported structurally: every F-13 instrument has a typed child, terminal attempt, exact formulation, or reviewed deferral, including module, analytical, Lasserre, and Z4 fronts. |
| 9 | `R1-M5` | Supported: chart weights 5--6 remain inconclusive while the separate cap-free GF(2) value chain is exact; no chart or field transport is made. |
| 10 | `R1-REC` | The finite-composition recommendation is implemented, but final integration approval remains withheld because `P5A7-ENG-006` breaks exact reviewed-checkpoint recovery. |
| 11 | `R2-1` | Supported: no maximal rational/general classification endpoint is promoted by Phase 7. |
| 12 | `R2-2A` | Supported: the missing GF(2) discrete, realization, scalar, lower-bound, value, and global assembly children have exact Phase-6 terminals. |
| 13 | `R2-2B` | Supported: all six relation kinds close only the fixed `RR-FOUNDATION-RELATION-BRIDGES/U2-GF2` child; the general parent remains `OPEN`. |
| 14 | `R2-2C` | Supported structurally: signed-Gram, local-generation, finite-normal-form, substitution, exact-Q tangent, and analytical fronts all have exact children, attempts, registrations, or deferrals. |
| 15 | `R2-3` | Supported: the canonical 114-row taxonomy has an exact resolution for each of its 46 `OPEN` parents, and global/manifest validators reject missing or reordered domains. |
| 16 | `R3-M1` | Supported: the corrected two-tier presentation has `A/K` isomorphic to `S`, trivial categorical isotropy, and no surviving 33,564-dimensional homotopy group. |
| 17 | `R3-M2` | Supported: characteristic-2 Jacobian rank 61 and nullity 23 are recomputed exactly and downstream work binds that GF(2) module rather than importing a rational result. |
| 18 | `R3-M3` | Supported: Phase 6 distinguishes 2,592 descriptors from 1,296 faithful target-fixing maps and restricts presentation equivalence to the certified stabilizer action. |
| 19 | `R3-M4` | Supported: signed atom lifts and integer-zero evaluation precede the capped saturated-kernel/torsion attempt, which remains honestly inconclusive where incomplete. |
| 20 | `R3-M5` | Supported: the historical inventory retains 120 anchored threads, 18 policy exclusions, the exact-word-distance row, and zero dangling research dispositions. |
| 21 | `R3-M6` | Supported: `P5-R1`, `P5-R2`, and `P5-R3` resolve to exact central review records and content-addressed source artifacts. |
| 22 | `P5A7-MATH-001` | Supported structurally: the current artifact has 16 records and 26 branches with closed required-field/type schemas, invariants, completion tests, and prose-cannot-substitute validation. |
| 23 | `P5A7-MATH-002` | Supported structurally: 22 exact contexts and 23 content-addressed sources separate C, Q, Z, GF(2), real-PSD, and Z/4Z domains and replace generic registry-only dependencies. |
| 24 | `P5A7-ENG-001` | Supported: Phase 6 accepts only the exact canonical report/digest and delegates the complete state-aware Phase-7 successor contract; stripped-domain and forged-digest fixtures pass by rejection. |
| 25 | `P5A7-ENG-002` | Supported: the full manifest contains exact ordered Plan-5 Phase 0--7 entries and rejects Phase 0--2 omissions, reordering, and marker loss. |
| 26 | `P5A7-ENG-003` | Supported for its reported cases: central status validation rejects Boolean phases, erased evidence/reviews, duplicate rows, and inexact Phase-7 lifecycle rows in unsigned and final paths. |
| 27 | `P5A7-ENG-004` | Supported: raw memo bytes are safely read and strictly reparsed; exact positive outcome, ID/role/reviewer/count/checkpoint/domain bindings, byte distinction, registry equality, and aggregate hashes are enforced. |
| 28 | `P5A7-MATH-003` | Supported structurally by the remediation: the quantum schema now fixes the CVZ singleton-weight upper functional, base-2 entropy convention, complete marginal-polytope domain, variational equality, finite-degree approximation boundary, and interval/symbolic output certificate. |
| 29 | `P5A7-MATH-004` | Supported structurally: the rational module branch now supplies six stable `Z_(2)` lattices, positive odd-denominator action/chain entries, stability proofs, exact reduction maps, and explicit even-denominator rejection. |
| 30 | `P5A7-MATH-005` | Supported structurally: W0--W6 now use Q/Z Boolean variables, bounded six-bit carries, 64 exact parity bridges, distinct characteristic-zero cardinality equations, and certificate-kind-specific closed rule sets. |
| 31 | `P5A7-MATH-006` | Supported structurally: the Vassiliev target is now the framed 4T-only quotient; 1T and implicit deframing are excluded, and the one-chord raw `gl_n` value `n^2` is an explicit convention witness. |
| 32 | `P5A7-ENG-005` | The nominal real-final transition is now usable and passes focused P6/P7 normal and optimized stage tests.  Exact predecessor recovery is still incomplete, but that distinct defect is recorded as `P5A7-ENG-006`; neither finding is closed here. |

The exact 32-ID list is unique.  The proposed close partition remains
disjoint and exhaustive: mathematics owns 22 IDs, while this engineering
review would own exactly the five `P5-R2` IDs and
`P5A7-ENG-001` through `P5A7-ENG-005`.  Because this review returns a new
major, its prospective ten-ID partition remains open.

## Exact source-ledger audit

All three ledgers remain ordered and `pending_final_review` in the integration
report.  Each record hash, finding order, normalization, and disposition
domain was checked.

| Ledger | Record SHA-256 | Exact finding domain | Audit result |
|---|---|---|---|
| `P5-R1` | `78f47e14a999fbc9f12791cdafa9b45282131484a766c445639cff374fcbd470` | `R1-B1`, `R1-B2`, `R1-B3`, `R1-B4`, `R1-M1`, `R1-M2`, `R1-M3`, `R1-M4`, `R1-M5`, `R1-REC` | Exact ten-ID source record and `R1-REC` normalization; prospective mathematics ownership only. |
| `P5-R2` | `4d0b72de28b48f65f44033dd0524a2f1efaae81fc4d412c6796fd5dbc3de0b28` | `R2-1`, `R2-2A`, `R2-2B`, `R2-2C`, `R2-3` | Exact five-ID source record and A/B/C-to-plan normalization; this review's prospective source-ledger authority, but not closed. |
| `P5-R3` | `e5b5d754748472712cd9cbd19efb2c773e5ccd9991d3f4d15baf90a8451c443c` | `R3-M1`, `R3-M2`, `R3-M3`, `R3-M4`, `R3-M5`, `R3-M6` | Exact six-ID source record; prospective mathematics ownership only. |

Their ordered union is exactly the first 21 IDs of the final-review contract.
This reviewer audited all three ledgers but has prospective close authority
only for `P5-R2`.  No ledger is split, waived, or closed by this memo.

## Phase-7 evidence-domain audit

- The integration report has 13 exact artifact bindings, 16 registrations,
  three source-review ledgers, four prior-review history records, ten terminal
  source bindings, five integration coverage ledgers, and four explicit
  nonclaims.  Its raw file hash and self-hash contract are enforced.
- The formulation artifact has 23 source bindings, 22 contexts, 16 records,
  and 26 branches.  The checker fixes required fields, types, invariant ASTs,
  completion tests, source IDs, branch order, contexts, and the round-three
  quantum/module/analytical/Vassiliev semantic corrections.
- The reviewed-source manifest binds Phase 0--6 predecessor gates plus the
  final-stage, central validator, and full-manifest sources.  Live hashes
  matched the supplied manifest at the checkpoint.
- The final-review contract orders all 32 findings for each reviewer,
  partitions 22 mathematics versus ten engineering closes without overlap,
  and partitions `P5-R1`/`P5-R3` versus `P5-R2` without splitting a ledger.
- Registration remains explicitly nonexecution.  Full classification over
  `Q`, field transport, framework retirement, census-to-analytic promotion,
  and unproved maximal-parent closure remain nonclaims.

These domains are internally consistent at the unsigned checkpoint.  The
finding is specifically that final mode accepts a different valid unsigned
prefix instead of proving identity with the checkpoint those domains name.

## Commands and results

| Check | Result |
|---|---|
| Initial and final `sha256sum` over all supplied frozen artifacts | PASS; every supplied hash matched and no checkpoint drift occurred. |
| Live unsigned state, review tail, finding tail, and absence of final aggregate/final registration | PASS; exact `in_progress` state with final artifacts absent. |
| `python p5_phase7_final_stage.py --focused` | PASS; real completed bytes, Phase 6 and Phase 7 normal/optimized runs, declared completed-stage mutation rejections, stage immutability, source immutability, and temporary cleanup all passed. |
| Static inspection of `p5_phase7_checks.py`, `p5_phase6_checks.py`, `p5_phase7_final_stage.py`, `validate_claims.py`, `verify_all.py`, both earlier engineering memos, all Phase-7 evidence domains, status/review/finding registries, and the three source-review artifacts | Completed; results recorded above. |
| Benign in-memory changed-prefix unit mutation | FAIL as an acceptance test: all three reconstructed objects differed from the frozen objects, but frozen-candidate content validation and final-transition validation accepted them. |
| Default completed-stage full-manifest rerun | Not run after the decisive acceptance defect was reproduced; the review coordinator directed that further broad runs stop.  The focused completed-stage path had already passed and the omitted broad run cannot repair the exact-projection acceptance gap. |

## Final outcome

**NOT CLEAR** — one major, `P5A7-ENG-006`.  The exact unsigned projection
must be bound to the immutable reviewed checkpoint and independently
re-reviewed before any finding or source ledger is closed or
`P5A-INTEGRATION` is marked complete.
