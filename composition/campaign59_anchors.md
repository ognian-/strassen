# LIX · Measuring before quoting a cyclic price

[Sign game](campaign59_orientations.md) · [Prediction](fiftynine/participants.md#precision-on-that-same-frame) · [Computation](fiftynine/anchors.py) · [All 600 budgets with witnesses](../artifacts/campaign59/anchors.json) · [Tests](../test_composition59_cyclic.py)

We still want the correct **integer price** of the hidden installation. Before quoting we can read at $k$ distinct anchors, chosen in advance. The available anchors are $0,\ldots,m$ on a walk making at most $m$ forward moves from zero. The observation is the true unscaled rational coefficient vector of the incoming edge, with independent adversarial absolute errors at most $\epsilon$ in each coordinate. Use either output entries 3 and 15 or all sixteen, in the specified order. A tap costs one position in either model. Reading all sixteen costs more scalars. No product input values are used. The observer acquires no other signs.

Define $V$ as the best minimum separation of histories with different prices, measured in units of $1/(2C)$ where $C=2^{24}-1$. The exact success criterion is
\[
                        \boxed{\quad 4C\epsilon < V .\quad}
\]
Indeed the error boxes intersect at equality by taking a midpoint. Strict separation allows lookup of a unique price even if it leaves multiple orientations. This compares the required accuracy of the measuring instrument. It does not bound the cost of building that instrument.

## Findings

In the absence of a travel restriction the optimum scores are

| Positions | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Two entries | 2 | 4,096 | 59,904 | 155,648 | 442,368 | 618,892 | 956,960 | 1,048,576 |
| Full vector | 2 | 4,952 | 77,626 | 273,280 | 557,056 | 1,225,728 | 1,271,648 | 2,097,152 |

| Positions | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Two entries | 1,486,848 | same | same | same | same | same | same | same |
| Full vector | 2,105,376 | 2,535,168 | 2,621,440 | 4,194,304 | 4,194,368 | 4,210,688 | 4,256,752 | 4,371,830 |

| Positions | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Two entries | 1,486,848 | same | same | same | same | same | same | same |
| Full vector | 4,382,720 | 4,902,912 | 4,915,200 | 5,070,848 | 5,136,048 | 6,291,456 | 8,257,536 | same |

One anchor already identifies the entire sign pattern exactly. The smallest possible nonzero difference has score two by the lowest differing digit. A change at just the next vertex from a discounted reference word attains that score and changes its price. Thus the precision prediction at one position was exact.

Even with free choice of origin, **uniform spacing can lose**. With the scalar pair at two positions the best equal spacing scores 3,754. Positions 0 and 11 score 4,096. With all entries, opposite positions 9 and 21 win. At twelve positions the best equal spacing scores 4,161,536 on the full vector, below the irregular optimum 4,194,304. This is a geometric sensitivity to the particular labels the walk encounters.

With the starting point fixed, from move one through eleven, the start and the current position suffice at the best attainable score $2^{m+1}$ for both instruments. At move twelve this score requires a third position. Up to move 19 the score still doubles each move if enough stops are allowed. The scalar panel first reaches its ceiling at move 20 with ten stops, or at move 21 with nine. The full vector first reaches its ceiling at move 23 with 23 stops. Restricting to consecutive early positions thus changes both the efficiency of placing one more tap and which instrument is worth buying. These are fixed placements. We leave adaptive anchor choice under error open.

## Why restricting to two changes gives the exact answer here

Encode signs by the vertex bits of the [preceding study](campaign59_orientations.md). Write $r$ for a reference word and $x$ for a toggle of vertex signs, normalizing bit zero in each. Let $F_j$ be the selected entries of the installed column $W_{w_j}$ multiplied by the vertex sign in $r$. On an anchor $a$ the score between $r$ and the toggled word is
\[
                 \left\|\sum_{j:x_j\ne x_a}
                         2^{(j-a)\bmod 24}F_j\right\|_\infty .
\]
We need consider only 32 reference words, since one endpoint of every price change has a discount. We first **restrict the adversary** to flipping two edge signs, or one cyclic interval of vertices. Every such toggle changes the price at each of the 32 references. This gives 8,832 score vectors.

For each vector sort its 24 sites by increasing score and assign to each nested prefix set its maximum. Take minima over all assignments, then propagate minima from supersets down to subsets on the Boolean cube. This gives the exact two-change upper bound for **every** one of the $2^{24}$ site menus. Indeed for any menu, its last site in a particular vector's order identifies a prefix with the same maximum. Then maximize by number of positions and last permitted site.

The restricted optimum can overstate the actual tolerance. To certify attainment we test each proposed winner against every change with a different price. Here is a compact reduction for that direction.

For a fixed reference and anchor, inspect predecessors in reverse order. Suppose $j=a-d$ is the closest predecessor whose bit differs from the anchor. Its contribution has magnitude $2^{24-d}$ on each nonzero coordinate. In each such coordinate allow every remaining opposing sign to cancel as much as possible and ignore reinforcing signs. A lower bound is $2^{1-d}L_j$, where
\[
 L_j=\max_{\ell: F_{j,\ell}\ne0}
       \left(2^{23}+\sum_{s=1}^{22}2^{23-s}
            \min(0,F_{j,\ell}F_{j-s,\ell})\right).
\]
The extra distant summands beyond the true wrap only weaken the test. While this lower bound reaches the proposed score, the predecessor bit **must match** its anchor in any strictly cheaper counterexample. Stop at the first inconclusive comparison at each anchor. Merge all forced equalities. Fix the block containing vertex zero and enumerate every remaining block toggle. Discard equal prices and compute the true distances of all others using the original columns.

At most ten free blocks survive on any tested winner, six for the scalar pair. None of the larger changes beat the proposed scores. Thus two sign changes suffice to witness a limiting pair for every budget here. This conclusion came from the unrestricted check. A rule requiring only two changes in every search would be unjustified.

The [replay](../artifacts/campaign59/anchors.json) records the optimal masks and scores in row $m$, column $k-1$, followed by certificates with the mask, score, residual counts, maximum free blocks, limiting reference and toggle. Each limiting pair is separately evaluated by signed readout sums. The same check is applied to the best uniformly spaced menus for each divisor of 24. The short laws at the beginning of the walk are exact finite findings on this installation.
