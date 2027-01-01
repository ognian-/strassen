# LXI · When three quarters of a right angle are necessary

[Circle problem](campaign61_transport_angle.md) · [Prediction](sixtyone/transport.md) · [Checks](sixtyone/transport_angle.py)

Here we vary the pattern of conflicts, keeping the same cubical transport question. This is a generalization of the [real four-control installation](campaign61_transport.md). In particular a five-cycle of conflicts is **not** a five-control diagonal law of that installation. It is an honest transport test. Give each control its own binary tensor factor. On flipping $i$ toggle its bit and multiply by $(-1)^{\sum_{j<i,\,ij\in G}x_j}$ on the binary basis vector $x$. These real signed permutations square to one. Each pair commutes or anticommutes exactly as prescribed by the graph $G$.

Write $\theta_i(x)$ for the oriented correction, in units of $\pi$, at the cube vertex $x$ on flipping bit $i$. Use $x^i$ for the result, so $\theta_i(x^i)=-\theta_i(x)$. Denote the minimum largest absolute correction by $r(G)$. For any trial bound $r<1/2$, the square sum is fixed up to sign.
\[
 s_{ij}(x)=\theta_i(x)+\theta_j(x^i)-\theta_i(x^j)-\theta_j(x)
 \in
 \begin{cases}
 \{-1,1\},& ij\in G,\\
 \{0\},&ij\notin G .
 \end{cases}
\]
Indeed the parity is prescribed, and the magnitude is less than two. Conversely these equations suffice by reduction of a cube word by adjacent swaps and cancellations. If $s_{ij}=1$ then $\theta_i(x)-\theta_j(x)\ge1-2r$.

## The first two thresholds

An empty graph needs no correction. Otherwise $r(G)\ge 1/4$. For **any** graph, $r(G)<1/3$ holds exactly for disjoint unions of complete bipartite components and isolated vertices. If there is an edge, the optimum in this class is $1/4$.

In fact if $s_{ij}=1$ each oriented term is positive as $1-3r>0$. At each cube vertex the two shores of any connected component containing an edge therefore have fixed opposite signs. Flipping any of its coordinates reverses the signs of the whole component by antisymmetry on the flipped edge and connectivity. A missing pair across shores would then have four nonzero terms of like sign in its sum, impossible. Conversely take turns of size $1/4$ on each of the two shores, with opposite signs multiplied by the parity sign of the whole component. Give isolated axes zero. The equations hold exactly.

**Below $3/8$ when there are no triangles or four-cycles.** For such a graph the following condition is necessary and sufficient on each connected component.

* It has a bipartition with one distinguished side $B$. Each vertex on $B$ has degree at most two **or** has at most one neighbor of degree at least two.

The two sides may be exchanged independently on different components. Whenever this holds, $1/3$ suffices. Together with the previous test this gives the exact answer everywhere strictly below $3/8$ in this family. For instance every path on at least four vertices and every chordless even cycle of length at least six has price $1/3$. A pair of adjacent high-degree vertices with many private leaves also costs $1/3$. Simply imposing degree two on an entire shore would fail on that tree.

### Sufficient turns from an acyclic orientation

For any graph orient its edges acyclically. Count the directed paths ending at $i$, including the stationary one, by $p_i=1+\sum_{j\to i}p_j$. Write $P=\max p_i$ and $t_i=p_i/(2P)$. Put
\[
 \chi_i(x)=(-1)^{x_i+\sum_{i\to j}x_j},\qquad
 \theta_i(x)=(1/2-t_i)\chi_i(x)-\sum_{j\to i}t_j\chi_j(x).
\]
Each character gives the same coefficient on all its leaves. On the square $i\to j$ only the character of $i$ contributes to the difference between the two coefficients on a support containing both, giving $s_{ij}=\chi_i$. All other pairs have zero sum. Every correction has absolute value at most
\[
                         1/2-1/(2P) .
\]
This construction counts **directed paths**, not just height. A path of two edges contributes three at its end.

With the stated bipartition call the other shore $A$. Direct edges of nonleaves on $A$ towards $B$. Direct edges of leaves on $A$ away from $B$. Then $p\le3$ on $B$, and a vertex on $B$ with any outgoing edge has $p\le2$. Thus $P\le3$ everywhere.

### Why the square law forces an orientation

