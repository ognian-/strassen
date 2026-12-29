# When all pairs can be told apart but a population cannot

[Questions](fiftyseven/pintrees.md) · [Prediction after the first boards](fiftyseven/lastsplit.md) · [Proof for individual histories](campaign57_slopepairs.md) · [Full boards](../artifacts/campaign57/pintrees.json) · [Local classification](../artifacts/campaign57/lastsplit.json) · [Integral bases and positive populations](../artifacts/campaign57/twodates.json) · [Tests](../test_composition57_pintrees.py)

Suppose an observer is given the orders of two points $x,y$ of a cyclic group of order $N$. The observer can ask any number of signed addition questions with arbitrary prescribed first-return layers and at most one independent cycle **per question**. Two readings in one question have to use the very same pair. A population answer sums the number of completions over the pairs, or counts how many pairs pass a feasibility test. No cross-question identifier survives. The target is the pair up to common multiplication by a unit, or the number of pairs of each such type. Test every ordered layer pair including identity.

| Available questions | Every individual pair is recoverable exactly when | Every population is recoverable exactly when |
|---|---|---|
| Trees | $N\mid12$ | $N\mid12$ |
| Through one cycle | $N\mid840$ | $N\mid84$ or $N\mid120$ |

All the positive population statements admit **integer linear** decoders. This is a distinction between the joint response of an individual and a collection of histograms. Charging for simultaneous storage of many tests, charging gates or requiring direct movement gives different problems.

## Exactly five histograms

Let $o$ be order. The following **separate** histograms of pairs of orders are necessary and sufficient for all one-cycle questions on a population, on every clock.
\[
 \begin{split}
 &\big(o(x-y),o(x+y)\big),\\
 &\big(o(u+s v),o(2u+s v)\big),\qquad (u,v)=(x,y),(y,x),\quad s=\pm1.
 \end{split}
\]
Every bin is a question. Compute the two signs on the same pair, or add $u$ again to the first result. Each graph has exactly one cycle. The first pair alone already distinguishes the two old **positive** populations on 35 with $x=1$ and $y$ in $(6,2)$ or $(16,27)$. Both give the same separate signs. The joint bin $(7,5)$ has counts one and zero.

