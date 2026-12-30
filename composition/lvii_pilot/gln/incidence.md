# An arithmetic intersection formula for set union

[Chapter 6](monomials.md) · [Actual finite-place coordinates](places.md) · [General mixed formula](place_fan.md) · [Lean core](lattice/Union.lean)

Take the two labelled lists $A,B$ of [the place construction](places.md), of sizes $a,b$. Let $p_i,q_j,Z$ and $C>0$ be as there. For $E\subseteq A\times B$ take the hull of the constant, the singletons and the selected pairs,
\[
       P_E=\operatorname{conv}\big(0,-p_i,-q_j,-p_i-q_j\ ((i,j)\in E)\big).
\]
In coordinate notation this is the Newton body of $1+\sum X_i+\sum Y_j+\sum_{ij\in E}X_iY_j$ after assigning exponents $-p_i,-q_j$. Write $D_E$ for its support class. The main formula is
\[
            \boxed{\quad I(D_E D_F Z)/C=ab+|E\cup F|.\quad}              \tag{1}
\]
It holds in the actual numerical specialization, even when both lists contain the same finite places. It has a different mechanism from ordinary polarization by inclusion and exclusion. The choice of Newton hull **before** intersecting changes what survives.

## 1. Three stages of forgetting

Write $a_i=(-x_i)_+$, $b_j=(-y_j)_+$ on the negative fixed evaluations. These are segment supports. The actual valuations allow at most one nonzero entry on each side.

