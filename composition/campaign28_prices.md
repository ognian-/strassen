# Campaign XXVIII · Orders that survive a change

[Register](campaign28.md) · [Frozen choices](twentyeight/protocol.md) · [XXVII prices](campaign27_prices.md)

## Moving the Jones insertion

Keep the [XXV alphabet and compact-order argument](campaign25_prices.md) and [XXVII two-law decision](campaign27_prices.md#simultaneous-jones-decisions-with-integer-counts). Each parity side starts with 128 cube records. Add the same nonnegative integer vector in order $R_0,R_1,R_2,R_4,R_8,R_{16},R_{32},R_{64},R_{128},E$. For the chosen insertion $R_{2^i}$ require zero copies of that singleton in this common vector. Under **each** of width and IX a common optimal order must exist before the insertion and cease to exist afterwards. Width and IX may use different orders.

**All seven alternatives to $R_{32}$ require at least 257 rows per side before insertion.** This is a finite lower bound. Their actual minima and shortest orbits remain open. No alternate example has been established here, so the 431 minimum proved for the original edit cannot yet be compared to seven other optima.

### Why these four prefixes suffice for exclusion

[Column permutation](twentyeight/representations.py) · [Blind candidates](twentyeight/ceiling.py) · [Joint inequalities](twentyeight/joint_orders.cpp) · [Price recurrence](twentyeight/compact.cpp)

Drop tests which cannot reject another record and place them after the universal rejecting test. The effective part uses toggles and at most one auxiliary before the extra record has failed. A stop missing any toggle has the same price on the two parity cubes. For a full prefix, sum the last toggle charge and the stop charge. Check all three auxiliary masks. The even minus odd price depends only on the last toggle. In toggle order the [differences](../artifacts/campaign28/equality.json) are

* width 136530, 136537, 136542, 135632, 136353, 136170, 136355, 136532
* IX 6641, 6641, 6641, 6415, 6640, 6641, 6640, 6641.

The common counts cancel. Since these gaps are positive, any blind optimum on the odd side is optimal on the even side as well. Thus the edited odd optimum must be full and strictly beat all blind stops. On the even side, take a blind optimum if one exists, otherwise a full optimum strictly beating every blind stop. The two chosen orders must strictly beat one another on their respective sides. Before insertion, a common width optimum need only satisfy weak comparisons on both sides.

Join these three width prefixes with the edited odd IX prefix. Use the same integer counts in every comparison. The earlier full-prefix scan considers 403,200 orders per side. Permute the edit column and the singleton hit labels together. The extra letter continues to fail at its original tests. The 765 pre-edit completion checks per letter are recorded, but the joint search does not assume the previous bound on the number of copies of $R_0$.

Compare against deletions, rotations, truncations and appendages. For each affine inequality $a\cdot x+d\le 0$ add one to the constant when strict. Add nonnegative multiples of the budget inequality to eliminate negative coefficients in additional valid rows. Intersect the coordinate bounds, minimize each comparison on the current box and tighten the endpoints. Bisect a widest live interval until infeasible or fixed. At each surviving integer point, minimize the even, odd and summed prices by the mask recurrence. Zero summed excess is equivalent to a common optimal order. This last test enforces pre-edit IX as well. The compact prices suffice for exclusion. Positive controls are always replayed on the fourteen original tests.

### Where the search stopped

The [initial domains](../artifacts/campaign28/domains.json), [paired screen](../artifacts/campaign28/coupled.json), [refinement](../artifacts/campaign28/refine.json) and [integral pass](../artifacts/campaign28/integral.json) retain the interrupted work, including one unresolved address even at 56. The follow-up adds the [IX list](../artifacts/campaign28/strong.json), closes [80](../artifacts/campaign28/last.json) and [100](../artifacts/campaign28/residual.json), then regenerates the blind pre-edit and IX lists at 128. Use the earlier [full width](../artifacts/campaign28/representations.json) and [blind even](../artifacts/campaign28/boundary.json) lists through 303.

| Inserted record | Width odd, even, common lists after local tests | IX odd | Joined boxes searched | Interrupted at 150,000 nodes |
|---|---|---:|---:|---:|
| 1 | 58, 190, 103 | 3,542 | 5,999 | 0 |
| 2 | 87, 274, 166 | 3,746 | 9,367 | 0 |
| 4 | 65, 253, 137 | 11,258 | 4,913 | 0 |
| 8 | 80, 249, 129 | 4,902 | 2,602 | 6 |
| 16 | 58, 226, 72 | 4,223 | 4,936 | 0 |
| 64 | 60, 230, 106 | 3,424 | 3,680 | 0 |
| 128 | 99, 332, 181 | 7,803 | 13,398 | 0 |

The [128 run](../artifacts/campaign28/finish.json) visits 14,157,247 nodes. Reconstruct the six interrupted tuples by their original four indices and [restart each from the full box](../artifacts/campaign28/closure.json). They take 1,761,734 nodes in total. The largest uses 404,207. All 879,918 integer leaf visits on the restarts pass edited IX, yet none passes both pre-edit tests. The count includes repeated visits across tuples. No unresolved tuple or survivor remains. This proves the claimed $128+128+1$ bound. It suggests putting a pre-edit IX competitor into propagation before expanding the next budget.

### What changes when the order is already installed?

[Full replay and rebuild prices](twentyeight/equality.py) · [Orbit comparison](../artifacts/campaign28/fibres.json)

Pin the box at each of the three known 431-row solutions and feed the four winning prefixes into the new joint checker. All three are recovered. Rebuild the literal records and verify every bill for both sides on both sides of the edit, including the optimizer of the sum. The two edited excesses remain 43,318 and 301. All three have the same cyclically aggregated singleton sum, but rotating the **whole** vector of eight counts gives three distinct orbits of size eight. The earlier twelve-case labels and reading prices replay.

Install a jointly optimal order before the edit. The effective prefix is unique, since the free suffix permutations already account for all ties. After learning parity choose between retaining this order and paying a flat fee to replace it. The even side loses zero in both laws. On the odd side the exact breakpoints are **92,852 for width and 301 for IX**. Below the threshold replace, above retain, and at equality both actions work. In width there are 720 pre-edit suffix permutations, in IX 5,040. The odd updated optima have 120 each. The 43,318 width excess of choosing a fresh common order is smaller than the 92,852 cost of keeping the old one.

## Lexicographic multiplicities

[Greedy rank flags](twentyeight/variations.py) · [Exact profiles and crossed ranks](../artifacts/campaign28/variations.json)

On the XXVII quotient include every cheaper row before admitting the next exponent. Rational elimination gives the maximum attainable cumulative rank at every threshold. Indeed any independent subset below that threshold extends to a basis, while no basis can contain more such rows than their rank. Taking successive differences proves the descending lexicographic optimum for one law. The first 303 selected rows in each case have multiplicities 4, 86, 168 and 45 at exponents 0, 4, 5 and 6.

| Law selecting the rows | 32 | 27 | 25 | 24 | 23 | 19 | 17 | 16 | 10 | 9 | 8 | 7 | Ranks under width, IX |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Width | 5 | 2 | 0 | 2 | 8 | 2 | 3 | 15 | 7 | 8 | 3 | 2 | 360, 157 |
| IX | 8 | 2 | 1 | 2 | 8 | 2 | 0 | 15 | 7 | 8 | 3 | 1 | 360, 360 |

The two individual profiles already disagree at the largest multiplicity. But **the complete IX profile is optimal for the simultaneous problem**. It lower-bounds any common basis and its selected rows have rank 360 under both laws. The claim is restricted to the common 8,002-row menu and inherited ordinary quotient. Reproduce the 7,418 cheaper rows, ranks 355 and 352, the earlier common selection, both integer completion checks and literal power controls.

## Two shears and a paid intermediate

[Transposed synthesis](twentyeight/compiler.py) · [Weighted trials](../artifacts/campaign28/compiler.json) · [Single-shear control](campaign27_prices.md#two-outputs-and-one-inverse)

Fix the input part of each of the 2,592 arithmetic winners and its products. In the transposed circuit require the six inverse forms as well as the final product covectors. For shears $S_x,S_y$ the intermediate matrix is $(S_yS_x)^{-T}$. Composing the transformed product rows with these forms gives the original product rows. We allow sharing between the required cuts, including use of the original units. The [test](../test_composition28.py) independently undoes each pair in reverse order. The 60 single shears still leave 132,480 trials over budget and 23,040 stalled on one target.

Group by distinct signed targets and allowance, with 80 classes, and by inverse forms up to sign, with 891 classes. Close under signed two-operand addition whenever the result is required. If a form outside the targets must be bought, its first operands lie in this closure. Try every such signed sum or difference, allowing doubling, and close again. No case needs to consider a second purchase to decide the old bill.

Of 9,331,200 ordered trials with multiplicity, **611,712** reach the original bill. Of these, 313,344 buy an intermediate outside the required set. Another 2,866,176 have room for the targets alone and stall. The remainder already exceed the bill by target count. There is no strict gain. This is a joint straight-line synthesis test. It allows identity pairs and redundant inverse outputs. It does not impose a physical barrier between the cuts or certify a new peak schedule for each tie.

## A schedule that works at two slot limits

[Original orders](../artifacts/campaign28/order.json) · [Joint search](twentyeight/joint.cpp) · [Orders and reloads](../artifacts/campaign28/horizon.json) · [Steering](../artifacts/campaign28/steering.json)

Inputs start live, uses protect the operands, dead values leave and outputs are consumed in the declared order. No recomputation. For minimum unbounded-storage peak $p$ and capacity $s$, at least $p-s$ live values must be missing at some instant and later reloaded. Reorder the straight-line graph and price each order by farthest next use. The previous sequences attain the bound at 17 slots, but 144 of peak 17 and 432 of peak 18 spend one too many reloads at 16. Search the remaining operations, nonresident live values and available eviction count together, then replay each solution with both capacities and verify its outputs.

All **576** are repaired. One order per graph now attains both bounds on the whole menu. The 864 peak-17 graphs take one and zero reloads at 16 and 17. The other 1,728 take two and one. The earlier twelve three-order controls remain in the archive.

For prediction keep the prescribed three orders per alternative across all 44,424 alternatives. The recovered joint fit weights the 16-slot price 17 times and the 17-slot price once, selecting one order for both. Treat this weighting as a sensitivity experiment. On the 3,456 held fixed menus the new fit misses 320 at 16 slots against 302 with the earlier weights, and 590 against 572 under the joint objective. For both fits the new row and column fixed splits miss 12 and 8 respectively. The old 17-slot control missed 548. Improved schedule existence does not imply improved selection.

## Shared returns and undo

[Interleavings](twentyeight/boxes.py) · [Workspace traces](../artifacts/campaign28/boxes.json) · [Version replay](twentyeight/comparisons.py) · [Memo tables](../artifacts/campaign28/comparisons.json)

Replay the 17,824,528-tour control and all 84 interleavings with signed wrapped offsets. The rolling arena holds nine single blocks and eight adjacent pair blocks, counting materialized nonzero coefficients. A held output aliases its 16 coefficients while they are still in the window. Charge 16 more when they leave. Count the preceding return through the next commitment. If completed outputs awaiting their turn are also charged, the shared peak is **1,600 on 14 schedules, 1,616 on 42 and 1,632–1,728 on 28**. Reserving detached storage for every live output can reach 1,856. This is an ownership calculation on the saved orders.

Edit a 48-row population in two batches of three, with the second replacing zero to three of the first batch. Undo separately, replay jointly and perform a cancelling batch. Use the full nonzero induced price map as the version key. Save complete versions including the current one. On a miss use the preceding live planner. On a hit the restoration costs zero. Enumerate which noncurrent version to evict, optimizing the two work counts separately. Check every cutoff, cold solve, dense optimum and returned tie state. The earlier exact-return savings of 198,400 states and 1,540,224 outgoing choices replay.

| Overlap | One version | Two versions | Three versions |
|---:|---:|---:|---:|
| 0 | 347,144 / 2,697,472 | 197,384 / 1,535,360 | 148,232 / 1,152,384 |
| 1 | 354,568 / 2,747,520 | 200,456 / 1,556,352 | 151,304 / 1,173,376 |
| 2 | 349,448 / 2,708,608 | 197,896 / 1,536,896 | 148,744 / 1,153,920 |
| 3 | 346,888 / 2,683,264 | 192,520 / 1,491,456 | 147,464 / 1,141,248 |

Each entry sums state and outgoing counts over four sizes and both laws. One overlapping replacement costs more than three at every capacity.

## Hidden endings and traversal windows

[Calendar fit](twentyeight/execution.py) · [All endings](../artifacts/campaign28/execution.json) · [Frozen starts](../artifacts/campaign28/windows.json) · [Switch prices](../artifacts/campaign28/primes.json)

On the old training streams keep the nondominated vector of seven aggregate costs at each last observation. Minimize maximum additive regret against a length-aware training calendar at the same prices, then total bill and schedule. Protecting all possible final steps requires probes at 17 through 23 in zero-based indexing. Evaluate 24 new unequal-dwell streams at all seven endings, plus one preassigned hidden ending per stream. Charge training again when a probe follows a gap at the specified rebuild price.

With no missed-block penalty and free rebuilds, the learned unprotected calendar has worst training regret 1,026. On the 24 preassigned endings it costs **5,383 more** than the old mean calendar and misses 18 complete blocks against 17. With the missed-block penalty at one and free rebuilds the difference rises to 44,241. Both disadvantage signs hold at every fixed length. At rebuild multiples one and four the two rules choose the same schedules. The minimax training criterion has no demonstrated fresh advantage.

For polynomial traversal retain the old 115,425 choices of first order, second order and prefix. Fit on six windows per degree and also omit each whole window in turn. Charge one division-equivalent for an actual change. Score the largest deficit anywhere over the interval from three quarters of the budget to the full budget, then signed area, retaining unfinished work. Compare a fitted fixed change with deciding from the number of completed hits. The threshold enumeration considers 980,685 and 1,051,125 policies at degrees four and five.

| Degree | Fixed deficits at starts 1552, 1584 | Conditional deficits | Did the conditional policy switch? |
|---|---|---|---|
| 4 | 3, 3 | 3, 3 | Both |
| 5 | 4, 2 | 0, 1 | Neither |

At degree five start with order zero and change to order two after 29 candidates only if there has been at most one hit. The held prefixes gave six and three hits. **Keeping the initial order explains the entire fresh result.** The [follow-up replay](../artifacts/campaign28/stay.json) holds the starting order fixed. Order zero reproduces both held traces exactly. Only training start 1328 invokes the switch, reducing its deficit from four to one. At degree four staying on order 13 would give 23 and 19 on the two fresh windows. Both switch policies improve these to three. At degree four the omitted-window deficits include 31, so two small held deficits cannot support a uniform claim.
