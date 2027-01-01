# LX · Three divides every integral multiplier for 49

[Setup and surviving ranks](campaign60_batch.md) · [Prediction log](sixty/batch.md) · [Generator](sixty/batchdistance.cpp) · [Replay](sixty/batchdistance.py) · [Counts and witnesses](../artifacts/campaign60/batchdistance.json) · [Checks](../test_composition60_batch.py)

**The four-site, four-copy Walsh equation for $I_7\otimes I_7$ has no solution over $\mathbb F_3$.** This is a finite proof. It permits arbitrary independent linear maps at the four sites. It makes no rational minimality assumption. In particular any integral multiplier is divisible by three. Conversely the [golden example](campaign59_pentagon.md) works over the field of nine elements with multiplier $5\equiv2$. Degree two is necessary and sufficient for an extension of the ternary field. The [inverse proof](campaign60_batchreturn.md) even recovers the missing field coordinate from a labelled conic.

## Make one side scalar

Write the flattened equation as $P H Q^\top=I\otimes I$ with $P,Q$ the lists of rank-at-most-one matrices and with the right side viewed as a rank-one outer product. Their spans both contain $I=I_7$ and have dimension at least seven. The Walsh matrix is invertible since $H^2=16I$. The sum of the two dimensions is at most seventeen by the rank inequality. Use a side of dimension seven or eight for $P$.

**Ternary splitting lemma.** On this side there exists a linear map from the span to seven coordinates taking $I$ to the all-ones vector and every individual matrix to a vector of weight at most one. These become the diagonal entries of new rank-at-most-one matrices. Hence a solution would have one with seven disjoint scalar lists, keeping all opposite maps unchanged.

First, a rank-two target in a three-dimensional plane of two-by-two matrices splits into two such coordinates. The plane has equation $v^\top C u=0$ on $uv^\top$ for a nonzero matrix $C$. If $\operatorname{rk} C=1$, the rank-one points lie in two linear subspaces of dimension two, each missing the target. For each subspace take a functional vanishing there and equal to one on the target. If $C$ is invertible the rank-one points form a smooth conic. There are four projective points over $\mathbb F_3$, one per $[u]$, with any three independent (in suitable coordinates the conic is $[a^2:ab:b^2]$). Pairs spanning a line through the target are disjoint, since no three points are collinear. Choose a perfect matching avoiding those pairs. The two line equations, normalized on the target, give the desired coordinates. Over any field the same argument works on at most four used conic points.

Take a basis of seven or eight of the given rank-one matrices. The expansion of $I$ uses at least seven basis elements.

* If it uses seven, rescale them to sum to $I$. They become the seven diagonal units by a change of basis since both factor lists are bases. In dimension seven this is enough. In dimension eight write the additional matrix as $M$. After scaling, every extra rank-one direction outside the diagonal is $M+D$ for a diagonal $D$. Any difference has support at most two on the diagonal. If every difference has support at most one then all the $D$ are supported on one axis at most, because $M$ occurs. Send $M$ to zero. Otherwise two such matrices differ on exactly two axes. Both are supported in that two-by-two block by equality of the column and row spans with those of their difference. All extra matrices have a common nonzero off-diagonal entry there. Any outside diagonal entry would give a nonzero minor. This leaves five scalar axes and the rank-two plane just handled.
* Suppose all eight are used. Normalize them as $T_i=u_iv_i^\top$ with $\sum T_i=UV^\top=I$. A combination on $k$ terms with nonzero coefficients has rank at least $k-2$ since both factor lists lose at most one rank on any subset. Thus a rank-one matrix uses at most three terms. On three terms two coefficients agree over the ternary field. Exchange one of those two basis elements for that matrix. In the new expression for $I$ the other coefficient vanishes, returning to the first case.
* It remains that every nonbasis direction uses two terms. Each such pair must be proportional on one factor. There is at most one proportional pair per factor as each kernel has dimension one. If there are zero or one pairs, erase one axis, choosing one of its endpoints when a pair exists. The other seven coefficient coordinates work. If both pairs exist, their supports meet since generators of $\ker U,\ker V$ have nonzero dot product by invertibility of $UV^\top$. They cannot coincide by basis independence. Their union has three indices and spans dimension two on each factor. Its sum has rank two because the other five terms must reach rank seven with it. Again apply the plane argument and retain the other five coordinates.

## A joint distance bound

