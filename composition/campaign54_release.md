# Campaign LIV · Five pairs must be released

[The retained quotient](campaign53_proofs.md#the-complete-three-product-lift-on-the-retained-slots) · [Single releases](../artifacts/campaign54/release.json) · [Basis graphs](../artifacts/campaign54/basiswalk.json) · [Three-dimensional extensions](../artifacts/campaign54/flats.json) · [Closest repairs](../artifacts/campaign54/fivepairs.json) · [Physical routes](../artifacts/campaign54/pivotpaths.json)

**The minimum number of released pairs is five** for a 15-product presentation on walk 19, axis zero. There are exactly 48 distinct nearest presentations. They attain a better addition count than the earlier 15-product witness, but the best retained 16-product presentation is still cheaper in additions.

Work over $\mathbb F_2$. A term $(x,y,z)$ contributes the column $M=yz^t$ on precisely the first-leg slices selected by the bits of $x$. Retaining a pair means requiring this particular $(y,z)$ as a term with some nonzero first factor. The 132 starting lists have thirteen independent columns each. The distance is thirteen minus the largest number shared with any one list. The lower bound allows arbitrary first factors, arbitrary new products and all nine coordinates on each leg. It is local to this target and this catalogue.

| Family | Products | Best unshared score | Best disjoint shared score | Best shared score | Executed XORs at best shared score |
|---|---:|---:|---:|---:|---:|
| XLIV witness | 15 | 56 | 41 | 41 | 48 |
| All 48 nearest repairs | 15 | 52 | 34 | 34 | 41 |
| LIII retained solutions | 16 | 34 | 27 | 27 | 35 |
| Any one release, 16 products | 16 | 34 | 27 | 27 | 35 |

The minima in a row can occur on different decompositions. Even among the 48, neither of the two winners at unshared price 52 attains shared price 34. Between the two improved product counts the break-even price is six XORs per product, with free fanout and no peak charge.

## A concrete repair

Release indices $0,4,5,9,10$ of zero-based list 62 in [LII](../artifacts/campaign52/split.json). Use the following masks in $(x,y,z)$ order.

~~~
(9,6,32)     (16,146,48)   (36,432,32)   (48,128,219)   (52,176,34)
(54,8,1)     (54,48,2)     (72,1,8)      (128,26,128)   (195,32,6)
(256,193,73) (260,328,1)   (288,72,8)    (304,136,201)  (432,8,192)
~~~

The scores are $(53,34,34)$. [The replay](fiftyfour/fivepairs.py) gives both circuit orders, including output transposition, and checks the original 36 nonzero tensor cells and all zeros. The earlier witness has distance seven.

## Releasing one pair

Write $A$ for the 13-dimensional span of a starting list. There are seven such spaces. Let $G$ be the missing slice at $v=16$. The LII left and right quotient $\pi$ kills all of $A$ and leaves $Q=\pi(G)$ of matrix rank three. The other slices lie in $A$. For three new columns their images must be independent and their first factors must all be $v$. With one release the other slices still need the released column on at least one of them. Fifteen products are impossible.

Consider four new columns. Their projected span has dimension exactly three since the other slices require a nonzero relation. In any projected basis the expression for $Q$ uses all three members, by rank. The fourth projection is either zero or a repeat. Indeed a sum of two or three basis members would allow $Q$ to be written with at most two rank-one matrices.

Let $M(h)=\sum h_i M_i$ on the old basis, with $j$ the released index. For every $w$ with $\operatorname{rank}(G+M(w))=3$ enumerate its 28 unordered minimal decompositions as in LIII.

* **One projected zero.** It is the only term that can restore the outside slices, so its column is $M(h)$ of rank one with $h_j=1$. Its first factor is $x_j+w_jv$. Use one of the triples for $w$ with first factor $v$ on each member. For $i\ne j$ put $x_i+w_iv+h_i(x_j+w_jv)$ on the retained column.
* **A repeated projection.** On the missing slice choose one member of the pair, together with the other two new terms. Swapping the chosen member gives a second minimal triple. Their difference lies in $A$ because that same pair must restore the released direction on an outside slice. Thus the triples for $w,w'$ agree on two columns and $h=w+w'$ satisfies $h_j=1$. Take $w_j=0$. On their distinct members use $x_j+v,x_j$ respectively and put $x_i+w_i v+h_i x_j$ on the retained columns. Both common members use $v$.

These recipes are necessary and sufficient. The [enumeration](fiftyfour/release.cpp) tests each actual nine-slice tensor, checks nonzero terms and sorts the unordered arrays. Of 5,329,044 labelled candidates, 3,148,236 recover the original pairs, 1,707,048 are other choices of the projected zero and 473,760 use a repeated projection. No chart has a duplicate. Across charts the first two parts together give **exactly the old 242,172 solutions**. The repeated-projection case gives 282,888 new solutions.

### A smaller search giving all the same prices

Treat every rank-one point of $A$ as an available binary matroid element. In the first seven representatives, in order, the nontrivial direct summands are two, three, one, two, two, one and two triangles, with one additional rank-three five-point summand in space 4. The last summand has eight bases. The other elements are forced. Enumerating all bases gives exactly $9,27,3,9,72,3,9$ lists. This also follows by comparing their counts with the independent old lists and using uniqueness of expansion on each basis.

When $h_j=1$, the projected-zero move just changes basis. The [basis graph](fiftyfour/basiswalk.py) has 447 undirected edges. Within each space distance equals the number of columns to replace. For each of the 1,716 named releases we can take the least retained price of its current list and the lists reached by swapping that particular column. This **reproduces all three minima in every chart**, despite ignoring the 282,888 new solutions. Those solutions can still tie a shared optimum in eleven charts. A price-preserving search can lose a genuine witness.

Relative to its own retained list, a release strictly improves the unshared score in 399 charts, the disjoint score in 328 and the shared score in 315. Maximum improvements are $8,2,2$. Every list reaches the minimum of its component with no increase. Requiring strict decrease fails for shared scores at lists 15, 64 and 96 in space 4. Their shortest weakly decreasing routes have lengths $2,3,3$.

## How sharing is priced

Compute the required binary forms separately on each leg, using two-input XORs from unit vectors, free reuse and free copies. The unshared score sums support size minus one per occurrence. A disjoint gate requires disjoint operands. Unrestricted XOR also allows cancellation. The [two searches](fiftyfour/_xorcost.hpp) use the number of distinct required non-unit forms as a lower bound. Each remaining gate must be an intermediate.

For disjoint gates, choose a required or previously selected form without a legal split among the current forms. Branch over partitions of its support and add the missing children. When all admit splits, increasing support size gives an execution. For general XOR, repeatedly compute every demanded form already available as a sum. This is safe because every such non-unit form must be computed anyway. If a form remains, branch on every new pairwise XOR, charging one intermediate. With only one intermediate left it must immediately enable some demand. Iterate over budgets. Across charts refine every lower bound still attaining a putative minimum until every tie has a matching construction. Noncompeting bounds need no exact unrestricted price.

To actually use the third-leg forms, transpose their circuit. For each occurrence add the product at the corresponding node, then send its accumulated value to both parents in reverse order. A forward circuit of $g$ sums has $2g+m$ incoming contributions in this reversal for $m$ products, with $g+8$ nonempty accumulation sites since eight output coordinates are active. This costs $g+m-8$. Reverse transposition gives the converse bound after pruning unused nodes. The same argument applies to the disjoint variant because a cancellation-free path has no duplicate contribution. [The independent circuit audit](fiftyfour/release.py) checks the linear maps and counts. All 15-product candidates are priced individually.

The 34-point winner survives and loses uniqueness. The four global score triples are
$$
 (34,27,27),\ (35,27,27),\ (36,28,27),\ (37,28,27).
$$
The first two project to list 3 and the last two to list 5. All are present without release. The last two require cancellation to tie. Over the 1,716 charts the best disjoint and unrestricted scores agree on 655, differ by one on 835 and differ by two on 226.

## Three extra dimensions force sixteen products

Let $W$ be the span of all columns of a solution. Then $\dim((W+A)/A)\ge3$ since the common projection kills $A$, has rank-three target and sends each column to a matrix of rank at most one. Suppose equality holds. Select three actual columns whose classes modulo $A$ are independent. Their images under $\pi$ must also be independent, since otherwise two rank-one images would span the target. In that basis the coefficients of $Q$ are all one. The sum of those columns is $G$ modulo $A$ and has matrix rank exactly three. So they occur among the LIII triples. Every rank-one point of $W+A$ is either in $A$ or congruent to just one of these columns, by the same replacement argument used for one release. This determines **every possible 16-dimensional ambient space**, even for solutions retaining none of the starting pairs.

The [enumerator](fiftyfour/_rankblocks.py) groups triples by their three classes modulo $A$. It independently enumerates the rank-one fibres by $511\cdot255$ nonzero factor pairs. All basis matrices vanish in the ninth output coordinate so this accounts for every point. It finds 4,557 ambient spaces across the seven choices of $A$.

In each space express the nine target slices on its 16 coordinates. Their rank is eight. Check the 255 nonzero functionals vanishing on them. In each kernel span all the rank-one points it contains. Across all **1,162,035 tests** at least one required slice is missing from this span. A proper subspace containing a solution would lie in one such hyperplane. This excludes every solution of length at most fifteen in these ambient spaces.

As an independent check [the full calculation](fiftyfour/flats.cpp) partitions the point supports into direct summands, enumerates independent selections on each and multiplies the choices. Every basis expansion has sixteen nonzero first factors. All 877,632 arrays are distinct, even across spaces. In a basis with $13-d$ columns from $A$, those points extend to an old basis, so $d$ is the distance to the nearest retained list in the space.

| Distance within the space | Arrays | Best unshared | Best disjoint | Best unrestricted |
|---:|---:|---:|---:|---:|
| 0 | 242,172 | 34 | 27 | 27 |
| 1 | 282,888 | 36 | 28 | 28 |
| 2 | 210,357 | 38 | 29 | 28 |
| 3 | 102,777 | 41 | 30 | 29 |
| 4 | 32,866 | 45 | 32 | 30 |
| 5 | 6,096 | 48 | 33 | 31 |
| 6 | 476 | 52 | 35 | 33 |

This is a classification at relative dimension three. The original 15-product witness has projected column dimension three under $\pi$ but dimensions $5,5,5,5,4,5,5$ modulo the seven actual spans. Replacing the latter quotients by the common projection loses the obstruction.

## The sharp release bound

Let $J$ be the released positions, $d=|J|$ and $\rho$ the rank of their original first factors. The span $W\cap A$ contains the $13-d$ retained columns and all the undeleted slices. Modulo those retained columns the undeleted slices have rank $\rho$ by independence of the full list and the vanishing of the old $v$ bit. A solution of length at most fifteen therefore satisfies
$$
 15\ge\dim W\ge 4+(13-d)+\rho .
$$
The first possible $d$ with $d-\rho\ge2$ is **five on every list**. The [independent test](../test_composition54_release.py) uses direct subset sums. At five, $\rho=3$ in all surviving cases. Hence $W$ has dimension fifteen and $W\cap A$ has dimension eleven. The eight specified columns and the undeleted slices span that intersection.

### Exhausting the five-release boundary

1. On a representative of each $A$ the undeleted slices have rank seven. Enumerate the $651=(63\cdot62)/6$ two-dimensional annihilators of these slices. This gives every candidate eleven-dimensional intersection. Keep those with at least eight independent rank-one points. Exactly 74 survive, each with point span of dimension **exactly eight**. Denote that span by $B$. Every basis of these points extends to one of the retained lists.
2. Modulo $B$ the target has four independent slices. Select three from the undeleted slices followed by $G$. Its seven new columns must be independent modulo $B$ because all fifteen columns are independent. Their coefficients on the selected slices therefore form seven nonzero four-bit labels, with repeats allowed. All other coefficients follow by linearity. Enumerate $\binom{21}7=116280$ multisets per space.
3. For each of the fifteen nonzero slice combinations $s$, its reading is the set of labels on which the binary dot product with $s$ is one. The size of that set is at least the minimum matrix rank in the target coset over all 256 elements of $B$. These simultaneous constraints leave 976 candidates. Every tight reading of size at most three forces a full minimal decomposition of one of its rank-minimizing representatives. Enumerate these decompositions with every ordering. Keep the **same quotient column** at each named position across all readings.
4. Empty column intersections eliminate 959 candidates. One more fails on simultaneous block assignments. Join the surviving relations. At most two positions are uncovered and, if two, their labels agree. Subtract the chosen entries in the four defining equations. The remaining right sides must be zero off the common label and agree on it. For the common residue check every representative in the coset. Whenever a completion is feasible its minimum rank equals the number of unassigned positions, verified in the search. Hence the same minimal decompositions exhaust the completions. This rejects fourteen more candidates.
5. For each selected single column enumerate all rank-one representatives in its coset. For the repeated missing label choose both summands together. Solve the eight remaining coefficients separately on every actual tensor slice in every eligible basis of $B$. Recheck all masks, eliminate permutations, and count the closest lists directly.

The [exact solver](fiftyfour/_releasefive.py) leaves just two codes. The first is $(3,4,6,8,12,14,15)$ in space 0 and gives 12 arrays. The second is $(4,6,8,12,14,15,15)$ in space 4 and gives 36. Labels refer to the deterministic slice basis for each space. Lists `0,2,87,119` admit the first family and `62,63,67,78,79,83,94,95,99,126,127,131` the second. These account for **480** list and repair pairs. Closest-list membership must be checked on the actual columns. The projections alone do not supply it.

## From existence to a physical exchange

Start with the XLIV witness and the 48 new arrays. Allow the [ordinary binary two-term exchange](twentyeight/double.py) on any shared leg, preserving length. Even adding every one-column basis pivot on any pair of legs does not join the three components.

| Component | Lists | Nearest repairs inside | Exchange edges | Additional three-column pivots |
|---|---:|---:|---:|---:|
| Original | 72 | 0 | 252 | 54 |
| First family | 72 | 12 | 252 | 54 |
| Second family | 144 | 36 | 531 | 162 |

The [closure test](fiftyfour/_pivots.py) checks full column rank and every rank-one point in every current pair span. A pivot expressing the new column as the XOR of $k$ old columns changes the other $k-1$ first factors by the displaced coefficient. All possibilities have $k\le3$.

**A route with two extra products.** Choose a pair of legs for the bridge and fix the span of the two endpoint column sets. Across components the minimum such dimension is 17. There are 66 minimum cases over axes and distinct endpoint spans. Within this space allow a split of a column $a=b+c$ into rank-one columns using the same coefficient, its inverse merge, or an exchange replacing $a$ by $b$ and updating the coefficient at an already present $c$. These are actual two-term operations sharing a factor. Permit choice of endpoints within the original components. The [three physical routes](fiftyfour/pivotpaths.py) each take nine moves and reach peak 17. The bounded shortest searches for these routes use distinct occupied columns and an empty position in each triangle. All intermediate tensors are re-expanded.

**Why 16 fails in every minimum case.** Every step in this fixed-space model has its old and new columns together in a space of dimension at most the larger product count. If the peak were 16, they would fit in a hyperplane of the common 17-space. Consider every hyperplane containing the target slices. Retain all its rank-one points and connect two hyperplanes if their common rank-one points span every required slice. Consecutive steps share a physical list, so they give a walk in this relaxed graph. For every choice of endpoints, the three starting hyperplanes are disconnected from all three final ones. The [archived cuts](../artifacts/campaign54/pivotpaths.json) include both sides of each search.

Some common spaces even lose connectivity algebraically. In any fixed frame every triangle move changes each bit of the coefficient vector by a sum of triangle relations. The archive compares the corresponding residues on representative endpoints. They differ in 22 cases. Agreement in the other 44 still leaves the hyperplane cuts to pass. The 17 bound is sharp **for the specified minimum common spaces and moves**. The two extra products give a general upper bound between these components with the stated exchanges and splits. Whether one temporary product suffices by changing axes or leaving these spaces remains open.

## Evidence keys

In [the single-release archive](../artifacts/campaign54/release.json) the first 1,716 case rows use $13i+j$ and the remaining 132 price the retained lists. After the row number come three source counts (retained, other projected zero, repeated projection), three minima (unshared, disjoint, unrestricted), three witness identifiers, the seven nonempty optimum-membership mask counts in binary order and the three source counts among unrestricted ties. The supports table uses an identifier, three form identifiers and packed $x+512y+512^2z$ terms. A program row gives its identifier, number of demanded non-unit forms, disjoint extra count, unrestricted extra bound, exactness flag, demands, disjoint order and, when exact, unrestricted order. All displayed winners have exact prices for their own objective. The 15-product archive gives explicit operands and every released list separately.
