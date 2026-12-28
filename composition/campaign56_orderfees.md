# All fifteen pairs swap and three compiler orders stay disconnected

[Predictions](fiftysix/strips_plan.md) · [LV classes](campaign55_editsquare.md) · [Verifier](fiftysix/orderfees.py) · [Schedules](../artifacts/campaign56/orderfees.json) · [All masks](../test_composition56_orderfees.py)

The pair criterion fails on an actual program after allowing a nested destination with excess three. At reserve four all fifteen pairs of six named changes can swap somewhere. **Exactly three components remain.** On three sequential executions with a common reserve this can occur even for a shortest repair. No read is needed. Conversely, an intermediate read brings back exactly the same obstruction at reserve six, where all orders otherwise connect.

## First an additional temporary label

On draw 3 of program 1874 at capacity 13, take the fifth split set in [the LV archive](../artifacts/campaign55/editsquare.json), ordered as recorded. At reserve one the two orders are isolated. Each of changes 0 and 1 is frozen against each of 2, 3 and 4. On the second side replace absent label 48 by 28 over dates 5 through 8 and undo this substitution, retaining both names. With these two extra moves and the same endpoint, 42 orders are legal in components of sizes 1, 6 and 35. All three comparisons involving 1 now change across actual swaps. The three involving 0 remain frozen. This illustrates the weaker condition of releasing some comparisons at a higher edit count.

## Removing every frozen pair

Use the nested optimal endpoint of the LIV test on program 1874, capacity 12, draw 6, as the new initial pair. On side 13 replace absent label 14 by 3 over dates 2–4, 14 by 48 over 6–8 and 50 by 48 over 10–12. Mark the first date of each interval and the remaining dates as two separate edits. Keep the sum of the two excesses bounded by four. Both initial and final schedules are nested.

Each original run costs one. Each replacement run costs two. Changing a single part leaves some of the first label, so the excess of one two-edit group as a function of its subset is
\[
E(\varnothing)=0,\qquad E(\{a\})=E(\{b\})=2,\qquad E(\{a,b\})=1.
\]
The three groups contribute independently. The [test](../test_composition56_orderfees.py) checks this formula and nesting at every one of the 64 subsets on both examples.

At four edits, either exactly two groups are complete or the fee is five, above the reserve. Thus the last two edits form one group. Conversely any such order works. Among the first four edits at most two groups have begun, and the fifth raises the fee to four. A swap cannot change the identity of the last group. All \(4!2!=48\) orders with that group last are connected. Every chosen pair can be placed in the freely permutable first four by choosing a group disjoint from the pair to finish last. The unordered pair of final names determines the class. This is the time reversal of the prefix test from [word 539](campaign56_thirdloan.md).

At reserve five the 432 legal orders form one component, as checked by all adjacent swaps. At six all 720 orders work. Asking at cut four for excess exactly two recovers the original 144 and their three classes. This gives a price observation with an independently verifiable effect on reachability.

## Making the six changes shortest

The single program permits the two parts to be combined. For a shortest-path example use **three copies** of the LIV nested optimal schedules on program 1874, capacity 12, draw 7, with the original empty terminal cuts between them. Bills add and the reserve is shared. In each copy on side 12 change label 8 to 35 over dates 31–32 and label 14 to 35 over 33–35. The two original runs cost one each and the replacement costs three. This gives the same excess table and the same component count. A single substitution cannot remove two different original labels and no substitution can pass a mandatory empty cut. Six edits are therefore necessary to this prescribed nested target. Reserve four is necessary for a six-edit solution by the price at the fifth step.

The endpoint excess and the use of sequential copies in the shortest example are material. This supplies a failure under relaxation of the old endpoint hypotheses. The original 69 fixed shortest-path tests and their frozen comparisons stand.
