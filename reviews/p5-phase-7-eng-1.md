# Plan-5 Phase 7 engineering review

- Review ID: `P5A-P7-ENG-1`
- Role: `engineering`
- Reviewer: `/root/phase7_eng_review`
- Deliverable: `P5A-INTEGRATION`
- Date: 2026-08-08
- Outcome: **NOT CLEAR**
- Counts: **0 blockers, 4 majors, 0 minors**

## Frozen unsigned checkpoint

The checkpoint was hash-verified before inspection.  The same hash set was
rechecked after all read-only probes and before this memo was returned.

| Artifact | SHA-256 |
|---|---|
| `plan-5.md` | `9657d6add2c1603989c1742daa08e8b492700f7a3f970052a5f367442ab564a1` |
| `registry_taxonomy.json` | `97b93a7144108fae3fbdb1e39bf064cd68ef603359398edc5d3a1f6c047a3638` |
| `evidence/p5-phase-7-integration.json` | `2dfaf6263f6b4e49a80823c8955164a0fa6501863d3b8a308f9c19474117bae9` |
| `evidence/p5-phase-7-reviewed-sources.json` | `0941e485d938457da67d44c974e6568f827a57383d4ad0a7c2d23e7c92a454e4` |
| `implementation_status.json` | `8a648a3323b79ffbcb8c27c8fda83693390625ecdc6789c6c7f0478b2a5284f1` |
| `p5_phase7_checks.py` | `639d0c0009e5fbc3bbd14dc4da9867dcc408f4fb8a9a5b6dfb33291835d01ddf` |
| `p5_phase6_checks.py` | `fd031a796dc2c8f770ae3dc308559cfb6b002a9fd801ce4710894814ef2d5b36` |
| `validate_claims.py` | `ebca8984631c598d4063803d6def33604fc217be2ef9560a51fc5cb2dec70c11` |
| `verify_all.py` | `ab9fa76d896a58b3af394268a1f8e49f791c024803b889e034eb090947eb862a` |

The canonical SHA-256 of the 114 normative taxonomy rows recomputes to
`78b768038d120b9e3e6fba4fceb0372d60dd3bfbc432be99ba2edfa610709e5d`.
The integration payload self-hash recomputes to
`9c723ea75e16d1e2f37f8868f578fb73591c3bcfb31f4acd9bd0403f166884a8`.

At the frozen checkpoint, `P5A-INTEGRATION` was exactly `in_progress`, its
aggregate-evidence and review-ID lists were empty, and its waiver was null.
There were 95 registered reviews ending at `P5A-P6-ENG-16` and 87 finding
events ending at sequence 86; neither final Phase-7 review ID nor a final
Phase-7 close event or aggregate was present.  Review-only memos produced by
the two current reviewers are not registration or completion records.

## Commands and results

| Check | Result |
|---|---|
| Initial and final `sha256sum` over the nine frozen artifacts above | PASS; exact supplied hashes |
| `python p5_phase0_checks.py` through `python p5_phase7_checks.py` | PASS for all eight gates |
| `python -O p5_phase0_checks.py` through `python -O p5_phase7_checks.py` | PASS for all eight gates |
| `python validate_claims.py` and `python -O validate_claims.py` | PASS |
| `python verify_all.py --suite full --mode both` | PASS; normal and optimized manifests completed |
| Parse every repository `*.json` with `python -m json.tool` | PASS |
| In-memory `compile(..., dont_inherit=True)` over all Python sources | PASS, 87 files |
| `git diff --check` | PASS |
| Diff normal versus optimized `p5_phase7_checks.py` output | PASS; identical output SHA-256 `729ac3fd303674b30d254f2a8ddd5ba182850050d6d5e09468e10e44dbd02bf5` |
| Built-in Phase-7 duplicate-key/float/size/symlink/EOF/overlong/non-bytes/read-error/descriptor-mutation/pathname-mutation/close-error fixtures | PASS |
| Built-in unsigned and simulated-final hostile mutations | PASS for the covered mutation set |

