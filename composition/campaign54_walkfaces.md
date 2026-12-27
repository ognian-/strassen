# When should we choose the punctures?

[Try every missing face](campaign54_walkfaces.html) · [Balanced walks and calibrated cuts](campaign54_punctures.md) · [Enumeration](fiftyfour/walkfaces.cpp) · [Constructions](fiftyfour/walkfaces.py) · [Evidence](../artifacts/campaign54/walkfaces.json) · [Independent checks](../test_composition54_walks.py) · [Finite exterior measurements](campaign54_walkmenus.md)

Fix $n$ copies of each direction $E=(1,0),N=(0,1),D=(-1,-1)$ in any order starting at the origin. A sensor is one point in a unit triangle. On the chosen set we get the **entire ordered crossing word**, reduced by cancellation. For a free loop remove the starting mark and compare conjugacy classes. The target is the walk with or without that mark, retaining the actual spatial edges. These are counts of locations. Longer words can cost more to send.

For $n\ge3$ both targets have these exact worst installation costs. A fixed installation can be selected once the indicated information is available. The third row is chosen separately per directed multiset, before reading any crossings.

| Information at selection and decoding | Intact | One publicly reported erasure |
| --- | ---: | ---: |
| No side data | $6n^2-6$ | $6n^2+6(n-1)^2$ |
| Edge multiset only at decoding | $6(n-1)^2$ | $12(n-1)^2$ |
| Edge multiset before selection | $M=2n-\lceil(\sqrt{8n+1}-1)/2\rceil$ | $2M$ |

At $n=3$ these rows are **48, 24 and 4** intact and **78, 48 and 8** with one loss. The gain from disclosing the same edge counts earlier grows without bound. The proof also gives every admissible fixed omission pattern in the first two rows and all numbers of reported losses. The last row uses a new sharp bound on the number of complementary faces.

## Why the interior and the directed counts suffice

