# Intrinsic checks at equality and an integral loop

[Capacity](campaign57_readbanks.md) · [Equality question](fiftyseven/readloop.md) · [Sparse question](fiftyseven/readprivate.md) · [Code](fiftyseven/readloop.py) · [Products](../artifacts/campaign57/readloop.json) · [Concealed lists](campaign57_fourbanks.md)

The rank argument determining the cost of one erased coordinate actually classifies the geometry of the checks at the extremum. A loop can be **required to have nonidentity transport**. There is also a sharp distinction between overlaps and sparse writes.

Take $L\ge3$, $c\ge1$, $k=(2L-2)c$, $N=(2L-1)c$. Use linear readback under any single erasure with at most $L$ surviving coordinates read per requested symbol. Start over a field of characteristic dividing $L$. Every integral instance reduces to such an instance at each prime dividing $L$.

## Classification of the checks

There are exactly $c$ lines of nonzero checks supported on at most $2L$ coordinates. Choose a generator $g_i$ on each. In their bipartite graph against the coordinates, every connected component has one of two forms.

* A tree has one check of size $2L-1$ and all others of size $2L$.
* A connected graph with one cycle has all checks of size $2L$. Traversing the cycle from coordinate $x$ through check $i$ to coordinate $y$, multiply by $g_{ix}/g_{iy}$. The product on the circuit must differ from one.

Conversely, all these configurations occur over the field, with arbitrary nonzero incidences satisfying the indicated condition. Each check carries exactly $2L-2$ symbols. Its readings are weighted parts of that check. Thus this statement concerns the actual recovery task in addition to the existence of some linear relations.

