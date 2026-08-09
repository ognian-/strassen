# Plan-5 Phase 7 engineering review — round 2

- Review ID: `P5A-P7-ENG-2`
- Role: `engineering`
- Reviewer: `/root/phase7_eng_review_round2`
- Deliverable: `P5A-INTEGRATION`
- Date: 2026-08-08
- Outcome: **NOT CLEAR**
- Counts: **0 blockers, 1 major, 0 minors**
- Findings: `P5A7-ENG-005`
- Closes: none

## Decision

The four round-one engineering findings are repaired at the frozen unsigned
checkpoint. Direct independent probes reject the stripped-successor,
incomplete-manifest, malformed-status, and contradictory-memo attacks that
previously passed. The current unsigned gates pass in normal and optimized
modes.

The deliverable is nevertheless not engineering-clear. Its simulated final
transition does not model the required changes to live filesystem bytes. Once
the final reviews and finding events are registered and the status becomes
complete, the frozen report's pre-transition hashes necessarily differ from
the live review, finding, and status files. Both the Phase-7 gate and the
Phase-6 predecessor bridge then reject the legitimate final state. This makes
the required final acceptance transition unusable.

No finding or source ledger is closed by this review, and no final attestation
is emitted.

## Frozen unsigned checkpoint

The supplied checkpoint pins matched before and after the review:

| Artifact | SHA-256 |
|---|---|
| `p5_phase6_checks.py` | `f323a13ea4ca64a1b4c11bd4fa384ec4ee01205d435a676ba70fe042d6a7b846` |
| `evidence/p5-phase-7-reviewed-sources.json` | `f5c045dbc16e42ce823c25a12882f5a94eafba6c6923134112cf43e47218c9f3` |
| `evidence/p5-phase-7-integration.json` | `551fd6996aa9ffb05a16627981d821c06ca01528e71acc210a85d836a414672c` |
| `p5_phase7_checks.py` | `856ef3a591b4182eb263a54de9e40145d1943d7b06de3125ee6ed6d70d93bd17` |

Additional checkpoint values audited were:

| Artifact | SHA-256 |
|---|---|
| `plan-5.md` | `9657d6add2c1603989c1742daa08e8b492700f7a3f970052a5f367442ab564a1` |
| `registry_taxonomy.json` | `bb515e7d43a4fd71c4de67b5bc26a9af5b7286dbd4b290c732ca6c56635485ef` |
| `evidence/p5-phase-7-formulations.json` | `fccf564c3c814c52df83294dfa09ec29edf86af7b280caf2269ae241b24dd7f8` |
| `implementation_status.json` | `dd7108a664371ba68658cf1fc5c70764abf413eab29de39722a7d769ec8ca93d` |
| `validate_claims.py` | `8bc98f5fffda24955d53d9f03d62c3df03fcce110ae847e30bf013487b59defc` |
| `verify_all.py` | `36dfdceeaebf92b58aaeae508665ac0c36eac020914ac16f37d0481843476d1f` |
| `reviews/reviews.json` | `f1196cd9f8e636ed310924cb80a5110a2b46ad1af8530bfc3380aa870824c430` |
| `reviews/finding-domains.json` | `d40c2ea215a4bfef4380645ffe794b7e2040e122fe2eab48b555470091fed0e8` |

The integration payload self-hash recomputes to
`96eb32ab55ca267ce4dd17104babbda7e196e57ae32ac37132196c8dc0c298a1`;
the formulation payload self-hash recomputes to
`82116e490f4b103ad3a09eabc0bb3f78099dedb3a0895ef5c9881e4587a1755a`.
`P5A-INTEGRATION` remains exactly `in_progress`, with empty evidence and
review-ID arrays and a null waiver. Neither planned final review is registered,
and finding events 87 and 88 remain the two round-one `opened` events.

## Round-one engineering remediation audit

### `P5A7-ENG-001` — repaired at the unsigned checkpoint

`p5_phase6_checks.py` now requires the exact canonical Phase-7 evidence
digest, compares the supplied object with the canonical live report, delegates
the full successor content contract to the Phase-7 validator, and binds the
reviewed-source manifest. An independent direct probe separately stripped
each of these nine domains and recomputed the report self-hash:

- `unsigned_lifecycle_binding`;
- `nonclaims`;
- `registrations`;
- `source_review_ledgers`;
- `review_round_history`;
- `future_final_review_contract`;
- `terminal_source_bindings`;
- `integration_coverage_ledgers`;
- `historical_threads`.

All nine were rejected with `Phase6VerificationError`; a canonical report
paired with a forged supplied digest was also rejected.

### `P5A7-ENG-002` — repaired

