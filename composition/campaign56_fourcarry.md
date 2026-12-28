# Campaign LVI · When exactly one outside date is available

[Two-date theorem](campaign56_carrypair.md) · [Exhaustive residual check](fiftysix/fourcarry.py) · [Obstructions and shortened witnesses](../artifacts/campaign56/fourcarry.json) · [Checks](../test_composition56_fourcarry.py)

**On the full calendar, protecting a public service for 73 preserves every shortest peak through distance four.** This includes all previously disconnected targets at this distance. It also preserves every one-extra improvement from distance three. The statement changes at greater lengths, as witnessed by the [six versus ten detour](campaign56_gateproof.md).

## One borrowed date

Assume a minimum distance of at least three. In a path of at most four substitutions with any outside date, exactly one such date $h$ is used. It must change first and be restored last. Otherwise the calendar after the first permanent write alone is already legal and the endpoint can be made in two substitutions. Let $v$ be the temporary address, $i$ and $j$ the permanent changes in their order of installation. The physical addresses $a$ and $b$ installed on those dates must be distinct. The first is unused initially. The second can also be the displaced original from $i$. Neither can be the original from $h$ because $h$ must be restored.

Call $\{73,119,189,149,164\}$ the relevant set. The earliest service of these five alone determines whether 73 is public. Each original address meeting that set is immovable at the first substitution. The archive checks all alternative requests against its exclusive owners. In particular $h$ cannot initially carry any relevant owner.

If $v$ is disjoint from that set, restoring $h$ cannot change the status. A break would have to involve the first permanent write making 73 public and the second ending that service.

* On the original plan a single relevant write cannot accomplish this. Displacing date 12 or 71 needs earlier coverage of a relevant exclusive owner. Moving either occupied original is also impossible. Making 73 public on the original date 12 would require covering 149 and 164 together earlier. A singleton giving public service would have to land before date 12, where a displaced exclusive demand requires its own original address, still unavailable on the first change.
* On the alternate plan the only early public action with one relevant write uses a singleton at a date before 71. It is permanent. The date-71 request cannot move, as two changing dates would not suffice to cover its three exclusive owners. Earlier singletons for 73 would still retain public status.

## Residual check

Enumerate every temporary meeting the relevant set. For the first permanent write, require the owners exclusive to $i$ and verify that the calendar after the loan and that write is legal. Reject cases where that write alone would have been legal. For $i<81$ the two fixed tail positions each start with a singleton request, so failure without the loan requires losing an exclusive owner at $i$. This gives a short exact screening condition. For 81 and 82 try every surviving mask directly. For the second permanent write and the restoration test the complete physical states again, including deadlines.

Initially unused names within each exact mask can be permuted. Keep a distinct representative for each simultaneous role and keep every original separate. Any prescribed final pair can be obtained by a permutation of the unused names. Thus the following counts are of ordered mask choices and dates.

| Stage | Original | Alternate |
|---|---:|---:|
| Relevant legal loans | 22 | 22 |
| First permanent change needing the loan | 52 | 36 |
| Complete paths with no loss of status | 142 | 120 |
| Complete paths losing public service | 18 | 0 |

All 18 exceptions admit the same repair. Install $v$ directly at $j$, make the change at $i$, then install the final request at $j$. The cost stays at 96 for fourteen and 97 for four. The check verifies the entire shorter private-to-public history. Thus no violation is needed even at length four for a three-step target. For a four-step target the existence of the repair excludes that branch immediately.

## Combined scope

Combine this result with the [unrestricted length, two-date theorem](campaign56_carrypair.md) and [LV's price tables](campaign55_peakdates.md). Endpoint price is always a lower bound. If a length $d+1$ path attains it and every length $d$ path misses it, the two Pareto points are exact.

| Classes counted with physical multiplicity | Original | Alternate |
|---|---:|---:|
| Equal shortest peak under both obligations, distance at most four | 14,421,325 | 14,421,865 |
| Already at terminal price on such a shortest path | 13,813,365 | 13,807,635 |
| Additional complete two-point frontiers from two to three | 45,701 | 46,481 |
| Additional complete two-point frontiers from three to four | 17,265 | 17,213 |

This settles the protected shortest peak on **28,843,190** endpoints. It gives **27,747,660 complete frontiers** for each obligation before adding any exclusion at the lower price. A distance-two destination seeking a second improvement at four edits can have a different loan order. The proof makes no claim on that remaining case.
