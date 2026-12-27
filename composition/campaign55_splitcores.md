# The first ambiguous triangle

[Predictions](fiftyfive/interlock.md) · [LIV definitions](campaign54_forests.md) · [Verifier](fiftyfive/splitcores.py) · [Evidence](../artifacts/campaign55/splitcores.json) · [Independent test](../test_composition55_splitcores.py)

Contract the paid equalities. Call the remaining paid inequalities $P$ and the free edges among three old names $F$. Assume $P+F$ needs four colors, and removing any paid edge permits three. A completion is an inclusion-minimal subset of $F$ still forcing four colors with $P$. The forecast of uniqueness fails. **The first failure uses fourteen contracted names. Every failure gives exactly three completions, each a single edge.**

## The local split test

Here the old clique can have any size up to three. Puncture the full quotient at $v$. Number its paid neighbors and keep all free neighbors on the root side of a proposed split. For each three-coloring of the puncture, let $L_a$ be the set of paid neighbors colored $a$. For each ordered pair of distinct colors $a,b$ with $a$ absent among the free neighbors, record the Boolean interval
$$
                 L_a\subseteq S\subseteq P(v)\setminus L_b.
$$
The union of these intervals is *exactly* the list of allowed distal sets $S$. Its complement gives the local forbidden bipartitions. Indeed color the root $a$ and the new tip $b$. Every permissible coloring must give them distinct colors, since identifying equal colors would color the original quotient. In particular any proper mixed split with a side of total degree at most two succeeds. Delete a paid edge **on the small side**, use its original vertex color on the larger side, and use any color missing on the small side. Both sides contain paid incidences by the mixed hypothesis.

Apply this test independently to every tree edge of an equality expansion as in the [product formula](campaign54_forests.md#a-local-product-for-arbitrary-expansion-sizes). On deleting one equality, all other equalities contract, leaving exactly that split. On deleting an inequality every old coloring lifts by copying each component's color. Every enumerated split is checked directly by removing the equality, and each paid deletion is replayed with that equality imposed. Thus the intervals give an exact alternative to rerunning one graph test per split. With six paid neighbors of vertex 2 in LIV's nine-name witness, the only forbidden nonempty masks are 25, 38 and the full mask 63 in increasing neighbor order. This obstruction first needs both triples. The 87 archived anchored types through eight have no forbidden mixed split.

## When can more than one completion occur?

Any three-coloring of $P$ has either three equal old colors or exactly one equal pair. Every pair which occurs alone must be included. If there is even one such pair, all those compulsory edges suffice. If there are no colorings the empty set suffices. In the remaining case every coloring has all three equal. Each free edge then suffices by itself. This characterization offers an exact reverse test on any proposed example. In the ambiguous case each missing paid edge must allow the three terminals to be **rainbow** together, a stronger requirement than allowing any specified two to differ. In particular for each free edge $e$ the graph $P+e$ is edge-critical.

Use names 0,1,2 as terminals. Here are the smaller neighbors for names 4 through 13 of a graph with 25 paid edges. Names 0 through 3 have no smaller neighbors.

| Name | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Neighbors | 0,3 | 1,3 | 1 | 2,3 | 2 | 0,3,6 | 0,5,6,8 | 1,3,8 | 2,3,4,6 | 4,7,8 |

Literal enumeration gives 18 three-colorings, six for each common old color. Each paid deletion has a rainbow witness in the archive. Recoloring a fresh endpoint of a deleted edge with color four restores the edge. For each of the three single-edge completions and the entire triangle the verifier also checks all 208 indexed splits. For example, detach the edge to 4 at terminal 0 onto a fresh name joined to 0 by a paid equality. Every paid deletion again permits three colors, including deletion of that equality. The independent Boolean test imposes the equality explicitly. The [six-edge replacement](campaign54_forests.md#the-first-failed-mixed-split) on any paid edge gives arbitrarily large examples, since at three colors it realizes the old constraint and each deletion there permits equal endpoints.

## Excluding all smaller quotients

Omit isolated fresh names. A hypothetical smaller example has the following necessary properties.

1. Every vertex has degree at least three in $P$. For any vertex choose a completing edge avoiding it. The resulting graph is edge-critical and has no isolated vertices. Every vertex has a paid incidence, since a free terminal could be recolored if isolated in $P$. Deleting the vertex therefore permits three colors, and at most two neighbors would allow reinsertion. Likewise no open neighborhood in $P$ is contained in another. Choose a completing edge avoiding the vertex with the smaller neighborhood and copy the other's color after deleting it.
2. No vertex touches all three terminals. Removing a paid edge away from such a star would still prevent rainbow colors. Every terminal must have a neighbor in each alternative color in a monochromatic-terminal coloring. Otherwise it could be recolored separately. So the planted color classes have sizes $a\ge3$, $2\le b\le c$. Relabel them with the terminals first.
3. Within the terminals and within each remaining color class require adjacency rows in descending lexicographic order. Maximize the concatenation of all rows over these permutations. A pair out of order has its first differing column outside the two names, which are nonadjacent. Transposing the pair improves either that earlier column's row, by symmetry, or the first of the two rows. Hence the requirement preserves some representative.

The checker runs all **50** class-size triples up to thirteen. It uses edge variables only between different planted colors. For each possible edge, conditional on its presence, a private proper coloring of the other present edges fixes terminal colors to 0,1,2. The two endpoints must agree. On each candidate, enumerate nonmonochromatic, nonrainbow assignments in the three possible terminal patterns up to color names. A surviving assignment forces at least one potential edge joining like colors to be present in any true example. Add these clauses in batches and retry until the solver proves infeasibility or a genuine example survives. Every iteration eliminates at least the candidate if it has an unwanted assignment. The smaller cases all terminate by infeasibility. This is a finite SAT calculation with regeneration, without a separate proof file. The 14-name upper bound needs none of these solver exclusions.

The [LIV census](../artifacts/campaign54/forests.json) remains unchanged, including the fixed-edge tie at five, the seven-name equality classification and the maxima through eleven. Its unique-core observation now has a sharp endpoint for a fixed triangle. The free-clique guarantee is part of the proof. A forecast for larger old sets would have to replace the three terminal patterns with all possible collision partitions. An interesting reverse test for [union menus](campaign55_interactions.md) is whether recording the maximal split intervals directly can reduce the number of coloring witnesses needed. One witness can support several intervals, so an optimum based only on the count of intervals is suspect.
