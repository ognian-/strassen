# LIX · Joint commitments on the triangle

[Forecast](fiftynine/covers.md) · [Enumeration](fiftynine/_triangle.py) · [Early minima](fiftynine/triangles.py) · [Late minima](fiftynine/triangle_reverse.py) · [First extra](fiftynine/planes.py) · [Request replay](../test_composition59_triangles.py) · [Three-copy interior](campaign59_interior.md)

The five-parent forecast failed. It costs **13** leaves. There are also three-copy histories that beat every product of the old one- and two-copy optima. A single extra leaf at the other end of the tradeoff permits exponentially many parents to disappear.

## Experiment

Keep the [six sites, rank and requests](campaign58_reverse.md#a-saving-from-joint-refinement). A parent has purchased two sites. A leaf has purchased three, including them. The sender knows the entire request tuple before naming the parent. Products operate independently. Require optimality for every request at both dates. Counting histories, a leaf with two different parents costs twice. It suffices to cover all tuples of the nine lines
\[
               cd,be,af,\quad ce,cf,ef,\quad abc,ade,bdf .
\]
An installed set serves a line when at least two of that line's sites are still free. These lines are compulsory. For sufficiency a smaller flat can be extended to a compulsory pair containing its site, and the whole-plane client can use the noncollinear free triple of any leaf serving a requested spoke. The inverse argument of [LVII](campaign57_flatmenus.md) gives individual optimality. The independent replay also checks the actual $64^n$ requests at $n=2,3$ on each saved controller. The first six lines alone would suffice for neither verification.

## The full two-copy frontier

| Parents available | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---:|---:|---:|---:|---:|---:|
| Minimum leaves | 15 | **13** | 12 | 11 | 10 | 9 |

The [forward records](../artifacts/campaign59/triangles.json) include every representative's list of private prices. The [reverse records](../artifacts/campaign59/triangle_reverse.json) contain the witnesses at ten and eleven. The six-parent upper bound is the product of $(2,4)$ and $(3,3)$. The nine-leaf endpoint is the [earlier exact theorem](campaign58_reverse.md#a-sharper-geometric-argument). More parents cannot improve it.

Here is the new five-parent installation in purchased coordinates.

| Parent | Leaves under that parent |
|---|---|
| ab, ab | abd abd · abe abe · abf abf |
| ab, cd | abf acd · abf cde |
| bd, cd | bde bcd · bde cdf |
| cd, ab | acd abf · cde abe · cde abf · cdf abe |
| ac, cd | acd acd · acd cde |

**Early search.** The one-board minimum is two. Fix one line at a coordinate. The parents serving it must still cover every request in the remaining coordinates. Thus at two boards each coordinate multiset covers each line at least twice. For four and five parents this leaves 4 and 90 multiset representatives under permutation of the three spokes with their endpoints. Sort the first column and independently normalize the labels of each subsequent column, first by the sorted multiset and then under its stabilizer. Within ties of earlier columns require sorted entries. One may take a lexicographic minimum under row permutations, stabilizers and column permutations in this order after fixing the ordered multiset types. It has all these properties. Intersect the sets of row positions for each tuple of requests, requiring a nonempty result. Remove repeated parents since the smaller sizes are already handled. Canonicalizing under both board order and independent label permutations leaves **2 and 316** orbits.

For each parent isolate all requests that **only** it can serve. Use that parent's actual refinements, intersect with the private requirements and discard subsets. Recurse on the first remaining requirement, branching on every covering leaf. Adding the resulting local minima gives 15 in both four-parent classes. At five parents the counts of classes with sums $11,12,13,14,15,16$ are respectively $26,32,124,94,30,10$. Only the first 58 classes require a global test. For each, the code merges identical options, removes dominated leaf masks and implied constraints and asks for a cover by at most 12. All 58 are infeasible by CaDiCaL with sequential counters. The separate search at 13 produced the displayed witness. The infeasibility evidence is a reproducible finite solver result without proof logs.

**Reverse search.** At ten or eleven leaves a projected multiset must cover each line at least three times. Generate these by choosing a deficient line, adding one of its possible triples and forbidding all earlier choices for that same branch. Allow the chosen letter to repeat. If all minima are met fill remaining slots without violating the exclusions. Prune when outstanding demands cost more than three per remaining slot, or more than one spoke per slot. There are 332 and 9,333 projected multisets respectively.

Call a triple regular if it belongs to a minimum three-cover. The only such partitions, listed by their purchased triples, are
\[
               (acd,bde,abf),\qquad (bcd,abe,adf).
\]
Each regular triple serves one spoke, one side and one long line. Orient the board with fewer irregular letters first and use a canonical representative of its projection. Wherever the first projection covers a line exactly three times, those three positions in the second must be regular. Reject if the unforced positions cannot accommodate the required irregular count. There are 16 and 294 cases left. Assign the second projection one position at a time. At each step every first line has its remaining second requirements and unused positions. Try only letters for which each such residual is separately coverable within the positions left. This is a necessary test, followed by full joint recursion. Break ties inside identical first letters by sorting the second letters. Equal paired leaves and redundant total covers can be dropped, using the result at the preceding size. At every remaining completion compute the minimum number of parents by exact covering of the chosen leaves themselves with compatible two-purchase pairs. This found 422 and 60,078 minimal covers in the oriented searches, with repetitions up to symmetry. Neither search found a solution below 8 and 7 parents respectively. This supplies the remaining converse bounds in the table.

## Three copies at their least early size

The first price is **$(8,55)$**. For the lower bound on early size fix one coordinate. Each line requires at least four parents there because the other two boards already require four. With weights two on spokes and one on sides a parent pays for at most five of the nine units. Thus at least $\lceil36/5\rceil=8$ are needed. At eight parents the fourfold test leaves 26 single-coordinate multisets and 163,310 ordered columns after their label normalizations. Require two positions in every intersection for the first two axes. Then filter the third columns by each of those intersections. The 55 surviving ordered tests after tie breaking give 34 orbits. This count includes the two arrangements with no single constant choice of a complementary pair of parents on any axis.

Every parent has 27 private requests. In each orbit the eight private prices are a permutation of $5,6,6,6,8,8,8,8$. Thus all cost at least 55. For example among the three exclusive letters of parent $ab$ each useful refinement serves at most two. Covering their ternary cube by two-by-two-by-two boxes costs five. Four fail by fixing a letter in one axis and requiring at least three boxes on the other two, so $2\cdot4<3\cdot3$. The [installed 55](../artifacts/campaign59/triangles.json) meets the private prices and also serves **all** shared requests. The search used separate cardinality constraints per parent. A bare global cap misses the reason this construction works.

## What a single extra leaf buys

Let $E(n)$ be the minimum early count with at most $3^n+1$ final histories. For even $n\ge2$,
\[
                 \boxed{E(n)=3^n+1-2^{n/2}} .
\]
For $n=3,5$ the prices are **25 and 239**. For odd $n=2k+1\ge7$ the following bounds leave a gap,
\[
  2^k+1\ \le\ 3^n+1-E(n)\ \le\ \lfloor 4\cdot2^k/3\rfloor .
\]
For instance at seven the saving against the leaf count is nine or ten. Compare the [exact terminal budget](campaign58_reverse.md#a-sharper-geometric-argument), which admits no savings at all.

### Construction with two variable sets of axes

The two regular partitions make the nine requests a three-by-three array. Each row intersects each column in one request. Two regular purchased triples can use a common parent exactly when they coincide or they cross at a spoke or a side. For a fixed row $e$ exactly two of the three columns are therefore compatible.

Begin with all products of rows. In the first half of the axes vary the rows, fixing all remaining entries at $e$. In the second half do the converse. Replace the first family by all columns on its varying axes, keeping the fixed entries. Replace the second the same way. The deleted families shared one leaf, so this adds one. The new families have respectively $2^{\lfloor n/2\rfloor}$ and $2^{\lceil n/2\rceil}$ words with only compatible crossings. Pair them injectively across the two families. In each coordinate take a two-set in the intersection of the purchases. This is a legitimate early choice for both continuations. Keep singletons elsewhere.

For odd $n=2k+1$ one more pair is possible. Use two groups of $k$ axes, and at their intersection use a four-cover on the remaining axis
\[
                 acd,\ adf,\ abe,\ bce .
\]
The first two share $ad$. The last two share $be$. A first attempt to bound the savings assumed every edge touched the first pair. This omitted the disjoint second edge, which is essential. Away from the common origin of the groups use the row partition on the extra axis when the first group differs from the origin, the column partition otherwise. For $acd$ along the first group, replace all varying rows by columns as above. For $adf$ use the second group. These $2^k$ compatible pairings coexist with the extra $abe,bce$ pair right at the origin. See [the full three-copy list and larger bills](../artifacts/campaign59/planes.json).

### Why the savings cannot grow freely

Here are details of the converse. We may assume an irredundant cover by exactly $3^n+1$ leaves. Otherwise the previous exact theorem suffices. Call the difference of this number and the number of parents the **saving**. Join the leaves within each parent by a tree. Every edge joins leaves sharing at least one request in each coordinate, since two purchased triples containing the same two-set leave at least two common free sites. The edges count the saving.

For a fixed coordinate $i$ and request $x$, let $d_i(x)$ be the number of leaves serving $x$ minus $3^{n-1}$. These integers are nonnegative by slicing. Each projected triple serves three requests or just one. Thus $\sum_x d_i(x)\le3$. An exact slice with $d_i(x)=0$ allows no shared parent after projection and only regular letters on its remaining coordinates. This follows from the [tight-cover proof](campaign58_reverse.md#a-sharper-geometric-argument). Hence each tree edge in this coordinate overlaps only on positive excess. If any letter serves only one request, that axis has total excess one. All edges must survive on the same unique exceptional slice. There the saving cannot exceed the bound for $n-1$, since the surviving edges form a forest within projected parents. At $n=1$ the maximum saving is two. This handles deficient letters by induction.

Assume now all letters serve three requests, so all sums of excess are three. On an axis using only regular letters the excess vector is exactly the indicator of one row or column $E_i$. Indeed if the row and column counts are $r_a,c_b$ then $r_a+c_b\ge3^{n-1}$, and their total is $3^n+1$. Subtract the minimum count in each group. Exactly one residual unit remains. Conversely if $d_i$ is such an indicator, there are $3^n+1$ spoke incidences and just as many side incidences. Each leaf can serve at most one spoke, hence every one must do so. Then it can serve at most one side, so it must also serve one. This characterizes regular letters.

Only one axis can be irregular in a minimal cover. Indeed any leaf irregular at $i$ can only use positive-excess requests in every other coordinate, since an exact slice would forbid that letter. Thus its projections elsewhere must equal those three-element excess sets. With two irregular axes every irregular leaf is irregular on both and equals the entire product of the excess sets. The full three-request letters have distinct masks by direct inspection. Removing this single leaf leaves a sum of regular boxes. Its discrepancy from the all-ones tensor is supported on the product of excess sets, since there was equality outside. Along an irregular axis each discrepancy fiber is a sum of a row function and a column function. Such a function supported on three cells can only be nonzero on an entire row or column. The six remaining zero entries form a connected bipartite graph unless the removed three edges are a vertex star. Equality along that connected graph forces the function to vanish. Thus removal would leave a complete cover, contrary to minimality.

**All regular.** The total excess tensor is supported on $\prod E_i$. On each axis the preceding row-plus-column argument forces it to be constant along $E_i$. The total mass gives constant one there. Restrict each $E_i$ to the two crossings that allow a common parent. Each of these binary tuples is consequently served exactly twice. For any compatible pair, along each axis either both use the same exceptional line or one uses it and one crosses it at an allowed cell. Different crossing lines in a single orientation are disjoint, and any overlap outside the exceptional line is forbidden. Thus a pair fixes $a$ and $b$ binary coordinates respectively on disjoint position sets, $a+b\le n$. Every parent has at most two leaves since a pairwise compatible family would all contain a common binary tuple. On the uniform binary test each pair uses mass at least $2^{-\lfloor n/2\rfloor}+2^{-\lceil n/2\rceil}$ counting multiplicity. Total available mass is two. This gives
\[
       B(n)=\left\lfloor\frac{2}{2^{-\lfloor n/2\rfloor}+2^{-\lceil n/2\rceil}}\right\rfloor .
\]

**One irregular axis.** Keep it free. At each tuple on the other exceptional lines exactly four leaves remain. Indeed the excess tensor there equals $d_i(x)$ on the irregular axis by the same constant-fiber argument, and each letter has size three. The irregular letters in this four-cover are fixed across all such tuples, since they use the entire other exceptional lines. All four letters are distinct and indispensable. A redundant letter would leave a regular partition and could only be the sole irregular one. It would then be redundant in the global cover too. The multiset of remaining regular letters is fixed as well. Two representations of the same matrix by row and column counts differ only by a uniform row-for-column exchange, which would use three regular letters forming a whole partition.

Inspect the [68 irredundant four-covers](../artifacts/campaign59/planes.json). No three of their letters share a two-site parent. There is at most one compatible regular-regular pair of letters. If present, every other compatible edge involves the **same** irregular letter. If absent, there are at most two edges or every edge uses one of just two irregular letters. These are small finite checks in [the local routine](fiftynine/planes.py). Any joint parent shared by several leaves has a common tuple on the remaining binary coordinates as before. Thus it has at most two leaves. Each irregular letter occurs on just one global leaf, since two would coincide. When the regular pair exists, its two assigned letters together have binary mass two, one each, so their pairings save at most $B(n-1)$. At most one further pair uses the charged irregular letter. Without the regular pair at most two savings are possible. This proves the claimed bounds using $\max(B(n),1+B(n-1),2)$ and the deficient-letter induction.

The answer measures actual common prefixes. Merely counting the rate of terminal histories would lose the effect of this single additional purchase history.
