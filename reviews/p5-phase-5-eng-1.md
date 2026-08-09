# Plan 5 Phase 5 engineering review — round 1

Review ID: `P5A-P5-ENG-1`  
Reviewer: `/root/phase5_eng_review`  
Deliverable: `P5A-DIAGRAM-MATROID`  
Outcome: **NOT CLEAR**  
Counts: 0 blockers, 6 majors, 0 minors

## Findings

- `P5A5-ENG-001` (major): the public standalone diagram-shape verifier does
  not enforce the structural schema it claims to verify, and one malformed
  tuple escapes its declared error boundary.  Read-only `dataclasses.replace`
  probes against the canonical Strassen diagram showed that
  `verify_wiring_diagram_shape()` accepts all of: a nonhexadecimal
  `source_sha256` of `"z" * 64`; a rotation-system tuple in which the first
  vertex is duplicated and another vertex is omitted; and a signed face with
  `basis_index=999` in the fixed four-coordinate side.  Replacing
  `cover_sheets` by `(1,)` raises raw `IndexError`, not `WiringDiagramError`.
  The causes are visible at `wiring_diagram.py:344-347` (length-only digest),
  `:363-366` and `:413-418` (vertex count but no vertex-ID bijection), and
  `:379-392` (no basis upper bound and indexing before exact tuple length).
  The source-bound `verify_wiring_diagram()` later rejects the three accepted
  mutations by deterministic reconstruction, but `WiringDiagram.to_data()`
  calls only the incomplete shape verifier, so malformed typed diagrams can
  be exported as shape-verified data.  Require a lowercase 64-hex digest; an
  exact one-to-one vertex-ID domain equal to the strand-component domain;
  side-consistent basis bounds; exact two-entry sheet/sign tuples before
  indexing; exact bounded primitive fields throughout crossings, vertices,
  faces, strands, and PD entries; and normalization of every malformed public
  input to `WiringDiagramError`.  Add these four adversarial mutations, plus
  omitted/duplicate vertex and short component-pair cases, under normal and
  optimized acceptance.

- `P5A5-ENG-002` (major): diagram source admission is not fully exact or
  resource-bounded before caller-dispatched work and serialization.
  `_admit_source()` exact-checks `Decomposition`, `TensorSpace`, terms, and
  term count, but never exact-checks `decomposition.space.ring`; consequently
  a `BaseRing` subclass is admitted.  A subclass overriding `is_zero()` was
  reached through `decomposition.is_nonzero_presentation` and escaped as
  `RuntimeError("hostile ring method reached")`.  Separately, numerator and
  denominator magnitudes have no declared bound at `wiring_diagram.py:79-82`
  or `:103-117`.  A one-term exact rational presentation scaled by
  `10**5000` passes `_admit_source()` and then escapes as Python `ValueError`
  during JSON integer serialization.  This contradicts the bounded typed
  constructor boundary even though the canonical 128-prefix run uses small
  rational coefficients.  Before calling any ring method, equality,
  `to_json()`, `Fraction()`, or JSON conversion, require exact `BaseRing`
  storage and validate its fixed schema; validate every already-normalized
  scalar with exact primitive type and a declared numerator/denominator bit
  ceiling; then reconstruct only trusted presentation primitives.  Inputs
  beyond that implementation ceiling remain part of the honest constructor
  unexplored frontier.  Add hostile-ring, ring-subclass, over-bit integer,
  over-bit numerator, and over-bit denominator mutations in both modes, all
  rejecting deterministically with `WiringDiagramError` before serialization
  or ring-dispatched work.

- `P5A5-ENG-003` (major): the alleged pinned primary syzygy fixture is read
  unsafely and only bounded after full allocation.  At
  `matroid_polynomial.py:193-195`, `Path.read_bytes()` follows the path and
  allocates the complete payload before the 2,000,000-byte check.  A temporary
  directory probe that replaced `u2_syzygies_w4.json` by a symlink to the
  canonical file was accepted and returned all 3,000 and 31,500 records.
  Thus a malicious oversized or swapped artifact is consumed before the
  byte gate, and the loader itself has no regular-file/no-symlink/inode-stable
  admission.  Its JSON layer rejects duplicate keys, floats, and nonfinite
  values, but has no integer-token, nesting-depth, or node-count prelimits and
  the report does not persist a primary-fixture SHA-256.  The later registry
  file check and exact equality with independently recomputed circuits protect
  the canonical result, but occur too late to supply bounded admission.
  Introduce a pinned fixture digest and a safe bounded regular-file loader:
  `lstat` size/type before open, `O_NOFOLLOW` where available, post-open
  `fstat` inode/type/size reconciliation, and a cap-plus-one read loop.  Parse
  with explicit integer/depth/node limits suitable for the exact 34,500-record
  schema, persist the fixture digest in the canonical report, and add
  over-byte, symlink, hash, oversized-integer, over-depth, and over-node
  rejection fixtures in normal and optimized modes.