The full-suite PASS does not cure the findings below: findings 001 and 004
are demonstrated by direct in-memory calls to the affected validators, and
finding 002 concerns scripts absent from that suite's manifest.

## Exact source-review ledger audit

All three source ledgers are present in the canonical integration report,
ordered `P5-R1`, `P5-R2`, `P5-R3`, and remain
`pending_final_review`.  Each ledger exactly matches its source review record,
source finding order, and source-record bytes:

| Ledger | Finding count | Record | Record SHA-256 | Audit |
|---|---:|---|---|---|
| `P5-R1` | 10 | `reviews/p5-review-1.md` | `78f47e14a999fbc9f12791cdafa9b45282131484a766c445639cff374fcbd470` | exact; includes `R1-REC` normalization |
| `P5-R2` | 5 | `reviews/p5-review-2.md` | `4d0b72de28b48f65f44033dd0524a2f1efaae81fc4d412c6796fd5dbc3de0b28` | exact; source IDs `R2-2A/B/C` normalize to plan spellings `R2-2a/b/c` |
| `P5-R3` | 6 | `reviews/p5-review-3.md` | `e5b5d754748472712cd9cbd19efb2c773e5ccd9991d3f4d15baf90a8451c443c` | exact |

The 21 IDs are unique.  Both planned final reviews are required to audit all
21.  Their collective close partition is disjoint and exhaustive: the
mathematics/scope review closes the 10 `P5-R1` and 6 `P5-R3` IDs and the
engineering review closes the 5 `P5-R2` IDs.  The source-ledger partition is
therefore `P5-R1` plus `P5-R3` versus `P5-R2`, with no split ledger.

## Independent 21-finding disposition audit

Every source ID was inspected independently against its source review, the
in-place disposition in `plan-5.md` section 2, the final taxonomy, the named
terminal evidence, and the corresponding normal/optimized gate.  This table
records the audit even though engineering findings below prevent closure.

