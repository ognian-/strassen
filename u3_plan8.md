# Plan 8 implementation status

> **Status:** complete on 2026-08-11.  The strict J.0 family was excluded
> exactly at the boundary-compilation stage, so the planned real-root pilots
> were unnecessary.  This is a scoped family result, not a tensor-rank lower
> bound.

## Result

The implementation rebuilt the fixed $2\times2\times2$ Strassen anchor, the
nineteen residual goals, the 45 distance-one low seeds, and all 7,633 raw
three-matchings.  Two independent matching enumerators agree.

Every low seed has two junk cells.  For all 90 seed/junk incidences, the only
flexible margin cover-one columns touching that junk cell are pinned to the
seed edge's two endpoint goals.  In a residual three-matching those six goals
are already covered by the three seeds, while the thirteen completion domains
are pinned to the complementary goals.  Consequently every root has

```text
seed boundary size:              6
boundary cells reachable from
the thirteen flexible domains:  0
exact solution count:            0
```

Thus the conditional automatic-lift theorem remains correct, but its strict
J.0 GF(2)-valid support locus is empty.

## Phase status

| phase | result |
|---|---|
| 0 — records and controls | complete for the executed compiler path; unused pilot/interval schemas were explicitly retired after the all-root theorem |
| 1 — flexible lift and anchor | complete; the former 30-term dirty export now has an exact unit lift and all 729 equations replay |
| 2 — root/boundary compiler | complete; all 7,633 roots excluded by six uncovered odd labels |
| 3 — completion | generic multi-junk-mask frontier DP, replay-checked resume, duplicate-mask counting, and independent recursion controls pass; real J.0 roots exit with zero transitions |
| 4 — pilots | waived after the exact all-root compiler result |
| 5 — steering | complete; proceed to nonlinear-margin boundary completion |

## Next implementation lane

Keep the exact anchor, low seeds, residual matching base, and all flexible
choices, then **adjoin** nonlinear margin cover-one choices.  An edge-local
literal port census finds 3,834 such incidences reaching low-seed boundary
cells:

```text
122:   118
212:   118
221:   118
222: 3,480
```

There are no corresponding foreign-goal incidences from flexible junction
cover-one columns.  More importantly, the actual root-local census restricts
choices to each root's thirteen unmatched goals: all 7,633 roots can reach all
six boundary cells, with 142--270 nonlinear port incidences per root.
Nonlinear margin completion is therefore the smallest actual widening;
junction and transformed-root work can follow if it fails.
The flexible automatic-lift theorem no longer settles coefficients in that
lane, so its next plan must add exact projected/nonlinear feasibility only
after the finite port/domain census.

## Replay

```text
python u3_plan8.py check
python u3_plan8.py compile
python u3_plan8.py verify
python u3_plan8.py report
python u3_plan8.py status
```

The compact terminal status is `strict_J0_family_exactly_empty`; the steering
decision is `next_plan_nonlinear_margin_boundary_completion`.
