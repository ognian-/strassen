# LV · A storage bit before the temporal reward arrives

[Precommitted bit](fiftyfive/operations_plan.md#temporal-actions) · [Physical replay](fiftyfive/savedbit.py) · [All cohorts, earlier 32 and reserve eight](../artifacts/campaign55/savedbit.json) · [Prior prices](campaign54_trees.md#what-survives-a-change-in-reward)

**On 440 native starts a first read and a stored bit lose on every single reward against its better constant.** At one use of each of the four rewards they still lose 460 in aggregate. At three uses of each they gain 380. Six starts of cost 19 control the entire trade-off between the two middle rewards. The gains depend on when the adversary discloses a reward and which starts share it.

## Population and prices

Recheck T27–31 and T33–38 on the original tables, including the three compressed packs. All 1,320 native keys are distinct and the 440 seeds are disjoint between cohorts. Rebuild the historical A18 priorities and every proposed first action, verify the input topology, reprice the chosen action and compare all replayed rows against their archives. T35–38 also permit checking the named pledge, action and resulting topology against native steps. The first proposed topology agrees in 30, 30, 37 and 33 cases respectively out of 40. Selecting an action with the same gain does not imply the same tree. This study concerns payment for that one proposal. T32 has no matching prefix cohort. No compatible T39 or later cohort was available. All scores here are retrospective. Preserve the threshold for a genuinely new native table.

A start's action earns twice the reward. Its cost $c$ includes all joins and one action quote. On these starts a separate destination inspection returns $d=c-3$, and the second inspection returns one. This empirical calibration is tested before scoring. The prospective encoder reads $d$ for one unit and stores $[d\le15]$ for another, before learning the reward. For rewards 6, 9, 10 and 12, the low-cost group follows the buy word 0111, the high-cost group 0001. The frozen constant from earlier work is 0011. The stronger constant is the better choice of buying all or declining all in the specified population, separately for each reward.

The earlier first inspections used destination thresholds 11, 17, 17 and 96. Second inspection on provisional acceptance costs one more per such start. The pooled totals include all charges except where explicitly gross.

| Reward | Frozen constant | Better constant | Earlier one read | Earlier two | Full gross | Frozen bit gross | Bit after reading and storing once |
|---|---:|---:|---:|---:|---:|---:|---:|
| 6 | 0 | 0 | −455 | −464 | 0 | 0 | −880 |
| 9 | 0 | 272 | 109 | −252 | 579 | 579 | −301 |
| 10 | 1,152 | 1,152 | 831 | 470 | 1,271 | 1,265 | 385 |
| 12 | 2,912 | 2,912 | 2,472 | 2,032 | 2,912 | 2,912 | 2,032 |

The second read never changes the action. Its 9, 361, 361 and 440 charges are all sunk. A single historical-constant exception merits keeping. At nine the T30 reserve earns 17 by buying all eight, so the bit still earns one after its 16 charges. The historical constant there declines all. The better constant earns 17.

## A sharp price for late reuse

Write $L_r$ and $H_r$ for the sums of $2r-c$ on low and high groups. At the middle rewards the gross advantage against the better constant is

$$
g_r=L_r-\max(0,L_r+H_r)=\min(L_r,-H_r).
$$

At the outer rewards it is zero. For $n$ starts used $u$ times at nine and $v$ times at ten, reuse beats the better constant exactly when $u g_9+v g_{10}>2n$. Each use repeats the full cost of an accepted action in otherwise identical conditions. This is a pricing calculation for reuse of information. It makes no claim that the same mutable tree admits the same action repeatedly.

| Cohort | Full $g_9,g_{10}$ | Reserve $g_9,g_{10}$ | First profitable equal repetitions, full / reserve |
|---|---:|---:|---:|
| T27 | 14, 6 | 3, 1 | 5 / 5 |
| T28 | 51, 21 | 8, 4 | 2 / 2 |
| T29 | 30, 12 | 7, 3 | 2 / 2 |
| T30 | 21, 7 | 0, 0 | 3 / never |
| T31 | 32, 12 | 7, 3 | 2 / 2 |
| T33 | 29, 11 | 4, 2 | 3 / 3 |
| T34 | 28, 10 | 9, 4 | 3 / 2 |
| T35 | 32, 12 | 5, 5 | 2 / 2 |
| T36 | 34, 12 | 9, 5 | 2 / 2 |
| T37 | 12, 2 | 1, −1 | 6 / never |
| T38 | 24, 8 | 1, −1 | 3 / never |
| Pooled | 307, 113 | 65, 25 | 3 / 2 |

Pooled constants must use one instruction per reward across all cohorts, so the pooled advantage need not sum across rows. The earlier 352 alone gain 242 and 88 gross and first win at three equal repetitions. At sixteen repetitions the pooled bit beats the better constant by 5,840 and the frozen constant by 10,192. An adversary allowed to choose only outer rewards defeats the bit forever.

## Six borderline decisions

For any two groups, put the lower-mean group first. For each reward the optimizing buyer can choose none, first or both. With first-group size fixed, assigning it the cheapest starts can only improve all three options concurrently. Thus the sorted sweep covers the Pareto frontier even for arbitrary deterministic membership and permits splitting ties. [Independent tests](../test_composition55_savedbit.py) exhaust all 256 memberships of each reserve.

The pooled frontier of gross advantages over the better constant is exactly

$$
(g_9,g_{10})=(307-i,113+i),\qquad 0\le i\le6.
$$

Put all 343 costs up to 18 in the first group, then add $i$ of the six starts of cost 19. At zero the choice is precisely the registered bit. At six all cost-19 starts use the other decision. Intermediate points require a specified tie rule with access to identity. A meter seeing only the numeric quote can reach the two endpoints. The intermediate encoders are retrospective comparisons, with no free access to an address table assumed for deployment.

There are six disjoint triples of costs 17, 19, 21, since these prices have multiplicities 149, 6, 39. In each triple the middle-reward responses must be 11, 01 and 00 for perfect recovery. One bit forces at least one unit of combined loss per triple. Thus the smallest worst loss against full information over a single common reward is at least three. Splitting the ties equally attains three. With a distinct reward allowed per start after encoding, the smallest total worst loss rises to **six**. The same triples prove necessity. The registered partition loses at most one on each of the six 19s and nothing elsewhere. Even the better constant can gain six against the frozen bit under such a disclosure, by asking ten on the six borderline starts and twelve elsewhere.

This gives a reverse test for [measurement scheduling](campaign55_windows.md). The six losses are forced by three incompatible response words, with no dependence on timing precision. A second observation could split just the six disputed addresses if it were possible to identify them after the first bit alone. The following native test should keep the exact registered bit, charge an additional threshold inspection only where its address can be selected from the bit and disclosed reward, and check whether it ever recovers its fee. If the measured destination depth ceases to equal $c-3$, keep the original physical comparison and record the forecast error separately.
