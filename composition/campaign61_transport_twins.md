# LXI · Which incidence patterns admit turns below $3\pi/8$?

[Circle measurement](campaign61_transport_angle.md) · [Sparse proof and notation](campaign61_transport_sparse.md) · [Physical controls](campaign61_transport.md) · [Prediction](sixtyone/transport_twins.md)

Use the signed cube of the sparse comparison. The vertices of a finite simple graph $G$ are the directions. A conflict requires odd circulation on its squares in units of $\pi$, a nonconflict even circulation. The price $r(G)$ is the least possible largest absolute turn on an edge. Angles are reduced modulo two, with antisymmetry under reversing an edge. This is a question about a prescribed mask. Only some masks arise from the four-control octonion installation.

**Theorem.** Identify directions with identical **open** neighborhoods, taking one representative of each class. Let $H$ be the resulting graph. Then $r(G)=r(H)$ and
\[
 \boxed{\quad r(G)<3/8\quad\Longleftrightarrow\quad
 \text{each component of }H\text{ is bipartite with one shore of maximum degree at most two.}\quad}
\]
The shore can be chosen independently in each component. An isolated vertex qualifies. The exact price is zero for no conflicts, $1/4$ for a nonempty disjoint union of complete bipartite components and isolates, and $1/3$ for all other graphs satisfying the test. Every failure costs at least $3/8$.

This gives an incidence description. On the other shore take the objects. Every degree-two vertex of the distinguished shore represents an unordered pair of objects and every degree-one vertex marks a singleton. No repeated pair or repeated singleton remains. Conversely every such incidence graph works, even after replacing directions by arbitrary nonempty classes of indistinguishable copies. This description uses open neighborhoods in the conflict graph, independently of any marking on individual physical copies.

## Folding the controls

The classes are independent sets. Between two classes the conflicts form a complete bipartite graph or are absent. Distinct classes still have distinct neighborhoods after reduction, since an original neighborhood is the union of the neighboring classes. Fixing every bit except one per class exhibits a cube for $H$ inside the cube for $G$. This gives the lower bound. More generally the price cannot increase on taking an induced subgraph.

For the other direction, at a chamber $x$ take the parity vector
\[
                 y_C=\sum_{i\in C}x_i\bmod 2 .
\]
On flipping any $i\in C$ use the turn of direction $C$ at $y$. Its reverse has the opposite angle. A square on two distinct classes goes to the corresponding square in the smaller cube. A square inside one class collapses onto a single edge traversed twice each way. Thus the original square requirements hold. This also applies with just the real sign corrections allowed. For disjoint components one can ignore the other bits when assigning any component's turns, so their largest-angle price combines by maximum.

In terms of the [signed basis construction](campaign61_transport_sparse.md), order the directions by class. The sign of a flip then depends on earlier class parities alone. Permuting this normal order changes the sign convention by a vertex gauge, since a swap of two conflicting labels $i,j$ contributes the change of the binary function $x_ix_j$. Parity can therefore be derived from the transport. An arbitrary external equality of the observed scalars would give no such reason for identifying their directions.

## Two six-direction obstructions

