# Typed gadget PROP fragment and evaluation soundness

Status: **foundational THM** for the implemented generators only.  This file
proves soundness; `phase4_checks.py` supplies finite regressions and corruption
tests, not the proof.

## 1. Declared syntax and scope

Fix a field or exact ring (R) and a matrix-multiplication coefficient space

\[
  A^*\otimes B^*\otimes C.
\]

An atomic gadget is a nonzero rank-one tensor (u\otimes v\otimes w) in that
typed space.  Parallel syntax joins expressions in exactly the same space.
Kronecker syntax joins expressions of formats
(\langle m_1,n_1,p_1\rangle) and
(\langle m_2,n_2,p_2\rangle), producing format
(\langle m_1m_2,n_1n_2,p_1p_2\rangle).  The row and column pairings used by
the implementation are the lexicographic identifications

\[
 (i_1,i_2)\mapsto i_1m_2+i_2,
 \qquad (j_1,j_2)\mapsto j_1n_2+j_2,
\]

and their (B,C) analogues.  Thus ill-typed parallel or Kronecker expressions
are not syntax.

Evaluation is defined recursively by

\[
 \mathcal E(u,v,w)=u\otimes v\otimes w,
 \qquad
 \mathcal E(X_1\parallel\cdots\parallel X_s)
     =\sum_i\mathcal E(X_i),
 \qquad
 \mathcal E(X\boxtimes Y)=\mathcal E(X)\otimes\mathcal E(Y),
\]

using the displayed coordinate pairing for the last tensor product.
Multiplication cost is respectively (1), the sum of costs, and the product
of costs.

## 2. Implemented generating rewrites

The implementation admits only these named generators:

1. rank-one presentation gauge;
2. parallel permutation;
3. parallel reassociation/flattening;
4. left distribution of Kronecker product over parallel sum;
5. right distribution of Kronecker product over parallel sum;
6. a reversible syzygy whose two typed endpoints are supplied with an exact
   relation witness and equality of evaluations.

Every certificate records its source cost, target cost, and signed cost effect.
The sixth generator is deliberately an equality-bearing presentation rewrite,
not an ambient isotropy witness.  The directed distribution generator is not
given a formal inverse by the API.

## 3. [FOUNDATIONAL THM P4-PROP-SOUNDNESS] Evaluation soundness

**Theorem.** Every well-typed expression evaluates to a tensor in its declared
target space.  Every implemented generating rewrite has equal source and
target evaluations.  Consequently any finite composite of implemented
rewrites is evaluation-sound.

**Proof.** For an atom, the three factor vectors inhabit the three declared
factor spaces, so their outer product has the required type.  A parallel node
admits only children in one identical tensor space; tensor addition is closed
and associative there.  For a Kronecker node, the lexicographic row/column
pairing is a bijection from the product bases to the basis of the product
format.  Hence the coefficient assigned to a paired coordinate is exactly the
product of the two input coefficients, which is the tensor-product universal
map.  Structural induction proves the first statement.

For gauge, write the changed atom as

\[
 (\alpha u)\otimes(\beta v)\otimes
 ((\alpha\beta)^{-1}w).
\]

Its scalar multiplier is
(\alpha\beta(\alpha\beta)^{-1}=1), so evaluation is unchanged.  Parallel
permutation and reassociation preserve a finite sum by commutativity and
associativity.  Left and right distribution are the coefficientwise bilinear
identities

\[
  (X_1+\cdots+X_s)\otimes Y
  =X_1\otimes Y+\cdots+X_s\otimes Y,
  \qquad
  X\otimes(Y_1+\cdots+Y_s)
  =X\otimes Y_1+\cdots+X\otimes Y_s.
\]

A reversible syzygy certificate is admitted only after exact coefficientwise
equality of its endpoint tensors has been checked.  These arguments prove
soundness for each generator.  Equality is transitive, so induction on the
length of a rewrite word proves soundness for every finite composite.  ∎

The cost formulas follow independently from counting atomic multiplications:
parallel lists concatenate their atoms and Kronecker pairs every left atom with
every right atom.  Soundness does not assert that cost is invariant; for
example, the registered naive-to-Strassen syzygy has cost effect (-1).

## 4. Research boundary

Kernel completeness of the rewrite presentation, coherence, bounded local
generation over general fields, and a universal/minimal resolution remain
**OPEN**.  Useful new matrix-multiplication degenerations also remain **OPEN**.
No embedded wiring or rotation-system diagram is constructed here.  Accordingly
no Reidemeister theorem, knot invariant, or topological classification is
claimed; those questions remain **OPEN**.
