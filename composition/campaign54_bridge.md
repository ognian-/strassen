# Campaign LIV assessment · A common experiment for the three handoffs

[Proposed scope](campaign54_plan.md) · [Try the six labels](campaign54_bridge.html) · [Error and descent sets](campaign54_stability.md) · [Counted histories](campaign54_centroid.md) · [Protected digits](campaign54_digits.md) · [Hodge cycles](campaign54_hodge.md) · [Checker](liv_pilot/bridge.py) · [Certificates](../artifacts/campaign54_pilot/bridge.json)

**Can an inexpensive change of order reveal a decision that all the current measurements miss?** The three proposals meet on the same set of labelled objects. A distribution on weight-three messages is a distribution on six-step parity words with three odd steps. Its twenty coordinates also index the middle-degree monomials on six projective lines. This gives a precise meaning to the hidden part of the distribution. An exact formula identifies the single coefficient measured by a Collatz observation on that hidden part. A second [error formula](campaign54_stability.md) connects the price of reading all of it to alternating permutations.

## The smallest decision experiment here

Use the [eleven-slot schedule](campaign54_digits.md#global-finite-certificate) and the twenty subsets of size three, with chronological positions numbered from zero. Consider two positive prior laws
\[
             P_\pm(S)=\frac{4\pm3z_S}{80},\qquad
             z=(h_0-h_1)(h_2-h_3)(h_4-h_5).
\]
Here $z_S$ is the signed coefficient of $h_S$. This matching differs from the one exhibiting the [modulo-nine versus modulo-fifteen switch](campaign54_digits.md#pairwise-counts-can-hide-a-change-of-optimal-code). In this example the two laws agree on every pairwise marginal **and on the mean affine offset for every cyclic reading**.

| Observation or action | $P_+$ | $P_-$ |
| --- | --- | --- |
| One valid optimal class charged a single bit | 14, 21, 26, 28, 35, 38, 41, 49 | 14, 22, 25, 28, 35, 37, 42, 49 |
| Its mass for the indicated prior | $44/80$ | $44/80$ |
| Optimal supplementary mean with the prior known | $116/80$ | $116/80$ |
| Mean of the optimal common minimax code | $120/80$ | $120/80$ |

Every other message can use one of two two-bit words. [Enumeration](liv_pilot/bridge.py) bounds every independent class by 44 and checks the bipartite remainder. The uniform mixture forces any code used for both signs to pay at least $120/80$ on one sign. The uniform winning class is closed under complement, while $z_{S^c}=-z_S$. Its code attains that bound on both. Thus identical observations conceal a strict decision loss even in this tiny family.

Now change order `012345` to `012435` and read cyclically from position one in the new order. The six signed offset sums against $z$ change from $(0,0,0,0,0,0)$ to $(0,16,0,0,-16,0)$. The two expected readings differ by $6\cdot16/80=6/5$ at the stated position. **One adjacent swap is necessary and sufficient for this distinction** with the allowed aggregate probes. Knowing a mean exactly is a population experiment. Learning which prior generated finitely many messages costs extra.

## Which coordinate does an offset read?

Let $\Omega$ be the $p$-subsets of $2p$ ordered positions. Put $Dg(A)=\sum_{S\supset A}g(S)$ for $|A|=p-1$. Suppose $Dg=0$, for instance when $g$ is the difference of two populations agreeing on those marginals. Then $g$ annihilates every polynomial of degree less than $p$ in the membership indicators $x_i$. Indeed summing the equations above an $r$-subset counts each extension $p-r$ times. Work over the integers or rationals. This kernel is the [primitive lattice](campaign54_hodge.md#correcting-the-primitive-identification) with its matching basis. The $x_i$ here are Boolean functions. The squarefree cycle ring is used to index the coefficients.

Let $B(S)$ be the offset in $2^{2p}y=3^p x+B(S)$ when the odd steps are at $S$. For the last half $J=\{p,\ldots,2p-1\}$ one has
\[
                  \boxed{\ \sum_S g(S)B(S)=4^{p-1}g(J).\ }
\]

**Proof.** The exact ordered expansion is
\[
 B(S)=\sum_i2^i x_i\prod_{j>i}(1+2x_j).
\]
On the weight-$p$ slice all degrees above $p$ vanish, and all lower degrees disappear against $g$. The coefficient at a given $p$-subset is $2^{p-1}2^{\min S}$. Write
\[
  2^{\min S}=1+\sum_{k=1}^{p} 2^{k-1}\mathbf 1_{\min S\ge k}.
\]
For $k<p$ this last indicator is $\prod_{j<k}(1-x_j)$ of degree less than $p$. At $k=p$ it picks out $J$ alone. The claimed coefficient follows. The same proof for $\sum_i u^i x_i\prod_{j>i}(1+(v-1)x_j)$ gives $u^{p-1}(u-1)(v-1)^{p-1}g(J)$. The ordered dependence is essential.

For any reordering transport the address $J$ along with it. For each ordered word use its unique positive representative in $[1,2^{2p}]$, guaranteed by the [parity cylinder argument](campaign54_centroid.md#a-positive-theorem-and-a-smallest-strict-failure). Reordering generally requires a different starting integer. The checker recomputes offsets from actual endpoints on those representatives. These are aggregate measurements of the population. At the individual-word level the offset and weight already determine the word.

## Three exact prices for a sequence of orders

Declare an experimental protocol. One checkpoint fixes a linear order of the labels and can ask for mean offsets from any cyclic root. Charge every scalar asked for. Between checkpoints charge adjacent interchanges in the displayed order. The initial order is given. The unknown is an arbitrary element of the rational primitive sector or an integral difference in it. The exact lower marginals and a reference for subtracting the known contribution are public. The task is recovery by linear observations.

* **One order has rank $p$.** Opposite roots see complements, and $g(J^c)=(-1)^p g(J)$ by inclusion–exclusion. In the matching basis for the current order, each consecutive half meets every edge of exactly one noncrossing matching in one endpoint. All chords must cross between the two intervals in reverse order. Thus on the matching basis each root gives one signed coordinate, and the $p$ pairs of opposite roots give distinct coordinates. In a single fixed basis, later readings can combine several coordinates.
* **A single swap adds at most one direction.** Only two complementary halves change membership at a boundary swap. Their readings are proportional. A sequence of $s$ swaps can therefore span at most $p+s$ dimensions even if every intermediate order is available.
* **Three lower bounds.** Writing $d=C_p$ for the Catalan dimension, one needs at least $d$ scalar readings, $\lceil d/p\rceil$ checkpoints and $d-p$ adjacent swaps. The argument also covers adaptive exact queries on the unrestricted linear sector by following the all-zero branch and taking its common kernel. Arbitrary permutations without a swap budget can address every subset. The unit minor of the matching basis then shows that $d$ readings suffice after the common scalar division.

The [explicit routes](../artifacts/campaign54_pilot/bridge.json) attain all three bounds **simultaneously** through six pairs. Divide the measured differences by $4^{p-1}$, then the square readout matrix on the integral primitive basis has determinant $\pm1$.

| Pairs | Dimension and paid readings | Checkpoints | Adjacent swaps | Common multiplier | Normalized determinant |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1 | 1 | 0 | 1 | −1 |
| 2 | 2 | 1 | 0 | 4 | −1 |
| 3 | 5 | 2 | 2 | 16 | 1 |
| 4 | 14 | 4 | 10 | 64 | −1 |
| 5 | 42 | 9 | 37 | 256 | 1 |
| 6 | 132 | 22 | 126 | 1024 | −1 |

These are constructed certificates. Candidate batches used distinct swap positions modulo $p$ and a binary rank-increase test. The final validation uses actual parity offsets and exact integer determinants. In particular full binary rank alone cannot exclude an odd index. The $2p$ labels are always distinct. An order change here is a physical rearrangement of the observation menu. It need not preserve all noncrossing diagrams in the original order, nor does it cost the same as a directed Temperley–Lieb generator.

## For a whole family of priors even the decision needs five readings

The one-swap saving above depends on knowing that only two laws are possible. Keep the same schedule and allow **all positive laws with the uniform pair marginals**. In the exact aggregate protocol, choosing an optimal deterministic sender code or merely returning its minimum mean requires **five scalar readings, two checkpoints and two swaps** in the worst case, even with adaptive choice. The three bounds are attained together. The lower bound already holds on 61 laws, each realized by 200 observations.

### A tie in the interior

Use the five matching products in the following order, orienting each factor from the smaller label to the larger one. Adjacent digits in each group specify a pair.
\[
    01\,23\,45,\quad 01\,25\,34,\quad 03\,12\,45,\quad
    05\,12\,34,\quad 05\,14\,23.
\]
Write $z_S$ for the five coefficients at $S$. Use the base weights $w_S=5+z_S\cdot(0,3,1,2,2)$. They sum to 100 and lie between 1 and 9. Their pair marginals agree with five copies of every mask.

On these weights the best short class has mass 50. For an upper certificate cover the vertices by the following cliques, taking the indicated multiplicities.
\[
\begin{split}
 &6(13,28,44),\quad 4(19,35,50),\quad 2(7,14),\quad
 5(7,37),\quad 5(11,42),\quad (21,37),\\
 &3(22,38),\quad 5(22,52),\quad 7(25,41),\quad
 4(26,42),\quad 8(49,56).
\end{split}
\]
Their multiplicities total 50 and cover every mask at least its weight. An independent one-bit class meets each clique at most once. The following five independent classes have bipartite remainders and tie at 50. The [certificate](../artifacts/campaign54_pilot/bridge.json) uses the literal deletion graph. Each row vector sums $z_S$ over that class.

| Class charged one bit | Coefficient sums |
| --- | --- |
| 11, 14, 25, 26, 28, 35, 37, 38, 49, 52 | $(0,0,0,0,0)$ |
| 7, 11, 13, 21, 22, 25, 26, 35, 49 | $(0,2,-3,1,0)$ |
| 7, 11, 21, 22, 25, 26, 35, 44, 49 | $(0,1,-4,3,0)$ |
| 11, 14, 22, 25, 26, 28, 35, 37, 49 | $(-2,1,0,1,0)$ |
| 14, 25, 28, 35, 37, 38, 42, 49, 52 | $(-2,1,2,-2,2)$ |

For a primitive change $g(S)=z_S\cdot v$, the five one-bit masses change equally only along the line $v\propto(2,2,2,2,1)$. The last four rows have first four columns of determinant $-10$ and annihilate this vector. On that line the entries at masks 7 and 14 are in the ratio $1:-2$. In particular **any nonzero primitive change with entries in $\{0,1,-1\}$ breaks the tie**.

### Why four adaptive readings always miss a change

Identify a triple containing label 5 with an edge $ij$ on the other five labels. Give the complementary triple the negative value. The primitive condition becomes zero sum of edge values at every vertex. The equations for pairs $i5$ impose those sums. For the other pairs the total on the three edges avoiding $i,j$ equals the value at $ij$, by subtracting the two incident sums from the zero total and adding back the common edge.

Follow the algorithm on the base law $2w/200$. Each offset query inspects a single edge up to sign on differences. Even with four distinct queries, six edges remain. Over the binary field the five vertex parity equations have rank at most four, since their sum vanishes. Adding an even-size constraint leaves a nonempty even subgraph of even size. Its nonisolated part is connected since two disjoint cycles would need six vertices. Take an Euler tour and alternate signs. This gives a nonzero primitive $g$ of unit entries on its support, zero on every inspected edge.

Both perturbed laws $(2w\pm g)/200$ have full support and give the same entire adaptive transcript as the base. Let $a,b$ be the smallest and largest changes in the displayed short-class counts under $g$. Their difference is at least one. On the two laws, separate choices cost at most $300-b$ and $300+a$ supplementary bits in total per 200 messages. Any fixed code costs at least 600 across the two populations because their mixture is the base law. Thus no action is optimal on both, and the optimum price changes from the base on at least one. A deterministic common choice incurs regret at least $1/200$ bit per message somewhere.

The supports are the 15 four-cycles and the 15 pairs of triangles meeting at one vertex. Each admits two opposite balanced signings. The base and these sixty laws suffice against every policy. Of 210 four-edge query sets, 195 leave one such support and 15 leave three. One checkpoint exposes three edges. At most one swap exposes at most four distinct edges, even if both orders are measured. Conversely the five readings on the two-checkpoint route reconstruct the whole prior. With its exact weights one can optimize over finitely many prefix codes since redundant unary branches can be removed.

The restriction to offset queries matters. If arbitrary real functions of the law are free, the edge argument does not apply. This example separates a promise about two priors from a rule that must work for every positive prior on the same pairwise data.


## Why this should change LIV

1. **Ask for an all-size construction or an obstruction.** Can a schedule of adjacent swaps keep contributing a new integral coordinate at every step and at every paid checkpoint? At seven pairs the joint lower bounds are 429 readings, 62 checkpoints and 422 swaps. Verify the integral inverse and its [error amplification](campaign54_stability.md), with a second arm allowing rational reconstruction only. Test whether a frozen set of allowed swaps, a compulsory intervening read or one missing root destroys attainability. Compare with [stock payments](campaign53_stock.md) and [directed generator detours](campaign54_hodge.md#a-distance-and-a-directional-obstruction).
2. **Reverse the objective.** Determine the cheapest order for a decision, then test how much of the primitive lattice it actually recovers. Keep both six-label perturbations. Vary a nonuniform prior on physical names, introduce a damaged measurement and charge finite-sample estimation and installation separately. Compare the one-swap decision on two priors with the two-swap lower bound for all 61 test laws. Identify the first regret allowance that makes a cheaper uniform decision possible.
3. **Carry the same count into the chart.** Use the exact alternating sums to obtain two distributions agreeing on every smaller exterior table. Test whether a counted separator, a prefix price or a schedule recommendation changes. In reverse translate a mistaken merge in the tree or PRIMEGAME chart into a signed difference on a declared common population and identify the first visible order. Do not assume a Boolean subset structure without specifying the legal records and maps.
