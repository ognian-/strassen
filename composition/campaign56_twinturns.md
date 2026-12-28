# Exact dependence of turns at two centres

[One-centre law](campaign55_motioncycles.md) · [Ledger reverse test](campaign56_twinloans.md) · [Integer and rational calculations](fiftysix/twinturns.py) · [Conditional tests](../artifacts/campaign56/twinturns.json) · [Checks](../test_composition56_twinturns.py)

**Two directed imbalances multiply to give the entire covariance.** This holds both after fixing every other pairing and on the complete unconditioned population with given endpoints and directed edge counts. A zero in either directional table makes that covariance vanish even under the global one-cycle constraint. For both forecasts the first nonzero dependence can occur at length seven.

## Freeze the other centres

Collapse runs, recording the number $n_b$ of deleted loops at each vertex $b$. Insert the sentinel between last and first. Distinguish parallel arrows temporarily. Each physical walk has the same number of labellings. At distinct vertices $b,c$ keep the incoming-to-outgoing pairings free, fixing all others as in an actual complete walk. This partitions the arrows into paths from the two centres back to the two centres. Keep the sentinel inside its actual path. Let $d_b,d_c$ be the two degrees, $t$ the number of paths each way between centres. Then **exactly**
$$
 t(d_b-1)!(d_c-1)!
