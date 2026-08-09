# Plan 5 Phase 0 engineering review — round 2

Review ID: `P5A-P0-ENG-2`  
Reviewer: `/root/phase0_eng_review`  
Deliverable: `P5A-REGISTRY`  
Outcome: **NOT CLEAR**  
Counts: 0 blockers, 3 majors, 0 minors

## Partial closure from round 1

The implementation for round-1 finding `P5-P0-ENG-002` is accepted: semantic
history now has exact anchors, summaries, exclusions, backlinks, and a pinned
digest.  This prose records partial review progress only; the original
finding-domain entry remains open until an overall CLEAR review closes it
explicitly.

All 16 written deferral rationales are approved for engineering feasibility.
They remain unsigned because this review is NOT CLEAR and supplies no
completion approval.

## Retained findings

- `P5-P0-ENG-001-R2` (major): the scalar live-claim relationship graph still
  accepts indirect cycles and divergent `parent_row` versus
  `restricted_instance_of` targets.  Reject both with explicit mutations.
- `P5-P0-ENG-003-R2` (major): a signed retirement can currently bind a pending
  future P5A deliverable.  The actual bound deliverable must already be
  `in_progress` or `complete`.
- `P5-P0-ENG-004-R2` (major): a pending future P5A row can carry artifacts,
  evidence, reviews, or a waiver and thereby disguise a started phase.  All
  such metadata must remain empty/null while pending; acceptance commands may
  stay predeclared.

No finding-domain close, deferral signature, or Phase-0 completion approval is
granted by this record.
