# LVI · Two increasing jumps fit the origin's exact bill

[Scope](campaign56_plan.md) · [Prediction before repair](campaign56_ahead.md) · [LV palettes](campaign55_turnboard.md#a-single-increasing-path) · [Moves](fiftysix/_stepshift.json) · [Replay](fiftysix/stepshift.py) · [Tests](../test_composition56_stepshift.py)

On the first 625 sites of the original ordered square spiral, the first centre is known only at reception. With two increasing jumps of four each, the least alphabet is **704**. This closes the 704–714 interval. It uses one message for both landings. Transmitting the identity of the first centre to the sender for free would leave the optimum unchanged.

Use zero-based indices starting at the origin. Let $T_i$ contain all later positions at Chebyshev distance four from $i$. There are $\sum_{x\in T_0}|T_x|=704$ paths from the origin. Their complete answers must be distinct. For the upper bound each reachable first landing $x$ requires a set of $|T_x|$ names. Two such sets must be disjoint when their heads can be seen from a common first centre. Conversely this suffices. Assign the successors of a head in order to its assigned names in order. With its first centre the receiver can recover the head and then the second landing. This gives the weighted colouring formulation of LV with 7,216 individual demands.

## Branching repairs

Delete the last ten names, numbered 704–713, from the [LV table](fiftyfive/_turnboard.json). This leaves 28 requests.

| First landing | 16 | 245 | 283 | 330 | 349 |
|---|---:|---:|---:|---:|---:|
| Missing names | 7 | 7 | 6 | 4 | 4 |

For a head $v$ requesting an additional name $j$ that it does not already have, evict the entire set of conflicting users of $j$, then give $j$ to $v$. All evicted users now issue their own requests. In each repair tree use a name at most once. Thus a tree with no unfinished requests adds one fulfilled demand and leaves every other demand count unchanged. During the repair the names always stay independent.

Ordinary augmenting paths found twenty repairs, using 76 transfers. Next one branching node followed by paths sufficed for four repairs costing 23 transfers. The remaining requests were three for 283 and one for 16. Solve the following relaxed dynamic program. A request at $v$ has trial size
$$
 1+\min_{j\text{ available for trial}}\ \sum_{u\in N(v)\cap C_j} d(u)
$$
where $C_j$ is the set holding $j$ and $N(v)$ the open conflict neighbourhood. Start at infinity and repeatedly lower $d(v)$ to its trial size. This ignores possible name reuse across branches. Take finite low values as guidance for actually building a tree and check every eviction. Four further trees of sizes $5,6,6,7$ finish the repair.

For instance the final tree places 16 at 495 and evicts 122. The displaced head takes 603, evicting **both** 296 and 350. Give 296 name 351, passing the request to 284 which gets 471. Give 350 name 499, passing requests to 156 and 210. Names 694 and 574 respectively settle them. The file groups repairs by stage, then by tree. Each row gives the recipient, the name and all evictees. The [archive](../artifacts/campaign56/stepshift.json) reports how many distinct names were modified. Independent tests use each possible pair of landings in the original order.

This is a transfer from [multi-input search](campaign56_plan.md) to movement. The previous narrow repair rule tracks one outstanding obligation. On the concrete last trace two simultaneous obligations arise twice. Conversely the small resulting integral trees show exactly why independent values alone are insufficient in the relaxed search. Reusing an already transferred name could change all its conflicts, invalidating a planned second branch. A useful next test is the three-jump price, applying this rule first to the heaviest conflicting heads. These traces give no exclusion for other path-only repair orders. The [independent repeating protocol](campaign56_ahead.md) has different legal continuations and a different alphabet.
