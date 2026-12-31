# LX · Terminal conflicts determine the sharp local degree

[Experiments](campaign60_observations.md) · [Prediction and revision](sixty/observations.md#why-terminal-splits-may-eliminate-all-degrees-above-four) · [Checker](sixty/observations_live.py) · [Scripts, grouped prices and outcomes](../artifacts/campaign60/observations_live.json)

**The greatest possible degree is exactly four**, for the entire [three-credit installation](campaign54_patchclosure.md). This closes the [LIX local question](campaign59_livecut.md). Use one independently enabled gate on a fixed split, which can read its own current incoming packet list and, when enabled, either skip or choose any proper connected flip there. It can act even on a changed list. All other axes switch fixed original offers at distinct addresses. Every corner of the cube must be legal, including both settings of the gate. The degree refers to the multilinear polynomial for the final total overlap bill. No history flag or information from another address enters the gate.

## What a sink can do

In the [original conflict recursion](thirtyone/rdic.py), a pair of reached cells conflicts when their optimal next menus differ, or when some affordable common continuation takes them to a conflicting pair. In the latter case both cells of the new pair are reached at the same child under the same retained source mark. The construction [propagates both](twentynine/rdic.py) since it includes every affordable route. The child is therefore a split and the current node has an outgoing split edge. There is no intervening nonsplit child that can hide this witness. Independent source components retain the routes, and separating some source marks only removes reached cells and their corresponding pair tests.

At a terminal split, conflicts are thus *exactly* differences of optimal next menus. Every legal packet belongs to one menu class. Since all singleton cells are always present, all classes occur, and their sets of cells are disjoint. The conflict graph on packets is complete multipartite. A minimum colouring places exactly one class in each colour. Every pair of colours induces a connected bipartite graph, so there is no proper connected flip. The overlap charge is always zero. This applies even to a terminal list produced by a new upstream write. Changing such a list may carry a great deal of information but cannot add a cent to the bill.

## Apply the observation before bounding the degree

Use all [35,805 local scope records](../artifacts/campaign56/jointread.json), from 350 source settings with 161,178 offers and the [support proof](campaign56_jointread.md#upper-certificate). Each triple $(d,s,c)$ bounds respectively the number of input axes needed for this incoming list, the largest number needed for a downstream charge after any local replacement, and the number of sites in the forward cone including this one. The second count omits the independent enable. The following is an exhaustive reclassification, also checked on the redundant pooled presentation.

| Site | Pooled | All local settings | Maximum degree of an enable term |
|---|---:|---:|---:|
| Terminal | 63 | 11,501 | none |
| Other, $d=0$ | 153 | 22,180 | 3 |
| $d>0,c=2$ | 16 | 2,116 | 4 |
| $d>0,c>2$ | 1 | 8 | 3 |

* With $d=0$ the list is fixed. Any chosen proper flip at such a nonterminal site is one original offer, so its enable is governed by the [degree-three charge law](campaign54_patchclosure.md) on the required legal cube.
* For $d>0,c=2$ all rows have $d\le3$. The only other site in the forward cone is terminal, so only the local charge can change. It depends on at most three inputs plus the enable. The larger value $s=7$ in some of these rows was the source of the previous upper eight.
* The exceptional $d>0,c>2$ rows are all $(1,2,4)$. Each changed site's marginal depends on at most two other variables. Summing these charges cannot raise the bound, and the enable adds at most one.

Disabling the gate recovers the degree-three law. The [fourth contrasts of LV](campaign55_contingent.md) already give equality. This conclusion also covers original-list-only gates, improving the former upper six to the attained four. The proof uses the earlier complete finite scopes. We did not regenerate the catalogue. It makes no claim for several independent live gates.

## How a missing bit can create a false fifth contrast

On each LV cube add one independent original act from its [disjoint suffix](fiftyfive/contingent.py), the second offer of that pair. These have disjoint forward cones from the active predecessor edits, hence also from the read site reached by those edits. The total bill after a gate choice is the archived completed bill plus the suffix increment. In the archived order that suffix comes later. Keep the two times distinct.

| Three edits | Read site by first original offer | Added offer | Distinct lists on 16 settings | Options per list including skip | Absolute fifth contrast |
|---|---:|---:|---:|---:|---:|
| 75,135,176 | 862 | 888 | 8 | 17 | 0 |
| 21,100,274 | 984 | 1062 | 8 | 33 | 0 |

For an observation $g$, intersect the available scripts on its histories, then assign each common script $k$ the weight
$$
     \sum_{i:\,g_i=g}(-1)^{4-|i|}(B_i(k)-B_i(\mathrm{skip})).
$$
The index $i$ is the four-bit input and $|i|$ its weight. Maximize the sum by choosing a maximizing script in each group. Reverse the sign for the other extremum. Here the histories pair as $(i,i+8)$ for every list. All grouped weights vanish. In particular at the first affected successor a joint change to the incoming packets cannot defeat the cancellation, because its charge is identically zero by the terminal argument. The checker verifies the identity of completed and local marginals on every original script.

If the choice can see which member of its pair is current, the apparent maxima in **either** direction are instead **105 and 87**. The archive gives every maximizing script and paid bill. One additional bit reporting the independently chosen suffix flag before the gate suffices. One can schedule its act first if the independent ancestors are moved as well, since none can be a descendant of the read or its three active predecessors. Without an advance disclosure or a suitable change of order this is an inadmissible controller. Thus the same test detecting a loss in the [two-list digit controller](campaign60_observations_digits.md#two-lists-disclosure-and-memory) prevents charging an unattainable effect to a physical write.
