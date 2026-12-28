# LVI · Returning the first inspected length

[Forecast](fiftysix/continuationfees.md) · [LV installation](campaign55_mixpack.md) · [New solver](fiftysix/onesignal.py) · [Tariff intervals](../artifacts/campaign56/onesignal.json) · [Checks](../test_composition56_onesignal.py)

## Three ways to ask the sender

Retain the twenty cases, the two types of distance, both older alternatives, physical fallback and all original fees. Across all pools hold the failed pair fixed on each receipt. A receiver node inspects whether a row has only one candidate. A sender question partitions the surviving distance classes in two. The tree and choice of line or circle are known to both ends. Per-run pool names remain hidden. Use $1+\lceil\log_2 n!\rceil$ bits per installed leaf order, $1+\lceil\log_2 n\rceil$ per receiver node and $r$ bits for a sender question on $r$ classes including its flag. As in LV the protocol family is agreed. No distinct extra mode bit is charged per call.

* Precommit one sender question regardless of the initial receiver reading. Pay one sender setup and one first receiver setup. Use every nonempty intersection of these splits, then arbitrary receiver tests. Exchanging these first two reads is legal only because the second is fixed.
* Allow an optional sender question on each side of the initial receiver reading. With free feedback the sender can use different subsets and pay for a separate installation on each branch it serves. A pure receiver continuation remains available.
* Charge for the first receiver result in the return direction if **either** branch needs a sender. Always send this bit on every receipt of that policy. It determines both whether to respond and which subset to test. No reply is charged when the selected branch uses no sender. Compare against declining both sender questions, thereby avoiding the whole return bit.

Use the same tariff on every communication and inspection, or fix both sender response and feedback price at one while varying the receiver price. The controller adds at most one round trip. A nonconstant first length test is compulsory in the three new classes. The independent pure alternative still allows no test.

## Exact pricing and transport

