# Twelve reliable pair readings, exactly

[Question](campaign60_observations.md) · [Finite proof and example](sixty/observations_forest.py) · [Certificates](../artifacts/campaign60/observations_forest.json)

**Theorem.** In the [six-axis instrument](campaign56_threeedges.md) with at most **four** forest edges, a fixed family of reliable pair readings suffices exactly when the omitted pairs form a matching. Thus 12 are necessary and sufficient. There are 15 minimum designs. Of the 105 ways to omit two, **all 45 disjoint omissions work and all 60 incident omissions fail**. These conclusions hold both with trusted and with missing calibration. This reverses the forecast about the more dangerous placement.

Off-diagonal support of $C^{-1}$ is the forest, $C$ is positive definite in the nonnegative gauge, $D=I+C$, and a raw reading is $T_S=L\det D_S$, $L>0$. At most one singleton and one four-set are wrong, independently. Write $y_i=T_i$, $q_{ij}=T_{ij}$ and $d_i=D_{ii}$. Two competing explanations therefore differ on at most two singletons and two four-sets. The [returning walk theorem](campaign56_threeedges.md#a-positive-expansion-at-every-component-size) gives strictly positive covariances within a component even after conditioning on any other sensors. Precision matrices of principal restrictions have nonpositive off-diagonals.

## The fourth edge breaks an incident omission

The [earlier hub swap](campaign57_observations.md#retained-actions-and-a-fourth-forest-edge) changes two singletons, no pair and **eight** four-sets. Move one edge from its star to its outsider. Set $L=1$ and take

$$
 C=\begin{pmatrix}
35/31&0&0&0&0&1/4\\
0&1&1/16&1/16&1/4&0\\
0&1/16&1&1/16&1/4&0\\
0&1/16&1/16&1&1/4&0\\
0&1/4&1/4&1/4&1&0\\
1/4&0&0&0&0&31/32
 \end{pmatrix}.
$$

The block on $0,5$ is positive definite. Condition the middle block of $C$ on 4 to get $(15/16)I$ on its three leaves. This proves positivity and the four claimed precision edges. Interchange 4 and 5. The complete differences up to the prescribed sizes are

| Positions | Before, on the first position | After |
|---|---:|---:|
| 4 and 5 | $2$ | $63/32$ |
| 04 and 05 | $132/31$ | $128/31$ |
| 1234 and 1235 | $62465/4096$ | $1029231/65536$ |

Each second position reverses the values. A received list using one entry from each model on each conflicting pair of singleton or four-set positions is within both error budgets. Relabel to any omitted wedge. Every sufficient fixed design must contain all but a matching. This construction already works at a known base.

## Sufficient conditions as finite incidences

It suffices to prove recovery after omitting a perfect matching. The implementation also runs the two-link test directly, to check the smaller cases and isolate the mechanism. Label the common singleton positions $U=\{0,\ldots,k-1\}$. Write $L'\ge L$, $h=L/L'$ and $r_i=d'_i/d_i$. Then $r_i=h$ exactly on $U$. In correlations $x_{ij}$, a reliable pair gives

$$
     h(1-x_{ij}^2)=r_i r_j(1-(x'_{ij})^2).
$$

If $r_i r_j<h$ require old connection, if larger require new connection, and at equality require matching connection status. For $k=6$, different bases would connect the entire old forest on the reliable graph, impossible with four edges. At common base only omitted covariances could change. Any one that does is the only possible change on at least four four-sets for matching omissions, or three for two incident omissions. Condition on the remaining two positions. A change in the nonnegative conditional covariance changes its square, thus changes every such reading.

For $k=4,5$ enumerate the two component partitions among the 202 partitions with at least two blocks and apply those tests. At common base record each exceptional $r_i$ as below or above one. Otherwise use below $h$, between $h$ and one, one, or above one. For the two exceptions permit any sign for their product relative to $h$, except the immediate consequences of multiplication of bounds. For example $r_i<h,r_j\le1$ forces product below $h$. This relaxation can add cases. Only the signs are needed. Normalize omission patterns under permutations of $U$ and its complement.

Use the following forced differences. All triple readings used in the proof are **latent**, with no new probes.

* **Cut.** For a four-set partitioned into two reliable pairs, the determinant is at most the product of those pair readings divided by the base, with equality exactly at disconnection across the partition by the Schur complement. At unequal bases an old cut forces change, at equal bases a cut in just one model does.
* **Fixed scale.** Take three unchanged positions with intact pair triangle and a fourth with changing diagonal. All three links reliable force change by the [two-point Schur comparison](campaign58_observations.md#singletons-and-reliable-pairs). With just two links the result persists if the changed coordinate is disconnected from the triple at its smaller diagonal. Indeed conditioning at the larger diagonal on one reliable neighbour gives exactly the smaller variance. Conditioning on the second strictly reduces it, since both neighbours must be attached at the larger diagonal. It also persists if the third neighbour is disconnected from the changed coordinate at both ends. In that case the third is outside the block of the two others, whose intact covariance carries this disconnection to both ends. Apply the same two-point comparison on the remaining pair of neighbours. Its strict Cauchy bound already holds in size two.
* **Moving scale.** With unequal bases an intact triple or four-set in $U$ increases strictly by the [triple derivative](campaign57_observations.md#retained-actions-and-a-fourth-forest-edge) and [conditioned comparison](campaign59_capsule.md#a-strict-comparison-on-an-intact-four-set). In the separate two-omission control only, when $k=5$ at common base one internal missing pair can first be recovered by its three containing four-sets within $U$. Two internal omissions would leave all links of the exceptional sensor intact, forcing a six-block at the larger diagonal.

The decisive **joint test** compares multiple extensions of a single triple $P$. For each $z$ outside it find the first $i\in P\cap U$ with $iz$ reliable. Skip if none. Then

$$
 \frac{T_{Pz}}{T_P}=\operatorname{Var}_D(z\mid P)
 \ \le\ \operatorname{Var}_D(z\mid i)=q_{iz}/y_i .
$$

Equality holds exactly when $z$ is disconnected from both other axes in $P$. The right endpoint is shared. Thus agreement of this four-set forces the sign of $T'_P-T_P$ to be positive when the old bound is tight and the new one strict, negative in the reverse case, zero when both are tight. With both strict impose nothing. Two answers requiring different signs cannot both agree. Record their two positions as an edge, and record individual failures when an intact common triple already has positive sign. Try covering the forced positions and every edge with two four-sets. This is where testing each reading separately loses decisive information.


## Closing the perfect matching

There are just three normalized placements. Counts below are for surviving **sign and partition cases**, excluding the trivial $k=6$ argument. The columns count rejections by single positions, then by joint tests, then cases for the two proofs below. The base distinction is equality versus $L'>L$.

| $k$ | Omitted | Equal base, single / joint | Unequal, single / joint | Residual four / five |
|---:|---|---:|---:|---:|
|4|01,23,45|0 / 6|0 / 298|32 / 14|
|4|01,24,35|2 / 0|60 / 20|0 / 0|
|5|01,23,45|4 / 2|59 / 9|0 / 0|

In every residual case $U=0123$ and both exceptional raw singletons change. Here a second chart for the same instrument resolves what the sign comparisons leave.

For $V$ of size four or five set $g=T_V$, $H=(D_V)^{-1}$. Complementary minors give

$$
                T_{V\setminus S}=g\det H_S .
$$

This new instrument has nonpositive correlations. On a triple, with raw singletons $Y_i$ and pairs $Q_{ij}$ fixed, its raw triple increases strictly with $g$. Indeed the derivative formula from LVII is proportional to $(1-yz/x)(1-xz/y)(1-xy/z)$ for three correlations $x,y,z$, all strictly negative between the two bases because $x=-\sqrt{1-g Q_{ij}/(Y_iY_j)}$ and likewise for the other two. Endpoint zeros follow by continuity. At fixed $g$ a change of **one** raw singleton or pair on a triple changes its value strictly. To see the signs, expand the raw triple divided by $Y_1Y_2Y_3/g^2$ as

$$
   -2+\sum_{i<j}\frac{g Q_{ij}}{Y_iY_j}-2|xyz| .
$$

Increasing a single pair increases the sum and weakly decreases the last magnitude. Increasing one singleton, after multiplying back, decreases the non-product part strictly since the coefficient contains $-2+gQ_{jk}/(Y_jY_k)\le-1$, and the subtracted product can only grow.

**A useful four-axis consequence.** If $T_U$ and all four triples on $U$ agree, then the omitted pairs $01,23$ on $U$ agree too. In its complementary chart the scale and singletons agree. Each triple contains only one of the two undetermined pairs, and its own raw value is an agreed original singleton. Apply the fixed-scale strict test. This is impossible for $L'>L$ since now every original triple on $U$ must strictly increase.

**Four-axis residual.** The checker verifies that 4 and 5 are both disconnected from $U$ in both models, with $r_4=r_5=1$. At least one of the four sets $ij45$ with $ij$ a reliable pair of $U$ agrees. Factoring its value gives equal $\det D_{45}$. Therefore if any triple on $U$ changes, adjoining 4 or 5 gives two changed four-sets, using the full allowance. All $ij45$ then agree and force all pairs on $U$ equal, contradicting the triple comparison on every other triple. Hence all triples agree. Each omitted pair must change, since any triple containing it has the other two pairs reliable. Those changes force differences at $0145,2345$, so $T_U$ agrees. Apply the four-axis consequence.

**Five-axis residual.** There is an isolated spectator among 4 and 5 in both models with unchanged variance. Take $V$ to be the remaining five. Every triple reading on $V$ times that variance is a four-set reading with spectator. Therefore at most two differences in total are allowed among the five complementary singletons and ten complementary pairs on $V$. Eight of the ten complementary triple values agree, from the eight reliable original pairs on $V$.

The small incidence check in `dual` exhausts the 121 possible error supports on those fifteen labels. Every nonempty support meets some reliable triple in exactly one contained label. And some reliable triple avoids the support unless the two bad labels are precisely the singleton positions of one omitted original pair. In this last case all original triples on $V$ agree and $T_U$ also agrees because the remaining exceptional axis lies outside both bad positions. The four-axis consequence excludes it. Otherwise the clean triple fixes $g$ by strict increase. The triple with just one error excludes any nonempty support by the fixed-scale strict test. With no remaining error $H$ agrees entrywise by the nonpositive gauge, so $D_V$ and $L$ agree, again impossible.

## Direct thirteen-pair checks

The theorem already implies the disjoint case by omitting one more disjoint pair. In the independent two-omission enumeration two extra comparisons occur.

* On an intact four-set consisting of two unchanged positions and two exceptional sensors, an old outsider and a new outsider exchanged, disconnected from one another at both ends, force strict change when $L'>L$. Use the [LVII swap formula](campaign57_observations.md#retained-actions-and-a-fourth-forest-edge) on these four coordinates only. The last inequality may be weak at a split endpoint, which still gives strict increase on moving up to it. This excludes two remaining cases.
* The final eight unequal-base cases omit $01,45$ and share an isolated outsider $v$ among 4 and 5 with fixed variance. The other sensor $w$ shares a five-block with $U$ at both ends. Two differences are already forced, $v023$ and $v123$. Thus $T_{wij}$ for $i,j\in123$ agree by adjoining $v$, and $T_{w123}$ agrees. Condition the instrument on $w$. Its scale $y_w$ changes, its three singleton readings $q_{wi}$ and three pairs $T_{wij}$ agree, and its triple $T_{w123}$ must therefore change by the ordinary positive triple derivative. This rules out the last cases.

The conditioning and complement operations are two ways to move a known reading into an unknown slot. The joint decision test makes the latent triple sign comparable before solving for it. In reverse, testing each single obligation instead of their mutual consistency leaves 298 cases even in the aligned perfect matching at unequal bases. The fixed design result does not determine the adaptive optimum. A next test is to optimize the collection of missing wedges after the damaged lists are disclosed, requiring a **common** damaged transcript for competing explanations.
