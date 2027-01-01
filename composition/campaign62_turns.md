# Two monitored axes suffice on the five-cube

[Earlier installation](campaign61_transport.md) · [Cycle check](sixtytwo/turns.py) · [Counts and witnesses](../artifacts/campaign62/turns.json) · [Actual signed braid](campaign62_quartic_loops.md)

First allow all ten pair readings as in the artificial receiver of LXI. A reading on a closed edge walk in $\mathbb F_2^5$ is the sum modulo two over flips of axis $i$ of the current bit $x_j$, $j\ne i$. Now mark a subset of axes. For marked $i$ also take the six sums of $x_j x_k$ at these flips with $i,j,k$ distinct. This is a genuine extra observation on the edge walk. An implementation is to act on an extra signed coordinate by $(-1)^{x_j x_k}$ at each such flip, of either orientation. It squares to the identity and the final signs recover exactly the proposed measurements.

**Every simple cycle is distinguished from the empty path with two marked axes. One never suffices.** The third-order test is sharp because of the old length-twenty cycle. The two-axis rule prices whole banks. It does not assert twelve individual bits are optimal. The smaller physical pair family of LXI has additional blind pairs, so this is not a two-bank guarantee for that family. Traversing any cycle twice defeats all the parity readings, including all five banks.

For the negative example monitor axis 4. Start at zero and toggle

`4 0 1 0 4 2 4 3 4 2 4 0 2 3 1 3 2 0 4 0 2 0 4 3 4 0 1 2 1 0`.

The thirty vertices before return are distinct. Every pair sum is zero. The nonzero cubic readings are $(0;13),(0;23),(1;24),(2;03),(2;14),(3;01)$. Every single bank can fail by relabelling.

## Why pair cancellation forces an affine set of edges

For each direction $i$ record the indicator of its used edges as a Boolean function of the other bits. In dimension $m$ its inner products against monomials of degree through $a$ vanish for an invisible monitored direction with tests of arity through $a+1$. The degree-zero test follows from closure. Over $\mathbb F_2$ this forces Boolean polynomial degree at most $m-2-a$. Indeed the sum of a monomial is nonzero only when all $m-1$ bits occur. Pair first against one, then against each singleton and so on. In descending degree each coefficient with complement of size at most $a$ is recovered this way. A nonzero polynomial of degree at most $b$ in $r$ bits has at least $2^{r-b}$ nonzero values. Split at a variable on which it depends and apply induction to the difference of the two slices. This also gives a general length obstruction when all axes are monitored.

A pair-blind simple cycle uses all five directions by the [four-dimensional check](campaign61_transport.md#pricing-flat-transport). Each direction therefore uses at least four edges. A monitored direction with all its cubic readings zero has an affine indicator, of weight eight or sixteen. With two such directions the latter would cost at least $16+8+3\cdot4=36$ vertices. Both have weight eight. There are exactly 30 possibilities for each, one nonconstant affine function on four bits.

## Exhausting the remaining layers

Choose 3 and 4 for the monitored directions. Their edges determine the required degrees of the remaining vertices in each of four three-cubes on bits 0 through 2.

* Two monitored edges leave required degree zero.
* One monitored edge forces degree one.
* No monitored edge allows degree zero or two.

The checker enumerates all $2^{12}$ edge choices in one three-cube and groups them by the two masks of degrees one and two, rejecting degrees over two. Take every compatible layer for every one of $30^2$ pairs. This yields 208,454 choices. Require four edges per direction and the three remaining pair tests.

Exactly 23,160 remain. For each, follow the unique unused continuation from an endpoint of a monitored edge until first return. None visits all used vertices. The pair tests involving monitored directions already vanish by construction and the two orders give equal sums by telescoping $x_i x_j$. The auxiliary `three` list is only a diagnostic for a subclass of disconnected covers with three high directions. The proof uses the full `two` search alone.

## A change of reference and a change of legal motion

Translating the reference adds lower terms to the cubic readings. The linear part of this change is triangular with unit diagonal, since the total count in each direction vanishes modulo two. Hence the sharp threshold survives **every** reference.

Fill just the square on directions 0 and 2 based at zero. Retain all combinations of the observations invariant under passage through this face. This removes exactly the pair $02$ and preserves the cubics. At a translated base subtract from each reading its value on that boundary times the pair $02$. This gives the entire descending span.

Now use $1,0,1,2,1,0,1,2$ starting at zero. These eight edges are the sum modulo two of the filled square and two disjoint squares on directions 0 and 1, separated along 2. Hence this is a simple nonboundary in the new complex. All remaining pairs vanish and axes 3 and 4 see nothing. The extra reading $(0;12)$ is one. This counterexample predicts the failure of a search that keeps only simple representatives when it later permits new deformations. The bank guarantee can be lost when **one** relation is added.

## The torsion test is different

On the [six-vertex complex](campaign61_sweep.md) sum a full-support top cochain on the ten facets modulo two. Every edge lies in two facets, so this kills coboundaries. A unit on a single facet gives one. By the integral Smith calculation this detects precisely the order-two class, in real degree three or complex degree nine after the sign correction. Every integral period misses it. Changing orientations preserves the test. The marked transfer keeps the bit, whereas the centred coefficient $64$ annihilates it. Delete **any** facet and the top cokernel vanishes integrally. Indeed the dual adjacency graph is connected, each interior edge identifies the adjacent generators up to sign, and deletion kills an adjacent generator in each remaining component. Here a single intervention erases the obstruction itself. The cube intervention above only defeats a receiver.
