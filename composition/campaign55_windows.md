# LV · A time window changes both advice and error correction

[Commitments](fiftyfive/operations_plan.md) · [Thirteen physical continuations](campaign54_execution.md) · [All window costs](../artifacts/campaign55/windowcost.json) · [One-error codes](../artifacts/campaign55/windowerrors.json) · [Fresh decisions](../artifacts/campaign55/windowplay.json)

**At seven letters a single advance reading at 11 or 12 suffices. A current reading needs a window of width six at best, eleven if location is adversarial.** At two letters the timing still costs an extra 18,704 before fees. Protecting a bit error at the service as well as in advice changes the choice of window yet again.

## What is available before a choice?

Rebuild the [2,736 distinct physical rows](fiftyfour/dateadvice.py). Shared training, pilots and public data admit thirteen workloads with unique minimizing dates $d=6,\ldots,18$. Let $W_{da}$ denote excess at chosen date $a$ summed over the seven horizons ending at indices 17 through 23. The smallest off-diagonal entry is 18,704. A frozen service price read at $j$ is 8 if $d\le j$ and 55 otherwise, for $j=6,\ldots,17$. The learned price is constant at 26. The informative window is a public interval $[l,h]$ inside those twelve distinct cuts. Its width is $w=h-l+1$. Repeated observations of cut 17 through index 22 add no new split. With current access those later cuts also arrive after the earlier decision. We include the empty window.

The issuer sees the workload after learning the window and sends one of $q$ letters. Each letter fixes a constant action or asks a single question inside the window and specifies two actions. An advance question can name any actions. A current question must have both actions at or after its date. The codebook is public. Letter cost is separate. All minimax comparisons include the worst workload actually required.

**Exact recovery.** Let $p$ count the maximum disjoint pairs supportable by distinct letters each serving two workloads. Then $13-p$ letters are necessary and sufficient. With advance access and a nonempty window,

$$
p=\min(6,h-5,18-l).
$$

Every pair uses a workload on the left of the last cut and one on the right of the first. For attainment put the $p$ earliest dates against the $p$ latest dates across one cut in the window, for example $\max(l,5+p)$. With current access

$$
p=\min(w,\lfloor(19-l)/2\rfloor).
$$

Each pair's earlier date must be its reading date, and both members must be at least $l$. Pair the first $p$ window positions with the last $p$ dates. For an empty window use $p=0$. If one workload is allowed to fail, a singleton can be dropped, so subtract one from either alphabet minimum. This last assertion uses the odd number of workloads.

