# Reordering purchases a cheaper signed calendar on 506

[Question](fiftyseven/outside.md) · [LVI ordered control](campaign56_paidbase.md) · [Solver](fiftyseven/scans.py) · [Schedules](../artifacts/campaign57/scans.json) · [Replay](../test_composition57_scans.py)

From the LIV word of 788 actions take any subset retaining the compulsory first action. Execute the retained actions in some order, always beginning with that opening. The span of an inversion is the difference of the **original indices** of the two retained occurrences. Charge the largest such span. Recompute all fixed-call dates greedily, preserve signed balance on each operand pair and reach the original terminal stock with zero debt.

First minimize the number of joins. Among those minima minimize the size of the base after omitting disjoint closed intervals using at most two axes and advancing no fixed call. Repeated calls and the compulsory opening remain protected. Finally minimize the number of inversions. The base is a separate measurement of an executable program with hidden intervals. It need not have zero signed ledger by itself. Replay verifies zero projected charge on each selected base and reports its remaining defect.

| Allowed span | Total joins | Base joins | Inversions |
|---:|---:|---:|---:|
| 0 | 346 | 170 | 0 |
| 1–2 | 346 | 163 | 1 |
| 3 | 338 | 160 | 14 |
| 4 | 337 | 159 | 17 |
| 5–6 | 336 | 159 | 21 |
| 7–17 | 335 | 146 | 22 |
| 18–19 | 333 | 152 | 140 |
| 20–22 | 328 | 141 | 147 |
| 23–24 | 326 | 139 | 204 |

These ranges are exact. Equal scores at the ends force every intermediate lexicographic optimum. The optimum at 24 has actual span 23. Increasing the span from 17 to 18 illustrates why it matters which objective comes first. The best total drops by two, but a smallest base at that new total requires **six more** joins.

## The single exchange

On an ordered 346-join optimum interchange occurrences 690 and 691, indexed from zero on the original word. These are retained positions 614 and 615. At fixed date nine, the half-open interval $[601,615)$ now uses axes 0 and 1 and returns exactly to its initial stock and debt. In the previous order the two endpoints differ in six stock entries and two debt entries. This buys seven additional hidden joins with no change in total. The [witness](../artifacts/campaign57/scans.json) gives all fourteen original indices.

## Why the window search is exact

Process the first undecided occurrence $i$. A bit set tracks which later indices through $i+w$ have already been executed. Delete $i$ or execute any unused position in this window. Shift the window past decided positions. For a proposed valid order delete omitted positions as soon as they become first. If $i$ is still to be used, a next position beyond the window would invert the pair with span greater than $w$. Conversely this search cannot create a larger inversion. At execution of $j$, the higher set bits count exactly the earlier executions now inverted with it.

The other state consists of the complete physical state and the signed ledger on operand pairs. Discard an excess whose opposite supply in the remaining calendar is too small, subtracting already executed later positions. Equal states have the same continuation options. Retain every predecessor achieving the smallest used length. The resulting graph is acyclic since one occurrence is decided per transition.

On this graph optimize the hidden intervals. Keep either no open interval or its initial physical state and set of axes already used. A hidden step may never cross a fixed call. Close at the first return to the stored state, since a longer eligible interval can always be split there with the same price. At each key retain the least pair of visible length and inversion count. The paths in the archive have also passed the independent LVI single-word interval test, retained the full terminal and repaid every signed pair on the full word.

The larger trial at span 32 stopped at the first undecided position 7 after crossing the limit of one million cumulative states. There is no exclusion for larger spans or for arbitrary reordering. The best full witness is an upper bound of 326 for unconstrained deletion with reordering.
