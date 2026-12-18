# Campaign VIII · Extra sums and two centres in Walsh circuits

**18 December 2026** · [Main report and reproduction](campaign8.md) · [VII controls](campaign7_walsh.md) · [Tree model](campaign7_plan.md)

**Four sixteen-point placements cost exactly 57 operations each before restoring scale.** A lower bound from two disjoint regions of the legal graph suggested how to build the circuits. Solving each group of eight terminals on the original graph and joining the paths attains the bound. The previous best direct plan cost 65. Two eight-point cores with a butterfly stage still give 56. At eight points, adding one extra signed sum sometimes helps a fixed placement, but neither extension ties the best ordinary tree.

## 1. What a change on the tree costs

Use the ordered Sylvester matrix $H_n(i,j)=(-1)^{\operatorname{popcount}(i\mathbin{\&}j)}$. Sign and permutation wiring are free. Charge one for each binary addition or subtraction, halving and doubling. A core returns $H_n/2$. Add $n$ doublings for full outputs. The experiment keeps VII's targets of 19 core operations at eight points and 53 at sixteen.

Choose a leaf order $\pi$ and initial signs $z$. For inputs $a_j$, set $u_i=(-1)^{z_i}a_{\pi(i)}$. A state with sign mask $x$ represents
$$
v_x=\tfrac12\sum_i (-1)^{x_i}u_i.
$$
Complementing the mask only negates the wire, so use the smaller representative. The $n$ required states are a translate by $z$ of the ordered row masks modulo complement. Store the ordinary clade sums on the input tree and halve the root. This costs $n$ and supplies $v_0$.

A saved sum has support mask $m$ and negative bits $p\subseteq m$. Its cost-one edge at $x$ is legal exactly when $x\mathbin{\&}m$ equals $p$ or $m\mathbin{\oplus}p$. Subtract or add that sum to get $v_{x\oplus m}$ up to sign. This restriction keeps every intermediate coefficient at the required half magnitude. A path is a sequence of state changes. Branching paths share their prefixes. After removing redundant cycles, the minimum number of changes is the minimum size of a tree connecting the initial and required states, with other states allowed as Steiner vertices.

We tested two separate extensions.

* **One extra sum.** Choose disjoint proper clades $a,b$ with nonfull union. Store $S_a+S_b$ or $S_a-S_b$ for one addition. Omit a positive sum already present. The clades used for the operands are disjoint, while the new support can cross existing branches. The sum is paid even if never used.
* **Two centres.** Choose $y\ne0$ up to complement and build the second orientation of the same input tree. Reuse a clade up to sign if $y$ is constant there. Pay one addition on each mixed internal clade, including the root, and one halving. Both $v_0$ and $v_y$ are now available. Identify them in the legal graph. A tree at the contracted root expands to a forest supplied by these two wires. Each restored edge remembers which source it actually used.

The root sums have full support and give no new change up to sign. The [emitter](eight/legal.py) builds every charged setup gate, follows legal edges and restores the ordered outputs. [Exact dyadic replay](six/walsh.py) checks every basis vector and the involution $H_n^2=nI$. Archive field `dead` counts wires outside the live slice. The setup charge is always retained in these comparisons. The four optimality witnesses below have no unused wires.

## 2. Eight points

[Enumerate](eight/legal.py) all 23 unordered rooted full binary tree shapes. At each shape use all 480 [placements in VII order](seven/geometry.py), from 30 linear row spaces and 16 cosets of each. There are 2,642 extra-sum choices across shapes and $23\cdot127=2,921$ two-centre choices. We do not quotient by any further automorphisms.

### Excluding both 19 and 20

The [threshold solver](eight/legal.cpp) checks both budgets separately on all 2,670,240 placements. For the 19-operation target the first successful exclusions are

| Extension | Too many terminals | Forced tour | Missing median | Exhausted connecting sets | Total |
|---|---:|---:|---:|---:|---:|
| One extra sum | 0 | 1,267,736 | 176 | 248 | 1,268,160 |
| Two centres | 1,345,884 | 56,196 | 0 | 0 | 1,402,080 |

There were **zero** hits at 19 and **zero** at 20. The ordinary balanced tree still has a 20-operation core. These are exclusions for the two specified setup policies. A program allowed to drop unused setup gates, mix trees, chain new sums or use arbitrary linear forms has a different search space.

For completeness let $B$ be the remaining budget for changes and $T$ the distinct terminals including the contracted root.

