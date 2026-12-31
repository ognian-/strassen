# Must a future decision be known at calibration?

[Forecast](fiftynine/paidguards.md) · [Calculation](fiftynine/paidguards.py) · [Group recurrence](fiftynine/_paidgroup.cpp) · [Evidence](../artifacts/campaign59/paidguards.json) · [Checks](../test_composition59_paidguards.py)

## How to discover six exceptional ranks

Retain the [physical temporal clients](campaign56_latereward.md) and [the grouped address count](campaign58_movement.md#pricing-rare-temporal-actions). The pinned 41 cut on six tips gives 97 high starts among 440 after the first paid ancestry test. The supplemental decision is accept at reward ten exactly on the high starts with cost 19. At reward nine they all reject. Giving the reward individually matters because it can isolate each exception. In the archived eleven cohorts there are six such starts with at most one per cohort.

Suppose the high ranks are public but the exceptions have yet to be found. The known cohort sizes in sorted order are
\[
 4,5,7,8,9,9,9,10,10,11,15.
\]
Task and promise fixed, three different operations are worth separating.

1. An **individual reading** asks for the decision on one high address. This is the earlier physical ancestry test.
2. A **cohort test** asks whether the exception is among a specified subset of positions in one cohort. Arbitrary subsets are permitted. Pricing this as one binary question assumes an additional instrument.
3. **Storage** can name the resulting mask directly. The count of possible masks is $[z^6]\prod(1+h_i z)=185,464,547$. Thus 28 bits are necessary and sufficient for this stage. They need no ancestry oracle if the exception list is supplied as context.

### Exactly 96 individual questions

Asking all but one suffices by the known total. Against an adaptive policy answer negatively on every position except possibly the last untested position in its cohort. At such a last position answer positively for the first five cohorts exhausted. Until then there are always enough other cohorts to place the remaining positives. Thereafter one exception remains somewhere among all untested positions. Keep answering negatively while at least two untested positions remain. Before reaching that final stage every unfinished cohort can still contain an exception or be empty. Thus the mask cannot be decided before the 96th answer. This is a minimax statement for the promised class. The particular six stored locations do not supply a prior distribution.

### Conditional refinement inside a cohort

Let $h$ denote a sorted list of remaining sizes and $k$ the remaining number of positives. First require a queried cohort to be completely resolved before touching another one. Write $a(h,k)$ for the optimal depth. With $k=0$ it is zero, and with $k=|h|$ it is $\sum_i\lceil\log_2 h_i\rceil$. For the other states, writing $r_i$ for the list without $h_i$, the recursion is
\[
 a(h,k)=\min_i\left\lceil\log_2
 \left(2^{a(r_i,k)}+h_i\,2^{a(r_i,k-1)}\right)\right\rceil .
\]
If a cohort is empty it needs a leaf with capacity for $k$ other positives. Every possible positive location needs capacity for $k-1$. The sum is necessary, and sufficient by a binary prefix code with leaf widths equal to these powers of two. At any question take the child subtree lacking the empty possibility as the queried subset. Thus all the abstract splits are permitted.

Now permit arbitrary returns to unresolved cohorts. For a test of $m>0$ positions in cohort $i$, a positive answer leaves $m$ possible ranks in that cohort independent of the problem $(r_i,k-1)$. Their exact combined depth is
\[
       \lceil\log_2 m\rceil + d(r_i,k-1).
\]
To see the lower bound against interleaving, answer every rank question on its larger side and every other question on a side retaining the greatest minimax depth in the other problem. Each move addresses exactly one of the two independent problems. A negative answer leaves $(r_i\cup\{h_i-m\},k)$, deleting size zero. If both answers are possible, take one plus the larger cost and minimize over $i,m$. The same independent argument justifies the terminal case $k=|h|$.

In the [executable decision version](fiftynine/_paidgroup.cpp) with budget $b$, reject whenever the number of remaining masks exceeds $2^b$. At a fixed cohort consider only the **largest** $m$ whose positive branch fits. This is sufficient since the negative branch for any smaller $m$ contains the old negative branch as a restriction. The candidates are thus powers of two and $h_i$ itself. Sort cohort sizes after every change, carrying their physical names in this order on playback. The archive contains the reachable decision graph and tests both children of every transition. Binary search inside an identified positive block uses the declared number of further questions.

### An exact gap even for a single exception

With one unknown location and $b$ questions, work down the all-negative branch. Take up to $2^{b-1}$ positions in a largest remaining cohort, then similarly with $b-1$ until there is at most one position left. This greedy feasibility test is exact. If the largest size exceeds $2^{b-1}$, every feasible first question must touch it since otherwise the entire cohort would survive on the negative side. Taking the maximum permitted number there is safe. If the largest size fits, remove the entire largest cohort. The sorted sizes left on a negative reply are then componentwise no larger than for any other first question.

For sizes $(2^m+1,2^m-1)$ with $m\ge2$, the entropy bound $m+1$ suffices. First take $2^m$ from the larger. Thereafter take $2^{m-1},\ldots,1$ from the smaller. Finishing one cohort before starting the other costs $m+2$ by the atomic formula. For instance the $(5,3)$ problem needs three questions instead of four. Splitting a cohort creates a new right even though every query still touches only one cohort. Conversely with all eleven sizes, one productive rank needs **13** grouped questions despite a count bound of seven bits. At depth 12 the eight largest cohorts leave $7,5,4$ to fit into the last 16 leaves, and the next required split of eight cannot be achieved. Depth 13 finishes before the last split.

Return this calculation to the six-exception problem. Name the five largest cohorts as productive but hide their ranks. This requires twenty independent binary questions for the known positives. The remaining six sizes $4,5,7,8,9,9$ need eight by the same greedy test. A lower bound of 28 thus holds even **with** part of the productive set given. The source of this bound is different from the number of possible masks.

### Actual prices for six exceptions

The recurrence using 677,198 stored decision states gives an exact worst depth of **29** with returns to unresolved cohorts and **31** when completing each cohort first. The archive keeps all 833 reachable nonterminal decisions of the achieving policy. Its first question takes eight positions in a cohort of size ten. Twenty-eight bits, enough to store the answer, fail as a depth bound even with interleaving.

Hold the original 880 units for the first decisions fixed. Charge one for each additional binary inspection and one for each bit retained. The next comparison treats the working space of the inspection algorithm as temporary. The last column charges for keeping every individual reply instead, whose order can be recovered by rerunning the known decision rule. In each cell parentheses give the first strictly profitable number of uses at reward ten against the frozen response, with six units gained per sweep. With separate reward choices the worst case can still ask ten of every high start.

| Access to exceptions | Reads plus storing a 28-bit address | Read and retain each reply |
|---|---:|---:|
| Positions given | 28 (5) | — |
| Interleaved groups | 57 (10) | 58 (10) |
| Complete one group at a time | 59 (10) | 62 (11) |
| Individual, using the known count | 124 (21) | 192 (33) |
| Earlier high-class service | 125 (21) | 194 (33) |

The old policy addresses the **whole** high class. The new individual guarantee assumes the total and permits naming individual high positions, so the last answer can be inferred without a question. A real subset OR at unit cost is a hypothetical operation. No loss is incurred on these six positions at reward nine. For an actual sequence of assignments one should compare the number of exceptions offered ten with the single purchase bill.

The pre-fit native inspection found only the T32 directory with no compatible native file and nothing after T38. Thus the original training rule remains frozen, with zero successes on the six selected high reserve positions and two missed reserve exceptions. The cost comparisons use the existing 440 starts and a promise class of possible exceptional positions. Testing that promise, the actual ancestor charges and the predictive claim on a newly acquired compatible cohort is still outstanding.


## Committing the response to a blackout

Keep [the nine-date quote game](campaign58_movement.md#withdrawal-after-prepayment). The alternatives are doing neither installation and using either of the two active routes. The active routes cost 40 ms per early installation and 70 each when installed after receiving a price. At each date choose the mask of installations and whether to order a pending quote in advance, with no pending quote at the first date. Stopping after a pending order charges that order and its installations. With no pending order, the current mask becomes payable only if the service continues. There are two public expiry flags. At an eligible date a flag may be used against an empty order. Absent a blackout, a pending quote survives if unexpired, and an immediate quote can be bought to replace any missing price.

Now permit one blackout announced **after** the order and early payments. It disables both quotations at the named date irrespective of the flag. Further require the blind action $j$ for this contingency to be named one date ahead, at the previous order before learning that previous quote or flag. The blackout consumes this contingency and removes future blackout risk. Keep the remaining cash, flags, blackout status and the installed blind name as state. This freeze leaves the pricing response to ordinary expiry unchanged. It does not impose a common route under every possible quote.

Let $F_i(a,z)$ and $H_i(a,z)$ be the normal and disabled responses from LVIII, both including possible stopping after the early order $a$. Write $H_i^j$ for the disabled response with fixed action $j$, still charging a late installation when needed. Relative to the intact optimum at every possible stop, write $N$ for the ordinary risk after the blackout and $W_i(j)$ for the value with installed name $j$. Then
\[
 W_i(j)=\min_{a,j'} \max\{F_i(a,W_{i+1}(j')),\ H_i^j(a,N_{i+1})\}.
\]
At the first date minimize also over $j$. Future blackout timing is adversarial, including no blackout. The same next blind name must be used after every normal answer on this date. Allowing a different $j'$ after receiving any answer would put a decision at the wrong time.

