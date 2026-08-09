# Typed gadget PROP signature and evaluation soundness, version 2

Status: **foundational THM** for the implemented generators only.  This file
is the proof.  `phase4_checks.py` and `p5_phase2_checks.py` are finite
regressions and adversarial fixtures, explicitly not the proof.

The hub-free version-1 theorem tag remains
`[FOUNDATIONAL THM P4-PROP-SOUNDNESS]`.  No version-1 constructor, syntax
node, rewrite kind, serialization shape, or directed `reverse()` behavior is
reinterpreted.  The conservative extension has tag
`[FOUNDATIONAL THM P5-PROP-SOUNDNESS-V2]`.

## 1. Version-1 syntax retained

Fix an exact field or ring (R) and a matrix-multiplication coefficient
space

\[
  A^*\otimes B^*\otimes C.
\]

An atom is a nonzero rank-one tensor (u\otimes v\otimes w).  Parallel
syntax joins nonempty expressions in exactly the same tensor space.
Kronecker syntax joins formats (\langle m_1,n_1,p_1\rangle) and
(\langle m_2,n_2,p_2\rangle), producing
(\langle m_1m_2,n_1n_2,p_1p_2\rangle).  It uses the lexicographic basis
pairing

\[
 (i_1,i_2)\mapsto i_1m_2+i_2,
 \qquad (j_1,j_2)\mapsto j_1n_2+j_2,
\]

and its (B,C) analogues.  Ill-typed parallel and Kronecker expressions are
not syntax.  Atoms cost one multiplication, parallel costs add, and
Kronecker costs multiply.

## 2. Canonical hub syntax

Let the current ordered, nonzero rank-one presentation of a typed body (X)
be

\[
  D(X)=(t_0,\ldots,t_{r-1}),\qquad
  t_q=a_q\otimes b_q\otimes c_q.
\]

For a declared side (D\in\{A,B,C\}), a `GadgetHub` records the following
canonical data.

1. A producer slot (p\) in this exact current presentation and a stored
   producer factor (h=t_{p,D}).  Construction recomputes the presentation
   and requires the stored vector to equal the actual selected factor.  It is
   not an arbitrary vector of the same dimension.
2. A bounded tuple of `GadgetHubFeed` occurrences.  Each has a unique exact
   ID, an endpoint slot (q), a nonzero coefficient (\lambda), and the two
   explicit companion factors of the actual endpoint term (t_q).  The
   constructor checks those companion copies against the canonical flattened
   presentation.  Thus a feed names a real typed use, not a detached scalar.
3. A full augmented tensor closure witness described below.

Extend only the selected factor by one formal hub coordinate:

\[
  D^+=D\oplus R H_D.
\]

For example, an (A)-side feed at endpoint (q) contributes
(\lambda H_A\otimes b_q\otimes c_q); on the other sides the formal hub
coordinate occupies the corresponding tensor factor.  The constructor
recomputes the full augmented tensor residual

\[
  R_H=\sum_f \lambda_f H_D\otimes
      (\text{the two actual companion factors at }q_f)
\]

with the side order restored.  The supplied canonical Tensor witness must
equal this recomputation in exact space and coefficients, and (R_H) must be
zero coefficientwise.  Hub closedness is therefore a construction-time
well-typedness condition.  Merely having (\sum_f\lambda_f h=0) in one side
is insufficient: opposite coefficients at distinct companion contexts are
rejected when their full augmented tensor residual is nonzero.

For each endpoint (q), put
(\mu_q=\sum_{f:q_f=q}\lambda_f) and replace its selected-side factor by

\[
  t'_{q,D}=t_{q,D}+\mu_q h.
\]

Every modified factor must remain nonzero.  The hub presentation is the
ordered tuple of these actually modified rank-one terms; it has the same
multiplicative slot count as the body.  Evaluation expands that modified
presentation.  Equivalently, let
(\pi_h:D^+\to D) fix the old coordinates and send (H_D\mapsto h).  Then
the evaluation difference from the body is the projected residual
(\pi_h(R_H)).  The implementation recomputes this projection for hub
profiles and evaluates the feed-modified presentation rather than erasing the
hub node.

