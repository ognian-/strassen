# Plan 5 Phase 1 engineering review — round 1

Review ID: `P5A-P1-ENG-1`  
Reviewer: `/root/phase1_eng_review`  
Deliverable: `P5A-SYMMETRY`  
Outcome: **NOT CLEAR**  
Counts: 0 blockers, 2 majors, 1 minor

## Findings

- `P5A1-ENG-001` (major): Gate 1 records hard-coded completed/equality totals
  and the implementation path assumes all 16 elements survive. Record exact
  attempted, satisfied, and failed equality counts; make a genuine smaller
  verified-equivariant residual subgroup propagate through every downstream
  orbit, fixed-space, invariant, and toggle reconciliation; and add normal and
  optimized adversarial coverage using a valid paired action whose residual is
  smaller.
- `P5A1-ENG-002` (major): report ingestion uses permissive JSON and Python
  equality. Reject duplicate object keys and enforce exact recursive
  types/schema so boolean/integer, float/integer, nonfinite, missing, extra,
  and duplicate mutations cannot compare equal to the certified report in
  either execution mode.
- `P5A1-ENG-003` (minor): report loading is unbounded and follows arbitrary
  filesystem objects. Add a documented byte cap, require a regular
  non-symlink file, use a bounded byte read, convert UTF-8/JSON failures to the
  verifier's clean typed error, and cover oversized plus portable special-file
  and symlink probes.

No Phase-1 engineering signature or completion approval is granted by this
record. The findings remain open for independent re-review.
