# One damaged transcript and one post-enable reading

[Ten observations](campaign62_observations.md) · [Code](sixtytwo/observations_sensors.py) · [Certificates](../artifacts/campaign62/observations_sensors.json)

## The uncalibrated six-cycle

Keep the [order-six forest](campaign61_observations_forest.md), with common received singletons and four-sets, at most one error of each kind per explanation, reliable pairs and unknown scale. Omit the six cycle pairs $01,12,23,34,45,05$ in the first wave. A final adaptive choice of one pair gives a **ten-reading design even with unknown scale**. This matches the calibrated upper bound. The [swapped wedge](campaign61_observations_forest.md) still requires ten with this first wave. Unrestricted adaptive minima remain open. The adversary must account for **every** failed choice by explanations on one transcript, possibly different explanations on different choices. We strengthen the earlier comparison in three ways.

### An isolated damaged sensor cannot hide a second instrument of the same type

A coarse vertex gives the component partition and the singleton error location, using 6 for no damage. There is at most one instrument per vertex on a transcript. Indeed two with equal true singletons already coincide by [LXI](campaign61_observations_forest.md#eliminate-complete-singleton-agreement-first). Otherwise only one true singleton differs, say 5 after rotation. At the same scale a changed diagonal requires all three reliable neighbours of 5 to share its component in the larger model. Since the partitions coincide, any other axis outside that component is a shared isolated spectator if it belongs to a singleton block. The following direct argument covers the other possibility too.

At equal scale a common isolated spectator among the five is already impossible by [LXI](campaign61_observations_forest.md#complementing-on-five-axes). The only remaining partition is $1235$ and $04$ since the forest has at most four edges. Take each of the three pairs $pq$ in $123$. If $T_{pq}$ changes then $T_{pq04}$ changes, since $T_{04}$ is reliable and across components determinants multiply. Otherwise the two variances and covariance on $pq$ are fixed. The reliable pairs $5p,5q$ then force a change on the triple $5pq$ by the [strict Schur comparison](campaign58_observations.md#singletons-and-reliable-pairs). Hence $T_{5pq0}$ changes. This forces at least three distinct four-set differences.

At unequal scale the smaller instrument connects all five common axes by their reliable graph, hence has 5 isolated. The larger one has the same partition. The variance at 5 is determined by the ratio of a reliable pair containing 5 to its other singleton, and is equal in the two models.

Use here the [complementary support test](campaign61_observations_forest.md#complementing-on-five-axes) on this five-block with equal spectator variance. Four-set differences correspond to changes of complementary singleton and pair readings. They must be either two singletons or a singleton $u$ with the pair of its two missing neighbours on the path. Since the intact common triple 024 changes strictly with the scale, the only possible two changes are that triple times the spectator and the four-set 0134. Indeed the complementary pair is 13 with common missing neighbour 2.

This remaining pattern is impossible. Condition on sensor 4 in $D=I+C$ and consider the three conditional variables 0,1,2. Their variances are the reliable ratios $T_{i4}/T_4$. The conditional covariances 01 and 12 are fixed, by $T_{014}/T_4$ and $T_{124}/T_4$, since all their signs are nonnegative. Now condition also on 1. Both remaining variances are fixed and $T_{0124}/T_{14}$ determines the nonnegative conditional covariance 02. Undo the last Schur subtraction to recover the covariance of 02 given 4 alone. Thus $T_{024}$ is fixed after all. These signs follow from the inverse M-matrix property under restriction and conditioning in the nonnegative forest gauge. The test uses no unpurchased triple. A triple common by the four-set comparison is used only to compare the two candidate instruments.

### Keep the actual damage

For each pair of explanations run the [sign, cut and joint tests](campaign60_observations_forest.md#sufficient-conditions-as-finite-incidences), using all chord readings and also the optional chord on the branches requiring agreement there. Enumerate possible sets of **true** four-set differences up to size two, imposing the whole complementary support for every eligible isolated spectator. With two differing positions each model must be wrong at one of them, in either order. With one differing position they must both be wrong there or one must be correct everywhere. With none, either both correct or both wrong in the same position. Record also the sign of the correction from the received to the true singleton. For two different damaged positions the other model has the true value there. At a shared damaged singleton the strict order must agree whenever the signs differ.

A last choice can fail only through a pair of different explanations. Build the graph on the coarser vertices, recording for each edge the union of possible last failures. Add first-wave adjacency even without a last failure. Search all cliques supporting every last failure. Inside each, repeat with the actual error positions and signs, keeping exactly one vertex per possible explanation. Rotation and reversal of the six-cycle transport the omitted links, the partitions and both error positions together. Signs use the ratio of **raw** singleton values, so if scales are ordered the relevant threshold on the variance ratio is $L/L'$.

### One more scalar comparison

For an explanation $A$ let $L_A$ be its scale. With damage at $i$, put $B_A=L_A Y_i/T_i^A$ using the common received singleton $Y_i$. If there is no damage only $L_A$ is needed. The quantities $B_A,L_A$ are ordered by the correction sign. For any reliable pair $jk$, $Y_jY_k/T_{jk}$ is bounded below by $B_A$ if it contains $i$, otherwise by $L_A$. Equality holds exactly at disconnection. Thus two instruments imply equality of their quantities at that pair if both are disconnected. If just one is disconnected, its quantity is strictly greater. This comparison involves an erroneous singleton only when it belongs to that pair. Even if a received singleton is nonpositive the same strict inequality with a negative numerator would not be justified. In that case the error location is public since every true singleton is positive. One can first substitute an arbitrary positive value different from the truth for every candidate in a finite putative failure family. Such a finite family suffices by taking one failing pair for each last choice.

Include these comparisons for every chord and ask if **one selection of witnesses** for all six additional failures can coexist. Each selected pair must obey the same comparison on its proposed last chord. Identify equality classes and reject strict cycles. The quantities in this calculation are necessary constraints. The retained graph does not construct an admissible positive definite precision forest from a feasible order.

### Equal variances break the remaining cycle

There are 42 complete coarse cliques and 30 distinct coarse projections of complete refined witnesses. All 30 survive the order test. Each is a triple, and each contains, up to dihedral symmetry, the following **two** models.

* $A$ has components $0123$ and $45$, with singleton error 4.
* $C$ isolates each of $0,4,5$, has any of the surviving partitions on $123$, and has singleton error 5.

The [tests](../test_composition62_observations.py) check this containment directly on all 30 certificates. No pair of this form is realizable. Write $d_i$ for the diagonal of $D$. Since 04 and 15 are disconnected in both and the raw readings at 0 and 1 are truthful in both, the actual variances
$$
                 d_4=T_{04}/T_0,\qquad d_5=T_{15}/T_1
$$
agree between models. The raw readings at 4 and 5 themselves need not agree. For **each** reliable $pq$ from $02,03,13$, block multiplication gives
$$
 T^A_{pq45}=T_{pq}(d_4d_5-(D^A_{45})^2)
      <T_{pq}d_4d_5=T^C_{pq45}.
$$
The strict sign is the positive within-component covariance. Three four-set discrepancies exceed the allowance of two. This argument uses neither scales nor the third member of the clique. It returns an additional pair test to the old sign search. A disconnected chord may reveal the variance at a damaged coordinate even while the base remains unknown. Using two such variances together prices a whole family of intact blocks.

Now select any last pair absent from the failure union on the actual first transcript. As in LXI this can use exact real feasibility separately for each proposed failure, quantifying over the finite possibilities for the damaged positions and forest supports. No one fixed last pair suffices because every five remaining cycle edges contain a wedge. No bound on numerical conditioning is asserted.

## An exact price for a new degree

Keep the [two one-board installations](campaign61_observations_live.md), first gate at 862 or 984, all three original input bits and its enable. A later live gate, when enabled, pays one of $(0,1,10)$ or $(0,1,12)$ more than the actual first bill. Test what one transmitted bit of a specified signal can do. Here the bit is the sole conditioning argument of the later choice. In particular supplying the full earlier list too would change the enable row.

Let $v_i$ be a candidate signal on the sixteen first settings and $b_v=\sum_{i:v_i=v}(-1)^{|i|}$ with Hamming weights in four bits. The largest possible absolute degree-five coefficient is
$$
      (\max\delta-\min\delta)\sum_{v:b_v>0} b_v.
$$
Indeed the old first bill cancels between the two later enable states. On each signal class the single price multiplies $b_v$, and their sum before weighting is zero. One bit distinguishing positive from nonpositive $b_v$ attains the upper bound. Without a bit the coefficient vanishes.

| Signal | 862 | 984 |
|---|---:|---:|
| Incoming list only | 0 | 0 |
| First enable only | 0 | 0 |
| Actual price | 10 | 72 |
| Increment over disabled bill | 10 | 12 |
| List together with first enable | 80 | 96 |

Thus even a bit of a physically paid increment breaks degree four, while the actual enable bit consumed alone does not. The archive gives each threshold truth table and takes full signed differences of the thirty-two bills. This is the same structural distinction as the sender's erased type. A report that is uninformative about a requested interaction can become sufficient in combination with the installed list.