1. A connecting tree needs at least $|T|-1$ edges.
2. Double a connecting tree of length $L$ and shortcut the walk to a tour on the terminals. One can first traverse the tree path from any $i$ to any $j$, deferring intermediate terminals to their later visits. This gives a tour with edge $ij$ of length at most $2L-\ell_{ij}+d_{ij}$, where $\ell$ is tree distance and $d$ graph distance. Deleting $i$ leaves a spanning path. Thus a forced tour costs at least
$$
\operatorname{MST}(T\setminus\{i\})+d_{ij}+\min_{k\ne i,j}d_{ik}.
$$
Any value above $2B$ excludes the budget.
3. Equality forces $\ell_{ij}=d_{ij}$. Three such pairs in a triangle need a common tree median. At some graph vertex the sum of distances to the triple must be half the perimeter. Scan all legal states.
4. The remaining tree may use at most $B+1-|T|$ additional vertices. In a disconnected induced set, each component must acquire a neighbour from its exterior frontier. Branch on every vertex of a smallest frontier. Connectedness suffices because the induced set contains a spanning tree. Exhausting the budget proves failure.

### Exact prices and the usefulness of extra sums

For shape indices 0, 10 and 22 we also solved all 480 placements with each of four extra sums $(a,b,\pm)=(1,2,-),(1,16,-),(2,8,-),(1,16,+)$ and four second masks $y=1,5,7,17$. Masks refer to leaf positions, with the low bit first. For each of these **11,520** prices a terminal-subset dynamic program combines two smaller subtrees at a vertex and then propagates by shortest paths. Both threshold decisions agree throughout. The [archive](../artifacts/campaign8/legal.json) stores prices, differences from the corresponding VII placements and ordered programs.

| Fixed placement relative to VII | One extra sum | Two centres |
|---|---:|---:|
| Cheaper by one | 12 | 0 |
| Same price | 3,134 | 4 |
| More expensive | 2,614 | 5,756 |

For example take the balanced tree in order $(0,1,2,4,7,3,5,6)$. At $z=5$, adding the sum of leaf positions 0 and 4 reduces the core from 25 to 24. At $z=10$ their difference gives another 25 to 24 reduction. Both pay nine setup operations and fifteen changes. Both programs use every wire. These local gains explain how a support crossing a branch can repay its cost even though reordering the unextended tree gives a cheaper global result.

### What equal margins hide

For each placement let $A_{ij}=1$ if first neighbour $j$ of the contracted root lies on a shortest path to output $i$. Use the actual ordered outputs and sorted neighbour masks. Compare placements **within the same configuration**. In the sorted comparison require equal multisets of (root distance, row degree) pairs and equal multisets of column loads. The labelled comparison requires entrywise equality of the three vectors. These conditions do not force equality of $A$.

Prefer smaller sums of distances from each output to its nearest other output or the root. Separately prefer larger $\operatorname{tr}((AA^\top)^2)$, which measures concentration of shared first steps. There were 104,516 matching pairs with sorted margins and 5,750 with labelled margins, including equal-cost pairs. The table scores only unequal costs. A tie means the score failed to distinguish them.

| Margins | Score | Correct | Reversed | Tied |
|---|---|---:|---:|---:|
| Sorted | Nearest | 4,372 | 912 | 14,032 |
| Sorted | Gram | 996 | 2,960 | 15,360 |
| Labelled | Nearest | 132 | 0 | 48 |
| Labelled | Gram | 120 | 0 | 60 |

For shape 10 with $(1,16,+)$, placements 129 and 257 have identical labelled margins and nearest score 19. Their Gram values are 133 and 137 and their costs are 25 and 24. Yet for shape 0 with $(2,8,-)$, placements 233 and 329 have identical labelled margins, nearest 19 and Gram 156, with costs 24 and 25. Indices start at zero. **Even both scores together miss some useful connectivity.** The 180 unequal labelled comparisons reuse placements. Zero observed reversals in that small group is weak evidence for a new ranking rule.


## 3. Sixteen points

The [sixteen-point run](eight/sixteen.py) fixes the balanced tree in natural column order. Each of eight extensions has 2,048 cosets. Every additional change has support confined to one half of the inputs. Compute oriented legal distances on the two halves, allowing the entire half to flip. Sum the two distances and minimize over common final orientation to get the uncontracted metric $d$. For a second centre set $r(x)=\min(d(0,x),d(y,x))$. After contraction the distance is $\min(d(x,v),r(x)+r(v))$, since any shortest path uses the merged source at most once.

