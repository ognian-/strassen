# Plan 5 review record R3

Date: 2026-08-07

Re-review of revised `plan-5.md` (deliverable class: plan).  Outcome:
**findings returned** — six majors; none waived.  Dispositions are recorded
in `plan-5.md` §2; closure is required at plan-5 final review.

## Major findings

- `R3-M1` — the transition-groupoid theorem was internally contradictory:
  (i) the acting group on the coset is `S = ker ε`, not the gadget module;
  (ii) after quotienting words by all kernel relators, the action groupoid
  `X ⋊ S` is a pair groupoid with trivial isotropy, so "the homotopy group
  at x is the kernel module" and "every zero-boundary closed word reduces to
  the identity" cannot both hold — the relator kernel survives only as
  2-cells of the strict 2-group of the boundary complex; (iii) the 24
  neutral moves have zero cost only at the naive source state, so the
  source-dependent cocycle need not vanish on them at arbitrary states.
- `R3-M2` — Phase 1 imported the certified rational tangent dimension (23)
  into characteristic 2; plan-4 §7 forbids inheriting rational
  rank/nullity in characteristic p without exact recomputation.
- `R3-M3` — the "full stabilizer/GF2" child computed a stabilizer inside a
  preselected group and compared it with the generated action, which proves
  completeness only relative to that preselected group.  Required: enumerate
  the stabilizer in the precisely declared ambient tensor-action group
  (finite over GF(2)) and compare with the sandwich-generated subgroup, or
  rename the child to a declared-action scope.  The review additionally
  anchors the correction that the equivalence action on presentations of a
  fixed target is the target's stabilizer (times gauge and slot
  permutation), not the full ambient group.
- `R3-M4` — reinterpreting the GF(2) atom boundary over Z does not ensure
  `ε_Z ∂_Z = 0`; the signed-integral-kernel child requires signed/oriented
  integer atom lifts, per-atom integer-zero evaluation verification, and
  only then saturated kernel plus cokernel/homology torsion — otherwise the
  result is an unsigned integer kernel experiment.
- `R3-M5` — historical-thread enforcement remained incomplete:
  `registry_taxonomy.json` audits registered rows only and cannot discover a
  historical idea that never received a row (witness: the plan claimed the
  exact naive-to-Strassen word distance had "its own registered row" while
  no such row appeared in §13).  Required: a machine-readable
  `historical_threads.json` with source file, line anchor, thread ID, and
  disposition.
- `R3-M6` — the asserted review IDs `P5-R1`/`P5-R2` did not appear in the
  repository's review records.  Required: artifacts, or phrasing as planned
  reviews.
