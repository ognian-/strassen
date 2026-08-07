# Intrinsic descent for the Phase-2 Layer-3 extractors

Status: **foundational THM**, with finite deterministic regressions in
`phase2_checks.py`.  The regressions exercise the implementation; they are not
the proof.

## 1. Conventions and scope

For a typed three-factor decomposition write its ordered slots as

\[
  T=\sum_{i=1}^r u_i\otimes v_i\otimes w_i.
\]

The three vector families have one common ground set \(E=\{1,\ldots,r\}\).
For \(F=A,B,C\),

\[
  \rho_F(I)=\dim\operatorname{span}\{f_i:i\in I\}
\]

is stored on every subset \(I\subseteq E\).  Bases and circuits are derived
from this full rank table.  A ground relabeling is always simultaneous across
all three colors.

Over an ordered field, a circuit \(D\) has a one-dimensional dependence line
\(\sum_{i\in D}\lambda_i f_i=0\).  Its sign vector is defined only up to one
common sign; choosing the first nonzero entry positive merely chooses a
representative of that dependence line.  It is not an element reorientation.
The implemented oriented-circuit extractor uses the single supported
ordered-field identifier `Q`; serialized triples reject every other label.
The three oriented circuit systems are retained jointly.  The only admitted
term reorientations satisfy

\[
  \epsilon_A(i)\epsilon_B(i)\epsilon_C(i)=+1\quad(i\in E).
\]

In particular, independently normalizing the three oriented matroids is not
an operation of this library.

For format \(\langle m,n,p\rangle\), turn a term's coefficient matrices into
the cyclic quiver

\[
  P\xrightarrow{X=U^T}Q\xrightarrow{Y=V^T}R
   \xrightarrow{Z=W}P.
\]

The implementation records arrow ranks, the ranks of \(YX,ZY,XZ\), and the
division-free characteristic polynomials of \(ZYX,XZY,YXZ\).  Its exact
infinitesimal endomorphism equations are

\[
  BX-XA=0,\qquad CY-YB=0,\qquad AZ-ZC=0                 \tag{1}
\]

for \((A,B,C)\in\operatorname{End}(P)\oplus
\operatorname{End}(Q)\oplus\operatorname{End}(R)\).  The displayed
coefficient matrix is a coordinate certificate; its rank, nullity, and
solution space descend by the changes of basis proved below.

## 2. Descent under every Phase-1 generator

### [FOUNDATIONAL THM P2-D1] Term-gauge descent

**Theorem.**  The factor rank tables and their bases/circuits, the joint
oriented-circuit quotient, and the quiver rank/characteristic/stabilizer data
descend under every declared `GaugeWitness`.

**Proof.**  At slot \(i\), gauge acts by

\[
 (u_i,v_i,w_i)\longmapsto
 (\alpha_i u_i,\beta_i v_i,(\alpha_i\beta_i)^{-1}w_i),
                                                        \tag{2}
\]

where \(\alpha_i,\beta_i\) are units.  Multiplying each vector of a family by
a nonzero scalar does not change the span dimension of any selected subset;
hence every \(\rho_F(I)\), and therefore every basis and circuit, is fixed.

If \(\sum\lambda_i f_i=0\), after scaling \(f_i\mapsto s_i f_i\) the same
dependence line has coefficients \(\lambda_i/s_i\).  Over an ordered field
the induced element signs in (2) are

\[
 (\operatorname{sgn}\alpha_i,\operatorname{sgn}\beta_i,
   \operatorname{sgn}(\alpha_i\beta_i)),
\]

whose product is \(+1\).  Thus the change is exactly a correlated term
reorientation admitted by the joint quotient.  This calculation also shows
why three independent factor normalizations would be too large a quotient.

For the quiver, (2) scales \((X,Y,Z)\) by
\((\alpha_i,\beta_i,(\alpha_i\beta_i)^{-1})\).  Every arrow and length-two
path is multiplied by a nonzero scalar, so its rank is fixed.  Every
length-three cyclic product is multiplied by \(1\), so its entire matrix and
characteristic polynomial are fixed.  Each row block of (1) is only multiplied
by its corresponding nonzero arrow scalar.  Hence the solution space, matrix
rank, and nullity of (1) are fixed.  ∎

### [FOUNDATIONAL THM P2-D2] Simultaneous summand-permutation descent

**Theorem.**  The same data descends under every declared
`PermutationWitness`, provided the ground relabeling is simultaneous in all
three colors.