- `P5A5-ENG-004` (major): the production prerequisite terminal-record and
  certificate loader is called “strict” but lacks the Phase-5 bounded JSON
  defenses and performs a check-then-read path operation.  In
  `validate_claims.py:1377-1409`, `_strict_json_document()` first validates a
  path and then calls unbounded `path.read_bytes()`; it has no byte, integer
  digit, depth, or node ceiling, uses no descriptor-level no-follow/inode
  reconciliation, and invokes `json.loads` without `parse_float` or
  `parse_constant`.  Direct test overrides were accepted with both `1.0` and
  `NaN`, confirming that this parser is not strict JSON even though later
  terminal-record field schemas reject those particular placements.
  Duplicate-key and SHA checks are present, and a static symlink is rejected
  by `validate_repository_file`, but an oversized document is fully allocated
  and the validation/read race remains.  This is the exact loader that will
  ingest the final SHA-bound
  `P5-PREREQUISITE-TERMINAL-RECORD-V1` and
  `constructor_coverage_ledger`, so the unsigned-to-signed lifecycle must not
  close on this boundary.  Give terminal records and certificates explicit
  byte caps; use one safe descriptor-based bounded read; reject float,
  nonfinite, oversized-integer, over-depth, and over-node payloads; preserve
  duplicate-key, path, schema, reviewer, and SHA bindings; and add production-
  shaped mutations for every limit plus a symlink/race-safe-open test in both
  modes.  The dedicated Phase-5 checker's lifecycle branch is otherwise
  correct: the unsigned in-progress state requires `deferral: null`, its
  completed branch requires the two-review prerequisite deferral, and
  correspondence V1 receives no attempt terminal.  Finding
  `P5A5-ENG-006` addresses the missing duplicate enforcement in the central
  validator.

- `P5A5-ENG-005` (major): the two capped terminal certificates do not name
  the numeric resource limits that actually stopped their attempts.  In
  `diagram_coverage.json`, both top-level `declared_cap` and every constructor
  branch `cap` contain only “Phase-5 preregistered constructor execution cap”;
  the number 128 occurs only in the separate report and implementation.  In
  `matroid_coverage.json`, the orbit-compression `declared_cap` and branch
  `cap` contain only “Phase-5 orbit-frontier cap declared before execution”;
  the number 4,096 likewise occurs only in the separate report/code.  The
  evidence paths and SHA-256 values make those external artifacts traceable,
  but Plan 5 rule 4 requires the complete coverage ledger itself to name the
  cap that stopped every inconclusive attempt, and the constructor terminal-
  record contract specifically calls for a certificate “with the declared
  cap.”  A generic label is not the stopping threshold and permits an
  internally self-consistent taxonomy/certificate pair whose operational
  limit has silently changed elsewhere.  Put the exact numeric limits and
  measured units directly in the taxonomy cap contracts and every matching
  certificate/ledger entry (128 admitted presentations with the 129th
  preflight witness; 4,096 characters with only complete G16 orbits admitted).
  Bind the numeric report fields to those same contracts in the verifier,
  regenerate the canonical artifacts and pins, and add mutations showing
  that 127/129 or 4,095/4,097 mismatches are rejected even when the generic
  prose and source hash remain unchanged.

- `P5A5-ENG-006` (major): the central taxonomy validator does not fail closed
  when Phase 5 is marked complete without the mandatory correspondence
  prerequisite deferral.  At `validate_claims.py:2198-2212`,
  `correspondence_deferral_is_legal` permits `None` without consulting the
  `P5A-DIAGRAM-MATROID` status state, and
  `validate_taxonomy_deferrals()` simply continues past every null deferral.
  A read-only synthetic probe changed only that status row from
  `in_progress` to `complete`; `validate_registry_taxonomy(...,
  require_signed_deferrals=True)` accepted the completed state while
  `RR-P5-MOVE-CORRESPONDENCE/V1.deferral` remained null.  The Phase-5 checker
  has the missing coupling, but `validate_claims.py` is the central claims and
  taxonomy authority and can currently approve the forbidden state when
  called independently or through another consumer.  Couple the activation
  lifecycle to the actual status row centrally: before Phase-5 completion the
  current nonactivated candidate must have `deferral: null`; at completion
  after constructor `EXP_INCONCLUSIVE`, require the exact typed prerequisite
  deferral, terminal record/certificate, identical two Phase-5 clear review
  IDs, and the existing scope/engineering role independence.  Add a central-
  validator mutation built from an otherwise valid completed Phase-5 fixture
  whose only defect is the null deferral, plus wrong-terminal, wrong-review,
  and premature-deferral counterparts.  Keep the Phase-5 checker’s duplicate
  fail-closed assertion as defense in depth.

