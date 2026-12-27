# Campaign LIV · Which direction records can use the expensive label?

[Scope, transfer 8](campaign54_plan.md) · [Predictions](fiftyfour/prospective.md) · [When a carry changes a whole class](campaign54_wirecarry.md) · [Tests](../test_composition54_carry.py)

**The least maximizing cuts price every individual entry of the physical direction map.** They also decide feasibility for arbitrary capacities. The first joint failure already occurs on a $2\times3$ rectangle. At a second allowance level some optimal supports even escape the ordinary independent-set model.

Keep [XV's recorded Theory 150 task](campaign15_math.md#g-unequal-direction-records). There are $n$ copies with arbitrary coordinate partitions, a single scalar $7^b$, one wire of $s$ states between $X,Y$, untouched external records, and separate local maps over $\mathbb Z_{(7)}$. Site $X$ knows the block word. Site $Y$ sends $[e,i]$ to $y_{i,e}[e]$ on direction word $e$ and wire label $i$. Charge **each nonzero** $y_{i,e}$ at its label's price. Loads count such entries, including any repeated use of the same word. Costs of evaluating the maps themselves are outside this model.

## Least cuts

Let $E$ be all direction words. On a given block word use the evaluation matroid over $\mathbb F_7$ from [XVII](campaign17_math.md#g-direction-records). In each coordinate take constants at cost zero, degree through six at one, all functions at two. Tensor the rows of total cost at most $b$ and take their column rank. Use the direct sum across block words, with rank function $r$. Set
$$
 D_k=\max_{A\subseteq E}(|A|-k r(A)),\qquad
 J_k=\bigcap_{A\ \mathrm{maximizing}} A .
$$
Thus $D_0=|E|$ and $J_0=E$. The maximum includes the empty set. Rank submodularity makes intersections and unions of maximizers maximizing. In particular $J_k$ is the **least** maximizer. For $k<l$ and $A=J_k,B=J_l$, passing to $A\cup B,A\cap B$ cannot decrease the sum of the two objectives. Indeed $r(A\cup B)-r(A)\le r(B)-r(A\cap B)$, and the latter is nonnegative. Hence $J_l\subseteq J_k$. The $D_k$ are decreasing in the weak sense and convex, as maxima of affine functions.

XVII used the greatest maximizer. The least one has the same useful form.

* In the [XVI fibre averaging proof](campaign16_math.md#from-arbitrary-subsets-to-layers) each replacement of the fibres of the cyclic letters by one of them must still maximize, since the average cardinality is unchanged and the average rank cannot increase. Each replacement **contains** the least maximizer. Thus all its cyclic fibres agree. Symmetry handles coloops and independent blocks.
* [Specializing a coloop toward a cyclic letter](campaign17_math.md#a-coloop-can-be-moved-into-the-cyclic-part) preserves size and cannot raise rank. Containment and equal size force equality. The sets of occupied coloop positions therefore form a downward ideal.
* On every such ideal the rank equals the number of zero-level Smith exponents through $b$ by the triangular evaluations in XVII. This equality is needed only on the cuts used for necessity. For a general subset the two counts can differ.

In a coordinate with cyclic size $c$, cyclic rank $r_0$ and $\ell$ coloops use $1+(r_0-1)z+(c-r_0)z^2$ in a cyclic position and $\ell z$ in a coloop position. Use the whole block as cyclic when independent. For a layer multiply these polynomials and take value at one minus $k$ times the sum through degree $b$. Add the weights on an ideal. Group identical profiles with the binomial multiplicities. In the [maximum closure network](seventeen/wires.py) the residual vertices reachable from the source give the smallest optimal source side, since no minimum cut allows a residual edge out. This recovers $J_k$ including ties. Sum the deficits and take unions of the least sets across blocks.

## Any loads and one required entry

For nonnegative integer caps $c_1,\ldots,c_s$, **a physical decoder exists** exactly when every set $K$ of labels, $k=|K|$, satisfies
$$
                 \sum_{j\notin K}c_j\ \ge\ D_k . \tag{1}
$$
With a required nonzero $y_{i,e}$ the exact test is
$$
 \sum_{j\notin K}c_j\ \ge\
 D_k+\mathbf1_{i\notin K,\ e\notin J_k}. \tag{2}
$$
Only the largest $k$ caps need testing for (1). For (2) also test the largest $k$ omitting $i$ where possible.

For necessity turn off all records outside $J_k$ and contract the zero level. Modulo $7^{b+1}$ the target image needs $|J_k|$ generators. Each label in $K$ contributes at most $r(J_k)$ by the preceding Smith count and [XV's common factor](campaign15_math.md#reduction-to-a-single-group). Multiplying individual columns or taking a subgroup cannot increase this generator bound over a finite chain ring. The other labels together contribute at most the number of their nonzero entries on these words. A required entry outside the cut can waste one of those places. This proves both inequalities for arbitrary permitted maps.

For sufficiency assign each word to exactly one label, independently in the evaluation matroid on each label. Such colourings decode integrally by [XIV](campaign14_math.md#when-the-original-direction-must-survive). Recall the elementary partition test for matroids of ranks $r_j$ on the same set. A disjoint assignment exists iff $|A|\le\sum_j r_j(A)$ for every $A$. For a proof, split first at any proper nonempty tight set. Use restriction there and contraction by that set on its complement, where the inequalities follow by subtraction. Each restricted colour class must be a basis on the tight set, so the two assignments combine. If all proper nonempty inequalities have slack, assign one element to a colour where it is a nonloop, contract it in that colour and delete it elsewhere. Each remaining nonempty inequality loses at most one. This proves sufficiency by induction, including a one-element ground set.

Truncate colour $j$ to rank $\min(c_j,r(A))$. Expanding the sum of minima gives (1) by choosing rank in $K$ and capacity elsewhere. For (2), $c_i\ge1$ follows by taking all labels except $i$ in $K$, since $D_k=0$ implies $J_k=\varnothing$. Place $e$ in colour $i$ and contract it there. The required tests on $A\subseteq E\setminus\{e\}$ become
$$
 |A|+1\le \min(c_i,r(A+e))+\sum_{j\ne i}\min(c_j,r(A)).
$$
If rank is used in colour $i$, either it increases by one and (1) suffices on $A$, or (1) suffices on $A+e$. If capacity is used there, the ordinary inequality on $A$ has integer slack unless $A$ maximizes at $k$. In that case $J_k\subseteq A$ misses $e$ and (2) supplies the extra unit.

## Prices and marginal changes

Suppose $D_s=0$ and $0<\lambda_1<\cdots<\lambda_s$. The first such $s$ gives the minimum dimension. Every minimum-price decoder uses exactly one entry per word, and the same loads
$$
 a_i=D_{i-1}-D_i,\qquad
 C=\lambda_1|E|+\sum_{i<s}(\lambda_{i+1}-\lambda_i)D_i .
$$
Indeed, the caps $a_i$ decrease weakly by convexity and pass (1) at equality on each prefix. Summing the suffix bounds with the positive price increments gives the cost lower bound and forces equality throughout.

Put $p(e)=\min\{j:e\notin J_j\}$. The exact surcharge to require entry $(e,i)$ is
$$
                     \boxed{(\lambda_i-\lambda_{p(e)})_+}.
$$
Thus the possible labels at minimum price are precisely $1,\ldots,p(e)$. Only $p(e)=1$ forces an individual entry.

For the proof write $p=p(e)$. If $p<s$, then $a_p>a_{p+1}$. Otherwise the affine line of $J_p$ also maximizes at $p-1$ by equality of the adjacent slopes. This contradicts $e\in J_{p-1}$. For $i\le p$ the ordinary caps pass (2), since a size-$k$ set with $k\ge p$ omitting $i$ loses at least one unit against the prefix. For $i>p$ the prefix tests force one extra unit on each suffix after $k=p,\ldots,i-1$, giving the stated surcharge. Change the caps by $-1$ at $p$ and $+1$ at $i$. For $i\notin K$ the outside sum gains one if $p\in K$. If $p\notin K$ and $k\ge p$, it already had slack. For $i\in K$ the only possible loss occurs if $p\notin K$, when swapping $i$ for $p$ in $K$ proves the original slack was at least one. This verifies (2) and attains the surcharge.

## Checks and the first joint obstruction

[All block words](fiftyfour/wireprices.py) · [Figures](../artifacts/campaign54/wireprices.json) · [Independent assignments](fiftyfour/wireedges.py) · [Obligations](../artifacts/campaign54/wireedges.json)

For [XXII's fourteen partitions](campaign22_math.md#a-shorter-obstruction), $b=14$, the first block word has deficits
$$
(804252413809152000,\ 402126141941691750,\ 22909656060,\ 0).
$$
The second least cut consists of masks $0,1,2,4$. Across **61,440** block words, grouped in 3,456 types, only this one needs three labels. The remaining 61,439 need two. Exactly **779,567,879,889,469,440** words can individually use the third label at no penalty. Just **22,909,656,060** must use it in any one optimum, with no individual third entry compulsory. The disagreement in size is a consequence of the marginal theorem. With prices $1,2,3$ the full bill is 8,798,399,518,056,707,864,316. The run independently lists every ideal for each compressed profile to check the least cuts.

At $b=1$ the Smith equality holds on **every** subset. After the constant pivot only the cost-one differences modulo seven can supply further factors through one. For permitted lists $P_j$ of words at a label, necessity becomes $|A|\le\sum_j r(A\cap P_j)$, also sufficient by the partition test with other words loops. Given a colouring, extra allowed entries can be made nonzero by adding multiples of $7^{b+1}$ and using XV's modular lift. Hence every physically realizable exact support at one contains a valid colouring. At two this statement [fails](campaign54_wirecarry.md).

The separate search enumerated 26,973 two-label list systems, 35,259,360 colourings across six panels (36,754 optimal) and all 8,602 cap vectors including unsorted capacities. Of these 5,115 are feasible. All 386,382 single-entry and capacity combinations agree, even when allowing duplicates. A mixed three-block case tests aggregation.

On two symbols in the first position and three in the second, the six words at allowance one have rank four and optimal loads $(4,2)$. Force both words over one fixed second symbol onto label two. Each alone is free. The other four form a rectangle of rank three, so at least a third entry on label two is needed. This costs exactly $\lambda_2-\lambda_1$ more. For second symbol zero, take $00,10,12$ there and $01,02,11$ on the first label, where each set is a forest in the bipartite graph. The three pairs of this form are the only costly pairs among fifteen. This shows why auditing one entry at a time misses restrictions on simultaneous requests.
