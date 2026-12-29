# One lost return and a choice of two operations

[Plan](fiftyseven/freecut.md) · [Dated records](fiftyseven/missed.py) · [Arbitrary arity](fiftyseven/conflicts.py) · [Clock results](../artifacts/campaign57/missed.json) · [Families](../artifacts/campaign57/conflicts.json) · [Tests](../test_composition57_missed.py)

A paid clock places a retained date on each first **reported** return, from a common home. Each slot runs independently to that flag. This buys a different route from the [flag-only controls](campaign57_twolaps.md). The initial cost is the sum of the recorded durations and one live position suffices if measured serially. Only the subsequent repair is priced below. A missed positive, or an indicated erasure read as zero at a positive, doubles one measured duration. An erased zero leaves the duration unchanged. New calls after the record are reliable. The client can request either arithmetic truth, both or the true durations. When studying delay, both individual truths must still be undecided.

**Result.** With $k\ge2$ supplied inputs and exactly one missed positive known by the end, the sum and product require incompatible first probes at only one kind of record, up to input order,
\[
                 (1^{k-2},\,2,\,2k\,;\ 2k).
\]
Here $1^{k-2}$ means that many entries equal to one. Each answer alone costs $k$, both cost $k+1$, and the worst extra price of buying a first probe before disclosure is one at optimum. Add a home requirement and all three prices double. The record is attainable on a complete board precisely when $2k$ is supplied. Allowing a completely reliable record as well changes the classification, and the extra price becomes unbounded with arity.

## The exact repair game

For a measured record $U$ the alternative indexed by $i$ has true duration $h_i=U_i/2$ at that slot and all other entries unchanged. Keep only admitted alternatives. If one duration lies outside the board, only its own halving can help. On a complete divisor board containing all entries, every even entry admits its half. Also keep the unmodified record when allowed. An indicated erasure in a single lap can make that record ambiguous only at the midpoint and only with the corresponding half. If the erased bit was promised positive there is no ambiguity.

The first useful call on slot $i$ comes at $h_i$. A return identifies that alternative. Otherwise all other alternatives survive. No interleaving beats testing a slot to completion first, since all earlier answers are fixed and other calls can be deferred. With home required the negative branch must buy the other $h_i$ on that position, regardless of the next slot. The negative branch always realizes the worst bill. Thus the price of an individual test is $h_i$ open or $2h_i$ through home.

Partition histories by the desired answer. If the unmodified history is present its block must be left unresolved along the all-negative branch. Otherwise any heaviest block can be left unresolved. **Test all alternatives outside that block.** This is sufficient in any order. Necessity follows since any two surviving blocks still require a test on the negative branch. Every first probe occurring in such a minimum cover is optimal. The program also solves the decision trees directly. The first-probe price assumes commitment to the first informative probe. Partial calls that do not reach the midpoint cannot supply a reply.

One consequence holds for **every** target on true durations. Sum the minimax repair prices over distinct measured records, allowing at most one miss. This equals the sum over distinct records with an indicated erasure of one possibly zero flag. For each optional record, every alternative outside the unmodified block contributes one paid probe. That same probe occurs exactly once as a separate midpoint ambiguity with the erasure indicated. All other indicated records contribute zero. A record outside the supplied set contributes zero to either sum. This identity includes home charges. It is an unweighted identity over records, with no assertion about the average over hidden histories. It need not survive [stopping mid-lap](campaign57_stopped.md).

| Clock | Exactly one miss, records | Both truths free but durations ambiguous | Open sum of repair bills for both truths | At most one, same sum | Indicated, same sum |
|---:|---:|---:|---:|---:|---:|
| 36 | 1,431 | 472 | 341 | 1,188 | 1,188 |
| 60 | 3,392 | 1,161 | 747 | 2,612 | 2,612 |
| 70 | 1,216 | 235 | 219 | 1,040 | 1,040 |
| 308 | 3,392 | 1,199 | 2,013 | 8,336 | 8,336 |

For example on 308, $(1,2;14)$ under exactly one miss means $(1,1;14)$ or $(1,2;7)$. Both answers are negative. Identifying the actual durations costs one. With at most one miss on this board the peak open fee for both truths is 308 and for true durations 462. With a visible erasure each falls to 154.

