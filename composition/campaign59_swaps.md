# A partial order of legal executions and five classes of optimal ones

[Question](fiftynine/prices.md) · [Retained scripts and index convention](campaign57_scans.md) · [Single exchanges](campaign58_choices.md#paying-an-adjacent-swap-on-506) · [Saturation and pricing](fiftynine/swaps.py) · [Exact counts, paths and classifiers](../artifacts/campaign59/swaps.json) · [Replays and second distance algorithm](../test_composition59_swaps.py)

**On every one of the nine retained 506 scripts, legality in the adjacent-swap component is a partial order. Optimal base price needs exactly five partial orders.** To recognize that price on the best known script with pair readings costs seventeen fixed or twelve adaptive comparisons. The neighboring 333-join script needs seventeen fixed but thirteen adaptive. This answers a different question from the number of signs to send once a sender has already determined optimality, which is one.

## Charging arbitrarily many exchanges

Keep every selected occurrence, including labels on repeated instructions. Freeze the compulsory opening. Swap adjacent occurrences only when physically executable, retiming fixed calls greedily. Keep the signed ledger of the full execution. A base omits disjoint closed intervals returning to exactly the same inventory and debts, with at most two axes and no intervening fixed call. Base price counts visible joins. The previous span labels identify initial witnesses only. No span limit is imposed on the swaps.

| Initial span allowance | Full joins | Base before | Component minimum | Swaps to minimum | Prefix states | Fixed | Adaptive |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 346 | 170 | 163 | 6 | 1,237 | 16 | 12 |
| 1 | 346 | 163 | 163 | 0 | 1,237 | 16 | 12 |
| 3 | 338 | 160 | 160 | 0 | 1,225 | 16 | 12 |
| 4 | 337 | 159 | 159 | 0 | 1,219 | 16 | 12 |
| 5 | 336 | 159 | 159 | 0 | 1,217 | 16 | 12 |
| 7 | 335 | 146 | 146 | 0 | 1,215 | 16 | 12 |
| 18 | 333 | 152 | 146 | 5 | 1,198 | 17 | 13 |
| 20 | 328 | 141 | 141 | 0 | 1,181 | 17 | 12 |
| 24 | 326 | 139 | 139 | 0 | 1,177 | 17 | 12 |
| Sorted span-one indices | 346 | 170 | 163 | 1 | 1,237 | 16 | 12 |

Previous single swaps could not improve any of the nine. At zero span, move occurrence 702 left over the six occurrences starting with 690. At 18, move 676 right over 694, 695, 696 and 678, then exchange 701 and 702. Each nearest optimum is unique. Sorting the retained span-one indices gives the positive control exchanging 690 and 691. The 24 witness has actual span 23. Its 326 and 139 survive the test. The tests execute every swap in a shortest route, replay the physical ledger and verify the resulting omissions. For these selected optima even the projected base charge is zero. The visible base can have nonzero signed defect.

### Certifying the component

1. A graph vertex records the subset of used occurrences, forced call position, signed stock and multiset of loans. Begin with the given path. Whenever two consecutive edges $i,j$ occur after the opening, try $j,i$ on that actual state. Every executable reversal ends at the same full state in this population. Insert its two edges and keep closing new pairs. In checking legality, the source and destination columns of each step are disjoint, position one never recurs and stock plus outstanding loan count is the forced-only running stock, at most 31 even inside an advance. Protection and the signed identities of the occurrences do not change under reordering.
2. The closure contains every word in the component by induction on swaps. To exclude spurious combinations, for every occurrence intersect the used subsets over all sources of its edge. These are its compulsory predecessors. No two vertices have the same used subset. At **every** vertex check that every unused occurrence whose predecessors are present really has its edge. The resulting order has the starting script as an extension, and by induction on prefix length the graph is precisely its ideal graph. All linear extensions of a partial order are connected by allowed adjacent swaps. To reach any target, repeatedly bring its next label left past the incomparable labels preceding it. This takes exactly the number of disagreements in pair order. Every edge in that procedure is present and physically checked. Hence the closure is exact in both directions.
3. For minimum visible length, augment a state by either no outstanding interval or the promised return state and one axis to avoid. A visible step costs one. An omitted step costs zero and must respect both the forbidden axis and the forced call position. It may close exactly on the promised state. Open at interior boundaries, excluding the opening and final boundary as in the original base test. Minimizing backward permits overlapping candidate uses of the same axis but accepts only disjoint chosen intervals. Visible length is twice the base price. The independent computation on the two improved cases and the final one propagates zero arcs directly to all eligible endpoints.
4. Retain all transitions attaining equality with the remaining minimum. At a fixed word prefix keep the **set** of possible tight promises. This counts a word only once even if it admits many subdivisions. At any used subset with an optimal continuation, all optimal prefixes arriving there happen to give the same set. This check allows path counting on the retained edges. To price nearest words, at each step charge previously earlier occurrences still unused. The summed charge is the inversion distance just proved. The final row of the nine has $666169835639204496034798820141461920000000000$ scripts, of which $10983557842243694149287867018117120000000$ attain 139.

A first attempt to tabulate every achievable base price stored too many still open intervals. It was stopped for memory, then two pruned versions crossed the local 10,000-state guard. Solving backward on the optimal continuations answers the minimum and counts minimizers. The full histogram remains open.

## A four-action interval test

Read $u<v$ as execution order, independently of the numerical index. All nine cases require
\[
 92<97,\quad116<121,\quad267<276,\quad536<596,\quad605<613.
\]
Use the additional comparisons below.

| Span | Additional required orders | $c$ |
|---|---|---:|
| 0 | $675<678,\ 689<703,\ 702<690$ | 645 |
| 1, 3 | $675<678,\ 689<703,\ 691<690$ | 645 |
| 4, 5, 7 | $675<678,\ 689<703,\ 691<690$ | 633 |
| 18 | $675<679,\ 678<676,\ 688<703,\ 702<701$ | 633 |
| 20, 24 | $654<678,\ 678<676,\ 688<703,\ 691<689$ | 633 |

Legal scripts already have $649<654$ and the chain $c<646<657<659$. The remaining rule is that **no member of the chain occurs strictly between 649 and 654**. These conditions are sufficient and necessary. The panel first extracts all adjacent reversals leaving the optimal subgraph, then checks the displayed rules at every edge. No optimal path violates a rule, and the number of paths obeying them equals the independently counted optimum.

Each cut of the chain into elements before 649 and after 654 gives a partial order. All five occur. No partial order contained in the optimum can include two cuts. Take any two of its extensions with different cuts and connect them by adjacent swaps within the order. The first changed side of a chain element requires passing through the forbidden open interval. Thus the five classes are also exactly the connected components of the optimal scripts under adjacent swaps. A computation that retains only every precedence common to optimal scripts loses this information. [Comparison with 539](campaign59_passage.md) prices the visits outside a good component on a different physical graph.

### Why twelve comparisons can replace seventeen

Each direct pair and both endpoints against each chain element have an adjacent witness in the archive. They are necessary for a fixed pair menu and the displayed rule suffices. For adaptive prices cut the legal ideal graph at ranks having only one vertex. This factors all choices into independent consecutive blocks. A comparison involving two different blocks is constant. A block with a single sensitive comparison costs one, one with two costs two since a one-question tree would itself be fixed.

One block requires more. When only the gap matters, fifteen answer profiles occur. Locate the number preceding 649 by binary search among five choices, then check the next one against 654 if needed. Four questions suffice. When 654, 678 and 676 interact with the test at spans 20 and 24 there are 35 profiles. Five questions suffice, with the explicit tree in the archive. In particular, when a later chain element is certified to follow 654 there are branches on which the separate comparison $654<678$ is already implied.

For the converse, keep one legal block word realizing each feasible profile. Allow the reader **every** pair in that block, including insensitive pairs. The finite minimax decision recursion on just these samples already requires four and five respectively. The upper tree uses only sensitive pairs on all profiles. The tests recalculate the lower bound. Block prices add for conjunction. In a nonconstant block an adversary can answer so there is still a positive completion and its remaining decision depth drops by at most one. At depth one choose a positive branch. At depth greater than one the deeper surviving branch is nonconstant. Independent adversaries can insist on all positive outcomes, forcing the sum even with interleaved questions. At span 18 the extra two comparisons occur in a different block, so they cost two more instead of one.

This intervention concerns the connected component **of each listed selection**. Unrestricted selection and other components, including the previous stopped span-32 test, remain separate questions. For the reverse direction, try selecting repeated signed operations before computing a component, and test whether the same forbidden interval persists after exchanging two occurrences that agree as unlabelled operations.
