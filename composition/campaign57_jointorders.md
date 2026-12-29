# Choosing the first order for a later replacement

[Prediction](fiftyseven/jointorders.md) · [LVI service](campaign56_motionswitch.md) · [Optimizer](fiftyseven/_jointorders.cpp) · [Order controller](fiftyseven/jointorders.py) · [Every tied order](fiftyseven/allpareto.py) · [Optimal policies](../artifacts/campaign57/jointorders.json) · [Restricted policies](../artifacts/campaign57/allpareto.json) · [Tests](../test_composition57_jointorders.py)

**An initial order dominated in the fixed-service experiment can be necessary for a new optimum.** This remains true even after allowing every ordering that ties any point of the old peak versus total frontier. The option to replace after disclosure changes which information belongs near the beginning.

Keep the [four public menus, assignment and billing rule](campaign55_motionsummary.md#finite-price-of-sharing-a-sensor-order) at nine steps. The early choice now optimizes a permutation of each menu. After learning the table choose between its first sufficient prefix and one paid installation from the 24 inner sites, at most twelve sites. Decide before seeing any answer. The fee $P$ includes local setup and applies once on each history needing that replacement. All sites have twins. The reader can lose one reported copy after commitment without changing this bill. Add 11 bits for the public table, two for the initial message when used, five for status, seven per addressed live copy and the [signed word charge](fiftyfive/_motionbill.py). The starting bank is public. The objective here is total traffic on the 1,680 inputs. Peaks in the replay are attained prices of the selected policies.

## Exact switch intervals

The open intervals below are fees where optional replacement costs strictly less than both the cheapest fixed total and the late-only policy. The latter saves two bits per input, installing after disclosure and charging $P$ whenever an installation is needed.

| Allowed first orders | Based | Free |
| --- | --- | --- |
| One recorded representative per old frontier point | $6542/371<P<143$ | $7400/213<P<87$ |
| Every order at every old frontier point | $6542/371<P<143$ | $7520/217<P<87$ |
| Arbitrary permutations of the same four menus | **$3151/185<P<143$** | **$3541/107<P<94$** |

The late-only totals are $55{,}264+1{,}020P$ and $42{,}612+414P$. Free revisions at the early bank cost exactly the corresponding constant plus $3{,}360$. Fixed service costs 89,658 and 61,560. Thus setup charges can wipe out a genuine improvement in the variable part. For instance at 32 the optimal free service with a revision option costs 56,082, still 222 above late-only. At 90 it costs 61,544, sixteen below the old fixed total even though **every** fixed-frontier order with the option now costs at least 61,560. The four histories that switch are enough to pay for changing the original order.

| Mode and fee | Old listed orders | All fixed ties | Joint optimum | Histories paying for a revision at the joint optimum |
| --- | ---: | ---: | ---: | ---: |
| Based, 24 | 76,888 | 76,858 | 76,698 | 550 |
| Based, 52 | 85,478 | 85,478 | **85,099** | 184 |
| Free, 48 | 59,300 | 59,296 | 58,790 | 137 |
| Free, 58 | 60,569 | 60,569 | **60,006** | 110 |

Taking all old ties can save up to 54 and 20 bits over the archived representatives. Even allowing those ties, unrestricted initial orders gain up to **379** at 52 and **563** at 58. These maxima compare complete piecewise-linear curves, including noninteger crossing fees. The purchase counts choose the smaller slope on a tie.

## A finite optimization proof

For each table regenerate all minimal adequate subsets from the face obligations and project its signed words on those actual sites. Deleting sites cannot increase reduced length, so these subsets suffice for the best revised total $g_i$ excluding the fee and fixed bits. Let $z_i$ be the population of table $i$. Empty observations make no variable contribution.

Suppose adding $j$ completes prefix set $S$. A table stops here exactly if every obligation meets $S$ and at least one meets it only at $j$. This test assigns the table to exactly one transition on any permutation. With $e_i(S)$ the full price of those prefix readings on its histories, excluding fixed bits, the edge contributes
$$
 \sum_{i\text{ stopping here}}\min\{e_i(S),g_i+z_i P\}.
$$
The revision is physically selected when the count arrives. The transition charges it once for bookkeeping. Every earlier decision is reconstructible from the table and order.

At fixed rational $P$, minimize the sum over the subset lattice. Each optimum supplies its affine function and a full permutation. Start at zero and 1,024, the latter larger than any possible saving per history. Query the intersection of two known optimal lines. If no cheaper line occurs there, each is optimal up to the intersection from its own end, by linearity. Otherwise an optimum of strictly intermediate slope appears. Recursing terminates since slopes are integers with bounded sum. This computes 86 global pieces for based recovery and 54 for free.

For the tie control fix a prior peak cap. Minimize the **unrevised** total in the lattice with that cap and retain all predecessor edges attaining the minimum at each subset. Every optimal permutation uses such edges by prefix replacement. Conversely every retained root-to-terminal path is optimal for the cap. The four individual minima sum to the archived frontier total including fixed bits. Now repeat the revision calculation on precisely these edges, then take the lower envelope over the eight based or two free peak caps. Replaying all selected permutations against the original Python ray and cancellation rules reconstructs their affine pieces. The independent small-menu test enumerates every order and verifies both restrictions.

The [display experiment](campaign57_display.md) has the same timing issue. The purchase intervals here depend on being able to offer the replacement after disclosure. Its receipt, setup price and payment deadline must enter the comparison together. On the [whole-cell service](campaign57_driftrescue.md) the loss flag itself changes which questions a public installation must answer.
