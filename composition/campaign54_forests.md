# Campaign LIV · When can a name split without saving a color?

[Six-name control](campaign53_decisions.md#colours-after-equality-contraction) · [Labelled enumeration](../artifacts/campaign54/sevennames.json) · [Every prescribed forest up to renaming](../artifacts/campaign54/baretrees.json) · [Tests](../test_composition54_forests.py)

Take $n$ labelled names. The first $p$ have distinct prescribed colors, with $p=2$ or 3. Their clique is free and permanent. A paid pair can demand equality or inequality. Ask for specifications feasible with four colors, infeasible with three and feasible with three after freeing *any* paid pair. Every coloring with the old clique can be renamed to respect the prescribed colors.

## Seven names

| Fixed names | Paid equalities | Maximum paid size | Labelled specifications there | Prescribed forests attaining it / candidates |
| --- | ---: | ---: | ---: | ---: |
| 2 | 0 | 11 | 600 | 1 / 1 |
| 2 | 1 | 10 | 7,200 | 20 / 20 |
| 2 | 2 | 8 | 4,680 | 165 / 185 |
| 2 | 3 | 8 | 21,840 | 980 / 1,000 |
| 3 | 0 | 9 | 312 | 1 / 1 |
| 3 | 1 | 8 | 1,296 | 18 / 18 |
| 3 | 2 | 7 | 2,808 | 141 / 141 |
| 3 | 3 | 6 | 1,344 | 364 / 574 |

Candidates are all forests with distinct old components. More than three equalities cannot leave four vertices. For a fixed edge, the twenty two-edge misses attach a different fresh vertex to each old endpoint. Their best size is seven. With three equalities the twenty misses are exactly stars centered at an old vertex with three fresh leaves. They have no minimal lift. For a fixed triangle and three equalities every nonsingleton component containing an old name must be a path ending at that name. This condition suffices and the 210 other forests fail outright.

To see why, contract equalities. There can be no cycle or parallel paid inequality, including a duplicate of a permanent edge. A vertex-minimal four-chromatic subgraph of the quotient, then minimized by edge deletion, contains **all** the paid inequalities. At four contracted vertices it is a clique. An old vertex then has $4-p$ paid incidences available for attaching leaves. A fresh vertex has three. At five vertices the only core is again a four-clique. To attain eight with $p=2$ and two equalities, one old vertex must lie outside the core and can carry no equality. The [prescribed-forest calculation](fiftyfour/baretrees.py) checks leaf counts on every labelled candidate against individual deletions.

There are two seven-vertex ordinary critical cores. In the following convention pair $(i,j)$, $i<j$, occurs in increasing $j$, then increasing $i$, first pair most significant. The eleven-edge core has code 1985287, the twelve-edge core 2052871. For the **fixed edge**, 480 maximizers use it in the twelve-edge core. The other 120 add the permanent edge to an eleven-edge core and retain every paid deletion. For the **fixed triangle**, 96 use the twelve-edge core with all three permanent edges, 72 use the eleven-edge core with two and 144 use the six-vertex wheel with one. In the last case the remaining old name belongs to the free clique alone.

[Direct construction](fiftyfour/sevennames.py) generates every labelled partition with separate old vertices, every tree in each block, every minimal quotient and every endpoint choice for each paid edge. The quotient test starts with all valid three-color assignments and takes downward closure in the Boolean lattice of inequalities. For $p=2$ there are 95,299 candidate expansions and 40,769 pass. For $p=3$ there are 18,591 and 7,127 pass. Prefix and suffix intersections of actual assignment sets certify each deletion. The archive stores one coloring index and the number of choices for all 9,408 deletions at the two maxima. Decode the index as $7-p$ base-three digits in fresh-name order. The same check recovers all 48 six-name wheel masks and 432 deletions.

## A local product for arbitrary expansion sizes

Fix the contracted graph $Q$ with every paid edge critical. For each vertex $v$ give its incident paid edges distinct labels. When expanding $v$, take a tree on its assigned names and place each of these labels at one tree vertex. Permanent incidences go to the actual old name. Deleting a paid inequality still deletes its quotient edge. Deleting an equality splits just this tree. Thus an expansion succeeds **exactly** when each tree edge partitions its incident labels into two sets for which splitting the corresponding vertex permits three colors. This criterion is independent across vertices, even though each paid edge has two endpoint choices. It is the same cut principle as in [counted trees](campaign54_centroid.md), with admissible terminal sets supplied here by a coloring test.

Root the tree at the old name when present and otherwise at one prescribed name. A cut is addressed by the labels away from the root. The empty set always fails. For $m>0$ the full set can succeed only at an old vertex, precisely when removing its old-clique edges suffices. Indeed the isolated old copy has at most two neighbors and can be put back. Call such a root optional. A nontrivial split with paid incidences on both sides always succeeds when the total degree is at most five. Choose a paid edge on a side of size at most two. Color after deleting that edge. Keep the vertex color for the other side, then color the small side by avoiding at most two neighbor colors.

When every mixed split works, it suffices to hit all leaves by paid incidences except an optional old leaf. For a fixed tree this is inclusion–exclusion on its required leaves. Summed over all trees on a specified set of $t\ge2$ labels the factor is

$$
\sum_{j=0}^{t-\epsilon}(-1)^j\binom{t-\epsilon}{j}(t-j)^{m+t-2},
$$

with $\epsilon=1$ for an optional root. In the Prüfer word of length $t-2$, precisely the leaves are absent. Append the $m$ endpoint choices and require all mandatory letters to occur. A singleton has factor one.

For general admissible cut sets $\mathcal A$, use $F_1(M)=1$ and

$$
F_t(M)=\sum_{b=1}^{t-1}b\binom{t-2}{b-1}
 \sum_{\substack{S\subseteq M\\S\in\mathcal A}}
 F_b(S)F_{t-b}(M\setminus S).
$$

Take the child subtree containing the least nonroot name, choose its other $b-1$ names and the endpoint connecting back to the root. Use the *original* admissibility test, including all paid labels outside the current subtree. The remainder is again rooted and the decomposition is unique. This gives an all-size count for any given quotient. At fixed tree sizes $t_v$, with $h$ additional isolated fresh names, multiply the factors and weight by

$$
\frac{p!(n-p)!}{|\operatorname{Aut}(Q;\mathrm{old})|\,h!\prod_v (t_v-\mathbf1_{v\ \mathrm{old}})!}.
$$

Here $Q$ omits isolated fresh vertices. Sum over size assignments on a representative. The automorphisms preserve the old set, which can be assigned its actual labels in $p!$ ways. Assigning disjoint nonempty name sets makes this action free.

## The first failed mixed split

The computed leaf criterion holds for all contracted sizes through eight. At nine, 19 types with a fixed edge and six with a fixed triangle each have a forbidden mixed split. [Small witness and infinite extension](../artifacts/campaign54/rainbow.json). Take the fixed edge $01$ and graph code 40240945452. Remove vertex 2. Its former neighbors are $A=\{3,6,7\}$ and $B=\{4,5,8\}$. Among all 96 three-colorings of the remainder the pair of color counts on $A,B$ is $(2,3)$ 24 times, $(3,2)$ 24 times and $(3,3)$ 48 times. One side always uses all three colors. The corresponding split still needs four. At tree size two the naïve 62 placements reduce to 60, at size three 1,806 reduce to 1,728. For all ten-name specifications together the leaf test alone would overcount by 1,370,880 at $p=2$ and 166,320 at $p=3$.

This failure persists at unbounded graph size. Replace edge $xy=34$ by edges $xa,xb,ab,ca,cb,cy$ on three fresh vertices. Under three colors the two triangles force $x=c$, giving exactly the old external constraint. Deleting any one of the six new edges permits $x=y$. For deletion of $cy$ use $c=x$. For deletion of $ab$ give $a,b$ a common color distinct from $x,c$. For deletion of one cross edge use its missing adjacency to repeat the incident terminal's color, then put the third color on the remaining vertex. A three-coloring after deleting $xy$ extends in every case. Deletions elsewhere still lift and the obstruction at vertex 2 is unchanged. Iterate on $cy$. [Literal checks](fiftyfour/rainbow.py) run through 24 vertices.

## Completeness and range

[Core generator](fiftyfour/cores.cpp) · [Anchoring and split tests](fiftyfour/anchors.cpp) · [Expansion](fiftyfour/_anchors.py) · [Full size and equality census](../artifacts/campaign54/forests.json)

Generate minimum degree at least three, since a smaller degree always permits reinsertion. Sort degrees decreasing and try all compatible rows in the upper triangle of the adjacency matrix. In equal degree classes take a labelling with lexicographically greatest adjacency rows. Among later vertices of equal degree and identical earlier incidences, neighbors of the current row must then come first. Comparing two tied rows, their earliest differing entry outside the two names must favor the earlier row by the same transposition. The degree bound on the first $k$ names counts at most $k(k-1)$ internal incidences and $\min(d_i,k)$ from each remaining name. A four-clique in a larger graph is forbidden. Comparable open neighborhoods allow a deleted vertex to copy the other's color. Check three-colorability and all edge deletions, then canonicalize within degree blocks. [Ordinary critical types](../artifacts/campaign54/cores.json) at sizes 4 through 11 number $1,0,1,2,5,21,150,1221$.

Try every placement of the permanent clique on a core and extra old vertices. Every vertex outside a core can have only free edges. Check each paid deletion again. Canonicalize the resulting graph with the old set distinguished before expanding, since duplicate generation paths must be counted just once. The old-edge subsets completing each critical core are also checked directly. In this range each resulting graph has just one minimal such subset. An [independent packed subset test](../artifacts/campaign54/specbits.json) on eight names agrees across $2^{28},2^{27},2^{25}$ graphs without anchors, with a fixed edge and with a fixed triangle.

The unrestricted paid maxima at sizes 8 through 11 are respectively $13,15,19,21$ and $11,13,17,19$. None uses an equality. The five-name fixed-edge tie shows why checking this is necessary. For the next step characterize the local forbidden bipartitions by the colorings of the punctured graph, and test whether the minimum subset of permanent edges completing a critical core must always be unique for three old names. The seven-name solution and the product formula require no such uniqueness assumption.
