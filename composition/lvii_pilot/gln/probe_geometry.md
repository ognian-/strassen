# A pair of six-vertex polytopes rules out small global ambiguities

[Panel and lift](probe_lift.md) · [Global question](conjugate.md) · [Primary measurements](probe_primary.md) · [Mixed tags](probe_mixed.md)

Use the notation of the lift. The following arguments prove the three-test upper bound for **$a=2,\ b\le7$**, including the even cases. They also handle collinear first inputs with coprime sizes and $b\le7$, regardless of the size of the first input. A lower bound against two fixed probes is already available in the [original experiment](conjugate.md#reading-characters-and-choosing-the-probes).

Suppose $\Delta=fv\ne0$. Let $P_i$ denote the actual exponent hull of $v_i$. Write $x,y,z,w$ for the four exponent directions of $X,Y,Z,W$ and
\[
  (r_0,r_1,r_2)=(0,-x,-z),\qquad (s_0,s_1,s_2)=(0,-y,-w).
\]
Expansion gives
\[
 \operatorname{vert} P_0=x+z+y+w+\{r_i+s_j:i\ne j\},\qquad
 \operatorname{vert} P_1=y+w+\{-r_i+s_j:i\ne j\}.
\]
Each has six terms of affine dimension four, with the unique affine dependence given by the alternating signs on the six off-diagonal cells of a three-by-three array. All six are vertices, since each side of this dependence uses three terms. Every pair is an edge. A pair, or a triple containing both signs, can be exposed by assigning height zero there and strictly negative heights on the complement respecting the unique relation. No two different edges of either hull are parallel, since any four vertices are affinely independent. Any translate of one **vertex set** meets the other in at most two points. For a common displacement its first coordinate fixes $\{i,i'\}$ from the sum of two triangle vertices. A nonzero second displacement fixes the ordered pair $j,j'$, giving at most two orders for $i,i'$. For zero second displacement $j=j'$ must avoid both first indices. Again there are at most two choices.

## A projection lemma

For the identity or projection $\pi$ along any one-dimensional direction let $Q_i=\pi P_i$.

**At least five vertices remain.** For a line kernel, dimension drops to three. If the hull were a tetrahedron, retain a preimage at each of its four corners. In the balanced dependence the omitted two cannot have the same sign. Otherwise the sum of their barycentric vectors would have a negative coordinate at the remaining corner of that sign. With opposite signs, their difference would have $\ell^1$ norm four. The difference of two probability vectors has norm at most two.

**Neither projected hull can contain a translate of the other.** Ignore the two fixed offsets. Use the first coordinate plane $E=\langle x,z\rangle$. If the kernel lies in it, or if the projection is the identity, the second triangle remains visible and inclusion must align its three vertex levels. The fibres there are reflected equal-length segments. Each pair would have to coincide. This requires all three pair sums of the projected $r_i$ to agree, impossible.

Otherwise $E$ survives injectively. Modulo $E$ the second triangle projects to a line. With three distinct heights, comparing the segments at the two extreme heights already forces two different $r_i$ to agree. If two heights tie, name their indices $i,j$ and the remaining one $k$. Translate $r_k$ to zero. The singleton height forces the relative translation $r_i+r_j$ in $E$. At the tied height the first hull is the convex hull of two segments $[0,r_j],[0,r_i]$ at two offsets. The second uses their negatives at the same offsets, plus the forced translation. Apply a linear functional taking value one on both $r_i,r_j$. The two resulting intervals have the same length and their starting points differ by one.

These assertions persist on adding the same Minkowski summand and translating each hull. Support functions cancel the common summand in a containment, and the normal fan of a sum refines those of the summands. In particular **adding a nontrivial segment to either original hull produces at least ten vertices**. Project along it and count the two endpoints over each of at least five vertices. The same count excludes a nontrivial segment summand of either original hull, and thus excludes any binomial factor in the cofactor on any rational grid.

### A fact about summands

On a triangular face the edge fractions attributable to a given Minkowski summand are constant. The three oriented edge vectors sum to zero and this is their only relation. Use the unique summand vertices above each exposed vertex and the parallel summand edges, with a point allowed as fraction zero. If all edges are connected through such triangles, the summand is a point or a translate of a positive homothety of the whole polytope. This applies to the two six-vertex hulls by their exposed triples. It also applies to three-dimensional hulls with five vertices. If a quadrilateral face occurs the hull is a pyramid with triangular sides, and otherwise every face is triangular.

## The first slot projects to one point

Let $L$ be the direction span of the untagged first list $A$, and $\pi$ the quotient by $L$. Suppose $\dim L\le1$. Write $m$ for the common first mean. From the two free label equalities and $\Delta=fv$ the projected positions of $B$ contain all vertices of
\[
             Q_0+\pi F-\pi m,\qquad Q_1+\pi F+\pi m,
\]
where $F$ is the exponent hull of the multiplier before any numerical evaluation. Indeed a discrepant position must occur in the untagged product, with all first entries projecting to $\pi m$ or $-\pi m$. The two hulls have at least five vertices each, and each has a vertex exclusive to it by noncontainment. Their union therefore needs at least six columns. This rules out $b\le5$.

**Coprime ranks.** When $\gcd(a,b)=1$ the first span of the primed candidate is also $L$. In the projected free equality $AB=A'B'$ the left has coefficients divisible by $a$. For each prime dividing $a$, the projected $B'$ has nonzero reduction by its total. In the Laurent domain modulo this prime all coefficients of projected $A'$ are therefore divisible, and dividing and repeating gives divisibility by $a$. Hence $A'$ projects to a single position, equal to $\pi m$. Use the reverse argument for equality of spans. Projected columns of $B,B'$ now have the same locations and masses. This reasoning also applies in higher dimension.

If $b\le7$, one of the two exclusive vertices is a singleton column. The free product there gives equal untagged $A,A'$ by their common mean and hence equal $B,B'$ by cancellation. The label missing at that exclusive column gives $A'=\theta A$ for a single tag $\theta$ **before numerical evaluation**, using conjugation if needed. This follows by cancelling the one monomial on each side.

Choose a numerical tag evaluation with nonzero discrepancy. Over the angular Laurent domain we have
\[
        A J_0=fv_0,\quad C J_1=fv_1,\qquad
        J_0=B-\theta B',\quad J_1=B-\theta^\sigma B'.
\]
Apply $\sigma$ to the tag before evaluation. Both $J$ supports fit in the same seven positions. The nonzero $A,C$ are univariate up to monomials. They divide $f$ since the cofactors have no binomial divisor. If $A,C$ are nonassociate then by their least common multiple one of $f/A,f/C$ has a nonunit univariate factor up to a monomial. The corresponding $J$ has at least ten vertices by the projection lemma.

Otherwise the $J$ hulls are translates of $P_0,P_1$ plus a common summand. Noncontainment and the seven-position budget force exactly six vertices each. The normal fans are unchanged since the common refinement has no extra maximal cones. By the triangular-face argument any nonpoint summand would make the original hulls positively homothetic, impossible by noncontainment. For a point summand the two translated six-term sets overlap in at most two places. They would need at least ten positions. This proves the coprime claim.

## The remaining pair of sizes two and six

Suppose $a=2,b=6$. Both first pairs have distinct exponents as otherwise the identity projection requires seven positions. In the projection along the first pair, the two hulls each have five vertices with four shared, exhausting six singleton columns. They are three-dimensional. The triangular-face argument forces $\pi F$ to be a point, since a nontrivial summand would make the two projected cofactors positively homothetic.

Every projected cofactor fibre now survives. Its polynomial is multiplied by a nonzero polynomial in one fibre, and multiplication by a tag-free nonzero scalar Laurent polynomial is injective on the tag ring. Neither projected cofactor can have a sixth support point. It would have to be the vertex of the other hull lying outside. Thus in each six-term set exactly one pair coalesces. The same analysis applies to the primed projection.

Common edge directions of $P_0,P_1$ are exactly the edges of the two coordinate triangles. A mixed difference would require four off-diagonal cells in a two-by-two rectangle on just three indices. By [reindexing](probe_lift.md#the-common-multiplier-and-its-symmetry) take the deleted coordinate to be $X$ or $Y$. In the remaining order from $X,Y,Z,W$ the unique translations giving four overlaps are the following. Translate the second hull by $2\pi m$ to compare with the first.

| Deleted | $2\pi m$ | Common rectangle | First extra | Second extra after translation |
|---|---|---|---|---|
| $X$ | $(0,0,0)$ | $\{0,1\}^2\times\{1\}$ | $(1,1,0)$ | $(1,0,0)$ |
| $Y$ | $(0,1,0)$ | $\{0,1\}\times\{1\}\times\{0,1\}$ | $(1,0,1)$ | $(0,2,1)$ |

Displacement normal to the rectangle gives at most two matches via the extras. A nonzero displacement within its plane permits at most two rectangle matches and one extra. The table follows by expanding the minors.

If $A'$ has the same direction as $A$, every projected $B'$ column is also single. As above an exclusive vertex forces $A'=\theta A$. The binomial argument with $J_0,J_1$ finishes this case and requires no coprimality once the direction agrees.

Otherwise the projected $A'$ positions have nonzero difference $h$. In the projected free product each of six locations has multiplicity two, so $A'B'$ partitions them into three disjoint $h$ pairs. On each $h$ line the first position needs two copies of the initial $B'$ shift and the next position therefore needs no more. Remove each such pair in turn. In the $Y$ row of the table no difference occurs three times. In the $X$ row only the $Z$ direction can do so. Indeed a within-rectangle difference occurs at most twice and only that edge also occurs between the extras. Across different normal levels there are at most two matches. Each original direction is a triangle edge. The two must be distinct edges in the first triangle.

Rebase at their common endpoint, making them parallel to $X,Z$ respectively. Applying the table both ways forces $m$ to lie on both axes, hence $m=0$. Since $F$ projects to a point along both axes, $F$ is a point. Remove its common translation. At each of $(Y,W)=(1,1),(0,1),(1,0)$ the free product locations make complete grids with $X,Z$ coordinates zero and one. The $X$ projection gives two $Z$ levels, each from two $X$ levels occupied once, and the $Z$ projection similarly gives the two $X$ levels. The first pair and its conjugate have the same exponent support since their mean is zero, and similarly for the primed pair.

Evaluate tags with nonzero discrepancy. In one grid write $L_{xz}$ for the primed to unprimed coefficient ratio of label zero, $x,z\in\{0,1\}$. This is a nonzero rank-one array $a'_z b'_x/(a_x b_z)$. For label one the ratio is $L_{xz}H_z/J_x$ with $H_z,J_x$ nonzero and independent of the grid. Only the first input changes under this conjugation, and its two entries have a consistent order in each grid.

* At $(Y,W)=(1,1)$ both minors vanish on $x=z$. Thus $H_z=J_z$ for both indices.
* At $(0,1)$ the first minor vanishes precisely at $x=0$ and the second precisely at $x=1$. Thus $L_{0z}=1$ and $L_{1z}$ is constant $\gamma\ne1$ by rank one. The other ratio gives $\gamma H_z=J_1$ for both $z$, contradicting $H_1=J_1$.

This excludes the last possibility. The same translated-column method will matter for [larger first ranks](probe_mixed.md).

## Cost of a centrally symmetric summand

Let $P$ be either of the original six-vertex hulls. If a centrally symmetric polytope $F$ is not a point, $P+F$ has at least ten vertices. Equality requires a **segment**.

For $\dim F=1,2,3$ quotient by its direction space. Above a vertex of the projection the exposed face contains a translate of $F$, and is itself a sum with $F$. It has at least as many vertices as $F$ by refinement of normal fans. Since a centrally symmetric $d$-polytope has at least $2d$ vertices in opposite pairs, the lower bounds are respectively $2\cdot5$, $4\cdot3$, $6\cdot2$. For equality in the first case there are five projected vertices and all ten vertices occur in pairs over them along the segment.

For dimension four suppose the sum has at most ten vertices. The normal fan of $F$ has eight or ten full cones. In an opposite pair let $1+i,1+j$ be the counts after refining by the fan of $P$. The sum of the excesses $i+j$ over all pairs is at most two. Further refining by the fan of $-P$ gives at most $2(1+i)(1+j)$ full cones over this pair, by symmetry and intersection. In total this is at most fourteen, even allowing both excesses in one pair. This would refine the fan of $P-P$.

Yet $P-P$ has thirty vertices. Prescribe heights $1,-1$ at any ordered pair of distinct vertices of $P$. If they have like signs in the circuit give all remaining vertices height zero. Otherwise give the other vertices of the first sign height $-1/2$ and the other vertices of the second sign height $1/2$. These assignments respect the sole affine dependence and realize this pair as unique maximum and minimum. Each ordered difference is thus exposed with unique decomposition. This excludes dimension four.
