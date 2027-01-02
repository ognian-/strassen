# When the earlier assignment still matters

[Predictions](campaign66_rightsets_predictions.md) · [Inventory and dates](sixtysix/rightsets_rounds.py) · [Physical replays](../artifacts/campaign66/rightsets_rounds.json)

## Pooling rewrites on all 387 lists

Start with service on fifteen labelled products and restore service after each loss. Keep the [LXV term retraction](campaign65_rightsets_rank.md) and its full 387-list replay, including the 109 labelled terms, the eight compulsory points, two binary planes and the rank-three part. The minimum late inventory for $t-1$ losses is $13t+2(t\bmod 2)$. At **exactly that inventory** the minimum *total* number of rewrites of surviving labels is

| $t$ | Sequential losses | All losses announced at once after initial service |
|---|---:|---:|
| Odd | 0 | 0 |
| 2 | 2 | 2 |
| Even, at least 4 | 1 | 1 |

A blank gets its first assignment for free. Taking away an unused product still counts as a loss. The projection preserves point, label and loss order and never introduces a rewrite. The fixed section lifts back to actual lists.

At odd $t$ the locked construction of LXV already works. At $t=2k$ there is no slack. Each plane has three lots of $k$, and the rank-three component has no central point and four lots of $k$ on a circuit. In either component use one card of each active point of a basis. While those lots survive replace a lost card from the same lot, labeling it identically. Losing an initially unused lot alone requires no change. At the first exhaustion of an active lot take the only remaining basis. A second lot cannot disappear since it would cost $2k$ losses. This switch occurs in at most one component.

Every still-active point in the affected component changes dual functional. There is at most one old labelled card per lot. Use a blank wherever possible. A rewrite at a point requires deleting every other card of that lot, even if the last blank disappears **after** the switch. No point requires two rewrites. Thus demanding $j$ rewrites requires at least $k+j(k-1)$ losses including the exhausted lot. At $k>1$ this permits only one. At $k=1$ the four-point circuit costs two on a single strike. This proves both upper bounds, including the case of one pooled token rather than one replenished after each loss.

For necessity act on an initially active circuit point, leaving just the initially marked card on another active point. This costs $2k-1$ losses, announced in any order or simultaneously. The remaining basis forces a new dual on that card. At $k=1$ both surviving active cards necessarily change. The archive recomputes the projected labels on all affected basis changes. The exception at $t=2$ explains why a cap of one change per loss previously required one **more** product.

## Mixed inputs and an obstruction from the missing pairs

Retain every return of the [28-entry phase tables](campaign65_rightsets_phase.md), including trips through both kinds of triangle. A marker on a mixed service can be replaced arbitrarily before the next exchange. The question is whether one bit on a pure service suffices with four physical changes and five writes. Here is a larger exclusion than the former failed rule. It allows arbitrary ordered dual choices, arbitrary spare choices and arbitrary dependence of those parameters on both types.

The excluded class has these restrictions.

* A chart fixes the usual dual-slot orientation. Within each parameter choice the order for each of the two types at zero, one or two of **its own** losses is independent of which names of the other type are missing.
* All permutations of the twelve dedicated slots of either type act freely and independently on the chosen charts. Permuting these slots just permutes the corresponding outputs. This is symmetry in physical slots. No symmetry in names is required.
* Charts give deterministic tables on all visits. Mixed tables determine the chosen chart and all initial mixed tables are admitted. At a pure table at most two chart choices can be distinguished by the stored bit.

The last counting requirement has a wider basis. Starting at each of $2(13!)^2$ mixed tables, follow the same tour visiting every service and returning to the start, wiping the marker on mixed inputs. Distinct starts cannot coalesce at any intermediate visit, since they must restore different final tables. Thus at every mixed visit the visible tables form a bijection. The proof below adds the first two restrictions and fixed charts to exploit that observation.

### Why the single-loss assignments would have to be direct

For one fixed parameter and one type let $U_i$ be its twelve dedicated entries with name $i$ missing, with the remaining available name $y_i$ in the usual dual slot. Let $U_{ij}$ be its twelve entries with both $i,j$ missing. Some transition $U_i\to U_{ij}$ must change **at least two** dedicated slots.

Otherwise, among the fourteen names join $i$ to $y_i$. The simple graph has at most fourteen edges, and each induced subgraph has at most as many edges as vertices. Successively remove a vertex of degree at most two and color in reverse. One color class has size at least five. For distinct $i,j$ there, $j$ occurs in $U_i$. Going to $U_{ij}$ must change just its slot, replacing it by $y_i$. For a third label $l$ in the class, the slot of $l$ is consequently the same in $U_i$ and $U_j$. Each label has a common slot whenever present on these single-loss lists. They are distinct since any two occur together. In $U_j$ the slot of $j$ would have to contain $y_i$ for **every** $i\ne j$ in the class, by comparing the two transitions into $U_{ij}$. Thus all those $y_i$ are the same. Varying $j$ makes them all the same. But $U_{ij}$ would contain that name twice, in the slots of both $i,j$.

A cross-type move already changes the switched dual. Pair the two-change transition just proved with *any* recovery of the other side's missing name. At peak four only one change is possible on that other side's thirteen retained slots. Thus at one loss the list must be obtained from the full permutation by replacing the missing name with the alternate dual if needed, dropping the alternate position. Apply the argument in both directions. This deduction did not impose a transposition rule at the outset.

### Why direct assignments cannot be invertible

Fix one orientation. Modulo the two free home orders the mixed bijection now gives exactly $13^2=169$ parameter choices. Write $x,h$ for ordinary and alternate dual numbers of the first type in its full permutation and $y,k$ for those of the second. They satisfy $x\ne h$, $y\ne k$. Under one loss $i$ on the first side the displayed number is $x$ unless $i=x$, when it is $h$. The second side acts in the same way.

The 169 pairs $(x,y)$ are distinct, since we can lose numbers away from a repeated pair and then align both home orders. Mark the **27 absent pairs** as edges of a bipartite graph on fourteen row and fourteen column labels. For each present pair, $(h,y),(x,k),(h,k)$ must all be absent. Otherwise lose $x$, $y$ or both, leaving the competing ordinary dual values untouched, and align the home orders again. Consequently each row and column have distance one or three. This graph is connected, with 27 edges on 28 vertices, hence a tree. Diameter at least five would contain a cross pair at distance five, so the tree has radius at most two. A center is adjacent to every vertex on the other side.

Suppose that center is row $r$. No ordinary $x$ equals $r$. At each first-side loss $i\ne r$, the visible pair with first coordinate $r$ must occur thirteen times for any fixed second-side loss. All thirteen come from $x=i,h=r$. At the pure service with this side full the dual labels are therefore identical for all thirteen. There are only $(12!)^2$ pairs of dedicated orders per such display, and only two bit values. They cannot distinguish $13(12!)^2$ starts. A column center gives the converse contradiction.

So the previous five-change, six-write solution is **sharp within these charts**. Its unique mixed inversion permits the arbitrary fault, and the previous independent error and erasure controls on pure output still cost three and two marker bits. The unrestricted four-change question survives. A solution must couple the two sides at operation time, break the stated slot symmetry or use a different memory rule. This is the reverse of the rank-nine retraction. There a single fixed section suffices for every withdrawal. Here imposing a whole orbit of orderings turns the missing display cells into a tree that prevents a section.
