# Plan 5 Phase 2 foundational mathematics/scope review — round 2

Review ID: `P5A-P2-MATH-2`  
Reviewer: `/root/phase2_math_review`  
Deliverable: `P5A-PROP-SIGNATURE`  
Outcome: **CLEAR**  
Counts: 0 blockers, 0 majors, 0 minors

## Finding closure

This review closes exactly P5A2-MATH-001 and P5A2-MATH-002.

- `P5A2-MATH-001` is closed. `GadgetHub` now binds its producer to the
  selected term's actual side factor in the current canonical presentation,
  and every `GadgetHubFeed` carries a real endpoint slot plus the other two
  factors of that endpoint. The rational Strassen fixture binds S1/A to
  `(1,0,0,1)` with S1's exact B/C companions. Unrelated producer factors,
  changing the slot while retaining the old factor, and foreign companion
  contexts were independently rejected under normal and optimized Python.
  A separate valid same-companion, cross-endpoint fixture changed both stored
  rank-one factors while preserving their tensor sum, confirming that hub
  evaluation uses the feed-modified presentation rather than erasing a
  metadata wrapper.
- `P5A2-MATH-002` is closed. Closure is now the exact coefficientwise zero
  condition on the formal-hub residual in the full augmented tensor space.
  The former counterexample was reproduced: coefficients `+1,-1` sum to zero
  in the A-side scalar calculation, while distinct B companions leave exactly
  two nonzero augmented coefficients. Both the direct constructor with that
  matching nonzero witness and `hub_expand_rewrite` rejected it. Conversely,
  identical companion contexts cancel in the augmented space and project to
  zero after the formal hub is sent to its bound producer factor. The proof's
  identity between evaluation difference and the projected residual is the
  correct multilinearity argument.

## Independent evidence

- The named Strassen R1-analog has producer S1/A `(1,0,0,1)`, two actual S1
  feed occurrences, zero multiplicative effect, and signed linear effects
  `+3` on expand and `-3` on collapse. The cost is exactly
  `support(producer)-1 + feed_count`; a cross-endpoint two-feed fixture had
  cost 2, and a two-level nested fixture had accumulated cost 4. These are
  honest incidence-derived syntax costs, explicitly not an optimal circuit
  arithmetic claim.
- Nested hubs bind against the body's already feed-modified canonical
  presentation. Hubs inside a Kronecker factor and hubs constructed on the
  canonical Kronecker presentation both retained exact evaluation. A
  hub-bearing fixed factor gave distribution linear effect `+2`, with collect
  recording `-2`, while multiplicative effects remained zero.
- Left and right collect remain exact typed structural inverses of their
  respective distribution generators. The legacy directed `reverse()`
  boundary, hub-free six-generator theorem tag, and v1 serialization/resource
  shapes remain unchanged.
- `RR-P4-PROP-KERNEL-COMPLETENESS` and `RR-P4-COHERENCE` remain normative
  `OPEN` maximal parents. The v2 theorem asserts only evaluation soundness;
  topology, interchange, diagram-move, Reidemeister, completeness, and
  coherence claims remain expressly withheld. The R1 fixture is explicitly
  not a diagram move and discharges no part of Plan-5 Phase 5.
- `python p5_phase2_checks.py` and `python -O p5_phase2_checks.py` both ended
  with `P5 PHASE 2 CHECKS PASS`, including the unmodified Phase-4 and registry
  regressions. Independent normal/optimized adversarial scripts returned the
  same producer, residual, nesting, Kronecker, and signed-cost values.
- The reviewed frozen candidate hashes were
  `4fa1ef8b465242095ad09db063e2da08e483c1edc44b78c55313b177bf547770`
  (`gadget_prop.py`),
  `b89032097cd1724ef6eb332160e9827e94e7e924ac066fc8fc8d204dc3d52934`
  (`gadget_prop.md`),
  `6161dd35eb4b5b81372d7dd52650adde0904c09f4d9d3cf407c4d2afee9ca20f`
  (`p5_phase2_checks.py`), and
  `cd007ee6bb486f41baf812e1cb8e5c26bd8e6547b10fb01f10b5fa65aaede8b8`
  (`evidence/p5-phase-2-prop-signature.json`).

The round-1 finding-domain entries remain correctly OPEN in the frozen
lifecycle until this review is registered. `P5A-PROP-SIGNATURE` remains
unsigned and in progress, and every later Plan-5 deliverable remains pending.
This review authorizes `P5A-P2-MATH-2` to sign the mathematics/scope side of
Phase 2 and to close exactly the two mathematics findings above once the
lifecycle is updated. It does not close or override any engineering finding,
complete Phase 2 by itself, or authorize Phase 3 before the independent
engineering review and all lifecycle gates are clear.
