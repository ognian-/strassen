# Campaign LII · When simplification must cross a boundary

[Report](campaign52.md) · [Prior construction](campaign51_proofs.md) · [Replay](fiftytwo/protocol.md)

## A path of compulsory interactions

Take the binary tensor $\langle 4s,3,4\rangle$ for $s\ge1$. The first two operations restrict it to $\langle 4s,2,3\rangle$ by deleting the last inner and last column coordinates, in either order. The only simplification is merging two products with two equal factors by adding the third factors, deleting a zero. Eager minimizes length after the first cut, then minimizes after the second over **all** first optima. Deferred applies the two restrictions first.

**Theorem.** Write $b=\lfloor s/2\rfloor$ and $a=\lfloor(s-1)/2\rfloor$. A $40s$-term presentation has the following exact prices. Its three dual pairing graphs stay connected throughout, including partial and nonoptimal simplifications.

| Schedule | Final length | Cost of forbidding every cross-block merge |
| --- | ---: | ---: |
| Eager inner | $29s+b$ | $+b$ |
| Eager column | $28s+3a+b$ | $+a+b$ |
| Deferred | $27s+3a+b$ | $+a+b$ |

The eager penalties relative to deferral are $2s-3a$ and $s$. Both grow without bound. At two blocks the three lengths are 59, 57, 55. Forbidding interaction changes them to 60, 58, 56. Every shortest deferred computation merges across **each** of the $s-1$ adjacent pairs. A shortest computation can make exactly one such merge per edge. There is a physical ordering of any of these unrestricted optima with at most seven live units at width one and eight at width two.

### Presentation and labels

Use [the 40 triples](../artifacts/campaign50/coupling.json) at `stacks[1][2][0][5]` in archived order, with zero-based indices. Embed $s$ copies on disjoint row sets. The factors $X,Y,Z$ have row-major bit coordinates $ij,jk,ki$. At equal $Y$ across a left and right copy the positive exchange changes $Z_L$ to $Z_L+Z_R$ and $X_R$ to $X_R+X_L$. Its negative version interchanges left and right. The two added terms cancel in characteristic two. Labels stay with the two slots. Equivalently, the unique block common to the row supports of $X$ and $Z$ gives the label of each initial product. At a merge take the union of the labels.

On edge $(i,i+1)$ starting at even $i$, use set $B$ below. On odd edges use $A$. At positions of sign zero leave the term alone. These sets are disjoint, so the order of exchanges does not matter. Leave the other 28 positions $O$ unchanged.

| Set | Positions | Signs |
| --- | --- | --- |
| $B$ | 19, 22, 23, 24, 25, 29, 30 | 0, 0, 0, 0, +, 0, − |
| $A$ | 4, 11, 13, 17, 18 | 0, +, −, +, + |

### Why the finite computation proves every size

Treat each paired set as one local problem, the remaining endpoint sets as single problems and each $O$ separately. For each, the [queue computation](fiftytwo/seams.py) starts at its sorted multiset and enqueues every merge or cancellation. Each edge decreases length. At the second cut start from **every** first-stage multiset. The union of these queues gives every individual term that can occur locally. Two checks allow induction.

1. Distinct local problems sharing a block never supply two possible operands agreeing on two factors. The program compares even terms taken from incompatible histories. All overlapping neighborhoods are present on paths of lengths one through five. Disjoint supports differ on both row-bearing factors. Thus no first merge between distinct local problems is possible. Conversely arbitrary local histories interleave. This also applies under the label restriction.
2. On each shape the fixed $O$ terms are unmergeable and connected within each block on every axis. Across blocks they form one component per block on the row axis and one component in total on each other axis. Adding **any** local multiset to these anchors joins its one or two blocks on the row axis and preserves connectivity on both others. The program checks this on every local state. Pairings are dot products of slices on an index and its dual, so disjoint row extension preserves all internal edges. On the other axes the extra row slices add zeros. Chaining the edges proves the assertion.

[Local certificate](../artifacts/campaign52/seams.json). The final queues of $A$, $B$, paired $A$, paired $B$ have respectively 5, 12, 12, 32 distinct multisets. Compute the three minima locally. With cross-block merges forbidden, two labels can be optimized separately because neither supplies an operand to the other.

| Local terms | Inner first | Column first | Deferred | Same three with labels separated |
| --- | ---: | ---: | ---: | --- |
| $O$ | 21 | 21 | 21 | 21, 21, 21 |
| $A$ | 4 | 2 | 2 | 4, 2, 2 |
| $B$ | 4 | 5 | 4 | 4, 5, 4 |
| Paired $A$ | 8 | 7 | 7 | 8, 8, 8 |
| Paired $B$ | 9 | 11 | 9 | 10, 12, 10 |

