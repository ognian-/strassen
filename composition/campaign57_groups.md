# Three order classes on one shortest compiler repair

[Prediction](fiftyseven/readcuts.md) · [Earlier three-copy construction](campaign56_orderfees.md) · [Solver](fiftyseven/groups.py) · [Schedules](../artifacts/campaign57/groups.json) · [Independent replay](../test_composition57_groups.py) · [Which observation survives?](campaign57_readings.md)

**One execution suffices.** On program 1874 there is a starting pair whose shortest repair to any nested optimum takes six interval substitutions. For a particular optimal destination there are exactly 144 shortest scripts at the specified reserve. They have three components of size 48 under adjacent interchanges. All fifteen pairs of names can actually swap.

## A schedule and its price

Use the cut calendar of capacities 12 and 13. At every date denote the two masks of absent values by $X,Y$. Require $Y\subseteq X$ at the destination. An edit replaces one absent label by another on one consecutive nonempty interval, on one side, preserving admissibility. Each maximal run of a label has its fixed opening price. Permit reserve above the individual minimum on each side.

Take the nested pair from the first random draw of [the LIV panel](../artifacts/campaign54/portcuts.json) and change the stationary fees to the list `prices` in the archive. Indices start at zero. Zero entries mark unused slots. The two optima are **49 and 38**, verified anew by the [full calendar recurrence](fiftythree/_cut.py). The unmodified pair still attains both. We fitted these fees by imposing inequalities against successively cheaper schedules returned by that recurrence. The fixed positive prices and the independent optimum comparisons are sufficient to verify the example.

Create the new start by replacing three complete runs of $Y$. Leave $X$ fixed. The following intervals are inclusive.

| Original | Left replacement | Right replacement | Fees of original and two replacements |
|---|---|---|---|
| 5 | 2 on 0–11 | 47 on 12–22 | 7, 6, 6 |
| 23 | 33 on 19–26 | 10 on 27–34 | 7, 6, 6 |
| 61 | 4 on 27–30 | 55 on 31–36 | 5, 4, 4 |

Each of the six distinct replacement labels is missing from $X$ on its whole displayed interval. A substitution can repair at most one such label by removing it from $Y$ or adding it to $X$. Thus **every** nested destination requires at least six changes, regardless of its bill.

## Exactly which orders work?

Give the restoring edits the names 0 through 5 in table order, left then right. Each group contributes excess $f,f+1,f+1,0$ for neither part, either one, or both restored, with $f=5,5,3$ respectively. This follows from the run boundaries and is independently checked on all 64 subsets. Overlapping date intervals cause no interference because the three label sets are disjoint.

The initial excess is 13. At reserve 14 the first two changes must complete a group. Two unfinished halves cost 15. After a group completes it has freed at least three, and all orders of the remaining four work. Thus any one of the three opening groups gives $2!4!=48$ orders. Adjacent swaps within the opening pair and within the remainder connect them. A swap across the cut cannot change the opening group. To exchange any prescribed two names put a group disjoint from them first.

At reserve 15 there are 432 orders forming a single component. At 16 all 720 permutations work. The [observation experiment](campaign57_readings.md) recovers the original split at this larger reserve. The starting pair already spends 13. In particular this experiment is separate from the optimal starts at [reserve three](campaign57_allstart.md).

## Allowing other optimal destinations

At length six each step has to address a different initial violation. A change to $X$ can add only one of the six labels. Among its 112,536 optimal schedules, exactly one only adds labels from this list relative to the original $X$ at each date. To obtain that count restrict the exact shortest-path diagram at each cut and sum predecessor counts. This forces the original $X$. A violation addressed on this side would have to remain covered there, because no removal on the other side could still be spent on it. Hence all six edits act on $Y$.

For each remaining defect try every consecutive subinterval of its current run covering **all** its conflicting dates. A disconnected requirement spanning a gap is infeasible. A proposed new label must be legal and absent on the interval. Any new violation must involve a still available name. Recurse on the actual schedule and remaining names, checking the bill at every step. This includes extending a run through a previous change. At the end require nesting and bill 38. Separate solutions by their literal substitutions, since adjacent swaps preserve them.

Precisely three scripts up to permutation occur through reserve 16. The intervals and removed labels are those above. The three lists of inserted labels are $(5,5,23,23,61,61)$, $(5,5,25,25,61,61)$ and $(5,5,25,61,25,25)$. The last two reach different schedules. On 27–34 they restore the same set of labels through different assignments, then on 35–36 the second adds 61 while the third adds 25.

| Reserve | First | Second | Third | All orders |
|---:|---|---|---|---:|
| 13 | 0 | 0 | 6 + 12 | 18 |
| 14 | 48 + 48 + 48 | 48 + 48 + 48 | 140 | 428 |
| 15 | 432 | 432 | 222 | 1,086 |
| 16 | 720 | 720 | 400 | 1,840 |

All three at reserve 14 have fifteen swappable pairs. The third is connected. Choosing a destination can therefore change the obstruction even when the length and pairwise observations agree.

The initial search on 67 archived optimum pairs generated 203 pairs of two consecutive changes with the desired two-step price shape. None passed the more restrictive test for three temporally disjoint groups with equal fees, individual nesting and distinct labels on one end of the substitutions. The successful construction changes the starting pair and permits overlapping intervals. It uses ordinary fixed fees between one and seven on available labels.

## A stronger example with free choice of destination

[Second tariff](fiftyseven/uniqueprice.py) · [All shortest repairs](../artifacts/campaign57/uniqueprice.json)

Keep the very same start, allowed moves and program. Pay the sum of two fee schedules. To choose the second, impose a strict price penalty for replacing 23 by 25 while retaining optimality of the old nested pair. Both endpoints must be optimal for each summand to be optimal for the sum, since the two known schedules minimize each summand on the corresponding side. We also verified optimality directly with the summed integer tariff. Available label prices now range from two to thirteen.

The two optima are 83 and 63, with 6,672 and 1,064 schedules. Again the larger side has only one possible optimum if restricted to the six available additions. On the smaller side the three price contributions begin at 7, 8 and 5. Each rises by **two** on its first edit and drops to zero on completion.

Run the full six-defect recursion again with a free nested optimal destination. At reserves 20 and 21 there is no six-step repair. At 22 and 23 the only six-step repairs to **any** nested optimum are precisely the 144 permutations of the first list above. At 24 and 25 there are 432, at 26 all 720. Through these budgets no other substitution list occurs. Thus at reserve 22 all shortest repairs in the entire problem have three components of size 48 and every pair can swap. No named endpoint, hidden read or concatenation of copies is needed. The failure at reserve 21 is a length-six exclusion only.
