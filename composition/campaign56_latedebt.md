# LVI · When must the first swap repair two edges?

[Prior contract](campaign55_debt.md) · [Prediction](fiftysix/history_forecasts.md) · [Paths](fiftysix/latedebt.py) · [Record](../artifacts/campaign56/latedebt.json) · [Checks](../test_composition56_latedebt.py)

**Without intermediate quota floors, strict initiation always attains endpoint distance.** For provisional initiation the first finite gap of at least two comes at eight pairs. It grows without bound even at depth two. With floors, six pairs already suffice for both rules. The two reserved replacement slots bring one of the LV nonzero peaks down to two.

## Eliminating the search over paths

Use distinct positive representatives, equality of $d$ low ternary digits as the forbidden relation, and equal quotas at early and final dates. Let $S_h$ contain the early optima extended to full permutations with at most $h$ blocked edges. Write $T$ for the final optima. The endpoint metric is the number of positions minus the number of cycles of the relative permutation. With no floor and with every edge required legal after each swap, the strict and provisional distances are exactly
$$
          \operatorname{dist}(S_0,T),\qquad \operatorname{dist}(S_1,T),
$$
with infinity for an empty set. Compare the second to the unconstrained endpoint value on all early completions.

For a legal current position choose a nearest target. A swap between two positions in one nontrivial relative cycle splits it and shortens the remaining distance by one. Suppose no swap in a cycle is legal. The current destinations there must have distinct colours, since equal colours can be exchanged freely. Each left endpoint forbids at most one other destination in the cycle. Thus its size $k$ satisfies $\binom k2\le k$. Size two is impossible since swapping gives legal target edges. At size three the forbidden pairs use all three directed prohibitions. The left colour at each vertex must equal the preceding destination colour in the cyclic order taking current to target. Hence both assignments use exactly the three unordered pairs of colours. Layer depends symmetrically on the pair, so keeping the current assignments there preserves the target quotas and shortens distance. This contradicts nearest choice. This resolves the apparent three-cycle obstruction in the [prediction](fiftysix/history_forecasts.md).

With a single blocked edge, first place the correct destination there by swapping with its owner on the same cycle. The owner cannot have the formerly blocked left colour. Otherwise exchanging the target destinations of those two equal-coloured left endpoints preserves the multiset of layers and shortens the distance, contradicting nearest choice. Thus the owner can receive the formerly blocked destination. This shortens distance by one and the legal case applies.

Two or more blocked edges can be cleared on the first step only if there are precisely two of different colours. Both are late slots. Exchanging them gives an admissible initial filling for free. This proves the formula. Its proof uses freedom to choose among all quota-optimal targets. Named final edges or floors require separate tests.

## First gaps

Take the early four positions on each of
$$
 (70,44,78,77,79,71,80,80),\quad (61,17,76,74,79,71,80,80).
$$
Use depth four. To get actual starts add successive positive multiples of 81 across the two lists. A search over four late colours repeated on the two sides yielded this case. Compute every permutation directly. There are four targets. The 24 provisional starts give the following census by blocked count and distance to the nearest target.

| Blocked | Endpoint distance | Starts |
|---:|---:|---:|
|0|6|4|
|1|6|8|
|2|5|10|
|4|4|2|

The unrestricted endpoint value is four. Legal distance is six for both rules. Permitting one blocked edge between swaps lowers the provisional answer to five. All three numbers on legal paths persist with the old floors. The archive's target-first search admits a blocked predecessor for scoring but expands it only under the stated intermediate rule.