## Unaffected audited properties

- The canonical constructor report and `diagram_coverage.json` reproduce
  byte-for-byte.  The production attempt is honestly
  `EXP_INCONCLUSIVE`: it preflights 129 distinct members before constructing
  the admitted prefix of 128, records all five exact constructor branches and
  both remaining frontiers, and neither activates nor executes the
  correspondence target.  The expected-move table is in exact tuple order for
  all ten post-Phase-2 rewrite kinds, including `hub_expand` and
  `hub_collapse`; every row has zero research executions and no terminal.
- The source-bound canonical diagram reconstruction verifies strands,
  four-valent virtual crossings, cyclic incidence orders, the declared
  orientation-cover signs, and twice-used PD arcs on the deterministic and
  seeded fixtures.  Finding `P5A5-ENG-001` concerns the separately exposed
  shape/export boundary, not acceptance of the generated canonical diagrams.
- `GF2ColumnMatroid` has exact tuple/string/integer admission, rejects Boolean
  columns and subset indices, and is bounded to 1,000 elements and ambient
  dimension 64.  The full rank is 64 in both implementations.  An additional
  deterministic random-subset probe reconciled the bit oracle and
  `exact_linalg` on sizes 0, 1, 2, 3, 7, 16, 32, 64, 128, 256, 512, and
  1,000 (three samples per size).
- Enumerator families remain correctly separated.  Only
  `(S^perp,M(epsilon))` and `(S,M*(epsilon))` enter Greene checks; the affine
  goal coset is excluded.  The row-code branch asserts only `W0=1`; the
  syzygy branch independently reconciles support-rank extraction, column-XOR
  circuits, and the primary fixture at
  `[1,0,0,3000,31500]`; their remaining shells are completely named in the
  two-branch cap ledger.
- The real G16 orbit run checks its 4,096-character cap before expansion,
  admits 268 complete orbits containing 4,089 characters, verifies invariant
  output weight, and reconciles the exact complement counts with Burnside.
  No observed partial histogram is promoted to a complete shell.
- The F7 certificate has an exact 64-column basis, rank-61 contraction,
  disjoint 932-element deletion complement, seven canonical representatives,
  and all 128 quotient subset ranks.  The independent verifier rejects
  contraction, representative, quotient-coordinate, rank, and Boolean
  mutations.  Its `THM-NEG` is scoped only to the declared graphic
  `M(epsilon)` convention; cographic, link-polynomial, knot-class,
  Reidemeister, alternative-constructor, and framework claims remain OPEN.
- Canonical report/coverage reads in `p5_phase5_checks.py` do have pre-open and
  post-open regular-file/type/inode/size checks, bounded read loops,
  `O_NOFOLLOW`, strict ASCII JSON, duplicate/float/nonfinite/oversized-integer
  rejection, depth/node limits, exact ordered recursive matching, fixed
  SHA-256 values, and canonical regeneration.  Their committed adversarial
  tests exercise those paths.  Findings `P5A5-ENG-003` and `004` identify the
  two other JSON ingestion paths that do not reuse this hardened boundary.
- The claims, taxonomy, research outcomes, historical backlinks, status, and
  manifest preserve Phase 4 exactly and maintain monotone Phase 5-in-progress
  / Phase 6-pending / Phase 7-pending state.  The two exact chart claims are
  field/support scoped, all normative research rows remain OPEN, and the
  validator now permits the future signed prerequisite deferral without
  permitting a correspondence attempt terminal.
- The Phase-5 compatibility edit to the previously signed
  `p5_phase4_checks.py` is not outside the current review domain.  Its current
  SHA-256 is
  `874496d9a67539f553276162f0305b83d02d00d96ede13c01568cbba6e0be4b0`;
  the file appears explicitly in both
  `P5A-DIAGRAM-MATROID.artifacts` (`implementation_status.json:34`) and
  `PHASE5_CANDIDATE_ARTIFACTS` (`p5_phase5_checks.py:93`).  The exact tuple
  equality at `p5_phase5_checks.py:714-719` prevents its omission from the
  unsigned candidate, while the signed-artifact superset check retains it at
  closeout.  The full both-mode manifest also executed the current Phase-4
  checker successfully.  This supplementary point is CLEAR.

## Commands and results

- `python p5_phase5_checks.py` — PASS, ending in
  `P5 PHASE 5 CHECKS PASS`.
- `python -O p5_phase5_checks.py` — PASS, ending in
  `P5 PHASE 5 CHECKS PASS`.
- `python validate_claims.py` — PASS, reporting 23 live claims.
- `python -O validate_claims.py` — PASS, reporting 23 live claims.
- `python verify_all.py --suite full --mode both` — PASS in every normal and
  optimized entry, ending in `verification manifest: PASS (full, both)`.
