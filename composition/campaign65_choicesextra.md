# A physical assignment forcing twenty-four extra replies

[Private prices](campaign65_choicessix.md) · [Rule selector](sixtyfive/choicesextend.py) and [full installed choices](../artifacts/campaign65/choicesextend.json)

With six marks and ten ordinary slots in six odd paths, the **exact** alphabet prices are

| Ordinary paths | Private lower bound | Complete alphabet |
|---|---:|---:|
| $5,1,1,1,1,1$ | 2,280 | **2,304** |
| $3,3,1,1,1,1$ | 2,688 | **2,688** |

The discrepancy can be isolated on a four-edge path. The earlier uniform-pair argument equates both private charges at four unused marks. Here a few physical assignments force a strict increase despite those identical prices.

## Four private groups cannot coordinate three obligations

Use path slots $0,1,2,3,4$ and six labels $0,\ldots,5$. Fix labels $\alpha,\beta$ on slots $0,2$ so that the four remaining labels are consecutive. There are six ordered choices. Name the remaining labels $a,b,c,d$ in increasing or decreasing order.

Consider the transactions having precisely slots $0,2,3,4$ occupied on this path. Slots 3 and 4 carry $y,x$ respectively. The two remaining marks can occupy **any two** of the five isolated slots. A reply with fewer than four path entries has to use one of
\[
 S_x=\{0,2,4\},\qquad R_y=\{0,2,3\},
\]
with exactly the labels present. Indeed edges 01 and 12 require both 0 and 2, and edge 34 remains. With either such triple alone every assigned slot keeps a private edge. The at most three other entries of the reply are on isolated positions, so they extend to a private transaction and are counted with this labelled triple. A reply containing all four path entries cannot serve **any** private transaction, since then two different minimal ordinary covers would be present.

For the four private groups $S_a,S_b,R_c,R_d$ the residual mark graph is either a single edge or three consecutive marks. Each pays at least five. When such a group pays at most six, it must contain **all five copies of one fixed one-mark choice** (after dropping superfluous isolated entries).

* On one edge, an answer may be shortened to either endpoint at its specified position. If both endpoints have positions missing from their lists, those missing positions must agree or a transaction can avoid both lists. Thus each list then has at least four entries, exceeding six together.
* On three consecutive marks, send the center or both ends. If a location lacks a center reply there are twelve ordered distinct end pairs on the remaining four isolated places that would have to be sent. Hence all center replies are compulsory.

In either case there is at most one extra reply and it contains some isolated position. In testing the two candidate groups together, choose the remaining two occupied isolated slots to avoid a specified isolated position of each extra reply. There are still at least three places available. Thus unless some group paid at least seven, or a full four-entry reply is available, the following demands are forced.

| $(x,y)$ | Reason | Forced choice |
|---|---|---|
| $(b,d)$ | $R_d$ would need the middle $b$ already on slot 4 | $S_b$ must choose $c$ on the edge $cd$ |
| $(a,c)$ | $S_a$ would need the middle $c$ already on slot 3 | $R_c$ must choose $b$ on the edge $ab$ |
| $(b,c)$ | Neither forced label is on an isolated slot | Failure |

Reflect the path as well, obtaining $6\cdot2\cdot2=24$ obstructions. Their four-entry path transactions are disjoint. In a given reflection, the labels at the common two positions recover $\alpha,\beta$, and reversing the sequence $a,b,c,d$ uses the other two labels on each side. Each labelled triple participates in at most one obstruction per reflection. Thus any group paying two or more extra replies can be charged for at most two obstructions in total. Every obstruction not so covered needs at least one separate four-entry reply. This gives **24 beyond the private total**. The argument allows arbitrary assignment-dependent replies, including those using extra isolated slots or a different orientation for different placements.

## Achieving both prices

For the length-five path post one extra reply per obstruction on $(b,c)$. The entire four-position assignment covers the ordinary edges and the remaining labels $a,d$ are independent. For either path layout install the following private families. For each labelled minimal ordinary cover choose one minimum vertex cover of the residual mark graph. Assign those additional labels in **all** placements preserving each earlier private edge. The earlier theorem prices each such choice identically.

The verifier uses one Boolean option for each possible choice in a group and requires exactly one. For each full assignment, require at least one of the chosen options to agree with the occupied marks and preserve all needed private edges after adding the selected labels. Transactions served by an extra reply are discharged first. The five or four isolated positions do not affect these options. It is enough to enumerate injections on the nonsingleton paths and count all remaining injections on isolated slots. This covers 86,400 and 83,520 actual assignments. The archive records all nonforced selections, checks every clause against the resulting word and retains the failed attempt without the extra 24. It also recovers the eight-slot price 226.

This shows why preserving a common number of answers on each subfamily can fail to preserve their joint implementation. The [board with nine settings](campaign65_pivotmenus.md) always has an available simultaneous setting for each pair of blocked lists. Here every private optimum exists individually, yet fixed residual choices can force both remaining implementations to require the very location already used by the other. The gap is proved without assuming in advance which of those choices must be fixed.


## The excess propagates to all sizes

Suppose there are $f$ ordinary paths of length exactly five among the six odd paths. For $n\ge6$ the excess over the summed private lower bound is at least
\[
                            4 f(n-3)(n-4)! .
\]
Choose one such path. On the other five paths prescribe all minimum-cover positions and assign them labels. This fixes $n-6$ labels. Put $\alpha,\beta$ on the chosen path as before and leave four consecutive labels free. There are $(n-3)(n-4)!$ ways, counting the two fixed positions in that assignment. Carry out both sequence orders and both reflections.

For clarity, the private groups now have $L=n-1$ individually safe free positions, exactly the omitted positions on the other paths. Every compatible pair of these positions extends by a third on another path. The earlier conclusion that at most one extra reply still forces all $L$ one-mark choices holds with this new compatibility. On a single edge the two omitted position sets for the two endpoint lists must be wholly incompatible across the lists. If both are nonempty their sizes sum to at most four, since the forbidden graph is a union of paths with self added. Thus at least $2L-4\ge L+2$ replies are required for $L\ge6$. At five all free positions are isolated and the original bound applies. On three consecutive marks, omitting a center leaves at least twelve ordered end pairs on four other paths. For $L\ge10$ one also has at least $(L-3)(L-6)>L+1$ ordered compatible end pairs avoiding the center and its neighbors. Hence the same forced choices apply in all four groups.

In each conflicting transaction place the final two labels on different other paths, avoiding the two possible extra replies. This retains the prescribed minimum cover privately on every other path. Any reply therefore has to contain that entire labelled cover. A reply with all four occupied positions of the chosen path cannot serve an obstruction distinguished on another path, since its own four positions omit one required position of the ordinary minimum cover. A private group is likewise specific to its overfull path. Thus the charges for different prescriptions and different chosen paths add. The formula specializes to 24 for the first ten-slot example. Whether it accounts for the entire excess at larger sizes is open.