$$
of the $d_b!d_c!$ possible labelled pairings form one cycle. Indeed mark one edge to fix the origin of a tour. At the other vertex its last departure must be one of the $t$ crossing edges. Local exit lists then give one tour by the [last-exit argument](campaign55_motiontraffic.md#lists-trees-and-a-positive-remainder). Loops are allowed in this path graph.

There is also a direct rule for any mixed binomial moment. A cell at $b$ counts links from an incoming subset $I_b$ to an outgoing subset $J_b$, and similarly at $c$. For the moment of orders $r,s$ select $r$ such links at $b$ and $s$ at $c$ with distinct tails and heads. Any closed proper cycle is forbidden. Contract selected open chains. Count the completions on the new graph by the displayed formula with its **new** crossing count and degrees. With just one degree $d$ remaining, use $(d-1)!$. When all links were selected take the indicator of one spanning cycle. Sum and divide by the original count. No ordering factorial is needed since we chose subsets of links. This also applies to the purely combinatorial turn counts before restoring repeated loops.

## The first mixed moment

Write $P_b=|I_b||J_b|-|I_b\cap J_b|$ for the candidate links after excluding any one-path cycle. Let $l_b,u_b$ count crossing paths in $I_b,J_b$. Put $Q_b=l_bu_b$ and analogously at $c$. Let $H_{bc}$ count paths from $b$ to $c$ that belong to both $J_b$ and $I_c$. Use $H_{cb}$ in the reverse direction. Suppose $d_b,d_c>1$. The contracted turn counts $K_b,K_c$ have
$$
 \mathbb E K_b=\frac{P_b-Q_b/t}{d_b-1},
 \qquad
 \operatorname{Cov}(K_b,K_c)=-
 \frac{(H_{bc}-u_bl_c/t)(H_{cb}-u_cl_b/t)}
 {(d_b-1)(d_c-1)} .
$$
A degree-one centre has a forced matching and zero covariance.

For one choice at $b$, contraction reduces $t$ by one exactly when both paths cross. For two choices the naive sum of remaining crossing counts is $tP_bP_c-Q_bP_c-P_bQ_c$. If both selected links are between crossing paths and share the path $b\to c$, add one to undo a double subtraction. The analogous correction applies in reverse. If both paths are shared, the links form an excluded two-cycle and the running count is $t$. Thus the correction is
$$
 H_{bc} l_b u_c+H_{cb} l_c u_b-t H_{bc}H_{cb}.
$$
Divide by $t(d_b-1)(d_c-1)$ and subtract the product of means. Thus even a predictor using both correct marginal laws can fail under a product assumption. Unrestricted independent matching is a weaker control, with means $|I_b||J_b|/d_b$ before the cycle constraint.

## Remove the freeze

Let $m_{xy}$ count arrows in the collapsed tour including the sentinel. Let $M$ be the outgoing Laplacian with sentinel row and column removed, $A=M^{-1}$. Sentinel coordinate vectors are zero. At $b$ choose incoming source set $I$ and outgoing destination set $J$. At $c$ use $K,L$. Define
$$
 G_{bc}(J,K)=
 \sum_{u\in J,d\in K}\left(
 [u=c,d=b] m_{bc}
 -m_{bu}m_{dc}(e_b-e_u)^\top A(e_d-e_c)\right).
$$
The unfrozen covariance is exactly
$$
 -G_{bc}(J,K)G_{cb}(L,I)/((d_b-1)(d_c-1)).
$$
The first term matters when two turns can use the **same occurrence** of an arrow.

To prove this fix labelled turns $(a,b,u),(d,c,v)$. Contracting the first changes the tree matrix by $(e_a-e_b)(e_b-e_u)^\top$ and divides the factorial contribution to the tour count by $d_b-1$. Write the update as $x_1 y_1^\top$ and the other as $x_2 y_2^\top$, with $R_{ij}=y_i^\top A x_j$. If the turns share neither arrow, the joint determinant ratio is
$$
 (1+R_{11})(1+R_{22})-R_{12}R_{21},
$$
by moving the rank-two determinant to the two-dimensional index space. If the $b\to c$ arrow is shared, contract the three-arrow chain. The additional update is $x_1 y_2^\top$, adding $R_{21}$ to this ratio. Sharing the reverse arrow adds $R_{12}$. When both are shared a proper two-cycle is forbidden. In that case $x_1=-x_2$, $y_1=-y_2$ and the expression with both additions is one, so subtract one.

For fixed endpoints and uniformly selected occurrences, the two sharing probabilities are $p=[u=c,d=b]/m_{bc}$ and $q=[v=b,a=c]/m_{cb}$, omitting impossible cases. These two equalities of labels are independent. Subtract the product of the single-turn determinant ratios. The remainder is $-(R_{12}-p)(R_{21}-q)$. Multiplying by the occurrence counts and summing over the four endpoint sets separates the two directional factors. This proves the claimed formula without averaging a product of conditional means as though it were a conditional product. The frozen two-vertex expression uses the same calculation with particular path labels.

## Actual forecast cells

The old line and square predictors use the incoming distinct name and the current centre, using the public initial state on a sentinel arrival. Only observations after a repeat of the centre are scored. A nonloop departure to a real name contributes to that cell if its visit has a nonempty loop box. Given $d$ visits and $n$ loops their lengths are a uniform weak composition, independent across centres. For any $r$ selected visits the multiplier for all to have a loop is
$$
 \binom{n+d-1-r}{d-1}/\binom{n+d-1}{d-1}
$$
for $r\le n$, and zero otherwise. For the covariance multiply the two-direction answer by $n_b/(n_b+d_b-1)$ and $n_c/(n_c+d_c-1)$ with zero in an empty case. An outcome equal to the centre uses the excess loops beyond the first on the incoming visits of its forecast. Those can be attached directly to the incoming arrows, independently of either matching. Hence every such cross-centre covariance vanishes. Departures to the sentinel are excluded as observations but their paths remain in $H,G$.

## First deviations and return to the historical families

Enumerate all words on three names through length eight and four names through seven. Group by endpoints and directed pair counts. For the freeze also retain the excursion graph with each labelled end type. Conditional laws depend only on this graph. Pooling refinements that agree on it is exact. Cases with either centre having no loop or a single visit have identically zero covariance, so omit them from the enumerated comparison. All other cell pairs, including repeated outcomes, agree exactly with direct sums of products minus products of means, under both laws.

* The square witness $1121322$ at centres 1 and 2 uses cells (forecast 2, outcome 2) and (forecast 1, outcome 1). On eight records their covariance is $1/16$, both before and after the freeze.
* The line witness $2232433$ at centres 2 and 3 uses cells (1,3) and (2,2), again $1/16$ on eight records. With only names 1,2,3 the line forecast at 1 or 3 is constant. A pair of varying line forecasts then cannot occur.
* At least two visits and one loop at each centre are needed, consuming six letters. At six all four visits belong to the two centres, so only one direction can have variation in the connecting paths, via the sentinel. This proves sharpness even if more names are allowed.

Return to the old named data at splits 2 and 3 on families 10 and 11. Compare every distinct centre pair, reporting any nonzero covariance at the cell level with one direction of reporting per centre pair. Across every original, Euler and shuffled history, both laws show dependence on **36 of 36 pairs** for the square predictor and 21 of 36 for the line predictor. The magnitudes and number of responding cells do depend on the conditioning.

| Split and family | Predictor | Nonzero pairs of cells, all trails | Freeze on original | Freeze on Euler | Freeze on shuffle |
| --- | --- | ---: | ---: | ---: | ---: |
| 2,10 | square | 15,904 | 13,118 | 14,856 | 16,208 |
| 3,10 | square | 15,904 | 13,354 | 15,070 | 16,144 |
| 2,11 | line | 5,376 | 4,936 | 5,120 | 5,376 |
| 3,11 | line | 5,376 | 5,120 | 4,872 | 5,376 |

The all-trails column uses original counts. Euler preserves the entire unfrozen covariance table. In the square on split 3 family 10, cells (9,3) at centre 2 and (2,2) at centre 3 have covariance about $-6.965\cdot10^{-6}$ before fixing exterior pairings. On the observed exterior the value is $-12555/4392172736$. The archive gives, for each responding centre pair, the number of nonzero cell pairs, sum of absolute covariances, a maximizing pair and its signed covariance as exact rationals. A small covariance of counts need not control a joint nonlinear information tail. No claim is made for independent validation data.

The [reverse test](campaign56_twinloans.md) takes two cut centres in a labelled debt system. Its 48 legal pairings give six projected orders and exactly six representatives satisfying the stipulated occurrence matching. Every admitted interchange replays on the actual ledger. Freezing an additional intermediate reading distinguishes some of their physical states.

Run `python -B -m composition.campaign56 twinturns`.