`verify_all.py::ALL_ENTRIES` contains `p5_phase0_checks.py` through
`p5_phase7_checks.py` in exact order. Phases 0, 1, 2, and 7 have exact
deliverable mappings and pinned marker tuples; Phases 3 through 6 retain their
claim mappings. Independent manifest mutations omitting each Phase 0–2 gate,
swapping Phase 0 and 1, or removing a Phase-2 marker were all rejected by
`validate_manifest_traceability`.

### `P5A7-ENG-003` — repaired

The unsigned validator now calls central `validate_status`, and the final
transition validates an exact in-progress prerequisite projection before its
final-row checks. The following were each rejected in both unsigned and
simulated-final validation:

- Boolean `P5A-SYMMETRY.phase`;
- erased Phase-6 evidence;
- erased Phase-2 review IDs;
- a duplicate prerequisite deliverable row.

### `P5A7-ENG-004` — repaired

The memo parser requires exactly one positive outcome marker, forbids negative
outcome text, parses one strict ASCII JSON attestation, binds its exact review
ID, role, reviewer, deliverable, zero counts, checkpoint list, ordered 27-ID
audit domain, and three-ledger audit domain, and requires byte-distinct memo
files. Direct mutations for a contradictory negative outcome, duplicate memo
bytes, wrong role, wrong reviewer, nonzero counts, a missing or forged
checkpoint, a missing audited finding, and a missing source ledger were all
rejected. The exact synthetic pair and in-memory final transition were
accepted.

## Finding

### `P5A7-ENG-005` — major — the frozen checkpoint cannot replay after the required final filesystem transition

The final-transition simulation changes copies of `reviews/reviews.json`,
`reviews/finding-domains.json`, and `implementation_status.json` only in
memory. It then validates the integration report while the corresponding live
files still have their unsigned checkpoint bytes. This misses three failures
that occur after a real final transition:

1. `_validate_phase7_content(..., allow_final=True)` unconditionally calls
   `_validate_artifact_bindings`. That helper compares the integration
   report's pre-transition bindings for `reviews/reviews.json` and
   `reviews/finding-domains.json` with the live file hashes. Registering the
   two final reviews and their close events necessarily changes both files,
   so the legitimate final state is rejected before final-transition
   semantics are checked.
2. `p5_phase7_checks.py::main` calls the final-aware live-successor validator,
   but then unconditionally creates an unsigned projection and calls
   `validate_phase7_report` again. `_validate_unsigned_lifecycle` compares the
   frozen pre-transition `unsigned_lifecycle_binding` with the live, completed
   `implementation_status.json` hash. The required status update therefore
   makes this second validation fail.
3. `p5_phase6_checks.py::_verify_taxonomy_successor_transition` delegates to
   the same unsigned validator. In a real final state it encounters the
   changed live review/finding hashes and rejects the otherwise exact final
   successor before its final status-row check can establish acceptance.

An in-memory filesystem-hash model used the exact final-transition fixture and
serialized its future registries. The modeled hashes changed as follows:

| Required live mutation | Unsigned SHA-256 | Modeled final SHA-256 |
|---|---|---|
| `reviews/reviews.json` | `f1196cd9f8e636ed310924cb80a5110a2b46ad1af8530bfc3380aa870824c430` | `5c52a2cf6a843f241d51d7a5319438201da9db6a20e57df4f88bd94861a965de` |
| `reviews/finding-domains.json` | `d40c2ea215a4bfef4380645ffe794b7e2040e122fe2eab48b555470091fed0e8` | `cb08cbdc5b2b2f87c24d3c28e274050865edcb7c473f71c1ec2893f1c05c372f` |
| `implementation_status.json` | `dd7108a664371ba68658cf1fc5c70764abf413eab29de39722a7d769ec8ca93d` | `630b2d84d5d33ee3fc1118d22bfdc1bd32de7278c4162be6bc16143bc02812e7` |

With those modeled live hashes, the three independent reproductions failed
exactly as follows:

```text
FINAL_CONTENT_REJECTED: reviews/reviews.json: artifact hash mismatch
MAIN_UNSIGNED_REPLAY_REJECTED: unsigned Phase-7 status binding changed
PHASE6_FINAL_SUCCESSOR_REJECTED: Phase-7 successor integration report failed central validation: reviews/reviews.json: artifact hash mismatch
```

This is not a hypothetical hostile mutation. Those file changes are mandated
by the candidate's own final-review contract. Consequently the final
`python p5_phase7_checks.py`, `python -O p5_phase7_checks.py`, predecessor
Phase-6 gates, and full manifest cannot all pass after completion while the
reviewed checkpoint remains frozen.

### Required correction and acceptance criteria

