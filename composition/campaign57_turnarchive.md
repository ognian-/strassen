# Releasing one exterior centre changes a prediction

[Law for distinct centres](campaign57_turngirth.md) · [Census](fiftyseven/turnarchive.py) · [24 tables](../artifacts/campaign57/turnarchive.json) · [Release forecast](fiftyseven/freezepath.md) · [Partial matchings](fiftyseven/freezepath.py) · [512 outcomes](../artifacts/campaign57/freezepath.json) · [Tests](../test_composition57_turnarchive.py)

**Any of six exterior releases destroys the independent pair in each of eight selected triples.** Which way the third interaction points can require every one of the six exterior choices. One outcome on an actual trace has the pure parity contrast of the [signed circuits](campaign57_stallring.md), with different costs and a different underlying mechanism.

## Paired census

Keep [the same historical synthetic motion traces](campaign56_twinturns.md), splits 2 and 3 of lengths 4,095 and 4,096, families 10 and 11. Use original, shuffled and Euler orders and both line and square predictors. This is a fixed historical comparison. No fresh files enter this sample. Enumerate triples of eligible centres and one nonempty forecast class and real departing letter at each, including combinations for which the joined moment vanishes.

| Among 12,247,552 choices in each law | All other centres free | All other pairings frozen |
|---|---:|---:|
| Nonzero third cumulant, all pairs dependent | 11,142,144 | 10,723,732 |
| Nonzero third, exactly one independent pair | 0 | 8,464 |
| Nonzero third, two or three independent pairs | 0 | 0 |
| Cancellation of two nonzero oriented products | 0 | 0 |

All moments are calculated exactly. The last row concerns opposite products of equal magnitude. Independent local pairing makes all cross-centre cumulants zero. Original and Euler controls agree on the entire free table. The frozen experiment fixes the exterior of **three** centres even when testing a pair.

For example, choose split 2, original 10, square predictor. At centres $1,8,9$ take cells $(8,8),(7,1),(2,8)$, respectively. The covariances in lexicographic order are
\[
 -32791/309923550885,\qquad 0,\qquad -185335/253676877948 .
\]
Only one orientation contributes to the third cumulant $-31395749/474843541925696112$. Release just centre 2. The formerly zero covariance becomes $100419489562/2555820043693725367$, both orientations contribute and the sign stays negative.

## The six outside decisions

In each run with a surviving triple and one independent pair take the triple maximizing the absolute third cumulant under the freeze, breaking ties by enumeration order. The follow-up asks about these eight selected triples only. Keep the same three cells, expose repeats under the original weak composition law and free each possible subset of the six others. Contract only the remaining paired paths, leaving the sentinel intact. Recompute the means, all three pair moments and the joint moment. Subtract the mean product and the three mean times covariance terms. This agrees with the oriented-cycle calculation on all 512 cells of the eight cubes. Every first release destroys the original independence and no later subset restores it. No third cumulant becomes zero.

Give each subset $S$ a bit $f(S)$ for reversal of the original third sign. Write $m=\sum_S(-1)^{6-|S|} f(S)$. The last column maximizes sign changes over the 720 orders of freeing one centre at a time.

| Split, family, source, predictor | Reversed sets | $m$ | Most changes |
|---|---:|---:|---:|
| 3, 10, original, line | 1 | 1 | 2 |
| 3, 10, original, square | 8 | 2 | 4 |
| 3, 10, Euler, square | 62 | 0 | 1 |
| 3, 11, shuffled, square | 6 | 0 | 4 |
| Each of the four other triples | 0 | 0 | 0 |

For the first line the sole reversal is the subset $\{1,5\}$. This gives an exact information certificate. Sample a release subset uniformly under either even or odd cardinality. Every proper marginal of the six release labels agrees. The probability of a sign reversal differs by $1/32$. For the square predictor on the same input the difference is $1/16$. Equivalently a multilinear representation of either response needs degree six and a deterministic decision tree needs six individual release queries in the worst case, since a leaf of smaller depth contributes a product of fewer than six literals. Six suffice by inspection. These are separate predictors with individually selected cells.

The last shuffled row is a control on that reasoning. Its top contrast vanishes despite four sign changes along one release order. Large variation along a path and a nonzero highest-order inclusion/exclusion coefficient answer different questions. Recovering a sign also need not reconstruct the exterior. On the Euler row it is enough to know whether any centre other than 4 was released.