### Using the disjoint receipt without changing the instructions

Use the [paired-reference calibration](campaign57_display.md). Retain the old 600 ms credit with pooled query ceilings for a control. At 570 ms fit the lifetime and concurrency versions using A only, including the observed skew between the two route gains. Round each measured query fee on A up to a multiple of 25 ms and keep the remaining 30 of 600 in reserve. The archived [comparison](../artifacts/campaign58/movement_prices.json) reports eight fee misses and seven lifetime or eight concurrency gain misses on B. The fit using both concurrency and order in LVIII is outside this new comparison.

Every entry in the backwards calculation carries three quantities in half-nanoseconds. The first is the worst premium under the fit. The second is the worst purchase bill on the old disjoint receipt B. The third is the worst premium with the measured gains and query prices on B against the **same** intact A benchmark. On minimization select by the first quantity only, taking the first minimizing instruction even on ties. Propagate maxima independently over every adverse branch for the three coordinates. Thus the worst expenditure and worst loss can occur on different histories. This policy uses the posted A budget transitions even if the second bill differs. If the second exceeds 600 ms, the third is only an extrapolation of an insolvent script. The full range of legal menu quotes, expiry flags and stops is retained when changing the receipt. This is stronger than playing a single price tape against the measured gains.

### Equal fitted loss with different results on B

