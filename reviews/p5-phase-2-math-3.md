# Plan 5 Phase 2 foundational mathematics/scope review — round 3

Review ID: `P5A-P2-MATH-3`  
Reviewer: `/root/phase2_math_review`  
Deliverable: `P5A-PROP-SIGNATURE`  
Outcome: **CLEAR**  
Counts: 0 blockers, 0 majors, 0 minors

## Finding disposition

This review opens no finding and closes no finding. In particular, it does
not close `P5A2-MATH-001` or `P5A2-MATH-002` again: both were already closed
exactly once by the registered `P5A-P2-MATH-2` lifecycle event. This round is
a conservativity review of the final candidate after the `P5A2-ENG-005`
validation refactor.

## Conservativity of the final validation refactor

- The occurrence-based postorder validator preserves the canonical ordered
  presentation. Parallel children are consumed in operand order, Kronecker
  terms remain in left-major/right-minor order, and repeated DAG objects are
  independently traversed and charged at each syntax occurrence. A shared
  two-occurrence hub fixture produced the exact hub term tuple twice, retained
  coefficientwise evaluation, and reported the occurrence-expanded node and
  validation-work totals.
- The local hub canonicalizer consumes an already validated child
  presentation but retains every mathematical check from the signed round-2
  candidate: the producer is the selected slot's actual factor; every feed is
  rebound to its actual endpoint companions; the supplied witness equals the
  recomputed full augmented residual; the residual is zero coefficientwise;
  and feeds are applied to the selected factors of the ordered decomposition.
  It does not erase a hub node during evaluation.
- Validation-work accounting is an admission/resource bound only. Its
  recurrence agrees with the documented atom, parallel, Kronecker, and hub
  cases, and it does not alter the tensor space, rank-one terms,
  multiplicative cost, incidence-derived linear cost, projection, evaluation,
  or rewrite endpoints. Nested hubs bind against the already feed-modified
  child presentation exactly as before.

## Independent evidence

- `python p5_phase2_checks.py` and `python -O p5_phase2_checks.py` both ended
  with `P5 PHASE 2 CHECKS PASS`, including the deterministic depth-128
  occurrence/work gate, collect/distribute gates, canonical-boundary gates,
  foundational/OPEN-boundary checks, and the unmodified Phase-4 and registry
  regressions.
- Independent normal and optimized semantic probes both recovered the actual
  Strassen S1/A producer `(1,0,0,1)`, actual S1 feed endpoints, zero
  multiplicative effect, and signed linear effects `+3` for expand and `-3`
  for collapse.
- A valid same-companion cross-endpoint hub genuinely changed its two A
  factors to `(2,0,0,0)` and `(-1,1,0,0)` while retaining the exact tensor
  sum and linear cost 2. The former distinct-companion counterexample still
  had exactly two nonzero augmented-residual coefficients and was rejected.
  Thus the producer/feed semantics, augmented closure, projection argument,
  and feed-modified evaluation used to close the two mathematics findings are
  unchanged.
- A nested hub inside a Kronecker factor, and a hub constructed on a
  Kronecker composite, retained exact coefficientwise evaluation. The checked
  postorder decomposition also agreed with the private already-validated
  interpreter. Hub-free left distribution retained its v1 theorem tag and
  serialization field set, while left collect remained its exact v2 typed
  inverse with zero signed effects in the hub-free fixture.
- The theorem remains only evaluation soundness for the ten implemented
  generators. The Strassen R1 analog remains expressly not a diagram move and
  makes no topology or Phase-5 claim. Kernel completeness, coherence,
  interchange, useful new degenerations, universal/minimal resolutions, and
  all Reidemeister or classification claims remain `OPEN` or unasserted.

## Frozen candidate authorization

The exact reviewed candidate hashes are:

- `bd9b24f2e08324ef9e73b83f2153c8633fd0e293dbc14eabacb16a53d2b23e67`
  (`gadget_prop.py`);
- `3e1419f753a6f788c68ca7a1562bec81d71512a63b07d27a794f62f8a4cdc844`
  (`gadget_prop.md`);
- `12c59b596ebf35f267a0acdec0d70035726667969ecedc05a48f70177bf1fda0`
  (`p5_phase2_checks.py`); and
- `1cbf800f45157b051fd8bb21a81c5f85f9a822600865e7aa7aa1e50112088be3`
  (`evidence/p5-phase-2-prop-signature.json`).

`P5A-P2-MATH-3` authorizes the final mathematics/scope signature for exactly
that frozen candidate. It does not close or override any engineering finding,
complete Phase 2 by itself, mutate the prior finding lifecycle, or authorize
Phase 3 before the independent engineering signature and all phase gates are
clear.