**All 16,384 placements exclude 53 core operations.** The plain doubled-tree bound of VII, deleting the root and adding its two cheapest edges, excludes 15,792. The [prescribed tour with potentials](seven/tours.py) excludes another 588. Reweight edge $ij$ by $8d_{ij}+g_i+g_j$. After deleting one endpoint, calculate the minimum spanning tree and add the forced edge and the cheapest other incident edge. Subtract $2\sum_i g_i$ since the desired tour has degree two everywhere. A value above $16B$ excludes $B$ changes. The [archive](../artifacts/campaign8/sixteen.json) stores each pair, the integer potentials and the bound in eighths. The tests recompute them with Kruskal's algorithm. Four placements survive both the tour and median checks.

| Extension | Setup | Survive plain bound | Closed by prescribed tour | Closed by regions | Best greedy core | Best replayed core |
|---|---:|---:|---:|---:|---:|---:|
| $(1,16,+)$ | 17 | 84 | 84 | 0 | 66 | 66 |
| $(3,48,+)$ | 17 | 60 | 60 | 0 | 63 | 63 |
| $(1,16,-)$ | 17 | 76 | 76 | 0 | 66 | 66 |
| $(3,48,-)$ | 17 | 60 | 60 | 0 | 64 | 64 |
| $y=1$ | 21 | 0 | 0 | 0 | 68 | 68 |
| $y=5$ | 22 | 104 | 104 | 0 | 64 | 64 |
| $y=85$ | 25 | 208 | 204 | 4 | 60 | **57** |
| $y=257$ | 24 | 0 | 0 | 0 | 67 | 67 |

For each row try nearest attachment on 32 placements, prioritizing the four unresolved ones and then increasing plain bound and centre mask. Attach the closest pending target to any available state along a shortest legal path. All 256 schedules pass ordered replay. The best greedy schedule has $y=85,z=51$. The archive's `tested` histogram includes these greedy runs only. The extra exact schedules are recorded with their region proofs.

### Separating terminal groups gives a sharp bound

The survivors have second centre mask $85$ and initial sign masks $1331,1340,1382,1385$. In each case sort the 16 normalized Walsh row masks **before** XOR with $z$. Split them into the first eight and last eight and then translate to obtain two terminal groups $T_0,T_1$. With contracted root $o$ and graph distance $D$, take the open regions

$$
R_i=\bigcup_{t\in T_i}\{v\mid D(v,t)<D(t,o)\}.
$$

Each region contains 7,016 vertices. Neither contains the root. The [graph solver](eight/regions.cpp) checks vertex disjointness and the absence of an edge from one region to the other. There is also a metric explanation. Every cross-group pair satisfies $D(t,u)=D(t,o)+D(o,u)$. If two open balls shared a vertex or were joined by an edge, integrality would give a strictly shorter path between those terminals.

Collapse the exterior of $R_i$ to one sink. Any global connecting tree projects to a connected subgraph spanning the sink and $T_i$. Only edges touching $R_i$ are charged. Disjointness and the absence of a cross edge ensure that no edge is charged to both groups. Thus the two local minima **add** to a lower bound. Free movement anywhere in the collapsed exterior makes each subproblem a relaxation.

For each group the subset solver computes $F(S,v)$, the minimum number of edges connecting $v$ and a nonempty terminal subset $S$. Use graph distance for a singleton. For larger sets, combine two proper complementary subsets at a common vertex and propagate the minimum to every possible root by shortest paths. Cutting a tree at its first branch, or at a terminal on the initial path, proves completeness. At the sink the two costs are **16 and 16** in each placement.

To check attainability, run the subset solver again for each group on the **full contracted graph** with 32,767 vertices and trace back from the actual source. Each group again costs 16. Expand the two initial wires, recover the signed sum on every edge and concatenate the two gate sequences. No paid gate is unused. The second centre needs eight mixed internal sums and a halving in addition to the first centre's 16 gates. In all four placements we obtain
$$
16+8+1+16+16=\mathbf{57}
$$
before restoring scale, or **73** for the ordered full transform. The equality between relaxed and realizable costs is a computed result for these placements. It need not hold for arbitrary separated regions.

| Construction | Half-scale core | Ordered full map |
|---|---:|---:|
| VII best direct tree | 65 | 81 |
| VIII two centres, separated groups | 57 | 73 |
| Two eight-point cores plus a butterfly stage | 56 | 72 |
| Ordinary four-stage butterfly | — | **64** |

The best core cost across these eight families lies between **54 and 57** inclusive. The four exact optima do not settle every placement. A useful next test is a stored sum with support in both halves. It would break the current distance factorization and could let a shared path cross the separating regions. Recompute the metric and check separation afresh before adding any regional bounds.