1. Preserve the exact frozen candidate and its reviewer checkpoint bindings;
   do not rewrite the candidate after review merely to chase mutable hashes.
2. Distinguish immutable pre-transition bindings from mutable live-final
   files. In final mode, validate the live final review/finding/status content
   against the exact transition contract while checking the old digests as
   checkpoint pins through the attestations and aggregate evidence.
3. Remove the unconditional unsigned live-hash replay in `main`, or replay an
   explicitly supplied frozen unsigned snapshot rather than comparing it to
   completed live bytes.
4. Make the Phase-6 successor bridge use the same final-aware exact validator,
   while retaining exact raw digest/object equality and all stripped-domain
   attacks.
5. Add a filesystem-faithful disposable-stage fixture that writes the exact
   future review registry, finding events, completed status, two final memos,
   and aggregate evidence, then runs Phase 6 and Phase 7 in normal and `-O`.
   The fixture must preserve the reviewed candidate hash and reject missing,
   reordered, forged, or stale transition material.
6. Run `verify_all.py --suite full --mode both` against that real completed
   stage, not only against the unsigned repository and in-memory objects.

## Exact ordered 27-finding audit

Every ID in
`future_final_review_contract.each_review_audits_all_finding_ids` was audited
in its declared order. “Supported” below is an audit result, not a closure;
this NOT CLEAR review closes none.

| # | Finding ID | Engineering audit |
|---:|---|---|
| 1 | `R1-B1` | Supported: the objective and section 15 state finite, field-scoped completion honestly; all 46 maximal parents remain `OPEN`. |
| 2 | `R1-B2` | Supported: Phase 6 binds the complete GF(2) exhaustion, theta, realization, scalar/Brent, rank-at-most-six, value, and assembly chain. |
| 3 | `R1-B3` | Supported: Phase 5 keeps affine goal-coset, row-code/`M(epsilon)`, and syzygy-code/`M*(epsilon)` data in distinct typed branches. |
| 4 | `R1-B4` | Supported: the exact `F7` minor closes only the declared graphic convention; cographic, link, and Reidemeister consequences remain nonclaims. |
| 5 | `R1-M1` | Supported: Phase 3 verifies the pair-groupoid, relation-cell inclusion, trivial isotropy, R1–R3 faithfulness, and source-dependent weight coboundary. |
| 6 | `R1-M2` | Supported: constructor V1 is ledgered `EXP_INCONCLUSIVE`; correspondence is not activated, and broader knot/framework claims remain open. |
| 7 | `R1-M3` | Supported: attempt rows use only `THM`, scoped `THM-NEG`, or `EXP_INCONCLUSIVE`, with caps and unexplored frontiers where required. |
| 8 | `R1-M4` | Supported structurally: the F-13 cluster has typed terminal children, exact structured registrations, attempts, or signed deferrals; mathematical approval remains the independent mathematics review's domain. |
| 9 | `R1-M5` | Supported: chart weights 5–6 remain honestly inconclusive, while the separate cap-free GF(2) exact-value chain is certified without field/chart transport. |
| 10 | `R1-REC` | Supported in scope and traceability: the objective, classifications, and explicit rational/general-field non-goals match the recommendation; overall approval remains withheld by `P5A7-ENG-005`. |
| 11 | `R2-1` | Supported: no maximal rational/general classification endpoint is promoted; Phase 7 explicitly disclaims full classification over `Q`. |
| 12 | `R2-2A` | Supported: all previously missing GF(2) lower-bound/value, realization, scalar, exhaustive-infeasibility, and assembly children have certificate-bound Phase-6 terminals. |
| 13 | `R2-2B` | Supported: the six-kind relation bridge is closed only at `RR-FOUNDATION-RELATION-BRIDGES/U2-GF2`; the general parent remains `OPEN`. |
| 14 | `R2-2C` | Supported structurally: signed-Gram, local generation, finite-normal-form, substitution, exact-Q tangent, and analytical fronts have exact terminals or structured registration/deferral records. |
| 15 | `R2-3` | Supported: the canonical 114-row taxonomy has an exact resolution for every one of its 46 `OPEN` parents, and manifest/global validators reject omission or reordering. |
| 16 | `R3-M1` | Supported: the Phase-3 two-tier statement records `A/K ~= S`, trivial categorical isotropy, and no surviving 33,564-dimensional homotopy group. |
| 17 | `R3-M2` | Supported: Phase 1 exactly recomputes the GF(2) Jacobian rank/nullity and binds downstream work to that characteristic-2 module. |
| 18 | `R3-M3` | Supported: Phase 6 distinguishes 2,592 descriptors from 1,296 faithful target maps and restricts the fixed-presentation action to its certified stabilizer. |
| 19 | `R3-M4` | Supported: signed/oriented integer atom lifts and integer-zero evaluation precede the capped kernel/torsion attempt, whose remaining work is `EXP_INCONCLUSIVE`. |
| 20 | `R3-M5` | Supported: 120 anchored historical threads, 18 policy exclusions, and zero dangling research dispositions are hash- and source-bound. |
| 21 | `R3-M6` | Supported: all three source-review artifacts resolve to exact central review records and hash-bound integration ledgers. |
| 22 | `P5A7-MATH-001` | Audited: the remediation supplies 16 machine-readable records, 26 branches, strict required-field/type schemas, invariants, completion tests, and a prose-cannot-substitute gate. Independent mathematical sufficiency is not closed by this engineering review. |
| 23 | `P5A7-MATH-002` | Audited: 22 exact contexts separate GF(2), `Q`, `Z`, `C`, real-PSD, and `Z/4Z` domains; 23 content-addressed sources replace registry-only dependencies, with strict context/source mutations. Independent mathematical sufficiency is not closed here. |
| 24 | `P5A7-ENG-001` | Repaired at the unsigned checkpoint: all stripped-domain and forged-digest attacks were independently rejected. |
| 25 | `P5A7-ENG-002` | Repaired: the full manifest contains the exact ordered Phase 0–7 Plan-5 gate domain and rejects omissions, reordering, and marker loss. |
| 26 | `P5A7-ENG-003` | Repaired: central status validation rejects all four malformed prerequisite mutations in unsigned and simulated-final paths. |
| 27 | `P5A7-ENG-004` | Repaired: exact, byte-distinct, role/reviewer/count/checkpoint/domain-bound positive memo parsing rejects every reproduced contradictory or inexact memo attack. |