The separately tracked direct-addition cost is

\[
  (|\operatorname{supp}(h)|-1)+\#\{\text{actual feed occurrences}\}.
\]

The first term produces the bound linear form and the second counts its real
feed additions.  Every hub has multiplicative cost zero.  These syntax costs
add under parallel and the implemented Kronecker composition; if distribution
duplicates a hub-bearing fixed factor, its linear cost changes by exactly the
duplicated incidence data and collect records the negative change.  This is a
declared filtration, not a claim of globally optimal circuit arithmetic.

### Bounded canonical validation

Every public consumer first performs one occurrence-based postorder check of
the complete expression.  Results are kept per syntax occurrence, rather than
in an object-keyed cache, so a shared DAG child is checked and charged once for
each place where it occurs and post-construction corruption cannot hide behind
a previously checked object.  Each parent consumes the already validated
analysis and ordered presentation of its children.  In particular, a hub is
checked by a local-node helper; validation never reconstructs that hub through
the public `GadgetHub` constructor and therefore never recursively revalidates
its whole body.

Besides AST node/depth and evaluation work, the v2 resource profile exposes a
hard-capped validation-work recurrence.  If (r_X) is the multiplicative slot
count, (s(t)) the support size of an atom, and (w_H) the dense augmented-space
cell count times the feed count, then the implementation charges

\[
\begin{aligned}
 V(t)&=s(t),\\
 V(X_1\oplus\cdots\oplus X_k)
   &=1+\sum_i(V(X_i)+r_{X_i}),\\
 V(X\mathbin{\boxtimes}Y)&=1+V(X)+V(Y)+3r_Xr_Y,\\
 V(\operatorname{Hub}(X))&=V(X)+1+r_X+\#\mathrm{feeds}+w_H.
\end{aligned}
\]

The same one-million-unit ceiling used for bounded exact tensor work is
enforced before admission.  Presentation construction uses already computed
child presentations in the postorder pass; private unchecked interpretation
is used only after a public boundary has validated the root.  Thus a single
validation of a one-slot chain is linear in hub depth, while constructing all
successive prefixes is quadratic, not exponential.  The deterministic
Phase-2 regression reaches AST depth 128, instruments validation/local-hub/
presentation call counts with in-wrapper abort ceilings, evaluates the final
expression, and does not use wall-clock timing as an acceptance condition.
The exact hub-free v1 resource-profile field set remains unchanged.

## 3. Implemented generating rewrites

The six version-1 generators remain:

1. rank-one presentation gauge;
2. parallel permutation;
3. parallel reassociation/flattening;
4. left distribution of Kronecker over parallel sum;
5. right distribution of Kronecker over parallel sum; and
6. a reversible syzygy whose exact relation witness has the supplied typed
   endpoints and equal evaluations.

Version 2 adds four distinct kinds:

7. left collect, the formal typed inverse of left distribution;
8. right collect, the formal typed inverse of right distribution;
9. canonical closed-hub expand; and
10. canonical closed-hub collapse.

The legacy distribution kinds remain directed under `reverse()`.  The
separate `distribution_inverse_rewrite` API reconstructs and validates the
complete source rewrite, then returns a distinct collect generator (or the
matching distribution inverse of collect).  Every v2 certificate consumer
reconstructs full expression trees, endpoints, and witnesses before emitting
soundness data.

Every rewrite records source and target multiplication cost and its signed
effect.  V2 rewrites additionally record source and target linear cost and
the signed linear effect.  Hub expand has zero multiplicative effect and its
positive incidence-derived linear effect; collapse has the opposite effect.

## 4. [FOUNDATIONAL THM P5-PROP-SOUNDNESS-V2]

**Theorem.** Every well-typed version-2 expression evaluates in its declared
target tensor space.  Every canonical closed hub has unchanged evaluation.
Every implemented version-1 and version-2 generating rewrite has equal source
and target evaluations.  Hence every finite composite of implemented
rewrites is evaluation-sound.

