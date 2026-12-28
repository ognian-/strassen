# LVI · When moving the first load is allowed

[Forecast](fiftysix/pullfirst.md) · [Frozen plans](campaign56_latebranch.md) · [Computation](fiftysix/pullfirst.py) · [Receipts](../artifacts/campaign56/pullfirst.json) · [Controls](../test_composition56_pullfirst.py)

## An exact reversal

The [zero-length result](campaign56_latebranch.md) leaves open whether every positive delay forces extra storage. Freeze its selected pair of plans at each cap and the exact assignment of scenarios to the pair. Keep the same wiring, including which users see a repeated result. Before the selector, load a common subset $J$ of the used original input and constant instructions, in increasing identifier order. Remove those loads from the two suffixes. Every other instruction retains its old relative position and its inputs. This changes neither the arithmetic values nor the legal edits. Charge before release. At disclosure, every moved load is still needed in both plans.

For scenario $i$ let $w_{ig}$ be the width of load $g$, $C_i$ its applicable cap, $p_i(g)$ the original position of that load and $B_{ij}$ the original live price at instruction $j$ in its designated plan. Then $J$ works at the stated caps if and only if
$$
     \sum_{g\in J} w_{ig}\le C_i,\qquad
     \sum_{g\in J,\ p_i(g)>j}w_{ig}\le C_i-B_{ij}
$$
for every $i,j$.

Indeed every advanced load remains live through its original position because its first use was later and all uses keep their order. A remaining instruction sees the original live set plus exactly the moved loads from later dates. At a deleted load this is still the actual live set at a possible pause after the preceding release. A pause cannot raise the peak. The new initial prefix peaks at its end, independently of load order. All checks are per scenario because the revealed bit is required to match the old assignment. Taking these checks on **every** scenario prices the undisclosed prefix on the whole population.

For each consecutive run of dates with the same set of later loads only the smallest slack matters. Remove singleton-forbidden loads. Restrict each remaining linear inequality to the eligible positions, retaining only the tightest bound for each left side. A bound admitting every remaining position can be dropped. At any partial choice, if even the cheapest $k$ terms of one row exceed its remaining budget then fewer than $k$ positions can be added. Branch on a large term of the most restrictive row. Taking both branches unless the upper bound can no longer improve the incumbent gives the exact maximum. The code checks one maximum subset and the set of all individually feasible loads by literal reordering of each expanded graph. It verifies the maximum excess against the linear inequalities in both cases.

## Learning the assignment later

There are 32 useful loads on each graph. On all nineteen selected pairs a common initial segment of **at least seven** loads fits without changing either peak. Six pairs fail the attempt to move every individually feasible load at once. The greatest overload is 30 bits. It always occurs on the small fixture in the six conflicting cases.

Each entry gives the maximum number moved and the number individually feasible. A row is indexed by the coordinate count, retention of auxiliaries and permission to repeat. The two right columns freeze respectively the selector that knows just the fixture and the one that distinguishes edits. When there are two edited frontiers their order matches the [archive](../artifacts/campaign56/latebranch.json).

| Coordinates | Keep | Repeat | Fixture | Edits |
| ---: | :---: | :---: | --- | --- |
| 15 | no | no | 22/26 | 10/23 |
| 15 | no | yes | 18/24 | 7/7 |
| 15 | yes | no | 12/12 | 13/13 |
| 15 | yes | yes | 12/12 | 12/12 and 13/13 |
| 16 | no | no | 18/24 | 10/21 |
| 16 | no | yes | 7/7 | 7/7 |
| 16 | yes | no | 25/25 | 25/25 and 21/21 |
| 16 | yes | yes | 24/24 | 24/24 and 22/26 |

On fifteen coordinates without retention or repeats the first two certificates even use the same pair of orders (7, 8) and the same caps (3,706 and 90). They differ in which calls go to the second order. The fixture policy sends all 42 small cases. The edited one sends four cases. Changing that assignment can therefore increase the maximum common prefix from 10 to 22 while leaving both peaks and both supplying orders unchanged. An edit-informed sender could of course also choose the fixture assignment. The smaller number belongs to the frozen selector.

The archive gives the two policy flags, caps, load count, eligible and optimal sets, both replayed peak pairs with maximum excess, number of remaining constraints and branch visits. Scope is moving loads at each of these selected witnesses. No claim is made for jointly retuning the selector with the repeat date, or for moving arithmetic operations.

## A single prefix before declaring any policy

Within each graph ask for a fixed subset that works **before even the retention rule, frontier point and type of selector are supplied**. Intersect the individual eligibility sets, leaving exactly six candidates in each program. Test every subset by the original inequalities and replay one optimum and the complete intersection on all nineteen witnesses. A single minimal forbidden set characterizes each answer.

| Coordinates | Six eligible loads | Sole forbidden subset | Exact number of legal sets at sizes 0 through 6 |
| --- | --- | --- | --- |
| 15 | 0, 15, 19, 23, 48, 58 | 19 and 23 | 1, 6, 14, 16, 9, 2, 0 |
| 16 | 0, 11, 23, 24, 50, 57 | 11, 23 and 24 together | 1, 6, 15, 19, 12, 3, 0 |

In each case the complete list of five-element solutions consists of the six candidates with one member of the indicated forbidden subset removed. All their subsets work. This gives exactly the displayed size counts, so the list is exhaustive. In the first graph the six together cost one extra bit on the small fixture at caps 3,698 and 90. In the second graph they cost two extra at 3,706 and 90 for the edited selector. Neither incurs any other overload. The same sharp length five therefore has two different mechanisms. Pairwise eligibility suffices in one graph and loses the decisive triple in the other. This gives a live-instruction example of the [whole-family test](campaign56_turnbooks.md) with a genuine arithmetic storage price.
