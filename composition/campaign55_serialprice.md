# Campaign LV · The price of reversing a serial script

[Predictions](fiftyfive/order_forecasts.md) · [LIV models](campaign54_serial.md) · [Checker](fiftyfive/serialprice.py) · [Exact data](../artifacts/campaign55/serialprice.json)

For the displayed cubic block schedules the threshold at which **all internal orders connect falls from the sufficient 28 to the sharp 21**. Below that price we get a complete criterion. With a fixed evaluation count there is a second effect. A pair of left blocks whose unpriced crossing needs 36 can require **38** even with completely arbitrary intermediate instruction orders. Which evaluation one buys matters.

Use the $57m$ cubic presentation and the split endpoint semantics of [LIV](campaign54_serial.md). A retained product costs one from its first write through the cut before its second. Repeating the evaluation costs one extra multiplication and removes that entire obligation. Count live partial sums and these registers at cuts. A move relocates one instruction or toggles one payment. All calls retain their specified operands. At each end of an edge every nonzero output assigned there must be written, even for equal support masks. The two eager orders and deferral give the same physical family. Width-four issued groups on the earlier graph are [a different calculation](campaign55_pairwindow.md).

## One split on the 48-edge torus

Index edges from zero in [the joint instance](../artifacts/campaign54/cubics.json). Allow at most one split at the chosen edge. These are exact over all instruction interleavings.

| Edges | Retain once | Repeat once |
|---|---:|---:|
| 23, 29, 41, 47 | 24 | 23 |
| 5, 6, 10, 11, 17, 22, 27, 30, 35 | 25 | 24 |
| Other 35 | 25 | 25 |

