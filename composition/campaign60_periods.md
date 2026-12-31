# LX · Which crossings survive a change of receiver?

[Forecast](sixty/periods.md) · [Linking matrices](../artifacts/campaign60/periods.json) · [Computation](sixty/periods.py) · [Gate prices](campaign60_gates.md) · [Triality](campaign60_frames.md)

The [pilot](context/irreducibility_proofs.md#5-all-eleven-missing-periods-with-a-price-for-separating-signs) isolates eleven hidden additive periods. Here each is represented by a specific short **dual integral cycle**. The resulting basis works in both orientations of the graph and for every order of filling. Retaining those eleven periods still permits a physically distinguishable commutator.

## Integral duals

Use coordinate labels $1,2,3,4$ in this text and zero-based indices in the checker. Let $Q$ have the signs as vertices and direct each crossing from negative to positive. Its partner $L$ is the signed axial graph, with $24$ edges oriented from $(k,a)$ to $(l,b)$ for $k<l$. These are the cube graph and the one-skeleton of the cross-polytope after radial normalization. Both have cycle rank 17.

Let $W(S,h)$ count signed crossings in direction $h\in S$ with all other signs in $S$ positive. Use $|S|\ge2$ and $h\ne\min S$. For any edge of $L$, take complementary axes $i<j$. Its coefficient on the integral cycle dual to $W(S,h)$ is
$$
 ab\,\operatorname{sgn}(k,l,i,j)
 (\mathbf1_{h=j}-\mathbf1_{h=i})
 [i,j\in S]\,[k\notin S\text{ or }a=+]\,[l\notin S\text{ or }b=+].
$$
Indeed evaluate the gate on the positive $ij$ square with $k,l$ signs fixed at $a,b$. The result is the last four factors. Its oriented intersection with the dual axial edge supplies the initial sign. The [tables](../artifacts/campaign60/periods.json) include every dual edge, a cycle with unit value at each named gate and zero elsewhere, and the full two-tree linking matrices.


The duals have $(|S|-1)2^{4-|S|}$ nonzero unit edges. Pair and triple gates have four, full gates three. The latter are oriented boundaries of triangles on the complementary three positive labels. A change of sign convention reverses the appropriate edge coordinates. For the direct pairing, sweep the cube cycle towards all-negative in each of the 24 orders. At a $j$ crossing, deleting an earlier positive axis $i$ sweeps the oriented square. The recorded coefficients are the signed intersections with the dual axial edges. The boundaries of the swept strips telescope on a cycle. The checker verifies each displayed dual is closed, multiplies the full tables in both sets of tree coordinates with a reversal of selected edges, and compares all 48 evaluations. The full matrices have determinant magnitude one.

**Arity and price.** On the cube tree dropping the first positive bit, the chord counter $y(T,h)$ and gate differ by upper-set summation $W(S,h)=\sum_{T\supseteq S} y(T,h)$. Boolean inversion gives a unit integral matrix. The constant gate is zero on a cycle. In any nonempty sign set the sum over its possible crossing directions is zero by entry and exit. Expanding an arbitrary sign predicate in Boolean monomials therefore confines every additive test on at most $d$ axes to the span with $|S|\le d$. This gives the sharp ranks 6, 14 and 17. The returned unit cycles prove that when one named triple or full counter is missing, every test with fewer than three or four axes respectively can fail to restore it. Buying that gate suffices. For unbounded integral cycles, adaptivity cannot improve the number of scalar additive tests required for injectivity. Follow the zero branch and take an integral multiple of a nonzero common rational kernel vector. This is a determination problem on an unbounded population. The [fixed physical panel](campaign60_gates.md) has its own cost against losses.

If signed characters are separated before the pairing, the two integer basis changes have Smith lists $1^{[6]},2^{[8]},4^{[3]}$ on $L$ and $1^{[3]},2^{[8]},4^{[6]}$ on $Q$. Thus the indices are $2^{14},2^{20}$. The separated mutual pairing has ten entries $+4$, seven $-4$, and no other nonzero entries, with one per row and column. The full lattice lost no such factor.


There are two further controls on this comparison.

* In the [displaced legal Jones chart](context/irreducibility.md#3-the-missing-winding-is-physically-accessible), keep small $t>0$. Move between $s>0$ and $s<0$ through the four passages labelled by signs of $h,w$. Every signed count tuple summing to zero is attainable by concatenating crossings and their reverses and joining inside the appropriate half-box. With the last count inferred, the two ordinary windings are $a+b$ and $a+c$. The invisible generator $(1,-1,-1,1)$ remains invisible to every signed crossing test using only one of the two conditioning signs. The product winding reads two on it. The single $++$ passage reads one. Thus one three-coordinate gate is sharp integrally, compared with index two on the harmonic projection. Using the one-sided box would remove these motions.
* Under reversal of coordinate four the kernel of the six cube windings has trace $-7$. Directly, the trace on all cube cycles is $-8+1=-7$ from eight reversed edges and no fixed vertices, and the six two-axis windings have trace zero. The [eleven regular summands of the frame graph](campaign60_frames.md) contribute eleven independent sign lines, with reflection trace $-11$. Equal ranks of these hidden spaces cannot justify identifying the reflection actions.

## An ordered comparison using actual directed sites

Take the 12 square starting at all negative, then the same positive square at sign 3 positive reached by a 3 excursion and back. Call them $X,Y$. The six windings agree and $W(123,2)$ changes from zero to one. Contract the minimum-deletion tree. The loops are separate chords and their commutator has zero on all 17 counters. Its first ordered term in the [Magnus test](route_words.py) is $XY-YX$.

To ask about continuation use the actual [LIX integral sites](campaign59_edge.md). In product order their matrices are $H_\pm=L^{-1}(I\mp J)$ with $J$ the positive quarter turn. Every physical factor has determinant two. Thus no positive-length word gives a literal inverse of one physical step. Even projective cancellation by a positive word is impossible on the old link $\left(\begin{smallmatrix}1&1\\1&2\end{smallmatrix}\right)$. Both letters reduce to the same nonzero idempotent modulo two. A scalar of determinant $2^n$ for $n>0$ would have to vanish modulo two.


Change just the public unimodular link to $\left(\begin{smallmatrix}1&2\\0&1\end{smallmatrix}\right)$. Encode a positive square by two sites, in the orders $+-$ and $-+$ respectively. Then
$$
 X=\begin{pmatrix}-4&-10\\2&4\end{pmatrix},\qquad
 Y=\begin{pmatrix}0&-2\\2&0\end{pmatrix},\qquad
 X^2=Y^2=-4I.
$$

These are involutions **projectively**. Use the same blocks for backward crossings with the scalar kept on the record. The commutator and the freely cancelling $XYY^{-1}X^{-1}$ are represented by $XYXY$ and $XYYX$, each with the same factor 16 relative to true inverses. Elimination at the eight actual sites gives the two residual Smith entries of the product minus identity. Unit pivots elsewhere are omitted.

| Continuation applied to both $XY$ and $YX$ | Starting at $XY$ | Starting at $YX$ |
|---|---:|---:|
| Empty | 1,41 | 1,41 |
| $X$ | 1,65 | 1,65 |
| $Y$ | 1,65 | 1,65 |
| $XY$ | 1,287 | 15,15 |
| Single positive site | 1,113 | 1,49 |
| Single negative site | 1,33 | 1,33 |

The two-letter continuation compares $XYXY$ with $YXXY$, a cyclic shift of $XYYX$. Cyclic closure preserves the Smith pair by choosing the starting site in the same elimination. Hence the shortest distinguishing continuation has length two in complete instructions, and one if the instrument can stop mid-instruction. An additive fold would merge the two histories and lose a legal future distinction. At the population level compare the full available sets of continuations, retaining whether the decision falls at a site or at a completed square.

These two matrices **fail** $XYX=YXY$. Indeed even the traces of $XY$ and its determinant exclude projective order three. The site receiver respects concatenation with the scalar ledger. It cannot certify braid descent or a chiral associativity constraint. The marked braid experiment checks its own braid and continuation laws. Reproduce the integral comparisons with `python -B -m composition.sixty.periods --out /tmp/periods.json`.