* With raw evaluations, $\sum M_{ij} a_i b_j$ reads one matrix entry times a known positive weight whenever the chosen legs are active. Every pair can occur on a fixed chain by [the density result](places.md#3-no-missing-cone). Use disjoint label lists if all witnesses must be proper.
* After multiplying the **separate classes**, every $[a_i][b_j]$ has the same numerical class. For an arbitrary real table $M$ only its total survives these probes against any complementary class. The frame witnesses that the surviving class is nonzero. Even all row and column sums leave $(a-1)(b-1)$ independent real parameters. A rectangle omitting one row and one column reads them with exactly that many supplemental linear tests. For example, the two permutation tables of size two have the same marginals.
* A **joint divisor** can remember the pairing. Put $m_{ij}=\min(a_i,b_j)$ and $E_{ij}=[m_{ij}]$. These functions are toric since $\min(a,b)=a+b-\max(a,b)$. This time each $E_{ij}$ is one factor. The whole table survives, with an explicit dual.

## 2. The pairing

Equality here means numerical equality under all further complementary factors, unless marked as an identity in Chow. Let $H$ and $K$ be the common numerical classes of the two kinds of segments. Use $B(X,Y)=I(XYZ)/C$. Then
\[
 H^2=K^2=0,\quad B(H,K)=1,\quad
 H E_{ij}=K E_{ij}=0,\qquad
 E_{ij}E_{kl}=-{\bf1}_{(i,j)=(k,l)} HK .                      \tag{2}
\]
For the middle vanishing, represent $H$ by the opposite of the segment for $a_i$. Its nonnegative support never meets the positive locus of $m_{ij}$. Likewise for $K$. Two different $m$'s have disjoint positive loci on fixed evaluations. To apply the universal Chow relation, subtract their common minimum from both. The minimum vanishes under all further tests by [`sees`](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/FormsAsCovers/ShtukaSquare/Volume/Main.lean#L14-L37), and now the nonnegative remainders are disjoint on the **whole** additive dual. For the square, $(a_i-m_{ij})(b_j-m_{ij})=0$ in Chow by the same disjointness. Expanding gives the last relation. In fact $[m_{ij}]^2=-[a_i][b_j]$ already holds before numerical specialization.

The pairing matrix in the indicated generators is
\[
               \begin{pmatrix}0&1\\1&0\end{pmatrix}\oplus(-I_{ab}).
\]
It is unimodular in their integral span and has signature $(1,ab+1)$. This identifies all classes in the span by integer pairings after the common normalization. It is the usual lattice of the two rulings and $ab$ exceptional classes with self-intersection $-1$. No identification of the ambient arithmetic construction with a blown-up surface is needed.

## 3. Recovering a table and its unions

On fixed evaluations the two singletons give the larger of the active entries. A selected pair replaces it by their sum. Thus
\[
       D_E=aH+bK-\sum_{(i,j)\notin E} E_{ij}
           = D_\varnothing+\sum_{(i,j)\in E} E_{ij}.              \tag{3}
\]
This follows pointwise also when there is no active label on one or both sides. Equation (2) gives $2ab-|E^c\cap F^c|$, proving (1). For $a=b=2$ the two permutation tables give self-readings 6 and cross-reading 8.

For one fixed entry $p$ use the two ordinary hulls $P_\varnothing$ and $P_{\{p\}}$. The difference of their readings against $P_E$ is $1-{\bf1}_{p\in E}$. Even a virtual class is unnecessary. The same test applies to a whole queried mask $S$,
\[
 B(D_E,D_S)-B(D_E,D_\varnothing)=|S\setminus E|.
\]
For an arbitrary collection $F_1,\ldots,F_s$, the hull of the union of their $P$'s is $P_{\cup_i F_i}$. Its self-reading minus $ab$ gives the cardinality of the union. Applying ordinary inclusion and exclusion on any subcollections recovers all nonempty intersections. There is also a metric identity
\[
                  -B(D_E-D_F,D_E-D_F)=|E\triangle F|.          \tag{4}
\]
The right hand side is the Hamming distance and the left hand side is a squared Euclidean norm on the negative definite summand. Cardinality and order can be recovered together, since $E\subseteq F$ exactly when the cross-reading equals the self-reading of $F$.

These statements use maxima of supports for hulls, addition of supports for Minkowski sums, and products for intersection. Replacing one operation by another changes the answers. In particular a pairwise Gram matrix alone need not determine all higher intersections. On three distinct cells the three two-element subsets have empty triple intersection, while a common cell plus one private cell per set also has all sizes two and all pairwise intersections one. Both can live on a grid with four cells. A further hull test distinguishes them.

## 4. A sign control and real weights

All calculations above use `Setting.numbers` and the negative fixed evaluations. [`Place.numbers`](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/ModeratePlaces/ShtukaField.lean#L44-L49) comaps by the negative identity. For that version **reflect the input polytopes as well**. If one keeps the same $P_E$ on the new side, the two families of singleton values are each constant across their own list. Every nonempty edge set then gives the same sum of those two values, while the empty set gives their maximum. For normalized mixed readings the old answer $ab+|E\cup F|$ becomes just $1+{\bf1}_{E\cup F\ne\varnothing}$. Indeed the maximum equals their sum minus a single minimum of square $-1$. This is an exact falsifier of an unmarked change of convention.

There is also a continuous version. For $0\le\lambda_{ij}\le1$ include the two vertices
\[
             -p_i-\lambda_{ij} q_j,\qquad -\lambda_{ij}p_i-q_j
\]
for each pair along with the origin and singletons. Its support at an active pair is the larger singleton plus $\lambda_{ij}$ times the smaller. By the same calculation
\[
 B(D_\lambda,D_\mu)=2ab-\sum_{ij}(1-\lambda_{ij})(1-\mu_{ij}),\qquad
 -B(D_\lambda-D_\mu,D_\lambda-D_\mu)=\sum_{ij}(\lambda_{ij}-\mu_{ij})^2.
\]
See [the full metric](place_metric.md) for all breakpoints and a complete criterion for numerical equality, and [the budget theorem](place_budget.md) for the cost of smaller integral representatives.

## 5. What was checked

[`Hull.lean`](lattice/Hull.lean) constructs the finite exponent set and its support. It proves equality with the toric expression on the specified valuations and uses [`Union.lean`](lattice/Union.lean) to prove the mixed reading. The exported theorem `LVII.Union.Panel.hull_union` uses the linear functional $D\mapsto I(DZ)$, the two axis separation hypotheses, vanishing on functions zero on the designated evaluations, and the common pair weight. It permits arbitrary additive exponent groups. The [specialization to finite places](places.md) is a paper verification of those inputs.

As an independent finite control, [the volume code](place_fan.py) starts from integer vertices. For each mixed coefficient it enumerates primitive normals of independent face chords and recurses on exposed faces. Dropping coordinate $j$ in a hyperplane of primitive normal $u$ multiplies the Euclidean face volume by $|u_j|/\|u\|$, giving an exact rational computation with no numerical hull tolerances. The input of a projected face can include nonvertices. Only independent chords matter, and each normal is counted once. The result is checked against the profile expression and the [ambient simplex formula](place_fan.md).

The [record](../../../artifacts/campaign57_pilot/gln_place_fan.json) covers all 175 unordered pairs including repetitions on $1\times1$, $1\times3$ and $2\times2$ grids, their 175 reflected controls and 55 further integer polytope pairs in dimensions two through five. It also checks all 512 binary $3\times3$ budgets by enumerating the covers of each demand. The six integral gaps at that size have real budget $3/2$ and integral budget 2. Finally the program constructs the finite-field point sets and counts every affine and infinite line for $q=4,16,64$. These checks operate on the finite formulas. They do not sample an adelic chain.