For minimality, in a closest unrestricted pair each nontrivial relative cycle uses at most one late position. Otherwise split the cycle by exchanging two late source destinations at no orientation cost. Every blocked edge belongs to such a cycle and uses at least one early position too. Thus there are at most $\min(e,n-e)$ blocked edges. At $n<8$, [the divisibility cases](campaign54_rival.md#three-exchanges-can-already-fail-on-twelve-starts) leave at most three. With three, necessarily $n=6,e=3$ if there are multiple layers. Either two differ and exchange to leave one, or all three have the same colour and no feasible first swap exists. With two of the same colour, finite feasibility needs some other late edge avoiding that colour on both ends. Otherwise the two supplies of that colour sum to at least the late size plus two, forcing two unrepairable conflicts. One exchange with this helper suffices. Thus at most one extra step is needed in finite cases. At one layer every legal assignment is final.

With the old floors the [six-pair case](campaign55_debt.md#the-path-test) from LIV at depth three has endpoint values four and three, minimum legal lengths six and six. One blocked intermediate edge brings the answers to four and three. At four pairs any finite length is at most three by the canonical census. Endpoint distance one always reaches a legal target directly, so a gap of two is impossible there. Again one-layer problems are immediate.

## A growing deficit with only two trits

Take any integer $p\ge2$ and let $e$ be the smallest even integer at least $p$. Use $n=e+2p$, depth two and the following early and late lists, with powers denoting repetition.
$$
 X=(8^e\mid 7^p,2^p),\qquad
 Y=(7^{e/2},5^{e/2}\mid 0^p,2^p).
$$
Add successive positive multiples of nine to distinguish names. The target needs $p+e/2$ edges of layer one. These can only end at a 5 or a 2. Hence all such destinations must receive that layer. Every 2 comes from an 8, since 2 to 2 is blocked. Every 7 on the left must receive a 0 since 7 to 7 is blocked. Thus all left 2s receive early destinations.

If the starting filling has $h$ blocked edges then exactly $p-h$ source 7s receive 2. In the relative permutation every one of these positions belongs to a cycle containing an early position, since only early positions can receive their current destinations at the end. Every one of the $p$ left 2s likewise belongs to a cycle with an early position since they require early destinations. Each such cycle costs its length minus one, at least the number of counted late positions in it. The endpoint bound is $2p-h$.

Attain it by designating $h$ blocked late pairs with 7 to 0 as their partners. Use 7 to 2 and 2 to 0 on each remaining pair of late slots. Assign each of the $p$ left 2s its own early helper. Exchange the blocked positions with their helpers first. For each remaining left 2, exchange it with its helper, then exchange that helper with the corresponding left 7. A helper previously holding a 5 loses no net layer-one count even temporarily, since the freed 5 goes to a 2. A helper holding 7 initially yields layer zero on that swap. At most $p$ extra layer-one edges accumulate. The old floors hold throughout.

The provisional endpoint value is $p$. Strict initiation requires $2p$ moves. In provisional service all blocked edges have the same colour, so a first step can clear at most one. Requiring legal intermediate edges gives $2p-1$ moves. Permitting one borrowed blocked edge gives $2p-2$. In particular $p=3$ attains a provisional gap two at depth two with ten pairs. Depth one cannot have such a gap. The panel checks the construction at four even values. These bounds hold with the same floors. They show how an obligation to present the **first** legal state can cost linearly more even though every later legal state admits a shortest continuation without floors.

## Reserving two writes

Keep the [six LV charts and earlier commitments](campaign55_debt.md#borrowing-a-place-on-the-four-release-dates). At release $j$ the least number $m_j$ of old assignments changed is fixed by that calculation. Previous reservations are repaid before any new work. Up to $w$ new changes can be reserved with their precise eligible index for one interval. Thus $b_j$ writes can move to the next date when $0\le b_j\le\min(w,m_j)$ and $b_0=b_4=0$. The charge is $m_j-b_j+b_{j-1}$. These are actual reserved places. Choosing any of the changed indices works because repayment restores the fixed assignment before the next update.

At plus depth 12 the two positive schedules $(0,3,4,0)$ still cost three with $w=2$. Seven writes have only the last three dates available. But $(0,0,4,0)$ costs two by reserving two of the cell-53 changes from the third release, attaining the two-date lower bound. The other charts remain zero. The trit readback faults on both lifts remain separately charged as in LV. A write reservation cannot restore a corrupted reply.

For an RDIC controller receiving the **same already certified write batches** in different orders, a bound $t$ gives the deterministic recurrence $b_j=\max(0,m_j+b_{j-1}-t)$. Reject if old debt exceeds $t$, if new debt exceeds $w$ or if the last debt is positive. Induction gives minimum possible debt after each step. The twelve distinct permutations of $(0,3,4,0)$ give peak two twice, three six times and four four times. The four permutations of $(0,0,4,0)$ give two three times and four once. Hence totals and remaining slot counts do not suffice. The order test concerns installation batches. Permuting eligibility deadlines on the underlying physical charts would require recalculating the assignments first.
