# LVI · When a third block makes two private cycles unnecessary

[Forecast](fiftysix/fee_predictions.md) · [Data](../artifacts/campaign56/toruslocks.json) · [Solver](fiftysix/toruslocks.py) · [Reduced right test](fiftysix/_muteport.cpp) · [Independent grids](../test_composition56_toruslocks.py)

For each of the **496** pairs take those two blocks to be first, with all other blocks in their old order from the [zero-purchase torus](../artifacts/campaign54/gapprices.json). Compare this order to the one with the two blocks exchanged. Keep the original internal scripts at both ends. Allow arbitrary intermediate permutations of individual instructions, a single relocation or single payment edit per step, and at most $b$ simultaneous reevaluations. Both endpoints retain all registers. Count live sums and registers at cuts as in [LIV](campaign54_serial.md). A relocation may be expanded into adjacent swaps at the same cap since each intervening prefix set occurs at one end or the other.

| Pair | Number | Sharp peak |
|---|---:|---:|
| Right, right | 120 | 32 |
| Left, right | 256 | $35-\min(b,1)$ |
| Left, left | 120 | $38-\min(b,2)$ |

**The two disjoint private cycles from LV exist on exactly 108 of the 120 left pairs. All twelve exceptions have the same prices.** In each exception a common private neighbor prevents disjointness. A local cut with both first privates served there can appear to need just one register. The search misses a date constraint. The third left event locks the right observations until it is too late. This refutes the predicted price exception.

Fixed placement matters too. If just one specified edge may be purchased, then for a mixed pair either private edge of the left member saves one and no other edge does. For 119 left pairs precisely their four private edges work. For left 12 and left 15, **17 and 43 also work**. They require extra changes of order. Neither works in the direct grid with the suffix fixed.

## Actual crossing bills

Write $P$ for the earlier whole blocks and $D$ for the symmetric difference of their incident edge sets. At a left vertex the central segment has one private mark issued and the singleton may be issued or pending. All four choices are available. At a right vertex the central segment has either no marks issued or all three. For choices $U,V$ on the two crossing blocks and purchase set $B$, the direct crossing costs
\[
  w_1+w_2+\big|(D\triangle U\triangle V)\setminus B\big|,
  \qquad w_L=18,\quad w_R=16 .
\]
Indeed each local peak occurs with the indicated marks. For any other segment its local maximum falls by at least the number of differing marks. This covers any change in registers. Moving the blocks through one another by adjacent swaps visits all pairs of local cut positions. The tests replay the products and compute maxima over the entire grids. Each crossing has an immediate certificate for every budget by purchasing any $b$ of the displayed mismatches or all of them if fewer.

