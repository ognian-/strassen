# LXI · From signs in a multiplication table to a forced circular order

[Question](sixtyone/transport.md) · [Real lifts and braids](campaign61_transport.md) · [Beyond the installed masks](campaign61_transport_sparse.md) · [Construction](sixtyone/transport_angle.py) · [Data](../artifacts/campaign61/transport_angle.json) · [Checks](../test_composition61_transport_angle.py)

The [earlier count](campaign61_transport.md) prices the number of crossing locations with editable signs. Here price the **largest turn at any crossing** with calibration known. Can one spread the phase of a half-turn over a whole trajectory and still transport multiplication exactly? The answer depends both on the real structure and on whether the output is read at the endpoint of a loop or in midstream.

Under the complex convention below, a common reference for $k$ controls forces all $2^k$ chambers into a single cyclic order up to a choice of admissible traversal. Even though we ask only about adjacent chambers, the optimal angular resolution records **every chamber**. The best possible peak is
\[
                       \pi(1/2-2^{-k}).
\]
On four controls the eight-site repair of the sign problem grows to all 32 sites at this peak. Among the sharp schedules two different energies survive. We give an exact extension to the other masks and [a different law on sparse conflicts](campaign61_transport_sparse.md).

## Which correction is allowed?

Take $(U,D,V)$ in the [three triality identities](campaign61_lifts.md#a-triality-test-where-the-common-action-fails). We vary scalar phases on these three maps. Substitution forces the scalar of $D$ to be one and the two other scalars to be inverses. With real coefficients, or if $V=CUC$ is imposed with **complex-linear** octonionic conjugation $C$, the only possibilities are the original signs. Every nontrivial mask then requires a half-turn somewhere.

Complexify the space and multiplication bilinearly and extend $C$ **antilinearly**, combining octonionic and scalar conjugation. Now
\[
             (e^{\mathrm i\pi\theta}U,\ D,\ e^{-\mathrm i\pi\theta}V)
\]
satisfies all three product identities, the new conjugation rule and Hermitian isometry. The spin maps need not preserve the bilinear norm, the real form or the integral lattices. Use the inverse on the reverse crossing. Only these scalar corrections are allowed. The goal is trivial action on every closed path.

Write $G$ for the graph on **directions** whose edges mark anticommuting pairs. The graph on **chambers** remains the entire cube. Each elementary square of the cube needs an odd sum of turns in units of $\pi$ for a conflict, an even sum otherwise. This suffices since the uncorrected action on a square is central, and every closed word reduces by swaps and inverse cancellations. Let $r(G)$ be the minimum peak in these units. The minimum exists by compactness.

## A circle hidden in the square equations

Suppose $r<1/2$. Add $1/2$ to each directed turn. These new readings $a_{xy}$ are in $[\delta,1-\delta]$, $\delta=1/2-r$, and $a_{yx}=1-a_{xy}$. Their sum around each square is integral. They integrate modulo one, by the same word reduction, to a point $h_x$ of $\mathbb R/\mathbb Z$ for every chamber, unique up to common rotation. Conversely, use the positive arc
\[
                a_{xy}=(h_y-h_x)\bmod1,\qquad
                \theta_{xy}=a_{xy}-1/2.
\]
Neighbors must be at circular distance at least $\delta$. When the circle is cut at any point away from the addresses, the sum of the four positive arcs around a square counts the descents of its four representatives, by telescoping. Thus **the parity of the number of descents on each square must be its conflict bit**. This criterion is sufficient, too. The sign of $\theta$ is independent of the cut.

### All pairs in conflict

Restrict to a $k$-cube on any clique. Orient its edges upwards in a cut order, breaking ties arbitrarily. Ties cannot occur on edges. Every square has three successive ascents and one descent in one direction around its boundary. Hence from two different higher neighbors of the same chamber one can continue upwards to a common vertex of that square. One of the two may be the common vertex.

The oriented cube has only one sink. Indeed every vertex reaches a sink. If any vertex reaches two different sinks, take the highest such vertex. Two immediate successors must reach different single sinks, contradicted by their common successor. Connectivity then forces the same sink for all vertices since endpoints of any edge reach the same one. This holds for **every** cut. If two cyclically consecutive chambers were nonadjacent, make them last. Both would be sinks. One may perturb tied values slightly first, preserving every edge comparison. Hence every cyclic gap is an actual edge gap, all chambers are distinct, and
\[
              2^k\delta\le1,\qquad r(G)\ge 1/2-2^{-k}.
\]
Equality forces **equal** spacing. For $k\ge2$ the cyclic traversal alternates the bipartition of the cube. Every chamber edge therefore joins ranks of odd difference. Its turn is a nonzero odd multiple of $1/2^k$. For $k=1$ the two antipodes give zero turns.

### The matching construction

Use ranks $0,\ldots,q-1$ with $q=2^k$. A single direction has ranks 0 and 1. Two operations suffice.

* For a disjoint union of graphs take the larger modulus, scaling each list by its integer ratio, and add ranks modulo that modulus. This rotates the original circles on each factor. Cross squares have zero turn sum, since each factor's turns are independent of the other bits.
* For a join, where every pair across two parts is a conflict, take the product modulus. Use the ranks of the first factor as leading digits. For the second digit use the original rank or its reversal $h\mapsto q_2-1-h$ according to the parity of the first chamber's bits. On a first-factor square the comparisons are determined by the leading digits. On a second-factor square they are all retained or all reversed. Across factors the opposite edges in the first factor agree when compared in the same direction, and those in the second disagree. Thus the cross parity is odd.

Neighbors always have distinct integer ranks, giving distance at least one unit of the new grid. The clique number takes the maximum under union and adds under join. Induction therefore gives the exact answer $\tfrac12-2^{-\omega(G)}$ on every nonempty graph built in this way (the cographs). On $K_k$ successive joins produce the reflected Gray order. [A path on four vertices](campaign61_transport_sparse.md) is already a counterexample to extending just the clique formula to all graphs.

## Back to the actual choices

A triple compensator, flipping all three permanent labels, conflicts with everything. Singletons conflict precisely within their own color. Thus the actual graph is a clique joined to a disjoint union of cliques. With two permanent labels only the disjoint union remains. The [calculation](sixtyone/transport_angle.py) checks every elementary square under all 256 and 32 labelled assignments, respectively.

| Controls | Peak in units of $\pi$ | Four-control masks or five-control labelled laws |
|---|---:|---:|
| 4 | 1/4 | 13 |
| 4 | 3/8 | 22 |
| 4 | 7/16 | 1 |
| 5 | 3/8 | 20 |
| 5 | 7/16 | 10 |
| 5 | 15/32 | 2 |

In the common-reference case, all edges must be editable at peak optimum, even with full advance disclosure. Consequently if a list of locations must work before disclosure at the optimal worst peak, the price is 32 and 80 locations respectively, compared with 17 and 40 for unrestricted turns. The real sign solution remains available at peak one.

## When the peak agrees and the energy differs

With four common-reference controls, the 1,344 undirected Hamiltonian cycles include just 144 satisfying the square test. Enumerate increasing path length starting at chamber zero and reject any completed square of even descent parity. The endpoint must be a neighbor of zero. Compare its index with that of the initial neighbor to choose one of the two orientations. The [archive](../artifacts/campaign61/transport_angle.json) includes the cycles. The prediction of a unique histogram fails.

| Cycles | $\pi/16$ | $3\pi/16$ | $5\pi/16$ | $7\pi/16$ | Sum of squared angles | Sum of squared chord lengths |
|---:|---:|---:|---:|---:|---:|---:|
| 48 | 4 | 4 | 8 | 16 | $4\pi^2$ | 34.369947 |
| 96 | 4 | 6 | 6 | 16 | $31\pi^2/8$ | 33.266349 |

Each physical location counts once. The last column sums $2-2\cos(\pi\theta)$ and is rounded. Without the peak constraint the exact minimum chord energy is **32**. To see this, give every edge the sign $(-1)^g$ of the earlier [edit problem](campaign61_transport.md#pricing-flat-transport). The signed adjacency $S$ satisfies $S^2=4I$. Two-step paths between different vertices cancel since all the squares are negative. Every successful correction differs from this sign by a ratio of unit complex vertex labels $z_x$, by integration along paths. Thus the chord cost is $64-z^*Sz\ge32$. Eight real sign edits attain this price. This spectral lower bound alone gives peak at least $\pi/3$. Even equality at that angle would require four turns of size $\pi/3$ to sum to an odd multiple of $\pi$, impossible.

For a concrete return to the historical parallel-edge calculation in `poly_complex/theory319-fold.md` take the two two-edge paths between opposite corners of a conflicting square. Add principal turns along each path. The path sums differ by $\pm\pi$ since their difference is odd in units of $\pi$ and has magnitude strictly below $2\pi$. For weights 1 and 2, subtract the weighted mean and measure the residual. Its squared norm is exactly $2\pi^2/3$, irrespective of which of the 144 schedules is used. On an unconflicted square the energy of this residual is zero. The parallel-path contrast keeps the sign information. The two histograms show that even the entire list of those local energies can lose the price of an implementation.

## Which output remains real?

On a closed path all three actions have been corrected to identity. The [mixed rectangular demand](campaign61_transport.md#which-paths-and-which-outputs-see-the-sign) then selects its first half. On an open crossing, the two terms in that bilinear demand acquire phases $e^{\mathrm i\pi\theta}$ and 1, respectively. In the reflected Gray construction for the all-ones law, cross from 0 to 1. On $x=e_0,y=e_4$ the two unscaled matrix entries are $-1,0$ and the turn is $7\pi/16$. The exact output is
\[
                        -e^{7\pi\mathrm i/16}/2 .
\]
Thus a demand for a real output at every step changes the optimum. Indeed $U^\top JD$ is invertible and the second term is always real on real inputs. Requiring reality for all inputs on each crossing forces the signs back. This is a distinction between the last readout date and a continuously exposed state even on the same path.

The [general threshold](campaign61_transport_twins.md) uses parity of indistinguishable controls and gives the exact incidence graphs admissible below $3\pi/8$. The next question is whether at each higher threshold there is a comparable geometric rule, and which of these rules can be recovered when a physical readout is required only on a prescribed subset of the crossings.