All pairs under a receiver mask have one common optimum order at a leaf. Compute its minimum by [the exact earlier kernel](fiftyfive/_mixpack.cpp). Use every nonconstant receiver split, stopping when the leaf is cheaper. At a prescribed sender question each side then has precisely the receiver value under its resulting mask. Every sender split possible on a branch is an intersection with a global split of distance classes. Extend the assignment on absent classes arbitrarily. This proves completeness of the generated branch masks and of the $2^{r-1}-1$ nonconstant binary questions used there. The second question can be conditioned on a branch with fewer classes than on the original instance. Add the charged return outside this minimization, comparing separately with asking neither question. Smallest traffic breaks cost ties. At the formal infinite traffic price minimize traffic first and the residual bill second. The [LV line-intersection proof](campaign55_mixpack.md#exhausting-the-decision-class) gives exact tariffs at every nonnegative price.

In the archive, `tables` orders the common and then fixed-message tariffs. The six modes are pure, sender-first, precommitted, free return, paid return and best of the first three. `gain` lists open or closed intervals of strict gain against this last control for the two feedback prices. For each policy the outside label is the distance convention. Each unit receipt stores variable traffic, remaining charge, included setup, convention, separate inspection, response and return counts, then sorting, complete inspection, partial inspection, fallback and successful service. Each plan uses zero-based lexicographic leaf ranks and pair masks.

Freeze the installed answers before rearranging the 456 wrapped records. Permuting whole pools leaves all totals unchanged. A common column permutation transports the unrestricted pair receipt by relabeling failures and orders together. It can change the named distance split. Independently permuting the inside of each pool need not preserve even the unrestricted common-order price for a pair. Reprice both old and both new seeds with literal service. To compute each separate-order bound exactly it suffices to enumerate positions of the two failed columns and the one exceptional complete column if present. All other complete columns have identical cost transitions for every remaining allowance. Every placement extends to a permutation. Each held entry gives actual total, service gap to one order per pair, then service gap to a separate order per pool and pair. These service differences exclude deployed resources and messages.

## Which conditional gains are possible?

Let $F$ be the free-return minimum and $D$ the forced first receiver value with no sender. At traffic price $x$, put $q=x$ for common pricing and $q=1$ for fixed messages. Let $M$ be the total number of receipts. The paid-return minimum is exactly
$$\min(D,F+qM).$$
Indeed, the offer with no sender may decline the return bit. Every other offer incurs the same extra $qM$. If $F$ itself declines, the displayed minimum is still correct. As pure service is a control, the best control price $C$ satisfies $C\le D$. A strict paid gain is equivalent to $C-F>qM$.

There is also a test requiring no numeric tariffs. Suppose the sender is used on **both** branches. Restrict its two binary questions to the distance classes shared across the branches. Their values must disagree somewhere under each of the two ways of naming the answer bits for any strict gain. Otherwise, after complementing one branch if needed, the two questions agree on the overlap. They extend to one global question, whose charge is at most the sum of the two original setups. Precommit that question, keeping the matching receiver trees after permuting answers. Both original branches already needed responses, so traffic does not increase. This proves that any strict feedback advantage has to exploit a conditional omission or genuinely incompatible local choices. `branches` records activity, overlap size and minimum disagreement at every feedback breakpoint. The same test applies to a whole family of earlier observations by checking consistent orientations on overlaps.

The [native evaluator](fiftysix/_onesignal.cpp) uses the LV subset kernel and a separate lexicographic recurrence in increasing mask dependency order for receiver continuations. Test the latter against the explicit Python loops at zero, unit and infinite price through size five. No elapsed time enters the fee.

## Measurements on the original records

With free feedback, **five of twenty** original cases strictly win at unit prices under either tariff. The controls include the precommitted question. On seven rows at budget four, for example, precommitment costs 47,884 against 47,888 for the best free contingent tree. It can share the setup of the sender node.

| Rows, budget | Best control | Free | Charged | Receiver reads in free tree | Sender responses in free tree |
| --- | ---: | ---: | ---: | ---: | ---: |
| 5, 5 | 28,673 | 28,600 | 28,692 | 1,472 | 368 |
| 7, 3 | 39,784 | 39,729 | 39,784 | 1,386 | 396 |
| 7, 5 | 55,828 | 55,817 | 56,452 | 2,970 | 1,386 |
| 9, 4 | 75,436 | 75,407 | 75,436 | 3,264 | 408 |
| 9, 5 | 87,764 | 87,648 | 87,778 | 4,335 | 408 |

The charged class forces an initial row read and may decline the message. Its unit minimizers here all decline. The strongest free improvement, 116 units, occurs with nine rows. Its response is only requested after finding a failure in row 1. The physical bill of that free tree is 82,783, including 24,746 for sorting and 20,635 in fallback. Add 122 installed bits and 4,743 traffic charges. The best control has **cheaper physical service** at 82,083 but pays 173 to install and 5,508 in traffic. The other type of free gain occurs on seven rows at budget five. After inspecting row 2 the chosen line questions select distances $\{2,3\}$ on hits and $\{2,4,5,6\}$ on misses. The shared distances are 1 through 4. Thus neither orientation agrees. Both control and free tree pay identical traffic. Saving 15 in service and spending four more bits to install leaves the eleven-unit gain.

At some nonnegative price, free feedback helps in twelve cases with common pricing and six with fixed messages. **Charged feedback never strictly improves at any price** on these records in either model. This last result uses the exact price envelopes. At unit price there is an [independent proof for arbitrary service charges](campaign56_copyreply.md). The [synthetic actions](campaign56_partitionreply.md) show that the stronger all-price statement cannot hold in general.

The free gains need not form a single interval. On nine rows at budget five they occur precisely on
$$
(7/51,16/51)\;\cup\;(29/85,143/306)\;\cup\;(989/1122,269/204)
$$
with common pricing and on $(26/51,62/51)\cup(149/102,3157/1836)$ with fixed messages. The archive splits these at the internal changes of optimal affine line.

## Exchanging the pools

The original LV seeds and the two new seeds each give 32 eligible comparisons per rearrangement. Each installed policy is frozen at the original unit choices. The first count compares free feedback with the original winning control, the second with the cheapest of the three frozen control outputs on the rearranged receipts. The last two columns sum the physical service gaps of the free policy over the per-pair and per-pair-and-pool order bounds respectively.

| Seeds, rearrangement | Wins against frozen winner | Wins against best frozen | Pair gap | Pool gap |
| --- | ---: | ---: | ---: | ---: |
| LV, common permutation | 8 | 5 | 92,665 | 92,745 |
| LV, independent | 7 | 4 | 86,596 | 86,668 |
| New, common permutation | 6 | 4 | 82,460 | 82,540 |
| New, independent | 6 | 3 | 85,847 | 85,919 |

There is one apparent win for the charged class over the three *frozen* controls. On seed 56102 with independent permutations and $(5,3)$ it costs 19,880 against 19,911. Its two installed orders 23 and 47 are selected by reading row 1. There is no return or response. The original winning control had installed a single constant order. The new advantage is explained completely by the different frozen receiver, illustrating why a transfer comparison must identify which strategy is reoptimized. The uniform no-improvement theorem at unit price compares against the best control on the data in question.
