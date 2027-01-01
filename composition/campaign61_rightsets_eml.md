# A finite alphabet forbids otherwise consistent transfers

[Study](campaign61_rightsets.md) · [Prediction log](sixtyone/rightsets.md) · [Transfers](sixtyone/rightsets_palette.py) · [Equality and reserve](sixtyone/rightsets_pressure.cpp) · [Certificates](../artifacts/campaign61/rightsets_palette.json) · [Independent replays](../test_composition61_rightsets_eml.py)

The [81 physical commitments of the 14,035 policy](campaign60_rightsets_eml.md#moving-the-81-commitments) cannot be carried into the three 14,027 placements as economically as their equality tests suggest. Even after paying the exact minimum losses for unrestricted colors **and then abandoning one more commitment**, every possible transfer fails a seven-bit register. Two of the exclusions require an additional step after counting the obligatory colors.

These are restrictions on transferring commitments. A redesign may relinquish any of them. The 63 original seven-bit names, the chosen 63 new names with their paid aliases, and the maximum paid incident cost of twelve remain fixed. A code is assigned to every physical state. The same transition on current code and literal next letter has to work at all 17,679 edges, including those after the final report.

## A successive lower bound

Identify the physical states with equal commissioned codes. Every common outgoing letter forces its destination states to agree. Iterate, retaining the union of the incident rows at every identification. Two different commissioned codes must remain distinct. This gives the old feasibility test under arbitrarily many additional colors. Uncommissioned equivalence classes can always be assigned separate codes there.

Now take an unassigned predecessor $x$ with at least one outgoing transition to a commissioned state. Try identifying it with each commissioned color in turn, including the complete successor closure. If *every* such choice identifies different commissioned colors, any solution must supply a fresh code for $x$. Give it the first available number. This is safe because the remaining uncommissioned colors are indistinguishable by any paid observation or retained prescription. Permuting these labels leaves all transitions legal. Repeat with the larger list. The argument works in any order and can be iterated even after exceeding the permitted alphabet, as a lower bound in the larger model.

Stopping the test with spare capacity says little about feasibility. Once exactly 128 labels are mandatory the only choices are among them. An unassigned class with just one consistent color must take that color. Close the resulting equation before checking the next class. An empty list is then a contradiction. Both tests inspect just a subset of the unassigned classes. This limits their power without weakening their exclusions.

## All equal-cost alternatives

Relabel the working policy by the actual paid word names and send its remaining used colors injectively to available labels as in LX. Preserve physical addresses, given by zero-based ranks among the 4,129 masks. In order, the three families add $bdel=ek$, $behl=ek$ or neither to the four shared aliases. Include all 81 offers for each. Let $d$ be the exact number of offers lost in LX with an unrestricted palette.

Every admissible set of losses must contain all the old singleton refusals and meet every old learned conflict. Enumerate *all* sets of sizes $d$ and $d+1$ meeting those conditions, even when removing another offer is redundant for that particular list. Select a shortest remaining conflict and branch on the first member paid for, forbidding every earlier member. Disjoint unmet conflicts give a lower bound on the number of remaining payments. Once no conflict is left, take every subset of the remaining eligible offers of the necessary size. Thus a previously unseen obstruction may remove a candidate, but cannot leave a valid one out. Reinsert all surviving requests and close the physical equations afresh.

| Added alias | Unlimited $d$ | Candidates at $d$ | Consistent | Least color lower bound | Candidates at $d+1$ | Consistent | Least initial bound | Seven-bit losses |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|$bdel=ek$|62|10|1|151|653|52|142|at least 64|
|$behl=ek$|60|2|2|136|241|65|131|at least 62|
|None|58|43|6|132|1,662|192|128|at least 60|

Only two cases in the final column of initial bounds stop at 128. Each starts with 124 commissioned colors. The first requires new colors at ranks $2427,2709,2795,2831$. With the register full, rank 2570 must use code 15 and rank 2580 must use 126. Then rank 2437 has no valid code. The other requires new colors at $2427,2709,2728,3421$. Rank 2570 must now use 33. Rank 2516 has no valid code. The [test](../test_composition61_rightsets_eml.py) starts from the original edges and checks every color alternative on both paths with a separate equality implementation. Neither argument holds merely by checking how many codes the original paid names used.

The archive retains each consistent family and its witnesses. The other families can be reconstructed by subtracting this list from the enumerated transversals. In each family the record also gives a smaller physical subset sufficient for a finite-alphabet exclusion by deleting dispensable prescriptions in increasing order. These subsets still admit unrestricted-color solutions by inheritance. The deletion order is a way to expose an obstruction, without a claim of minimum size.

For example, on $behl=ek$ just **nine** rank and code pairs suffice. They are

$$
(3774,36),(3804,83),(3407,35),(3402,83),(4045,16),
(3307,107),(3388,59),(3391,95),(3767,41).
$$

Their closure leaves 123 commissioned colors. Successive testing of ranks $2718,2719,2728,2737,2795,2867$ needs six further distinct labels. In particular every subset of these nine commitments, including all nine together, passes the unrestricted equality test, while retaining all nine costs at least 129 labels. On the other two assignments the same deletion procedure gives sufficient sets of twelve and ten commitments. The benchmark itself still uses exactly 128 codes and 1,224 defined updates.

## Reopening all twelve assignments

[Experiments](sixtyone/rightsets_direct.py) · [Placement](sixtyone/rightsets_direct.cpp) · [Full branch records](../artifacts/campaign61/rightsets_direct.json)

Release all transferred requests. On each [LX matching](campaign60_rightsets_eml.md#what-is-actually-priced) take the still-uncommissioned predecessors of commissioned classes. For each predecessor count the occupied colors individually admissible under exact closure. Every one has at least one candidate in the twelve fresh designs. This contrasts with the transferred cases. On the four predecessors with fewest candidates per instance, price the mandatory reserve after each choice and also after giving the predecessor its own first unused color.

Test three ways of placing the remaining classes. Choose a constrained predecessor from a priority list, favoring respectively already commissioned destinations, incoming degree or suggested names. For a tentative color estimate the impact by charging blocked predecessors among the first twelve still on the list, along with the size of the induced equalities. A second trial first unites two predecessors if they have a common letter with equal destination and a consistent identification. A third starts from just the explicit paid-color commitments in the previous eight-bit placement, dropping a suffix if the reserve test already exceeds 128. Each trial can run past the seven-bit limit. A completed trial assigns one further color to all residual classes, safe when no remaining predecessor points to an assigned class. The [physical verification](sixty/rightsets_eml.py) forgets this order, closes the explicit assignments and checks the deterministic transitions from both seeds throughout the graph, including every one of the 3,740 reporting histories.

All twelve designs improve the old attained code counts. On every design, retaining part of the previous paid-color assignments and freeing the rest reached the best trial price. The pair merger tied that price once. The numbers within a row follow the LX ledger order.

| Calendar price | LX attained | New attained | Paid commitments retained from the old placement |
|---|---|---|---|
|14,027|150,151,146|146,146,140|4 of 33, 4 of 25, 9 of 25|
|14,029|159|154|8 of 36|
|14,031|147|141|8 of 36|
|14,033|155,155,146,160,142,150,157|153,149,140,147,136,143,153|6 of 34, 6 of 36, 9 of 31, 3 of 27, 9 of 33, 3 of 35, 13 of 59|

The four-pair installation at 14,027 uses 140 codes and 1,407 defined transitions. The $behl=hk$ variant at 14,033 uses **136** and 1,403. All twelve still cost eight bits and a peak of 20. Here the retained commitments are extra equations between uncommissioned states and already-paid colors in that instance's old eight-bit placement. They differ from the 81 transfer offers. Holding **all** such equations triggers at least 129 mandatory colors on each of the twelve. The procedure shortens the list to three quarters of its previous length, rounding down, until this exclusion no longer fires. This is a sufficient test for abandoning one trial. It does not prove that the retained length is maximal or that every larger alternative subset fails.

The individual tests gave a different answer than predicted. Among 351 placements on the 48 selected predecessors, including one fresh-label option each, **none** triggered the 129 exclusion. Just three triggered any additional mandatory label. All three are at physical rank 2718. In the first design code 87 there forces two additional colors at 2707 and 2708. In the seventh design code 102 there forces two at 2779 and 2780. In the tenth that same assignment forces one at 2709. The fresh code 91 on this rank triggers no further reservation in these three tests. These are one-sided constraints. No equality of the final placement costs follows from the absence of an immediate exclusion.

The unrestricted seven-bit minimum therefore remains between 14,027 and 14,035 inclusive in the inherited fixed-incumbent model. The successful 14,035 benchmark is a full seven-bit implementation. The finite-alphabet lower bounds exclude specific families of auxiliary prescriptions. No pressure or placement failure here excludes a whole cheaper paid alias pattern.

## Returning to installations

A useful [test on the 247-host bank](campaign61_rightsets_service.md#returning-the-spare-color-test-to-the-bank) is to switch off rewriting before the next exchange. Each returning root conflicts with all 26 commissioned rows and with the other returning root. The same repeated reserve argument is sharp there. One standby covers 26 possible new outages if a single bit ordering the returning root is delivered **before installation**, and two cover all 52 without that bit. In the reverse direction, one rewritten row in that bank suggested releasing the candidate EML commitments before testing a new source. A single physical equality can force many additional destinations. The next comparison would count how many of the 81 source rows must instead be independently movable, with the original code and the replacement available at different service dates.