Let $p_1,\ldots,p_7$ be the resulting disjoint nonempty lists. For every $c\in\mathbb F_3^7$ with $\sum c_i=1$ the response
\[
             g=H^\top\sum_i c_i p_i
\]
satisfies $\sum_y g(y)Q_y=I$. Consequently its support has size at least seven.

For **two** such responses $g,h$ put $D=\{y:g(y)\ne h(y)\}$ and $C=\{y:g(y)=h(y)\ne0\}$. Their difference gives a full-support zero sum on $D$. There the ranks of the two lists of site vectors sum to at most $|D|$ by the rank inequality, since all the difference weights on $D$ are nonzero. Any weighted sum on $D$ thus has rank at most $|D|/2$. Reading $g$ proves
\[
            2|C|+|D|
       = |\operatorname{supp}g\cup\operatorname{supp}h|+|C|\ \ge 14.
\]
Only the rank of the target matters in this argument. For rank $r$ the bound is $2r$, attained by two disjoint rank-one bases of the same identity. For more than two readings take $C$ where all agree and are nonzero, $D$ where they do not all agree. A generic linear combination of differences after extending scalars is nonzero everywhere on $D$, giving exactly the same bound.

## How many singleton lists?

The [LVI quarter and half arguments](campaign56_twohalves.md) apply here. The following details ensure there is no assumption about a large residue field.

If there are three singleton readings on one side, translate the first to zero and scale to one. Translate on the opposite side to make both remaining weights one, possible because they are signs and the two nonzero addresses are independent. Translations absorb Walsh characters in the other maps. The opposite matrix sums on the four sign quarters are $J,-W,-W,W$ where $J-W=I$. Both ranks are three or four. If one is three the other is four, and the column spaces are complementary, as are the row spaces. Choose bases putting their sums in separate identity blocks. The rank-four quarters have four independent factors on each side, and block trace is constant on their terms with the corresponding sign. In each rank-three quarter at least one factor list has rank three since two of rank four give rank four. It lies in the corresponding three-space. Thus projecting onto the four-block annihilates each term there. This yields a functional constant by quarters seeing $\pm4$ on $I$.

If both ranks are four, normalize $W$ to a four-block identity. Trace in that block sees $1$ on its four terms and $-1$ on each term of the negative quarters. Extend it to a common value $c$ on the four $J$ terms. Indeed the matrix spaces supported on the two blocks meet in dimension at most one, consisting of rank-at-most-one matrices, since both pairs of factor spaces span dimension seven. A rank-one matrix in the span of the $J$ terms is proportional to one of them by independence of both lists. Thus at most one term $X$ dictates $c$. If unconstrained choose zero. Otherwise $c\ne1$, since trace one would imply $\operatorname{rk}(W-X)=3$ by rank-one subtraction while $\operatorname{rk}(J-X)=3$, impossible for their rank-seven difference. The functional sees $4(c-1)$ on $I$. In either case four is a unit and a quarter-constant reading has Walsh support at most four, a contradiction.

With two singleton lists normalize both to one. On the opposite side the positive half sums to $I$ and the negative half to zero. Every matrix in the negative span has rank at most four by the two factor ranks. If the positive span has dimension seven, use diagonal coordinates. At least six axes occur just once. The intersection with the negative span involves at most four axes. In dimension eight the positive terms are independent, and a combination with $k$ nonzero coefficients has rank at least $k-2$. So at most six terms occur in the intersection. For both support counts extend to an infinite field and take a generic intersection element, then descend the resulting coordinate vanishings. In either case two functionals on the positive terms extend by zero on the negative span and are singletons seeing one on $I$.

Move both origins to zero. The directions of the marks must be orthogonal by the four direct equations. Use $0,1$ on the scalar side and $0,2$ opposite. Each scalar group sums to one on addresses with the second bit clear and zero on the other half. Seven groups share eight positive positions. Among the five nonmarks at most four can take any negative slots, since at least two are required. Thus exactly one group takes two positives, both weighted $-1$, and the other four take a positive unit and two opposite negative weights each. For the positive pair the projections modulo the first bit are equal or distinct nonzero points in the remaining two-bit space. Linear changes preserving the marks put it at $(4,5)$ or $(4,8)$, using shears into the first bit to fix the lifts.

## Exhausting the scalar choices

The [C++ source](sixty/batchdistance.cpp) uses the matching generator through `orbits` in [LVII](fiftyseven/_singular.cpp). With zero marks at least five groups must be pairs, and with one mark at least three, by charging three positions for every larger group. Anchor exactly that many pairs. The affine action gives 57 or 6 representatives of respectively 7,567,560 or 120,120 matchings. The generator visits all matchings containing $(0,1)$, testing both endpoint orientations and all invertible binary linear maps sending a chosen difference to one. The masses use $120/k$ for $k$ anchored pairs by double counting an incident edge.

