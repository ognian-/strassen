# Campaign LV · Which names survive a change in the scheduler?

[Choices before measurement](fiftyfive/billing_plan.md) · [Earlier schedule and controls](campaign54_smooth.md) · [New tests](../test_composition55_tiechoice.py)

**After the capped repair a single freely encoded bit still selects an optimal naming. Physical subtree questions require exactly four adaptive reads or six fixed reads.** With two adaptive subtree questions, the best possible joint service loss above the per-program naming minimum is 28 on the entire collection. The old two-question rule now costs 1,330 above that floor, 466 more than repairing the canonical schedule.

## Exact choice over the full assignment set

[Programs sensitive to either choice](../artifacts/campaign55/tiechambers.json) · [Decision graph and plans](../artifacts/campaign55/tiechoice.json)

Keep the five signed trees, 17-live ceiling, directed depth-eight walk and LIV positional repair at cut 18 with radius four and cap 2,048. Use the original capped traversal throughout. A refusal retains the original schedule and pays the inspection cap. At both capacities 14 and 15 charge every absent value at every cut. A naming permutes the same ten non-root internal names globally on a program. All recipe comparisons below sum over the same 116,820 feasible tuples.

[Replay the full symbolic census](fiftyfive/tiechambers.py) of 423,916,416,000 assignments, including depth seven where 2,700 programs always fail and depth eight where all succeed. The LIV archive matches. Among 1,642 programs with a variable bill before repair and 2,307 after it, only **371** vary in both. The net increase of 665 conceals a loss of 1,271 and arrival of 1,936. The repair changes the observations that can guide the next naming choice.

On the 2,307 sensitive programs [allow even inconsistent sequences of ties](fiftyfive/tiegraph.cpp). A depth test asks whether the proposed prefix can be extended, independent of the order of the search. Keep every viable contender with the best load and single-use count, retaining just the least fixed name. Apply the actual repair at each of 206,578 reached leaves. Identify nodes with equal ordered lists of contenders and responses, and contract nodes with constant response. This retains 108 tests and 56 different roots. For each of the ten factorial physical name lists [evaluate the result](fiftyfive/tietally.cpp) by selecting the least physical contender at every retained node. This last operation enforces one consistent naming. All 56 minima, maxima and sums with multiplicity match the separate census on every constituent program.

There are 9,767 joint excess vectors, 9,503 sets of zero coordinates, and 82 inclusion-maximal zero sets. None covers all roots, and three pairs do. A sender knowing the entire tuple can therefore choose between two preinstalled name lists with one bit. The reported pair, entries 138 and 6,725 counting vectors from zero in lexical order, is deployed on all actual schedules below. The constant with least aggregate excess is entry 6,677.

### Physical question limits

One question asks whether a given proper nonsingleton set of leaves forms a subtree in one of the five labeled trees. Of 66 tests on the whole collection, 58 vary on the sensitive programs. There is no cost here for preinstalling lists. Answering the selected questions is the sole information available to select a list.

For any current block, collect its roots and test containment in one maximal zero set. That is necessary and sufficient for one name list to work throughout. [The recursion](fiftyfive/tiechoice.py) accepts a block at residual depth d if this containment holds or there is a nontrivial split by a legal question with both children accepted at depth d−1. Iteration from zero gives four. For a fixed panel first find all pairs of programs with incompatible roots. Each pair requires hitting its set of differing physical answers. Removing implied constraints leaves 52 masks. The [small independent check](../test_composition55_tiechoice.py) rules out five reads with these masks alone. At six, tests numbered 2, 3, 46, 49, 50 and 54 in the 58-test archive solve every block, verified by the whole containment test. This last check protects against pairwise agreement without a common decision.

| Information before naming | Service excess over 14,323,718 |
|---|---:|
| Best constant | 484 |
| One clade | 166 |
| Two fixed clades | 50 |
| Two adaptive clades | 28 |
| One freely encoded bit | 0 |

For every pair of questions tally the program count for each root in each of the four answer cells. Its dot product with a naming's vector gives that cell's exact loss. All nonnegative sums and subtractions in the matrix calculation stay in the exact integer range of binary32. Minimize over all 9,767 choices per cell, over the second questions separately on the two branches, then over the first question. The winning first read asks about leaves 34 and 40 on tree 3, counting trees from zero. On yes ask about 34,37,41,49 on tree 0. Otherwise ask about 34 and 36 on tree 3. The four leaf sizes are 646, 350, 601 and 710, with losses 20, 8, 0 and 0.

