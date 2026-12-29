# A network of local nilpotents and one common integral matrix

[Rank two](punctures.md) · [Local monodromy](monodromy.md) · [Computation](network.py) · [Archive](../../../artifacts/campaign57_pilot/gln_network.json)

This is the coordinate version of the common-frame question suggested by the weight and summand arguments in `gln`. It connects the lift, transport, incidence, search, precision and assignment lines. It also distinguishes three tasks with different answers.

1. Can one invertible matrix serve all the local equations?
2. Without invertibility modulo $p$, how small can the determinant valuation of an integral lift be?
3. Which measurements preserve the **whole solution set through every future precision**?

Use vertices $1,\ldots,n$, $n\ge2$, and finitely many directed, possibly parallel, nonloop edges $e=(a,b)$ with height $h_e\ge0$ and unit $q_e\in\mathbb Z_p^\times$. The local nilpotent is $N_e=p^{h_e}E_{ab}$. The edge points from $a$ to $b$ according to the **diagonal equation**. At precision $p^k$ require
\[
 N_e F=q_e F N_e.
\]
Only these equations are imposed. The graph does not assert that a family at different places has such common coordinates.

## A cycle criterion with the original direction of motion

Write $\ell_e=(k-h_e)_+$. Put $O_i,I_i$ equal to the largest $\ell_e$ leaving and entering $i$, respectively, using zero for an empty family. With $x_i=F_{ii}$ the equations are exactly
\[
 x_b\equiv q_e x_a\pmod{p^{\ell_e}},\qquad
 v_p(F_{ij})\ge t_{ij}:=\max(I_i,O_j)\quad (i\ne j).
\]
Edges of depth zero can be dropped. Modulo $p$, an active vertex has its row or column zero away from the diagonal. Thus a unit matrix requires a unit diagonal at each active vertex.

It exists precisely when for every undirected circuit $C$, including two-edge circuits, the product $Q_C$ of gains along the traversal, **inverting on backward steps**, satisfies
\[
      v_p(Q_C-1)\ \ge\ \min_{e\in C}\ell_e.
\]
Necessity follows by multiplying congruences. For sufficiency take a maximum-depth spanning forest by adding edges in decreasing depth order whenever they connect distinct components. Set the root weights $\eta=1$ and propagate $\eta_b=q_e\eta_a$ exactly along the tree. Each omitted edge completes a cycle whose minimum depth is its own. Hence $\operatorname{diag}(\eta)$ works. The first failing precision is
\[
  1+\min_C\big(\max_{e\in C}h_e+v_p(Q_C-1)\big),
\]
with infinity allowed. For common $q$ the gain is $q$ to the signed length of the circuit. A directed cycle of arbitrary size with nontrivial gain has a failure detected by no proper subset of the edges.

## The exact determinant price is an assignment

The following algorithm gives the integer $s_i$ for the image ideal of each diagonal coordinate, including in the obstructed case.

* For each chord $e=(a,b)$ put the demand $(\ell_e-v_p(\eta_b-q_e\eta_a))_+$ at $a$.
* Propagate each demand in both directions along the tree, taking its minimum with each traversed edge depth. At a vertex take the maximum of the resulting demands, or zero. This is $s_i$.

In coordinates $y_i=x_i/\eta_i$ the tree requires equality to the prescribed depths. At a chord, $y_a\equiv y_b$ to the chord depth already, so the extra demand is necessary and sufficient. The propagated demands are necessary. If $s_i,s_j$ differ on a tree edge then both are at least its depth, by propagation. Thus $y_i=p^{s_i}$ realizes **all** the minima simultaneously. A single upward and downward sweep suffices.

Set $t_{ii}=s_i$. Then
\[
             \min_F v_p(\det F)=\min_{\pi\in S_n}\sum_i t_{i,\pi(i)}.
\]
The lower bound is the determinant expansion. For attainment take a cheapest permutation moving as few vertices as possible. Each nontrivial cycle must be strictly cheaper than its diagonal alternative. Keep the simultaneous diagonal above, put $p^{t_{ij}}$ in each selected off-diagonal position, and zero in all other off-diagonal positions. The only other determinant terms replace whole cycles by their diagonals. The optimum is therefore the unique term of least valuation, even at two. This avoids an assumption of freely generic entries over the residue field.

