# Campaign LV · The first address that costs extra

[Earlier batches](campaign54_discounts.md) · [Prediction](fiftyfive/order_forecasts.md) · [Exact words](../artifacts/campaign55/blindwrites.json) · [Solver](fiftyfive/blindwrites.py)

In the extremal batch of 51,768 lists at three equal corners, **seven common local instructions can precede disclosure for free** when columns are addressed by their place in the sorted basis. The eighth raises the best total from 3,821,616 to 4,006,200 writes. Keeping physical column positions fixed reduces the free count to six. It even makes a completely shared path impossible. The forecast of a loss with the very first move fails on all five tested extremal batches.

## Choice and timing

Use the five [strict batch witnesses](../artifacts/campaign54/splitduals.json). Their starting label frequencies and intact frame are public. Each client will apply the same chosen prefix of $d$ local operations. The client-specific basis list becomes available to the planner only afterwards. Each instruction specifies a label and an ordered pair of distinct positions. At disclosure, independent local completions may use any number of steps. The final split remains common and is optimized jointly with the prefix. The bill sums physical scalar writes over the actual multiplicities. Lists that already reached a split must still apply every mandatory prefix step.

As in the old one-step comparison, freeze the intact frame before solving. Run again in the frame immediately after the archived intact move, treating that step separately. Its physical writes are the earlier denominator. These are exact local-path optima for the specified batches in the two frames. Optimizing over other intact paths at a discounted price is outside this comparison.

Two position rules are meaningful. Both start in the catalogue's increasing column order. A **sorted** address counts from the beginning of the current sorted basis, hence the client can perform a local permutation before the next instruction. Under **fixed** addresses each client retains the physical column positions of every product while executing the shared prefix. At disclosure both rules again allow the ordinary quotient by permutations. Sorting and selection have no scalar-write toll under these conventions. The fixed comparison tests whether that information was useful.

## Results

In each threshold column the entry is the maximum free prefix length followed by the exact total at the next length. The final column optimizes a fully shared path of arbitrary length to one common split, with sorted addresses.

| Corners | Intact frame | Only split shared | Sorted threshold | Fixed threshold | Fully shared |
|---|---:|---:|---:|---:|---:|
| 00 | 0 | 52 | 6 / 60 | 6 / 60 | 52 |
| 00 | 2 | 32 | 3 / 40 | 3 / 40 | 60 |
| 000 | 22 | 3,821,616 | 7 / 4,006,200 | 6 / 3,947,640 | 5,758,946 |
| 000 | 27 | 2,645,120 | 3 / 2,687,128 | 3 / 2,687,128 | 5,054,988 |
| 001 and 002 | 20 and 7 respectively | 1,302 | 6 / 1,362 | 6 / 1,362 | 1,674 |
| 001 and 002 | 4 | 856 | 6 / 916 | 6 / 916 | 1,160 |
| 003 | 7 | 978 | 7 / 1,014 | 7 / 1,014 | 1,062 |
| 003 | 4 | 692 | 5 / 712 | 5 / 712 | 772 |

For a fully shared path with fixed positions, only 00 survives and only split zero is reachable. The two bills are 52 and 64. In 000 the first label alone already rules out every target. The synchronized requirement changes the incentive to buy the archived intact transition. In 00 the saving changes sign under full synchronization. In 000 the saving per intact write changes from $147062/163417$ to $351979/653668$ with sorting. For 001 and 002 it instead rises to $257/377$. Thus one cannot apply an identical discount correction in every family.

## Why these are exact

For each label a state is a tuple of current bases, one per distinct starting basis in the witness. Keep its exact multiplicity as weight. Apply the same column addition simultaneously to every tuple entry, updating the inverse and charging the [two long factors](fiftyfour/_writecost.py). For sorted addresses return each basis to the catalogue order after every step. For fixed addresses keep the ordered tuple. This product-state construction accounts for all clients because moves on distinct labels commute and their write costs add. No assumption on how the published marginals are paired into complete lists is necessary.

For a proposed common split let $D$ be the sum of weighted ordinary local completion distances to its specified component. Replace a transition cost $w$ by $w+D(\text{after})-D(\text{before})$. The distance inequalities make every such excess nonnegative. At a fixed depth keep the least excess per state. For zero excess the search terminates because each step strictly decreases $D$. Combine label costs by min-plus convolution on the number of prefix steps, then minimize over all splits with the actual base costs restored. Shorter prefixes of an optimum can be completed independently by the previous continuation, so zero extra cost holds down to zero. Extend one longest zero-excess prefix by one legal step to bound the bill at the first positive depth. Repeat the dynamic program with this bound, now including all competitive splits. Positive write costs again bound the length. This proves both threshold columns.

For a completely shared path, Dijkstra's algorithm on each finite tuple graph finds the cheapest word to every reachable constant unordered basis. The fixed-position feasibility test is independent. A common word multiplies each starting basis $B_i$ by one common invertible binary matrix $T$ on the right. Every such $T$ is attainable by column additions, including exchanges via three additions. Enumerate these matrices and keep the targets for which all $B_i T$ have the same unordered columns. For a common candidate $Z$ the equivalent condition is that $Z^{-1}B_i B_0^{-1} Z$ is a permutation matrix for every $i$. Necessity follows by cancelling $T$. For sufficiency use $T=B_0^{-1}Z$. Returning a sorted address after every move invalidates this common-multiplier restriction. This is precisely where a silent local observation enters an otherwise shared instruction word.