## Exact three-ledger audit

| Ledger | Record SHA-256 | Finding domain | Result |
|---|---|---|---|
| `P5-R1` | `78f47e14a999fbc9f12791cdafa9b45282131484a766c445639cff374fcbd470` | Ten ordered IDs, `R1-B1` through `R1-M5` plus `R1-REC` | Exact record, normalization, and dispositions; remains `pending_final_review`. |
| `P5-R2` | `4d0b72de28b48f65f44033dd0524a2f1efaae81fc4d412c6796fd5dbc3de0b28` | Five ordered IDs `R2-1`, `R2-2A`, `R2-2B`, `R2-2C`, `R2-3` | Exact record and `R2-2A/B/C` to plan `R2-2a/b/c` normalization; remains `pending_final_review`. |
| `P5-R3` | `e5b5d754748472712cd9cbd19efb2c773e5ccd9991d3f4d15baf90a8451c443c` | Six ordered IDs `R3-M1` through `R3-M6` | Exact record and dispositions; remains `pending_final_review`. |

Their ordered union is exactly 21 unique source IDs. Appending the six
round-one remediation IDs yields the exact 27-ID audit domain above. The
collective close partition is disjoint and exhaustive, and this reviewer was
authorized to close exactly the five `P5-R2` IDs plus `P5A7-ENG-001` through
`P5A7-ENG-004`, with source-ledger authority only for `P5-R2`. Because this
review returns `P5A7-ENG-005`, it closes none of those IDs and no ledger.

## Commands and results

| Check | Result |
|---|---|
| Supplied four-pin `sha256sum`, before and after probes | PASS; no checkpoint drift |
| `python p5_phase6_checks.py` and `python -O p5_phase6_checks.py` | PASS |
| `python p5_phase7_checks.py` and `python -O p5_phase7_checks.py` | PASS; identical terminal output |
| `python validate_claims.py` and `python -O validate_claims.py` | PASS |
| Independent 39-case direct attack probe | PASS: every hostile input rejected; exact positive bridge, memo pair, unsigned report, and in-memory final transition accepted |
| Strict duplicate-key, float, non-finite, oversized-integer JSON probes | PASS; all rejected |
| Reviewed-source omission, reorder, and forged-hash probes | PASS; all rejected |
| `verify_all.py --suite full --mode both` current unsigned run | Normal manifest completed through Phase 7; optimized compile/filesystem/process/import preflights and gates through Plan-5 Phase 4 passed before the parent directed that further diagnostics stop after reproduction of `P5A7-ENG-005` |
| Modeled real final filesystem transition | FAIL as documented: Phase 7 final content, main unsigned replay, and Phase 6 final successor all reject required live-byte changes |

The current unsigned suite's success does not cure the finding: the defect is
specifically the unexercised transition from those unsigned bytes to the
required completed filesystem state.

## Final outcome

**NOT CLEAR** — one major (`P5A7-ENG-005`).
