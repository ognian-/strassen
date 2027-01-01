# A choice after the first sensor wave saves reliable readings

[Experiments](campaign61_observations.md) · [Prediction](sixtyone/observations.md#partial-disclosures-in-the-sensor-experiment) · [Enumeration](sixtyone/observations_forest.py) · [Certificates](../artifacts/campaign61/observations_forest.json)

The fixed minimum of [twelve](campaign60_observations_forest.md) drops to **at most ten with calibration** and **at most eleven without it**. One adaptive decision suffices for these savings. Both upper bounds are sharp given the indicated first wave. The unrestricted adaptive minima remain open.

Use the same six positions, $C$ positive definite with up to four forest edges in its inverse, the same nonnegative gauge, $D=I+C$ and raw readings $T_S=L\det D_S$. There is one common received transcript within one error on singletons and one on four-sets, plus the reliable pairs bought so far. Define the six-cycle by $01,12,23,34,45,05$.

* At known $L$ read the nine pairs outside the cycle. Choose one cycle edge.
* With unknown $L$ also read $05$ in the first wave. Choose one of the five path edges.

To make the choice consider every admissible explanation of this transcript. Avoid any last edge on which two distinct explanations agree. These are exact-real decisions, equivalently feasibility tests by real quantifier elimination on the finitely many forest types and error positions. Each test can require the two explanations to agree on the proposed last edge without specifying its value. No effective numerical conditioning or low computation cost is assumed.

For the converse after the first wave, [the swapped instrument](campaign60_observations_forest.md#the-fourth-edge-breaks-an-incident-omission) can hide the wedge $01,05$ on the cycle or $12,23$ on the path. On each pair of disputed singleton and four-set positions take the first value from one instrument and the second from the other. The exact matrix and the differing readings are recorded. The models agree on every first-wave pair. One more reading is sometimes necessary. Moreover each *fixed* choice of that last pair leaves another such wedge.

## Eliminate complete singleton agreement first

If two explanations agree on all true singletons then the scales agree. Otherwise the smaller-scale model has to connect both endpoints of every reliable pair by [the pair comparison](campaign60_observations_forest.md#sufficient-conditions-as-finite-incidences), connecting all six. This would require five edges.

At fixed scale and singletons mark the signs of the changed covariances around the cycle. A four-set seeing at least one change and only one sign must change its determinant. Indeed at the smaller endpoint the derivative of log determinant in that direction is nonpositive by the nonpositive inverse off-diagonals on restrictions. Strict concavity gives a strict decrease. Of the 364 nonempty signed subsets up to global reversal the only possibility with at most two forced differences is a full alternating cycle. The two partitions must then be the two perfect matchings. The checker enumerates all 202 partitions with at least two blocks, requiring connection on each positive edge at its larger end, likewise on each negative, and identical connection status on every chord.

For each matched edge $e$ let $p_e$ be the pair determinant divided by the product of its diagonals in the model where it occurs. Thus $0<p_e<1$. A four-set with a three-vertex path and a separate vertex equates adjacent $p_e$ whenever undamaged. A four-set with two separate edges equates opposite $p_e$. The six adjacent and three opposite comparisons form $K_{3,3}$ and remain connected after two deletions. Hence all retentions are equal. Each of the six remaining four-sets compares a square to a single copy, too many changes. Thus singletons all equal implies identical instruments.

## Complementing on five axes

The enumeration for four or five common true singletons uses the [LX sign and partition rules](campaign60_observations_forest.md#sufficient-conditions-as-finite-incidences). Only the cut, fixed-scale, intact moving-scale and joint triple tests are used. They apply to each omission set tested here. Each forces a four-set change or at least one change from a pair of four-sets. There can be at most two actual differences between explanations. One further test is essential.

If a spectator is isolated at both ends with unchanged **variance**, let $V$ be the other five and $g=T_V$. Four-set differences correspond exactly to differences of singleton and pair readings of the complementary instrument $g,(D_V)^{-1}$. Indeed a spectator four-set is the corresponding triple on $V$ times the same variance. Every reliable original pair in $V$ gives a known complementary triple. As in [LX](campaign60_observations_forest.md#closing-the-perfect-matching), one such triple avoiding all changed labels forces the same $g$ by strict monotonicity on the nonpositive chart. One meeting exactly one changed label then forces a contradiction at this $g$. If no label changes at all, one triple suffices. Equal complementary data and scale recover $D_V$, $L$, and the whole model. Thus enumerate possible **nonempty** supports up to size two among the fifteen complementary labels and retain only those lacking at least one of the two kinds of triple and satisfying the previous constraints. This condition is necessary independently for every such spectator.

In fact on five common singletons at common scale, a shared isolated spectator among them excludes the pair. Call the changed axis $x$. On $V$ the omitted pairs form a subgraph of a path. Every surviving support above consists of two singletons or a singleton $u$ and the pair of its two missing neighbours. This follows by the same small enumeration. In particular at most one original triple on $V$ changes. On $U=V\setminus\{x\}$ even a single differing pair would force two differing triples. For any nonempty subset of a four-vertex path at least two triples contain just one of its edges. Apply the fixed-singleton comparison. Thus all of $D_U$ agrees. There are at least two reliable links from $x$ to $U$. Each two force a triple change by the strict two-point Schur comparison. The only possible case is exactly two reliable links and exactly one triple change. That triple omits precisely the two missing neighbours of $x$. In a path those neighbours have a unique common neighbour, so $u=x$. The changed complementary singleton would be $T_U$, impossible.

## One transcript for all choices

Give each explanation a vertex consisting of its component partition and its one actual singleton error position, using 6 for no error. For two distinct explanations with two different singleton readings, the claimed errors must be the two differing positions, in either order. For one difference the errors are at that position on one side and at it or absent on the other. Include self-loops when signatures coincide.

For each pair of vertices collect every still possible last edge on which the models might agree by applying the preceding necessary tests **including** that extra pair. Add adjacency also for pairs of vertices compatible with the original first wave alone. These are relaxations. Run the tests on both orientations of the path or all rotations of the cycle when using symmetry. For completeness use a union of possible last edges. Store separately the locations of possible four-set errors of a single explanation from the first-wave comparisons, intersecting these necessary lists across relabellings. With two forced differences each model must have its error at one of the two. With at most one required difference allow any position.

All the true vertices must form a clique. A failed adaptive decision would require the union of edge labels, including loops, to cover every last choice on one such clique. On the cycle even the relaxation covers at most four of six. On the path just **two** cliques reach five, interchanged by reversal. One has the following partitions and singleton errors.

| Blocks | Error |
|---|---:|
| 1 and 02345 | 1 |
| 45 and 0123 | 3 |
| 34 and 0125 | 5 |

The second and third models force two differences among the four-sets complementary to $35,34,45$. The first and second force two among complements of $13,23,12,03$. The second model cannot place its one four-set error in both. This excludes the apparent obstruction. Testing five independent hypothetical transcripts instead would miss the saving.

**Return to the list experiment.** The same control applies to [two local gates](campaign61_observations_live.md). One missing bit cannot be supplied independently on two histories with the same physical list. Conversely an adaptive probe here can exploit the intersection of several claims about one shared error. The next comparison is to move the adaptive choice one date earlier while keeping the same first nine bills and withholding $05$ in the unknown-scale case.
