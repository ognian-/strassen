# One angular policy against both orders and both orientations

[Prediction](campaign64_choicesforecast.md) · [Earlier separate fits](campaign63_choicesorders.md) · [Protocol-specific instruments](sixtyfour/choicesguard.py) and [all bills](../artifacts/campaign64/choicesguard.json) · [Shared instruments](sixtyfour/choicescommon.py) and [all bills](../artifacts/campaign64/choicescommon.json)

The decision whether to buy a sign reverses when we also require one common fit of the twelve actions. With separate fits of those actions the best single no-pilot rule costs **1,563** against the worst training panel. Every pilot rule costs at least **1,583**. Pooling the fits makes the no-pilot cost 1,604 and the best pilot cost **1,599**. The second gain does not persist in the held or exceptional panels.

Keep the two clades, five bins, two orientations and the external supplied and even-first orders. In each bin exchange the first two actual tags as the alternative instrument order, preserving the identical remaining multiset. The first pilot is bought at one fixed position, including a possible blank. Its value alone sets the subsequent instrument order and whether and where to buy a second response in the other clade. The action index may depend on both replies. The sequence of pilot positions is interpreted in the original external protocol. Charge each purchase, blank or otherwise, and use the original loss and rent seven. No public sign, orientation or order selects which rule to run.

Both experiments use a single decision rule against **four** training panels of 64 charts each. In the first the action *index* has common meaning but its [tag model](fiftyeight/choicesreuse.py) is fitted separately within each public external protocol. In the second, even those models are fitted once on pooled left-clade training charts, retaining both orientation-specific and joint alternatives within the menu. The orders of the two purchased tags are still physically different choices. All training is complete before opening the eight held and two exceptional layouts.

## Exact selection

Keep one four-dimensional vector of bills for each possible action in each response cell. Sum possibilities for different second replies after fixing a single order and a common second position or a stop at the current first reply. Retain all coordinatewise undominated sums. Union these choices across the permitted stop and continuation decisions. Sum again across first responses. No future branch sees which dominated choice produced an earlier vector, so this deletion preserves the training optimum. Keep a witness at equality. For larger sets a sorted sweep on the first coordinate stores prefix minima of the fourth on the rank grid of the two central coordinates. A further exact cutoff adds the separate coordinate lower bounds on unfinished cells before comparing with a known feasible maximum. The initial unpruned calculation was stopped for duration. The optimized one finished all panels.

Minimize the largest component, then the total training sum and the recorded deterministic plan order. Each table entry gives **worst training / worst held / worst exceptional**. The maximizing panel may differ by column. Both pilot columns permit a conditional second purchase.

| Fit | First clade | Fixed original | Fixed exchanged | Choose order |
|---|---|---|---|---|
| Separate | First | 1615 / 611 / 210 | 1608 / 688 / 160 | 1600 / 611 / 158 |
| Separate | Second | 1602 / 610 / 156 | 1585 / 643 / 156 | 1583 / 570 / 156 |
| Common | First | 1620 / 476 / 170 | 1613 / 564 / 168 | 1608 / 434 / 168 |
| Common | Second | 1610 / 533 / 172 | 1602 / 565 / 168 | 1599 / 567 / 168 |

With no pilot the training winners use the exchanged order and action 3 in both cases. Their bills are 1563 / 672 / 154 and 1604 / 549 / 164. The original order costs 1573 / 593 / 154 and 1637 / 503 / 164. All plans encounter only trained responses. The archives include the one-pilot restrictions and counts of blanks, extra purchases and order changes.

Both selective training winners first buy **15**. A blank buys position **4** and retains the original instrument order. In the separate fit every other reply switches order, whereas in the common fit a positive reply keeps it. Thus the same first coordinate and the same additional purchase do not determine the action. That observation returns to [the reservation experiment](campaign64_choicesstock.md). There the optimal initial acquisition is the same on every parent attachment, but declaring that one right is available instead changes how much of the parent structure must be retained. Here the analogue of that conditional test is whether the instrument itself may keep separate response fits. No conclusion about population performance follows from the training minimax value.