## Pay the directed walk, the optional repair and the questions

[Physical replay](fiftyfive/namedwork.cpp) · [Tariff calculation](fiftyfive/namedwork.py) · [All 48 step losses and capacity counts](../artifacts/campaign55/namedwork.json)

For this deployment experiment restrict the installed menu to 14 lists. Keep canonical, both LIV lists, the least-loss constant and covering pair from above, and all eight new permutations at seeds 55180 through 55187. For each actual list and tuple replay the directed inspection order, the optional repair and the nested absent sets. The audit can share a positional repair when the path is identical. Every buyer pays every inspection of the original path and, if requested, that repair, including any refusal. A read of a subtree costs one extra probe. No external instruction-stream loading or storage fee is assumed.

Use the actual successor at each gate. With optimal suffix cost V on the same tuple, charge current joint absence plus V of the successor minus V of the current state to that gate. Every term is nonnegative, the sum equals the loss above the unrestricted joint schedule, and the archive separates openings from absence totals. Across programs the unrestricted joint floor is 12,850,539. For canonical plus repair, gates at positions 11 and 10 counting from zero account for 180,076 and 104,992 excess units. Both amounts persist even under the winning paid policies. Name choice cannot account for most of the gap on this walk.

| Rule | Capacity 14 | Capacity 15 | All inspections and questions | Repair refusals |
|---|---:|---:|---:|---:|
| Canonical walk alone | 9,545,915 | 5,432,693 | 162,150,610 | 0 |
| Canonical repaired | 9,188,939 | 5,135,643 | 271,585,513 | 30 |
| Earlier conditional naming repaired | 9,189,037 | 5,136,011 | 271,611,558 | 28 |
| Best new service constant repaired | 9,188,749 | 5,135,453 | 271,411,840 | 29 |
| Freely informed pair repaired | 9,188,363 | 5,135,355 | 272,101,009 | 25 |
| Two paid reads at 1,000 | 9,190,388 | 5,136,852 | 266,071,405 | 28 |
| Two paid reads at 10,000 | 9,188,453 | 5,135,385 | 272,116,185 | 27 |
| Two paid reads, service first | 9,188,431 | 5,135,403 | 272,235,160 | 26 |

The freely informed pair actually achieves all per-program naming floors. Its selection cost is excluded. Its service still reaches unrestricted optimality on only 598 tuples. On the 934,560 fresh named programs the original walks pay 1,297,600,990 probes. Repair adds 876,906,604 and refuses 239. Aggregate unrestricted excess drops from 17,029,698 to 11,799,050. The old conditional rule loses even at 10,000, as predicted.

For a service unit valued at c directed probes, minimize (joint absence × c) plus all probes. Include the option to stop reading on any branch. The same four-cell sum with 28 physical actions includes the price of actually executing the chosen list with or without repair. Service-first uses c = one billion, strictly above the sum of all possible inspection bills, verified from the tapes.

| c | Constant | One read | Two fixed | Two adaptive | Free tuple knowledge |
|---|---:|---:|---:|---:|---:|
| 1,000 | 14,595,613,840 | 14,595,613,840 | 14,593,455,146 | 14,593,311,405 | 14,578,916,810 |
| 10,000 | 143,513,431,840 | 143,511,559,542 | 143,510,972,322 | 143,510,496,185 | 143,492,707,331 |

There is a strict complementarity at 1,000. No single paid question helps. Two pay, and the best policy declines repair on 6,345 tuples. It first asks about 37,41,49 on tree 0. At 10,000 the first question changes to 34,40 on tree 3 and every tuple receives repair. In the 14-list menu service-first has two-read excess 116, compared with the full naming optimum 28. Optimizing directed probe charges over all ten factorial lists remains open.

The [graded rotation](campaign55_gradechanges.md) comparison has the same obstruction. A decision retaining the best initial service can lose once future decisions are priced. In reverse the tree panel separates the existence of a two-action cover from the physical cost of selecting the right action. Next price preinstallation and find the smallest menu attaining the full two-read frontier. Recheck under the LIV improved recursion that eliminates refusals. For local replay use the LV driver with `tiechambers` before `tiechoice` and `namedwork`. The latter replays all 3,270,960 actual schedules. Reported probes are operation counts.