The [two-cut table](campaign54_ports.md#two-local-bounds) still applies at the left vertex. At the affected right vertex, for a given status of left calls minimize its local table over both possible right statuses of the split edge. Charge a mismatch by one for retention or zero for a fresh evaluation. Use this relaxed charge at the left events. Here all 96 prices already follow without the extra interval test, which we also ran. The witness search uses one right preparation per vertex and a freely placed remote write. For every strict saving the archive supplies the entire command word. The physical replay checks the original tensor at 2,737 writes with 2,736 or 2,737 evaluations. The joint order suffices at the unchanged price. The control run repeats the third-projection calculations and joint cube and torus schedules, including the eager orders.

## Complete classification with unrestricted temporary payments

Take any two displayed endpoints from [the block construction](campaign54_serial.md#exact-criterion-for-the-displayed-block-schedules), requiring that both fit the cap. The test is the maximum of the following applicable bounds, or zero for an empty list.

| Test | Necessary peak |
|---|---:|
| A left block changes its first private port | 21 |
| A right block reverses | 21 |
| A pair of blocks exchanges order | 32 for two right, 34 for one of each, 36 for two left |

In particular the early or late singleton flag at the left is free once the endpoint cap fits. Identical local masks are matched in order of occurrence, with a separate role for the marked writes. The pair thresholds and their proof by a path integral are [the earlier ones](campaign54_serial.md#a-general-serial-obstruction). Pay temporarily for every split before changing a script and restore the target payments after reaching the final word. These edits are monotone on the relevant endpoint bills. With no intervening retention charges one can work independently on each block and then pass adjacent blocks across each other. Necessity follows by projection even if the intermediate permutations abandon all block structure. Moving a letter across any number of others can be expanded into adjacent swaps using only prefix sets from the two endpoint permutations.

### An obstruction on eight left calls

Use the left order with first private 1 and late singleton. Keep only the zero-based positions

$$
5,6,9,14,56,73,74,85.
$$

All eight masks occur uniquely in that script. Deleting any other writes cannot increase the projected cut load. With cap 20 the component of the original restricted word under adjacent swaps has 2,784 permutations and excludes the private-port exchange. This is a finite connectivity proof on eight letters. The queue tries all seven swaps at every visited permutation and accepts a neighbor exactly when every cut fits. Switching only the singleton date has an 18-route on either side, so this one obstruction covers every change of first private.

For the upper bound [the four intermediate lists](../artifacts/campaign55/serialprice.json) start by separating the coordinates in the masks repeating hexadecimal 333 and ccc in each 12-bit port. Reorder the final high-bit group before moving it past the second private and then the low-bit group. The path reaches a script where the two private marks are adjacent. Its private-port image connects across that middle and returns by symmetry. Each stored route moves the indicated target heads in order and the rest of the target from its tail. For the four transitions use 0, 0, 0, 43 heads respectively and then zero to reach the mirrored list. The attained peaks are 18, 21, 21, 21 and 20. The forecast of an obstruction reaching 24 fails.

### A second crossing hidden inside a right block

In the forward right script remove positions 35, 37 and 48. Each remaining call belongs wholly to one of the two bit families above, giving groups of sizes 42 and 39. The separate minimum widths are 12 and 9. To verify a rejected cap, store the union $X$ of already introduced bits, drain all calls supported within $X$, then try each remaining introduction. Early drains are safe since they introduce no bit and can only shorten the future. At the instant after an introduction count all *other* newly contained calls as still pending. At 11 and 8 the respective searches exhaust 3,763 and 1,173 unions. Both next widths have positive lists in the archive.

The endpoints can each be sorted into opposite block orders of these two groups below 21, at peak 18, even with the three omitted calls placed in between. The serial obstruction therefore applies to the actual endpoints. To lift the price, restore the three calls inside the first group with 35 first and 48 last. The [chosen second order](../artifacts/campaign55/serialprice.json) holds width nine through this middle with the high bits of 35 on the past side and those of 48 on the future side. The two outer cuts may use more on those bits because the first group then costs zero on its low bits. The full crossing reaches 21. The two approaches use zero and 68 target heads, peaking at 16 and 20. This proves sharpness with all three bridging calls and the actual multiplicities.

## When the payment set is frozen

Take the first pair in each of two archived attaining orders on the torus. In the 16-purchase order the initial left 15 and right 12 have the predicted crossing threshold 34. Their two endpoint prices are 18 and 20. In the zero-purchase order, **left 15 and left 12** first look like a 36 crossing. Both endpoint prices are 23. The two disjoint cycles of edge numbers below change the answer.

$$
(46,17,16,11,10,29,28,47),\qquad (37,44,43,38).
$$

Each starts and ends at the two private ports of its distinguished left vertex. Whenever one private has issued and the other has not, the cycle must pay at least one unit elsewhere unless some edge there is purchased. Indeed if all other vertices on the cycle have zero local charge their three marks agree in status by the local table. If there are also no waiting registers and no purchases the statuses propagate all the way around, a contradiction. The cycles are vertex-disjoint. Consequently one can add the cut of the two private calls to each local width, subtracting at most one per cycle with a purchase. This additional term is itself a submodular cut. The modified left width is 19. At the first private the earlier two-cut bound forces either at least 20 immediately before or at least 18 immediately after, where the cycle term adds one. The displayed script attains 19.

Apply the serial obstruction to these two modified widths. With at most $b$ temporary purchases it gives $38-\min(b,2)$, even if the purchases move during the path. More precisely subtract only for the cycles that can be touched simultaneously.

| Fixed purchases in direct crossing | Minimum | Cut positions on the grid, one example |
|---|---:|---|
| None | 38 | 74, 74 |
| Edge 0 outside both cycles | 38 | 74, 74 |
| Edge 46 | 37 | 74, 74 |
| Edges 46 and 37 | 36 | 74, 74 |

The upper certificates pass the first two blocks directly across one another. Each pair of prefixes occurs on this grid. The checker adds partial sums and the symmetric difference of the unpaid edge sets and verifies both whole schedules. Starting and ending at zero purchases, one temporary reevaluation removes one unit and two remove both. Starting and ending with edge 0 paid, allowing a different payment at the same budget also reduces the threshold by one. Remove 0 first, add 46, cross, then reverse the payment changes. Thus a single spare register at 36 suffices exactly with one well-placed purchase. The classification for arbitrary external payment sets remains open.
