# Campaign XLI · Certificates and limits

[Register](campaign41.md) · [Response geometry](campaign41_geometry.md) · [Protocol](fortyone/protocol.md) · [Prior deductions](campaign40_proofs.md)

## Two coincident slots

**Result.** In the [sixteen-slot rational test](campaign38_proofs.md#the-sixteen-slot-test), under the same singleton and rank-two projection hypotheses as [XL](campaign40_proofs.md), neither paired nor full-support circuit observations can have a centre of multiplicity two. Together with XL this excludes **every observed centre** in these two cases. The unobserved case and the global 44–56 interval remain open.

Keep the full equation
$$
  \sum_{x,y}(-1)^{x\cdot y} P_x\otimes Q_y=I_7\otimes I_8,\qquad
  \sum_y Q_y=I_8,\qquad \sum_y (f_y-\mu)Q_y=0
$$
with rank at most one per matrix. The last equation holds in each coordinate. The distinct nonzero addresses of the four characters span at least three binary dimensions. Translate an observed slot to zero and absorb the character signs in $P$. The differences in the paired case then have the form $(b_1+r b_2,b_3+s b_4)$ up to rescaling, with $b_i$ the character bits. Neither ratio can be zero or $-1$. The latter would make one normalized target coordinate vanish. In the circuit case the differences are the four bits modulo a full-support line. A second zero bit pattern could only be 1111, making that line the all-ones line and the target zero. Thus in either case the centre has a single bit pattern. Its multiplicity is one at address rank four and two at rank three.

**What the full equation adds.** Delete the two central terms $Q_c,Q_d$. Write the residual sum $S=UV^t$ on 14 slots. Its rank is at least six. A generic rational linear combination of the moments yields $U D V^t=0$ with invertible diagonal $D$, so the two factor ranks sum to at most 14.

If $U$ had rank six, the two deleted left vectors would be independent modulo its column space since the full sum has rank eight. Linear functionals killing the other columns isolate each deleted left vector in turn. Complete them by right evaluations on their respective nonzero partners. This supplies two functionals on matrices, each supported at just one column address, each taking value one on $I_8$. In the full equation they give two character sums equal to $I_7$. This contradicts the [equal-magnitude column-pair obstruction](campaign28_extraction.md#column-pairs). The same proof applies to $V$. Both ranks therefore equal seven. The rank of $S$ can still be six or seven at this point. In particular there was no assumption that the two deleted matrices are independent or that their sum has rank two.

**Saturation.** Put $E=\operatorname{im}V^t$. Now $DE=\ker U$. Each diagonal $D^{-1}D_j$ from a moment preserves $E$. Polynomial interpolation of a generic linear combination splits $E$ by the projective lines of the shifted observations. On a block of $n$ slots with $k$ dimensions of $E$, its contribution to $S$ has rank at most $\min(k,n-k)$. Moreover each block moment vanishes separately by this splitting. Subtract the moment divided by any one of its nonzero scalar values from the sum on that block. This removes every occurrence of that value. If its largest multiplicity is $m$, the rank is also bounded by $n-m$. In particular two identical observations alone on a line contribute zero.

* For a paired projection the four bits satisfy one parity relation of weight three or four. Among the seven nonzero patterns there is exactly one on each coordinate axis. Indeed on fixing the opposite bit pair to zero, at least one of the two remaining bits occurs in the relation, leaving one nonzero choice. The two axes are distinct and no other pattern lies there. Each axis therefore has two identical observations. Removing them leaves ten slots, of total rank at most five.
* For a circuit use the [complete rational stratification](forty/circuits.py) from XL. Two distinct nonzero cube vectors project onto the same line precisely when their plane contains the kernel. A plane must meet full support. The generic complement, each single plane outside further incidences, and the full-support intersections of different planes suffice. Excluding the all-ones kernel gives 36 classes. Restrict each class to each of the five parity relations. Each pattern occurs twice. Discard all classes of a single pattern within the line partition and sum half the remaining sizes. The [exact enumeration](../artifacts/campaign41/centres.json) gives at most four for a weight-three relation and at most three for weight four.

Both bounds contradict six. As a second check, applying the stronger multiplicity bound directly to the [observed sample](../artifacts/campaign41/wires.json) gives rank caps 0, 2 and 3 on 6,752 paired and 3,552 circuit centres. The general argument does not extrapolate those sample counts.

## The spare state

The [old matching argument](campaign40_proofs.md) has 232 private groups in each orientation. Literal witnesses private to different groups on the same side cannot share a state. At 233 states at most one group per side can use two states. On each deficient connected component of the bipartite graph, each edge saves a single literal. Eliminating its deficiency requires saving **all** its edges. This consumes one extra host for each repeated endpoint on a side. Sixteen components need both sides to split. Two need only one side each, in opposite orientations. The only possible way to remove two deficiencies is to satisfy both of these last components. This bounds the number of exceptions below by 16, even before testing the table.

In the old solution host 156 had no incoming transitions and only the initial obligations 221 and 252 in opposite orientations. Use hosts 156 and 232 for these two literals separately in both initializers. Copy the old first-letter successor for each literal and order. The first letters are distinct, so the two requirements on each new row coexist. The [full closure](../artifacts/campaign41/fold.json) replays the two prefixes and closes all reached state–literal pairs under every subsequent letter, checking the answer intersections again. It attains 16, with 233 occupied hosts.

## Arithmetic storage

One ideal of the arithmetic DAG fixes its live values. The [solver](fortyone/cut.cpp) sums missing live values at the initial cut and after each operation or output. All required operands must have returned before the occupancy check. A new absence can be delayed until the first cut needing its slot. Delaying only reduces the charge, and each operation creates at most one new value. When a new absence is needed enumerate every eligible value. Permit every subset of voluntary returns that fits. Outputs can return all but the necessary excess at each step, since each output permanently decreases the live count.

The mandatory peak 17 forces $17-C$ absences to overlap. With one spare opening, at most one opening may expire before the first such overlap. The recursion enforces this necessary condition while the number opened is below $17-C$. It also uses two duration bounds. A current excess of $d$ forces at least $d(d-1)/2$ further charges because the net release is at most one. A reverse dynamic program minimizes the sum of future excesses ignoring which values are absent, dropping ideals with live count above capacity plus the total opening allowance. This gives lower bounds 65 and 34 including the initial cut. Retain the largest failed budget at each remaining-operation mask, absent set and opening count.

Refinement gives distinct colours to all 63 participating nodes. The [actual bijections](fortyone/compiler.py) check every operand pair and the output set in all 144 schedules. The output order matters for XL's on-demand returns. With voluntary returns the final output charge depends only on the number of remaining outputs, and these bijections suffice. A single exact search transfers to all schedules. Each physical instruction order undergoes arithmetic replay. The duration optima are 74 and 43 at minimal openings, 71 and 40 at one more. A duration is a count of occupied cuts outside the file. The result changes neither multiplication count nor the inherited live peak lower bound.


## A width bound without an ancestry assumption

Use the same 36 nonconstant, complement-deduplicated columns, square-free Boolean formulas of degree at most two with at most two product terms and no constant, and the same two-colour disclosure into graphs requiring at most 13 colours each as [XL](campaign40.md). Width means the union of **all variable indices** in singles and products. Statements here apply to these representatives. Column complementation can change the expanded linear part.

For a prescribed width $r$, counting by the union of the product variables gives
$$
 \binom{36}{r}\left(1+4\binom r2+24\binom r3+48\binom r4\right).
$$
Two products can share one variable or be disjoint. Both have three pairings on their respective unions, with all linear choices on the union independent. Outside the union every active variable must occur linearly.

The [eliminator](fortyone/index.cpp) fixes one of 198,766 product sets (including the empty set). On each edge of each of the 26 exhibited 14-cliques, all observations of that edge must be the same bit for it to disappear from one side. Each clique must lose at least one edge on **each** side. For an edge and requested bit, test 24 odd-cardinality parity sums of the observation vector. These are affine equations on the 36 linear coefficients. A constant fibre always passes, even when the samples are dependent.

Eliminate columns in reverse branch order. Store the residual and the coordinates in the selected pivot basis of each product and of the constant vector. A nonzero residual excludes that signed edge. A pivot of index $j$ is affected only by coefficients with indices at most $j$, since later columns were already processed when it was selected. At decision $j$ drop each signed edge with a permanent mismatch and stop the branch if a clique loses its last candidate. This is safe even if different cliques would require incompatible completions. A second bound counts the unassigned variables outside the product union.

* At width eight this reproduces the full earlier winner set, 15,438 of 16,012 necessary candidates. At nine it visits 4,694,455 nodes and leaves 81,300 candidates. Exact masks over all observations and graph colouring give [76,726 winners](../artifacts/campaign41/harmonics.json) in 15,728 ordered graph pairs. The [extension search](../artifacts/campaign41/extend.json) gets the identical sorted triples. Each winner admits exactly three ways to delete a singleton and reach a width-eight winner.
* Turning off the width bound visits 48,125,590 nodes and counts 21,364,736 necessary candidates. The [tail replay](../artifacts/campaign41/bands.json) at widths 6, 7, 23, 24 and 25 gives 116, 1,948, 678, 36 and 0 winners. There are no candidates below 6 or above 25. **Both extremal widths are sharp.** The intervening histogram alone cannot certify winners or hereditary structure.

## All subsets in the redundant family

Each of the 26 admissible extra monomials is zero on every measured endpoint. Hence adding a subset preserves the answer vector and changes the allowed query set only through the bitwise union of the input masks. Two subsets with the same union with the base code have identical decision problems, also when a common first query is compulsory. The [calculation](fortyone/jets.py) keeps a representative and multiplicity for each union and checks the multiplicities sum to $2^{26}$ for each base.

For the first code the free price is exactly
$$
 345+3\prod_{m\in\{96,160,288,544\}}(1-z_m),
$$
where $z_m$ indicates inclusion. Those four and only those four enable bit 5. For compulsory roots 0, 1, 2, 3, 4, 6 and 10 the corresponding coefficients of the product are $3,0,5,0,0,9,3$. All prices in the other three codes are constant as the redundant subset varies. This proves the fifth and higher vanishing for the **whole** tested family. It relies on the fixed endpoint weights and query rules.

## First shared movement budget

Use [XL's square](forty/clocks.py). Minimize the fifth largest absolute form divided by the largest, over $0\le x,y\le1$ with $x+y\le B$. The comparison price $p$ is the optimum over both entire coordinate axes. The signed pairwise order lines, zeros and the four walls partition the square into convex cells. On each cell the inequality for strict advantage is $f-pg<0$ with $f,g$ fixed signed linear-affine forms and $g>0$. Positivity of the maximum at vertices suffices by fixed order and sign. First minimize the ratio on the axes at partition endpoints.

A strict improvement in a cell requires an improving vertex. On that cell minimize the budget on the closed half-plane $f-pg\le0$. Every boundary optimum can be approached from the strict side if the cell has any improving point. A minimizing point can be chosen at an original vertex or at an edge crossing. A strictly improving original vertex cannot give the global minimum, since it has an open relative neighbourhood toward the origin and the origin is on both axes. If the minimizing face has zero margin throughout, one of its endpoints is incident to an improving edge, or the boundary crosses an edge there. Thus it suffices to walk each sorted list of line vertices and interpolate the first transition to a strictly improving endpoint in increasing budget order. Tied budgets cause no loss, since a strict gain at that same budget would already give a gain slightly closer to the origin.

The [integer calculation](fortyone/budget.cpp) evaluates signed margins on the edge using its interior order. Rational replay checks the tie, the winning endpoint and a strict point between them. The 70 zero thresholds mean every positive budget suffices. Of the 194 other squares, 106 have a positive infimum and 88 have no strict improvement. No strict minimum budget is attained. The archive's fourth entry counts improving line-pair intersections **with multiplicity**.

## A shared reader can miss a price boundary

The [scaled dual](../artifacts/campaign41/certificate.json) puts the fractional lower bound at $407/30$. The [chronological schedule](../artifacts/campaign41/readers.json) realizes 14 triples in 83 main probes. This is sharp for the three archived owner packs and the prior private follow-up convention.

To connect this to the joint prices, the [named construction](fortyone/joint.py) expands kept regional rules under the 18 children of box 125. It merges 20 equal singleton profiles inside the large child along a legal named chain. This is a restriction for finding witnesses. The attained sets are checked against **all** the previously enumerated child profiles. The same upper resolution from a new join completes four 95-tip trees. Each has 94 internal clades, satisfies the required and forbidden sets, and is rescored from its leaves. Process children in order of first encounter, breaking simultaneous arrivals by child index.

At price 15 on the second coordinate, the two extrema of the design difference are $-15$ and zero under each reading rule. The 83 primary masks and 95 listed private follow-ups are all unions of complete children. Changes strictly inside a child therefore leave all these answers unchanged. The two symmetric differences of internal clades have sizes 14 and 18, with **six in common**. A single additional membership probe chosen from that intersection separates each of these two specific pairs. This is a statement about replay of the archived queries on named trees. It does not give a new general decision tree or claim all 178 questions are asked in one execution.
