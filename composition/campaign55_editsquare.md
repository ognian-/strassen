# When can two shortest compiler repairs trade places?

[LV plan](campaign55_plan.md) · [Prediction](fiftyfive/inventory_plan.md) · [Distances to any compatible endpoint](campaign55_cutdist.md) · [Calculation](fiftyfive/editsquare.py) · [Counts and witnesses](../artifacts/campaign55/editsquare.json)

Freeze each of [LIV's chosen starts and repairs](../artifacts/campaign54/portcuts.json). Use its final absent masks as an exact target. This gives 69 tests, consisting of the 64 weighted instances with two choices of paying side on the one incompatible draw, plus the four unit-price controls. Preserve the minimum reserve for each problem, measuring the **sum** of the two current excess bills at every step. Draw $-1$ denotes unit prices. Number the program and initial capacity pairs $(1874,12),(1874,13),(7,12),(7,13)$ from zero.

## Three different ways to constrain a repair

1. Allow temporary labels and repeated use of a cell. Find every shortest route to the specified target. Two routes are neighbors if they differ by exchanging two adjacent moves and both are legal.
2. On these routes, hold the multiset of moves fixed. Each move names the side, inclusive date interval, label removed from the absent set and label inserted. Check whether additive arc readings which agree around legal squares separate the components.
3. Forbid temporary labels. Each edited cell must change directly to its final value. Allow a longer route at the same reserve. This is a restriction on the whole history, stronger than asking whether a short batch between unspecified members of two components exists.

Across the 69 tests there are 139,172 shortest routes, 57,155 of them direct. Of 131 different move sets counted separately by test, **19 split into several components at fixed reserve**. Fourteen split in two and five in four, giving 160 components in total. On every test the additive criterion is exact. The two split tests are both at $(1874,13)$ with reserve one.

| Draw | Edits | Routes | Direct | Sets | Components | Sets splitting in two | Sets splitting in four |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 5 | 78 | 4 | 12 | 30 | 9 | 3 |
| 5 | 7 | 214 | 68 | 7 | 18 | 5 | 2 |

At **reserve two** all the old components of each split set connect using that same set of moves. At reserve one the following simpler readings also suffice. Mark each pair of moves which cannot be swapped next to each other in *any* legal order of the specified set. Record which comes first for each marked pair. A path changing one of these comparisons must at some point swap that very pair. We checked separation separately within each set. This gives explicit integer charges on the prefix graph with operation identities retained. For a test of $i$ before $j$, pay one when $j$ is executed with $i$ already used. Even the unipotent matrices with this charge in the upper corner and ones on the diagonal suffice as invertible ordered readings. Allowing formal inverses subject to the same squares cannot erase the separation.

For instance, on draw 3 take the following five changes on the second side. Indices start at zero.

| Move | Dates | Old absent label | New absent label |
| ---: | ---: | ---: | ---: |
| 0 | 9 | 48 | 1 |
| 1 | 10–12 | 28 | 1 |
| 2 | 23–26 | 48 | 2 |
| 3 | 23–28 | 2 | 62 |
| 4 | 29–35 | 20 | 62 |

The only legal orders at reserve one are $01432$ and $43201$. The early and late intervals are disjoint, yet 0 and 4 cannot pass. At reserve two there are 24 legal orders and these two connect. On draw 5, the first seven-move set in the archive has 68 legal orders in four components. One extra fee unit allows 1,028 orders and connects the original four classes. The [independent replay](../test_composition55_editsquare.py) tests all permutations on a four-component set from each draw.

## Why these are complete counts

Use [the budget languages](fiftyfour/_excess.py) of all allowed masks with a side's excess at most the reserve. A move replaces a common label on a single nonempty interval. It is reversible. For the prescribed endpoints individual shortest distances add. A joint path projects to a path within each side's reserve. Conversely one may first finish the side whose final bill is optimal, then change the other. The intermediate sum stays within reserve. This applies also to the direct restriction.

For each side with a published length $d$, take the balls of radii $\lfloor d/2\rfloor$ and $\lceil d/2\rceil$ about the endpoints by applying the interval change and identity repeatedly to the mask languages. Intersect by reading identical masks. The intersection is nonempty and vanishes on decreasing the second radius by one for $d>0$. Thus $d$ is exact. Every member of the intersection is a possible midpoint. Enumerate every single replacement back through successive balls, retaining exactly the shortest directed graph. A side with zero edits is fixed. Interleave both graphs, rejecting a step whenever it breaks the total reserve, and remove states with no path to the endpoint.

Across these graphs the counts are 2,141 vertices, 5,907 arcs and 6,699 squares. The vertices at this stage remember the full current pair of schedules. A prefix class additionally records its moves. For incoming transitions to a common vertex keep a copy of every class of the predecessor. Join two copies when two sides of a last square arise from the same earlier class. This [last-swap induction](campaign54_signedorder.md) is exact since every swap either leaves the last step fixed or is such a square. Sum multiplicities when joining. Each resulting class has a well-defined multiset. The calculation checks that no move occurs twice on any path. For each of the 19 split sets the independent subset calculation enumerates all orders on the original masks, all attained reserves, and the graph of adjacent swaps. At higher reserve it counts components meeting the original orders, allowing the use of newly affordable permutations.

As a second test on each complete graph, assign a separate bit to each arc. Eliminate the sums of four bits around all squares over $\mathbb F_2$. Distinct classes with the same move set always give a nonzero reduced difference. Different sets separate by their move counts. This proves separation for the **integral** criterion, since every integral filling would reduce to a binary filling. Conversely each successful swap supplies its signed integer square. Although a vertex storing schedules alone can identify different prefix sets, the charges pull back to the full named prefix graph, where a square still maps to a square. No completeness conjecture for arbitrary graphs is required.

## Can one avoid the detours?

In 55 tests some shortest route changes each edited cell just once. In six more the best direct repair costs exactly one extra move. In eight the direct repair is **impossible at that reserve for any length**. The failures are draws 4 and 13 on $(1874,12)$, draw 7 on $(1874,13)$, draws 10 and 11 on $(7,12)$ and draws 4, 5 and 13 on $(7,13)$. Five are at zero reserve. Even the unit-price control on $(1874,13)$ needs nine direct changes versus eight unrestricted.

To prove impossibility, for each date retain all legal masks containing the intersection of its initial and target masks and contained in their union. In taking one step allow only deletion of an absent label outside the target and insertion of one in the target. Include the identity and iterate to a fixed point or the first hit. Each real step finishes at least two cells permanently, so the procedure terminates and the fixed point excludes longer direct solutions.

The [signed-return experiment](campaign55_loanorder.md) suggested testing stable pair comparisons on these priced edits. In reverse the compiler gives a controlled way to destroy an order obstruction while holding every operation fixed. Price the simultaneous deficits of **two** loans or reads, then ask whether the first extra unit permitting any formerly blocked pair also connects *all* old orders. A split surviving the disappearance of every frozen pair would refute the pair rule even if general arc readings still worked. We have checked the compiler rule on shortest paths with these endpoints only.
