# LIX · What must a purchaser know before a whole block of early actions?

[Forecast](fiftynine/packetfront.md) · [Earlier one-packet trial](campaign58_preview.md#a-second-early-bit-including-ties) · [Legal words](fiftysix/inside.py) · [New enumeration](fiftynine/packetfront.py) · [Exact packing and cover search](fiftynine/_packetfront.cpp) · [Histogram with witnesses](../artifacts/campaign59/packetfront.json)

Use the original 52 representative packets on twelve addresses in the unmarked three-credit component. A client specifies a feasible address set $M$, a nonempty proper early set $A$ and prescriptions at a nonempty subset $C$ disjoint from $A$. Consider every prescription of packets on $C$ admitting at least one legal completion. An informed sender must name the entire set of purchases on $A$ before the prescription is disclosed. The remaining free addresses are then optimized jointly. In a separate test the sender alone knows **all** of $M,C$ and the prescription. Only $A$ is public at purchase time. Retain the original signed prices and conflicts.

**Five names suffice to retain an optimum, even with the later addresses hidden. Preserving every optimal early action can require 36.** These are counts of distinct joint early decisions on the representative alphabet, with corresponding fixed-width binary costs three and six. One can choose a different dictionary for each public early set. Purchases within a set may be made in any fixed public order. There is no second message in the middle of those purchases.

| Early positions | Public $(M,A,C)$ cases | Maximum for one | Maximum for all | For one without triple fees | For all with just feasibility |
|---:|---:|---:|---:|---:|---:|
| 1 | 14,308 | 5 | 7 | 6 | 8 |
| 2 | 12,699 | 5 | 14 | 6 | 64 |
| 3 | 5,827 | 5 | 28 | 6 | 320 |
| 4 | 1,430 | 5 | 36 | 6 | 1,280 |
| 5 | 171 | 5 | 32 | 5 | 2,400 |
| 6 | 7 | 1 | 8 | 1 | 600 |

For the original bill the exact counts at prices one through five are 28,690, 2,752, 1,188, 861 and 951. Dropping third-order charges **increases** the worst minimum to six, with 75 occurrences, although the largest union shrinks to 28. With all prices zero a single early action always suffices for feasibility, even if the remaining addresses are hidden. The same test of retaining every option then reaches 2,400. The geometry of legality alone misses the five different obligations created by optimization.

## Recover the sharp prices at the packet level

* Buy address 5 before address 3 is disclosed. The respective prescriptions 12, 13, 14, 16, 18 force distinct purchases 29, 30, 31, 33, 34. These serve all eight prescriptions. Reversing the order cost [four for one, six for all](campaign58_preview.md#a-second-early-bit-including-ties).
* Buy addresses $0,2,3,8$ and wait for $1,5$. The union has 36 possible joint purchases. Four suffice for one optimum, namely $(0,7,12,59)$, $(0,7,13,59)$, $(0,7,17,59)$ and $(0,8,15,59)$. The prescriptions $(3,29),(3,31),(3,33),(6,29)$ have disjoint winner sets. Thus even a four-coordinate announcement can be cheaper than one scalar purchase.
* Buy address 3 before $0,1,5$. With pair and singleton prices alone the prescriptions $(0,3,29)$, $(0,3,30)$, $(0,3,32)$, $(2,6,29)$, $(0,5,33)$ and $(0,3,35)$ force 12, 13, 14, 15, 16 and 18 respectively. With the triple prices restored, the five choices $12,14,15,16,18$ suffice. In particular 12 now ties 13 on $(0,3,30)$. This is an operational effect of a signed three-way interaction.

## Checking all fees and all chronologies

Enumerate the 72,270 legal representative words including the empty one, on 412 address masks. For each mask and prescription set, group the words by their prescribed packet tuple and keep **all** minimizers in each group. Project to every nonempty early subset of the remaining addresses. The number of cases for a mask of size $m$ is $3^m-2\cdot2^m+1$ by inclusion and exclusion. The total is 34,442. In the hidden-address trial pool these groups at fixed early set. There are 396 such sets admitting any later prescription.

For each family of optimal prefix sets, the price for all is the union size. The price for one is the hitting number. For this last calculation and for packing, delete duplicate sets and supersets. Hitting a subset always hits its supersets. In a packing a superset can be exchanged for a contained set without losing disjointness. For covering, branch on every element of a shortest remaining set and delete all sets hit. For packing, branch on taking or omitting the first remaining set, omitting the second branch if this set meets no other. Stop when a packing attaining the cover is found. Both recursions keep all other possibilities.

**The two answers agree on every complete instance**, including every hidden-address pool, and in both price controls. This tests far more than the maximum. The converse prediction is that the cheap hitting numbers can always be certified by correspondingly many mutually exclusive clients in those families. It does not follow that arbitrary client withdrawals are harmless. The [withdrawal test](fiftynine/packetnerve.md) asks this separately.

## Withdrawal breaks the equality even on one address

[Forecast for the pooled test](fiftynine/packetnerve.md) · [Pooled residuals](../artifacts/campaign59/packetnerve.json) · [Fixed-address forecast](fiftynine/packettrim.md) · [Fixed residuals](../artifacts/campaign59/packettrim.json) · [Checks](../test_composition59_packetfront.py)

Take $A=\{3\}$ and prescribe $C=\{0,1,2\}$, with no free later addresses. Retain the original triple prices. Withdraw all but three prescriptions.

| Later packets | Optimal purchases on address 3 |
|---|---|
| 0, 4, 8 | 12, 15 |
| 1, 4, 7 | 12, 16 |
| 2, 3, 7 | 15, 16 |

They admit one purchase for any pair. All three need two, but their largest packing is one. No one- or two-client family can violate equality. This has a consequence for a quote based on a full customer list. Deleting customers cannot increase the optimum, but it can invalidate the *method* of proving the new price.

Here is the complete classification on the two signed schedules. A failure means that at least one subfamily has different packing and hitting numbers.

| Population | Complete cases | Cases admitting a failure | Cases with a three-client witness |
|---|---:|---:|---:|
| Fixed addresses, full price | 34,442 | 564 | 564 |
| Fixed addresses, suppress triples | 34,442 | 462 | 462 |
| Hidden later addresses, full price | 396 | 67 | 67 |
| Hidden later addresses, suppress triples | 396 | 68 | 68 |

The triple terms lower the worst number of names for retaining one optimum from six to five. They also **increase** the number of fixed-address schedules with a fragile packing certificate. Hiding later addresses reverses the direction of this last comparison.

For the proof, deduplicate identical requests, leaving supersets in place. The earlier reduction deleting supersets may lose the witness to a withdrawal. Use the [LVIII stock criterion](campaign58_choices.md). A client is removable if one member of its set is present in every request that meets it. In any subpopulation that includes that client take this member, add the client to the packing and delete its entire neighborhood. Every remaining request is disjoint from that client. Thus if every subpopulation on the remaining vertices has matching prices, the original one does too.

Apply this step repeatedly in [the pooled implementation](fiftynine/packetnerve.py) and [the fixed one](fiftynine/packettrim.py). The scripts retain an original prescription for each distinct request left. Test every surviving family for a pairwise intersecting triple with empty intersection. Of the 143 nonempty pooled cores only eight lack such a triple. Of the 1,098 fixed cores only 72 lack one. In both tests these exceptions have five or six vertices. Exhaust all 344 and 2,744 respective nonempty subpopulations by enumerating disjoint sets and checking that their maximum size suffices to hit all requests. These comparisons prove the table. They impose no three-client theorem on arbitrary new populations.
