# LVI · Two boundary values evaluated again

[Forecast](fiftysix/changing.md) · [LV alphabet and prior calculations](campaign55_reeval.md) · [New receipts](../artifacts/campaign56/twoports.json) · [Search](fiftysix/twoports.py) · [Checks](../test_composition56_twoports.py) · [Chronological comparison](campaign56_latebranch.md)

## Simultaneous suppression

Keep all twenty supplied programs at $k=0$ and all 10,368 settings with the original seven editable axes. Keep all exteriors and the original observations after up to three signed unit edits on the nonparameter inputs. Rebuild the [complete refinement](fiftyfive/_reeval.cpp) through successive mask class counts 58, 879, 1,329 and 2,043, sign counts 145, 960, 1,914 and 3,990 and signed counts 2,727 then 10,368 throughout.

For a nonempty proper subset $S$ of the seven axes, let $L$ be the original outgoing set of needed values. Omit a set $O$ of at most two nonload gates from $L$. Send
$$
      (L\cup\operatorname{operands}(O))\setminus O,
$$
dropping public constants. Act only on gates originally belonging to $L$. Graph names, even of equal values, stay distinct. A shared operand crosses once. The receiver evaluates the missing values in the original topological order, including when a member of $O$ uses the other. The program checks every such substitution in the actual graph on the whole finite product. It returns the original outputs at the receiver. This lets two edges choose independently even when one edge lies above the other. It does not record an extra permanent copy of the transmitted operands for a later edge.

Pay the outgoing peak over the actual local assignments, adding a sign and at least one magnitude bit per integer. Classify each tuple by equality of the complete row of responses over all exterior assignments and legal continuations. The suppressed tuple determines the original physical tuple, and a two-omission tuple determines either constituent one-omission tuple. Indeed, recover the additionally dropped gate using its transmitted operands, before discarding unwanted extras. Its recovery can require reconstructing both dropped gates. Hence any earlier positive sufficiency check transfers exactly. For unverified tests compare literal packet classes with the entire row partition. Store a conflicting external assignment and short edit on rejection of a two-omission tuple where available.

Use four independent frontiers, unrestricted, mask, signs and signed integers. At each region store the least peak for exactly zero, one or two omissions. For a tree with budget $b$, use $j\le b$ omissions at the top edge, splitting $b-j$ arbitrarily across the two children. Minimize the maximum of the edge and child prices. The root has no edge. Distinct leaf names and the convention assigning the least leaf to the left give each binary tree once. Count achieving tree and per-edge multiplicity choices by an exact-budget recurrence at the **global** threshold, summing all counts for budgets up to $b$. Different gate choices at fixed edge and multiplicity do not earn another count. The archive checks both earlier optima and all counts from LV before adding the second omission.

In `counts`, the first coordinate is omission count, with three denoting a subtotal of dependent pairs among the twos. The second is the accepted-service bit mask with the unrestricted bit first. Each plan gives peak, count, one attaining tree and the chosen omissions per affected edge. For the two quadratic programs `restored` looks up actual chronological winners from LV on every eligible edge and `transfer` lists operands and charges of chosen boundary actions. Compare back to `gates` in the [live chronology receipt](../artifacts/campaign56/latebranch.json). These are different resource measurements on shared instructions. A paid packet lasting one edge need not be a cheap operand to keep for a long interval.

## A control with no global count cap

On the two quadratic programs allow a repeat on **every** edge, but at most one there. Minimize each edge separately using the [archived LV per-gate menus](../artifacts/campaign55/reeval.json), then propagate the maximum of that price and the least bottleneck over child splits. This independent relaxation gives exactly 53 unrestricted, 56 for each service. Indeed two different edges attain 53. Use the root split $5,122$, gate 88 on the first (87 in D2), gate 37 on the second. Split 5 into 1 and 4, take 2 off 122, then 8 off 120, 16 off 112 and finally split 96. For every service use $7,120$ with gate 88 (87 in D2) on 7 only. Split 7 into 1 and 6, then split 6. Keep the same subtree at 120. Thus any gain below 56 for a service **requires two omissions on one edge** and cannot be explained by spreading fresh computations more widely. The tests compute the lower bound bottom up and check both sets of named payments.

## Results and reverse test

All 198,831 configurations suppressing two crossing values on one edge passed the physical reconstruction check. The edit test splits them into 158,670 that preserve all three services and 40,161 that already lose a mask distinction. Of the 1,936 configurations in which one omitted gate takes the other as an input, 1,644 pass. There is **no** configuration in this menu that preserves mask service yet loses signed service, including the 2,520 zero- and 29,131 one-omission cases. This equality is a restriction on physical packets. The actual mask equivalence is coarser than signed equivalence on 63 of the 126 regions, including region 7 with 78 mask classes, 161 sign classes and 192 signed classes [in LV](../artifacts/campaign55/reeval.json).

The second omission lowers the optimum for all twenty programs with service and for nineteen unrestricted. It removes the service penalty entirely for the two quadratic programs. Only D3 stays at its unrestricted one-omission peak. Some representative prices follow. A triple gives the exact minima with up to zero, one and two omissions.

| Program | Unrestricted | Each edited service | Optimal two-budget service placements |
| --- | --- | --- | ---: |
| Shared, clone, rewrite | 58, 54, 51 | 58, 54, 52 | 30 each |
| D3 | 65, 63, 63 | 72, 65, 64 | 78 |
| D2, quadratic | 59, 54, 53 | 60, 56, 53 | 30 each |
| Quartic | 76, 73, 66 | 76, 73, 66 | 60 |
| Cubic | 76, 72, 69 | 76, 74, 71 | 45 |
| Joint, joint4 | 94, 89, 86 | 109, 94, 89 | 3 each |

For D2 take gates 87 and 154 **together** on region 7. Their nonpublic operands are 0 and 132, already present in the packet. For quadratic take gates 88 and 156 on region 7 with operands 0 and 136. Use the same split at the root and below as in the one-per-edge service control. The lower bound there shows why concentrating the two repeats is essential. On the other hand the unrestricted plan with omissions on regions 5 and 122 does reach 53, but gate 37 on 122 loses a mask distinction.

The repeats appearing in the archived two-plan LV edited frontier witnesses for the fifteen-coordinate program are 26, 36, 39 and 61. **None** crosses any edge here. On the sixteen-coordinate program, only 87 among 26, 36, 39 and 87 crosses. It does so on 32 different regions. On region 1 alone it saves four bits, from 50 to 46, with every service preserved. The choice transfers to the two-omission service witness. Thus the forecast of different optimal gates has a concrete exception. This comparison concerns the archived witnesses, leaving possible alternative ties in the chronological optimization open. A third omission could ask whether a physical gate ever recovers enough information for just the weaker equivalence.