Here assume there are no triangles or four-cycles. Expand the edge turns on the Boolean cube,
\[
                 \theta_i(x)=\sum_{S\ni i} c_{iS}(-1)^{\sum_{a\in S}x_a}.
\]
Antisymmetry explains the support restriction. On the $ij$ square the coefficient on $S\supseteq\{i,j\}$ is $2(c_{iS}-c_{jS})$, and all others vanish. For every nonedge these two numbers must be equal. Thus any support contributing to a square has disconnected complement graph on $S$. Its induced graph is a star, possibly a single edge. Indeed all cross pairs between complement components are edges. Three components make a triangle, two nonsingleton components make a four-cycle, and an edge within the leaves makes a triangle. The leaf coefficients are equal. A nonzero difference contributes on **every** edge of this star.

For each conflict $ij$ the function $(-1)^{x_i+x_j}s_{ij}$ is therefore a constant plus a function of the other neighbors of $i$ and a function of the other neighbors of $j$. Their input sets are disjoint. Since it takes only two values, at most one of the two functions varies. Two nonconstant summands on independent arguments would give at least three sums. Orient the edge **from** the varying side. Choose either direction for a constant. We do not assume acyclicity here. For an arrow $i\to j$, $s_{ij}$ depends only on the bit of $i$ and those of its outgoing neighbors and reverses sign on flipping either endpoint. Indeed every nonsingleton star term involving an additional leaf $k$ contributes also on $ik$, forcing $i\to k$.

### Two ways of forcing three units of circulation

Suppose $r<3/8$.

1. Two adjacent vertices of degree at least two cannot both have incoming edges. If $i\to j$ joins such vertices, take $k\to i$ and a neighbor $l\ne i$ of $j$. The four form an induced path. Arrange
   \[
                   s_{ki}=s_{ij}=s_{jl}=1
   \]
   at one cube vertex. First choose $s_{ij}$ by flipping $i$ if needed. The bit of $k$ is absent there because $k$ is incoming at $i$, and $l$ is not adjacent to $i$. Flipping $k,l$ independently controls the outer signs because neither lies in the support of the opposite outer edge. The three corner differences now give $\theta_k-\theta_l\ge3(1-2r)>2r$, impossible.
2. A vertex $j$ of degree at least three cannot have two incoming edges. Take $a\to j$, $b\to j$ and a third incident pair $jc$. Follow the three successive toggles $a,c,b$ and take the strip of their three squares with direction $j$. Choose the initial vertex so that
   \[
                    s_{ja}(x)=s_{jc}(x^a)=s_{jb}(x^{ac})=1 .
   \]
   The first and last signs depend on their private endpoint bits $a,b$ respectively and neither depends on the other or on $c$. The middle sign is independent of both $a,b$ since they are incoming at $j$ and are not neighbors of $c$. Each of the three signs reverses on its private bit. Summing cancels both internal edges. The remaining eight oriented turns cannot sum to three.

In the connected subgraph on vertices of degree at least two (when nonempty), every edge therefore joins a source to a nonsource. Put the sources on $A$, the nonsources on $B$ and attach each leaf on its required opposite shore. That subgraph is connected because paths between its vertices have no internal leaves. The second prohibition gives the claimed condition on $B$, since every neighbor of degree at least two of a nonsource is a source. Singletons and isolated edges pose no restriction. This proves necessity.

## An odd cycle pays the triangle price

Every nonbipartite graph has $r(G)\ge 3/8$. Restrict to a shortest odd cycle. It is induced. A triangle uses the [complete-graph bound](campaign61_transport_angle.md), and every longer case uses the preceding proof. For a chordless cycle of length $2m+1$ the bound is sharp. Use alternating sources and sinks around the cycle of length $2m$ and subdivide one directed edge, keeping direction. In the case $m=1$ use two parallel arrows before subdivision. Now $P=4$ and the path construction suffices.

This resolves the forecast on five conflicts and shows why just bounding cliques fails. Every proper induced subgraph of a chordless odd cycle of length at least five permits $1/3$, while the whole graph requires $3/8$. A radial obstruction with no small witness among the directions can still be certified locally on the **chambers** once the possible dependence of the square signs is known. The distinction between missing measurements and missing *compatibility* returns here via the Fourier coefficients. The [next comparison](campaign61_transport_twins.md) resolves the threshold with four-cycles. The general gap between an acyclic construction and an arbitrary correction remains open.