One also obtains the number of admissible matrices. For each vertex $i$ let $d_i$ be the depth of its parent edge, zero at a root. Choose in tree order. The diagonal contributes $p^{\sum_i(k-\max(d_i,s_i))}$ and the other entries $p^{\sum_{i\ne j}(k-t_{ij})}$. Units require every $s_i=0$. In that case multiply the count by
\[
     (1-1/p)^c \prod_{j=1}^z (1-p^{-j}),
\]
where $c$ counts nontrivial components and $z$ isolated vertices. Each connected component has one scalar choice modulo $p$. After separating the isolated block, the only unconstrained off-diagonals modulo $p$ have row with no incoming edge and column with no outgoing edge. Ordering the pure sources first, then the isolated vertices and then the pure sinks gives the indicated block triangular determinant, with internal vertices contributing their individual diagonal factors.

For a **connected** component of uniform positive depth $L$ put $\delta=\min_C v_p(Q_C-1)$ and $s=(L-\delta)_+$. All $s_i=s$. Let $b$ be the smaller of the two numbers of pure sources and pure sinks. Every off-diagonal costs $L$ except a pure source row matched to a pure sink column at zero. Among $m$ moved vertices at most $\min(b,\lfloor m/2\rfloor)$ such savings are possible. Disjoint source-sink swaps attain the resulting minimum
\[
                ns-b(2s-L)_+ .
\]
For $p=2,q=3,L=3$ a directed triangle and a triangle with one edge reversed both have diagonal costs $(2,2,2)$ and the same unit threshold. Reversal changes the optimum from six to five. Edge orientation therefore survives beyond the cycle test.

## A sharp simultaneous support bound

**At most $2n-1$ original edges preserve the whole solution set for all $k$.** This is a fixed selection before learning the required precision.

First keep at most $n$ edges whose diagonal rows $p^{h_e}(e_b^*-q_e e_a^*)$ generate the same lattice over $\mathbb Z_p$. A basis of the generated module modulo its own $p$-multiple lifts by Nakayama's lemma. Equivalently, select a row with an entry of least valuation, clear that column in the other rows, and continue with the residual rows. In the latter procedure retain the original rows that supplied those pivots.

At each vertex record the **least height** entering and leaving it, infinity if absent. For an active vertex the selected rows attain at least one of these two minima. Otherwise projection on that diagonal coordinate would give too small an ideal. Add at most one edge per vertex to cover both minima when they exist. At least one addition can be saved. If any vertex needs none we are done. Otherwise take a vertex attaining the largest of the $2n$ heights. If its missing height is that largest value, leave it uncovered. Every off-diagonal depending on this height depends only on the **minimum** of it and a height at another vertex that is no larger. If instead its already covered height is the largest, both heights there must be equal, since the smaller of the two is attained by the selected rows. The same saving applies. The diagonal and off-diagonal equations are now all preserved at once.

**Sharpness.** For $n\ge3$ use $p=2$ and label the vertices by a root $0$ and $n-1$ leaves. Use $n-1$ root-to-leaf edges with $(h,q)=(0,3)$, an oriented cycle on the leaves with $(h,q)=(1,3^8)$ and a single return $1\to0$ with $(h,q)=(2,3)$. Parallel edges in the unoriented picture are allowed. At modulus 64 each edge is indispensable.

* Removing $0\to i$ permits the single entry $32E_{ij}$ for a different leaf $j$.
* Removing the leaf edge out of $i$ permits $16E_{0i}$.
* Removing the return permits the diagonal $(1,3,\ldots,3)$. The leaf defect has valuation $1+v_2(3^8-1)=6$, while the return defect has valuation $2+v_2(3^2-1)=5$.

For $n=2$ take two forward edges $(0,3),(0,9)$ in height-gain notation and the reverse edge $(1,3)$. At modulus four the two corresponding diagonals and one off-diagonal unit certify the three omissions. This sharpness concerns preserving all answers, not only the decision that a unit exists.

The [tests](../../../test_composition57_gln_network.py) enumerate small matrix rings with the unreduced equations, include singular residues and their possible determinant lifts, and recompute witness determinants over the integers. The program uses a small permutation enumeration for the price. The assignment formula does not require enumeration in higher ranks.