**Proof.**  If new slot \(j\) is old slot \(\pi(j)\), then for every subset
\(I\) the new factor span is the old span on \(\pi(I)\).  Thus each rank table,
basis set, and circuit set is transported by the same ground bijection.  A
circuit dependence and its signs are transported by that bijection as well;
no factor receives an independent permutation.  The quiver record belonging
to slot \(i\) is simply moved with that slot.  Therefore the simultaneous
colored serialization and the multiset of per-term quiver records are fixed
in the quotient.  ∎

### [FOUNDATIONAL THM P2-D3] Sandwich descent

**Theorem.**  The same data descends under every declared
`SandwichWitness(P,Q,R)`.

**Proof.**  Phase 1 fixes the coefficient-factor convention

\[
 U'=P^{-T}UQ^T,\qquad V'=Q^{-T}VR^T,\qquad W'=PWR^{-1}. \tag{3}
\]

Each formula is an invertible linear map on its whole factor space.  An
invertible linear map preserves all linear dependences and all subset span
dimensions, proving invariance of the three complete rank tables and their
bases/circuits.  Applying one common invertible map to all vectors of a factor
leaves the coefficients \(\lambda_i\) of every dependence equation unchanged.
Consequently its signed circuits are unchanged.  If an ambient map reverses
orientation, every maximal-minor chirotope representative receives the same
global sign; this is the ambient-orientation convention already quotiented in
the oriented data.  It is not an independent ground-element reorientation.

Transposing (3) gives the quiver base changes

\[
 X'=QXP^{-1},\qquad Y'=RYQ^{-1},\qquad Z'=PZR^{-1}.     \tag{4}
\]

Therefore

\[
 Y'X'=R(YX)P^{-1},\quad Z'Y'=P(ZY)Q^{-1},\quad
 X'Z'=Q(XZ)R^{-1},                                    \tag{5}
\]

so all arrow and path ranks are fixed.  The three cycles transform by
conjugation:

\[
 Z'Y'X'=P(ZYX)P^{-1},\quad X'Z'Y'=Q(XZY)Q^{-1},\quad
 Y'X'Z'=R(YXZ)R^{-1}.                                 \tag{6}
\]

Conjugate matrices have the same determinant polynomial
\(\det(tI-M)\); hence all recorded characteristic coefficients are fixed over
every supported exact field, including positive characteristic.

Finally, send an endomorphism solution to