**Advance access at any raw tolerance.** In each row take the interval of acceptable actions. [Both endpoints increase weakly](campaign54_execution.md#when-errors-are-allowed). For any consecutive list let $g$ count the points required to hit all its intervals. Greedy choice of the earliest right endpoint gives consecutive groups and disjoint first-interval witnesses. Let $g_0$ cover the full list, $g_L$ the rows $d\le l$ and $g_R$ the rows $d>h$. For a nonempty window the answer is

$$
\max(\lceil g_0/2\rceil,g_L,g_R).
$$

The first bound counts available actions. In either outer list the answer is fixed irrespective of the selected position, giving the other two. For sufficiency, cut between the middle groups of a greedy partition. Before applying the window constraint each side needs at most $\lceil g_0/2\rceil$ points. Clamp this cut into the window. Only one side can grow and it then coincides with the corresponding outer list. Pair the points across sides. A one-group solution needs no question. This proves that a single optimized date suffices even against arbitrary letter-dependent dates in this model.

## Paying to read

Use a supplied flag for one unit, or reuse one actual frozen reading when the selected action stops by that position. If the action continues, waste exactly the frozen reading price, multiplied by 64 in the packet treatment. Paid comparisons also charge one to switch away from 15. The raw comparison omits both charges.

Each cell gives the unrestricted loss, then the least width for *some* location and for *every* location. The window is supplied before advice in both cases. The last column allows one workload to miss the loss target.

| Timing and tariff | Two letters | Seven letters | Two letters covering 12 of 13 |
|---|---:|---:|---:|
| Advance raw | 37,408 · 1 / 8 | 0 · 1 / 6 | 23,408 · 1 / 7 |
| Advance flag | 37,410 · 1 / 8 | 2 · 1 / 6 | 23,410 · 1 / 7 |
| Advance row | 37,464 · 1 / 8 | 56 · 1 / 6 | 23,464 · 1 / 7 |
| Advance packet | 40,929 · 1 / 8 | 3,521 · 1 / 6 | 26,929 · 1 / 7 |
| Current raw | 56,112 · 3 / 9 | 0 · 6 / 11 | 37,408 · 2 / 10 |
| Current flag | 56,113 · 4 / 10 | 2 · 6 / 11 | 37,410 · 2 / 10 |
| Current row | 56,113 · 4 / 9 | 56 · 6 / 11 | 37,409 · 4 / 10 |
| Current packet | 56,113 · 4 / 9 | 3,521 · 6 / 11 | 37,409 · 4 / 10 |

For example the two raw current commands $(9,9,15)$ and $(11,11,18)$ serve respectively dates $6,7,8,9,12,13,14,15,16,17$ and $10,11,18$. Each triple names the question and the two actions in answer order 8,55. The unrestricted flag and row losses coincide for current access at two letters. The row can achieve that loss in every width-nine window, where the flag may fail. The rejecting branch can reuse the physical observation.

[Enumeration](fiftyfive/windowcost.py) covers every window, all thirteen letter budgets and both workload guarantees. At a candidate loss discard dominated masks of workloads served by a command, then branch on the first uncovered workload. The one-failure version may skip one workload. The smallest achievable loss belongs to the finite set of individual command costs. The archive gives full cost arrays by window, the optimal-width witnesses, the lower letter count one unit earlier in price order (100 denotes infeasible), and the last failing window locations. [Independent tests](../test_composition55_windows.py) form the answer masks separately, then use an 8,192-bit table of coverable subsets to check both bounds for two and seven letters throughout.

## A damaged bit can arrive in either place

Here the target is exactly the correct date. We count fixed-width advice bits and allow one service query per received string. All 13 workloads are required. The total corruption budget is one flipped bit. In the first model it can affect advice only. In the second it can affect either advice or the binary service result. The request date may be chosen *after* receiving the damaged advice.

| Model | Six advice bits suffice exactly under these conditions | Least width, favorable / arbitrary |
|---|---|---:|
| Advance, either model | $l\le13, h\ge10$ | 1 / 5 |
| Current, advice bit only | $w\ge5, l\le9$ | 5 / 9 |
| Current, either bit | $w\ge5, l\le7$ | 5 / 11 |

All other windows need seven bits. The price of a transmitted bit and a query remains distinct from this coding minimum. If the answer alone may fail but the advice is unrestricted and reliable, one unreliable question gives no additional guarantee. Both branches must succeed for each assigned workload, so a constant action from either branch suffices.

**Proof.** Each workload has a binary advice centre with its radius-one ball of possible received words. Any received word admits at most two dates. A shared word requires a legal question separating its pair. Thus $13(b+1)\le2^{b+1}$, ruling out $b<6$. Incompatible dates need centres at distance at least three. In six bits there are at most eight such mutually incompatible dates. Append parity so distances are at least four. Summing distances over $M$ centres gives $4\binom M2\le7M^2/4$, hence $M\le8$. This proves the advance restrictions by the two outer lists. It also forces $w\ge5$ for current access, since dates outside the window are mutually incompatible.

For current access the $l-6$ earlier dates each require a ball disjoint from every other ball. Two small [exhaustions](fiftyfive/windowerrors.py) close the remaining gap.

* Four such isolated dates are impossible. Translate their first centre to zero and enumerate the other three as an unordered triple with disjoint balls. Among the 2,275 triples the remaining admissible centres number 0, 4 or 8, in respectively 70, 1,260 and 945 cases. They always admit a partition into pairs whose balls intersect. The checker constructs this recursively. A pair of these positions can carry at most two workloads in total, even allowing repeated centres. Thus at most eight further dates fit, short of the required nine.
* If the answer can suffer the sole error, no received word at a centre can be shared. At that centre either answer could occur from the centre's own workload. Hence centres are distinct and never adjacent. For two isolated dates, translate and permute the six coordinates so their centres are zero and the word with $d$ low ones. For $d=3,4,5,6$ the largest number of additional centres is respectively **8,10,6,10**. Search all remaining positions in increasing order, excluding neighbours of a chosen centre and balls containing a word already covered twice. Prune when even the entire remaining list cannot improve the maximum. Eleven further dates are impossible.

**Attainment.** Use the binary check matrix with columns the three-bit forms of 1 through 6. The zero and seven syndrome classes $X,Y$ have eight words each, distance at least three internally and at least two across classes. For advance access use a cut between 10 and 13 in the window and put one side in each class. In current access with advice-only damage, pair the first five window dates with the last five dates. Assign one $X$ word per pair or singleton. With either bit vulnerable, put the first five window dates in $Y$ and the remaining eight in $X$. If 6 precedes the window, give it zero and delete the three weight-two words from $Y$. This isolates zero and leaves exactly five words. Every possible shared receipt now pairs an earlier in-window date with a later date. A shared receipt certifies that the sole error was spent on advice. Ignore the service at every singleton receipt. Seven bits always suffice by restoring the seventh column and taking thirteen zero-syndrome words. The archive supplies each code and checks every possible receipt.

The reverse test for [dispatch](campaign54_dispatch.md) is to ask which extra error locations preserve a given decoder. At $[8,12]$ a single vulnerable reply destroys the six-bit current guarantee even though no second error is allowed. A requirement to decode a fixed logical letter before choosing the observation would miss the role of receipt-dependent queries.

## New streams

[Fresh operands and bills](../artifacts/campaign55/windowsamples.json) · [Scoring](fiftyfive/windowplay.py) · [Predictions](fiftyfive/operations_plan.md#execution)

At strides 67, 71, 73, 79 and 83 we replayed 24 streams each and recomputed every date from the pilot tape and service payments. The last-disagreement rule pays permission to preview, keeps the entire longest pilot prefix, and changes dates for one unit from the previous choice, reset to 15 at each stride. The frozen variant pays for the first disputed service if it falls in 11 through 16. It stops then only for a learned-order premium of at least 601. The supplied version buys a comparison bit. The physical version pays for the unused service.

| Rule | Savings against 15 | Worst excess | Above three |
|---|---:|---:|---:|
| Fixed 15 | 0 | 69,223 | 31 |
| Fixed 6 | −1,129,483 | 303,226 | 8 |
| Header | 122,752 | 14 | 6 |
| First disagreement | 122,679 | 15 | 2 |
| Last disagreement | 122,768 | 2 | 0 |
| Unrestricted first comparison | 122,760 | 3 | 0 |
| Same by running both | 106,304 | 2,264 | 8 |
| Window comparison | 122,767 | 3 | 0 |
| Same by running both | 120,678 | 2,092 | 1 |
| Supplied optimum | 122,888 | 1 | 0 |
| Supplied optimum charged four bits | 122,408 | 5 | 120 |

The frozen threshold avoided the previous reversal at 66,376. Only one new stream, 96,743, required the window comparison. Its premium was −426, leaving the decision unchanged. The new data never exercised the stopping branch. The forecast for last disagreement held. On the separate collision family both rules still choose 18 throughout, missing twelve dates and losing as much as 264,253 before fees. The empirical successes give no worst-case guarantee. A next test should require several paid current questions whose times may depend on earlier responses, with the single-error budget shared among the questions. This would test whether the same isolation bound controls a decision tree.