All amounts below are milliseconds, rounded for presentation. Each fixed-date test allows the reader to know the date from the outset. The column for this control gives the largest of the nine optimized premiums.

| Fit | Intact | Worst fixed date | Before | Prepaid | Committed earlier |
|---|---:|---:|---:|---:|---:|
| Concurrency rectangle, 600 | 4,465.12 | 8,664.19 | 8,664.19 | 9,006.98 | 9,006.98 |
| Concurrency observed skew, 570 | 5,295.67 | 7,657.36 | 7,657.36 | 8,017.02 | 8,017.02 |
| Lifetime observed skew, 570 | 4,112.15 | 6,565.59 | 6,565.59 | 6,593.59 | 6,593.59 |

The two rightmost prices agree exactly in every fit. Even the before-order controls equal the worst fixed-date costs here. For the proposed lifetime fit, naming the first contingency as route 0 or 1 permits the minimum 6,593.585886. Naming route 2 costs 11,062.149365. The date of the decision matters even if a given name can be frozen at no extra price. The 5,201 allowance is met only on the intact lifetime and rectangle fits. The archive gives every fixed-date result and the three conditional commitments at each date with full credit.

| Replayed on B | Worst bill prepaid | Worst bill committed | Premium prepaid | Premium committed |
|---|---:|---:|---:|---:|
| Concurrency rectangle, 600 | 594.64 | 594.64 | 14,588.88 | 11,420.10 |
| Concurrency observed skew, 570 | 571.43 | 571.43 | 15,745.61 | 19,652.92 |
| Lifetime observed skew, 570 | 561.36 | 561.36 | 16,058.76 | 13,150.95 |

All stay within the physical 600, and 1.431766 of the reserve is needed in the middle row. The early commitment improves the lifetime replay by 2,907.808414 and **worsens** the concurrency-skew replay by 3,907.310418. These are consequences of the specified tie resolution in each information model. An unrestricted policy can always imitate the restricted policy, so an increase in the best possible gain from imposing a restriction does not follow. No new physical clock collection was made on this thermally paced, shared host. B is disjoint from A and has been used in prior panels. This is a retrospective replay.

## What are the new deep connections between the recurring lines that the past campaigns revealed?

In the cohort problem the price of leaving some positions unresolved can be exactly computed down a path of negative replies. Reopening the group releases two whole questions and moves the threshold from eleven sales to ten when replies must be retained. In the display the conjecture that requiring earlier resolution also changes the fitted price fails in all three controls. The reverse test instead uncovers two **opposite** effects of equal-cost decisions under a change of receipt. A useful next step is to bound the spread of measured cost across all policies optimal under a first fit, then ask for the smallest extra allowance permitting a common policy under both fits. On the cohort problem this would mean measuring remaining inspection cost after changing the price of questions in one cohort while retaining the depth-29 right.
