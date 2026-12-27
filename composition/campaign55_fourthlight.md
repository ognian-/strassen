# LV · A common readiness table at the fourth report

[Physical contract](campaign54_lights.md) · [Seeded counterpart](campaign55_seedlookup.md) · [Implementation](fiftyfive/fourthlight.py) · [Evidence](../artifacts/campaign55/fourthlight.json) · [Tests](../test_composition55_fourthlight.py)

**Without buying the seed, the exact worst bill is 19.** Freezing the LIV six cells through date three and adding a blank seventh costs exactly 20 when at most two values may persist per mask. This one-unit loss already occurs within four letters that were used by the old table. Both minima can be attained with one value per mask on the entire execution graph.

Use program 1874, either L start and every completable incoming route in 17 live slots. After interruption restore the optimal residual summed excess at capacities 14 and 15. The common updater gets only the register and the gate label. The resumer knows the date. Pay width at installation, one per changed bit and eight per addressed question. The peak uses all three costs on **one history**. A separate total counts every incoming report once, including all earlier flips on that route. A path reporting at several dates therefore contributes to each such workload.

| Date | Histories | Masks | Gate words possible at both starts | Forced pairs | Reduced names |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 14 | 13 | 6 | 6 | 7 |
| 2 | 90 | 42 | 32 | 17 | 25 |
| 3 | 542 | 95 | 155 | 33 | 62 |
| 4 | 3,094 | 166 | 690 | 49 | 117 |

Two masks require a question even when free common optimal moves may precede it. Each move deletes a common labelled gate and preserves distinctness. At peak at most 19 a register of width three or less permits at most two questions and covers at most 32 final masks. Width four or higher permits at most one question. Hence at least seven cells are needed to distinguish 166 masks. Starting from the common code, every forced pair before date four has at least two common next gates producing different forced pairs. The graph check verifies distinctness and disjointness. At most one of these successors can leave the register unchanged. Follow a changed successor at each step. The final pair still owes one question. Thus even allowing multiple values per mask the bill is at least $7+4+8$.

The [direct seed result](campaign55_seedlookup.md) should be compared **before** charging the initialization fee $\alpha$. At a direct bill of twelve the break-even fee against 19 is seven. At thirteen it is six. No seeded design with a question on some path improves on thirteen before the seed fee. At width below five two questions alone cost sixteen and one question cannot serve enough masks. At width at least five even a single query with storage costs thirteen. Extra route state is included in the register width.

## Why an extra blank cell is insufficient at 19

Use the [LIV lettering and six-cell table](campaign54_lights.md#a-six-cell-map-on-the-whole-graph). Preserve all readings through date three, with the new bit zero. Some date-four arrivals repeat a previously occupied pair of code and gate. Fifty-four old output codes are already committed by these transitions. For instance the path $e,k,o,i$ ends at 15. The two middle letters cancel in the old names, so the final address is the old transition $e\to ei$.

Consider the common missing set $bdeh$. All orders occur on both starts. After three letters the old code is the sum of the three corresponding weights $1,2,4,8$. After three changes, its next value must lie within one step to make peak 19. Remove the 54 occupied values. They are required for other masks and no such code can accept another forced pair. The four remaining choices are

| Prefix set | Remaining value |
| --- | ---: |
| $deh$ | 78 |
| $beh$ | 77 |
| $bdh$ | 75 |
| $bde$ | 71 |

Each final physical mask of this pair would need at least four values, exceeding a single route bit. At peak 20 the extension below works. This tests an actual retained implementation. Retaining only a logical partition while reallocating its codes has a different answer.

## A matching gives the exact flip bill for a fixed prefix

Suppress the initial choice between $a,c$ as in LIV. From each missing set remove $f$, and remove $k,o$ together whenever $o$ occurs. The date-specific partition consists of the forced pairs and singleton masks. Across dates zero through three there are 63 names. Exactly 63 more first appear on the fourth date. Allocate distinct codes to all 126 names, keeping each code the same across dates. Each two-mask code buys one distinguishing readiness reading, the others immediately resume. The checker executes each optimal suffix.

Fix the first 63 codes. For each new name $i$ and each unused vertex $j$ of the seven-cube, inspect every path ending at $i$. Let $p$ be its previous code and $f$ its cumulative flips through date three. Exclude the assignment if any $f+\operatorname{dist}(p,j)$ exceeds the remaining budget after storage and the applicable query. Otherwise the price $c_{ij}$ is the sum of $\operatorname{dist}(p,j)$ over those paths. The old-code charges are constant. The remaining minimum is a rectangular matching into 65 places. The [archive](../artifacts/campaign55/fourthlight.json) includes integral potentials $u_i,v_j$ with $v_j\le0$, $u_i+v_j\le c_{ij}$ on every legal choice and equality of the total dual bound with the assignment. The tests rebuild these inequalities without calling the matching optimizer.

For the revised prefix use $b,d,e,h,k,m$ at $1,2,4,8,16,32$ and sum on names with only those letters. Override $hmn,bj,dg$ by $32,65,66$ and use the 29 further assignments in [the source](fiftyfive/fourthlight.py). These are constructed codes, with no workload forecast. To search for them I used minimum assignment with changes to the earlier names, accepting improvements to the total after each reassignment. For the final prefix every one of the $62\cdot65$ single relocations and $\binom{62}2$ transpositions away from the zero start is checked. In 4,496 cases the target peak fails. None reduces the total even after reoptimizing every new code.

| Seven cells | Peak | Flips by date | Total flips | Last-date questions |
| --- | ---: | --- | ---: | ---: |
| Preserve the old prefix | 20 | 14, 192, 1,898, 16,224 | 18,328 | 1,380 |
| Revised prefix | 19 | 12, 166, 1,553, 12,434 | 14,165 | 1,380 |

The flip minima are exact within each **fixed-prefix, injective, reduced-name** extension model at its listed peak. The full peak law above has no such injection assumption. The unrestricted total under the optimal peak remains open. Prefix exchanges involving three or more locations and noninjective time sharing may alter the answer. Both winner tables extend across all 4,129 masks. For later names outside the dictionary first try deleting $k$, then use the least spare value. Checking all 17,679 edges yields exactly 937 occupied addresses and verifies deterministic update everywhere.

## The fourth report creates a new physical dependency

Sixteen readiness lights now vary, including 64. Its two direct helpers are 32 and 35. Even with **every other light** retained, removing any one of $25,30,32,35$ permits two states with identical retained lights and the same executed gate but distinct next light 64. These are actual pairs in the evidence. The first two are needed through helper 32. The four together suffice for updating 64. The prior eight requirements still apply. Among all 65,536 subsets exactly 6,032 are maintainable. With raw lights the best bill is 30 unseeded and $19+\alpha$ buying the seed. The scan tests each surviving upper-bound candidate by the weighted question recursion, with Kraft lower bounds before the recursion and complete optimal resumption at the winning tables.

Replaying the old seven-cell XOR alone gives peak 29, despite just 11,662 flips at date four. It has a four-mask code. The six-cell mixed correction by itself reaches 39 and has a six-mask code. On the full graph that latter policy permits up to 18 values for one mask and fails the route limit. These are comparisons to the actual inherited rules. No exclusion for every possible seven-cell XOR follows.

The [count receipt](campaign55_savedcount.md) comparison has a direct reverse test here. At a fixed date the common actions of earlier histories limit how a later answer can be used. Here the repeated mask and gate address obliges a later code even if the date would justify a different one. Conversely pricing just the jointly executable readouts of a later class would miss all four forced transition conflicts above. These two examples distinguish a sufficient statistic for recovery from a statistic which the updater can still maintain.
