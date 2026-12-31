# Can an optimal flag be corrected in place?

[Predictions](sixty/rewriting.md) · [72 addresses and six reserves](campaign60_upgrade.md) · [Try two dates](context/driver/warning.html) · [Code](sixty/rewriting.py) · [Tables](../artifacts/campaign60/rewriting.json) · [Independent check](../test_composition60_rewriting.py)

Two installations have exactly the same penalty for keeping an early bit. On both, **a single exceptional rewrite buys nothing**. The second rewrite already saves two purchases. The third saves two more. They part company on the third *date*, and even earlier if the commitment was physical.

Give each of the 72 original loss addresses weight one. The observer knows which instrument has just failed, and reports a sequence of one, two, then three bits about the same failure. At each date a buyer might have to act immediately and buy enough of the six specified supplements to survive a second failure. Evaluate all three emergency plans. Only one date is exercised. Each decoder uses just the **current** bits, so erasing a bit also removes its value from the buyer's memory. A write to any older bit costs one. Sum purchases, edits and numbers of affected addresses separately.

| Quantity | FIRST | ADVANCED |
|---|---:|---:|
| Minimum purchase bills if the three reports are independent | 397, 371, 347 | 392, 366, 345 |
| Number of optimal sets of physical actions | 1, 3, 6 | 1, 1, 1 |
| Excess on date two if the best first bit can change on at most 0, 1, 2, 3, 4 addresses | 5, 5, 3, 1, 0 | 5, 5, 3, 1, 0 |
| New purchases needed on date two if the optimal date-one stock is already on hand | 4 | 3 |
| Minimum total edited bits for three independently optimal bills | 10 | 11 |
| Minimum number of distinct addresses with any edit, same requirement | 10 | 11 |

The forecast of different edit counts at the second date failed. A hardware comparison catches the difference. Keep the date-one optimal purchases on hand and ask for an optimal date-two plan, allowing free rewrites for this control. Each optimal early plan buys either everything or all but one specific item. For each optimal second menu and each address ask whether some cheapest allowed action is contained in the stock already bought. The addresses where all such inclusions fail cost one new purchase each. This also proves that an extra copy of the specific omitted item, available to the buyer regardless of address, suffices if one can afford it. The comparison charges only the additional purchase. Counting the whole advance stock would change the total. These four or three purchases have a different cause from the first four writes.

## A general test for keeping a prefix

Freeze an optimal set of physical actions at each date. For a history $h$, let $V_j(h)$ be the set of cheapest feasible actions in the set for date $j$. When decisions are alternative stopping times, the independently optimal total is attainable exactly when each history can choose a message path whose labels lie in $V_j(h)$ at **every** date. Indeed using anything more expensive for even one history raises that date's bill, since no other history can improve below its own minimum on the same list. For a fixed assignment of actions to bit strings, attach to each edge from string $x$ to string $y$ the Hamming distance from $x$ to the old positions of $y$. Prune by the sets $V_j(h)$ and take the shortest path for each history. Their sum is the minimum rewrite price. Counting histories with no surviving zero-cost path gives the minimum number of addresses affected. Both numbers can still depend on the assignment of actions to strings.

For immutable reports use the same test backwards. A subtree covers the union of its children's address sets intersected with the address set accepting its root label. Only inclusion-maximal sets of coverage need be kept. This gives a precise return to [a seat chosen before a continuation](campaign60_walkcellsseats.md). When a seat is actually occupied, the admissible suffixes must be computed with that seat imposed. Checking just the projected sets of optimal actions can then be too generous.

In this experiment mask 63 must occur on every date. Enumerate the other physical masks by the union of their one-unit and two-unit savings. All three optima strictly improve on one fewer action, making every code necessary at each date. For the two-date excess curve keep all late actions including duplicates. After fixing them, compare the cost of the best action below the original bit with the best under its complement at each address. Switch infeasible originals first and then take the largest positive savings. The independent test checks the curve over all pairs of pairs of actions with 63 present.

For the three-date minima normalize the first bit of 63 at the first date to zero by complementing that bit everywhere. Try all permutations of the four second-date labels up to a global complement of the second bit. For the last date, siblings share a prefix and only the old positions are charged. There are $8!/2^4=2520$ assignments. For each price threshold, unite the addresses admitting a path at or below it. Zero through two suffice because there are only three older bit positions in total. The sum of the three complement sizes gives the total edits. The [archive](../artifacts/campaign60/rewriting.json) gives both optimal labelings and the [test](../test_composition60_rewriting.py) reconstructs the paths by direct enumeration.

## A suffix instead of a rewrite

Keep only two, four and eight **distinct** optimal actions respectively, but permit additional message strings with repeated actions. Allow up to $g$ possible suffixes at the second date per first bit, then $h$ per received second report. The exact nondominated pairs for matching all three individual bills with no writes to the original positions are

| FIRST | ADVANCED |
|---|---|
| $(5,1),(3,2)$ | $(6,1),(4,2),(3,3)$ |

Thus $(3,2)$ passes on the first installation and fails on the advanced one, even though a ternary suffix suffices for the first two dates on both.

For each choice of optimal sets and terminal cap $h$, list each possible second action paired with each selection of $h$ final actions. Compute its coverage by the backward test. On each first-bit class solve the resulting set cover by branching on an uncovered address. The larger minimum is the required second alphabet. Try all optimal sets jointly. A first branch always needs at least three choices in the worst case even with unrestricted final capacity, by the two-date obstruction. This certifies the stopping rule. None of these prices grants a free indication that a write occurred. Such a flag would itself carry information.