**Proof.** An atom has three factors in its declared spaces.  A parallel node
adds tensors only in one identical space.  A Kronecker node uses the displayed
basis bijections, so each output coefficient is the product of the two input
coefficients.  Structural induction proves typing for the hub-free nodes.

For one canonical hub, all producer and feed data were reconstructed against
the current body presentation.  Multilinearity in the one modified factor of
each endpoint gives

\[
 \mathcal E(D'(X))-\mathcal E(D(X))=\pi_h(R_H).
\]

Construction requires (R_H=0) coefficientwise in the full augmented tensor
space, so its projection is zero and the hub evaluation equals the body
evaluation.  This also explains why side-vector cancellation alone is not a
proof: without the explicit companion factors it does not establish
(R_H=0).

Proceed by induction on hub-nesting depth.  Depth zero is the version-1
result.  At depth (d+1), the outer hub binds its producer and feeds to the
canonical feed-modified presentation already supplied by its depth-(d)
body; the preceding calculation gives equal evaluation.  Parallel addition
preserves that equality.  Kronecker multiplication also preserves it
coefficientwise, and the canonical ordered Kronecker presentation supplies
the producer slots and companion contexts for a hub built on a composite.
This proves nested and composition-through-Kronecker hub soundness.

For gauge, the changed atom has scalar multiplier

\[
  \alpha\beta(\alpha\beta)^{-1}=1.
\]

Parallel permutation and reassociation preserve finite sums.  Left
distribution and left collect are the two directions of

\[
 (X_1+\cdots+X_s)\otimes Y
 =X_1\otimes Y+\cdots+X_s\otimes Y.
\]

Right distribution and right collect are the two directions of

\[
 X\otimes(Y_1+\cdots+Y_s)
 =X\otimes Y_1+\cdots+X\otimes Y_s.
\]

These are coefficientwise bilinearity over (R).  Hub expand/collapse is
sound by the augmented-residual calculation.  A reversible syzygy is admitted
only after exact equality of endpoint tensors.  Thus every generator is
sound; transitivity and induction on rewrite-word length prove the final
claim.  ∎

The version-1 theorem `[FOUNDATIONAL THM P4-PROP-SOUNDNESS]` remains valid
for exactly the hub-free six-generator fragment.  Hub-free evaluation
certificate, resource-profile, and rewrite serialization shapes retain that
tag and their prior fields.

## 5. Actual Strassen R1-analog fixture and non-claim

For the declared rational seven-slot Strassen expression, ordered slot S1 has
actual (A)-factor

\[
  h=(1,0,0,1).
\]

The Phase-2 fixture binds the producer to exactly this stored factor and adds
two explicitly typed feed occurrences at the actual S1 endpoint, with
coefficients (+1) and (-1) and S1's actual (B,C) companions.  Their
formal-(H_A) augmented tensors cancel coefficientwise.  Expand and collapse
therefore provide canonical syntax for the plan-2 R1-analog row, with
multiplicative effect zero and signed linear effects (+3) and (-3).

This is **not a diagram move**, constructs no embedded wiring or topology,
proves no Reidemeister theorem, and discharges no part of Plan-5 Phase 5.  It
is only a typed algebraic expressibility and evaluation-soundness result.

## 6. Research boundary

Kernel completeness and coherence remain
**OPEN**, including `RR-P4-PROP-KERNEL-COMPLETENESS` and
`RR-P4-COHERENCE`.  Useful new matrix-multiplication degenerations remain
**OPEN**.  Bounded local generation at general scope and universal or minimal
resolutions also remain **OPEN**.  The completed signature is only parent
scope for these rows.

No topology, embedded wiring, rotation-system diagram, interchange law,
kernel-completeness theorem, or coherence theorem is asserted.  In
particular, no Reidemeister theorem, knot invariant, or topological
classification is claimed; those questions remain **OPEN**.