The substance of sufficiency is that a **single** diagram uses only **one** of the five lines, even including long paths, hidden variables and layer constraints. Apply the [integer minor expansion](campaign57_slopepairs.md#sufficiency-for-arbitrary-lengths-prime-powers-and-more-marks) separately in every subgroup term. Single-input orders are given. For every other new minor there are two nonzero determinants on the same rows and private columns, using $x$ and $y$ in turn as the last column. A nonzero summand is a matching. Two matchings in one determinant can differ only by flipping the sole cycle. The primitive form therefore has magnitudes $(1,1),(2,1)$ or $(1,2)$.

Here are the consistency details that prevent different minors from combining unrelated histograms.

* Compare one matching from each determinant. Their difference is a simple alternating path from $x$ to $y$, possibly with a disjoint alternating cycle. If a disjoint cycle occurs, flipping it in either determinant is possible. Its sign multiplier must be positive since cancellation would kill that determinant. The relative sign along the path is fixed by the path alone. Identify the last columns. A path of length $2k$ changes the permutation by a $k$-cycle and contributes $(-1)^{k-1}$ times the product of its edge signs. The other column factors and the order chosen for the rows cancel.
* If only equal magnitudes occur, both signs are covered by the first histogram. Otherwise suppose the $x$ determinant has two matching terms of the same sign and the $y$ determinant has just one. Comparing each of the two with that fixed third matching gives **two different paths**. A disjoint cycle would permit a second matching on the $y$ side as well. If the two paths coincided the two $x$ matchings would coincide.
* A connected graph with one cycle has at most two simple paths between the marks. Both are now accounted for, with the **same** relative sign. At their divergence along the path from $x$, the two distinct outgoing edges both belong to the $x$ matchings, because the $y$ matching is fixed. The divergence is therefore a variable vertex, reached after an even number of edges. Doubling the $y$ coefficient in any other minor would instead require that very divergence to be an equation vertex. This excludes the other orientation throughout the diagram.

Thus every required divisibility in every term uses the same profile. This works over prime powers because the integer index test uses the order of the primitive form even if a common factor was removed. Recombination gives the count and hence feasibility. Separate components either contribute constants by unit transport or have just one component containing both marks. The tests independently scan all signed three-gate connected supports on six slots up to renaming private slots, checking **all** marked minor profiles in each.

## Sharp obstructions with positive populations

Use $x=1$ on the indicated clock. The five histograms agree on each pair of rows in this table. The final column is one legal two-cycle test along $x-y,2x-y,3x-y$.

| Clock | First list of $y$ | Second list of $y$ | A triple of orders with counts one and zero |
|---|---|---|---|
| 35 | 3, 9, 26, 32 | 4, 12, 23, 31 | $(35,35,1)$ |
| 56 | 17, 5 | 33, 45 | $(7,56,4)$ |

On the full-order layer there are 24 distinct individual profiles in either case. The ranks of the five histograms together are 23 and 22. On 35 the displayed difference is primitive and spans the rational kernel, so four against four is smallest on this layer. On 56 even the separate terminal histograms of **this** distinguishing two-cycle path agree. Keeping its dates together matters. These positive examples persist in every containing clock by scaling the points into its subgroup, since all the orders in the five profiles are unchanged.

Conversely, [twodates](fiftyseven/twodates.py) verifies the following endpoints by integer elimination, separately on each ordered pair of layers. For each orbit choose $x=N/m$ and one $y=(N/n)w$ per unit $w$ modulo $\gcd(m,n)$ lifted to a unit modulo $n$. The Chinese remainder theorem gives exactly the orbits. Make one indicator row per possible bin. A unit pivot clears its column integrally. If any nonunit block remains, reduce that block by Smith reduction. All nonzero invariant factors here are one.

| Clock | Ordered layer pairs | Tree rank | One-cycle rank | Orbits |
|---:|---:|---:|---:|---:|
| 12 | 36 | 50 | 50 | 50 |
| 24 | 64 | 100 | 110 | 110 |
| 84 | 144 | 300 | 450 | 450 |
| 120 | 256 | 590 | 770 | 770 |

The tests descend to each divisor by restricting to its layers. Among divisors of $840=8\cdot3\cdot5\cdot7$, avoiding both 35 and 56 means dividing 84 or 120. The individual classification below excludes the remaining boards even for unit populations. This proves the table at the start.

## First-return orders as a last-digit coverage problem

Take any of the [complete lists of primitive linear forms](campaign57_slopepairs.md), closed under sign choice and exchange. Work on one supplied primary component at a time. When the two input orders there are $p^{g+d},p^g$ with $g>0,d\ge0$, choose the common-unit representative
\[
                       x=1/p^{g+d},\qquad y=w/p^g .
\]
The remaining point $w$ is a unit modulo $p^g$. A form $ax+by$ varies in order only if $v_p(a)=d$ and $p\nmid b$, by comparing the two summands and using primitivity. It then measures the depth of agreement of $w$ with
$-(a/p^d)b^{-1}\pmod{p^g}$. Call these possible targets the centres. A zero input adds no obligation.

**Criterion.** In each sibling set at the last digit, at most one unit child can lack a centre. Two uncovered siblings agree in depth against every centre. Conversely covered leaves are identified by an exact hit. Two uncovered leaves under different parents are distinguished by a centre in the first parent, since each such parent has a covered child. At depth one this means covering at least $p-2$ residues among the $p-1$ units. The sole unit of the two-clock is automatic. This criterion applies separately to every $g,d$ with $g+d$ at most the available height. A split on any axis yields a split of global orders, and a missed pair can be placed on that axis alone.

For each budget the complete boards are therefore precisely the divisors of one maximum board. The possible primes stop at the number of signed ordered slopes plus two. At any odd prime the comparison with $g=1$ fails once the necessary coefficient $p^d$ exceeds all entries. At two use $g=2$ instead. This makes [the census](fiftyseven/lastsplit.py) finite. The archived table gives every axis, its maximum height and the next failed split on every admitted axis. It checks against direct evaluation of orders for small boards.

| Cycles | Distinct prime axes in the maximum | Largest | 2-height | 3-height | Axes improved over forward-only programs |
|---:|---:|---:|---:|---:|---:|
| 0 | 2 | 3 | 2 | 1 | 0 |
| 1 | 4 | 7 | 3 | 1 | 0 |
| 2 | 8 | 19 | 4 | 2 | 0 |
| 3 | 14 | 43 | 5 | 2 | 0 |
| 4 | 29 | 109 | 5 | 3 | 0 |
| 5 | 60 | 283 | 6 | 3 | 0 |
| 6 | 130 | 751 | 7 | 4 | 2 |
| 7 | 293 | 1,999 | 8 | 4 | 22 |
| 8 | 666 | 5,407 | 9 | 5 | 65 |

The forecast of 24 at zero cycles failed because the unequal orders 8 and 4 have two unit ratios but only one response. At one the axes are $2^3,3,5,7$. At five the included primes first develop a hole, 271. At six the improved clocks are 683 and 743. On 683 the forward tests leave four nonzero ratios uncovered, $94,109,574,589$. The simultaneous tests cover all. On a prime clock a covered ratio can be tested by equality, so this also separates the two **population** capabilities there. At seven the simultaneous tests first buy a new **height**, $37^2$, and at eight they buy $61^2$. No completeness claim for arbitrary joint populations through eight cycles follows from the individual table.

## The exact price of a retained order on 60

For the two-input case [pintrees](fiftyseven/pintrees.py) measures a sequence of available histograms. Start with the two signs separately. Add the four repeated-input **final** orders as separate histograms. Replace these by their respective paired readings. Add the joint opposite signs as well. Finally add each of the four three-date traces obtained by repeating one input once more. This last family is only a subfamily of the two-cycle tests.

| Grid | Tree rank | With the separate terminal readings | With paired readings | All one-cycle questions | With three-date traces | Orbits |
|---:|---:|---:|---:|---:|---:|---:|
| 3 | 5 | 5 | 5 | 5 | 5 | 5 |
| 35 | 34 | 54 | 62 | 62 | 63 | 63 |
| 36 | 130 | 148 | 150 | 150 | 170 | 170 |
| 60 | 300 | 345 | 350 | 350 | 350 | 350 |
| 70 | 136 | 216 | 248 | 248 | 252 | 252 |

On 60 take $x=3$ and compare $(9,51)$ with $(21,39)$ for $y$. All six terminal histograms agree. The bin $(5,4)$ of $(o(x+y),o(2x+y))$ has counts one and zero. Any one of the four kinds of paired readings globally suffices to repair the deficit. If scalar counts are bought separately after the terminal data, exactly five additional counts suffice. Use that same positive-sign pair of orders in the following bins.

| Input layers | Bins to buy |
|---|---|
| 20, 20 | $(5,4)$ |
| 20, 60 and 60, 20 | $(15,12)$ once on each |
| 60, 60 | $(5,12),(15,4)$ |

The rank gap gives the lower bound for linear readings. An integral kernel difference can be split into two positive populations. The augmented measurement matrices admit integral decoders by the same pivot checks. This counts scalar answers, with unrestricted independent tests. Retaining individual addresses would be a different resource.

## A point kept outside the two-slot boundary

For trees and a fixed observer $z$, all signed subset-sum orders of $x,y,z$ are necessary and sufficient for an **individual** history, by the [many-mark theorem](campaign57_slopepairs.md#sufficiency-for-arbitrary-lengths-prime-powers-and-more-marks). The [full archive](../artifacts/campaign57/pintrees.json) prices every available observer order.

On $E_3^2$ the two possibilities are equality and opposition. A fixed nonzero observer doubles the individual state count from two to four, costing one extra bit. One sign comparison with $x$ already suffices after the old state is known. The square with equalities at one side and opposition at the other has no joint assignment, even after pinning. On the full 60-clock an order-five pin raises 300 possible tree states to 850 with all pairwise pin comparisons and to 1,150 with the ternary tests. Arbitrary continuations distinguish 1,250. For a generator the successive counts are 300, 2,448, 3,312 and 3,600. For example $z=12$ and $(x,y)=(2,4)$ or $(2,16)$ agree in every pairwise observation. The order of $x+y+z$ is respectively 10 or 2. Thus **adding an observer and admitting a joint question about that observer have separate prices**.
