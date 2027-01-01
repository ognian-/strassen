# Does one more omission restore a seven-bit policy?

[Prediction](campaign65_rightsets_predictions.md) · [Conflict construction](campaign64_rightsets.md) · [Physical closure](sixtyfive/rightsets_exits.py) · [All eighteen populations](../artifacts/campaign65/rightsets_exits.json)

**No.** Each of the eighteen two-exit instances requires at least **two additional omissions** above its unconstrained optimum before a 128-name policy is possible. This is a lower bound. Keep the 14,027 commissioned assignments and the separate [14,035 reference](campaign63_rightsets.md). On the 4,129-state graph delete only the outgoing tables on a selected pair of ranks from 3407, 3621, 3753 and 3565. Both names and every incoming request remain. The two private tables are still outside the shared alphabet. The result concerns all six pairs on each of the three commissions and the original 81 prescriptions.

| Commission | Unrestricted optima replayed | Next conflict survivors | Next equality-consistent lists | Complete at 128 |
|---|---:|---:|---:|---:|
| First | 57 | 26,617 | 1,602 | 0 |
| Second | 37 | 4,329 | 952 | 0 |
| Third | 124 | 31,304 | 3,339 | 0 |

## Completeness of the next search

Begin with the released singleton conflicts and conflict cores from LXIV. These are valid obstructions even if they no longer describe every conflict at the next size. Enumerate hitting sets of the old minimum omission size plus one. Branch on the first omitted member of a small unhit conflict in fixed order, forbidding earlier members in later branches. Pairwise disjoint remaining conflicts give a lower bound. When all are hit, append all possible further omissions to reach the required size. This includes lists outside **every** old optimum, which a search just deleting one further offer from each winner could miss.

Test every complementary list by naming all paid vertices, forcing its prescribed names, and closing all equalities on common live letters. Merging two distinct paid names is forbidden. The 62,250 conflict survivors yield 5,893 consistent lists. The old face gives exactly 218, checked against every previous count. The archived mask is the list **kept**. The first entry in each old group is a shorter control, recorded separately from these counts.

## Why these are exclusions

An unnamed class unable to merge under full equality closure with **any** named class must take a new name. The new name is arbitrary because unused names are interchangeable. Such assignments accumulate up to 129. A proposed order of difficult classes can be reused on the next case, but each nonmerge is checked from scratch, with the current releases. Once at 128, a class with just one remaining possible assignment must accept it, and an empty set proves impossibility. For a live unresolved class branch on every allowed old name, plus one fresh representative below saturation. Each branch performs the same closure and pressure tests. A cap, an incomplete choice list, or an unfinished child produces an unresolved result, never an exclusion.

Of the 5,893 lists, 5,835 reach 129 names directly. Another 46 fail at saturation. The last **twelve** stop at 127 in the initial pressure test. Each is eliminated in three search nodes, counting the root. The change from forced labels to one remaining choice matters even though the final answer is still negative. All counts concern the full physical automata. We do not infer a 129th necessary name merely from failure to exhibit a 128-name witness.

## Smaller controls

For the twelve-offer control on the first commission with 3407 and either 3621, 3753 or 3565, the earlier lower bounds stopped at 124, 125 and 125 respectively. The new bounded branch test **excludes all three** at 128 in 36, 19 and 19 nodes. On the third commission the ten-offer 3407 control again fails by saturation or a forced 129th name. The nine-offer second control is much farther below the optimal face. The first bounded depth leaves all three open. A [further branch replay](sixtyfive/rightsets_further.py) raises the maximum depth from six to eighteen, tests branches up to twelve old names and allows 360 nodes. All three are [excluded at 128](../artifacts/campaign65/rightsets_further.json) in just 37 nodes each. The completion rule at a node is unchanged. **All six formerly unresolved 3407 controls are therefore excluded.** These controls are not used in any lower bound for the full next face.

The transfer to [binary terms](campaign65_rightsets_rank.md) tests when a projected name is safe. There a single fixed lift on terms is enough to reconstruct every service without relabeling a surviving card. Here an attempted merge must preserve the outgoing letters of **all** class members. Testing the pressure rules in reverse against terms would reject an assignment for demanding different responses from the same surviving label. In the present graph, even reaching 127 forced names can hide an incompatible completion. The next comparison is whether a common small obstruction certifies all such final branches.