\[
 (A',B',C')=(PAP^{-1},QBQ^{-1},RCR^{-1}).
\]

Direct substitution yields

\[
 B'X'-X'A'=Q(BX-XA)P^{-1},
\]

and the two analogous identities with \((C,Y,B)\) and \((A,Z,C)\).
This is a linear bijection of solution spaces, and the equation spaces are
changed by invertible row/column coordinate maps.  Thus the exact stabilizer
system descends covariantly and its coefficient rank and nullity are fixed. ∎

### [FOUNDATIONAL THM P2-D4] Square cyclic-factor descent

**Theorem.**  For a square format, the data descends under the declared cyclic
`FactorSymmetryWitness`.

**Proof.**  On a term, Phase 1 sends

\[
 (U,V,W)\longmapsto(V,W^T,U^T).
\]

This permutes the three factor colors and composes two colors with transpose,
an invertible linear map.  Hence the colored rank/oriented-circuit data is
transported by a legal factor permutation, without changing its common ground
label.  On arrows it is exactly

\[
 (X,Y,Z)\longmapsto(Y,Z,X).
\]

It cyclically permutes arrow ranks, path ranks, cycles, and the three blocks of
(1).  The square-format quiver signature treats these positions as the legal
factor-symmetry orbit, so it is unchanged.  ∎

### [FOUNDATIONAL THM P2-D5] Square transpose-factor descent

**Theorem.**  For a square format, the data descends under the declared
transpose/reflection `FactorSymmetryWitness`.

**Proof.**  Phase 1 sends

\[
 (U,V,W)\longmapsto(W,V^T,U),
\]

again a legal color permutation followed by invertible transposes.  The factor
rank and joint oriented-circuit conclusion follows exactly as in P2-D4.  The
new arrows are

\[
 (X',Y',Z')=(Z^T,Y^T,X^T).
\]

Thus arrow ranks are permuted, each path is the transpose of a legally
permuted old path, and each cycle is the transpose of a legally permuted old
cycle.  Rank and \(\det(tI-M)\) are invariant under transpose.  Transposing and
permuting (1) gives a linear bijection of stabilizer solutions, so its rank and
nullity are unchanged.  ∎

### Corollary: composite witnesses

Every `CompositeWitness` is a finite composition of the preceding generators.
Descent under a composition follows by applying the corresponding theorem at
each step.  This corollary adds no new generator and no completeness claim
about a larger stabilizer group.

## 3. Exact extraction statements

The implementation enumerates all \(2^r\) subsets within its declared finite
bound.  A stored basis is exactly a subset of cardinality \(\rho(E)\) with
that rank.  A stored circuit is exactly a nonempty dependent subset all of
whose single-element deletions are independent.  Hence the basis and circuit
lists are consequences of, not substitutes for, the complete rank function.

For the labeled Strassen representative, each factor rank table is compared on
all 128 subsets with the signed-incidence representation of
\(K_{2,3}\) plus the edge joining its degree-three vertices.  The three
displayed matchings have colored union \(K_{3,3}\), and
`M2-M4-M7-M5-M3-M6-M2` is a Hamiltonian rim.  This is explicitly a
**labeled-fixture fact**.  No theorem here reconstructs `M1`, the matchings, or
the rim from an unlabeled simultaneous matroid triple; that reconstruction is
**OPEN**.

The characteristic-polynomial routine uses the Leibniz determinant of
\(tI-M\).  It performs no division, so the result is valid over `Z`, `Q`, and
every supported prime field, subject to the explicit small-matrix bound.

### Engineering resource ceilings

These exact extractors are a finite library, not an unbounded symbolic
algebra service.  `quiver_data` calls `quiver_resource_preflight` before
constructing an expected tensor space, reshaping an arrow, multiplying a
matrix, allocating a cyclic product, or allocating a stabilizer system.  Its
hard limits are vertex/cycle dimension 7, 147 arrow cells, 147 cycle cells,
21,609 stabilizer coefficient cells, 872,886 modeled work units per term, and
6,983,088 modeled work units for the requested term list.  In particular,
format `<1,10000,1>` is rejected at the dimension preflight.

Likewise, `chart_statistics` checks its ground size and \(r^2\) pair-work
budget before expanding even one term or allocating either Gram matrix.  The
hard limits are 256 ground elements and 65,536 ordered term pairs.  A slot with
a zero factor still consumes one ground element and its full row/column pair
budget; it cannot bypass this preflight through zero expansion work.

## 4. Chart statistics do not descend

The separate `chart_statistics.py` API always returns `chart_only=true`.
For the sparse integral Strassen representative it gives

\[
 \det L=18900,\qquad \det L^{\pm}=13500,
\]

and the positive-overlap graph is the labeled wheel \(W_7\).  Over `Q`, use

\[
 P=\begin{pmatrix}-3&-1\\3&2\end{pmatrix},\quad
 Q=\begin{pmatrix}-2&-1\\-1&2\end{pmatrix},\quad
 R=\begin{pmatrix}-2&1\\1&1\end{pmatrix}.
\]

These matrices are invertible, and (3) makes all 21 factor matrices fully
supported.  Every term then occupies all 64 tensor coordinates, so
\(L'=64J_7\) and \(\det L'=0\); the positive-overlap graph is \(K_7\), not
\(W_7\).  Phase 1 verifies the transformed decomposition coefficientwise, and
P2-D3 proves that its intrinsic factor/quiver data descends.  Thus support
types, support Gram matrices and determinants, `W7`, signed coefficient-overlap
variants, and \(\rho=\log(\det L)/r\) are representative statistics, not
algorithm invariants.

## 5. Realization boundary fixture

The four labeled projective-line vectors

\[
 (1,0),(0,1),(1,1),(1,2)
\]

and the analogous configuration with `(1,3)` in the last position both realize
the labeled uniform matroid \(U_{2,4}\): every pair is independent.  Their
labeled cross ratios under the convention in `intrinsic.py` are respectively
\(1/2\) and \(1/3\).  Since that ratio is preserved by a common projective
linear map and individual nonzero rescalings, these labeled realizations are
not projectively equivalent despite having equal matroids.

This is an **abstract projective-configuration fixture**.  It is not a
matrix-multiplication decomposition, has not been checked against Brent
equations, and is not called a Brent-scheme counterexample.  Brent-compatible
joint scalar data belongs to a separate layer.

## 6. Regression/proof separation and research boundary

`phase2_checks.py` applies every Phase-1 generator to deterministic fixtures
and compares the extracted data.  Those checks guard the formulas and software
implementation.  The tagged linear-algebra arguments P2-D1 through P2-D5 are
the descent proofs.

The following remain **OPEN** and are not implied by extraction or regression:

1. completeness of the intrinsic tuple;
2. classification of realization strata;
3. completeness of valuated-matroid data;
4. Conjecture TK.