| Finding ID | Disposition and evidence audited |
|---|---|
| `R1-B1` | Objective is honestly renamed/scoped in the preamble and section 15; all 46 maximal taxonomy parents remain `OPEN`, including rational/global classification endpoints. |
| `R1-B2` | Phase 6 implements and verifies the complete GF(2) four-obligation chain and exact-value chain: exhaustion, theta survival, realization rigidity, scalar compatibility, rank-at-most-six exclusion, and assembly; rational parents remain `OPEN`. |
| `R1-B3` | Plan section 3 rule 6 and Phase 4/5 evidence keep the affine goal coset, row code with `M(epsilon)`, and syzygy code with `M*(epsilon)` distinct; Phase 5 verifies the typed Greene and signed-coset boundaries. |
| `R1-B4` | Phase 5 uses the declared graphic-`M(epsilon)` convention and an exact `F7` minor certificate to terminate only that Tait branch `THM-NEG`; cographic/link/Reidemeister alternatives remain nonclaims. |
| `R1-M1` | Phase 3 certifies the corrected pair-groupoid/two-tier boundary-complex statement, R1--R3 faithfulness, trivial isotropy, and source-dependent weight coboundary; the 33,564 cells are not promoted to a homotopy group. |
| `R1-M2` | The V1 diagram constructor is scoped exactly and terminates `EXP_INCONCLUSIVE` with `diagram_coverage.json`; no constructor counterexample or bounded prefix retires the broader knot framework. |
| `R1-M3` | Attempt taxonomy rows terminate only `THM`, `THM-NEG`, or `EXP_INCONCLUSIVE`; the latter carry exact caps and unexplored-frontier ledgers.  Phase 4/5/6/7 terminal checks passed. |
| `R1-M4` | The F-13 instrument cluster has typed children, attempts, registration formulations, or signed Phase-0 deferrals.  U3, exact-Q, integral-kernel, weight-six, Z4, and exact-Lasserre boundaries are all explicit. |
| `R1-M5` | Section 9 makes the chart exact-value composition conditional on solved weights through six.  The real W5--W6 attempt exceeded its declared cap, so both chart children correctly remain `EXP_INCONCLUSIVE` with complete frontiers; the separate field-complete GF(2) value chain is certified in Phase 6 and is not conflated with the chart. |
| `R1-REC` | The objective, Phases 3--7, and section 15 implement the recommendation's finite-composition/classification-facing scope and preserve the explicit rational/general-field non-goals. |
| `R2-1` | The preamble, taxonomy partition, research registry, and nonclaims consistently leave full classification and its maximal constituents `OPEN`. |
| `R2-2A` | The previously missing GF(2) rank-seven, realization-rigidity, scalar-compatibility, rank-at-most-six, intrinsic-lower-bound, exact-value, and assembly results are all covered by the certified Phase-6 chain without field transport. |
| `R2-2B` | `RR-FOUNDATION-RELATION-BRIDGES/U2-GF2` is closed by the exact Phase-3 six-kind typed bridge report; the general parent remains `OPEN`. |
| `R2-2C` | The signed-Gram, bounded generation, finite-normal-form, substitution, exact-Q tangent, and analytical weight-six fronts all have explicit terminal children/attempts/registrations or reviewed deferrals in the 114-row taxonomy. |
| `R2-3` | The validator-level global audit and section-13 reconciliation cover every maximal parent; each has terminal/registered children or an independently signed deferral. |
| `R3-M1` | The Phase-3 theorem uses `S = ker(epsilon)`, a pair groupoid with trivial isotropy, an injective relation-cell complex, and a source-dependent cost coboundary; stale kernel-homotopy wording is mutation-checked away. |
| `R3-M2` | Phase 1 exactly recomputes the GF(2) Jacobian rank/nullity and binds downstream tangent work to that recomputed module; the rational value is not imported as evidence. |
| `R3-M3` | Phase 6 records the 2,592-descriptor overcount as `THM-NEG`, certifies the corrected 1,296 faithful target-fixing maps and order-36 presentation stabilizer, and keeps broader stabilizer endpoints `OPEN`. |
| `R3-M4` | Phase 3 verifies signed/oriented integer atom lifts and integer-zero evaluation before the declared algebra cap; saturated-kernel/torsion work terminates `EXP_INCONCLUSIVE` with the remaining frontier, not as a theorem. |
| `R3-M5` | `historical_threads.json` has 120 anchored threads, 18 policy exclusions, the pinned inventory hash, and zero dangling research dispositions; the exact-word-distance row and its upper-11 child are present. |
| `R3-M6` | `P5-R1`, `P5-R2`, and `P5-R3` have repository review artifacts and exact review-registry records; all plan/claim/research review-like citations resolve. |

## Findings

### `P5A7-ENG-001` — major — Phase 6 accepts non-exact Phase-7 successor reports

`p5_phase6_checks.py::_verify_taxonomy_successor_transition` receives the
loaded Phase-7 report SHA-256 but checks only that it is a 64-character
string.  Its semantic checks cover identity, self-hash, taxonomy-transition
metadata, selected artifact bindings, and the status row, but not the rest of
the purported successor report.

A read-only in-memory probe deep-copied the canonical report, made each
mutation separately, recomputed `payload_sha256_without_self`, supplied
`"0" * 64` as the report digest, and called the bridge validator.  All seven
were **ACCEPTED**:

- `nonclaims = []`;
- `registrations = []`;
- `source_review_ledgers = []`;
- `future_final_review_contract = {}`;
- `terminal_source_bindings = []`;
- `integration_coverage_ledgers = []`;
- `historical_threads = {}`.

Thus the predecessor gate does not accept only the exact unsigned/final
successor and its existing hostile mutations do not cover the omitted
domains.  The Phase-7 gate's raw hash would reject these reports, but that
does not repair the independent Phase-6 predecessor acceptance contract.
Use the exact Phase-7 validator (a one-way import is non-circular), or validate
the complete successor schema/content, and add mutations for every omitted
domain and a forged supplied digest.

### `P5A7-ENG-002` — major — the full Plan-5 manifest omits required Phase 0--2 gates

