# LIX · Following a binary cell beyond complementary rank one

[Prediction](fiftynine/participants.md#on-reducing-the-sum-further) · [Unmarked exclusion](campaign59_gridend.md) · [Marked pivot](campaign57_scalarcells.md) · [Propagation](fiftynine/_stars.py) · [Enumeration](fiftynine/twomarks.py) · [Evidence](../artifacts/campaign59/twomarks.json)

**In a minimal rational $X_{7,7}$ solution a singleton cannot occur on both sides.** This includes span pairs $(7,7)$ and $(7,8)$, where the complementary rank is respectively three and two. The rank-one return used at $d_P+d_Q=16$ would be invalid. A pair of marked origins instead turns the direct measurements into a propagation rule in one rational variable.

## Put both origins back

Use [the component census](campaign56_fullspan.md#components-and-complementary-equations). After the earlier two-mark exclusions on either one side, assume one on each. Translate both marks to address zero, absorbing the Walsh signs into the opposite lists and rescaling so both singleton weights are one. Evaluating at an origin shows the opposite matrix sum is the identity. Each scalar list has total weight one. Thus, writing $D(x,y)=x\cdot y\bmod2$ as zero or one, the direct relation is
\[
                        \sum D(x,y)P_x\otimes Q_y=0 .
\]
In particular a scalar component on one side, weighted against $D$, annihilates each component on the other. Ordered weights on disjoint pure pairs with the same binary difference cannot coincide up to reversal, by the [half argument](campaign57_scalarcells.md#a-further-prohibition-from-the-half-argument).

There are seven scalar components on the row side $P$. At least three are pure pairs. With $k$ such pairs, charge $1+2k+3(6-k)\le16$. On the column side $Q$ there are either seven scalar components or five plus a conic of span three and at least five addresses. In the latter case at least two scalar pairs are needed. We propagate through two column pairs and at least three row pairs in either case.

On opposite pairs, a nonzero binary cell of rank one cannot work. It would be an outer product of two nonzero binary columns, each testing an individual weight or the full sum. Therefore each cell is zero or invertible. For
\[
                     D_{pq}=\begin{pmatrix}a&b\\ c&d\end{pmatrix}
\]
invertible, the opposite weights propagate by
\[
                      p\ \propto\
           \begin{pmatrix}c&d\\-a&-b\end{pmatrix}q .
\]
This is unimodular over the integers. Reject a zero entry or zero sum. Since only the direction of each list matters for annihilation, this postpones all divisions.

At any pair, its two distinct nonzero addresses are independent over the binary field. Their common annihilator has three nonzero addresses. At most one disjoint opposite pair lies completely there. Among three row pairs some row therefore links both chosen column pairs. The two column weights take the form $(t,1)$ and $H(t,1)^\top$ projectively, with $H$ a product of the two propagation matrices through that row. The second component of the first pair cannot be zero. Every other row pair has at least one link, because two chosen column pairs cannot both lie in its annihilator. The same applies to new column pairs once the row pairs are installed.

A paired binary coordinate change sends the two initial column pairs to $(1,2)$ and one of $(4,8),(3,4),(4,7)$, using binary addresses as integers. Indeed four independent points give the first case. In rank three the unique dependence has size three or four. Exchange the pairs and their endpoints when necessary to reach the other two cases. Four distinct nonzero points cannot lie in rank two. Enumerating all linking rows gives respectively 14, 6 and 2 different projective $H$ matrices in these frames.

## Return to the remaining slots

For chosen pairs $P_i$ keep the full column
\[
                   V(y)_i=\sum_{x\in P_i}p_i(x)D(x,y)
\]
on every unused $y$. A candidate scalar component there must support a relation on the columns $V(y)$ with every weight and their sum nonzero. On triples take the cross product of two independent constraints, testing any others against it. At lower rank keep the freedom unless a single-coordinate equation or a forbidden constant row prevents it. A conic needs a kernel of dimension at least three with some vector of nonzero sum. This follows by applying all linear functionals on its three-dimensional span to the conic list, whose sum is the nonzero component identity.

* **At least three column pairs.** Propagate each additional pair from the row pairs, retaining disjoint lists with no prohibited translate. At every surviving test there are exactly three row and three column pairs. The nine remaining row slots must be three triples. Each surviving triple partition has all its directions fixed by independent constraints. Put those rows in too, then try three triples in the other nine positions for span seven. For span eight try one scalar at three or four positions and the conic on the remaining six or five. A spare zero slot in a proposed conic is harmless to the necessary kernel test.
* **Exactly two column pairs.** This forces span eight in the columns, two further scalar triples and a conic on five positions. For each triple pair require that on the five remaining positions the projection rank is at most two and is unchanged when restricted to **any two positions**. Indeed the three-dimensional space of conic readings projects onto any three coordinates because all five conic points are distinct with any three independent. A nonzero projected constraint cannot vanish on two positions. At every survivor the rank is two and both triple directions are fixed. The projected row space is therefore the entire annihilator of the conic readings. Take two independent rows $f,g$. A new scalar row must lie in this plane on the conic. The three minors on columns $1,2,k$ for $k=3,4,5$ suffice. Adjoin these constraints and the four ordinary column-pair and triple readings. Try all remaining row partitions. Three pairs require three triples. Four pairs leave seven slots for a triple and another scalar of size at most four, with a possible zero slot. More than four never survive the pure tests.

In both branches unused addresses can be allowed by a larger tested support with some zero weights where only kernel dimension is being tested. Only a **compulsory** triple uses the full nonzero test.

## Why the branch calculation is exact

Start with $t$ indeterminate and record every nonzero polynomial whose vanishing is tested on this branch. Collect every rational root by factoring over the integers and taking the linear factors. Restart the whole computation on each such value, using numerator and denominator for the first weight pair. Every exceptional branch has a first departure, so roots arising solely on exceptional executions are already covered.

For speed use balanced Kronecker substitution at $S=2^{1024}$. It is important here to bound coefficient norms **before** substitution. The first pair has entries of coefficient one-norm one. The second has entry norms at most four, subsequent rows at most eight, and additional columns at most sixteen. In forming triple directions, projections have entry norm at most 32, so cross products have norm at most 2048 per entry. Any next projection on a triple is bounded by 6144. The conic-restriction minors have at most three terms from a cross product of entries bounded by sixteen, hence at most 1536. Tests of proportionality or of the combined constraints on a triple use at most two products in each cross entry and three products in a final dot product. Their norms are far below $S/2$. For the rank tests each division-free step changes an entry bound $B$ to at most $2B^2$. No matrix has more than six columns in those tests, so at most six successful such steps give a bound below $2^{896}$. Thus no nonzero polynomial can evaluate to zero by carrying. Balanced digits recover every coefficient for the root tests. The largest observed degree was 15.

The 22 propagations gave 5,939 distinct tests within runs, counting the same polynomial again across runs. They required 149 rational specializations across runs. For example in the first propagation nine three-pair choices survive generically, increasing to twelve at $t=-2$. The archive retains the changes. Over generic and exceptional runs together the calculation tested 1,490 three-pair and 144 four-pair row lists. There were 1,710 ways to add a column pair, with 352 full row triple partitions. With exactly two column pairs, 216 partial conic cases survived the first restrictions. **No** branch retained an unresolved freedom or passed the final support test.

This result uses the two origins as measurements. With only one singleton, the coefficient sums are compulsory on one side alone. There is then no justification for replacing every direct cell by a binary annihilation. That is the next boundary of the argument.
