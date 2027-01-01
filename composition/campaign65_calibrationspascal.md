# LXV · Three disjoint purchase tests after four

[Original fee question](campaign64_calibrationspascal.md) · [Path and cohort calculation](sixtyfive/calibrationsstock.py) · [Supported assignments](../artifacts/campaign65/calibrationsstock.json) · [Checks](../test_composition65_calibrations.py)

Keep all twelve files, all 1,326 pairs and the physical byte and sweep contracts of LXIV. With any positive fee per stock setting, where can five be made strictly optimal? Combining the two ranges, on $[2,48]$ exactly at
$$
     (32/13,48)\ \setminus\ \{60/19,\ 22/5,\ 383/70\}.
$$
The fee may depend on the sweep price. Thus every interior puncture really can be explained by **two disjoint upgrades**. The second new case needs a coupled reassignment *within* one upgrade. The proof gives existence of such explanations, without excluding other tied plans.

## Witnesses on both sides

Let $s=p-4$ and number files and pairs from zero. At each contact use the indicated four-stock assignment, then the better of the two changes at five, then both at six. All four combinations meet their respective envelopes at the contact. The two five-stock choices follow opposite sides of the contact at the interior ones.

| $p$ | Four-stock assignment | One change and saving | Other change and saving | Common fee |
|---|---|---|---|---|
| $22/5$ | 23,23,23,23,23,34,43,43,34,43,285,285 | 9 to 41, $64+2s$ | 5 to 137, $56+22s$ | $324/5$ |
| $383/70$ | 23,23,42,23,23,137,40,40,40,42,42,42 | 2 to 23, 9 and 10 to 92, 11 to 196, $416-245s$ | 8 to 34, $4+35s$ | $111/2$ |
| $48$ | 49,40,49,328,443,443,40,40,49,328,49,328 | 3 to 78, 9 and 11 to 144, $328$ | 0,2,8 to 50 and 10 to 417, $196+3s$ | $328$ |

At 48 the last combination with just the second change is inferred from separability. Both old pairs are retired independently. The six-stock witness charges the sum of those two disjoint changes since each file uses its own minimizing path at fixed pair. Its marginal bill relative to five thus also prices adding the second change directly to four. This is a one-sided contact and we do not extrapolate its lines to the right.

If the savings are $a,b$, the fee width against four and six is $|a-b|$. Every other cap gives slack at each contact. This is a reverse test for the independent-upgrade mechanism. The full calculation must still certify the four combinations are competitive against *all* coupled reassignment, as it does here. At $383/70$ merely assigning isolated files to one fresh setting at a time would miss this explanation. In the first upgrade, closing pair 42 finances **two** openings.

## Verifying the intervening intervals

Use the [same physical path recursion and subset minimum](campaign64_calibrationspascal.md#complete-check-including-the-other-nine-caps) on $0\le s\le44$. Each envelope is a list of intercepts and slopes of supported lines, with strictly increasing intercepts, decreasing slopes and increasing breakpoints. To add two envelopes, walk both breakpoint lists in increasing order and add just the current lines. This works since each summand must minimize at that price. A coincident breakpoint may yield a line supported at only one point and is pruned. To minimize two lists merge them in intercept order, lower slope first on ties. Drop lines dominated at both endpoints and remove middle lines whenever the new intersection would precede or equal their entry. These operations preserve all price values. All breakpoint tests compare products of integers. The cohort endpoint shortcut still uses the **minimum of the candidate book at each of the two endpoints**.

The twelve envelopes have $34,34,41,39,39,40,40,39,48,53,54,54$ supported lines. Check each contact on the union of their breakpoint lists and intersect the linear strict fee inequalities on each open piece. The endpoint vectors agree with both independent integer tariffs of [LXIII](campaign63_calibrationspascal.md), including the fee window $(56,64)$ at four. The $568/255$ frozen contact and first strict return $32/13$ differ for the reasons given in the earlier two comparisons. At 48 equality is fatal. Above 1754 the earlier tail certificate applies. No continuous conclusion for the interval in between is used. Both traversal orders have the same prices because the stock is common and the file charges are additive. No changing offset, second installation or new surface charge is supplied here.
