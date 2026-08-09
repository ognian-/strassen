# Plan 5 Phase 2 engineering review — round 1

Review ID: `P5A-P2-ENG-1`  
Reviewer: `/root/phase2_eng_review`  
Deliverable: `P5A-PROP-SIGNATURE`  
Outcome: **NOT CLEAR**  
Counts: 0 blockers, 2 majors, 2 minors

## Findings

- `P5A2-ENG-001` (major): Phase-2 report ingestion is not a strict schema
  verifier.  `_check_report` uses permissive `json.loads` followed by Python
  equality, so an identical duplicate object key and a Boolean substituted for
  integer `1` both pass when the corresponding bytes are pinned.  Replace this
  with duplicate-rejecting JSON plus exact recursive key/type validation,
  bounded integers and nesting, and explicit rejection of floats and nonfinite
  numbers.  Add normal and optimized mutations for duplicate, Boolean/integer,
  float/integer, nonfinite, missing, extra, and deeply nested payloads.
- `P5A2-ENG-002` (minor): the Phase-2 report is read with an unbounded
  `Path.read_bytes()` and no filesystem-object check; a symlink to the exact
  report bytes is accepted, and a FIFO can block before verification.  Require
  a regular non-symlink file, impose and document a finite byte cap, perform a
  bounded read, normalize stat/read/UTF-8/JSON failures to a typed verification
  error, and cover the boundary, oversized, symlink, directory, and FIFO cases.
- `P5A2-ENG-003` (major): v2 certificate consumers can certify post-init
  corruption without revalidating canonical endpoints or generator witnesses.
  After a valid hub-expand rewrite is built, changing its hub incidences from
  `(1,-1)` to the unclosed `(1,1)` leaves cached analysis intact;
  `GadgetRewrite.to_data()` still emits `well_typed`, `evaluation_sound`, and
  `evaluation_difference_coefficientwise_zero` as true in normal and optimized
  modes, although every full expression validator rejects the hub.  Separately,
  `distribution_inverse_rewrite` accepts a post-init-bypassed distribution with
  `generator_witness=None` and malformed provenance and manufactures a collect
  certificate.  Revalidate/reconstruct the complete rewrite and expression
  trees at every public certificate serialization/consumption boundary and add
  normal/optimized closure-cache and witness-smuggling mutations.
- `P5A2-ENG-004` (minor): the new hub constructor lacks a clean exact shell at
  construction.  An unhashable side leaks `TypeError`, a `str` subclass is
  accepted and retained as the side, and a hub can be constructed around a
  post-init-corrupted child whose sealed cached analysis is still present (only
  later full validation rejects it).  Enforce exact canonical side/label
  storage, normalize every malformed side/slot/form/incidence/witness failure
  to `GadgetPropError`, and validate the canonical body tree before admitting
  a hub; add normal and optimized adversarial probes.

## Commands and results

- `python p5_phase2_checks.py` — PASS.
- `python -O p5_phase2_checks.py` — PASS.
- `python phase4_checks.py` and `python -O phase4_checks.py` — PASS; the
  pre-existing Phase-4 gate was unmodified.
- `python validate_claims.py` and `python -O validate_claims.py` — PASS.
- `python verify_all.py --suite full --mode both` — PASS in all normal and
  optimized manifest entries.
- `python -m compileall -q .` and `git diff --check` — PASS.
- Independent normal/optimized adversarial matrices — PASS for Q, Z, GF(2),
  and GF(3) valid hubs; exact distribute/collect endpoint order; wrong product
  shapes, fixed factors, order, and witnesses; incidence and AST ceilings; and
  malformed slots/forms/incidences/closure witnesses.  The four failures above
  reproduced in both modes where applicable.
- Exact hub-free v1 serialization checks — PASS: evaluation-certificate,
  resource-profile, and legacy distribution-rewrite shapes retain their v1
  fields and theorem tag, and legacy directed `reverse()` remains rejected.
- In-memory review/finding lifecycle simulation — PASS for opening these four
  findings under `P5A-P2-ENG-1` and later closing exactly them in a subsequent
  clear engineering review.

The pinned Phase-2 report digest is
`28ea3e63c54928b7b19db1687234509a87bf72c18db8caf42a393a5a07a741e8`.
Both PROP research parent rows remain `OPEN`, and every Phase 3-or-later
Plan-5 deliverable remains pending and empty.  This record grants no Phase-2
engineering signature and does not authorize Phase 3.
