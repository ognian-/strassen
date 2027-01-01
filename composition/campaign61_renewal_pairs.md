# LXI · One dormant length pair can reach many readers

[Joint 6](campaign61_renewal.md) · [Frozen grid](../artifacts/campaign59/sharedlengths.json) · [Order prices](sixtyone/renewal_pairs.py) · [All frontiers](../artifacts/campaign61/renewal_pairs.json) · [Identity lower bounds](sixtyone/renewal_labels.py) · [Five price certificates](../artifacts/campaign61/renewal_labels.json)

Run several copies of the [same twelve-file service](campaign60_renewdates.md). Each reader has its own file assignment and chooses its own order, hidden until all assignments are fixed. Charge all initial loads and sum both stock and byte bills, with each file represented separately. Use the same cap $C$ on active settings at each reader. There is no spare use of active slots. Permit **one dormant length pair** during the middle date. At the end it can be read by every reader for whom that exact pair was active at both endpoints and absent in the middle. It saves one restart per such reader. This permits copying a retained name. It never gives free initial installations or charges only one copy of the file.

The [separate-slot comparison](sixtyone/calibrationsdual.py) does not assume this copying right. Here the identity of a stored pair can change the best decision even when all load counts of each reader in isolation stay fixed.

## Exact price at every linear tariff and population size

Write $P_C(f)$ for the minimum single-reader bill of file bytes plus $f\ge0$ per load at hidden order, with one private dormant slot. With $r\ge2$ readers and a single common named slot, independent hidden orders, arbitrary assignments, and unrestricted global stock, the exact minimum is
$$
       \boxed{r\big(P_C(f)+[C=4]\max(0,\min(f-40,48-f))\big)}.
$$
Only $C=1,2,3,4$ need be tested since a date has four files. In particular at the old price $f=78$ the one-name slot already reproduces private slots at every cap. At $f=44$ it costs four extra bytes per reader when $C=4$. These are scalarized prices. Under hard caps the two settings can differ much more.

### Two orders and the price of an actual name

Let $A_i$ be the active labels of one plan in mode $i$ and $D_i=(A_{i-1}\cap A_{i+1})\setminus A_i$ its dormant needs at middle $i$, with indices modulo three. They are disjoint across the three middles. Record stock $k$, peak size $u=\max_i|D_i|$, and the number $a$ of attaining middles. The private hidden load is $k+(u-1)_+$. Use $j,v,b$ for another reader.

With both peaks positive, two private slots suffice with just one common name **exactly when every peak set on one side intersects every peak set on the other**. Indeed a disjoint pair of peak requests costs one extra load. At any pair below peak at least one restart has already disappeared. Keeping any one needed setting then suffices. If a reader has zero peak there is no conflict. Disjointness within one reader gives the necessary conditions $u\ge b$ and $v\ge a$ for the complete intersection test.

At $C=3$ the totals at 78 are

| Permission | Loads | Bill |
|---|---:|---:|
| No dormant setting | 10 | 1267028 |
| One slot serving a single chosen reader | 9 | 1266998 |
| One named slot with copying | 8 | 1266968 |
| Two private slots | 8 | 1266968 |

Use the same 633172-byte plan at both readers for the named optimum. In file order its three rows of four assignments are $18,18,128,687$, $18,18,128,687$, $18,77,77,687$ in **mode order**, using the original zero-based grid indices. Only mode 2 can require a dormant setting, 128. Even drastically different orders can use one decision. With **nine** total loads available, however, the best named price is 1266296 and two slots allow 1266276. At eleven loads the corresponding prices are 1266148 and 1266128. Even knowing the whole linear price function need not reveal the cost of a particular cap.

### A strict improvement from buying more bytes

Use $C=2$ and cap both total stock and total loads at eight. Group files in consecutive triples, one per mode. Give the first reader three repetitions of $(124,124,77)$ followed by $(687,687,687)$. This costs 633448. Its only possible dormant need is 124, the literal pair $(231,1036)$.

For the other reader the cheaper 633292 plan consists of the triples
$$
 (130,130,77),\ (328,130,77),\ (130,130,77),\ (328,189,692).
$$
Its only possible dormant need is 130, when mode 2 is in the middle. If that happens on both sides the total load is nine. Spend **eight more bytes** on the second plan. Take three repetitions of $(124,124,77)$ and finish with $(417,189,692)$. Now the two distinct installations fit in eight loads in all 36 orders. They jointly attain the 1266748-byte minimum. The two-private price would have been 1266740. A single slot serving one reader at a time costs 1266776. The needed reallocation is invisible in two independent lists of minimal prices.

