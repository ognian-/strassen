# Campaign LXVI · Inverting a supported action

[Plan](campaign66_plan.md) · [Prediction before testing](campaign66_quartic_forecast.md) · [Independent checks](../test_composition66_quartic.py) · [Arithmetic comparisons](campaign66_strata.md)

Work on the smooth Fermat quartic sixfold $X$. For the universal receiver the supported primitive rational Hodge subspaces must span all 1107 dimensions. The local inversion instead starts from the node data of a given section. Prices in **degree**, number of **equations**, and bits on an **integral lattice** have different meanings.

* [Resolution, signed pairing and damage](campaign66_quartic_lift.md). The sixfold local square contributes $-\sum\delta_i^2$. The unmarked pole test on 128 nodes recovers one line, independent geometric calibration then recovers the held-out pairing $-128$. Sharp minimum weights for arbitrary node coefficient losses on the four nontrivial branches are $128,96,72,128$.
* [A mixed degree theorem](campaign66_quartic_mixed.md). Every product of arbitrary linear factors and diagonal quadrics, with any complex coefficients and placements, requires degree **eleven** for universal detection. The previously successful eleven hyperplanes still attain the answer. The unrestricted price remains 5–11.
* The [diagonal list study](#intervening-on-the-two-shortest-trials) below proves a local exclusion even for arbitrary individual diagonal replacements and a tight range for the cost of protecting a particular eleven. Separate from that, changing just one member in each of two minimal linear stocks settles both earlier arithmetic questions.
* Exchanging two marked directions at once brings back the missing odd return on an edge, at the exact cost of transporting the radical itself.

## Intervening on the two shortest trials

Use the masks and coefficients of [LXV](campaign65_quartic_diagonal.md#eleven-succeed-and-seventeen-tolerate-an-arbitrary-loss), with site zero low. The arrays NEAR and PANEL in the [old producer](sixtyfive/quartic.py) are the ten with two defects and the successful eleven. Keep the full complex rank test. Full purchases have $a_j=(-1)^{h_j}i^{C_j}$ with a four-site cut $C$. Normalize $C,h$ to have final bit zero by overall scale. In an even sector $T$ of size $2s$ the donors balance $T$ and at least $s+1$ are needed. For every half-set $S$ both values of the bit
$$
                     h\cdot T+C\cdot S
$$
are needed among the donors, by the [complementary word projection](campaign65_quartic_diagonal.md#the-sign-obstruction-on-full-rows). For survival of one arbitrary deletion, add one to each of the three demands.

**At ten, no single exchange works, even for an arbitrary irreducible diagonal replacing any member.** Delete each member. For every failed sector a new purchase has to contribute. Every group $G$ of equal nonzero squared coefficients up to sign must therefore meet $T$ evenly by the matching rule. Moreover for every failed bit on $(T,S)$ the donor must see at least one of the opposite words. That requires $2|S\cap G|=|T\cap G|$ in each group. The [group ledger](../artifacts/campaign66/quartic_gaps.json) gives only mask 255 in every case. After scaling, all squares are therefore $\pm1$. The signed equality $2\sum a_j^2=\sum_{j\in T} a_j^2$ on the failed sectors leaves, successively, just the following possibilities on the ten deletions, with a dash indicating none.
~~~
-  102  51  -  60  -  -  53  58  -
~~~
These are full cuts. All 128 sign masks on each of them fail a required bit, as recorded by [direct testing](../artifacts/campaign66/quartic.json). Thus none of these fixed nine-item sublists can even be extended to ten by leaving the full alphabet. An improvement elsewhere will require a change of more than one purchase.

**On the eleven, the supplemental cost among full purchases is five or six.** The old six attain. Among all sign and rank tests, 72 sectors need help. For lists of one to five additional cuts, the numbers balancing every such sector are $0,0,4,5011,152869$, with repetitions allowed and order ignored. Consequently this packing test alone would allow three additions. Include every failed bit by requiring the disjunction of its possible affine equalities on the supplements. Repeatedly reduce each by all forced equations over the binary field. An identically true equality discharges a clause, a false one is discarded, and a single remaining equality is forced. No three cuts survive, and only four lists of four cuts survive. See the [propagation check](sixtysix/quartic_gaps.py).

For these last four, first keep the 128 signs on each row passing the demands it alone can help. The remaining counts are
$$
             (16,16,16,8),\ (128,128,128,128),\ (8,16,8,32),\ (16,8,8,64).
$$
For each choice on the first two, intersect the sets of choices on the other two satisfying **each still missing demand**. All intersections are empty. The [direct enumeration](sixtysix/quartic_suffix.py) and [ledger](../artifacts/campaign66/quartic_suffix.json) include the second case where every row alone looks viable. This proves the claimed fixed-list lower bound without treating a small modular rank as an upper bound. Globally, unrestricted diagonal lists still have price **9–11** in equation count and **10–17** under one loss.

## A single replacement removes both formerly common arithmetic losses

Keep the [integral Betti lattices and Fourier normalizations](campaign65_quartic_stock.md#the-actual-betti-cost-of-the-28-and-56-triple-stocks). An equation supplies all integral vectors in its rational support, modulo the ambient class. The old real and Gaussian menus REAL and GAUSSIAN are in the [LXIV producer](sixtyfour/quartic.py), with code $ijkrs$ for $x_i+i_{\mathbf C}^r x_j+i_{\mathbf C}^s x_k$. Change one entry each.

| Menu | Replace | By | Rank at two | Sparse unit counts in the three sectors | Integral quotient |
|---|---|---|---:|---|---|
| Real, 28 | 01202 | 14702 |910|28,350,517|$\mathbf Z/47$|
| Gaussian, 56 |03531 |01510 |1036|56,416,542|zero|

The [new calculation](sixtysix/quartic_stock.py) and [minor ledger](../artifacts/campaign66/quartic_stock.json) use the actual Pham parity columns with the successive local halvings of LXV. Full parity rank gives rational fullness, hence minimality at the old price by the one-pair sector. In the odd calculation retain the variable number of residual coordinates after elimination at Gaussian pivots of norm a power of two. Use real and imaginary integer coordinates, including each row times $i$. The remaining minor sizes are thus $0,0,30$ and $0,8,36$ at respective target ranks $(28,350,532)$ and $(56,420,560)$. A modular run selects minors. Exact fraction-free determinants and their gcd bound every odd index. The three odd bounds in doubled coordinates are $1,1,47^2$ and $1,1,1$. For the real list doubling gives two identical blocks, so the index divides 47. [Direct modular elimination](sixtysix/quartic.py) on the six-letter sector gives rank **531** at 47, proving equality.

Thus neither the parity failure nor the real odd factor 63 was forced on shortest lists. The Gaussian list is integrally optimal. The real list traded the primes two, three and seven for a single new prime. If a separate correction from either of the two minimal real stocks is permitted, their sum gives the full lattice since the two indices 126 and 47 are coprime. This rediscovers the effect of a **single** new purchase, with the old and new list differing in one place. These are Betti results. No integral geometric cycle obtained by dividing a representative is assumed.

## Interchange two directions in the moving marked lattice

Use the [LXV meridians](campaign65_quartic_glue.md) on $p,u,e,d$ with $q=p-d$, $v=2p+2u-e$. Add a **common** geometric interchange of the two edge directions. To implement it, allow projective frame motion of the whole complete intersection. Starting at the marked base level move the two coefficients $d_j$ of those directions to the exchanged list through positive values close to one. The base levels stay off the discriminant. For four vertices also move the two coefficients in $\tau_4$ along an exchange path of distinct nonzero complex numbers avoiding the other coefficients. For three vertices $\tau_3$ was already symmetric. The compact path satisfies the [old smoothness estimates](campaign64_quartic_glue.md#an-actual-comparison-with-a-common-interior) uniformly. At the ends identify by transposing the two projective coordinates, implemented by a path of projective changes from the identity to this transposition. This closes a loop of smooth complete intersections. It allows moving the ambient equation along the last path. Equivalently one can work with an explicitly supplied endpoint frame identification. This is additional permission compared with based loops of sections on the fixed Fermat model.

Near each vertex the $\tau_r$ term tends to zero on the compact local tests, and the coefficient exchange is small on the regular fibers. Thus in the limit the transport along that part uses the fixed labels, followed by the transposition. The oriented action persists for all sufficiently small parameters by homotopy on the regular paths. By the [edge and face orientation test](campaign62_quartic_loops.md#the-chamber-edge-signs-and-faces) this takes $(v,p,q,u)$ to $(-v,-q,-p,-u)$. The diagonal relation in the common radical is preserved because the same frame moves at all vertices.

Postcompose with the old diagonal letters $(AZ)^2$, negative identity on $p,u$ and identity on $e,d$. The new return $S$ has **identity projection** with
$$
     p\mapsto p+d,\qquad u\mapsto u,\qquad
     e\mapsto -e+2d,\qquad d\mapsto d .
$$
Thus the old forbidden unit $d$ return on $p$ is now realized, but only with changed radical frame. In fact $S^2$ is the old translation by $2d$ on $p$. Conjugation of the old translations by $S$ preserves their lattice, as $e$ feeds only an even multiple to $d$. For an old diagonal return $M\in\Gamma_0(2)$, conjugation adds $d(1,0)(M-I)$ to its lower block, again permitted since $M_{11}$ is odd. This proves that the new group has precisely two cosets, detected either by the radical reflection or by parity of the $d$ coefficient on $p$. At several vertices the coset bit is common. Allowing an independent reflection at one end would fail the diagonal gluing relation.

For a finite return test choose the two old binary kernel words per vertex as in LXV, with the new common $S$ applied **first** or omitted. On any constant tuple of inputs $S$ changes it by a diagonal radical, invisible even after arbitrary choices of the old words. The old 49 and 225 prices on constant $u$ at three and four vertices are unchanged. Before the input is known the prices become **128 and 512**. Indeed a single supported $u$ detects both individual choices, and a single supported $p$ detects the new bit by the parity just proved. The receiver can also reconstruct by retaining exactly these labels. This both realizes a missing odd continuation and explains why repeating the same marked input everywhere can never diagnose it.

## What are the new deep connections between the recurring lines that the past campaigns revealed?

* A geometric lift fixes the signs in a coding problem. In reverse a product of two oriented triangles, assembled by the Catalan matching identity, predicts 72 rather than 128 as the sharp failure threshold on one branch. The residue rows and geometric pairing show which lost observations would actually matter for a global action.
* The incidence of missed word coordinates forces a small graph in the mixed comparison. In reverse its $4\times4$ permutation matrices bound the projected Vandermonde triple measurements. This is a geometric necessity beyond counting which words a detector touches.
* On the [arithmetic side](campaign66_strata.md) a two-sheet transfer detects an odd antisymmetric reading even before a Hodge or field check. Returning the permitted Galois action reveals exactly which pair of divisor character types would have to mix. The opposite experiment on the marked motion changes an integral parity restriction while keeping the projected action identical.

## Research omissions and constraints

No policy exclusions in these studies. Time-limited exploratory searches for a five-row full supplement did not produce an improvement. The stronger lower bound on this fixed list uses independent exhaustive sign tests for four supplements. Preliminary elimination and replacement searches were shortened or stopped when redundant. Two direct products of sign masks were cut off for runtime and replaced by an exact intersection test. The omitted general cases are the global diagonal optima, unrestricted single-equation price, arbitrary mixed quadratic coefficients beyond the indicated extensions, saturation of some minimal real list, and motion beyond the specified letters and common frame. The computations use the LXIII conservative cutoff for cyclotomic row growth and prove only the stated rank inequalities. The [arithmetic chapter](campaign66_strata.md#research-omissions-and-constraints) records separate descent and realization limits.