Take the conflict cycle $i,j,k,l,i$. Add $u$ adjacent to $i$ and $v$ adjacent to $j$. Allow the extra edge $uv$ or leave it absent. There are no other edges. These two graphs both have price **exactly $3/8$**. For the upper bound orient all edges from $\{i,k,v\}$ toward $\{j,l,u\}$. The [directed path bound](campaign61_transport_sparse.md#sufficient-turns-from-an-acyclic-orientation) has $P=4$.

For necessity suppose $r<3/8$. Use the actual real representatives of the turns in $[-r,r]$ and the real square sums $s_{ij}$ of the sparse proof. For a conflict they equal $\pm1$ and for a nonconflict they equal zero. A sign changes when either endpoint bit flips. We need three constraints.

1. **Every conflict four-cycle is balanced at each chamber.** Three equal signs in cyclic order would give three successive corner inequalities. For instance $s_{ij}=s_{jk}=s_{kl}=1$ implies $\theta_i-\theta_l\ge3(1-2r)>2r$. Reverse the direction for three negative signs. Any three of the four positions are consecutive around the cycle. Thus
   \[
                         s_{ij}+s_{jk}+s_{kl}+s_{li}=0 .             \tag{1}
   \]
   This identity is in the direction graph at a single chamber. It is stronger than the original parity condition on a square of the state cube.
2. **The sums are closed.** Write $\Delta_i f(x)=f(x)-f(x^i)$. Then $s_{ij}=\Delta_j\theta_i-\Delta_i\theta_j$. In particular
   \[
                \Delta_k s_{ij}=\Delta_j s_{ik}\qquad
                   \text{whenever }jk\text{ is a nonedge}.          \tag{2}
   \]
   This follows by subtraction since all bit differences commute.
3. **A character giving a nonzero coefficient in $s_{ij}$ contains $i,j$ and induces a complete bipartite graph on its support.** As in the [sparse argument](campaign61_transport_sparse.md#why-the-square-law-forces-an-orientation), write the coefficient of $\chi_S(x)=(-1)^{\sum_{a\in S}x_a}$ in $\theta_i$ as $c_{iS}$. Only sets containing $i$ occur by antisymmetry. The coefficient in $s_{ij}$ is zero unless both endpoints occur and then equals $2(c_{iS}-c_{jS})$. On nonedges the two coefficients agree. In these bipartite graphs this means all vertices in the support on either shore share one coefficient, and a nonzero difference requires every cross pair in the support to be an edge.

By (1) each term of $s_{ij}$ must involve $k$ or $l$, since otherwise none of the other three terms in (1) could cancel it. A term also involving $u$ cannot involve $k$, since $uk$ is missing. It must therefore involve $l$ and cannot involve $v$ since $lv$ is missing. Thus the **only** possible term involving $u$ has support $\{i,j,l,u\}$. The only possible term involving $v$ likewise has support $\{i,j,k,v\}$.

At least one must occur. With $uv$ present this follows at once from (1) on the other cycle. Without $uv$, if both are absent, set $s_{ij}=1$ by choosing bit $i$. The sign $s_{ui}$ is independent of $v$ and $s_{jv}$ independent of $u$ by the support condition. Adjust bits $u,v$ separately to put both equal to one, without changing $s_{ij}$. This gives a forbidden three-corner chain on $u,i,j,v$.

Exchange the two sides if necessary, so the term involving $u$ occurs. Then in fact
\[
                          s_{ij}=\pm\chi_{\{i,j,l,u\}} .
\]
Indeed $\Delta_u s_{ij}$ has constant nonzero magnitude since it has just one term. Its magnitude is necessarily two since the signs are binary. The sign always reverses on toggling $u$, which rules out every other term.

Now (2) gives $\Delta_j s_{il}=\Delta_l s_{ij}=2s_{ij}$ because $jl$ is absent. Thus $s_{il}=s_{ij}$. By (1) this forces $s_{jk}=-s_{kl}$. In particular $s_{jk}$ does not depend on $v$, since $v$ has no conflict with either $k$ or $l$. Also $s_{ji}$ does not depend on $k,v$. The neighbors $i,k,v$ of $j$ are pairwise nonadjacent. Applying (2) at $j$ now shows that each of $s_{ji},s_{jk},s_{jv}$ is independent of the other two leaf bits.

Choose these three bits to make all three signs positive. Then
\[
                      s_{ji}(x)+s_{jk}(x^i)+s_{jv}(x^{ik})=3.
\]
The internal $j$ edges cancel on the strip of these three state squares. Its boundary has eight edges, whose turns cannot sum to three at $r<3/8$. This proves both obstructions. It uses no discretization of the allowed angles.

## Completing the threshold proof

If $r(H)<3/8$ the [odd-cycle obstruction](campaign61_transport_sparse.md#an-odd-cycle-pays-the-triangle-price) makes $H$ bipartite. If $H$ has a four-cycle, opposite vertices $i,k$ have different neighborhoods, as do $j,l$. Interchange the names in each opposite pair independently so some $u$ is adjacent to $i$ and not $k$, and some $v$ is adjacent to $j$ and not $l$. Both witnesses are outside the cycle. They belong to opposite shores. On these six vertices the induced graph is precisely one of the two just excluded.

The [sparse criterion](campaign61_transport_sparse.md#the-first-two-thresholds) therefore applies. No vertex of $H$ has two neighbors of degree one, since such neighbors would have identical open neighborhoods. Thus a vertex of degree at least three has at least two neighbors of degree at least two. The distinguished shore in that criterion can only have degrees at most two. Conversely for any bipartition with one such shore, directing every edge toward it gives $P\le3$, hence $r\le1/3$. The [lower threshold](campaign61_transport_sparse.md#the-first-two-thresholds) distinguishes the two nonzero prices in this range.

One can see the three steps without changing the original four-cycle. Bare, it is complete bipartite and costs $1/4$. Adding the first distinguishing leaf makes its reduced graph a path on four vertices and costs $1/3$. Adding the second on the neighboring direction forces $3/8$, with or without a conflict between the new leaves. Conversely deleting one conflict from the bare four-cycle raises the price to $1/3$ as well. A deleted conflict still imposes zero on an entire class of squares. It is different from deleting a direction or omitting those squares from the test.

## Returning the fold to the physical edit charge

The same reduction preserves more than the maximum angle. Give every direction in class $C$ the same even loss $\ell_C$ on turns, with consistent allowed sets in the class. For example take a power of the absolute angle under a cap, or charge one for a minus sign when only real sign corrections are permitted. Price a direction by **mean loss over its undirected edges** and sum over directions. Then
\[
 \inf_{\theta\text{ on }G}
 \sum_C\sum_{i\in C}\mathbb E_x\,\ell_C(\theta_i(x))
 =
 \inf_{\phi\text{ on }H}
 \sum_C |C|\,\mathbb E_y\,\ell_C(\phi_C(y)).
\]
Here the chamber is uniform. Averaging over both orientations of an edge gives its single loss. The parity construction attains the reduced score exactly because the parity vector is uniform. Conversely choose one representative independently and uniformly from each class and fix each unselected bit by a fair coin. Restrict any admissible original solution to this random subcube. Its expected weighted reduced score is the original score, by averaging first over the free bits and then over the fixed bits and representatives. Some restriction costs no more than that expectation. This proves equality for any such loss, without averaging solutions in a nonlinear feasibility set.

On a complete bipartite component $K_{a,b}$ a real sign change is needed on at least one edge of the reduced square. Choose one on the cheaper direction. The normalized price is $\min(a,b)/2$, hence the exact number of edited edges on the full $n$-cube is $2^{n-2}\min(a,b)$ for this component. Independent components add in this count. In contrast the angle price stays $1/4$ for all $a,b\ge1$. Applying the acyclic construction directly to $K_{a,a}$ without first reducing would give $P\ge a+1$ at the last vertex of any topological ordering. Its bound tends to $1/2$ even though the true price stays fixed.

On the [four physical axes](campaign61_transport.md#what-is-stationary) use the bit masks $1,2,4$ for the three singleton choices and $7$ for all three permanent labels. The laws $(7,1,2,4)$ and $(1,1,2,4)$ yield a star and one edge with two isolates. Both cost four real edits and permit $1/4$ in the circle law. More generally any of the four-control masks fitting below $3/8$ has price $1/4$. Without 7 the components are singleton-label cliques, so avoiding triangles leaves just edges and isolates. With a 7 present, avoiding triangles forces just one 7 and all other labels distinct. The [$1/3$ example](campaign61_transport_sparse.md#the-first-two-thresholds) thus needs the more general conflict law. As a second control, cloning a triangle gives any complete tripartite graph with nonempty shores. Its turn price stays $3/8$ by the [triangle bound](campaign61_transport_angle.md) and the lift from one representative per shore.

This is a lossless fold for these scalar prices. Individual marks, edits tied to particular physical locations and simultaneous demands from several different masks can distinguish members of a class. A further test is to give a fixed menu of places to edit before revealing one of two masks. Start with the common refinement of their equal-neighborhood classes and compare the price to a designer who learns the mask first.

## Two masks bought before disclosure

For a fixed list of masks, now group directions only if their open neighborhoods agree in **every** mask. Take the vector of all corrections, one entry per mask, whose settings are free to change once the actual mask is disclosed. Require the price of an edge whenever at least one entry is nontrivial. The same parity pullback and the same random subcube proof apply to this vector loss. Consequently a common list of purchasable physical edges costs the minimum weighted count on the reduced cube, multiplied by $2^{n-h}$ for $n$ original directions and $h$ classes. This assumes all locations are available before purchase.

Consider three nonempty classes $A,B,C$ of sizes $a,b,c$. Mask one is the complete bipartite graph between $A$ and $B\cup C$, mask two between $B$ and $A\cup C$. Order the three sizes as $u\le v\le w$. In the real sign experiment, represent the pair of settings at a purchased location by a vector in $\mathbb F_2^2$. The full price is
\[
                  2^{n-2}(u+v).
\]

Indeed on the reduced three-cube the face sums for direction pairs $AB,AC,BC$ must be $(1,1),(1,0),(0,1)$, respectively. Three edits cannot suffice. Each meets just two of the six faces, so equality would partition the faces into adjacent pairs with equal sums. Only opposite faces have equal sums. At least two of the required four or more edits must be outside any one chosen direction, since both opposite faces perpendicular to that direction need an edit. Thus the weight is at least $2u+2v$. At each of two opposite corners select the two edges in the cheaper directions. Each has one incident face not incident to the other edge, so prescribe that face's vector on the edge. Their sum gives exactly the third face's vector. All six faces are served, proving the bound.

If disclosure precedes purchase, the worst cost is
\[
         2^{n-2}\max\big(\min(a,b+c),\min(b,a+c)\big).
\]
For the actual laws $(7,1,2,4)$ and $(1,7,2,4)$ this is four while the hidden pair costs eight. This sits inside the [17-location test](campaign61_transport.md#pricing-flat-transport) for all laws. Conversely if $a\ge b+c$, the first disclosed price already equals the full hidden price. With the same reduced triangle of demands, one can therefore retain or eliminate the surcharge by changing only the number of copies. Erasing those multiplicities would be harmless for the turn bound and fatal for this purchase decision.
