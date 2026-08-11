# Plan 7 implementation status

Plan 7 now has one connected orbit-first discovery path and one executable
known-start path. The implementation deliberately stops short of a large
weight-23 run: the restricted vertical slice passes, while the production
gate still lacks completed full-domain pilots from every width/cost stratum.

## What is implemented

Phase 0 freezes and replays the exact Plan-6 100,000-node control, including
its depth-21 cursor, 93,764 Hamming-floor rejections, and dictionary/compiler
digests. It also freezes the resource envelope and the minimum significant
domain—the complete clean weight-23 `z=0` stratum—and prevents a resumed
suffix from being reported as a completed root interval.

Lane A traverses a real depth-one block-26 layer rather than merely checking
the move catalog. The complete 931,500-source embedded family yields 90
distinct cap-admissible moves and eight states under the fixed-start
stabilizer. All eight endpoints independently pass the exact clean realization
gate. This is a catalog/start/barrier-scoped weight-26 result; no signed path,
chart exclusion, or weight-at-most-23 discovery is claimed.

Phase 1 replaces the raw 233,107,875 four-pair matching population with an
exact 182,942-orbit manifest, independently checked by Burnside. Quotienting
concrete seed choices only under each matching's setwise stabilizer gives
12,238,382 seed-tuple orbits representing 15,731,678,979 raw concrete
configurations. Tuple records carry the residual, exact seed multiplicities,
all 19 typed domains, port/closure measurements, residual-span rank, and exact
work estimates.

Phase 2 supplies deterministic zero/one-column lookup and a linear two-column
hash probe. Typed quotas, distinctness, canonical same-domain ordering, cell
caps, table/probe shards, collision offsets, and first-unvisited cursors are
all replayed. The decoder recovers the unique completion in the 42-column U2
control, agrees with brute force on bounded U3 domains, and owns every live
state with at most two decisions remaining.

Phase 3 connects the pieces. A propagated live state now contains the matching
and seed root, typed active domains, exact multiplicities, junk-unit queue,
closure proof, partial cell/gadget incidence, odd-111 reachability, typed junk
capacity, optional residual-span witness, exact partial sign projection, and
the existentially relaxed local-energy lower bound. A sign rejection is
accepted only after rebuilding the closed subsystem and replaying its charged
dependency. Completed supports go through the independent GF(2), incidence,
sign, and 729-integer-equation gate.
The deterministic negative sign-rule control is the glued-rectangle
projection/rebuild fixture; it validates the exact dependency path but is not
presented as a naturally occurring real-U3 live prefix or as measured prune
frequency.

The block-26 vertical slice contains two deterministic distractors. Its seed
causes six forced columns; saturation/closure mutates all remaining domains;
17 structural decisions reach two size-two domains; the hash decoder checks
six canonical pairs; and the unique terminal is the exact block-26 support,
which passes the realization gate. A split/resumed structural interval
reproduces the same hit, and no DFS frame exists below the decoder boundary.
Matched `clean-signable` and `clean-complete` controls use the same path.

Phase 4 implements the seven-policy tournament, per-depth structural/decoder
metrics, and the eight-part production gate. Pilots explicitly bind matching
stabilizer, concrete seed footprint, active-pool band, residual-rank band, and
projected-sign-width band. Selection uses orbit-weighted raw coverage per
deterministic unit of work. The frozen memory ceiling is checked against the
operating system's peak resident set, in bytes. A production
compiler/configuration digest is created only
after all seven policies run on comparable, real full-domain pilots. Any
authorization also binds the tournament, viability evidence, Phase-0 resource
envelope, and minimum scientific-domain digests; a failed gate has no
authorization digest.

The included seven-policy tournament is an integration control only. The same
command runs the targeted structural-rule controls, brute-force propagation
and closure comparisons, matched clean-mode audit, GF(2)-scope audit, and the
full block-26 vertical-slice checks. Those facts satisfy the corresponding
bounded control gates, but production still fails because the tournament's
candidate domains are restricted, it is not a real upper-tail seed-tuple work
unit, and no persistent-resource projection has been supplied. Consequently
it emits no production authorization and no node cap is enlarged in response.
All seven policies complete the identical restricted pilot, but its local
winner is not frozen as the production policy or compiler.

Phase 5 exposes both lanes through the coordinator and freezes the widening
order. Lane A has concrete next records for a depth-two block-26 widening and
an initial naive-27 layer, including independent path caps and work bounds;
both are prepared but deliberately unrun while viability is false. Lane B's
production dispatcher accepts only canonical full-domain tight roots and the
configuration digest selected by a passed gate, while preserving root versus
resumed-suffix completion in its result. General `z>0`, lower-weight,
`q_goal>0`, dirty, and characteristic-two stages remain locked behind the
declared prerequisites. Dirty lifting remains export/positive-certificate
only.

The conditional LP lane also terminates as specified: the exact U2
counter-witness already has a palindromic coset enumerator, so the outer
relaxation remains underdetermined and no U3 LP is constructed.

## Commands

```bash
python plan7_phase0.py check
python u3_phase1.py matching-census
python u3_phase1.py tuple-census
python u3_plan7.py vertical-slice
python u3_plan7.py mode-audit
python u3_plan7.py lp-kill-switch
python u3_plan7.py lane-a-plan
python u3_plan7.py widening-schedule
python u3_plan7.py restricted-viability-control
python u3_plan7.py status
```

Focused tests are named `test_plan7_*.py`. The global concrete tuple census is
the only extended test and is enabled with `PLAN7_EXTENDED=1`.

## Current scientific result

No Plan-7 scientific success criterion has yet been met. There is no new
weight-at-most-23 word or rational realization, no clean-unsignable completed
support, and no exclusion of the complete clean `z=0` stratum. The exact
orbit censuses, reviewed decoder, partial-sign certificates, Lane-A frontier,
and connected vertical slice are the prerequisites for such a run; they are
not presented as a substitute for it.
