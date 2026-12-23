# Campaign XLIII · From a local choice to an executable route

[Register](campaign43.md) · [Proofs](campaign43_proofs.md) · [Reproduction](fortythree/protocol.md)

## Which storage improvement is optimal?

Keep the [XLII storage conventions](campaign42_geometry.md). There are 48 operations and fifteen participating inputs. At peak 17 the excess over a file of capacity $c$ costs at least $(\mathrm{live}-c)_+$ at each cut. The sum, including the initial cut, is a lower bound on **duration**. An **opening** starts an absence. An absent value can remain out over several cuts. The two numbers count different events.

Take every addition whose parent is an addition with just one use, counting outputs as uses. Write the signed expression as $\epsilon(a+b)+z$. Replace it with $(\epsilon a+z)+\epsilon b$ or its companion exchanging $a,b$. The [enumerator](fortythree/compiler.py) gives twenty candidates. These are additions in one particular program. Multiplication count and outputs stay fixed.

| Pair and first retained operand | Duration at 14 / 15 | Openings at 14 / 15 | Minimum bans at 14 / 15 |
| --- | ---: | ---: | ---: |
| Original | 65 / 34 | 8 / 7 | 6 / 9 |
| 56–57, operand 45 | 62 / 34 | 9 / 7 | 6 / 9 |
| 62–63, operand 39 | 61 / 30 | 8 / 7 | 7 / 11 |
| **60–61, operand 40** | **58 / 27** | **8 / 7** | **6 / 11** |

These are all edits improving at least one original duration. Four edits fail peak 17, including the earlier 50–51 example. The [peak check](fortythree/transports.py) exhausts all remaining-operation sets at 16 for each edit. The search at 17 can start with an opening budget of $17-c$ since that many distinct absences are necessary at a peak. The [archive](../artifacts/campaign43/compiler.json) records the first budget realizing each floor and the preceding failed budgets. Values 999 and 1000 in the floor field indicate failure.

For the cut problem the state is the set of operations still to execute. The live set consists of produced values still used, counting outputs. A ready operation retires arguments at their last use. For the physical problem also retain the absent subset and openings used. Restore absent arguments before the read. The floor is attainable only when every cut has exactly its minimum number of absences. A step creates one result, so the necessary count can increase by at most one. A voluntary exchange of an absent value that is still usable for a fresh absence can be deferred until the old absence must end. Keep the old value out and the new one resident until the first read of the old one or the end of one of the absences. This preserves capacities and any fixed forbidden set and cannot increase openings. Thus the [search](fortythree/cut.cpp) opens only when forced. The live peak and duration bound remain lower bounds even with no absence restrictions.

A ban forces one identifier to stay resident whenever live. At the first successful budget, take the union of absent identifiers along a witness. Any successful obstruction must hit that support. Minimize the size of a hitting set by increasing cardinality. A schedule evading it supplies a new support. A failed exhaustive schedule search proves sufficiency of that ban. The successful schedules alone give a lower certificate for every smaller ban by finite set cover. There are 10,065 ban trials across 34 feasible cases. A ban can raise the budget required for the floor without destroying that arithmetic graph.

Each of the 144 original charts admits a bijection of the 63 participating nodes matching operation type, operands and output membership. Map each edit and its kept operand through it. The [transport records](../artifacts/campaign43/transports.json) give these maps. The same bijection takes all live sets, absent sets, opening counts and ban supports to their counterparts. The signed program is replayed separately in each chart using the physical order, or a topological order on the four peak failures. Thus there are 144 implementations per case, with just one structural optimization per edit. This does not certify reuse between arbitrary residual states after forgetting absences.

## What a geometric score can recover