- `git diff --check` — PASS.
- Random subset rank-oracle reconciliation — PASS for the sizes and samples
  listed above.
- Diagram structural probes — nonhex digest, duplicate vertex, and basis 999
  **ACCEPTED** by `verify_wiring_diagram_shape`; short cover tuple escaped as
  `IndexError`.
- Diagram admission probes — hostile `BaseRing` subclass escaped as
  `RuntimeError`; a `10**5000` scalar escaped as Python integer-serialization
  `ValueError`.
- Primary-fixture loader probe — a symlinked
  `u2_syzygies_w4.json` was **ACCEPTED** with exact shell lengths 3,000 and
  31,500.
- Terminal JSON parser probes — `1.0` and `NaN` were both **ACCEPTED** as
  parsed scalar values.
- Coverage-cap inspection — constructor and orbit ledger `cap` fields contain
  no numeric 128/4,096 thresholds; the separate report fields do.
- Central lifecycle probe —
  `validate_registry_taxonomy(..., require_signed_deferrals=True)`
  **ACCEPTED** a synthetic `P5A-DIAGRAM-MATROID.state="complete"` with the
  correspondence deferral still null.
- Compatibility-domain inspection — current `p5_phase4_checks.py` is present
  in both exact Phase-5 artifact domains; supplementary point (a) CLEAR.

## Frozen candidate

The exact reviewed SHA-256 values are:

- `bd3b0a9ab9a0231ec2a2df57f5a9346319ab645da508ad4c4b47d643d0489b8a`
  (`wiring_diagram.py`);
- `381f03e760f52dc65af660b2d0fe371e24019af3cf0f7317a786fb176480981f`
  (`wiring_diagram.md`);
- `039791bdc9d2f4fcb6f8b10982195db9629b2c71b2369d8797bc2583cbf6007d`
  (`diagram_coverage.json`);
- `661906d1c8660136e5a8d8cbb3945199be8aa395a308816403c9bd2d81a1a036`
  (`matroid_polynomial.py`);
- `331211df17e0568b3a773213f521938437826755dde359f6f83771b526d1422f`
  (`matroid_polynomial.md`);
- `de1bbc9b6d03f3626285c7a645cf5d2026342422b917ac082feb33e0c4398d8e`
  (`matroid_coverage.json`);
- `f520dcf3deca7f28423e38a781d8a1bfa824d83edad7e77f00a5e798bcccaf42`
  (`p5_phase5_checks.py`);
- `874496d9a67539f553276162f0305b83d02d00d96ede13c01568cbba6e0be4b0`
  (`p5_phase4_checks.py`);
- `23b18ff33c4a5beb3dfc5e92b78dc65ef4e3cf2f2a0af431b259bf264d08a818`
  (`evidence/p5-phase-5-diagram-matroid.json`);
- `bd9b24f2e08324ef9e73b83f2153c8633fd0e293dbc14eabacb16a53d2b23e67`
  (`gadget_prop.py`);
- `13e39fdf323a4a70b491e63378841f6660f521156450a78e73dd1dc0d14e955d`
  (`u2_syzygies_w4.json`);
- `3cc45ab4235a6e90958d7ad0b86dfede257fa976cd264083a6f64dfdf75dcbc4`
  (`claims_registry.json`);
- `37bf8c9be18f0a3dbb507b9c94ffff0e3a53dc0364d09c6dce44884694a56e6e`
  (`registry_taxonomy.json`);
- `d17a738a37dd049414eb6152a7d1cfb1d7a05a0d10d722b341d8e310c682569e`
  (`research-registry.md`);
- `f78c4770d5668b115c9d78df2e279052322016f740f23dbdbf821e0581754513`
  (`historical_threads.json`);
- `5b65ee6767d7363495766274a5fd56795b9ef19a781af8b141f336095613a31f`
  (`implementation_status.json`);
- `92b3b1b50ddf222c21c7f53e828977532816de583037a75f880643cec9114db0`
  (`validate_claims.py`); and
- `7e6310ed508bfd8bae4c32a4d118aee3f8a4a832d88e28e76c52726cee3072cb`
  (`verify_all.py`).

## Proposed central review record

```json
{
  "id": "P5A-P5-ENG-1",
  "phase": 5,
  "role": "engineering",
  "reviewer": "/root/phase5_eng_review",
  "outcome": "not_clear",
  "counts": {"blockers": 0, "majors": 6, "minors": 0},
  "reviewed_deliverables": ["P5A-DIAGRAM-MATROID"],
  "findings": [
    "P5A5-ENG-001",
    "P5A5-ENG-002",
    "P5A5-ENG-003",
    "P5A5-ENG-004",
    "P5A5-ENG-005",
    "P5A5-ENG-006"
  ],
  "closes": []
}
```

No Phase-5 engineering approval is granted.  All six findings require
targeted repair and independent engineering re-review before Phase 6 starts.