**Proof.** By equality in the [support count](campaign57_readbanks.md#why-an-arbitrary-choice-of-supports-still-pays), $h=c$ and the readings and checks together span all $N$ coordinates. A full-size tree with every check of size $2L$ would cost one rank, so none occurs. The union of supports has size $N$. A component on $j$ checks must therefore have exactly $(2L-1)j$ coordinates. Incidence counting gives exactly the two stated shapes.

In a linear combination using $s\ge2$ of the checks there are at least $(2L-2)s$ singleton incidences. In a tree with one short check, we lose at most one incidence to that check and at most $2(s-1)$ to repeated coordinates. In a one-cycle component with all checks long, repeated coordinates can cost at most $2s$. These bounds apply component by component. Since $L\ge3$, the support exceeds $2L$. This proves that the lines are intrinsic and are the only possible nonzero differences of legal readings of a single symbol.

Choose one such difference for each symbol by erasing a used coordinate. Every other reading of this symbol lies on the same affine line. Otherwise subtracting two readings would use two checks. All readings vanish outside the support of that check since every coordinate can be lost. Divide there by $g_i$ entrywise. The resulting readings differ by constants. Every distinct value must occur at least $|S_i|-L$ times to allow its erasure, where $S_i=\operatorname{supp}g_i$. Three such values exceed the available positions, even at $|S_i|=2L-1$. There are exactly two. This gives a partition of sizes $L,L$ or $L-1,L$ and the readings are complementary weighted indicators up to a nonzero scalar and sign.

For a short check put $R_i$ equal to the full coordinate space on its support. For a long one use the hyperplane on its support defined by
\[
                        \sum_{x\in S_i} r_x/g_{ix}=0 .
\]
In each case $R_i$ has dimension $2L-1$ and contains $g_i$ and all the readings assigned to it. The entire ambient space therefore equals the **direct** sum of the $R_i$. This forces exactly $2L-2$ independent symbols per check after quotienting by the check lines.

A functional annihilating the sum must vanish on a short support. On a long one its coordinates satisfy $w_xg_{ix}=\text{constant}_i$. This propagates zero throughout the tree. On a cycle it propagates a nonzero solution exactly when the return product is one. Hence the stated conditions are necessary and sufficient for the direct sum. This is the same consistency test as for a transported frame, with the obstruction used in the opposite direction. A fixed nonzero vector would obstruct full rank here.

For sufficiency, weighted indicators of $L$-sets span the long hyperplane by single-entry exchanges and divisibility of $L$. On the short support use sets of size $L-1$, which also supply a nonzero sum after unweighting. In each space choose a basis consisting of the check and $2L-2$ of these rows. Invert the joined square matrix, setting check coordinates to zero. At an erased position subtract the appropriately scaled check if needed. The complementary part has size at most $L$.

Over $\mathbb F_2$ the cycle case disappears since all nonzero incidences equal one. Over a larger field of characteristic two there can be other nonzero multipliers.

## Why sparse writing forces a physical partition

Suppose now that each transmitted column uses at most $2L-1$ coordinates. Any column assigned to $i$ annihilates every other $R_j$. Consequently on any other short support it vanishes. On another long support a nonzero restriction would have to be proportional to $(1/g_{jx})_{x\in S_j}$ and would already need $2L$ writes. Thus these columns are supported only on **private** coordinates of $i$. They lie in the kernel of its one check. The $2L-2$ independent columns need at least $2L-1$ private coordinates. That leaves no sharing at a short support, and at most one shared position at a long support. Neither a nontrivial tree nor a cycle can survive. All groups are disjoint, of size $2L-1$.

The assertion lifts to the actual **integer** entries. Pick a prime $p\mid L$ and reduce the actual readers and sender. For every symbol select a reading using the larger side, of size exactly $L$ modulo $p$. Its integral lift has no spare nonzero positions. All these selected rows form a block diagonal integral left inverse, with $2L-2$ rows per block. In any block the kernel of those rows has dimension one. Modulo $p$ it is generated by the full-support vector $(1/g_x)$ since each selected row sums to $L$ after division. The primitive signed cofactors in the integral kernel consequently have **no zero positions**. An input column belonging to a different block would need at least $2L-1$ entries there to have any nonzero restriction at all, in addition to a position in its own block. The write budget excludes that. This also proves that the physical partition on a saturated list is intrinsic. Each block spans a hyperplane with full-support relation after reduction. A disconnected column-support graph would give a separate relation on each component.

In particular, at three reads and five writes, **every** saturated 16-letter list on twenty rows has four physical banks of five. Whether the same partition must persist from one list to another still requires the actual overlapping lists.

## A loop over the integers at every read budget

Here is a construction with $c\ge2$ arranged cyclically. Each block has $2L$ local positions and shares one with its predecessor, another with its successor. At $c=2$ these are two different positions shared by the same two blocks. Everything else is private. The number of positions is $(2L-1)c$.

Locally take two special positions 0 and 1, plus $2L-2$ ordinary positions. Choose $L-1$ ordinary ones $S$ containing 2. Use the rows
\[
  1_{\{0\}\cup S},\qquad 1_{\{1\}\cup S},
\]
together with all versions of the first row obtained by one exchange along a tree between $S\setminus\{2\}$ and the ordinary positions outside $S$. Use the all-ones check as last row. There are $2L-2$ reading rows and one check. Their primitive cofactor vector, up to overall sign, is
\[
                         (-(L-1),-(L-1),1,\ldots,1).
\]
Indeed subtracting the first row leaves the tree differences and the difference between 0 and 1. Modulo these primitive differences the first and last rows are $(1,1,L-2)$ and $(2,1,2L-3)$ on the special pair, the singleton 2 and the rest. Their cross product gives the assertion.

Take as incoming and outgoing positions two ordinary ones in all blocks except the first, where they are 2 and 0. Multiply the first block's column at 0 by $t$, **including** its check. In the cofactor vector the two shared entries there become $t,-(L-1)$, while the other blocks have $1,1$. Expanding the determinant of the joined square matrix by row blocks has two possible matchings of the shared positions. Equivalently, equality of shared values propagates the local cofactor coordinate once around the cycle. The absolute determinant is
\[
                                |t+L-1|.
\]
For the expansion, each block must use all private columns and exactly one of its two shared columns. Ordering the omitted column to the end of each block gives the cofactor signs. The two circulations then give the difference between the products of outgoing and incoming cofactors.

Choose $t=2-L$ for a unit determinant. Read with either of the complementary $L$-subsets as above. With $t=1$ the determinant is $L$. With $t=L-2$ it is $2L-3$. At $L=3,c=2$ the good and bad signs alone give determinants of magnitude one and three on identical supports. The good construction has an integral sender of dimension ten carrying eight symbols with three reads. At any odd $p\mid L$, the two directed weights produce a nontrivial return in $\mathbb F_p$. At $p=2\mid L$ the special incidence disappears and gives the tree case. The claimed rank distinction concerns these actual equations with the same marked checks. It does not exclude other senders at the bad sign's dimensions.

The [replay](../artifacts/campaign57/readloop.json) includes the complete first example, the check weight enumerators in the two smallest prime fields, the two controls and explicit integer readback after deleting every row. The largest entry count can be substantial. This loop witnesses optimal readback with overlapping supports, while the four-write path gives an independent optimal sender with disjoint banks on one list.
