# LVI · An eighth charge from one read

[Prediction](fiftysix/continuations.md) · [The five live edits](campaign56_jointread.md) · [Fixed-offer closure](campaign54_patchclosure.md) · [Crossing costs](campaign54_maskreplay.md) · [Construction](fiftysix/paidread.py) · [Full tables](../artifacts/campaign56/paidread.json) · [Checks](../test_composition56_paidread.py)

**With one disclosed list, the greatest possible interaction order is eight** under the following protocol. Use fixed marked or pooled sources, and independently enabled original offers at different addresses, legal together on every corner. Inspect the complete incoming list at a public site. A second site can then select an installed original flip from a finite menu, by any deterministic function of that list. The flip is gated by one additional independent enable bit. Execute every requested flip on exactly its own original list. Fix the two sites and the controller before the edits. Process in graph order, allowing an independent component to be visited after the observation. The maximum drops to seven with the gate permanently on. No other parties encode the current history in the message.

## Why this bound holds

On legal inputs the exact fixed-offer bill is the restriction of a polynomial of degree three by LIV. For any one original flip its marginal is thus the restriction of a polynomial of degree at most two on the other edits. Select among these marginals with indicators of the observed list. Each indicator has degree at most five by [the exact support calculation](campaign56_jointread.md), as five Boolean axes suffice for the entire read. Hence the selected marginal has degree at most seven. Its enable bit adds at most one. This remains true if unselected alternatives would have refused at some corners, because only values of the original polynomial at legal corners are needed.

For a separate control, suppose the controller chooses a new live flip **at the site of the read**, permitting the current list rather than just the original one. On an input support of size zero a registered flip is fixed. Otherwise the maxima of the second, propagated support estimate in the list certificate, for positive read sizes one through five, are respectively 5, 6, 7, 4 and 5 across the 350 component settings. This estimate propagates the read support through each affected descendant, adding incoming dependencies from outside the cone and locally enabled flips on the way. Each changed local bill depends on at most seven edits plus enable. The total is a sum, with unchanged bills retaining the fixed-offer bound. Thus the same upper bound holds in this local control. Attainment **locally** remains open. On the four exhibited five-edit sites the live menu is empty.

## The physical product

At pooled split 189 use global offers $785,809,852,909,931$. Every input combination gives a different received list. Send one if and only if that list is the thirty-second, so the bit is $S=X_1X_2X_3X_4X_5$. All 32 lists and their original-user replays are [archived](../artifacts/campaign56/jointread.json). Take the unmarked component with initial names 10854, 11319 and 11754. Denote its **local** IDs by their numbers in the [checked packet table](../artifacts/campaign54/maskreplay.json).

Here is a short test proving that these sources can be used independently. A graph child intersects all four masks of its parent with the same subset. Hence an initial quadruple $G$ can be an ancestor of $U$ only if $(G_i\mathbin{\&}U_0)_i=U$. Reconstruct the three names over every context of the [44 surviving labels](../artifacts/campaign25/rdic.json). None of the 22 quadruples with all entries allowed passes for the observed split. The same holds for the other three five-edit examples. This test is one-sided. Passing it would not prove ancestry. Since each of the five edits really changes the list when made alone, it lies in that list's component. The [ten-component decomposition](fiftyfour/_components.py) keeps every possible source and every downstream bill within disjoint pieces. Therefore the list and the three-name tariff do not interfere except through the communicated bit. Finish the read component first and visit the second in its original order, with no speculative write or repeated overlap charge.

In the second component let $Y,Z$ enable offers 6 and 36. If the controller is enabled, use offer 16 for zero and offer 12 for one. The local tariff **increments** in binary order with $Y$ low are as follows.

| $Y,Z$ | Disabled | 16 | 12 | 12 minus 16 |
|---|---:|---:|---:|---:|
|0,0|0|7|5|−2|
|1,0|6|12|13|1|
|0,1|51|58|52|−6|
|1,1|59|66|60|−6|

Add $35+\sum X_i$ to the chosen entry. The final contrast has mixed coefficient $-6-1+6-2=-3$. Consequently both the seven-edit enabled price and the eight-edit switched price have top coefficient $-3$. Every offer is on its original list throughout, the compulsory width is 44,931, and all single, pair and triple combinations used here are covered by the [physical replay](fiftyfour/maskreplay.py) of the sparse receipts. The three-name bill is never added twice. The construction is an exact response rule. It does not minimize the bill pointwise.

In this local menu, using all pairs of distinct installed representative choices at a common address and two other independent representative edits, 699 choices have nonzero top difference. Of these, 86 reverse the order of the two prices strictly, eight have unchanged contrast through the two singleton edits, and four attain the maximal absolute difference three. The latter bound concerns this particular menu. Replacing the list by the read component's scalar bill alone loses the five individual edit labels, **yet still suffices for this particular singleton test** since the top price occurs only once. To require the list information instead, trigger on any one of the five weight-one lists. Its indicator also has top coefficient one and has the same eight-way consequence. It separates histories tied at bill 36.

With the controller installed, one list inspection and one binary signal suffice. Zero signals fail when the write component knows only its own inputs and has to reproduce these prices. Hold both second edits off and compare the selected prices 7 and 5. This costs a further eight bits if the split must be named among 233. Distribution of the reference list, script storage and address naming are separate from the overlap bill.

An initial attempt to rerun an exhaustive global marginal census in one specific serial order was interrupted during host thermal throttling. The component certificate establishes sharpness allowing independent components to be scheduled. Enforcing the historic interleaving without rescheduling is a stronger open condition.