Use the [marked residual graph](campaign42_geometry.md#which-identities-can-be-forgotten) with exact verification of adjacency and output flags. Three rounds of colour refinement give price-pure classes on both feasible test graphs. Each still has nine pairs whose child menus differ. A menu is the multiset of child isomorphism class and total continuation bill, with a failure symbol for dead ends. For each fourth-round colour record the pairs distinguished by its count. The smallest union covering all nine needs **four counts on each graph**. This minimum is over individual colour counts. It does not bound arbitrary functions of the graph. The selected identifiers belong to separate colour dictionaries.

For steering, consider only peak-legal children from which a full continuation exists. Every viability query is paid by counting the ready candidates examined in the memoized search. At ties in the immediate live count, build a five-bin histogram of the next offers. Record excess 0, 1, 2, 3 or no feasible continuation. The profile rule sorts by failures, cheap offers and high-pressure offers. The distance rule sorts by failures and then by the hyperbolic distance from the smoothed offer profile to the terminal profile using the [XLI map](fortyone/guide.py). This measures the effect of a decision on its available next steps. It uses no numerical value of the optimal continuation in the decision rule. Viability itself uses global information.

| Rule | Original walk | Ready checks | Sum of regrets | Edited walk | Ready checks | Sum of regrets |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Live count | 75 | 15,452 | 712 | 73 | 16,796 | 2,352 |
| Profile | **73** | 15,968 | 727 | **66** | 19,047 | 1,978 |
| Distance | 77 | 15,651 | **695** | 68 | 18,698 | **1,945** |
| Ordered bins | 77 | 15,633 | 905 | 68 | 18,687 | 2,791 |
| Exact cut optimum | 65 | — | 0 | 58 | — | 0 |

For a chosen arc $m\to y$ the regret is $(\mathrm{live}(y)-14)_++V(y)-V(m)$. It telescopes along one walk. The table instead sums it over all viable branching cuts, including many that the initial walk never visits. This explains how the best aggregate score loses both complete walks. Arithmetic replay checks all eight paths. The [records](../artifacts/campaign43/residual.json) also give full-panel counts. On this run the live, profile, distance and ordered evaluations used 0.225, 0.314, 0.439 and 0.276 CPU seconds on the original, then 0.801, 0.792, 1.517 and 0.839 on the edited graph. These times exclude building the reference optima and colour classes.

## When do deletions preserve the optimum?

For the [jet observations](../artifacts/campaign43/jets.json), choose two edges independently priced $u,v$ and let $w$ be the common price for the others. At a mixed answer fibre, each splitting query pays the total incident weight in the fibre, then the two independent subproblems. Retain the componentwise minimal triples of coefficients. Clip the nonnegative price simplex $w+u+v=1$ against all comparisons at the root. Integer homogeneous vertices retain the exact walls. The [generator](fortythree/jets.py) records one copy for every group of edge pairs with identical triples. A lower-dimensional tie can be evaluated from the adjacent closed cells.

The five calculations include repeated controls with the same labels on this sample. Each of bits 128, 256, 512 is zero at all 34 endpoints. It never splits a fibre, and the added monomials vanish. This proves independence for arbitrary nonnegative edge weights even beyond the two-parameter plots. The [disclosure intervals](campaign43_proofs.md#a-partition-into-boolean-intervals) have a different proof, based on actual legal deletions. The jet experiment supplies no converse from a zero mixed **price** to a realizable deletion square when labels or feasibility change.

## Finite extensions of the first unequal Pascal cell

Use the same [common price hypotheses](campaign41_geometry.md#every-translated-unit-square) and Klein map. For a finite set of sites let $z_S$ denote the price of each nonempty subset. Fix singleton prices at zero, pairs at distance and triples at half perimeter. Impose
$$
z_{S+i}\ge z_S,\qquad z_{S+i}+z_{S+j}\ge z_S+z_{S+i+j}.
$$
Here $S$ is nonempty and the added elements are outside it. Telescoping the second inequality gives submodularity on intersecting subsets. Set equality in the first whenever the added point lies strictly inside a triangle already in $S$. Optimize the price of the four corners $(0,0),(1,0),(1,2),(0,2)$.

| Added lattice sites | Minimum | Maximum |
| --- | ---: | ---: |
| None, either or both vertical midpoints | 1.0503802944 | 1.0999996549 |
| $(3,0),(0,5)$, with or without $(1,1)$ | 1.0553246718 | 1.0999996549 |
| $(8,0),(0,16)$ | 1.0715152120 | 1.0999996549 |

The floating-point optimizer only selects a basis. For its active matrix $B$ and right-hand side $R d$ in pair distances $d$, [reconstruct](fortythree/diameter.py) $B^{-1}R$ over the rationals. Every slack is checked as an identically zero coefficient vector or a strictly positive interval at 55 decimal digits. The signed objective row of $B^{-1}$ supplies nonnegative multipliers on all inequality rows. The [records](../artifacts/campaign43/diameter.json) give the bases, nonzero dual weights, objective coefficients and outward enclosures in trillionths. Thus both endpoints are attained on each tested finite domain. Extending an optimizer to every lattice site remains a separate problem. No rotation of the distinguished corner passed the earlier 999-direction screen.

### Sending prices back to operation words

On the four nontrivial graphs give the two kinds of change separate accumulated sets with shared anchor $(0,0)$. A change of saved operand uses the first set, all other changes the second. Map the common suffix length modulo three to the other corners in cyclic order. This assignment is a test convention. Keep the vertex, list of purchased orders and both sets, pruning only when a previous pair is contained componentwise. Compute the Pareto frontier at two lower prices and the common upper price. Uncoupled moves use the full cell and the sum changes from 1.456160 to 1.505779. Coupled moves need only smaller subsets at the optimum and stay at 1.247281. With allowances two through four, every minimal alternative still buys $(19,26,20,24)$ first. The retained routes explain why a price interval alone cannot force a new first purchase here.

For the two failing 40-vertex frozen components use the [better-neighbour criterion](campaign42_proofs.md#all-connected-induced-restrictions). Whenever two better neighbours of a vertex are unconnected, their edge is compulsory because the induced three-vertex path has two sinks. Adding edges may create new such paths. Closing under all surviving priorities forces 364 edges and then 18 more. This is minimal by induction. Both graphs become complete. In reverse, write each word as a permutation matrix. A transposition replaces it by the old matrix plus one signed rectangle $(e_i-e_j)(e_y-e_x)^T$. Adding every missing such pair already gives the forced completion. The [direct replay](fortythree/links.py) checks every entry and each priority. The result concerns the two marked components, without a claim about all operation graphs.

## A finite Walsh placement control

A new order supporting a superset of graphs can emulate a smaller order for the optimized sign bill by ignoring any extra eligibility. Thus each retained coverage set is either resident coverage or bounded below by the minimum over maximal fresh supersets. The two overlapping-swap panels contain 27 and 9 distinct coverage sets. Only 16 and 8 maximal fresh sets need independent sign optimization.

To test a physical tie to the small Walsh problem, project the order onto labels 18 through 21, using their relative positions on both four-port axes. This is an explicit additional placement charge, with no identity assumed between the large program and $H_4$. Of 5,121,600 unordered signed pairs with repetition, 32 yield exactly three residual entries. For each of 24 port orders minimize the two median-star lengths plus unit horizontal and actual vertical distance for every unit of correction. The minimum costs 23 in sixteen orders and 25 in eight. Exact entries of $H_4$ are restored in each case.

At the best fresh sign orders both projected placements cost 23, also achieved by resident duplicates. Thus even a two-unit placement saving elsewhere cannot overcome the sign gaps. The [combined bills](../artifacts/campaign43/crossing.json) are 443,699 versus 445,963 and 454,895 versus 455,783. This gives a bound for the tested cycles only.

## Named witnesses and based corrections

The [tree reconstructions](fortythree/pins.py) use the actual retained regional rules and Fitch joins. For each of the two sets of five named trees, three yes/no questions are necessary by counting and sufficient by the explicit triples. The owners' probes all return the same pattern within a set. Every varying clade is absent from the three available owner pools. Within this decomposition, the earlier 83-step all-negative path therefore requires three additional probes, achieved by the archived schedules. The conclusions concern these named representatives and the retained pools. Changing representatives or redesigning the owner families is open.

The same issue of simultaneous compatibility appears for the coloured 4, 6 and 9 cycles. The [common-time test](campaign42_geometry.md) leaves 36 shifts among 216. For based commutator words $A_i$ before and $B_i$ after the shift, the correct right multiplier is $(A_1A_2A_3)^{-1}B_1B_2B_3$. The independent product $\prod A_i^{-1}B_i$ agrees through Magnus degree three and differs at degree four for 33 shifts. At times 0, 12 and 24 the first two ports are fixed and those factors cancel literally. For the noncyclic control, an odd permutation prescribed on at most $n-2$ positions can always be extended evenly by exchanging two unused images. Specifying $n-1$ determines the forbidden permutation. The [enumerations](../artifacts/campaign43/knots.json) check all subset sizes for $n=4,\ldots,7$. Pairwise consistency is specific to the cyclic congruence test.

## Common edges of the emergency-price cells

Write the price in the archived coordinate order as $a+bx+cy+dz+et$, with $z$ the normalized capacity fee and $t$ the emergency charge. For every full-dimensional winner that misses all corners, the [clipped cells](../artifacts/campaign43/witness.json) contain a nonzero segment along each of $(x,0,1,0)$ and $(x,0,1,1)$. For example, in instance 19 the form $(4,340,4,192,2)$ wins on both edges for $31/105\le x\le31/75$. Each endpoint is compared with all other archived winning forms. Convexity gives the entire segment and its interpolation with the segment at the opposite emergency price. The observation holds on this panel. It supplies no general rule restricting an arbitrary affine winner to the boundary.
