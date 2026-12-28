# LVI · When the fourfold acquisition controls the whole calendar

[Prediction](fiftysix/fee_predictions.md) · [Local prices and all exceptions](../artifacts/campaign56/firstfour.json) · [Checker](fiftysix/firstfour.py) · [Tests](../test_composition56_firstfour.py) · [Service rule](campaign54_swaps.md#what-changes-physically)

A structural rule explains the [850 and 1,109 three-swap barriers](campaign55_swapcounts.md). It works with any positive number of additional twofold names. At three writes, knowing just that the **first acquisition belongs to the fourfold name** already forces the optimal date. At four writes a later adjacent pair can defeat that particular date, but the fourfold positions alone still determine the answer.

Take counts $(4,3,2,\ldots,2)$ with $s\ge1$ pairs. Denote the fourfold positions by $a<b<c<d$ starting at one. Fix them and allow every assignment of the remaining names. Keep the whole set of minimizing dates, including ties. All assignments admit service because there are $s+5$ nonfinal occurrences in $2s+7$ slots.

| Limit | Necessary and sufficient for an unchanging date set |
|---|---|
| 3 writes | $a=1$ or $b=a+1$ |
| 4 writes | $a=1$ or $b=a+1$ or $c=b+1$ |

Thus out of $\binom{n}{4}$ choices for the fourfold positions, exactly $\binom{n-2}{4}$ and $\binom{n-3}{4}$ respectively admit more than one answer. To count the exceptions, reserve one position before $a$, one between $a,b$ and for four writes one between $b,c$.

## Derivation from the physical prices

With no later reuse at a slot it is ineligible. On a label with $t=1,2,3$ later occurrences the best single purchase saves respectively 190, 402, 614. Two simultaneous purchases save twice those amounts. The [local table](../artifacts/campaign56/firstfour.json) reoptimizes the actual paid fragment subsets on each reuse pattern.

For three writes, adjacency of $a,b$ saves 2,195 and beats all alternatives. Otherwise any legal pair touching $a$ uses two writes there and one on the neighbor. This saves at least $1,228+190=1,418$. Avoiding $a$ can save at most 1,236 on one label and 1,206 on two. The best neighboring date therefore wins, keeping both on a tie. Prefer the first occurrence of the triple, then any other eligible neighbor.

For four writes, if $a,b$ are adjacent use that pair plus $c$, saving 3,485. Otherwise if $b,c$ are adjacent they win with the extra purchase at $a$, saving 3,230. The only other allocation buying all four on that label doubles $c$, saving 2,617. A split over labels cannot reach 3,230. In particular three writes on the fourfold name plus one elsewhere give at most $2,195+402=2,597$. Two on each give at most $1,228+804=2,032$. With neither adjacency, a legal pair touching $a$ can double it and take a single purchase at $b$ as well as on the neighbor. It saves at least $2,195+190=2,385$. Avoiding $a$ as part of the consecutive pair permits at most $1,940+402=2,342$ in that distribution, and at most $1,236+614=1,850$ with three purchases on a shorter name. Thus the same neighbor rule applies.

If $a=1$ and $b$ is farther away, the sole neighbor is eligible in every assignment. If none of the stated conditions holds, the two neighbors of $a$ are outsiders at consecutive ranks $j,j+1$ among $m=2s+3$ outsiders. Through $j=m-3$ either can be made the first occurrence of the triple by filling two later sites and pairing the rest. The two dates are then different unique winners. At $j=m-2$ the left can start the triple, or end it with the last two sites forming a pair. The right then wins. At $j=m-1$ the left can start the final pair, or the two neighbors can both be terminal occurrences. In the latter case neither date is eligible. This proves necessity.

## Turning the date test into an exact distance test

On $(4,3,2)$ write 0 for the fourfold name, 1 for the triple and 2 for the pair. For fixed fourfold positions the ten remaining assignments are indexed by two-element subsets of five places. A disjoint replacement pair changes four equality bits and requires two transpositions of named acquisitions. Two pairs meeting in one site change six equality bits with a single transposition. Thus when the fourfold positions do not determine the answer, test the three disjoint replacements first. If none changes the answer, at least one of the six intersecting replacements does.

When the positions do determine the answer, the first possible change at distance six transfers one point of the fourfold class to the triple and renames both classes by their new sizes. That takes three transpositions. These cases exhaust distances through six. Indeed changing the fourfold support loses at least three old equalities by splitting it. For equality it must split as three plus one, and neither other class can split. Fitting the target sizes forces the transfer.

There are just four such tests per word. With three writes they all leave the date set fixed precisely for words beginning **012**, sixty words. With four writes the unique exception is **012120100**. These two equivalences are finite checks using the rule and every physical optimum. In the three-write case where neither neighbor is eligible, the only possible fourfold positions are $(5,7,8,9)$. The second and third fourfold occurrences then tie with any adjacent first two triple occurrences for the top 1,236. For every exception exchanging positions one and three gives a changed optimum at distance eight.

| Equality distance | Named swaps | Three writes | Four writes |
|---:|---:|---:|---:|
|4|2|311|134|
|6|1|39|16|
|6|3|850|1,109|
|8|1|60|1|

The full replay covers 35 words with just the fourfold and triple names, 1,260 with one pair, and 34,650 with two pairs. For the latter the rule correctly predicts 204 fixed fourfold profiles under three writes and 260 under four out of 330. In the 384 and 104 words where the first-neighbor prescription is silent, the full calendar still supplies the answer. The theorem needs at least one pair for necessity. With just two names the positions already specify everything. A named catalogue deletion also changes the assumptions and stays separate.

For the converse to a pure metric prediction, compare two words starting 012 and 021 with identical fourfold positions. Both ignore every closer reassignment. Only the former passes all four transfer tests at three writes. Thus even a correct certificate of invariance under the shorter names need not predict the next cost of changing their role.