`verify_all.py::ALL_ENTRIES` contains `p5_phase3_checks.py` through
`p5_phase7_checks.py`, but contains no entry for `p5_phase0_checks.py`,
`p5_phase1_checks.py`, or `p5_phase2_checks.py`.  Moreover,
`validate_manifest_traceability` explicitly permits only
`P5A-INTEGRATION` among `P5A-*` deliverable entries, so it codifies rather
than detects the omission.

The standalone Phase 0--2 commands pass, but
`python verify_all.py --suite full --mode both` never executes them.  Hashing
their checker sources is not equivalent to running the acceptance commands:
for example, no full-manifest entry imports or recomputes
`symmetry_decomposition.py`, which is a required `P5A-SYMMETRY` artifact and
is validated by `p5_phase1_checks.py`.  The full suite can therefore report
PASS without demonstrating every Plan-5 ENG acceptance ID in both modes, as
required by sections 12 and 15.  Add exact Phase 0--2 manifest entries (and
their pinned markers/traceability rules) so the full suite executes all eight
Plan-5 phase gates.

### `P5A7-ENG-003` — major — Phase 7 accepts malformed prerequisite lifecycle state

The unsigned validator checks that earlier `P5A-*` rows have state
`complete`, but it neither calls `validate_status` nor validates their exact
schema, IDs, phases, evidence, reviews, artifacts, or uniqueness.  The final
transition repeats only the state check.  Because `implementation_status.json`
cannot be raw-hash-bound across the intended unsigned-to-final transition,
these semantic checks are the only Phase-7 protection for that live file.

Separate read-only in-memory mutations of the live status were all
**ACCEPTED** by `validate_phase7_report`:

- change `P5A-SYMMETRY.phase` from integer `1` to Boolean `true`;
- erase `P5A-CLASSIFICATION-ASSEMBLIES.evidence`;
- erase `P5A-PROP-SIGNATURE.review_ids`;
- append a duplicate deliverable row.

This defeats exact type/Boolean/schema/duplicate/lifecycle requirements and
allows an unsigned Phase-7 acceptance command to pass after prerequisite
signatures are removed.  Validate the complete status registry first, then
enforce the exact Phase-7 row/transition, and add these four hostile fixtures
in normal and optimized modes.

### `P5A7-ENG-004` — major — duplicate NOT CLEAR memos satisfy the final memo attestation

`_load_live_final_transition_evidence` tests only that each memo contains its
review ID, `P5A-INTEGRATION`, the substring `CLEAR`, all 21 finding strings,
and all three ledger strings.  Therefore `Outcome: **NOT CLEAR**` satisfies
the `CLEAR` test.  It also does not require the two memo byte strings to be
distinct or bind each memo to the registered role, reviewer, zero counts, or
exact checkpoint hashes.

A read-only monkeypatch supplied the same synthetic memo bytes for both fixed
memo paths.  The bytes named both review IDs, the deliverable, every finding
and ledger, and `Outcome: **NOT CLEAR**`.  With the otherwise-valid simulated
review records, events, status, and aggregate,
`_load_live_final_transition_evidence` followed by
`_validate_final_transition` printed
`FINAL_TRANSITION_ACCEPTED_DUPLICATE_NOT_CLEAR_MEMOS` and returned normally.

Require an exact positive outcome marker rather than a substring, bind each
memo to its own ID/role/reviewer/counts/checkpoint, require byte-distinct
memos, and add hostile near-final fixtures for `NOT CLEAR`, duplicated memo
bytes, wrong reviewer/role, and missing checkpoint bindings.

## Conclusion

The registration data, taxonomy reconciliation, historical inventory,
source-review ledgers, 21 finding dispositions, deterministic current
outputs, and covered hostile reader/schema mutations are internally
consistent.  The four major acceptance/lifecycle gaps above nevertheless
allow inexact predecessor state, incomplete full-suite execution, malformed
prerequisite state, or contradictory review evidence to pass.  No source
finding or source ledger should be closed and `P5A-INTEGRATION` must remain
`in_progress` until these findings are fixed and independently re-reviewed.

Final outcome: **NOT CLEAR**
