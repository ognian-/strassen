# Plan 5 review record R2

Date: 2026-08-07

Review of `plan-5.md` (deliverable class: plan).  Outcome: **findings
returned** — one scope restatement and three majors (two of the majors'
substance duplicates R1 blocker substance and is tracked there;
`R2-2B`, `R2-2C`, `R2-3` are the unique new majors).  Dispositions are
recorded in `plan-5.md` §2; closure is required at plan-5 final review.

## Findings

- `R2-1` — scope restatement: plan-5 does not, and does not claim to, reach
  full classification; every constituent of "full gadget classification"
  (global Strassen classification over Q, rational normal form, full
  stabilizer, TK, class-level Reidemeister, rank-23 landscape, complete dual
  shells, complete degeneration neighborhoods, tower asymptotics, Z4 hull,
  signed integral kernels) stays OPEN.  Tracked with `R1-B1`.
- `R2-2A` — the GF(2) exact-value chain was left half-built: no children for
  `P5-INTRINSIC-RANK7-LOWER-BOUND/GF2`, `P5-SUPPORT-CAP2-EXACT-VALUE/GF2`,
  or `P5-PROJECTIVE-REALIZATION-RIGIDITY/GF2`, despite existing encoders
  (`u2_classification.py` encode/verify pairs).  Tracked with `R1-B2`.
- `R2-2B` (major) — `RR-FOUNDATION-RELATION-BRIDGES` is the cleanest
  F-pattern miss: `relations.py` ships all six typed witness kinds, and
  nothing composed them into typed implication/equivalence claims even on
  the fixed U2-GF(2) presentation.
- `R2-2C` (major) — instrumented rows with neither finding nor restricted
  child: `RR-P0-SIGNED-GRAM-DESCENT`, `RR-P4-BOUNDED-LOCAL-GENERATION`,
  `RR-P3-GENERAL-FINITE-NORMAL-FORM`, `RR-P7-NEW-SUBSTITUTION-LOWER-BOUND` /
  `P5-UNIVERSAL-SUBSTITUTION-ELIMINATION`, `RR-P6-REMAINING-EXACT-Q-TANGENTS`,
  `RR-P7-ANALYTICAL-WEIGHT6-EXCLUSION`.
- `R2-3` (major) — the restricted-instance meta-rule was self-defeating
  under per-phase enforcement: rows touched by no phase escaped all review;
  only ~8 of ~30 OPEN rows received children; enforcement belongs at
  validator level with a complete row-by-row disposition.
