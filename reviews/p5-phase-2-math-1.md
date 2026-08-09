# Plan 5 Phase 2 foundational mathematics/scope review — round 1

Review ID: `P5A-P2-MATH-1`  
Reviewer: `/root/phase2_math_review`  
Deliverable: `P5A-PROP-SIGNATURE`  
Outcome: **NOT CLEAR**  
Counts: 1 blocker, 1 major, 0 minors

## Findings

- `P5A2-MATH-001` (blocker): the implemented `GadgetHub` is an inert wrapper,
  not a hub/linear-gadget syntax with a semantically meaningful producer slot
  and typed feed occurrences. `producer_slot` is checked only against
  `body.multiplicative_cost`; it is never related to the selected term or its
  declared side factor, and the alleged feed incidences contain coefficients
  but no producer/consumer endpoints. Evaluation and ordered decomposition
  then erase the node and return the body unchanged. In the supplied Strassen
  fixture, the alleged A-side S1 hub form `(1,1,0,0)` is not S1's actual
  A-factor `(1,0,0,1)`. An adversarial normal/optimized check admitted the
  unrelated form at every slot 0 through 6 with identical evaluation and
  linear cost. Consequently the evidence claim that the plan-2 R1 analog is
  expressible is false: no declared Strassen factor is expanded, fed by a hub,
  or collapsed, and the theory.md section-3 linear gadget `(alpha,1,h)` is not
  represented. Replace the metadata-only wrapper with syntax that binds a
  uniquely declared side-typed hub producer to canonical presentation data
  and records its typed uses/feed slots; then demonstrate expand/collapse on
  an actual named Strassen factor. Preserve the explicit non-topological
  Phase-5 non-claim.

- `P5A2-MATH-002` (major): the claimed closure condition and hub part of the
  v2 foundational proof do not establish cancellation for genuine hub feeds.
  The constructor checks only `(sum_i c_i)h=0` in the one-factor side space.
  Feed occurrences in different multiplicative slots carry different
  companion factors, so this condition does not imply zero tensor residual:
  for nonzero `h`, distinct `b0,b1`, and nonzero `c`, the two coefficients
  `+1,-1` give `h-h=0` while
  `h tensor b0 tensor c - h tensor b1 tensor c` is nonzero. The adversarial
  exact-Q fixture produced two nonzero residual coefficients, yet its scalar
  incidence pattern is accepted by `GadgetHub` because those companion
  contexts cannot be supplied. The evaluator avoids the counterexample only
  by discarding all hub data. For the same reason, `(support(h)-1)+(s-1)` and
  its Kronecker effects are costs of detached metadata, not auditable costs of
  the declared feeds. Define a hub-aware augmented evaluation/residual whose
  typed feed contexts are part of construction, require that residual to be
  coefficientwise zero before projection, derive linear costs from those
  actual incidences under parallel/Kronecker composition, and redo the
  hub-nesting proof and mutation fixtures. Include the side-zero/tensor-nonzero
  case above as a required rejection.

## Independently clear portions and evidence

- `python p5_phase2_checks.py` and `python -O p5_phase2_checks.py` both
  completed with `P5 PHASE 2 CHECKS PASS`; this confirms that the current
  fixtures do not detect the semantic findings above.
- Left and right collect are exact typed structural inverses on the canonical
  images of left and right distribution. Their evaluation soundness is the
  stated coefficientwise bilinearity identity, and endpoint multiplicative
  costs agree. Hub-bearing cost differences are at least recorded as signed
  syntax differences, subject to `P5A2-MATH-002` for their interpretation.
- The original distribution generators remain directed under the v1 API, the
  hub-free theorem tag and six-generator scope remain intact, and the
  unmodified Phase-4 normal/optimized gates pass.
- `RR-P4-PROP-KERNEL-COMPLETENESS` and `RR-P4-COHERENCE` remain normative
  `OPEN` maximal parents. The proof document expressly withholds interchange,
  topology, diagram-move, Reidemeister, kernel-completeness, and coherence
  claims, and Phase 3 and later status rows remain pending.

No foundational Phase-2 signature or completion approval is granted by this
record. Both findings require implementation and an independent re-review;
this record does not update lifecycle ledgers or authorize Phase 3.
