# Can the next plane or multiplication be chosen after the first answer?

[Forecast](sixtyone/spinor.md#adaptive-linear-plane-queries) · [Single-plane readings](campaign61_spinorcharts.md#the-sharp-number-of-these-plane-readings) · [Fano placements](campaign61_spinorflags.md) · [Plane verifier](sixtyone/spinortariff.py) · [Marked bank verifier](sixtyone/spinormarked.py)

Two completely different experiments have a finite menu of physical tests. Their possible fixed purchases are constrained by all differences of the hidden population. An adaptive buyer can exploit a smaller residual population and also change the number of placements actually used.

| Unknown | Fixed menu before seeing answers | Adaptive depth | Adaptive depth with one withheld scalar |
|---|---:|---:|---:|
| Signed quartic ruling class on one matching, 162 possibilities | 9 | 8 | 9 |
| Orientation and positive pair of the installed product, 42 possibilities | 8 on four placements or 9 on three | 4 | 5 |

These are minimax counts of individual readings. The Fano adaptive menu needs three prepared placements and uses at most two on any branch. The placements are all true automorphisms of the marked octonions. An erasure is recognized when it occurs. There is no charge here for an entire product if a single scalar is requested.

## Quartic planes as actual binary questions

Use the [single-plane formula](campaign61_spinorcharts.md#count-the-actual-plane-intersections), dividing the intersection by $-8$. A balanced sign list on four roots, up to exchange of its colors, is exactly $a\mapsto(-1)^{q\cdot a}$ for $q\ne0$ in two binary coordinates. Choose the root index 0 as positive. Four nonzero words give $3^4=81$ choices, and an overall sign $s$ gives 162. Concatenate the four words into the byte $u$, in successive low-to-high two-bit fields. At byte address $j$ the **actual** linear-plane measurement is
\[
                      s(-1)^{u\cdot j}.
\]
All 256 addresses are available. The [verifier](sixtyone/spinortariff.py) compares each value with the sum of all sixteen constituent intersections and the hyperplane correction for every one of the 162 choices. No oracle for arbitrary linear combinations of classes has been introduced.

### Fixed choices including losses

The differences of the signed words contain all nine-bit patterns. In each two-bit field any difference is possible between two nonzero words. Thus for a fixed choice of $n$ probes the condition for tolerating $r$ known erasures is a binary code of dimension nine and distance at least $r+1$, with an additional restriction. Its columns are $(1,j)$ and the all-ones vector belongs to the code. Conversely these tests of the space of differences suffice even though most nine-bit states themselves are absent.

| Erasures | Exact minimum | Plane addresses in decimal |
|---:|---:|---|
| 0 | 9 | 0 and the eight unit bits |
| 1 | 10 | Those nine and 255 |
| 2 | 14 | 0,249,217,21,48,198,243,99,226,235,60,135,122,199 |
| 3 | 15 | 47,198,89,254,243,180,1,2,4,8,16,32,64,128,0 |

The [weight lists](../artifacts/campaign61/spinortariff.json) verify the distances on all 512 words. Rank after deletion gives the first two lower bounds. For two losses a parity check must have distinct nonzero columns. With $n-9$ rows this first allows $n=13$. But thirteen distinct nonzero four-bit columns omit two different ones and therefore have nonzero sum, impossible since the code contains all ones. Thus at least fourteen addresses are necessary. If three losses were possible with fourteen, deleting one address would leave a length-thirteen solution for two losses.

The one-loss argument extends to any even degree $d$. Take the $4d-7$ base and single-slope changes from the preceding chapter. The sum of their binary readings on differences is the reading at the tuple of **four omitted slopes**. Indeed in each edge summing the differences over all slopes gives zero. Include this one additional plane. This redundancy of one meets the lower bound. At degree two the two slope tuples still correspond to different planes.

### Adaptive choices

The binary counting bounds are eight, or nine with a possible first loss. Ask at zero, learn $s$ and then distinguish the 81 words. The [explicit tree](../artifacts/campaign61/spinortariff.json) first asks 85, then chooses by the sign relative to the base. On any residual set and remaining depth $k$ it tests the two possible child sizes against $2^{k-1}$. Among admissible questions try the most even split first and recurse, backtracking on failure. The archive stores every interior node as a query followed by the positive and negative subtrees, every leaf as the byte itself. Depth seven after the base succeeds.

If the base is erased, ask at 1 instead, read all subsequent queries translated by 1, and use the recorded reserve tree omitting relative query 1. Its answers relative to the surviving base are exactly the intended parities. After the other bits determine $u$ recover $s$ from that base. If the first relative query 85 disappears, start the other reserve tree avoiding 85. For any later disappearance at $j$, the origin and the successful first parity $k$ are known. Ask at $j\oplus k$ and multiply its sign by those two earlier signs. This recovers the required sign. That address must be unused since otherwise $j$ would already be determined at a proper split. The verifier checks all $162\times9$ histories, including no loss, without repeating any address.

## Even marked multiplication permits the cheap transfers

Now return to the 21 Fano flags with hidden $d=\pm1$ in the [installed recursive bank](campaign61_spinorgames.md). Restrict allowable placements to unsigned linear permutations of the three address bits preserving the original multiplication **on all three legs**. Exactly 21 of the 168 pass. These form a group, and each possible positive pair occurs once under that group. Thus on this population the multiplication signs are identical, while the signed intermediates still recover the full frame. On the larger population a separately supplied multiplication table plays its previous role.

Contrary to the forecast, this restriction raises **none** of the four fixed minima. The [marked witnesses](../artifacts/campaign61/spinormarked.json) have nine probes on three placements, eight on four, and after the original six cost five extra on three or four extra on four. The lower bounds are inherited from the less restricted problem. In the following choices numbers such as 11 index frames in the [original controller list](../artifacts/campaign61/spinorgames.json).

| Frame | Images of 1,2,4 | Optimal nine | Optimal eight |
|---:|---|---|---|
| 0 | 1,2,4 | 12,281,251 | 280,250 |
| 11 | 1,4,7 | 287,110,138 | 281,110 |
| 20 | 1,7,2 | 5,281,250 | 280 |
| 87 | 4,5,7 | | 36,280,110 |

There is a second distinction between possible and cheapest placements. Hold frame 0 as first by the group action. Twelve of the $\binom{20}{2}$ other pairs give complete coverage with unlimited probes, eight of those attain nine. For four placements, 484 of the $\binom{20}{3}$ choices give complete coverage, eight attain eight. To verify the last counts, group addresses by the within-shift comparisons met and keep every distinct full mask of the 441 signed comparisons. Enumerate the different double and single split masks that can meet the fourteen necessary informative incidences. Use the [signed singleton obstruction](campaign61_spinorflags.md#a-short-obstruction-to-seven-or-eight-purchases) at equality for eight probes with only six double masks. Enumerate a real address for every selected split mask and permit all unused slots unrestricted, pruning if even the remaining union misses a comparison. The first covering selection suffices per group. The selected answers are independently evaluated after transporting all three legs.

## Why the first observation changes the placement bill

The [adaptive certificate](../artifacts/campaign61/spinormarked.json) uses the original placement and only two possible others, 37 with images $2,5,3$ or 99 with images $5,1,7$. At each node the archive records a placement, two address and sign choices giving the same corrected answer, and child branches keyed by that answer. Its leaves 0 through 20 are the ordered **list** of unordered positive pairs, and adding 21 means orientation minus.

Ask original address 138 and negate its answer. Zero leaves eighteen histories. Use frame 99 and its address 110 on that branch. Either nonzero answer leaves twelve histories and uses original 110 next, with frame 37 available later. Each branch has depth at most four, with no switch between the two additional placements. Every scalar address takes at most three values on the entire population since its nonzero magnitude is constant. Therefore three observations cannot distinguish all 42 histories. With one loss an adversary can withhold the first answer. Retrying the first withheld address with its **different** recorded backup gives the sharp five.

Even unlimited adaptive observation on one installation cannot distinguish the full pair. Two prepared placements cannot either by the previous 18-of-21 coverage obstruction. Hence a three-placement inventory with two actually visited on a branch is simultaneously minimal in both counts. With the multiplication signs as a receipt the recovered pair identifies the frame. Returning it to the external controller recovers all six transported settings. In the reverse direction there are 84 distinct full controller responses on the 168 frames. Each response leaves two frames with different positive pairs and different multiplication tables. Thus either the pair or the table added to the controller suffices, as do the pair and table together without the controller.

The common gain is a precise timing fact. Fixed purchases must separate the full set of possible differences. Measurements chosen later need only separate the surviving histories. On the quartic the change saves a binary question. On the recursive multiplication the same intervention also removes a placement from every realized history. A next test is to charge the prepared and visited installations differently and to compare the support of a plane reading with the cost of constructing that plane. In reverse, prescribe only the first physical controller action, then recompute whether switching installations remains necessary.
