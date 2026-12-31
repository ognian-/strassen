# LIX · Can a second loan cross the next fixed date?

[Earlier population](campaign58_choices.md#sequential-payments-and-actual-double-openings-on-538) · [Prediction](fiftynine/participants.md#closing-a-physical-loop-on-word-538) · [Directed graph](fiftynine/_visits.cpp) · [Signed reconstruction](fiftynine/visits.py) · [Archive](../artifacts/campaign59/visits.json) · [Tests](../test_composition59_visits.py)

Two exterior midpoints can be owed simultaneously. A word with just one unpaid **signed pair** at a time outside the original alphabet has an exact price of 65 joins in LVIII. Here ask about one exception at a marked visit. What distinguishes a locally legal move, a reversible demonstration from an installed program and a legal directed completion?

Use the same stock law as [the loop study](campaign59_loops.md), with all 16 fixed calls, the first compulsory opening and automatic progress after each auxiliary action. For the approach and the return use all 630 labels with at most one exterior label of nonzero balance at a time. This is the stricter LVIII law, recording its multiplicity and sign. Old balances need only clear at the end. On reaching an exterior loan $x$, allow the full physical opening rule for a second exterior loan $y$. For the first experiment immediately reverse this single move. Require the exact final inventory, no loans and all pair balances zero.

## Changing the path changes the attainable pairs

The LVIII graph has 119,187 vertices and 437,588 arcs. The 150 ordered pairs $(x,y)$ occur at 1,218 distinct combinations of initial vertex and prescribed second opening. None advances the date on opening. Every immediate reversal restores its initial state. Breadth-first traversal gives the following counts.

|Requirement before and after the exception|Occurrences|Ordered pairs|
|---|---:|---:|
|Locally executable|1,218|150|
|Reversible detour from the 130-action program|402|55|
|Reversible detour from the 412-action program|413|55|
|Any directed path to the physical terminal with exterior balance zero|417|56|
|Also require every old pair balance zero|417|56|

The two sets of 55 pairs coincide. Keeping the original anchor alone loses precisely $(3282745,3163667)$. At date eight use operands 181779 and 2164243. Vertices 8581 and 9693 work. Vertex 30325 with the same pair at the same date fails even the directed terminal test. Thus even both names, the date and the local operands together miss the distinction. The other 94 ordered pairs have no nominal suffix under this exception and return law.

To certify the last row, attach a shortest reversible path and its literal inverse where possible. That covers 413 occurrences by the union of both anchors. At four vertices no such detour exists. Use shortest directed paths to and from the vertex, then take reversible components on this route. At the first appearance of each, collect closed walks from a spanning tree and the remaining edges. Each walk and its inverse are legal, restore the same physical state and have opposite pair counts. Solve the integer equation cancelling the route's signed residual by [unimodular elimination](fiftynine/_dated.py). Insert the indicated actual walks and replay from the beginning. An integral solution here is sufficient, and no completeness assumption on the chosen route is required. The four programs before inserting the demonstrated pair of actions have lengths 1,804 twice and 1,784 twice. These are witnesses, with considerable scope for shortening.

## Carrying the second result

As a control move the immediate repayment in each of the 417 exhibited programs to just before the first auxiliary action at a later fixed date. Also try moving the first repayment in both orders if available. Require $y$ to remain owed until then. No such literal delay works. The control keeps the rest of the exhibited program intact.

Now after the second opening allow arbitrary old actions and at most one literal reversal of the tagged first opening. Require $y$ still owed, stop at the first increase in fixed date and try to reverse the second opening there. Resume the strict law on the resulting state. The two exterior midpoints are never manipulated by old actions. The physical guards and the fixed calls still apply.

For each of the 1,218 starts we can retain just the physical state until that stopping time. The tagged first reversal is distinguished by whether $x$ is still owed. Ignoring old pair balances is valid for an exclusion. For existence put them back and verify a whole program. There are 73,334 visited states counted separately by start, at most 449 per start. Of the original starts 278 (33 ordered pairs) can carry $y$ to a change, and 214 can keep both until then.

|At the change|Distinct states summed over starts|Can reverse $y$|Then have a physical suffix under the strict law|
|---|---:|---:|---:|
|First result paid|597|595|60|
|Both results still owed|214|214|0|

All 809 possible reversals return to the strict graph. The 60 successful continuations represent **12 starts**, five choices each. On one choice per start the same integral construction and full replay succeed. This proves sharpness for the set of starts. Every success carries $3278777$ through the advance from date six to date eight, with operands 1183801 and 3277113. The first result is 34323, 214547 or 772627. It has to be paid by the date change. The archived 12 programs include the crossing itself, with lengths 1,540 to 2,132.

Observe the first result and its deadline while hiding the inventory. Keeping both actually reaches a date change in 214 cases. **All** of those apparent options disappear as soon as the successor is required to admit even the projected physical suffix. In the reverse direction, all twelve projected starts passing that test admit exact payments. Changing the allowed actions between opening and repayment, or delaying the latter past the first change, defines a different problem. This does not exclude programs below 65 under more general overlap.

An exploratory search over joined path segments had lost parallel edges when a fixed date was revisited. The archived construction keeps each actual insertion point and tests its signed replay. A separate attempt allowing at most one physical exterior loan without serial balance control stopped at a three-million-state budget and did not decide a minimum. The directed tests here concern a specified double opening.
