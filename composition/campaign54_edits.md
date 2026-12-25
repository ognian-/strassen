# Campaign LIV · A value that survives the next edit

[Scope](campaign54_plan.md) · [Initial 32 histories](campaign54_centroid.md#jones-cuts-beyond-the-two-edit-chart) · [Chart corrections](campaign54_jones.md) · [Peak execution](campaign54_memory.md) · [Degree bounds](campaign54_lifts.md)

Use the supplied small near-solution with $o=u=0,c=j$. All current readings are public on the original line. Work on declared variations and algebraic identities with $k=0$. No factors or witness search. Every query is a physical nonnegative edit with the consistent auxiliary update, or reports the first illegal step. A query on a copy starts from the original setting. Continuing a word instead uses its actual current setting. Any repeated evaluation is payable.

## One first move realizes all the distinctions

[Prices and shortest vetoes](../artifacts/campaign54/refresh.json) · [Checker](fiftyfour/refresh.py)

Let $C_h$ be equivalence on $j$ for the current mask and all replies through $h$ signed unit edits of the 25 inputs. The sign version retains the full sign vector. **For every $h\ge0$, the partition $C_{h+1}$ equals the pullback of the $h$-step partition after increasing $u$ by one.** The conclusion holds on any set of nonnegative integer $j$ on this line.

Indeed a distinguishing word can first fail legality on the smaller $j$. For $j<j'$ that takes at least $j+1$ steps. Use $u+1$ followed by $j$ decrements of $c$ instead. This is legal on both starts. Reading 11 becomes zero versus strictly negative since it is $-c(c+2)$ there. If both words are legal at the first distinguishing answer, only 11 can vary. Its value at $u=0$ ignores $c$. If $u>0$, move the first increase of $u$ to the beginning. Earlier operations on other inputs are unaffected and all subsequent settings from that increase onward are unchanged. This gives a separator of the promised length starting with the fixed move. The reverse implication uses the same allowed words. Signed numerical vectors and energy already separate all the starts after this single move.

Suppose the $C_h$ label is retained and a caller asks for a full $h$-step service **again** after one edit. The least worst number of extra labels before that edit is the greatest number of $C_{h+1}$ classes inside one $C_h$ block. A prearranged decoder can then restrict to the chosen word and send the successor class. With a shrinking horizon the old label always suffices by prefixing. With the maintained horizon, waiting for the edit before asking for the extra label gives the same worst bill by the theorem. Individual edits can still be cheaper. For $h\ge1$ the first reply is already public from $C_h$. For $h=0$ include that immediate reply in the service.

| Current horizon | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Mask classes | 1 | 2 | 3 | 5 | 9 | 13 | 18 | 23 | 28 |
| Extra labels, masks | 2 | 2 | 3 | 5 | 5 | 6 | 6 | 6 | 5 |
| Sign classes | 1 | 2 | 4 | 12 | 24 | 28 | 30 | 32 | 32 |
| Extra labels, signs | 2 | 3 | 6 | 5 | 4 | 3 | 3 | 1 | 1 |

A fixed-width label with $s$ possibilities costs $\lceil\log_2 s\rceil$ bits. For example, continuing the two-edit mask service needs two further bits in the worst block. Sending the three-edit class directly costs three in total. The public dense table from the refined class to the actual successor color takes 250 cells and 410 bits at that cut. Each of the 50 edits has its own output width and a zero-width constant column is allowed. This excludes the response dictionaries. Charge six bits per transmitted signed address. The [full archive](../artifacts/campaign54/refresh.json) includes the conditional loads, the effect of knowing $c=0$ versus $c>0$, and one shortest separating word for each failed refresh. The computation repeats the two direct edit censuses and independently intersects all disclosed first actions using the [monotone endpoint argument](campaign54_centroid.md#jones-cuts-beyond-the-two-edit-chart).

The direct $c$ reread on this line takes five bits, plus five for a non-agreed input address. The derivative $\partial_uQ_{11}=-2j$ costs seven uncompressed sign-magnitude bits or a five-bit index, plus nine for an unspecified reading partial. A rewritten arithmetic gate $c(u+1)$ gives $j$ at two extra arithmetic operations in the whole program. Its generic address among 122 costs seven. Free reaccess eliminates the storage price. No derivative address needs to be transmitted if fixed by the protocol.

## Two experiments recover a seven-input box

[Probes and lifts](../artifacts/campaign54/ordinal.json) · [Symbolic substitutions](fiftyfour/ordinal.py)

Vary $c$ through $0,\ldots,31$ and each of $a,d,n,u,x,y$ within a single unit of its starting value, clipping at zero. The rectangular family has $3\cdot32\cdot2\cdot3\cdot2\cdot3\cdot3=10,368$ settings. Every initial fifth reading is positive. Other inputs retain the supplied values. With the exact 14 readings one can recover $n$ from 3, $a$ from 5, $u$ from 7 since $r=0$, $y$ from 8 and $x$ from 6, using the nonnegative branches. The 2,727 current classes consist of 2,592 pairs, 108 classes of size 32 and 27 classes of size 64.

* At $u=0$, reading 11 sees $d$ unless $a=1$. At $u=1$ it is $1-(x+c)^2$ regardless of $d$.
* Measure after increasing $u$ on a copy. Starting at zero this reveals $c$. Starting at one it reveals $d$, since $D$ at $u=2$ is $16-3a$ and $n+4dy$ is strictly increasing with $d$.
* Only if $a=1,u=0$ is a further measurement needed. Increase $a$ from the original setting on another copy. This makes the coefficient of $(n+4dy)^2$ equal to three.

No single signed unit query resolves any member of a size-64 class there. Unless $u$ changes it cannot read $c$ in a numerical output. A decrement of $c$ can disclose legality but leaves $d$ unknown. Changing $u$ legally leaves $d$ unknown. No class is already a singleton. Thus the exact adaptive census is 8,640 single visits and 1,728 double visits, totaling **12,096**, versus 20,736 with two fixed queries. The exhaustive test of the 50 possible queries finds exactly three successful fixed pairs. Each uses $u+1$, together with $a+1$, $a-1$ or $d-1$. Only the first pair is legal everywhere. The other two use the illegality reply.

### One coordinate at the sharp degree and price

At degree eight take
$$
          Z=u(u-1)^2+2c+d .
$$
This is nonnegative even over the full real orthant. Put $V=Z-2c-d$. Use $u^3=V+2u^2-u$ to reduce $(a+u^4-au^2)^2-1$ in powers of $u$. Its remainder has total degree four in $a,u,V$. For example, $u^4=2V+3u^2+u(V-2)$ and
$$
 u^8=10V^2+6V+u^2(V^2+20V+7)+u(4V^2-5V-6).
$$
Multiplying the reduced expression by $(n+4dy)^2$ keeps the signed readout degree at eight. All other readings already fit. This reaches the [one-coordinate degree floor](jones_degree.md#why-one-added-coordinate-gives-exactly-degree-eight). On this box $u=0,1$, so $Z=2c+d$ recovers both missing labels in exactly six unsigned bits. A size-64 current class forces this price even for a code unrelated to the lift. The original $u^2+\rho c$ family never distinguishes the two $d$ values at fixed $a=1,u=0,c$. On the original 32 records its consecutive $c$ edges still have squared prices $1+\rho^2$ with forced updates, or one when projecting for free.

**One-coordinate displacement is optimal.** Even on a single $32$ by $2$ class, distinct integer labels require some adjacent displacement at least two. The four edges of a unit square cannot inject into consecutive edges of an integer line. The displayed $Z$ gives worst input-plus-auxiliary length $\sqrt5$ for the $c,d$ edges, and all other single-coordinate edges inside the box have length one. Two paid auxiliary coordinates $u(u-1)^2+c$ and $u(u-1)^2+d$ lower the maximum to $\sqrt2$, optimal by integrality. The second value is charged even when unused by the evaluator. On a rule allowing only one coordinate to change at a time the corresponding forced nonconstant lifts cannot move.

**Maintaining the hidden rectangle.** Now allow up to $j$ additional edits of $c,d$ alone and require identification for future numerical replies. The union of reachable pairs has $\max(c-31,0)+\max(d-1,0)\le j$. Its size is $32(j+2)+j(j+3)/2$. The full set appears with the same current readings at $a=1,u=0$ holding the other inputs fixed. The same two probes distinguish it. Replace the coefficient 2 in $Z$ by $j+2$ at installation. The direct values fit 6, 7 and 8 bits at $j=0,1,2$ respectively, all sharp. The earlier unmodified code collides already at $(c,d)=(0,2),(1,0)$. Through $j=30$ the new code also has the smallest worst adjacent displacement $j+2$ among single integer coordinates.

For the last lower bound take the contained $32$ by $j+2$ rectangle and sort by any injective integer labels. At the first completed row or column, if no perpendicular line has completed, every perpendicular line is mixed. If one completes simultaneously, take the cut just before this step. Every perpendicular line is then mixed, including the one with the last point. There are at least $j+2$ mixed lines, hence as many distinct earlier endpoints of crossing edges. If every edge length in the labels is at most $b$, these endpoints must fit in the last $b$ integer positions before the cut. This proves the bound. The direct code first uses an extra bit over an unrestricted index at $j=11$. We make no claim of minimum encoding width for a single polynomial at that radius. The [$j$-table](../artifacts/campaign54/ordinal.json) keeps these gaps. For edits to all inputs the guarantee is recovery of the original setting and exact forward update from that setting. The two-coordinate padding argument only applies to edits in $c,d$.

## Every proper cut of twenty programs

[Exterior computation](fiftyfour/_boxes.py) · [Programs and cuts](fiftyfour/exteriors.py) · [Counted trees](fiftyfour/_chart.py) · [All cut records](../artifacts/campaign54/exteriors.json) · [Independent enumeration](../artifacts/campaign54/chartprices.json)

Split the seven active input names into two nonempty parts. There are 126 oriented proper regions. On each, every assignment to its axes can occur with every exterior assignment. At a full setting the reply table includes the initial observation, both orientations of every legal one-step input change and all ordered two-step requests, with first illegality. Future operations may use **all 25** nonparameter inputs. For a region, take the row of full-setting response colors across **all** assignments outside it. Equal rows are substitutive because continuation and exterior are both quantified. Unequal rows have a common exterior and a separating word. Thus these are the coarsest classes at this cut. The table for the next smaller horizon can be selected by prefixing an edit. A successor can leave the initial rectangle, so the public update includes that prefix. No closure of the finite rectangle under edits is assumed.

| Service | Whole settings, now | Through one edit | Through two |
| --- | ---: | ---: | ---: |
| Mask | 58 | 879 | 1329 |
| Signs | 145 | 960 | 1914 |
| Signed | 2727 | 10368 | 10368 |

The sorted active order is $a,c,d,n,u,x,y$ and mixed-radix shape is $(3,32,2,3,2,3,3)$. The final index runs fastest. The vectors in `common_cuts` run first by horizon and then by observation type. For example, the witness at `cu` on the shared graph has ordinal 0 versus 3348. Both have $u=0$ and agree on every crossing value there. The first decrement of $c$ is legal only on the latter. The catalog `profiles` gives region mask, size and for each service either a successful test through two edits or the first failed horizon, two full setting indices, and a shortest separating word. The refined tables use equality on full integer rows. We retain only columns that refine a partition, so every first distinction still has a witness. Unselected columns are tested before removal. For every candidate profile with a witness, the checker replays the assignments in the original polynomials. Raw local inputs are always sufficient, at $\lceil\log_2 \prod_{i\in S} n_i\rceil$ bits by indexing.

**Physical semantics.** Evaluate each program in its own gate coordinates on every assignment. Symbolic equality of every signed output after the forced substitution applies also to the edited settings. The seven input leaves carry one original unit each. Other input values are public constants on the initial population. Arithmetic gates with no varying input are paid once on the public side. Each remaining gate belongs at the least ancestor containing its full syntactic support among the seven. Thus a repeated operand has two ports and one value. A proper region exports a value once if needed outside or if it is an output. Auxiliary retention adds the otherwise unexported installed values inside it. In the derivative version export the $u$ partial of every boundary value too, charging the same sign-magnitude rule even for a zero. The literal forward computation costs an additional three operations per multiplication and one per addition or subtraction. For the shared graph that is 228 atop the original 120. Every variant exports numbered nodes, both ports, the 14 roots and the list of auxiliary roots. The original signed incidences and cancellations can also be inspected in the [LIII word inventory](../artifacts/campaign53/atlas.json).

The physical cost in this experiment is the worst **single proper region's** boundary payload on an actual assignment. It excludes scratch, parent join work space and the final reply. The [peak memory calculation](campaign54_memory.md) instead charges simultaneous lifetimes across the whole program. The width of a sufficient class index likewise presumes a shared decoder. These resources have separate columns. The printed input order is left-associated. The balanced order minimizes the larger child input mass at each split, breaking ties by the ordered child masks with the first leaf on the left. The gate-weighted control uses internal computed-gate counts, breaking ties by the smaller imbalance and then masks. The greedy elimination combines the pair with fewest distinct outgoing values. The last join has no external charge in this comparison.

| Program | Work | Printed | Balanced | Gate weighted | Greedy | Best physical | Best physical at six mask bits through two edits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shared | 120 | 89 | 58 | 71 | 65 | 58 | 58 |
| Seven-coordinate cubic | 143 | 105 | 72 | 72 | 71 | 65 | 72 |
| Six-coordinate cubic | 154 | 117 | 84 | 84 | 78 | 76 | 78 |
| Sixteen-coordinate quadratic | 136 | 91 | 60 | 60 | 76 | 59 | 60 |
| Fifteen-coordinate quadratic | 139 | 91 | 60 | 76 | 76 | 59 | 60 |
| $u^2+c$ | 141 | 88 | 69 | 69 | 70 | 61 | 61 |
| Single new $Z$ | 191 | 169 | 154 | 138 | 121 | 94 | 112 |
| Separate $c,d$ auxiliaries | 182 | 148 | 133 | 127 | 114 | 86 | 86 |

**Counting the trees.** Use unordered rooted full binary trees on the seven names. At each split give the least named leaf to the first child. For each price, minimize the largest required value over proper regions. Then use that **one cap** for both children and count all allowed subtrees by sums of products. Requiring every child to attain its own best price would drop valid ties. Following [the counting contract](campaign54_centroid.md#the-counting-contract), the code checks rank and inverse rank at both ends and the middle. An independent enumerator scores all 10,395 trees.

| Observation | Best now, number of trees | One edit | Two edits |
| --- | ---: | ---: | ---: |
| Mask | 4 bits, 45 | 6 bits, 1035 | 6 bits, 315 |
| Signs | 5 bits, 1065 | 6 bits, 540 | 7 bits, 735 |
| Signed | 7 bits, 789 | 7 bits, 465 | 7 bits, 465 |

Through two edits both quadratic programs have joint (mask bits, physical bits) optima $(6,60),(9,59)$ with 90 and 105 attaining trees. On the shared graph one can reach $(6,58)$ together. Requiring signed answers on that graph gives $(7,61),(8,58)$. The archive lists the corresponding steps and named trees for all twenty programs.

**Can the stored values themselves supply the service?** Require every region in the tree to retain a sufficient profile for signed replies through two edits. On the shared graph 2,790 trees pass with ordinary crossing values and 3,765 with their $u$ partials as well. The minimum passing physical payloads are 58 and 80 bits respectively. On the $\rho=1$ graph retaining the named auxiliary admits 9,450 trees. One residual obstruction is the region missing only $x$ with setting indices 9 and 63 and edit $d-1$. With the new $Z$ retained **all 10,395 trees pass**, at an optimum of 94 bits. Both separately named auxiliaries also pass on every tree, at 86. This explains why a six-bit sufficient statistic, a breadth limit on a decomposition and a real installation decision have different optima.

## Several different inputs at once

Return the named Hall test to the **32 initial histories**. In each round move up to $k$ distinct inputs other than the fixed parameter, by one unit in either direction. A fixed sequence of capacities is public. Read every mask or every sign vector, and stop on an illegal batch. The horizon measures the length at which the joint response to **all possible continuations** distinguishes all histories. A pair may have its own separating continuation. This is the memory required for future responses. One trajectory need not visit all the witnesses.

The old pair $j=1,2$ agrees after all fifty isolated edits. Exactly two two-input instructions separate their masks. They are $c-,u+$ giving 16 and 1040, and $u+,x-$ giving 4144 and 5168. This exhausts the 1,200 unordered instructions with two distinct labels. At arbitrary width one round has only four classes for either masks or signs. Indeed the only reading depending on $j$ is row 11. Without a positive $u$ it is constant in $j$, and at $u=1$ it is $1-(x+c)^2$ regardless of the other changes. Even $x=0,c=j-1$ reaches a zero only as far as $j=2$. Higher labels agree on legality and on the sign. Decrementing $c$, the instruction above, and $x-,c-,u+$ suffice to reach four.

| Maximum simultaneous inputs | Mask rounds | Sign rounds | Address bits per round | Mask address bill | Sign address bill |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 9 | 7 | 6 | 54 | 42 |
| 2 | 5 | 4 | 11 | 55 | 44 |
| 3 | 4 | 3 | 15 | 60 | 45 |
| 4 | 4 | 2 | 18 | 72 | 36 |
| 5 | 3 | 2 | 21 | 63 | 42 |
| 6 | 3 | 2 | 24 | 72 | 48 |
| 7 | 3 | 2 | 27 | 81 | 54 |

[All capacities to 25](../artifacts/campaign54/concurrent.json) · [Actual signed words](fiftyfour/concurrent.py). To charge an instruction use a fixed index among $1+\sum_{j=1}^k 2^j\binom{25}j$ possibilities including idle. The bit counts also suffice without idle. This tariff buys an arbitrary full horizon on the specified alphabet, even if a particular client would stop early. A fixed agreed instruction is free. Sender memory, instructions and replies have separate bills.

**Endpoint proof.** Project to $a,d,n,u,x,y,c$, the inputs to row 11. Other inputs have identical replies and legal domains on a fixed continuation when comparing origins, except for any earlier difference in legality. If two traces differ, take the first different round. A different domain already follows from successively decreasing $c$. On a common legal prefix, discard cancelling pairs of unit moves on each axis. A monotone realization of the resulting displacement stays nonnegative and may separate earlier. At any positive final $u$ the reading is $V-(x+cu)^2$ with $V$ independent of $j$. For masks this adds at most one isolated label among still legal inputs, given by a nonnegative integral root. For signs it cuts the ordered interval at one or two consecutive gaps. Record every such gap, taking exact integer square roots and testing both inequalities including equality. After $h$ rounds the first $h$ labels are separately visible by legality. Thus the mask class count is one plus the union of available singleton labels capped at 32. For signs it is one plus the number of available gaps.

A vector of absolute displacements $d$ needs exactly
$\max(\max_i d_i,\lceil\sum_i d_i/k\rceil)$ rounds. Write each coordinate's moves consecutively around a circle of this many dates, continuing where the previous one ended. This respects both bounds. Six rounds already supply witnesses for all labels and gaps at width two, so the 290,304 projected endpoints before the $c$ shift suffice from there on. The serial column uses the [longer serial check](../artifacts/campaign54_pilot/edits.json).

### Unequal capacities can pay for themselves

| Response | Rounds | Minimum address bill on the frontier | All optimal capacity multisets |
| --- | ---: | ---: | --- |
| Mask | 3 | 57 | 4,4,5 |
| Mask | 4 | **46** | 1,2,2,4 |
| Sign | 2 | 36 | 3,5 or 4,4 |
| Sign | 3 | **33** | 1,1,5 |

For widths $v_t$, an absolute displacement vector fits exactly when for each $s=1,\ldots,7$,
$$
\sum_{i=1}^s d_{(i)}\le \sum_t\min(v_t,s),
$$
with largest coordinates first. The left side counts required moves, and each date allows at most one of each kind. For sufficiency assign the first axis to the dates with most residual space, then continue. In any feasible schedule one can exchange a chosen date for an unchosen date of greater or equal capacity. If full, that date has some other axis absent on the displaced date, so swap these moves. Induction gives the construction.

For an exact frontier, the uniform plans already bound the prices and durations. Truncate capacities at seven by the projection. Enumerate 285 sorted schedules of up to nine rounds costing at most 63 bits. Their total capacity is at most 15. Across 1,960,200 projected endpoints, discard repeated displacements within a task and keep the minimal cumulative vectors for each root or gap, leaving 76 vectors. [Reconstruct the witnesses](fiftyfour/permits.py) and [compare all 32 transcripts](../test_composition54_concurrent.py). The [price archive](../artifacts/campaign54/permits.json) includes the smaller horizons. These comparisons assume the schedule is agreed before choosing which response is needed. A private choice of the schedule would itself need a code.

