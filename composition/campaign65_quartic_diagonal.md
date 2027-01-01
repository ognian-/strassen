# Why eight arbitrary irreducible diagonal quadrics still fail

[Prior support theorem](campaign64_quartic_diagonal.md) · [Prediction](campaign65_quartic_forecast.md) · [Finite proof](sixtyfive/quartic.py) · [Ledger](../artifacts/campaign65/quartic.json)

Use the fixed smooth Fermat quartic sixfold and the same universal rational detector. All complex coefficients are allowed. A single purchase is one **irreducible diagonal quadric** and carries its entire supported primitive Hodge space. Eight cannot span the required 1107 dimensions. The lower proof must exclude zeros and nongeneric coefficients too. A small reduction to binary equations on signs will do this with no discretization of those coefficients.

## What one purchase contributes

Write $Q=\sum_{i\in A}a_i x_i^2$ with $A$ the active set, $t=|A|\ge3$, $b_i=a_i^2$, $B=\sum b_i$. Group the $b_i$ by equality up to sign. Write the exponents of a residue monomial as one plus a word from $\{-1,0,1\}^8$ of sum zero. In a sector $T$ of nonzero letters with $|T|=2s$, the dimension needed is $\binom{2s}s$. By the [matching rule](campaign64_quartic_diagonal.md#a-matching-rule) the contribution vanishes unless every group meets $T$ evenly and
$$
                         B+\sum_{i\in A\setminus T} b_i=0.
$$
Otherwise it is
$$
            \binom{|T\setminus A|}{|T\setminus A|/2}
                  \prod_G \mathrm{Cat}_{|G\cap T|/2}.
$$
It is legitimate to sum contributions as upper bounds for the union by the [weight argument](campaign62_quartic.md#price-of-a-common-detector).

A **full** row has all sites active and $b_i=\pm1$ after scaling with four signs of each kind. It contributes $\mathrm{Cat}_s$ exactly when the cut $C$ of its four negative signs balances $T$. At $s=3$ this is five for each omitted pair $D=T^c$ separated by the cut, eighty in all. At $s=2$ this is two for each balanced four-set. In contrast every other row, called sparse below, contributes at most 48 on the entire six-letter layer.

## Capacity of a sparse row on the 28 omitted pairs

Use the following upper profiles for its entries $c_D$ on that layer. Unlisted pairs contribute zero.

* A. At most six each on at most five pairs, or at most five each on at most seven pairs. In the latter case the pairs with capacity five lie on a star.
* B. A set of four active sites with a chosen two-two split. Capacity six on its four crossing pairs, four on the six pairs in the exterior.
* C. At most four each on at most ten pairs, with one of these entries allowed to reach five. Alternatively at most two on all pairs with at most one exception of five.

For the last alternative in C the total is separately bounded by 35 from [LXIV](campaign64_quartic_diagonal.md#seven-would-force-a-hadamard-matrix). In fact even after merging the active groups into just two, the four bounds at $t=8$ are 35, 35, 30 and 24. The listed bounds with one exception of five are deliberately loose. In A with at most five pairs the proof below also needs the fact that their endpoints do not exhaust all eight sites, or the capacity-five pairs lie in a star.

To verify the profiles, the active part of the omissions must leave every group even and have sum $-B$.

* For $t=3,5,7$ exactly one omitted site $j$ is active. Its group is the only odd one. If all active sites are in one group, $b_j=-B$ limits the candidates to $(t-1)/2$ sites. The capacities per admissible pair at the three sizes are $6,4,5$. With more groups the single odd one has size at most $t-2$, and the capacities are at most $6,4,2$ unless at size seven the single odd site is removed leaving a group of six. In that case the one admissible pair has capacity five. Thus for size three the possible pairs form a star with at most five edges. At five there are at most nine pairs and at seven there is only one possible exterior site.
* For $t=4$ and $B=0$ only opposite active values can be omitted together. The active pairs fit in a two-two split, since their graph consists of disjoint complete bipartite components on opposite values. If an edge occurs the complementary two sites are also opposite. Two exterior omissions contribute at most four. If $B\ne0$ only active edges of fixed sum are possible, at most four. Indeed the graph on equal values is a union of disjoint complete bipartite graphs and at most one clique, with a four-clique excluded by $4b=-2b$.
* For $t=6$ active edges have capacity at most four. The fixed-sum graph on six sites gives at most nine of them. A six-clique is impossible. A five-clique would force five identical $b$ and one $-7b$, in which case every edge of the clique leaves odd groups. The single outside pair contributes at most five.
* For $t=8$ and just one group the nonfull choice has at most three contributing pairs, all within the minority triple, by the equality on $B$. For several groups the capacity is at most two unless the retained six lie in one group. If the largest group has size six there is at most one exceptional pair. At size seven the unique other site must be omitted, giving a star. This last case can actually touch all eight vertices.

## At most two sparse rows and then at most one

Three sparse rows would give at most $5\cdot80+3\cdot48<560$ on the six-letter layer. Suppose two are present with capacities $c,d$. The six full rows give 96 pair separations. Hence
$$
          \sum_D \left\lfloor(c_D+d_D)/5\right\rfloor\ge 112-96=16 .
$$
Two A rows contribute at most 70 in total weight, already too small. With one A and one B the floor sum is at most $4+2\cdot5$ for the five-pair case, or $4+7$ for the star. With A and C the same bounds work since the second row has at most one entry reaching five. With B and C the four high pairs give at most eight, the six lower pairs at most six and at most one further pair reaches five. For two C rows, if one is supported on ten pairs there are at most ten unit contributions there plus one doubling and at most one elsewhere. If both have capacities at most two apart from their exceptions only the exceptions can contribute.

This leaves two B rows. The floor sum is at most eight plus the two counts of a high edge of one in the exterior of the other, plus the count of common exterior edges. For $r$ sites common to the active sets this is at most
$$
                        8+2\lfloor(4-r)^2/4\rfloor+\binom r2 .
$$
Only $r=0$ can reach sixteen. Equality forces full-cut distance two on every high edge and four everywhere else. In each active set name the two sides of the split $+,+,-,-$. Regard the four columns of six full signs as real vectors. Their Gram matrix has diagonal six, entry two across the split and minus two within a side. The contrast $(1,1,-1,-1)$ therefore has norm zero in this matrix. In every full row either all four signs coincide or each side is split. The distance four on a same-side pair gives four split rows and two constant rows. Since the full cuts are balanced the same rows are split or constant in both active sets.

Now take one site $x$ of the first set and three sites of the second, excluding $y$. Both sparse rows are silent by parity. Neither constant row balances this four-set. A split row balances it exactly when the signs at $x,y$ agree. There are only two such rows since their distance is four. This supplies at most four of six dimensions, a contradiction.

## One sparse row forces precisely the old Hadamard design

Each pair distance among seven full rows is at least three. A distance of three requires sparse capacity at least five. Each vertex has incident distance sum $7\cdot4=28$. If some vertex sees no capacity five or higher, all its distances are four. Then every column has the same parity of signs and all distances are even, hence four. By the profile proof the only remaining possibility is a star of capacity at least five through all vertices. If the columns have different parities, the two nonempty parity classes both have even size by the incident sum. Every vertex therefore sees an odd distance. Since its distances average four, it must see distance three. Each peripheral vertex can have distance three only to the center. This leaves the center alone in its parity class, impossible.

Thus all distances are four and we can use the [seven Hadamard rows](campaign64_quartic_diagonal.md#seven-would-force-a-hadamard-matrix), the distinct nonzero affine cuts on $\mathbf F_2^3$ up to complements. If a nonempty proper group $G$ is available the sparse row vanishes on all $T$ with $|T\cap G|$ odd. Keep only those tests. Up to taking complements and affine coordinate changes there are just five possibilities for $G$ represented by masks $1,3,7,15,23$ in binary site order. Indeed triples are affinely independent and four-sets are planes or affine bases. If all eight active sites form one group, the sole case with any assistance is a minority triple. Normalize that triple to mask seven. Ignore every $T$ satisfying $2|T\cap G|=|T|-4$ there. We next refute the remaining tests in all six cases.

## The sign obstruction on full rows

For each full cut $C_i$, write $a_{ij}=(-1)^{h_{ij}}i_{\mathbf C}^{C_i(j)}$, using $i_{\mathbf C}^2=-1$ and arbitrary sign bits. Fix a tested sector $T$ and let the donors be its balanced rows. Each donor has matching products of the form $\prod (a_{ij}x_j^2-a_{ik}x_k^2)$ with the appropriate outside monomial. It takes at least $s+1$ donors to span the sector. Two tests use actual signs.

1. For a half-set $S\subset T$ project to the pair of complementary words choosing the positive letters at $S$ or $T\setminus S$. Every matching row in a donor is either zero on both words or has the same ratio of their readings. Up to a common factor the sign of that ratio is
$$
                   (-1)^{h_i\cdot T+C_i\cdot S}.
$$
Indeed swapping all edge choices reverses $s$ signs, and the product of the $i_{\mathbf C}$ factors has exponent $2|C_i\cap S|-s$. The ratios cannot agree across all donors. Each half-set thus forbids a binary pattern of $(h_i+h_a)\cdot T$ relative to the first donor $a$.
2. In a tight sector of precisely $s+1$ donors, any nonzero overlap between two loses dimension. For donors $i,j$ write $V=T\cap(C_i\mathbin\triangle C_j)$ and $R=T\setminus V$. Their coefficient ratios are signs on $R$ and signed imaginary units on $V$. Both groups have even size. The counts of both possible values in each group are even precisely when
$$
      (h_i+h_j)\cdot R=0,\qquad
      (h_i+h_j)\cdot V=|V|/2\pmod2 .
$$
Here the two directions of cut difference each have size $|V|/2$. When both equations hold, pairing equal ratios gives a common matching product, even if the pairing crosses, by the [matching construction](campaign64_quartic_diagonal.md#physical-attainment). Forbid the simultaneous equalities.

The finite check uses affine equations over $\mathbf F_2$ only. For each tight sector take all affine equations constant on the surviving relative patterns of test 1. Add them by Gaussian elimination. When every expression except one in a forbidden system has already been forced equal, force the last to differ. Stop at a contradiction. The integer in the ledger is the stage of rejection, with one denoting initial elimination and two the first pass through the remaining clauses. The five parity masks above give stages $1,2,1,2,2$ and the minority triple gives stage one. Thus one sparse row cannot help.

For **eight full rows** normalize the first two cuts. A repeat permits masks $15,15$. Otherwise some two cut vectors are nonorthogonal since all eight lie in dimension seven perpendicular to the constant. Up to complementation and relabeling these have masks $15,23$. Use representatives with bit seven zero, sort the remaining masks and allow repetitions. Every pair needs four separations and every four-set needs three balanced rows. Complementary four-sets have identical requirements. The [enumeration](sixtyfive/quartic.py) keeps bit sets of requirements already met once through four times, starting the four-sets with one credit. If a requirement needs every remaining row, the next mask must help it. This leaves **24** anchored lists, all contradicted in the first propagation pass. There is no branch of the sign search left open. This finishes the eight-row exclusion.
## Eleven succeed, and seventeen tolerate an arbitrary loss

Use masks $(C,h)$ in site order with site zero the low bit. Each pair specifies an irreducible equation
$$
             \sum_{j=0}^7 (-1)^{h(j)} i_{\mathbf C}^{C(j)}x_j^2=0.
$$
The following eleven purchases suffice.
~~~
92,127  15,56  114,75  105,56  39,40  83,80
58,87   53,122 102,47  75,47   27,118
~~~
The following six additional purchases on the **same fixed site labels** make the panel tolerate arbitrary loss of one installed equation.
~~~
85,38   78,58   60,75   77,61   43,6   39,103
~~~
The [checker](sixtyfive/quartic.py) uses the [matching rows](sixtyfour/quartic_quadric.py) in each of the 128 even sectors. Reduction at $i_{\mathbf C}=4\bmod17$ gives full row-span dimension $\binom{2s}s$ for every sector of the eleven. Thus each nonzero maximal minor certifies the original characteristic-zero rank. After deleting each original purchase the modular gaps are $15,19,17,21,19,20,20,13,16,12,9$ respectively. Testing the extra rows on each deficient sector restores full rank every time. A loss among the six extra equations retains the first eleven. Thus the loss guarantee is physical with the same coefficients chosen before damage. This gives bounds **9–11** with no damage and **10–17** with one loss, charged in equations rather than total degree. No optimality claim is made for either displayed upper bound.

For discovery, local changes of one equation first reduced the old twelve to eleven. On ten a near solution has **exact deficiency two**. It is the second panel of the [ledger](../artifacts/campaign65/quartic.json). Only $T=\{0,1,3,4\}$ and $T=\{0,1,2,3,4,6\}$ fail, by one each. In addition to modular lower bounds the checker eliminates with Gaussian integer coefficients in those two sectors, cross-multiplying pivots and dividing out common integer factors. The exact ranks are five and nineteen. The stated eleven were then used as the core of the loss test. A greedy repair ranking the equations by the sum of recovered dimensions eventually left four individual one-dimensional omissions at three site sets. Mask $(39,103)$ handles all four at once. The exploratory searches were intentionally time limited. Neither a deficient ten nor the incomplete attempt to extend the sign argument to nine supplies another lower bound.