This gives the formulas by summing $s$ copies of the single costs, then replacing two copies by one pair per edge. The labelled search also records the first merge of disjoint labels along every shortest deferred path. There is exactly one such merge locally. On $A$ it can follow one or two internal merges. On $B$ it can follow any number from zero to four. The two displayed paths use the latest possibilities. There is a decomposition into local **edges** even though a decomposition into the original blocks fails. These are operation-restricted lengths, with no assertion about unrestricted tensor rank.

### How much depends on the labels?

The inherited labels are intrinsic to the stated row supports. They are essential. If a pair's labels can be swapped independently after an exchange, swapping position 13 on the $A$ edge or 25 on the $B$ edge suffices to attain the deferred minimum without crossing labels. The geometry is unchanged. Up to reversing the copies, the complete three-way choices of exchange sign on $A$ and $B$ give respectively 18 and 300 patterns with a strict deferred gap. Every one admits a relabelling of exchanged pairs eliminating that gap. This assertion compares the two local problems at their final cut. It alone says nothing about connectivity for other patterns.

A second control uses the projection of the sum of left-labelled products onto unequal row blocks of $X,Z$. Its flattening rank on $Y$ is 4, 2, 2, 1 for $A$ and 2, 2, 1, 1 for $B$, in parent, inner, column, final order. [LI's pivot](campaign51_proofs.md) gives 1 throughout. The final rank alone cannot distinguish a passive coupling from a compulsory interaction.

### Uniform live memory

Order terms by the first row block touched by their **physical output mask**. Within block $i$ only that block and $i+1$ can be live. Past terms contribute the union of their masks on $i$. Use all twelve bits on $i+1$ as an upper bound on future demand. At a cut within this list charge the population of the intersection of the past and future unions, plus the number remaining in the current batch, capped by the remaining length.

[The 24 templates](../artifacts/campaign52/path.json) enumerate all neighborhoods and all local optimum choices, in coordinates with twelve bits per block. A block has a left and right edge of alternating types or an endpoint singleton, so paths through size four already realize every template. Each stored ordering has at most six live output bits under the pessimistic bound. Concatenation proves the result with batch charges one and two. [Physical replay](fiftytwo/path.py) also checks the actual row-major tensors and storage for sizes one through eight and sixteen. These are constructive upper bounds.

## A family that survives every swap of the exchanged labels

The preceding construction raises a question about the choice of parent. Can a different assignment of the two slot names at each exchange always remove a compulsory interaction? The following family gives a negative answer. It uses a different mechanism. The two exchanged terms still survive the cuts, but one of the two **original** products would have died without the exchange.

**Theorem.** Take any finite connected simple bipartite graph $G$ with a specified proper edge colouring by $0,1,2$. A vertex may have fewer than three edges. Write $s$ for the vertex count and $r$ for the size of the second part. There is a $40s$-term presentation in the same model with all three graphs connected throughout. Choose independently either assignment of the two endpoint labels to each exchanged pair. Forbid cross-label merges along any set $F$ of edges. Then the three optimal lengths are

$$
 \boxed{29s+\#F,\qquad 28s+\#F,\qquad 27s+r+\#F .}
$$

Every permitted edge is used exactly once in every optimum. No other cross-label merge is possible. In particular with balanced sides both eager penalties grow linearly and prohibiting interaction costs the full number of edges. The three lengths on two blocks are 58, 56, 55, becoming 59, 57, 56 under separation. The [independent two-block check](../test_composition52.py) tries each edge colour, the unsplit presentation and all four labellings of its two exchanges.

### Construction

Keep the original host on part zero. On part one add the third inner coordinate into the second in every row of $X$, and the second inner row into the third in $Y$. This pair of inverse transpose shears preserves the tensor. Leave $Z$ unchanged. Each edge makes **two** positive exchanges, using the following original slot numbers.

| Colour | Pair that must merge | Endpoint placed first | Pair remaining separate | Final $Z$ mask at one endpoint of the latter |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 3 | Part 0 | 2 | 768 |
| 1 | 34 | Part 0 | 8 | 49 |
| 2 | 12 | Part 1 | 20 | 3123 |

For the last pair always place part zero first. Each of these six slots has equal $Y$ across the two hosts. Edges of a given colour are disjoint. At a missing colour leave both local slots as they are.

For the first pair write the two original products as $(x,y,z),(w,y,v)$. The inner cut kills $w$ alone among these factors, and all other factors survive even both cuts. The exchange makes $(x,y,z+v),(x+w,y,v)$. Once the inner cut has been made these agree on their first two factors, and merging gives the **nonzero** product $(x,y,z)$ in projected coordinates. No labelling can separate the two into different pairs or give them a common endpoint label before the merge. The second pair stays separate and connects the two blocks after the first pair has merged. Before the inner cut the first pair also stays separate, even after the column cut.

### Local completeness

Use one 34-term problem per vertex on the other positions, one problem for each of the two pairs per edge, and individual problems for unused slots. The [finite check](fiftytwo/robust.py) uses the same exhaustive queues as above. The intersections of the terms over all reachable local states of the 34-term problem give permanent connected subgraphs. The figures below give reachable multisets and common terms at each stage. The last column gives the two eager lengths and the deferred length on these positions only.

| Part | Parent | Inner cut | Column cut | Both, either order | Three minima |
| --- | --- | --- | --- | --- | --- |
| 0 | 1, 34 | 2, 28 | 4, 27 | 60, 16 | 24, 23, 22 |
| 1 | 1, 34 | 2, 29 | 4, 27 | 16, 20 | 25, 24, 24 |

At one vertex take each of its eight possible colour sets, using one opposite vertex for each incident colour. For every shape compare terms across all distinct local problems at this vertex, over their entire histories. None of the 22,456 comparisons permits a merge. Every possible first interaction between two problems has a shared vertex, since disjoint vertex sets differ on both row-bearing factors. Row permutations and extending by zeros preserve these tests. This proves independence for arbitrary $G$.

Each reachable 34-term state is connected on the three axes. For each shape, adjoining the two terms of the second pair to the two permanent subgraphs connects them on all axes. Adjoining any state of the first pair preserves this. At a missing colour the surviving terms attach to their permanent subgraph. These tests against permanent terms suffice for arbitrary partial reductions. The [full records](../artifacts/campaign52/robust.json) include physical checks on paths, cycles, the cube and $K_{3,3}$.

Counting the unused slots as if every vertex were isolated adds five terms on part zero and four on part one to all three costs. Every exchange of the second kind preserves that count. Each permitted exchange of the first kind restores the isolated count at its unique merge, each forbidden one retains one extra product. If the inner cut is first, a permitted merge is already compulsory at that first optimum. This proves the formula. The two constructions together distinguish interaction enforced by inherited supports when both original terms survive, and interaction enforced by the projection itself when one would vanish.

### Exact dependence of storage on graph width up to constants

Let $w(G)$ be the **linear-width** of the graph. In any ordering of edges take the largest number of vertices incident with edges both before and after a cut. Minimize this maximum over the orderings. With all edges permitted, on any of the three optimal final reductions the minimum peak live storage at batch width $k=1,2$ satisfies
$$
 w(G)+1\ \le\ \mathrm{peak}\ \le\ 12(w(G)+2)+k .
$$
For an isolated block the lower bound is the batch alone. Here a bit is live exactly when its output coordinate occurs in both a processed and an unprocessed mask.

Every edge has one distinguished product with output mask supported in both blocks, from the second exchange. All other final masks are confined to single blocks. In every block the unchanged slot zero survives every reduction with local mask 273. This meets each of 768, 49 and 3123. Take any ordering of the products and project it to the distinguished products. At a cut realizing the maximum number of mixed vertices in this order, consider the slot zero of each such vertex. If processed it overlaps a later incident edge, otherwise it overlaps an earlier one. This gives a live bit in each distinct block. A product still remains, proving the lower bound.

For the upper bound take an optimal edge ordering. Just before the first incident edge of each vertex issue all its local products. Then issue the distinguished edge product. During one such group, live coordinates can come only from the vertices mixed before the group and the two endpoints. Each block has twelve output coordinates. This proves the claim. On alternating paths, [24 explicit templates](../artifacts/campaign52/robust.json) improve the upper bounds to seven and eight by the earlier argument. The small graph check computes linear-width by minimizing over the last edge of every subset. Paths and cycles of six and eight vertices have widths one and two. The cube and $K_{3,3}$ both have width four.

### The same lengths can require bounded or linear storage

Here is a self-contained existence proof, avoiding assumptions about any graph in an external catalogue. Fix $m\ge64$. Take an alternating cycle with parts of size $m$ and add a uniformly random perfect matching between parts. Omit repeated edges, retaining the cycle colours 0 and 1, and give new edges colour 2. The graph stays simple, connected and properly coloured.

Suppose some ordering of its edges has at most $m/64$ mixed vertices at every cut. Stop the first time at least $m$ vertices have all incident edges processed. The finished set $A$ has size $m$ or $m+1$ because only two vertices can finish per step. Let $S$ be the mixed vertices, $u=\#S\le m/64$, and $B$ the untouched vertices. There are no $A$–$B$ edges. In particular this is true of the cycle and of the original random matching, including any repeated edges.

Deleting $S$ from the cycle leaves at most $u$ paths if $u>0$, each wholly in $A$ or wholly in $B$. The case $u=0$ is impossible. Each path alternates, so $A$ contains at least $(m-u)/2\ge m/3$ left vertices and at most $(m+1+u)/2$ right vertices. Thus $A\cup S$ has at most $9m/16$ right vertices. For a fixed admissible partition the probability that the matching sends all left vertices of $A$ into this set is at most $(9/16)^{m/3}<2^{-m/4}$, by sampling without replacement.

The number of possible partitions is at most
$$
 \sum_{u\le m/64}\binom{2m}{u}2^u
 \ \le\ 128^{m/64}(1+1/64)^{2m}
 \ \le\ 2^{7m/64}e^{m/32}
 \ <\ 2^{11m/64}.
$$
The union bound is strictly less than one. Some such graph therefore has linear-width greater than $m/64$. Its live storage is linear in $s=2m$ under **every** execution order. On the path with the same two part sizes, the storage bound is constant. Both families have unrestricted-by-label lengths $58m,56m,55m$. This comparison keeps the two cuts, the tensor, the host types and the simplification policy fixed. It varies only the pattern of exchanges. The next construction makes the choice of graph explicit.

### Explicit graphs from four shears

The preceding probabilistic proof already suffices. Here is a deterministic family with a larger asymptotic constant and **exactly three edges at every vertex** at the square sizes. It also connects the storage bound to harmonic measurements.

Take $N=n^2$ points $v=(x,y)$ modulo $n$. Use the four permutations
$$
 T_0v=(x+2y,y),\quad T_1v=(x+2y+1,y),\quad
 T_2v=(x,y+2x),\quad T_3v=(x,y+2x+1).
$$
The multigraph with these neighbours and their inverses is the Margulis graph. Its unnormalized adjacency on the complement of the constants has largest eigenvalue at most $5\sqrt2$. See [Construction 5.1 and Theorem 5.2 in the UCSD notes](https://cseweb.ucsd.edu/classes/sp21/cse291-g/CSE_291_Expanders_and_HDX_Course_Notes.pdf#page=29) and [the proof of Theorem 7.2 in the expander course notes](https://www.boazbarak.org/expandercourse/allnotes.pdf#page=43). A weaker elementary bound below gives linear growth independently.

Replace each point by eight vertices $L_{v,i},R_{v,i}$ with $i$ modulo four. Connect each $L_{v,i}$ to $R_{v,i+1}$ and $R_{v,i+2}$ in colours zero and one. These form one eight-cycle at each point. In colour two connect it to $R_{T_i v,i}$. Each colour is a perfect matching. Even a fixed point of a permutation gives a distinct edge, since only colour two uses offset zero. The result is simple and bipartite. Connectedness follows since $T_1T_0^{-1}$ and $T_3T_2^{-1}$ translate by the coordinate units. We have $s=8N$ blocks with $4N$ on each side.

**Width lower bound.** For a set $A$ of $a$ points write $\partial A$ for the colour-two edges crossing between the corresponding eight-cycles and the rest. Count each edge once. With $\gamma=8-5\sqrt2$,
$$
 |\partial A|\ \ge\ \gamma a(1-a/N).
$$
Indeed, for the four pullbacks $U_i f=f\circ T_i$ the energy $\sum_i\|U_i f-f\|_2^2$ is the quadratic form of eight times the identity minus the adjacency. For the indicator of $A$ it counts precisely these edges, including any multiplicities between distinct cycles. Subtracting the mean does not change it.

In any edge order stop when at least $4N$ vertices first have all incident edges processed. There are $4N$ or $4N+1$ finished vertices. Write $u$ for the number of mixed vertices. It is positive by connectedness. No edge joins a finished vertex to an untouched one. Round each eight-cycle to the majority of its finished and untouched vertices, breaking ties arbitrarily. Let $A$ denote the points rounded to finished.

Charge all mixed vertices and all minority vertices. A cycle with no mixed vertex is uniform. With one mixed vertex the rest form a path and are uniform too. With $z\ge2$ mixed vertices the charge is at most $z+(8-z)/2\le5z/2$. Consequently the total charge is at most $5u/2$. Since each vertex is incident to just one colour-two edge, and every crossing must have a charged endpoint,
$$
 |\partial A|\le 5u/2,\qquad |8a-4N|\le 5u/2+1.
$$
If $u\le N/11$, then $|a/N-1/2|\le 7/176<1/25$. But
$$
 \gamma(1/4-1/625)>(23/25)(1/4-1/625)>5/22.
$$
This contradicts the charge bound. Thus **every order has width greater than $N/11=s/88$**. With $n=32$ and $s=8192$, for example, at least 95 live bits including the batch are necessary. The equally priced path needs at most eight.

For **every** balanced size $s=2m$ with $m\ge4$, set $n=\lfloor\sqrt{m/4}\rfloor$ and subdivide one colour-zero edge with $2(m-4n^2)$ new vertices. Alternate colours zero and one, ending with zero. This preserves the part sizes in balance and cannot decrease linear-width. To see the latter, retain the first edge of the path in any edge ordering and erase the rest of that path. View the retained edge as the original one. At any cut of the induced order only the far endpoint could lose mixed status on returning to the long path. If it does, the first and last path edges have different statuses, giving a mixed internal vertex instead. Hence the lower bound $n^2/11$ still applies, with leading ratio $1/88$ to the block count. Only the unsubdivided examples are cubic.

**Self-contained expansion estimate.** The same argument gives width greater than $N/200$ at the square sizes with just $\gamma=1/18$. Here is an elementary proof of that constant. Normalize a mean-zero $f$ to norm one, take its unitary discrete Fourier transform $g$, and write $E=\sum_i\|U_i f-f\|_2^2$. The sum of the two squared differences under unit coordinate translations is at most $2E$, by comparing $U_1 f$ to $U_0 f$ and $U_3 f$ to $U_2 f$. At any frequency outside the square $\max(|a|,|b|)<n/6$ in least absolute residues, one squared translation multiplier is at least $4\sin^2(\pi/6)=1$. Thus the high-frequency squared mass is at most $2E$.

Split the nonzero low frequencies according to $|a|\ge |b|$ or $|a|<|b|$. Send the first set by both maps $(a,b)\mapsto(a,b\pm2a)$ and the second by $(a,b)\mapsto(a\pm2b,b)$. The four images are disjoint. There is no wraparound, the first images have second magnitude at least the first, the second images have strictly larger first magnitude, and the two signs are separated by the sign of the product of the output coordinates. Each map is the frequency action of an untranslated shear or its inverse.

On these four images the vector of actual coefficients has norm at most one. Copying the source coefficients instead gives norm at least $\sqrt{2(1-2E)}$ when $E\le1/2$, since $g(0)=0$. The squared difference is at most $2E$ by summing the full two shear errors and their inverse errors. Therefore $2(1-2E)\le(1+\sqrt{2E})^2$, which forces $E\ge1/18$. For $u\le N/200$ the same rounding argument now contradicts $(1/4-1/625)/18>5/400$. No asymptotic or simulation assumption enters either estimate.

[Generator and Fourier checks](fiftytwo/_torus.py) · [Records](../artifacts/campaign52/robust.json). The graph checks reach 8,192 vertices. The 32-block tensor is built and checked at every cut. Its three optimal counts are 928, 896, 880. A chosen order of the 48 edges has width eight and batch-one and batch-two peaks 55 and 56 for all three schedules. Those peaks are attainable upper bounds.

## A single short obstruction across seven residual spaces

For the [132 retained lists](../artifacts/campaign52/split.json) in the 19,0 lift problem, write $M$ for the missing binary slice. One may change it by any sum of the thirteen columns $y_i z_i^t$ from a list. A new product contributes at most one to residual matrix rank.

**All 132 minima equal three.** In nine-bit coordinates quotient the first factor by the span of masks $1,6,32,64,128,256$ and the second by the span of $1,2,64,192$. Of the 34 distinct column pairs across all the lists, every one has its first or second vector killed. In the high-bit elimination convention the only nonzero rows of the projected $M$ have indices 1, 3, 4 and values 48, 8, 16. They are independent. This proves the lower bound even if vectors from all the lists could be pooled as available columns.

For the other direction the [exhaustive computation](fiftytwo/split.py) records seven distinct affine residual spaces with 8,192 elements each. The recorded coefficient masks attain rank three in their representative lists. Equal residual spaces transfer attainability to every member. There are 42 to 73 minimizing residuals per space. No list qualifies for the two-product branch, so there is no such lift to validate. The common quotient was found by branching on each first unannihilated column and killing one of its two factors. Future quotients cannot raise the projected rank.
