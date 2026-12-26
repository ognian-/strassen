# Serial repairs of optimal compiler schedules

[Original four orders and interval moves](campaign53_calendars.md#an-exact-calculation-on-the-compiler) · [Reachability by reserve](../artifacts/campaign54/serialcuts.json) · [Width and reserve](../artifacts/campaign54/paidcuts.json) · [Certificates](../artifacts/campaign54/cutmasks.json) · [Selected starts](../artifacts/campaign54/portcuts.json) · [Signed replay](../artifacts/campaign54/signedcuts.json)

The reserve is the largest temporary increase above the independent minimum bills of the two capacities. Fees are integral. A move at one capacity replaces an absent label by another over a contiguous interval of cuts. Both endpoint masks and every intermediate schedule must respect all workloads, live sets, operand exclusions and cardinalities. Count the fee each time a label enters the absent set. The goal is nesting at both original minimum bills. We distinguish two rules.

* In a batch of width $d$, use at most $d$ moves. Within that batch each cell (date, label) can be changed only once. The endpoint must be optimal. Intermediate bills are charged in the actual order of the moves.
* In an unrestricted sequence charge each move in the same way and permit reuse of a cell. Any number of moves is allowed. Either rule permits any number of zero-excess moves.

## How many starting pairs admit repair?

Each entry counts **all** ordered pairs of independent optima over the original 64 weighted instances from which some nested independent optimum can be reached. Include zero-move successes. Width one always gives 410,165,328,194,544. Width six suffices for the unrestricted **batch width** column at every reserve. Reusing cells can strictly improve that column.

| Reserve | Width 2 | Width 3 | Width 4 | Width 5 | Width 6 or larger | Cell reuse allowed |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 410,165,328,194,544 | 410,165,328,194,544 | 410,165,328,194,544 | 410,165,328,194,544 | 410,165,328,194,544 | 410,165,328,194,544 |
| 1 | 574,005,755,165,520 | 585,222,817,756,944 | 585,223,945,276,944 | 585,223,956,422,544 | 585,223,956,422,544 | **585,223,956,683,664** |
| 2 | 574,021,063,183,440 | 585,238,898,555,664 | 585,238,898,555,664 | 585,238,909,701,264 | 585,238,909,701,264 | 585,238,909,701,264 |
| 3 | 574,021,063,183,440 | 585,238,898,555,664 | 585,238,898,555,664 | 585,238,909,701,264 | **585,239,433,262,224** | 585,239,433,262,224 |
| 4 or larger | 574,021,063,183,440 | 585,239,422,116,624 | 585,239,422,116,624 | 585,239,433,262,224 | 585,239,433,262,224 | 585,239,433,262,224 |

Thus **261,120** starts at reserve one require reuse. A second effect occurs in program 7, capacity 12, draw 0. For 523,560,960 starts a reserve of three suffices with six changes in a batch. With three through five changes the sharp reserve is four. These are counts of pairs of schedules within specified instances, weighted by their actual numbers of optima. Draws and cuts are indexed from zero.

Of the original solver's 64 selected starts, 47 work at reserve zero, 15 first work at one, one first works at two and one has incompatible endpoint optima. Reordering the earlier published batches optimally by subset enumeration reduces the reserve on three starts (twice from four to one, once from two to one). Allowing a different route reduces it on three others from two to one. For the 16 needing a positive reserve, the minimum total number of serial edits at their individual minimum reserves sums to 93. The original recipes use 105. Reordering alone preserves the lengths. The four unit controls still take 5, 8, 9 and 6 edits, all at reserve zero.

## Five moves with one extra unit

In 1874 at capacity 12, draw 5, the second schedule (capacity 13) has five zero-reserve components of sizes 456, 384, **2,160**, 456, 384. Only the third, indexed 2, fails to pair with either first-side component. To leave it, compare actual possible masks in the two components at just the following dates. Even if the choices between dates are made independently, the least number of substitutions needed through successive listed dates goes up by one each time.

| Other component | Dates in order | Minimum starts of intervals | Bound using only forced labels, available labels and load at these dates |
| ---: | --- | ---: | ---: |
| 0 | 12, 14, 17, 18, 22 | 5 | 4 |
| 1 | 6, 12, 14, 18, 22 | 5 | 3 |
| 3 | 12, 13, 17, 18, 22, 36 | 6 | 5 |
| 4 | 6, 12, 13, 18, 22, 36 | 6 | 4 |

For example at 12 the isolated mask has 13, 14, one of 1, 2, 8 and one of 10, 50. Component 0 has 4, 10, 13, 14. At 14 the isolated side needs 14 while the other needs 4. At 17 the corresponding discrepancy is 23 against 4. At 18 both have lost a position and 23 now competes for a place with 10 or 13. At 22 label 14 reappears in the discrepancy. Matching solely the forced labels would miss the coupling of 10 and 50 at the first date.

Here is a short way to verify the bound from the [stored masks](../artifacts/campaign54/cutmasks.json). At one date let $T$ range over all bijections from deleted labels to inserted ones, over **all** choices of one allowed mask on each side. With previous matching $S$, charge $|T\setminus S|$ for newly started pairs and minimize the cumulative charge into each $T$. Initially $S$ is empty. A contiguous substitution is still contiguous on a subsequence of dates or is absent altogether. Dropping dates and decoupling mask choices thus give lower bounds. The table gives equality with exact full paths. In a separate check on all 951 pairs of components, take every date on which the two sets of masks are disjoint. The same test with only forced and available label sets plus loads is exact on 616 pairs. Using actual masks is exact on 741. The remaining 210 require more information than this particular relaxation retains.

An attaining route **into** component 2 from 0, with inclusive endpoints, is
$$
 (19,22,13\to14),\ (18,18,13\to4),\ (15,18,4\to23),\
 (13,14,4\to14),\ (0,12,4\to2).
$$
Here $x\to y$ changes which label is absent. The resulting excesses are $1,1,1,1,0$. Reverse the moves and arrows to leave. This particular route uses label 4 twice at date 18, so it demonstrates the charged sequence with reuse. For a disjoint width-five batch at the same reserve see below.

Here is the disjoint batch leaving 2 for 0. The sequence of excesses is again $1,1,1,1,0$.
$$
 (0,12,2\to4),\ (13,14,14\to4),\ (15,17,23\to4),\
 (18,18,23\to13),\ (19,22,14\to13).
$$
All $2,160\cdot5,160=11,145,600$ starts in that obstruction therefore admit a sharp width-five, reserve-one repair. The remaining movements within an optimal component cost zero.

## When a temporary label is indispensable

In 1874 at capacity 12, draw 4, consider the capacity 13 side and project a batch onto dates 13 and 17. Start on the side with absent sets $(\{5,48,50\},\{5,47,48,50\})$. The other component permits $(\{5,13,48\},\{5,13,48,50\})$ or $(\{13,48,50\},\{5,13,48,50\})$. Exactly fourteen projected schedules occur at reserve one. Only the displayed three agree with all common cells of some endpoint pair. One exchange cannot connect the starting pair to either destination. It would have to insert 13 by deleting 47 on the second date and either 5 or 50 on the first. There is no admissible intermediate inside those common cells. This rules out **every** disjoint batch, of any width. There are just two optimal components, so repeating such batches cannot help.

A detour in the reverse direction costs one. Use $5\to47$ on 14–22, $13\to5$ on 13–23 and $13\to2$ on 0–12. The intermediate excesses are one and one. At cut 17, label 5 leaves and returns. Its membership is the same at both endpoints. Temporarily moving a common cell is precisely the extra freedom. This example accounts for 122,880 starts. The other 138,240 are in program 7, capacity 12, draw 10. The [six single-capacity separations](../artifacts/campaign54/cutmasks.json) between unrestricted and disjoint reachability each have a two- or three-date certificate. Some change single-side connectivity without changing the paired count. [Independent tests](../test_composition54_compiler.py) enumerate the small projected graphs literally.

## Why the searches are exhaustive

1. Rebuild the [optimal layers](fiftythree/_cut.py), including every equality edge. Recompute the 388 [components](fiftyfour/_excess.py) of the 128 weighted graphs, including the conditional bit at date 24 for the 216 paths. For a reserve $h$ the forward minimum prefix through $x$ and backward minimum suffix from $y$ must sum with the opening cost $w(y\setminus x)$ to at most the optimum plus $h$. Keep every such edge. Track the **actual remaining budget** through the resulting graph to reject mixtures of cheap edges that cost too much together. Merge identical suffix languages.
2. From the whole language of one optimal component, synchronize an old schedule and a proposed new one. Copy masks, replace a single specified label by a specified alternative for one interval, then copy forever. Require both complete schedules in the budget language. Existentially project the old schedule, taking unions of suffixes and retaining the unchanged schedules as well. This gives exactly one step of reachability. Iterate until a fixed point or all remaining components have been met. A meeting with even one path joins that whole component. [Bridges](fiftyfour/serialcuts.py) are recovered backwards. Since moves are reversible and the two schedules can change independently, their two component labels at a given reserve need only meet some pair admitting nesting. Necessity follows by projecting an arbitrary interleaving onto each side. Sufficiency follows by completing one side before the other, paying the maximum of the two reserves.
3. For disjoint batches compute the unrestricted minimum width $d$ between each pair of optimal components by the full matching recursion of [LIII](fiftythree/_classes.py). A specific attaining batch has a minimum reserve by subset recursion. At subset $U$ its value is the maximum of the excess after $U$ and the least value at a predecessor $U\setminus\{q\}$. Every move remains legal in every order by disjointness. This supplies upper bounds. If the current width to connect the components is already at most $d$, this edge cannot improve connectivity. If the unrestricted reserve test fails, no batch at that reserve can help.
4. For unresolved comparisons use the [pair of languages](fiftyfour/_serialbatch.py) of current and intended final schedules. Start with their full Cartesian product. Enforce that each edited bit of the current mask disagrees with the final mask before the edit, and keep the final schedule fixed. A cell can then change at most once. Conversely any disjoint batch has this property along every prefix. Update by one strict serial change as above and check the diagonal. Every move decreases the finite Hamming distance, so even searches with no width cutoff terminate. A preliminary projection onto dates where the two component masks cannot agree gives a necessary test. A full, ordered witness is required for every gain. Thresholding and taking connected components gives the [joint table](fiftyfour/paidcuts.py).
5. For each selected start compute the [shortest distance at its sharp reserve](fiftyfour/portcuts.py). At each edit distance expose only permitted endpoint schedules of the budget closure. Check both directions of the nesting product at every pair of distances in increasing sum. [Physical replay](fiftyfour/signedcuts.py) reconstructs the live sets backwards from the six outputs and pushes signed forms through the chosen orders with separate fast and slow stores. Across 7,839 schedule checks with multiplicities it records 99,560 writes and the same number of reloads. Count the quoted fee at the write only. The 96 arithmetic ports and six terminal ports erased singly in each of the four physical orders all fail on mask 219, with 314 signed coefficient discrepancies summed across the 102 erasures in each order. The capacity convention is occupancy at the specified cuts. No extra storage claim is made for implementing an individual arithmetic gate.

## What happens if a one-unit endpoint loss is acceptable?

The original 585,239,490,270,024 starts include $12,150\cdot4,692=57,007,800$ at draw 8 of 1874, capacity 12. Forced masks at 34 and 35 still prevent any independently optimal nested pair. Changing the endpoint bill from 50 to 51 permits 864,120 nested pairs paying on the capacity 12 side and 673,578 paying on the other. The original chosen start requires at least two or three edits respectively, both attained with reserve one.

**From every optimal start** the reachable subset at reserve one is the same. All optimal paths on each side are mutually connected at that reserve. Use the extra unit on one side at a time and finish the side that ends optimal first. Starting with all independent optima, the [exact closures](../artifacts/campaign54/paidends.json) meet 661,824 and 330,912 nested endpoints respectively. Thus every start can be repaired, while 544,962 of the cheapest repairs still cannot be requested individually at that reserve.

| Reserve | Reachable with the extra fee on capacity 12 | Reachable with the extra fee on capacity 13 |
| ---: | ---: | ---: |
| 1 | 661,824 | 330,912 |
| 2 | 661,824 | 413,640 |
| 3 | 864,120 | 413,640 |
| 4 | 864,120 | 673,578 |

[All cheapest endpoints](../artifacts/campaign54/endprice.json) thus require reserve four if a caller can request a particular one. The final excess is included. This also separates three prices on the same pair of graphs. One extra at the endpoint solves feasibility, one extra on the way suffices to find some such endpoint, and the worst prescribed endpoint needs four on the way.

### A second exact component calculation

The broader budget languages grow quickly. We replaced the stepwise search at higher reserves with [induction on suffixes](fiftyfour/endprice.py). At a node of the budget language, take one class for each first mask and each connected component of its allowed suffixes. Within a class the first mask can be left alone while transforming any suffix to any other by induction. A move changing the first mask must begin there. Join two classes if their first masks differ by a single substitution and some pair of suffixes continues this substitution for zero or more dates, then agrees to the end. This is a finite intersection test with the two swapped labels as parameters. Taking connected components of the resulting graph is exact. Every full move lies in a class or gives one of these joins, and the within-class paths connect any desired representatives to the witnesses of the joins. The empty suffix is the base case.

Intersect each resulting component with the optimal language and with the nested product at final excess one. At reserve one the component sizes containing optimal starts are 899,985 and 280,052, reproducing the last spheres of the first algorithm independently. At reserve three the first graph has five components among 1,277,388,804 schedules. Its optimal component already meets every cheapest endpoint. At four the second graph has one component on 11,507,078,245 schedules. Thus requiring complete connectivity of intermediate schedules would be unnecessarily strong as a general stopping criterion.

The stepwise test at higher reserves was stopped for memory growth after its results through reserve two agreed with this calculation. No height in the table relies on a truncated search. The endpoint price uses unrestricted serial changes, without a shortest-distance claim outside the original selected starts.