For one mark offer it every unused location. Use a common sign to normalize the singleton if present. On the anchor positions enumerate all signs up to modulation by a Walsh character, adjusting the common sign to preserve the mark when present. Extend the remaining groups in list order by every pair of disjoint plus and minus masks of feasible support size. For two marks use the two starting shapes above and all signed triples. The two mark test uses the same general responses, without requiring the unseen side to be scalar.

| Marks on chosen side | Starts | Final group trials | Passing the one-response check there | Passing both |
|---:|---:|---:|---:|---:|
| 0 | 1,824 | 85,096 | 8 | 0 |
| 1 | 264 | 464 | 2 | 0 |
| 2 | 2 | 192 | 64 | 0 |

For zero marks postpone the two-response check to the last group to retain all eight failures. With marks both checks apply at every stage, so the final trials already reflect earlier pruning. The counts are visits, not isomorphism classes. In [the archive](../artifacts/campaign60/batchdistance.json) each unmarked failure includes the seven signed masks and two ternary indices with the first coefficient in the units place. Every one passes all 729 single responses. The paired bounds are 12 once and 13 seven times. Nothing has to be assumed about the unseen maps beyond their actual two-factor form.

## A basis-independent price at three

Suppose now that rational maps solve the equation with multiplier one. For the $P$ list define
\[
 m(P)=\min_{i_1,\ldots,i_k}
   \frac{v_3\!\left(\operatorname{tr}(P_{i_1}\cdots P_{i_k})\right)}{k}
\]
over directed simple cycles including loops, ignoring zero traces. A loop exists since $I$ is in the span and has trace seven. Define $m(Q)$ likewise. Then
\[
                    m(P)+m(Q)<0.
\]
Both minima occur by length seven. This statement does not require the minimal span census.

Write $P_i=u_i v_i^\top$ and draw an edge $i\to j$ of weight $v_3(v_i^\top u_j)$ when the pairing is nonzero. The cycle weight is exactly the numerator. Subtract $m(P)$ from every edge. No cycle now has negative weight. From an extra source with free edges take shortest distances $d_i$ and put $a_i=-d_i$. All adjusted weights $w_{ij}-m(P)+a_j-a_i$ are nonnegative. One may realize rational valuations by adjoining $\pi$ with $\pi^e=3$ for a common denominator $e$. To see explicitly that the residue field stays ternary, assign $\sum_{j<e}c_j\pi^j$ the least $v_3(c_j)+j/e$. The smallest term is unique, so products have additive valuation even after replacing $\pi^e$ by three. This gives a field by finite dimensionality, a discrete valuation and residue $\mathbb F_3$.

Scale the $u_i$ by elements of valuation $a_i$ and the $v_i$ inversely. A common scalar on all $P_i$ of valuation $-m(P)$, put on the $v_i$, now makes every pairing integral. On a shortest minimizing cycle, these pairings reduce to a weighted permutation matrix. A further nonzero reduced entry within its vertices would close a shorter zero-weight cycle. Hence its length cannot exceed the factor dimension seven. The lattice generated by the rescaled $u_i$ has full rank since $I$ lies in the matrix span. In a lattice basis the rescaled columns and the adjusted row functionals are all integral.

If $m(P)+m(Q)\ge0$ use reciprocal common scalars of valuations $-m(P)$ and $m(P)$ on the two sides. The same lattice argument makes both lists integral. The identity survives both basis changes. Reduction gives the forbidden ternary solution. This proves the strict inequality.

In the minimal forms of the [surviving rank table](campaign60_batch.md), the first side is scalar. The second side is scalar or has a single rank-two component. In the latter the same cycle argument bounds length by two within its block. Consequently **some** quantity of one of the following forms must have denominator divisible by three, where $p_i,q_j$ are scalar weights and $M_y$ are the conic matrices with identity target.
\[
        p_i q_j,\qquad
        p_i\operatorname{tr} M_y,\qquad
        p_i^2\operatorname{tr}(M_y M_z).
\]
The two-step test is essential for stable lattices in general, as $E_{12}$ and $E_{21}/3$ both have trace zero. The obstruction leaves genuinely bad reduction open. It does not convert an arbitrary primitive normalization of a rational solution into a nonzero ternary target.