To use the best central segments, first switch to the chosen local scripts, then restore the target scripts after the crossing. [The LV changes](campaign55_serialprice.md#complete-classification-with-unrestricted-temporary-payments) need local peak at most 21. At most three incident statuses can add cost beyond the waiting set at block entry. At the head this fits even for the detours below, which use only the first four blocks. In the original order entry loads are at most seven, so switching also fits at 32 there. For the altered adjacent order one can bound entry by seven plus at most one extra star of three. Within a switched block in the second position, bound instead by the waiting set on **exit** plus three. Both outside boundaries are unchanged. Untouched blocks retain their endpoint prices. The largest initial or final peak over all head pairs is 29.

For both families of experiments, obtaining the threshold $H$ with zero payments suffices for the unrestricted temporary tariff. Erasing all purchases from any path increases its peak by at most $b$. The [two-block integral](campaign54_serial.md#a-general-serial-obstruction) also gives the independent floor $w_1+w_2$. Our direct crossings attain $\max(H-b,w_1+w_2)$.

## Two ways of recording progress

Track the order of the first private calls at left vertices. Before the first private the local load is at least 20 or after it at least 18 by the [two-cut table](campaign54_ports.md#two-local-bounds). Keep the charge 18 and use the register demand **after** it. This costs at most one in a comparison with the before cut. When two such first calls exchange, choose the expensive side of each independently among the four corners. This gives 36 with both after statuses. Rounding other left stars to all issued or all pending according to first-private order is safe. Every partially marked such star costs at least ten while rounding alters at most three registers.

Let $\mu$ count right vertices with both served and pending unpaid left incidences. Minimize over the central-segment choices of the distinguished left vertices. Every right vertex must cover its contribution to $\mu$ by a live bit or wait. Thus an exchange of left first events is possible only at $36+\mu$ or above. This is a necessary swap test throughout the projected order. It costs nothing in the projection to change other instructions.

To handle right progress **erase the common mark bit 1024 everywhere on a right vertex**. The resulting cut cost remains submodular with minimum ordering width **16**. The displayed orders give the upper bound. The [introducing search](fiftyfour/rightgaps.cpp) rejects 15 after 3,379,730 reachable unions, now including all 84 occurrences. A product contained in the introduced union may drain early. The test charges the instant after each introduction before any further drains. The compressed index remains injective because the erased coordinate now leaves just two binary digits in that triple.

Label each right prefix 0 in the component of empty among sets of erased load below 16, 2 in other low components and 1 at load at least 16. The graph on sets permits single toggles. Empty and full are in different low components by the [submodular argument](campaign54_serial.md#a-general-serial-obstruction). Every high marker contributes at least 16 **in addition to** its mixed fee. When its own marks split the omitted bit is live. Otherwise a mixed demand pays a wait.

A low marker can be charged as if its actual marks were all pending at label 0 or all issued at label 2. To see this, compare actual live load with the number of issued marks. The only possible strict shortfalls are at mask 6 below two and mask 7 below three. For every set of that many possible live bits, propagate from the issued marks. A past bit outside the live set forces every incident product into the past too. At mask 6 at most one erased-coordinate support bit can remain among unforced products, at mask 7 at most two. Every larger prefix is therefore low and connects to full. By reversing time, a shortfall against the number pending forces the empty component. In the other cases the local charge covers replacing the actual marks by the stated uniform status. This proof includes the cases where the right prefix will be extended before the next observation.

## What cannot move at the third event

Observe each right label at the first private of the third left block. While the first three left events keep their order and position, these observed prefixes change by at most one right instruction per adjacent swap. They start empty when the suffix begins with a left block. For the first high right marker at that event, the two full preceding stars and at least one mark of the third give at least seven issued incidences. Besides $18+16$, at least four of these are outside the high right star, still charged at their empty-side labels. This costs at least 38. One can sharpen the test by adding the mixed fee on the high star. The [panel](../artifacts/campaign56/toruslocks.json) gives first bounds 38, 39, 40 and 41 on respectively 3, 2, 78 and 36 pairs.

First try cap 37 without buying anything. Then allow just one purchase off the four private edges. For the latter case the first-high bound 38 alone could drop to 37. In the three tight cases the refined calculation has to be retained. At an attempted first exchange involving the third event with its predecessor or successor, at least five incidences face empty-side markers besides the two local peaks. At an exchange of the leading two events both first privates face these markers as well. If the earlier right prefixes cost less than the number of their issued marks, the propagation test would already force the full side at the third event. Thus even a prior cut must pay both unpaid private demands.

For a fixed purchase the first-high test counts only unpaid incidences. At cap 37 exactly three off-private tests remain where that bound alone permits a transition. The triples of left vertices with the available edge are $(5,12,15;15)$, $(9,10,15;27)$ and $(14,15,12;42)$. In each, close the projected first-private order under all adjacent swaps meeting $36+\mu\le37$. No reachable order inverts the first two. Thus the three ties do not alter the conclusion.

In the one exceptional suffix, lefts 12 and 15 precede rights 12 and 13. The same first-private closure excludes all single purchases at 36 and excludes all except six at 37. The four private choices work immediately. The other routes at 37, given as zero-based positions for successive adjacent block crossings, are

| Paid edge | Positions |
|---|---|
| 17 | 2, 1, 0, 1, 0, 1, 2 |
| 43 | 1, 0, 1, 0, 1 |

For a mixed pair observe the right label at the left first private. Initially it is at one end and finally at the other, so some intermediate step must have a high marker there. The price is at least 34. To attain 34 forces every other left star uniform and no mixed unpaid right demands. Deleting the distinguished left still leaves a path between its two private neighbors after deleting any one further edge, as checked on all choices. Thus a private edge itself must be bought. Directly buying the first private attains 34. For two right vertices the original serial bound already suffices.

## What changes in place?

Now keep the **original** position of each neighboring pair in the archived order. For each of the 31 pairs, the minimized direct crossing formula gives the true unrestricted barrier. With zero purchases its distribution is

| Peak | 35 | 36 | 37 | 38 | 39 |
|---|---:|---:|---:|---:|---:|
| Positions | 1 | 2 | 15 | 5 | 8 |

Thus even a right pair can need **five** temporary reevaluations to get down to its own 32. The [archive](../artifacts/campaign56/toruslocks.json) lists both central choices and the exact payment set to reach the floor at each position. Vertices 16 through 31 denote rights 0 through 15 in that file. Controls include the separate [width-four loss](campaign55_pairwindow.md) and [one-edge and internal-order prices](campaign55_serialprice.md), both rerun. Grouped issue and the present serial edits have different rules.

For each claimed value $H$ test $H-1$. Closing the left orders under their necessary swaps gives respectively 1, 1, 1, 2 and 2,048 orders at caps 34 through 38.

* For left pairs no such order realizes the inversion. For mixed pairs require a high right marker at the given left event, hence $34+\mu$ where that left vertex may choose the first private and singleton status. Minimize over all reachable earlier left sets. This excludes every cheaper path except potentially at positions 25 and 27.
* At both exceptional positions the earlier left set is fixed. Keep all sixteen labels at the left event. At most one can be high since two high markers and the left peak cost at least 50. For low markers use their uniform statuses. A change to just one label needs the price 34 plus the minimum number of mismatches against the other uniform markers, charging that changing right's mixed fee as well. Equivalently minimize the mismatch count over both uniform choices at the changing right. Reachability by these one-label changes is necessary. A transition that passes through a high marker fixes all other low labels throughout, since a single adjacent instruction swap changes at most one right restriction there. From each starting vector exactly **17** vectors are reachable in this relaxation. Both desired endpoints are absent.
* For a right pair fix the neighboring left events bounding it. The left order cannot change at the proposed smaller cap. At both events $34+\mu$ exceeds this cap, so the two observed labels cannot change there. Apply the [LIV integral](campaign54_serial.md#a-general-serial-obstruction) to the segment of right orders between the events. Its endpoint labels are fixed, and steps moving through a boundary leave those labels unchanged. At the ends of the proposed reordering the two pure orders give different integrals. A change requires a cut between the events with both erased markers high. This costs $32+\mu$ using the completed left set in that gap, exactly $H$. Here either incomplete left boundary can be rounded by the usual ten versus three inequality.

The fixed-placement classification is for one allowed edge at the head. A simultaneous budget of any size is covered at the head and on actual neighboring pairs. These tests do not prescribe arbitrary larger fixed sets or ask to transpose non-neighbors while restoring the exact intervening subsequence. The marker proof suggests a specific reverse test for [directed order comparisons](campaign55_squares.md). Charge the whole subset of earlier observed markers as a state and test the resulting conditional swaps before trusting a pairwise lower bound. If a legal route passed between the two 17-state components above, that inference would fail.