## Proof of the conflict classification

Write $S,P$ for the sum and product of measured inputs $a_i$, and $r$ for the measured output. Use $I$ for the even inputs, $W=\sum_{i\in I}a_i$, and $R$ for the output alternative if present. Let
\[
                       J=\{i\in I:a_i=2(S-r)\}.
\]
In the input alternatives the sum is true exactly on $J$, the product on all of $I$ or none. At $R$ the sum is true when $r=2S$ and the product when $r=2P$.

**Exactly one.** A variable product needs $R$ and $I$ and requires $P=2r$ or $2P=r$. Its partition is $R$ versus $I$. If the sum tests this partition too, any cheapest side works for both. Otherwise it must have a nonempty proper $J$ opposed to all other alternatives. A tie on either partition permits every first probe for that question. A strictly cheaper $I$ intersects either side of the other partition. The two optimal sets are disjoint precisely when the cheaper sides are $R$ and $J$, so
\[
                 r<W,\qquad 2\sum_{j\in J}a_j< W+r .
\]
The product of even inputs is at least their sum. Thus $2P=r$ cannot work. For $P=2r<2W$ all odd inputs must equal one. For $e=|I|\ge4$ even the minimum ratio $P/W\ge2^{e-1}/e$ is at least two, by increasing the entries from two. For $e=3$ unequal entries the smallest case is $(2,2,4)$, already at two. Equal entries cannot give a proper $J$. For $e=2$ the inequality $(a_1-2)(a_2-2)<4$ on the even pair forces $(2,z)$ with $z>2$. Then $r=z,\ S=z+k$. A nonempty proper $J$ forces $z=2k$. Both strict inequalities hold. The three half prices are $1,k,k$. The two tests costing $k$ answer different questions, the cheap one first adds one to either price, and testing either expensive one first still leaves one additional unit for the other question. This proves the claim, including the two orders of $(2,4;4)$.

**At most one.** A truth holding on the original record fails on every half-alternative. All tests are then required for that truth and it permits any first probe. Otherwise the tests required for each question are exactly its positive alternatives. For the sum these are $R$ or $J$, for product $I$ or $R$. Disjoint nonempty first sets occur precisely when
\[
  \boxed{\,P=4S,\quad r=2S\,}\qquad\text{or}\qquad
  \boxed{\,r=2P,\quad 2(S-r)\in\{a_1,\ldots,a_k\}\,}.
\]
In the first case $P$ ensures that $I$ is nonempty. The second case needs unit inputs. The example $(1,1,1,2;4)$ first occurs at arity four. With two inputs the first case alone survives. Solving $(a-4)(b-4)=16$ gives the unordered records $(5,20;50),(6,12;36),(8,8;32)$. Only the middle one occurs among the four clocks, on 36, with regret three open and six through home. For arbitrary $k$ take $(1^{k-2},5,4(k+3);10(k+3))$ on the $20(k+3)$ clock. Two positive alternatives demand separate probes costing $2(k+3)$ and $5(k+3)$. The minimax extra price is $2(k+3)$.

## Finite independent checks

For sorted inputs take largest $z$, remaining product $M$ and remaining sum $L$. For $P=4S$, $M\le4k$ and $(M-4)z=4L$. For $r=dP/e=S-x/2$ with $(d,e)=(1,2)$ or $(2,1)$, $M<2k$ and
\[
         (2dM-2e)z=e(2L-x)
\]
for a prefix entry $x$. For $x=z$ instead $(2dM-e)z=2eL$. The right sides are strictly positive. These bounds give a finite sorted enumeration at each arity without a cutoff on the clock size. The checker recomputes the permitted first sets from actual halved histories through arity 24. A separate bounded test enumerates input tuples and even outputs directly. With no unit inputs the optional family ends at arity four. Indeed $2^{k-1}>4k$ at $k\ge6$ and at five only all twos pass the prefix bound, giving $(16-4)z=32$ and no integral solution. The extra no-unit cases above arity two are $(2,3,10;30),(2,4,6;24),(2,2,2,6;24)$.

A missing location, a missing bit known to be positive, and a tolerated clean record give three different information sets. Even a single allowed clean case can overturn the arity dependence of the cost.
