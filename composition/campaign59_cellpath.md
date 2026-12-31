# LIX · Cycles of magnitudes and rotations across every Walsh shell

[Lower shells](campaign59_seventh.md) · [Prediction](fiftynine/participants.md#beyond-the-sixth-shell) · [Path tests](fiftynine/_cellpath.cpp) · [Full enumeration](fiftynine/cellpath.py) · [Surviving addresses](../artifacts/campaign59/cellpath.json) · [Dense families](fiftynine/dense.py) · [Root tests](../artifacts/campaign59/dense.json) · [Checks](../test_composition59_cellpath.py)

Keep the sum-sixteen hypothesis, with neither side marked. Select any five by three pure pairs in the span-seven versus span-nine problem or four by four in the span-eight problem. The [first six shells](campaign59_seventh.md) give the rational lower bound seven. **The number of invertible cells is at most twelve in five by three and at most thirteen in four by four over the rationals. A fully invertible rectangle of either size fails even over the reals.** We first derive a restriction on the geometry of each possible weight list and then use the actual spare addresses. Failing a necessary condition excludes a list. A list surviving these tests alone need have no realization.

## Two paths can force an irrational slope

Use the [direct and complementary readings](campaign57_voidcells.md#two-equations-at-each-cell) $F=1$ and $U$ on each cell. The full matrix of complementary readings has rank at most one. Call the bipartite graph of invertible cells $G$. On its edges $|U|=1$. So throughout the row-by-column rectangle of **each connected component** of $G$, $|U|=1$. On a singular cell there the two nonzero channel magnitudes $|p_0\pm p_1|$ are matched, in some order, to the reciprocal magnitudes of $|q_0\pm q_1|$. Indeed the direct equation matches one and the complementary equation matches the other.

Consequently any path of these singular cells linking the two ends of an invertible cell forces the same matching there. In the sum and difference channels an invertible sign table is half another sign table with product of the four signs negative. The direct equation thus becomes
\[
  2=\epsilon+\eta+\gamma z+\zeta/z,\qquad
  \epsilon\eta\gamma\zeta=-1,\qquad z>0
\]
where $z$ is the ratio of the two row-channel magnitudes. Equality $z=1$ would set an actual weight to zero. Opposite first signs force $z+1/z=2$. Equal first signs force $z-1/z=0$ or $\pm4$. Thus a real coefficient field admitting a nondegenerate solution must contain $\sqrt5$.

The implementation first tests the singular path, then identifies channel magnitudes using every direct singular edge and the extra edges just proved. Logically any column channel denotes its **reciprocal**, and an edge certifies nonvanishing. Two equal channels of the same pair are impossible. The same ordered channel magnitudes on two parallel pairs on one side give a [forbidden translate](campaign57_scalarcells.md#a-further-prohibition-from-the-half-argument), since the signs on the two channels can only swap the two coefficients or negate both. Finally two channel identifications reaching an invertible cell, in either order, give the same quadratic test even if they followed different paths.

## Keeping the signs

Orient the two positions of each pair by swapping them when needed so that $U=1$ on every edge of $G$. The sign factorization permits this. Every invertible sign matrix is now a scaled rotation of the form
\[
               A=\begin{pmatrix}a&b\\-b&a\end{pmatrix},\qquad a,b=\pm1.
\]
Both readings are one on every singular cell internal to a component as well. Write $v=(x,y)^\top,\ D=x^2-y^2,\ N=x^2+y^2$.

1. For a singular table $H=\left(\begin{smallmatrix}a&b\\c&d\end{smallmatrix}\right)$ in such a rectangle, the opposite weights are $O v/D$. Here $O=\operatorname{diag}(a,-a)$ if $b=c$, and $O=\left(\begin{smallmatrix}0&b\\b&0\end{smallmatrix}\right)$ otherwise. Substitute in the two readings, or solve the two reciprocal channel equations including their signs. In particular $D\ne0$.
2. Suppose two vertices on one side are known to have weights related by a signed quarter-turn, possibly the identity or half-turn. At a shared invertible neighbor, pull both direct equations back to the same $v$. The resulting tables $A,B$ are scaled rotations. Equality adds no constraint and opposites contradict $F=1$. Otherwise $(A+B)/2$ is a rotation through a multiple of a right angle and $(A-B)/2$ is perpendicular to it. Adding and subtracting the equations forces the opposite weights to equal $O v/N$ with $O=(A+B)^\top/2$.
3. **Parallel directions supply the first rotations even in a dense rectangle.** Take two pairs with the same binary difference. At every common invertible neighbor their oriented tables satisfy $B=\pm A$, since they are translates and the determinant signs agree. Their weights must be independent. Proportionality would force the factor $\pm1$ at the first shared neighbor, forbidden for these translates. Thus the vector $Aq$ is determined by its two inner products $1,\pm1$. Wherever the same sign recurs, $A_j q_j=A_k q_k$, forcing an actual rotation $q_k=A_k^\top A_j q_j/2$. This gives at most two readings. In particular three parallel partners cannot occur opposite these two rows when all six crossings are invertible. This intervention uses binary addresses, which would be lost in a purely scalar quotient.

## Propagating the two divisors

On a connected component of the newly forced relations take a row as base with weights $v$, unless it consists entirely of columns, when only rotations relate them. If a $D$ relation is present, $D\ne0$ throughout. Put $\rho=N/D$, so $|\rho|>1$ because both physical weights are nonzero. A row has weights $R v\rho^e$ and a column $R v\rho^e/D$, for a signed permutation $R$ and integer $e$. Start with identity and zero. Put $\sigma(R)=1$ when $R$ is diagonal and $-1$ otherwise, so $D(Rv)=\sigma(R)D(v)$.

| Forward relation | New signed permutation | New exponent |
|---|---|---:|
| $O w$ | $OR$ | $e$ |
| $O w/D(w)$ | $\sigma(R)OR$ | $-e$ |
| $O w/N(w)$ | $OR$ | $-1-e$ |

For reversal transpose $O$, with a further factor $\sigma(O)$ in the $D$ case. A return must have the same exponent by norm, then the same permutation since $v$ has distinct nonzero absolute entries. For equal exponents on the same side relative permutations are rotations. Indeed their parity of $N$ steps agrees, and so does their parity of $D$ steps. A half-turn or identity on parallel directions again gives a forbidden translate.

Each internal crossing, including one not used to build the paths, gives
\[
           1=\frac{v^\top R_i^\top H_{ij}R_j v}{D}\rho^{e_i+e_j}.
\]
The only possible patterns over the rationals have normalized diagonal $(1,-1)$ at a singular cell, $(1,1)$ at an invertible one, off-diagonals opposite, and exponent sum zero or $-1$ respectively. For opposite off-diagonals this follows directly. With equal off-diagonals the numerator is $\pm D\pm 2xy$ or $\pm N\pm 2xy$. Write $u=2xy/D$, so $1+u^2=\rho^2$. The first alternative requires $|1\pm u|=|\rho|^m$ for some integer $m$. For $m=0$ this gives $u=0$ or $|u|=2$, and the latter requires $\sqrt5$. For $m=1$ squaring forces $u=0$. Otherwise, after squaring and clearing powers of $1+u^2$, $u$ solves a monic integer polynomial up to sign. A rational $u$ is integral, impossible for a nonzero integer with $1+u^2$ a rational square. In the second alternative $|\rho\pm u|=|\rho|^m$ forces $2|\rho|=|\rho|^m+|\rho|^{-m}$. For $|m|\le1$ this contradicts $|\rho|>1$. Otherwise $|\rho|$ solves a monic integer polynomial with constant one, also impossible.

If there is no $D$ step, all forced maps are rotations and inversions in $N$. The vectors are just rotations of $v$ on one side and of $v/N$ on the other. The recorded exponents are then zero and $-1$ as formal labels. All internal crossings are invertible, since each link stays in one component of $G$ and any internal singular cell would have supplied a $D$ step. The normalized table is a scaled rotation. Only the diagonal $+1,+1$ passes. This reasoning allows balanced weights and works over the **reals**.

Iterate the new norm relations between different components. Each insertion joins two components. This terminates even if a test on the next step finds an incompatible return.

## Surviving addresses

Repeat the [full support enumeration](campaign57_voidcells.md), emitting every intermediate list instead of stopping at three invertible entries. We recover all the earlier stage totals before the new tests. The numbers below count the same lists in the earlier normalization. The first table starts at seven entries. The second keeps the individual cell counts after the last stage.

| Selected | Before new tests | After reciprocal paths | With rotations | With parallel directions |
|---|---:|---:|---:|---:|
| 5 by 3 | 42,534 | 11,743 | 6,492 | 2,112 |
| 4 by 4 | 91,495 | 22,633 | 10,988 | 3,120 |

| Selected | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5 by 3 | 903 | 801 | 289 | 74 | 0 | 45 | 0 | 0 | 0 | — |
| 4 by 4 | 294 | 2,079 | 496 | 156 | 0 | 72 | 21 | 0 | 0 | 2 |

Stage indices 0 to 3 in the archive are the singular path, collapsed channels, translated pair and double reciprocal exclusions. Indices 4 through 8 are failures of orientation, consistency of a return, a normalized crossing, a parallel translate and opposite sign tables respectively. Indices 9 through 13 repeat these with parallel directions supplying rotations. Index 14 is unused and 15 records survival.

A useful reverse check is to reselect all pure pairs from the [actual real solution](campaign59_pentagon.md). In five by three the ten choices have six invertible cells. Five hit the rational obstruction at the first test. In four by four ten of the fifteen six-cell choices and **all ten** seven-cell choices hit it too. The other five choices in each size pass these necessary tests. Thus enforcing the rational criterion on every field would reject a verified geometry.

## Why the last two dense rectangles fail

For a completely invertible board there are no singular edges and all the tests just applied work over the reals. Only the two bottom-right entries survive. They have a common set of row pairs and different column pairs. Here are orientations giving complementary reading one throughout.

| Rows | Columns |
|---|---|
| (1,0) (2,3) (4,8) (10,6) | (0,7) (10,1) (2,5) (4,15) |
| same | (0,7) (10,1) (8,3) (14,9) |

Let $J$ be the positive quarter turn, $T=I+J$ and $U=I-J$. The actual sign tables in the two cases are
\[
 \begin{pmatrix}T&T&T&T\\ T&-T&-T&T\\T&U&T&-U\\T&U&-T&U\end{pmatrix},\qquad
 \begin{pmatrix}T&T&T&T\\ T&-T&T&-T\\T&U&U&-T\\T&U&-U&T\end{pmatrix}.
\]
The first two rows are parallel in address and independent in weight. Thus the column weights have the form $A,B,B,A$ or $A,B,A,B$. The next two rows are also parallel and independent. Equal readings there give $T A=U B$, hence $B=JA$. By common reciprocal scaling take $A=(1,x)$ with $x\ne0$. Solving the two independent pairings gives row weights $B,A,B,A$ or $B,A,A,B$ respectively, divided by $1+x^2$. Direct multiplication verifies both families.

Each side has eight free addresses. A further scalar component needs two or three of them since a conic needs at least five. For an opposite pair $(i,j)$ with weights $p,q$, write
\[
 G(y)=p(-1)^{i\cdot y}+q(-1)^{j\cdot y},\qquad
 F(y)=q(-1)^{i\cdot y}-p(-1)^{j\cdot y}.
\]
Here the dot in the exponent is binary. Omit the common denominator. For each free address form the three-vector $W(y)=(F_k(y)-F_0(y))_{k=1,2,3}/2$ over the four opposite pairs. This is the [corrected reading](campaign59_sixcells.md) because the complementary entries all agree. For a new scalar component the $W$ columns on its support must be collinear, with the three rows there proportional to its coefficient list. That list must give a **nonzero** pairing against $G_0$.

There is a short check using only linear polynomials. On **each** of the four boards of free addresses all $W(y)$ have a constant nonzero entry. Take the monic gcd of the three minors of each pair. The [independent test](../test_composition59_cellpath.py) computes the same distribution in every case.

| Gcd | $1$ | $x$ | $x^2+1$ | $x^2-1$ |
|---|---:|---:|---:|---:|
| Pairs | 12 | 8 | 4 | 4 |

Only $x=\pm1$ can contribute. In either case the four collinear pairs are disjoint, excluding every triple. On each pair every row of $W$ pairs to zero with $G_0$. This last direct reading rules out all eight specializations per side. As a second check the general support procedure tests the open set and the roots of 21 distinct real-rooted factors on each installation, including 15 linear and six quadratic factors. It also finds no admissible scalar extension.

The rational upper bounds follow. Eleven is excluded at both shapes, and complete invertibility is excluded over the reals as well. The other entries in the second table still require the direct, complementary and unused-address tests together.
