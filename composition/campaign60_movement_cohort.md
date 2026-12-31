# One price bit at the twenty-fourth reply

[Movement](campaign60_movement.md) · [Forecast](sixty/movement.md) · [Depth test](sixty/movement_cohort.cpp) · [Replay](sixty/movement_cohort.py) · [Advice](sixty/movement_deadline.py) · [Checks](../test_composition60_movement_cohort.py)

The [six exceptional starts](campaign59_paidguards.md#how-to-discover-six-exceptional-ranks) require 29 cohort questions. Make just one physical cohort expensive. **All the optimal surcharge guarantees can be kept without knowing the expensive cohort until after question 24. At that date it suffices to be told whether the expensive one is T31.** One more question without this information can make the guarantees impossible, even if the full label follows directly afterwards. The bit works for the search order here. Its choice depends on the physical tie rule.

## Which operation has changed?

Keep [the address 41 cut](campaign56_latereward.md) and the old 440 starts in their original order. Check for T32 and later compatible tables before opening the old actions. T32 still lacks the native prefix and there is nothing new after T38. The replay uses the 440 archived first actions, with cut gain two, one upper ancestor and price equal to the destination count plus three. Retain the first read and bit on all 440. These still cost 880 units. The 343 low clients and the 97 high clients have their original reward rule. Of the latter, six cost 19, twelve cost 20, 39 cost 21 and 40 cost 22. Offering ten to each individual client can make each of the six locations independently relevant. At nine every high client declines. Replaying all four rewards with the six supplemental bits yields the best gross action at each location, with ties allowed. The old selection from training still has zero successes on six high reserve clients and misses the other two reserve exceptions.

The public high counts in cohort order are

| T | 27 | 28 | 29 | 30 | 31 | 33 | 34 | 35 | 36 | 37 | 38 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| High | 4 | 15 | 9 | 7 | 10 | 9 | 9 | 10 | 11 | 5 | 8 |
| Exceptional rank from zero | – | 3 | – | 4 | – | 6 | 1 | – | – | 4 | 7 |

As before, promise exactly six exceptional ranks with at most one per cohort. There are 185,464,547 masks. Storage takes 28 bits. The [individual reading](campaign59_paidguards.md#exactly-96-individual-questions) needs 96 in the worst case with this promise, and the old whole high class takes 97. Assume an additional instrument able to ask whether a **subset of one cohort** contains the exception. Completing each cohort before asking about another costs 31. With returns allowed the cap is 29. Each question costs one plus $λ≥0$ if addressed to the expensive cohort, including rank questions. It is the identity of this cohort that can be delayed. No reimbursement or response reveals it early. The use of a subset instrument remains hypothetical.

## The exact prices

Holding the 29-question guarantee, let $q$ be the smallest maximum number of expensive questions on any history. The same value is forced even when only histories of length **exactly** 29 are counted. The fitted charge is consequently the single line $29+λq$ for every $λ≥0$. The forecast of a separation at the root failed.

| Size of the expensive cohort | 4 | 5 | 7 | 8 | 9 | 10 | 11 | 15 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| $q$ on all paths and at the deadline | 3 | 4 | 4 | 4 | 4 | 4 | 5 | 5 |
| Depth on the others if productive here | 26 | 26 | 26 | 26 | 25 | 25 | 25 | 25 |
| Depth on the others if absent here | 29 | 28 | 28 | 28 | 28 | 28 | 28 | 27 |

The last two rows omit all questions on the removed cohort. In particular with one of the larger cohorts productive there can be twenty-five more questions elsewhere even after learning the cohort is productive. Only asking **eight of nine** or **eight of ten** can begin an optimal depth search. The [smaller sizes](../artifacts/campaign60/movement_cohort0.json) and [larger sizes](../artifacts/campaign60/movement_cohort1.json) record 2,517 and 2,877 distinct policy decisions respectively. They include every possible optimal-depth opening, marking either the opened group itself or another group of that size where available.

Exactly one restriction changes the slope. Start with eight of a ten when the **other** ten is expensive. Then the optimal bill is

$$
\max(29+4λ,\ 28+5λ).
$$

Four marked questions are still necessary on some 29-question path, while a fifth is unavoidable somewhere. If every path using at least five had length at most 27, a cap with two steps of slack for any overrun would pass. It fails even allowing six or more. One step of slack passes while forbidding the sixth, proving both inequalities for the whole curve. A continuous tariff produces a sharp change at $λ=1$. The old first move on a ten had concealed this difference.

### Why these finite tests are exact

Write $b$ for remaining depth, $k$ for remaining positives, $p$ for the expensive size and $h$ for all other sizes sorted. Set $d(m)=\lceil\log_2 m\rceil$ for $m>0$ and zero at zero. Keep a remaining marked allowance $u$. In the uniform test reject a negative allowance immediately. In the deadline test, once the allowance is exceeded, shorten the remaining depth by one and continue unmarked. The slack test uses the specified shortening instead. With the no-sixth restriction, after a one-question overrun continue with zero marked allowance and reject larger overruns.

For a proposed subset of size $m$, the positive response spends one question plus $d(m)$, removes its cohort and decreases $k$ by one. The negative spends one and decreases the chosen size by $m$. Deduct these amounts from $u$ only for a marked query. Resolve the rank in the positive subset with a binary code of the stated length. This is exact even against interleaving. The adversary can always keep the larger side in that subset, forcing at least $d(m)$ rank questions independently of all other answers. Restrict any successful policy to that rank history and erase the rank questions to get a policy on the rest with the reduced budgets. Conversely use the full code first. When every residual group is positive add the individual rank lengths and impose the same marked test. When none is positive stop.

At each size only the largest $m$ with a successful positive child needs a negative test. That child leaves a restriction of the negative possibilities for every smaller $m$. Removing possibilities cannot increase query costs. Thus it suffices to try the size itself and powers of two. Before recursion discard states exceeding the unpriced depth bound, the mask count bound, or the restriction in which a marked rank must exist. The executable retains both responses at each policy node. The separate replay checks that $m$ copies of the smaller positive problem plus the negative problem give exactly the parent mask count, and verifies all budget transitions. Packed ordinary sizes are ascending from the low nibble, with index 15 reserved for the marked cohort.

## Delay and one bit

How late can a policy retain **all** the quoted guarantees? They require at most $q_i$ questions on each path if cohort $i$ is expensive, since the guarantee includes arbitrarily large surcharges. Until disclosure store each pair (remaining size, remaining allowance), sorted with physical index breaking ties. Deduct from the allowance of the questioned cohort. When the label is disclosed solve the remaining problem for that mark alone, discarding the other caps. If the mark has already been resolved, any policy for a remaining mark suffices.

The [delay calculation](../artifacts/campaign60/movement_cohort2.json) archives 740 decisions before disclosure and 1,636 subsequent or separately constrained decisions including the ten-versus-ten test. At length 25 it fails on 6,180 memoized boards, and even with free idle moves on 6,195. These counts include subproblems and successes. An idle uses one unit of depth and no marked allowance. Allowing them in the lower test is important. A policy might interleave known-rank work simply to reach the disclosure time. Run such a policy virtually on larger-side rank answers. Read the required rank bits immediately instead, delaying intervening other queries and ignoring any prematurely available price information. If the simulated path uses additional rank questions, replace those by idles at their original positions. At every other query the price information available to the original policy is present. The same relaxation handles a restricted negative subproblem where some queries become constant. Thus the failed relaxed test excludes those timing advantages. The attaining policy at 24 uses no idle relaxation.

All 19 final five-step conflicts found by the relaxed test have just one remaining positive. Two remaining sizes are nine or ten, with four questions allowed on each if marked. In each case the sets of legal opening moves for those two marks are disjoint, checked separately by enumeration without the largest-subset shortcut. For instance consider

$$
(1,1,4,10,10),\quad k=1,\quad b=5.
$$

There are 26 locations. A negative answer must leave at most 16. Thus the first move takes a complete ten, and its positive reply then needs four more questions on this ten. Picking the expensive ten would spend five. Picking the other ten works, since after a negative answer the remaining sizes $1,1,4,10$ can be searched by taking eight of the ten, then four, then two and one. The two opposite moves are forced even though the heads of both trees can satisfy the plain depth bound. These local examples explain the conflict. The full recursion is needed to rule out avoiding it by changing the earlier search.

### Returning the signed repair advice to physical clients

In [the damaged swap problem](campaign60_movement_search.md) a bit independent of the terminal can select the right two steps. Try a price bit independent of the history here. Fix the 24-question opening policy with earlier high locations first, and sort residual pairs by physical cohort on a tie. If disclosure comes during a rank code, finish that code first. Enumerate its physical continuations and allow each bit value to name an entire class of possible expensive cohorts. Protect the residual cap on every member of that class simultaneously until termination, with **no** later disclosure. For each of the last five steps or fewer test every subset size in each group. This returns exact feasibility by the same rank argument.

Of the 2,923 visited labelled states, five end-of-prefix boards need any information at all. The [full calculation](../artifacts/campaign60/movement_deadline.json) gives precisely 256 acceptable signals up to complementation. Two labels must oppose T31, namely T29 and T35. Every other label can be on either side. The singleton question about T31 thus suffices, even though its actual cohort has no exceptional location. There are 653 distinct nonterminal decisions in the two residual policies. Using no bit fails for **any** search order by the stronger full-disclosure lower test at 25. This gives a sharp timing and amount result. The specific set of 256 signals is conditional on the prefix.

With full label disclosure after 24, the archived six exceptional locations take 27 total questions under every possible expensive identity. At $λ=2$ the actual bills in cohort order are $27,37,27,35,27,35,35,29,29,35,35$. These are checks on the historical positives, separate from the minimax guarantees. The branch tapes are stored. No fresh cohort has confirmed the promise.

### Charging the return

Relative to the sunk 880, count $57+λq$ for questions and storing the mask, or $58+λq$ to retain every reply under the known decision rule. If the price bit itself must be transmitted or stored, add that fee too. For a cost $C$ the first profitable number of complete ten-reward uses is $\lfloor C/6\rfloor+1$ against the frozen rule. For example $λ=2$ with mask storage yields 11, 11 and 12 uses at $q=3,4,5$. For individual rewards compare $C$ against the number of offers of ten made at exceptional locations. The promise does not confer access to their physical identities or a free cohort instrument.

The return to [display pricing](campaign60_movement_display.md) is to ask how late a *class* of receipts must be known to protect the fitted optimum, including short stopping histories. Conversely the exact price change here suggests looking for a single critical choice across the display's solvent-optimal schedules. A more stringent temporal test would protect a known finite surcharge with no uniform bound on the number of expensive questions, then vary the disclosure time through 25. The twenty-four boundary here protects all surcharge levels.
