# LVI · The least number of second destination inspections

[Commitments](fiftysix/reuse_plan.md) · [Native costs and all reward classes](../artifacts/campaign56/latereward.json) · [Price bounds](../artifacts/campaign56/rewardlower.json) · [Tests](../test_composition56_latereward.py)

**Six missed units require 97 second inspections for exact recovery.** Reading each answer once and retaining it at one additional unit first pays strictly at 33 uses at reward ten on the pooled population. This is optimal even if the first bit can be assigned arbitrarily. The comparison holds the second-question address to the stored bit and reward.

## Physical measurement before the reward

Reopen T27–31 and T33–38 on the original temporal tables and three pinned compressed packs. At dictionary address 41 test that the six-tip cut is legal and that its parent and the destination lie on the known sides of the split. Reconstruct the join quote by counting proper ancestors and subtracting the shared path. Compare the resulting price and both observed depths against the [LV proposal and its native verification](campaign55_savedbit.md). All 440 starts have the cut at depth two with the root as common ancestor, so the first-action price $c$ is exactly the observed destination depth minus one, denoted $d$, plus three. Gain remains two reward units per accepted proposal. Once a mutable tree changes, this calibration alone cannot guarantee legality.

T32 still has no compatible native prefix tables and the local corpus ends at T38. Thus the results remain retrospective on existing data. The prospective test on the first new compatible native cohort remains open, including a comparison of the predicted cost with the actual join count before using any observed calibration. No substitution of later already-edited trees was made.

Charge one first read and one stored bit per start, 880 in total. The frozen answer tests $d\le15$. In reward order 6,9,10,12 the low class of 343 takes actions 0111 and the high class of 97 takes 0001. When the reward is ten and the class is high, a second inspection asking $d\le16$ identifies the six prices of 19. All other decisions remain unchanged. A tie at cost 20 need not be purchased.

| Reward | Better constant | Frozen bit gross | Full gross | Frozen bit with conditional read, after second fees |
|---|---:|---:|---:|---:|
| 6 | 0 | 0 | 0 | 0 |
| 9 | 272 | 579 | 579 | 579 |
| 10 | 1,152 | 1,265 | 1,271 | 1,174 |
| 12 | 2,912 | 2,912 | 2,912 | 2,912 |

The common 880 first fees are still due. The [complete threshold sweep](fiftysix/latereward.py) compares acting blindly in each class with every additional destination threshold. On a single sale each second question has nonpositive net advantage, even on each of the smaller cohorts and reserves. The high class at ten loses 91 in the pooled comparison to leaving its first rule unchanged.

## Why even a freely chosen first bit cannot lower 97

For a fixed address the two middle rewards require one of four response words. An uninspected group must use one common word. At price 17 that word must be 11, at 19 it must be 01, and at 21 it must be 00. The [six disjoint triples](../artifacts/campaign56/latereward.json) contain all six occurrences of 19, with different physical starts at the other prices. With two uninspected groups each triple forces at least one combined error of cost at least one. This proves an unavoidable loss of six on one sweep containing both middle rewards. An adversary assigning rewards independently per start can likewise force six. The frozen grouping incurs exactly this loss in both contracts. The earlier possibility of three on a *single* common reward concerns the worst of two separate comparisons under a free tie split.

Suppose a second answer is bought on a nonempty class of $k$ starts. Unless both classes are inspected, the remaining $440-k$ start responses must use one word. The largest common exact class has size 343. Its word is 11, accepting through 18. The other possibilities 00, 01 and 10 serve respectively 91, 23 and zero perfectly. Thus the remaining loss is at least $(97-k)_+$ per sweep. With both classes inspected the lower bound is automatic. This proof even allows perfect replies identifying all service actions for the entire inspected class. The frozen first bit and one new threshold attain exact recovery at $k=97$.

More generally, on $u$ equal sweeps, a standing second answer at fee $p$ per queried start and perfect free reuse has optimal additional loss, measured against full service, of
$$
\min(6u,97p).
$$
Indeed when $u\ge p$, $pk+u(97-k)_+\ge97p$. When $u<p$ this lower bound is at least $97u$, above the no-read cost. It suffices to compare skipping the second purchase with storing the entire high class. The same proof holds when the adversary chooses a reward independently per start on each use. The [enumerator](fiftysix/rewardlower.py) also checks the actual curve with optimal arbitrary deletion of up to 97 members. For the individual guarantee, grouping, thresholds and contingent decisions are fixed before the adversary's choice. It may ask ten of every high start, so an exact contingent repair must budget all 97. Partial disclosures via a remembered identity, or a cache retargeted to particular individuals, would be more powerful models. A fresh comparison every time never saves its fee. At $p=2$, 32 uses recover only 192 of the 194 paid units, and 33 earn four.

## The held reserve goes in the other direction

In T37 and T38 the final eight starts each contain just one high price, exactly 19. At ten, buying everything is already best. The frozen bit loses one. The second comparison restores the action but costs one too, leaving the same deficit. Retaining the extra bit first wins against the frozen rule at three uses and can never beat the better constant here. Across the 88 reserved starts, two 19s and 20 high starts give a strict storage threshold of 21. Across the full population equally repeating the four rewards first repays the original 880 against the better constant at three sweeps. With an additional 194 and exact decisions, three sweeps still recover all fees, at a smaller surplus of 204 against 380.

This calculation reverses the question in [causal execution](campaign56_causalcode.md). A received word singles out where the next consultation belongs there. Here a bit names a class but leaves the six needed positions inside a much larger set. Selecting those six physical addresses for free would falsify the premises of the 97 bound. In the reverse direction, postponing the choice of consultation until one knows both a reward and the stored class still cannot defeat the cost of the class itself.