Write $H_n$ for the hexagon $\max(|x|,|y|,|x-y|)\le n$. Every one of the $6(n-1)^2$ triangles inside $H_{n-1}$ is compulsory for $n\ge3$. The [two triangle swaps](campaign54_punctures.md#necessity) preserve the edge multiset and change even the cyclic adjacent-letter counts. At $n=2$ every inner triangle is compulsory for based recovery by swapping it with a different triangle at the origin. For free recovery the edge multiset already suffices at $n=2$, as checked by grouping all 90 words into 75 spatial cycles and 75 multisets. At $n=1$ the six directed triangles have different multisets.

**Sufficiency.** Suppose $n\ge2$ and puncture every inner triangle. A vertex with prefix counts $(a,b,c)$ lies on the outer boundary precisely when one count is $n$ and one is zero. Such visits form a single interval by monotonicity. If there are no visits the full inner graph already recovers order. Otherwise there is a unique entering edge and a unique leaving edge specified by the multiset. The first count to reach $n$ stays full. The last count to become positive remains zero throughout the interval. Permute the names so these are $E$ and $D$. Between the two edges only $N$ is possible. Thus we know the entire excursion

$$
 p=(n-1,j)\ \xrightarrow{E N^h D}\ q=(n-1,j+h-1),\qquad 0\le j,j+h-1\le n-1.
$$

It is homotopic relative to its ends to $N^{h-1}$ along the inner boundary, interpreting exponent $-1$ literally. The strip swept contains no inner puncture. For $h\ge1$ this gives a shorter directed loop with $n-1$ steps of each type, recovered in the fully punctured inner graph. Its visit to $p$ is unique because the three prefix counts must be $(n-1,j,0)$. Reinsert the excursion there, even when $p=q$.

For $h=0$ the replacement is a single backwards edge. If it survives reduction it identifies its own location. Otherwise it cancels with the step just before or after it. The shorter directed loop now needs an insertion of $EDN$ at $p$ or $NED$ at $q$. Each side vertex occurs at most once in the shorter cycle. If both occur they are consecutive in order $q,p$, again by their prefix counts, and the two insertions give the very same walk. Neither endpoint is the origin. This argument works with and without the initial mark.

## Every omission pattern without edge data

Keep all compulsory cells identified above. To each outer triangle assign the closed sides of $H_{n-1}$ containing at least one of its vertices. Call this its footprint. In the [strip notation](campaign54_punctures.md#organizing-the-cells) $U_j$ touches $(n-1,j)$ and $V_j$ touches $(n-1,j),(n-1,j+1)$. A corner belongs to both adjacent sides. Give the six flexible inner cells at $n=2$ in the free problem all six sides. Use that same convention for all six cells when $n=1$.

**Criterion.** The omitted cells must have pairwise disjoint footprints. This is also sufficient.

If two footprints intersect, a common shorter walk along the entire corresponding side can accept either triangle as a detour. In coordinates it is $E^{n-1}N^{n-1}D^{n-1}$. The flexible inner triangles attach at the origin. Both detours vanish on omission and the original windings differ. This also covers $n=1$.

Conversely, a single omission cannot hide an edge count difference. More generally, if all retained windings agree, their jump across each edge expresses the count difference as an integral sum of **directed** omitted triangle circuits. Orientation signs are absorbed in the coefficients. Every circuit uses one step of each kind, so the coefficients sum to zero. With two or more legal omissions only outer triangles occur. They have disjoint edges because their sectors differ and touching sectors with a shared edge would have a common corner in their footprints.

Every nonzero coefficient thus forces all three edges in one of the walks. Each triangle uses a point on the open outer side in its sector. There can be only one such sector per walk. Each circuit occurs once as consecutive steps. For $U_j$ the boundary visit forces $END$. For $V_j$ the outer tip forces $ED$ from $(n-1,j+1)$ to $(n-1,j)$. The third edge $N$ can occur only with $E,D$ counts $(n-1,0)$ or $(n,1)$, giving the immediate predecessor or successor of that excursion.

In a nonzero difference remove the positive and negative circuits from the respective walks. The shortened edge counts agree. Their common support visits an attachment of each removed circuit. All its boundary visits lie on a single closed side by the same first-full and last-zero argument. This contradicts disjoint footprints. Hence the counts agree and the interior proof restores order, including the small free case.

### Counting installations and tolerating any number of losses

For $n\ge3$ each side alone occurs $2n-5$ times, and each adjacent pair occurs four times. Choosing $j$ disjoint adjacent pairs is a matching in a six-cycle. The generating polynomial counting valid omissions by size is

$$
 \sum_{j=0}^3 c_j(4t)^j(1+(2n-5)t)^{6-2j},
 \qquad(c_0,c_1,c_2,c_3)=(1,6,9,2).
$$

Thus $\alpha=6$ omissions are possible in $(2n-5)^6$ ways. For $n=2$ the two endpoint $U$ cells each use a pair of sides and the $V$ cell uses three. An adjacent pair has two choices across sectors, so the two perfect matchings give 16 maximum triples. Direct counting gives $1+18t+63t^2+16t^3$ based, with $6t$ added for free. At $n=1$ the polynomial is $1+6t$.

Let $C$ be the compulsory count and $L=6n^2-C$ the flexible count. With $a-1$ reported losses, the exact installation cost without side data is

$$
 a C+\lceil a/2\rceil L-(a\bmod2)\alpha .
$$

Indeed each compulsory cell needs $a$ copies. For flexible cells with intersecting footprints the sum on each pair must be at least $a$. These are sufficient by the criterion. Put $\lceil a/2\rceil$ everywhere on the flexible set, reducing to the floor on a maximum disjoint family. For the lower bound partition the flexible cells into cliques of size at least three, one per strip, including one inner cell per strip if $n=2$ free. Use a single clique for $n=1$. If a site is below the floor by $h>0$, all its clique neighbors exceed the ceiling by at least $h$. This more than pays for every such deficit. The sites below the ceiling are independent and number at most $\alpha$ in the odd case. For even $a$ there is no one-unit discount. This proves the price, including the small cases of 6, 30 and 24 at one loss for $n=1$, $n=2$ based and $n=2$ free.

## Selecting after the counts arrive

The multiset specifies a connected embedded support. A puncture in every bounded face suffices by the [graph retraction](campaign54_punctures.md#sufficiency), repeated $a$ times for $a-1$ erasures. Next we bound the number of faces sharply, then show that there is a *single multiset* requiring every one of them.

## A sharp bound from two signed first moments

For a balanced walk with $n$ copies of each of $E=(1,0),N=(0,1),D=(-1,-1)$, let $V$ count visited vertices, $L$ count distinct directed edges, and $F=L-V+1$ count bounded complementary faces of the embedded support. Then

$$
 \max F=2n-\left\lceil \frac{\sqrt{8n+1}-1}2\right\rceil .
$$

The [patch construction](fiftyfour/walkfaces.py) attains it. Here is the upper bound, including walks with repeated edges. Set

$$
 d=V-n+(3n-L)=2n+1-F .
$$

It suffices to show $n\le\binom d2$.

Number the occupied horizontal rows $1,\ldots,m$ in order. They are consecutive by connectedness. In row $i$ let $v_i$ count vertices, $e_i$ count horizontal edges **with multiplicity**, and $a_i$ count distinct horizontal edges. Then $T_i=v_i-a_i\ge1$ counts horizontal components including isolated vertices. Across strip $i$ from row $i$ to $i+1$ the numbers of north and southwest traversals agree by closedness. Call each count $p_i$. Let $b_i$ count the repeated traversals there, namely $2p_i$ minus the number of distinct crossing edges.

Define $q_i$ to be the sum of the horizontal coordinates of all lower endpoints of north steps minus the same sum for southwest steps. Define $r_i$ on the upper endpoints in the **reverse** order, southwest minus north. Both sums use multiplicity. We have

$$
 q_i+r_i=p_i,\qquad e_i=q_i+r_{i-1}
$$

with fictitious strips $0,m$ carrying zeros. The first equation follows from the one-unit horizontal displacement on a southwest step. For the second, sum each vertex's outgoing minus incoming count times its horizontal coordinate over a row. The three contributions are $-e_i,q_i,r_{i-1}$. These two moment identities hold even when one moment is negative.

The lower and upper endpoint deficits satisfy

$$
 v_i-p_i\ge [q_i>0]-b_i,\qquad
 v_{i+1}-p_i\ge [r_i>0]-b_i.
$$

Indeed if $p_i<v$ on that side this is automatic. At equality with no repeats, both endpoint lists exhaust the same vertices so the corresponding moment vanishes. At equality with repeats the error allowance covers one. If $p_i>v$ then each direction repeats at least $p_i-v$ times, and $2(p_i-v)\ge 1+p_i-v$.

Consequently
$$
\begin{aligned}
 q_i-q_{i+1}
  &=p_i-e_{i+1}\le T_{i+1}-[r_i>0]+b_i,\\
 r_i-r_{i-1}
  &=p_i-e_i\le T_i-[q_i>0]+b_i.
\end{aligned}
$$

Telescope $q_i$ toward the top and $r_j$ toward the bottom. Bound $n=\sum_i p_i$ by the sum of the **positive** parts of $q_i,r_i$. For the unit part of each $T$, the two bounds count pairs $1\le i\le j\le m-1$ satisfying

$$
 (q_i>0,\ r_j\le0)\qquad\text{or}\qquad
 (q_i\le0,\ r_j>0),
$$

respectively. These conditions are disjoint, so the unit part costs at most $\binom m2$. Each extra $T_h-1$ enters at most $m-1$ sums, those for $q_i$ with $i<h$ and $r_j$ with $j\ge h$. Each $b_h$ enters at most $m$ sums, those for $q_i$ with $i\le h$ and $r_j$ with $j\ge h$.

Write $A=\sum_h(T_h-1)$ and $B=\sum_h b_h$. Both are nonnegative integers. Since $\sum a_i$ counts distinct east edges, $m+A+B=V-\sum a_i+2n-(L-\sum a_i)=d$. Hence
$$
 n\le\binom m2+(m-1)A+mB
 =\binom d2-A-\binom{A+B}2
 \le\binom d2.
$$

The sharper inequality applies separately after any permutation of the three directions. In particular any proposed support at a triangular size with maximal face count must have contiguous components on every occupied line in each lattice direction. This furnishes a control independent of the total face count.

### Equality on every triangular size

Suppose $n=\binom d2$ and the optimum is attained. Then $A=0$, so every row is a single horizontal interval. Every pair $i\le j$ above must contribute. Taking $i=j$ forces exactly one positive moment per strip. Taking all $i<j$ forces the same choice on every strip. Equality in the positive-part bound forces the other moment to be zero. Thus a repeated crossing would enter at most $m-1$ positive-part sums, missing the factor $m$ needed for equality. Hence $B=0$ and $d=m$. Equality also precludes horizontal repetitions since $q_i+r_{i-1}$ will account for all $v_i-1$ edges as follows.

If all $q_i$ are positive, telescoping gives $p_i=q_i=m-i$. Hence $e_i=m-i$ including the top row. Since $B=0$, the $p_i$ distinct north tails and southwest heads on row $i$ cannot coincide as sets. Indeed $q_i>0$ rules this out. This forces $v_i\ge m-i+1$. The row interval gives $v_i=1+a_i\le1+e_i=m-i+1$, so every row has exactly this size and no repetition. All vertices in the upper row are now endpoints of both a north and a southwest edge from this strip. Each has both lower neighbors in the lower interval, so they are exactly the available consecutive pairs there. This fixes the support up to translation. If all $r_i$ are positive the reflected argument gives $p_i=i$, $v_i=i$ and the opposite triangle. Equivalently, reverse the walk and negate both coordinates, which exchanges the two moments. Thus the maximizing **support** is a filled triangular patch, up to translation and reversal with negation. Its possible Euler orders are a separate question.

### Attainment and the number of extremal words at triangular sizes

For $n=k(k+1)/2+s$ with $0\le s\le k$, start with the directed triangles $END$ based at $(x,y)$ for $0\le y\le x<k$. The connected union has $\binom{k+2}2$ vertices and disjoint edge sets. For $s>0$ add the triangles based at $(k,j)$ with $1\le j\le s$. Their only new vertices are $(k+1,j)$ for $1\le j\le s+1$. The resulting connected graph has balanced degrees, hence an Euler tour. Subtracting the vertex count from $3n+1$ gives the asserted bound.

There is also an exact count of the **words** at $n=k(k+1)/2$. On the directed triangle $0\le y\le x\le k$ retain every allowed edge between its vertices. Let $\tau_k$ be the determinant of its outgoing Laplacian with one vertex's row and column removed. Then the number of ordered balanced words attaining the maximum face count is
$$
 6n\, 2^{\binom{k-1}2}\tau_k.
$$

To see this, fix a first edge departing the removed root. Every Euler tour with this first edge specifies a last exit at each other vertex. These exits point to a tree leading to the root, since the latest exit on any proposed cycle would strand the tour away from the root. Conversely, prescribe such a tree, order each vertex's outgoing edges with that last exit and fix the first edge at the root. Taking the next edge in each local order must stop at the root by balance. Any unused edge would leave its tail's last exit unused, propagating unused arrivals along the tree back to the root and contradicting termination. The number of trees is the displayed determinant. Expand each nonroot row as a sum of the vectors $e_v-e_w$ for its possible exits with the root coordinate omitted. A cycle makes a summand singular. A tree gives determinant one in distance order.

The free local orders contribute $(\deg^+(v)-1)!$ at each vertex, hence two per interior vertex and one elsewhere. There are $3n$ choices of first edge and two possible translated support shapes. Each ordered direction word reconstructs its rooted walk by partial sums, so after aligning the support with its representative no multiplicity remains. At $k=1,2,3,4,5$ the tree counts are $1,3,26,620,40071$. Thus the predicted counts at $n=1,3,6$ are $6,54,1872$, agreeing with the exhaustive census. At $n=10$ the formula gives 297,600 words.

For example, the word $ENNDDE$ has $(q_1,r_1)=(2,-1)$ on its lower strip. Replacing signed moments by unsigned lengths in the argument would already fail at this size.

### What winding loses even on a known extremal support

Fix one of the two triangular supports and one specified first edge. Every Euler tour traverses exactly the same embedded edges and has the same winding at every off-graph point. Even the whole list of edge multiplicities leaves exactly $2^{\binom{k-1}2}\tau_k$ orders. Thus a fixed-length supplement restoring the based word costs exactly

$$
 \binom{k-1}2+\lceil\log_2\tau_k\rceil
$$

bits with public geometry and unrestricted offline indexing. Rank the last-exit trees after a fixed vertex order and append the binary local ordering choices. A partial list of last exits is countable by the same Laplacian determinant, replacing each specified row by its one selected exit. This gives a decoder by prefix counts without enumerating all tours. It charges no time or table space. The same price holds for the cyclic order without a start because every tour has a unique rotation to the specified first edge. For $k=4$ this is 13 bits for 4,960 cyclic orders.

This is a test of [counted tree decompositions](campaign54_trees.md) in both directions. Charge the working memory and updates of the conditioned determinant while decoding the route, including the zero-count branches caused by premature cycles. Conversely take a tree chart whose projected states agree on a best score and a total count, and test the counts after fixing a single named branch. On the Euler charts each fixed last exit changes only one row of the count determinant. A prospective comparison can ask when that same local update suffices on tree charts and when several rows must change.

## Why a single known multiset can force the maximum

In the patch just constructed the $n$ original triangles contribute distinct bounded faces. The opposite triangles between them contribute $k(k-1)/2+\max(0,s-1)$ more. This accounts for the whole Euler count. For $n\ge3$ translate $(1,1)$ to the base point.

Remove the three edges of **any** one face. For an original triangle, the remaining triangles still form a connected union. The first three meet pairwise at $(1,0),(1,1),(2,1)$. The base point belongs to two of them. In each complete column $i\ge2$ add $1\le j<i$ first, then the endpoints. Every added triangle meets two earlier neighbors, also in a partial column. Thus deleting one vertex in this intersection graph preserves connectivity. The removed triangle has at least two incident neighbors left. A tour of the remainder has at least two visits to its vertices, counting distinct outgoing edges even if the visits are at one point. For an opposite triangle, each removed edge has a two-edge undirected bypass on a distinct original triangle. The remainder is again connected with visits at all three vertices. In both cases degrees remain balanced and the base point survives.

Take an Euler tour of the remainder, and insert the removed circuit at either of two such visits. The resulting directed edge necklaces differ because all edges are distinct and the insertion slots differ. Without a puncture in that face both inserted circuits contract. These witnesses have the **same prescribed counts for every tested face**. Consequently every face needs $a$ physical copies. This proves the last row of the table and its arbitrary-loss version. At $n=1$ the count-conditioned cost is zero. At $n=2$ it is zero for free and $2a$ for based, by two triangles meeting only at the origin and the face bound.

There is a separate adaptive question if each new point reveals the entire word on the enlarged set. Even then a linear worst-case number is necessary. For $n\ge4$ write $n=3d+m$, $0\le m<3$. On $E^{d+m}N^{d+m}D^{d+m}$ insert the two triangles $END,EDN$ in either order at each $(j,0)$ for $0\le j<d$. The $2d$ interiors are distinct, the counts common, and the long north run uniquely locates the base pattern in a cyclic word. Swapping one pair becomes invisible without both its points, so **each** history requires at least $2d$ locations. This lower bound does not establish exact adaptive depth.

## Replay

The first-step symmetry multiplies each count starting with east by three. The complete [scan](../artifacts/campaign54/walkfaces.json) through seven gives maxima $1,2,4,5,7,9,10$. It retains histograms and witnesses. Python separately groups edge multisets and reads the inner words through four, removes each single site and pair through three, counts disjoint footprints through twelve, and constructs the two tours for every required face through 45.

The [moment and determinant replay](fiftyfour/walkorders.py) checks every row inequality through four and the patches through 150. It counts extremal words at the first ten triangular sizes and realizes the prefix decoder through $k=4$. The [data](../artifacts/campaign54/walkorders.json) give positive and zero branches separately. Every decoded tour is checked for length, closure and uniqueness. Determinants of size $t$ in a last-exit query are bounded by $3^t$ by expansion over choices. A plain implementation may recompute a determinant per candidate exit. Charging the arithmetic accesses remains an open refinement.

The [interactive comparison](campaign54_walkfaces.html) covers all 368 selectable faces for $3\le n\le21$. Open the page locally. Select any face, compare the two tours and remove the marker to see their common contraction. The optional [interface check](fiftyfour/check_walkfaces.cjs) runs with `node composition/fiftyfour/check_walkfaces.cjs` at repository root. It exercises each selection and verifies counts, distinct cyclic orders and agreement after deleting the indicated circuit.
