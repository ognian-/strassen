# Can it hurt to keep a position?

[Prospective test](fiftyseven/stopped.md) · [Decision trees](fiftyseven/stopped.py) · [Records and witnesses](../artifacts/campaign57/stopped.json) · [Individual-call tests](../test_composition57_stopped.py)

Use the [open synchronous program](campaign57_freecut.md) with the left step first and a possibly false first verdict. Retain the paid action and flag tape and all positions, suspended. Recover the selected truth with reliable future calls. Each particular cursor must keep moving forward on its named step. Compare the stronger permission to discard all positions and start all three afresh at zero setup charge. The **fresh** price below exercises that option at once, with the same retained tape. If both are offered a client can always choose the cheaper. No other resets are used.

## A sharp universal bound

Suppose the open answer from home costs $b$ further calls in the worst case, with an arbitrary set of compatible period vectors. With the three positions suspended at known call counts it costs at most **$2b$**. In fact this holds for any number of positions and any target on periods.

Simulate the home strategy. For each requested call spend two on that same suspended position. After $t$ requests on a position, any two surviving periods agree on the first $t$ flags from home. Indeed if $p<q$ and $p\le t$, the next $p$-return would occur within $p$ calls. If the two first returns coincide, the next $p$-return separates them within another $p$. Thus the simulated home flag is determined by the actual transcript. This charges all exploratory calls and allows adaptive choices. It need not finish at home.

Both extreme effects occur on the products of the $2d$ clock, $d\ge2$, with one **indicated** erasure read as zero.

* Take $(d,1;d)$ or $(d,1;2d)$, with the result flag erased on its $d$th call. The inner and outer returns were observed, and no earlier result return was seen. The only possible result lengths are $d,2d$. At call $2d$ both return. Call $3d$ is the first separation, costing $2d$ beyond the stop against $d$ from a fresh home. No other step differs.
* Take $(1,d;d)$ or $(1,2d;d)$ and erase the $d$th inner flag. Exactly $d-1$ outer calls have been made without a return. Only $d,2d$ are possible because all proper supplied periods are at most $d$. One more outer call answers the question. A fresh position needs $d$.

The maximum disadvantage has factor two. There is no bounded factor for the advantage. At $d=18$ the prices are $36$ versus $18$ and $1$ versus $18$. Both separations use the physical controller. They concern suspended phases with compulsory continuation, not a choice to throw useful information away.

## Exact repair at a general cut

A first possible positive miss occurs at a true return on the clean walk. Replay every such location. Keep a distinct group for each observed call count triple, list of surviving positive dates on each slot and verdict. The fixed controller reconstructs the full action and flag word from these. Form three kinds of groups.

1. Exactly one missed true flag, known at the end.
2. Add every compatible clean word, for at most one miss.
3. For an indicated erasure, group first by its slot and local date. Add a clean history only if its flag there was zero. Include all zero-only records. Their prices can be multiplied by the number of such dates.

For each group consider its period vectors $X$ and spent call counts $c$. On position $i$ a candidate's next positive is $p-(c_i\bmod p)$ calls away. When these delays differ, their minimum is the first separating call. When all equal but periods differ, add the minimum period. Otherwise this position cannot distinguish. Advance to each possible first split in turn and add the worse of the two recursively optimal fees. Take the minimum.

To see completeness, before the first varying flag any calls on other positions have predetermined replies. Postpone them until just after this flag, permitting the new strategy to omit them. For an open cut stop as soon as the answer is known. When home is compulsory there is one more terminal option. If the answer is known, leave every universally home slot still, and on all others check that each has a common next return. If so, one can buy the sum of those delays without any split. If some delays differ, any home completion must encounter a varying flag or leave an unfinished lap. This covers all leaves, including a cursor that might already be home in just some histories.

## Measured effects

Every row is for one orientation of all supplied layer triples. The first count is corrupted verdicts, including false positives and false negatives. The remaining columns sum **additional worst-case calls over distinct records**. The first three repair columns use suspended open repair. The last two use a fresh start and compulsory finishing from suspension respectively, both under an optional miss.

| Clock | Walk | Errors | Exactly one | At most one | Indicated | Fresh | Through home |
|---:|---|---:|---:|---:|---:|---:|---:|
| 36 | Sum | 99 | 344 | 693 | 713 | 536 | 4,625 |
| 36 | Product | 357 | 579 | 1,384 | 1,390 | 2,345 | 11,594 |
| 60 | Sum | 174 | 803 | 1,548 | 1,604 | 1,183 | 14,230 |
| 60 | Product | 659 | 1,253 | 2,941 | 2,949 | 6,333 | 40,376 |
| 70 | Sum | 34 | 173 | 320 | 320 | 253 | 8,579 |
| 70 | Product | 346 | 463 | 1,527 | 1,531 | 4,368 | 24,685 |
| 308 | Sum | 58 | 1,090 | 2,176 | 2,176 | 1,667 | 81,726 |
| 308 | Product | 1,493 | 3,065 | 11,119 | 11,127 | 81,815 | 513,995 |

The [completed-lap sum identity](campaign57_missed.md) fails on six of eight populations, as anticipated for the initial board. The prospective failure is absent for addition on 70 and 308. Knowing the erasure location can only help on a given compatible group. It also creates more groups. The figures therefore measure a counting identity, not a premium to be charged for knowing a location. The archive gives absolute maxima, first separating examples, numbers of hidden histories and the direction of change under a fresh start. For the 308 product with a possible miss, 959 groups benefit from their current position and 72 would benefit from a reset. A separate bounded search makes each next individual call a choice for the three supplied periods 1, 2 and 4 of a cyclic clock of size four, including the home obligation.
