# Campaign XXVII · Shared counts, literal sizes and protected returns

[Register](campaign27.md) · [Choices made before evaluation](twentyseven/protocol.md) · [XXVI](campaign26_prices.md)

## Simultaneous Jones decisions with integer counts

[Prefix addresses](../artifacts/campaign27/representations.json) · [Joint constraints](twentyseven/coupled.inc) · [Branching](twentyseven/branch.inc) · [Interval search](twentyseven/boxes_count.inc) · [Budget consequences](twentyseven/tight.inc)

**The minimum is 431 rows per parity side.** Keep the [XXV alphabet](campaign25_prices.md#a-shorter-simultaneous-jones-separation) and the [XXVI proof restricting the number of copies of $R_0$](campaign26_prices.md). There are 128 fixed rows on each side. Under each of the width and IX bills the two sides have to admit a common optimal order before adding one $R_{32}$, then cease to do so. Recompute the 765 completion masks and the fourteen-test optima at 532, 461 and 431. At 431 the vector in order $R_0,R_1,R_2,R_4,R_8,R_{16},R_{32},R_{64},R_{128},E$ is
$$
 (3,92,24,0,36,16,0,94,34,4).
$$
The edited excesses remain 43,318 and 301. These counts give an upper bound.

For a shorter example $z=n_0$ would have to be 3, 4 or 5. Fix it and write $x$ for the eight remaining variable counts. In each law some side must have a full optimal prefix strictly cheaper than every parity-independent stop. Otherwise a cheapest blind stop would work for both. Enumerate the 403,200 possible full prefixes per side, with at most one auxiliary. For each retain the XXVI necessary comparisons below an explicit ceiling on $\sum x_i$. Pair all surviving width and IX prefixes, allowing different designated sides but requiring the **same integer vector**. Each comparison has the form
$$
 d_{\rm side}+d_{32}+\sum_i d_i x_i\le 0.
$$
Add one to the constant for a strict comparison. Dividing by a positive coefficient gcd permits rounding the right side down. In the first pass we use rescaled simplex proposals to find nonnegative multipliers. Only exact integer combinations certify a lower bound. Splitting one count into two integer intervals takes the lesser of the two lower bounds. A stopped branch retains only its already certified bound.

### A second exact test on the remaining pairs

At a node bound each upper endpoint by the common budget minus the other lower endpoints. Minimize each comparison on the current box by taking the endpoint specified by the coefficient sign. A positive minimum rejects. If the minimum is $-s$, a coordinate with coefficient $a\ne0$ can move at most $\lfloor s/|a|\rfloor$ from that minimizing endpoint. Iterate to stability and bisect a widest remaining interval. At a surviving point compute the optimum competitor by the full 1,024-mask prefix recurrence under each price law. A strict loss, or a tie against a blind competitor, supplies another valid constraint. Add it and restart. A surviving point would still need the pre-edit and full-order checks.

| Strict residual ceiling | Width orders for $z=3,4,5$ | IX orders | Pairs needing further work |
|---:|---|---|---|
| 111 | 40, 40, 40 | 1,388, 184, 0 | 4, 1, 0 |
| 169 | 102, 102, 102 | 11,471, 6,435, 116 | 14, 1, 0 |

At 111 the [joint bounds](../artifacts/campaign27/coupled.json) leave five addresses. Their [interval trees](../artifacts/campaign27/refine.json) take 1, 1, 1, 12 and 1 nodes, with one added comparison. At 169, an exploratory [direct interval pass](../artifacts/campaign27/integral.json) stops at 20,000 nodes per pair. [Removing the limit](../artifacts/campaign27/residual.json) closes all fifteen, the largest taking 497,372 nodes. Thus $128+3+169=300$ is already necessary.

### Closing the interval

The following larger runs were added after the initial screen. If a comparison contains a coefficient $-a<0$, add $a$ times the budget inequality $\sum x_i\le B$ to it. This preserves validity and cancels that coefficient, often tightening other endpoints. At a strict ceiling of 220 the [stronger propagation](../artifacts/campaign27/strong.json) leaves eight capped addresses. [Removing the cap](../artifacts/campaign27/last.json) rejects all eight, raising the lower bound to 351.

Now to exclude **every** smaller count than 431, set $B=302-z$. Regenerate [all prefix addresses](../artifacts/campaign27/ceiling.json) below the corresponding strict ceilings. First propagate the interval constraints of each prefix separately. For any width and IX pair, intersect their individual boxes. Empty intersections and lower endpoints whose sum exceeds $B$ require no joint search. [Test the others](../artifacts/campaign27/domains.json) with both sets of constraints, recording every unfinished address at 12,000 nodes.

| $z$ | Width | IX | Pairs before intersection | Joint tests | Unfinished |
|---:|---:|---:|---:|---:|---:|
| 3 | 182 | 48,609 | 8,846,838 | 1,955,750 | 70 |
| 4 | 180 | 40,858 | 7,354,440 | 1,497,721 | 25 |
| 5 | 180 | 23,877 | 4,297,860 | 692,061 | 4 |

For all 99 unfinished addresses [restart from the full box](twentyseven/finish.py), also adding budget consequences to every new competitor. The [last trees](../artifacts/campaign27/finish.json) have 5,064,525 nodes in total and 67 new competitors. The largest uses 837,095 nodes, below the new limit of 1,500,000. **All fail.** This is a necessary-condition proof. It already rules out the simultaneous edited losses at these counts under the inherited restriction on $z$. The exact pre-edit replay is required for the upper witness.

### All minimizers and what a current sees

As a positive control, increase $B$ by one and [include the boundary](../artifacts/campaign27/boundary.json). The same pre-edit bounds on $z$ hold through 303 additions. Of 20,859,368 prefix pairs, 95 survive the 12,000-node screen. Restarting them without a cap leaves exactly one pair, both on the odd side with $z=3$. After each feasible point partition the remaining box by the first differing count and its direction. This [exhaustion and full-order replay](../artifacts/campaign27/equality.json) leaves **exactly three** count vectors. Starting from the displayed one, the triples $(n_1,n_8,n_{128})$ are $(92,36,34),(93,35,34),(94,35,33)$ with all other counts fixed. All pass. The three vectors have identical excesses and identical optimal prefixes through test 10. This counts multiplicities, without distinguishing permutations of records.

The [chiral observations](campaign27_history.md#chiral-averages-and-order-selection) give a further test of the search model. Conceal which vector, parity and insertion status is in use, giving twelve possibilities. Each order stops effectively at test 10, since that test rejects every record. Every permutation of the unused suffix is therefore free. The exact tie counts equal those suffix factorials. Under both price laws one prefix works on nine possibilities, while the three edited odd cases require another. Thus **27** cross pairs matter to the decision and **66** to complete identification. For each task take the union of separated pairs for the selected readings, minimizing total worst attachments per record by [subset recurrence](twentyseven/fibres.py). Each column counts successful single readings out of 240.

| Required answer | Ordinary | Cyclic | Six lifts | Both sums | Least charge |
|---|---:|---:|---:|---:|---:|
| An optimum under each law | 12 | 12 | 38 | 108 | 9 |
| Count vector | 28 | 0 | 101 | 0 | 8 |
| Phase and insertion | 4 | 4 | 34 | 104 | 9 |
| All twelve possibilities | 2 | 0 | 19 | 0 | 9 |

The [readings](../artifacts/campaign27/fibres.json) explain the zeros. All differences between the three count vectors move singleton rows around the same cyclic orbit. **Even the entire cyclic menu loses the count vector.** Ordinary reading 320 costs eight and reports $-68,-69,-70$ respectively, constant across parity and insertion. Reading 44 costs nine and returns $423,424,424,425$ in pre-even, pre-odd, post-even and post-odd order for every vector. Only 425 requires the other decision. Reading 924 also costs nine and is injective on all twelve cases. Indices are zero-based in the interleaved archive. This is a measurement on fixed records. The separate tests of basing and stabilization still apply.

## The largest coordinate after basis exchange

[Rows, integer sizes and rank certificates](../artifacts/campaign27/variations.json) · [Construction](twentyseven/variations.py) · [Literal checks](twentysix/power.cpp)

Allow arbitrary exchanges among the ordinary and special rows, keeping the previous 7,265 directions fixed. Reconstruct the 1,592 ordinary pivots under both laws. Add to the XXVI menu the earlier short choices and compatible perturbations by $2^3,2^7$ in place of $2^{16}$ through exponent ten. This gives 8,002 special candidates, including the previous common basis.

Even if every ordinary direction is free, the projection of a successful selection to its quotient must have rank 360 in each law. After eliminating **all** the ordinary directions, exact rational reduction of the 7,418 choices below exponent 32 gives ranks **355 and 352**. Hence at least eight top rows are required. The archived common selection attains eight and both increments of 360. Its 303 literal rows have counts 4, 86, 168 and 45 at exponents 0, 4, 5 and 6. The remaining 57 use symbolic completions. This proves the bottleneck in this menu even if ordinary pivots may be exchanged.

For the smaller completion let $R=(a+\sqrt{a^2-1})^{16a}$, $U=(R+R^{-1})/2$, $E=a+U^2(U^2-a)$. The largest coordinate is $c=2(E^2-a^2)/U$. Indeed $U>2^{8a}$ at the starts here, $a\ge100$, and
$$
 \frac{c}{2U^7}=(1-a/U^2+a/U^4)^2-a^2/U^8\in(1-2^{-256},1).
$$
Bound the radical by consecutive dyadics using integer square root. Round both endpoints outward at every product, with up to 512 retained significant bits. The two bounds on $c$ have the same bit length at every tested exponent. The largest ordinary input takes 5,129 bits. The optimal maximum over the combined basis takes exactly

`162277198084303799160380033432770712332933162078491454355570` bits.

This is a size certificate. We expanded the coordinates literally for exponents 4–6 at both $16a$ and $32a$, verifying the norm and divisibilities. Doubling increases $U$ and $c$ and cannot lower the maximum. No claim concerns unrestricted frames.

## Two outputs and one inverse

[Shears](twentyseven/compiler.py) · [Bills](../artifacts/campaign27/compiler.json) · [Closure and schedule replay](twentyseven/order.py) · [Witnesses](../artifacts/campaign27/order.json)

Retain the 41,472 assignments and the separate 570 and 575 controls. On all 2,592 arithmetic winners check the old signed program and its exact optimum order. The counts at (products, additions, peak) are 864 at (17,31,17), 1,440 at (17,31,18) and 288 at (18,28,18).

Fix the inputs and products. On each ordered pair of output coordinates apply either signed unit shear and charge one inverse addition at the end. In the transposed output circuit every distinct required nontrivial form up to sign costs at least one operation. Transposition back adds the number of products minus six. With the frozen input bill and the inverse this puts **132,480** of 155,520 shears strictly above the old bill. All competitive rows have coefficients of absolute value at most one. For equality every nontrivial operation must create a required form. Start with the units and repeatedly adjoin any required signed sum or difference of available forms. On all **23,040** remaining trials exactly one target is unreachable. The explicit compiler verifies the transformed programs, including the inverse. No shear can join the arithmetic winners, so the exact peak at the winning bills is unchanged. This test fixes the cut and charges its inverse separately.

## Choosing an order with a live cap

[Costs and mistakes](../artifacts/campaign27/steering.json) · [Evictions](twentyseven/steering.py) · [Protected traces](../artifacts/campaign27/horizon.json)

Charge 32 per product, one per addition and one per eviction with its eventual reload. Use 17 slots, no recomputation, all used inputs present initially and output reads in the declared order. For each of 44,424 alternatives, including the attached hosts, retain the original and both depth-first orders. Drop dead values. At each load protect the required operands. A result can be spilled immediately. Among eligible values evict the one whose next use is latest. This minimizes reloads for a fixed order by exchanging the first different eviction with this one until the earlier of the two next uses. The same exchange works when both are next required together. Check that zero spills agrees with the old peak test.

For the 3,456 held fixed-block decisions, the old predictor missed 212 arithmetic optima. Pricing spills gives it **896 misses**. Refitting on the same training masks reduces that to **548**, regret 628. Choosing by peak first misses 2,352. On the fixed row menus the old and refitted counts go from 58 to 4 on the earlier hosts and 40 to 12 on 126 new menus. New column misses stay zero. On both global held masks the two fitted selectors miss and peak succeeds. Keep the full menu available.

An additional cross-check uses the hidden horizon of 18–24 batches below. Reserve one slot for the preceding return throughout each subsequent batch. For each winning assignment and each of the three orders the price in spills is $s_{17}+(h-1)s_{16}$. Minimize maximum regret against the best fixed choice at each length in the same mask and product stratum. In all twelve strata even the lexicographically first single-batch minimizer still has zero regret. The archive retains the cap-16 traces. Other operation orders may improve the price.

## Interleaving and undo

[Interleaved returns](twentyseven/boxes.py) · [Signed results](../artifacts/campaign27/boxes.json) · [Overlap script](twentyseven/comparisons.py) · [Counts and optima](../artifacts/campaign27/comparisons.json)

Across seven programs, two return orders and two child orders, alternate earliest missing ancestors among the next 2, 4 or 16 outputs. Each of the 84 schedules does 12–54 operations needed only by later outputs before a current return. Keep the previous signed vector intact until the next return in a separate output register. The measured workspace peak stays 1,600 **excluding this register**. Replay all nine offsets and check every wrapped sign against direct sums, retaining the 28 earlier orders and 17,824,528 tours.

Seed 27023 gives eight batch and law combinations. Among 48 rows replace 0–2 by 48–50, then replace 49, 3 and 4 by 51–53. Undo each step, then combine the steps and undo them. End with a cancelling batch. In all 64 states compare the packed incremental update with a cold recurrence for bill, order, ties and outgoing work. Check all three cutoffs and compare new versions with the dense solver. Keep the earlier 64 controls. Cache the complete normalized nonzero table as an immutable key, adding the constant charge separately. On 40 exact returns, restoring the corresponding memo avoids 198,400 states and 1,540,224 outgoing choices relative to the incremental update. Cold counts on those returns are 259,880 and 2,003,840. The saving excludes storing and looking up the versions.

## Protecting an unknown last batch

[Fit and physical replay](twentyseven/execution.py) · [All horizons](../artifacts/campaign27/execution.json)

Retain the XXVI saving of 4,144 with three missed segments. Fit only to XXVI streams, weighting lengths 18 through 24 equally. In the calendar recurrence a probe at $i$ controls work until the next probe or the unknown end. Sum that arc's cost over the realized prefixes containing $i$. Charge a missed segment by all its fixed work from a switch to the next switch or end if there is no probe inside. Charge a rebuild after a gap by the stream training bill, replaying the fit. Protecting every possible last return forces probes at positions 17 through 23, indexed from zero.

Use seeds 27001–27024 with realized length $18+(5j\bmod7)$ at zero-based index $j$. Entries below show physical bill and missed segments, before adding the training objective's loss and rebuild penalties.

| Loss and rebuild multipliers | Free calendar | Protected calendar | Misses over all 168 lengths, free / protected |
|---|---:|---:|---:|
| 0, 0 | 935,015 / 17 | 950,403 / 12 | 129 / 84 |
| 1, 0 | 948,421 / 1 | 957,944 / 0 | 3 / 0 |
| 1, 1 | 993,373 / 0 | 1,001,407 / 0 | 9 / 0 |
| 1, 4 | 993,373 / 0 | 1,001,407 / 0 | 9 / 0 |

The unit-loss free calendar misses work worth 512. The calendars charging both penalties probe consecutively through 19 or through 23. Their agreement on realized misses hides nine failures under alternative endings. These are held-stream results.

## One change of traversal

[Fresh candidates](../artifacts/campaign27/windows.json) · [Training sweep](twentyseven/primes.cpp) · [Completion traces](../artifacts/campaign27/primes.json)

The eight previous losses replay as 3, 4, 2, 4, 3, 1, 3 and 1. Train separately at degrees four and five on four XXV–XXVI windows each. Choose a first and a second traversal from fifteen and a switch after 0–512 completed candidates. Skip already visited integers in the suffix. Charge the divisions spent on a partial candidate and give credit only for completed hits. Budgets are 9,000,000 and 200,000,000. Compare throughout the last quarter against the best of the fifteen original traversals at that time. The oracle's $i$th hit time is the least such time across them. Worst deficit occurs just before a policy hit or at the end. For the signed area integrate the difference of the two step functions. Break remaining ties by the menu indices.

Both fits have unique winners among 115,425 choices. Degree four uses spectral order 2 then union order 1 after 425 candidates. Degree five uses spectral order 1 then frozen order 2 after 133. Order 1 reverses constants within each base and order 2 scans bases within each constant. The winning fresh switches have zero repeated candidates.

| Degree | Training worst, fixed → switch | 1424 | 1456 |
|---|---:|---:|---:|
| 4 | 3 → 1 | 2 → 3 | 2 → 1 |
| 5 | 3 → 2 | 3 → 2 | 2 → 3 |

The improvement on training does not persist uniformly. At each degree the two fresh worst deficits sum to the same value as for the fixed traversal.
