# A compulsory half and a compulsory endpoint

[Study](campaign61_observations.md) · [Prediction](sixtyone/observations.md) · [Checker](sixtyone/observations_anchors.py) · [Assignments](../artifacts/campaign61/observations_anchors.json)

## The unmarked fifteen-bit board

**Every matching whose directions have rank at most three needs at least 128 anchors.** At equality all its labels coincide. Thus a counterexample to the [LX comparison](campaign60_observations_balls.md#the-same-test-with-only-a-matching) must span all four binary dimensions *and* escape every affine half. The same size and classification hold if every local move returns and the installation uses either the same label throughout each star or a different label throughout it. A [stronger projection](campaign61_observations_split.md) further forces a new example to use at least thirteen labels. For unrestricted matchings the lower bound here is 50. Full disjoint covers still have sharp threshold 128 by the LX Walsh proof.

Take the linear Hamming board with positions the nonzero labels in $\mathbb F_2^4$. The occupied labels of a centre sum to zero. Retire a nonempty family $A$ of at most 128 old centres. The other old balls are immovable. If matching succeeds choose any allowed direction $t$ at each retired centre $c$. The new centre is $c+e_t$. Its radius-one footprint requires all seven other old centres
$$
 c+e_t+e_i+e_{i+t},\qquad i\ne0,t,
$$
to be retired, by the original partition. Conversely these seven conditions are sufficient **locally**, and two anchors cannot use the same new centre. This is still only a matching.

### When the directions miss a dimension

If all chosen labels lie in a three-space $V$, project the old centres to their eight bits outside $V$. At each point of the projected set four disjoint pair flips are available. Indeed translation by its chosen $t$ pairs the eight positions. At every fixed projection the remaining seven bits have fixed syndrome. All three of the other line moves stay in this fibre. Translate the coset and apply the [exhaustive seven-bit result](campaign60_observations_balls.md#where-matching-loses-information). Every occupied fibre has at least eight members.

A nonempty binary family admitting $d$ disjoint pair flips at each point, even when those pairs vary with the point, has size at least $2^d$. At equality it is a translate of the cube on $d$ fixed disjoint pairs. Indeed split on any varying position. Each child retains at least $d-1$ disjoint pairs and induction proves the lower bound. At equality the two children are pair cubes. All $d-1$ internal flips must be used at every vertex since they are the only pairs internal to its own cube. The last flip crosses the split, leaving all the internal positions unchanged. Therefore the other cube projects onto all the first cube's paired assignments on these positions. By equality of size and the pairing law of the second cube it must use exactly those pairs too. Its remaining positions are fixed, differing by the same crossing pair. The base case is a singleton.

Thus we need $16\cdot8=128$ anchors. At equality the four outside pairs are fixed, so their common difference fixes the assigned direction. This recovers the linear translated solution. An initial attempt to prove the same result for a majority half projected the other way. Its four translations land over a *neighbouring* fibre because they also flip $t$. The proposed separator cost at the original fibre was invalid.

### What seven compulsory neighbours entail

Call a line move returning if the neighbour's chosen label belongs to the line, so it too requires the original point. Translate the original anchor to zero. Its seven neighbours are the lines through the original label $t$. A neighbour requiring the origin either keeps $t$ or changes it. Look at all the second steps from these seven vertices.

* Two distinct vertices of the same word parity have at most two common demanded neighbours. A difference of weight six has at most one unordered decomposition into disjoint lines, since every other triple on that support contains two points of one of those lines. For both orderings to work would require a label common to the disjoint lines. At weight four the two triples have a common fifth position. If the assigned labels are outside the four, both must equal that fifth position and there are two orderings. If inside, there are at most two choices to split the four into pairs separating them. In the mixed case the outside label fixes the partition and the inside label fixes its ordering, giving at most one common demand.
* Two returning neighbours thus overlap at most once away from zero. A keeping and a changing neighbour have no such overlap. Indeed the keeping label lies outside the four and the changing label inside. A nonreturning neighbour can have any overlap at all with only two other neighbours. Its label lies outside its own line. The four-set, its pairwise sums and any common fifth position all belong to the three-space spanned by the two original lines. Its label and its own line already specify that three-space, containing just two other lines through $t$.

With $b>0$ nonreturning neighbours and $g=7-b$, counting the origin and all nonzero second steps, subtracting pair collisions, gives at least
$$
 43+b-\binom g2-\min(4b,2b+gb)\ge25
$$
on the origin's side of the parity split. With both keeping and changing but no nonreturn, at least six overlaps are unavailable, giving 28. For $a\ge25$ on one side and $c$ on the other, count the $7a$ outgoing demands by endpoint. Cauchy's inequality gives $(7a)^2/c\le7a+2a(a-1)$, forcing $c\ge23$.

This first calculation gives 48, retained in the archive. Two refinements improve it to **50**.

1. With just one nonreturning neighbour, the two other possible lines through $t$ in its three-space are distinct. Its label lies on just one of these. In the comparison with the other line the label is outside the four-set but cannot equal $t$, so the other returning label either disagrees outside or is inside. At most one overlap occurs there. Thus the bound at $b=1$ increases to 26, with every other defective case at least 27.
2. On the side of size $a\ge26$ join vertices at distance four. A clique has size at most eight. Translate one vertex to zero and fix one of the remaining supports $X$ of size four. Every other support meets $X$ in a pair. With the same pair the two outside positions are disjoint between supports. If a given pair occurs three or more times, every other support must use it too, as otherwise its two outside positions could not meet all three disjoint pairs. Then at most five such supports occur. Otherwise each pair appears at most twice. Complementary pairs within $X$, if both used, require identical outside positions so each appears once. This allows at most six further supports and proves the clique bound.

Hence at most $7a^2/8$ **ordered** pairs have distance four. One direct proof places mass $1/a$ at each vertex and maximizes total ordered edge mass by moving the entire weight of one of any two nonadjacent positive vertices to the other, choosing the better direction. On a clique of at most eight the total is at most $1-1/8$. Every pair at any other distance has at most one common demand. Therefore
$$
      (7a)^2/c\le7a+a(a-1)+7a^2/8.
$$
This requires $c\ge24$ already at $a=26$.

If neither defect ever occurs, every connected component either keeps a constant direction or changes on every step. The former contains the whole linear cube. In the latter the **new** centres are adjacent on each step. They form a cube subgraph of minimum degree seven, with at least 128 points, and equality only for a coordinate cube by the same varying-position induction with single flips. Its seven active labels form the nonzero part of a three-space. Indeed the syndrome $a$ of a new centre changes by these labels and cannot become zero on the whole coordinate cube. The span therefore has rank at most three. This recovers the other LX geometry. The attempted averaged constraints on stars in the 2048-word board also fell short of the desired price. No complete exclusion is claimed for a mixed assignment of rank four outside the affine-half case.

### Checking coverage and what to disclose

The [verifier](sixtyone/observations_anchors.py) checks all fifteen directions against the same retired set at each of 128 anchors on all 135 known normalized minimum matchings. Every menu is singleton. Only the fifteen constant directions cover all 2,048 points. The other 120 cover 1,152 each. On the old seven-bit receipts the residual after the initial one ordinary and one protected read still costs 70, 72 and 70 in order for successful renewal, failed renewal with exact fallback, and permitted reuse.

In this catalogue, with zero retired, asking for the matching at zero before the other assignments requires fifteen names. Once this assignment is fixed there are nine remaining possibilities, the covering choice and eight half choices, with no common full assignment between different cases. Thus a blind full installer needs 135 names, even though testing the *decision* whether a cover exists needs only a bit, and actually supplying all successful covers needs fifteen names. These are catalogue prices. The possible rank-four exceptions concern the first count of full matchings, not the cover count.

## Three adjacent centres

Keep the [ordinary and edge clients](campaign60_observations_dates.md#3-crossing-the-old-degree-limit-with-a-common-assignment), attach private leaves to three centres forming a path or a triangle, and require **each** degree to exceed $2(n-2)$. The sharp first size is **24 sites** in either case. Exactly **six extra failing pairs** suffice and are necessary at every feasible size. The graph here has no shared leaves.

Write $d=2n-3$, $k=2,3$ for the number of edges between centres. Ordinary and edge clients require at least $6d+3-3k$ distinct private pairs. This already excludes sizes below 23 in the range of the original single-centre bound. At 23 the triangle leaves only one spare. Even one overfull centre needs two, by the LX positive-pair bound.

For $n\ge24$ suppose five extras suffice. The union of the positive pairs of the three centres has size at most eight. Each has a private positive pair outside the other two. With half-cap subtracted, let $h,b$ count its positive and zero sites. There are at least $\binom h2+hb$ positive pairs. With $h=1$, $b\le8$ and at most $n-1-b+\binom b2$ pairs vanish, too few for the private edges. With $h=2$, $b\le3$, and at most $2(n-2-b)+\binom b2$ vanish. Thus $h=3$ or 4, with at most one zero site. Every zero pair therefore meets a high site.

Two centres cannot use at most four high sites in union. Their edge witnesses require at least $2d-1=4n-7$ pairs meeting those sites, whereas only $4n-10$ exist. Two high triples can therefore share at most one site, giving disjoint positive triangles. A four-set and any other high set must contribute at least eight positive pairs together by the same restriction, leaving none private to the third. This excludes every case.

### Prices attaining the bound

Use high triples $012,345,678$. Give a centre $+2$ on its triple, $-2$ at sites 9 through 23 and on the first high site of each adjacent centre, and $-4$ elsewhere. Caps are zero. Adjacent centres have their common zero on the pair of their first sites. For each centre reserve that pair for each incident common edge. From the remaining zeros delete a few cross pairs to bring the degree down to 45. In detail let $i=0,1,2$ index centres, $u_i$ count their centre neighbours. Delete
$$
 \{3i+(j\bmod 3),\ 9+3i+j\},\qquad 0\le j<3u_i .
$$
Each neighbour introduces three zeros of which one is shared. Match *all* selected exclusive zeros simultaneously to distinct unused pairs meeting them in one endpoint, negative at the parent and nonpositive at the other two centres. The archived table supplies the matching. Give each leaf weights 20 at the common position, 7 at its private top's other position and 6 at the edge's other position. All others get zero and its cap is 26. The excess at its edge is zero and at the top one. Off the two pairs it is at most $-6$, enough even against a positive centre. This leaves 3 unused pairs on the path and 6 on the triangle.

For a new site $s$ give every centre $-2$. Add at centre $i$ two edges $\{3i+h,s\}$ with private tops $\{9+2i+h,s\}$ for $h=0,1$. Use the same leaf prices. Extend old leaves by zero. No old payment fails, and every degree grows by two. The verifier checks all failures through five extra sites.

### Protecting one whole neighbourhood

Return the footprint requirement from the cube to the two-centre tariff. Mark **one endpoint** of a designated private leaf top and forbid any failure on another pair containing that endpoint. This is a new installation rule. Disjoint entire radius-one balls of two tops in the graph of intersecting pairs would be impossible, since that graph has diameter two.

Keeping four extras as in LX now first succeeds at **18**. Indeed $8n-9$ failed pairs are necessary and at most $\binom{n-1}2+1$ can be used, excluding sixteen and seventeen sites. At eighteen mark 17. Use the first two triples above with common zero 03, ordinary low sites 6 through 16, and give both centres $-4$ at 17. Delete three pairs per centre by the displayed rule with 9 replaced by 6. This gives degree 33. Pin the private top $\{0,17\}$, exclude the other sixteen marked pairs **before** the matching and use exactly the same price recipe. The archive checks all ordinary and edge witnesses together. Extend as before using 6 instead of 9 for the new top endpoints. Thus the four extra failures still suffice for all larger sizes. Reserving an endpoint after matching at sixteen could not possibly have worked.