## Certificate for two readers

Use LX's [subset partition recurrence](sixty/renewdates.py). A physical assignment partitions its twelve files by label. The cheapest common grid pair for each part is a lower bound when the partition is fixed. Keep exact part count, the three active counts and the three start counts, adding contributions of each part. Every physical plan has its own partition in this calculation. Different parts are permitted to choose the same pair in the lower relaxation. The [replay](../artifacts/campaign61/renewal_pairs.json) checks 1,017,464 transitions with 1,308 final resource vectors and coarsens only after the active cap to $k,u,a$.

For a pair of these profiles permit the private load plus one when both peaks are positive. Allow the private load itself only under the necessary size inequalities, or if a peak is zero. For five profile pairs with **one** peak middle on each side, sharpen this latter alternative. Mark a shared length pair explicitly. It must occur in a nonempty file subset using exactly the two endpoint modes. Enumerate that subset on each reader and reserve one active place in each of those two modes. All remaining parts must touch one or three modes, except for another $u-1$ dormant parts using the exact same two modes. Here $u\le2$. In the only $u=2$ profile there are four parts in six active slots. Two extra incidences exhaust that budget, excluding any additional two-mode part. Recurse on the part containing the least remaining file and subtract its exact active counts until all files and obligations have been consumed. Minimize over subsets at each of the 1,326 possible retained pairs and only then minimize the sum **at a single common index**.

| $C$ | $(k,u),(j,v)$ | Independent part minima | Common lower bound | One minimizing index |
|---:|---|---:|---:|---:|
| 2 | $(3,1),(5,1)$ | 1266740 | 1266748 | 124 |
| 2 | $(3,1),(4,2)$ | 1266820 | 1266824 | 124 |
| 4 | $(4,1),(5,1)$ | 1266276 | 1266296 | 128 |
| 4 | $(5,1),(6,1)$ | 1266128 | 1266148 | 128 |
| 4 | $(6,1),(7,1)$ | 1265992 | 1266000 | 128 |

These five lower bounds are supplied as constants to the pair search. The [separate certificate](sixtyone/renewal_labels.py) recomputes them in 83,324 subproblems. This selection of cases came from failures of the initial relaxation. It suffices because the full componentwise minimum frontiers of bytes, stock and loads agree with separately **realized** plans after these five corrections. The upper search may discard any number of ties. It checks every surviving witness using the actual sets $D_i$, allowing repeated labels, summing all file charges against the same physical records. The [archive](../artifacts/campaign61/renewal_pairs.json) retains the six orders of every plan with separate field movement costs and the nine possible middle combinations with the chosen common name and load. Each middle combination represents four pairs of orders. Every deployed file and setting is in the [105 checked LX images](../artifacts/campaign60/renewphysical.json). The comparison checks the charged bytes against those records. It uses no new packing, compression model or performance timing.

## From two to arbitrary many

In the two-reader frontier, minimizing bytes plus fee times loads over the finite lists gives twice the displayed formula. The code checks all breakpoints of both lower envelopes. Their final rays both have slope two. On every open interval an optimum is a repetition of one plan with either no positive dormant need or a **unique** peak. These witnesses also cover the endpoints by continuity. Repeating that plan on $r$ readers attains the upper bound since the peak requirement, if present, can always use the same label. If some readers do not see a peak they already have their private worst-case guarantee without help.

For the lower bound write $g=\max(0,\min(f-40,48-f))$ when $C=4$ and zero otherwise. At $g=0$ the private lower bound suffices. Let $g>0$ and let $c_i\ge0$ be the excess over $P_C(f)$ of each chosen installation's private worst bill. Join two readers when $c_i+c_j<2g$. On **every such edge** their joint worst cost must include an extra load by the two-reader lower bound. Take any maximal matching. The adversary can independently force the needed pair of orders on each matched edge and private worst orders on the rest. Even separate named slots per matched edge are at least as powerful as the one global slot. Hence each matched edge contributes at least $f$ in excess. On the unmatched independent set of size $s\ge2$, summing all pair inequalities gives $\sum c_i\ge sg$. A single unmatched vertex can be paid for by one matched edge because $f>40$ and $g\le4$. This proves the formula without an even-population assumption.

This returns a concrete test to the [name-selection experiment](campaign61_renewal_clients.md). Price the courses of action using the **same** early query for multiple clients, requiring one literal name rather than just the same masked role. Conversely, for a changing roster of readers test whether the named-slot optimum survives with a fixed first installation and different capacity on newcomers. The matching proof handles the all-identical service. It does not settle that heterogeneous or correlated-order game.
