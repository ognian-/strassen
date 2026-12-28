# Reading a hidden octonion grade along the pentagon

[Continuous routes](campaign56_plan.md) · [Fold tests](campaign56_octfold.md) · [Transport on the LV paths](campaign56_transport.md) · [Enumeration](lvi_pilot/pentagon.py) · [Tests](../test_lvi_pentagon.py)

**The five parenthesizations have equal rank. Their changes of sign recover a hidden grade in three moves with a free start, four from the fully left-associated tree and five when returning home.** These prices require three independent anchor grades. They charge only traversed rotations.

## What the observer receives

Use the real octonion basis of [Theory 315](https://raw.githubusercontent.com/ognian-/poly_complex/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory315-rdic.md). Identify the eight grades with $\mathbb F_2^3$ in low-bit-first order. Write $e_i e_j=\alpha(i,j)e_{i+j}$, with addition by XOR. The grade $x$ is hidden in the ordered product $(x,b,c,d)$ of four basis units. The last three grades are supplied. Number the vertices from 0 to 4 in cyclic order as in [Theory 318](https://raw.githubusercontent.com/ognian-/poly_complex/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory318-corner.md).

~~~text
(((xb)c)d)    ((x(bc))d)    (x((bc)d))    (x(b(cd)))    ((xb)(cd))
~~~

At a traversal of edge $i$, joining $i$ to $i+1$ modulo five, read just whether the two products differ by a minus sign. Reversal gives the same bit. Absolute signs, output grade and input vectors are hidden. Exposing the output grade would give $x$ by a single XOR with the anchors. On a zero coefficient path the ratios would be undefined. In the balanced four-corner realization use the nonzero path with indices $(1,1,2,2)$.

All 512 basis triples give
\[
 \frac{\alpha(i,j)\alpha(i+j,k)}{\alpha(j,k)\alpha(i,j+k)}
 =(-1)^{[ijk]},\qquad [ijk]=\det_{\mathbb F_2}(i,j,k).
\]
This finite identity can be checked directly on the seven [oriented Fano lines](https://raw.githubusercontent.com/ognian-/poly_complex/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory315-review-rdic.md) in the tests. The sign is a coboundary. Its product around the pentagon is one by cancellation. Yet the ordinary signs at $(1,2,4,0)$ are $(+,-,-,-,+)$. Both paths from 0 to 3 have sign $-1$. This distinction survives reduction modulo four and disappears modulo two.

## Which anchors work?

The five bits in order are
\[
 [xbc],\quad [x,b+c,d],\quad [bcd],\quad [x,b,c+d],\quad [x+b,c,d].
\]
Their linear parts span precisely $[xbc],[xbd],[xcd]$. For anchor rank $r$ the rank of the observation is $\binom r2$ by the exterior square and the volume pairing. There are $7\cdot6\cdot4=168$ ordered bases and $1+7(2^3-1)=50$ triples of rank at most one. Thus 168 anchor triples recover three bits, 294 recover one bit and 50 recover none. No triple recovers exactly two.

At $(b,c,d)=(1,2,4)$ the bits reduce to
\[
 x_2,\quad x_0+x_1,\quad 1,\quad x_1+x_2,\quad 1+x_0 .
\]
The four varying bits run over the odd parity words. Their differences are all even parity words, including every pair of positions. The same code occurs for every ordered basis by a linear change of coordinates.

## Pricing movement and a damaged answer

| Requirement | Free start | From 0 | From 0 back to 0 |
|---|---:|---:|---:|
| Exact |3|4|5|
| One erased reading, position known |4|5|5|
| One false sign, position unknown |7|7|8|

These are shortest **fixed** walks. If the four varying edges have traversal counts $n_i$, the minimum Hamming distance between distinct response strings is the sum of the two smallest counts. Demand distance one, two or three respectively. Exact recovery takes any three varying edges. The walk $3,4,0,1$ works, whereas every three moves from 0 repeat an edge or use the constant edge. From 0 the minimum excursion radius is two. A closed shorter walk than the pentagon repeats edges in opposite directions and uses at most two edges.

For an erasure, four steps must use all four varying edges once. The path left after deleting the constant edge starts at 2 or 3, precluding a start at 0. A full lap works. For one false sign the four counts sum to at least seven. Equality requires a permutation of $(1,2,2,2)$ with no constant edge, preventing closure by parity at the two ends of the single traversal. Take $0,1,2,1,0,4,3,4$ and append 0 for a closed trip.

Allowing the next movement to depend on all earlier replies leaves the **false-sign** prices unchanged. The checker uses two sets of candidate grades $C,D$ with the lie unused or spent. For the set $A$ giving the observed bit honestly the update is
\[
 (C,D)\longmapsto(C\cap A,(D\cap A)\cup(C\setminus A)).
\]
Start with all eight in $C$. At each time try both moves and require success on every possible reply. A singleton succeeds as soon as the remaining time covers any required trip home. The recursion tries horizons zero through eight. This models at most one false traversal reading, including repeated uses of an edge. A permanently broken sensor has different rules.

## What a change of frame conceals

The subgroup of compact $G_2$ preserving the eight **basis lines** has order **1,344**. Such an automorphism sends $e_i$ to $\epsilon(i)e_{Pi}$. The unit and XOR products force $P$ linear invertible. For each of 168 choices, the ratio $c(i,j)=\alpha(Pi,Pj)/\alpha(i,j)$ is symmetric with diagonal one. It is a cocycle since $P$ preserves the determinant. The extension with product $(i,s)(j,t)=(i+j,stc(i,j))$ is therefore elementary abelian. Arbitrary signed lifts of three basis grades extend uniquely to a splitting. Its signs satisfy exactly the remaining product equations. This gives eight lifts per permutation. The checker tests all 64 products on every lift, including the three maps of the transport study.

Every such simultaneous change preserves the ratio observations. Even given $P$, the eight sign choices require three independent binary readings to name. Oriented images of the basis grades $1,2,4$ suffice. A general $G_2$ element need not permute the chosen lines. A new arbitrary orthogonal frame requires transporting the multiplication as well.

For LVI, carry the four marked factors along a prescribed physical route and test whether the requisite comparisons can be acquired on that route. In reverse, use a missing grade or sign as a test of what the [parallel-edge fold](https://raw.githubusercontent.com/ognian-/poly_complex/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory319-fold.md) must keep. It intertwines the five linear laws on the full tensor by retaining mean and addressed periods. Averaging the four inputs separately changes the problem.
