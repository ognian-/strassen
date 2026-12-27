# LV · A two-bit message halves the installation at nine steps

Use the [calibrated compass](campaign54_walkfaces.md). The encoder knows the multiset of directed spatial edges of a balanced $E,N,D$ walk. It sends a summary **of the counts alone** before sites are chosen. The decoder later learns all the counts. Public wiring and selection rules are fixed across all cases.

At $n=3$ each of the 1,076 count tables must be assigned to a menu with at most twelve sites. For either based order or the spatial cycle, **four messages are necessary and sufficient**, even allowing all 54 locations and arbitrary joint topological readings. Exactly the same four-message price holds if the reader selects sites from the fixed 24-site inner installation before seeing the full counts. The latter saves reads, leaving installation unchanged.

For every $n\ge3$ at least **two bits** are needed to halve the $6(n-1)^2$ location price, and **four bits always suffice**. Thus a bounded message already buys a quadratic saving in the number of locations. [Full disclosure](campaign54_walkbits.md) costs linearly many bits in the worst case and [takes installation down](campaign54_walkfaces.md#selecting-after-the-counts-arrive) to $2n-\lceil(\sqrt{8n+1}-1)/2\rceil$.

[Protocol](fiftyfive/motion_plan.md) · [Census](fiftyfive/motionsummary.py) · [Menus](fiftyfive/_motionmenus.py) · [Order prices](fiftyfive/_motionbill.py) · [Archive](../artifacts/campaign55/motionsummary.json) · [Checks](../test_composition55_motionsummary.py)

## An exact test for any size

A history is an ordering of $n$ copies of each direction from the origin. A reading is the reduced signed crossing word of the selected punctures along the walk, taken up to conjugacy for unbased recovery. Coordinates, rays and site numbering are [LIV's](liv_pilot/punctures.py). For a count class construct the complementary faces of its occupied graph by joining the triangles across every unused edge, including the exterior. Punctures outside bounded faces add nothing. One point in any bounded face suffices to represent every point in that face. Indeed any homotopy avoiding one can be taken to avoid a whole small disk around it by radial projection, and a finite collection of points of that face can be moved inside the disk while fixing the graph. The same argument pushes exterior points beyond the homotopy. The comparisons use homotopies with the mark fixed in the based case.

For every subset of bounded faces, keep one representative per selected face and compare all histories of the class. If two targets remain confused, the union of **unselected** bounded faces must be hit. Keep inclusion-minimal such obligations. This gives both necessity and sufficiency. It also gives an exact, expensive finite recurrence for the first summary size. For each menu $U$ up to the cap compute the collection $A_U$ of classes for which it meets every obligation. With $F(\varnothing)=0$ use
$$
 F(S)=1+\min_{U:\,s\in A_U}F(S\setminus A_U)
 \quad\text{for any }s\in S .
$$
The message count is $F$ of the whole universe. This is a covering problem on classes. Compatible pairs of classes would be insufficient evidence for a common menu.

For the nine-step lower bound keep **only singleton obligations**. A menu meeting the class must contain all those sites together. The SAT calculation uses one variable per site per menu, a sequential counter for each cap, and one assignment clause per distinct demand. Each possible assignment implies all its demands. Sort classes first and name menus in order of first use. Thus class $i$ starting at one need only consider the first $i$ menus. Infeasibility with three follows by replaying the finite decision problem. The archive stores positive witnesses and the verifier regenerates the negative instances using CaDiCaL through PySAT. No standalone resolution trace is required to run it.

For the upper bound use the stronger requirement of decoding from just the [winding and exterior coefficients](campaign54_walkmenus.md) $s,K$ or $s,Q$. A pair of different targets gives a list of supports of differing coordinates. Some one support must be wholly retained. Equivalently, every minimal transversal of that list must meet the chosen set. After taking minimal obligations by class, the full word and these coefficients have **identical** obstruction families on all tested nine-step classes. The four menus can be chosen entirely inside the original inner panel. Independent tests project the actual rays directly onto those sites. Agreement at higher degree or larger $n$ is not assumed.

### Why three menus pass the pair test

There is a second lower certificate without a SAT solver. It sends the [twelve-step method](campaign55_motionlarger.md) back to nine steps. For each count class combine all its compulsory single sites into one set $H$. There are 155 distinct nonempty demands for marked walks, 128 for free ones. For each of the 24 compulsory sites put $D_v=\bigcup_{H\ni v} H$. Draw an edge when two sites occur in the same demand. Both graphs have 12 closed neighborhoods of size seven, six of size ten, six of size thirteen.

Relax the problem to covering **each edge** by a menu containing both endpoints. A demand with three sites may now use a different menu for each of its three pairs. First remove redundant occurrences from a hypothetical three-menu bank. A site is private if present in only one menu. If private to menu $i$, its whole neighborhood must lie there. Write $A_i$ for the union of such neighborhoods. Conversely if $D_v\subseteq A_i$, then $v$ is private to $i$, since every other occurrence could be removed. This reasoning also applies with arbitrary additional demands from the original list. Thus to test both problems we can enumerate just unions of neighborhoods under the cap, computing the forced private sites $P_i=\{v:D_v\subseteq A_i\}$.

The [calculation](fiftyfive/_motionprivate.py) starts with the empty set and successively includes or skips each neighborhood. It finds **43 unions** including empty. Private sizes one through five occur 12, 6, 6, 12 and 6 times. For three menus of twelve, counting one occurrence per private cell, at least two per other cell and three on the common intersection forces
$$
 \sum_i |P_i|\ge 2\cdot24-3\cdot12+|A_1\cap A_2\cap A_3|.
$$
All three private sets must be nonempty since two can contribute at most ten. Also $P_i\cap A_j=\varnothing$ for $i\ne j$. These tests leave just sixteen unordered triples, twelve of sizes $(10,11,12)$ and four of sizes $(11,11,11)$ for the neighborhood unions. All have exactly twelve private cells. Hence every other cell occurs exactly twice and all slots are necessary. In each triple three distinct nonprivate cells still need one occurrence apiece. Assign each of the three to a menu, rejecting duplicates and overflows.

This leaves **20 banks. All 20 cover every compulsory pair**. Two menus would partition the connected graph, which is impossible. Yet two actual demands suffice to defeat every bank of three.

| Three compulsory cells | Circuits at the origin | Banks missing just this demand among the two |
| --- | --- | ---: |
| 1, 28, 37 | END, NDE, DEN | 6 |
| 10, 19, 46 | EDN, NED, DNE | 6 |

Eight banks miss both. To see the demands directly, compare the two cyclic orders of each trio. They have identical spatial edge counts and different turns. Omitting any member contracts that triangle and leaves the same cyclic order of the other two. For a based witness to an omission, keep one surviving circuit first and interchange the remaining two. The two walks chosen may depend on the omitted cell, but their directed table is independent of it. Thus the original decision needs a fourth menu even though the entire pair graph fits in three. The [independent tests](../test_composition55_motionprices.py) delete individual sites from actual rays and check every bank against the resulting graph.

### Disclosure and marking

| Information available | Cap | Based messages | Free messages |
| --- | ---: | ---: | ---: |
| Counts summarized, no first edge | 12 | 4 | 4 |
| First edge learned only by decoder, summary still of counts alone | 12 | 4 | 4 |
| Summary may depend also on first edge, same bank across edges | 12 | 3 | 4 |
| Public first edge, separate bank for each edge | 12 | 2 | 2 |
| Public first edge, halve the smaller conditional baseline of 16 | 8 | 4 | 4 |

For the second row merge obligations from all first-edge subgroups of a count class. For the third let the encoder see the first edge, with the decoder also learning it. For the last rows the selector sees the first edge too. A separately transmitted first direction costs two fixed bits. Complete counts before selection require at worst four sites, or three based and four free with that public first edge. In every case count sites jointly, so a single subset must resolve the whole announced class before any answers arrive.

Repeating the neighborhood calculation for the second row and for the free target in the third gives the same sixteen triples, twenty banks and two failing demands. For the marked target in the third row, connectedness of the 24-site graph excludes two menus. With the first edge public there are sixteen compulsory sites, already excluding one menu at cap twelve. At cap eight there are fifteen neighborhood unions including empty. Each contributes at most three private sites, eight are required, and no triple passes the two compatibility tests. These lower checks apply separately to every first edge.

An unknown time origin with only free observations cannot recover the based target at any price. The free classes have 822, 324, 70 instances with one, two, three distinct starts at the origin. Even after revealing the first edge there are six classes still having three. More generally the maximum is $n$. Consecutive visits to zero require at least three edges. Insert a single $EDN$ among $n-1$ copies of $END$ in any of the $n$ slots. These rotations all start with $E$. A rank among the possible starts on the decoded free cycle restores the mark in $\lceil\log_2 n\rceil$ worst bits, sharply. The literal line drawing uses positive displacements $1,3,6$, and sorting its edges already recovers the order. The closed compass loop comparison does not apply to that line.

**One lost copy.** Every singleton obligation now forces two physical copies. With cap 24 the lower test is therefore unchanged, and duplicating all selected sites suffices. Halving 48 to 24 needs the same messages. A loss of the whole cell is fatal for the affected singleton classes at any replication, even with full counts. Any repair then needs a new measurement type.


## Why one bit cannot suffice

Write $m=n-1$ and $H_m=\{(x,y):\max(|x|,|y|,|x-y|)\le m\}$. Every one of its $6m^2$ triangles is [individually compulsory](campaign54_walkfaces.md#why-the-interior-and-the-directed-counts-suffice) in some count class. Two menus of half size would partition them. We show that all triangles would have to belong to the same part.

At any vertex in $H_{n-2}$ choose a balanced base walk with $n-2$ of each step through it. Such a vertex is the projection of three counts between zero and $n-2$, by shifting $(x,y,0)$ by a common amount. Insert two different incident directed triangle circuits in either order. The counts agree. If the swap changes the cyclic turn table, both cells are compulsory **in that one class**. Omitting either contracts its triangle and hides the swap.

Here is the local connectivity test. Write the base incoming and outgoing letters as $a,b$ and the first and last letters of the inserted circuits as $(i,j),(k,l)$. Each ordered pair of distinct letters defines one of the six incident triangles. Join the two triangles whenever the multisets
$$
 \{(a,i),(j,k),(l,b)\},\qquad \{(a,k),(l,i),(j,b)\}
$$
differ. The six-vertex check gives a connected graph for $a=b$. For $a\ne b$ it gives a component of five and isolated $(b,a)$. At a nonzero vertex the prefix and suffix are both nonempty. At least one of them contains two distinct letters since together they use all three. Permuting these letters to change the incoming or outgoing step removes the possible isolation. At zero one can choose two different boundary pairs directly. Adjacent vertices of $H_{n-2}$ share incident triangles, and every triangle of $H_m$ touches this smaller hexagon. This proves the contradiction for both targets.

## A bank of at most sixteen menus for every size

Let $x,y$ denote the two projected coordinates. If the occupied ranges have widths at most $m$ and lie in $[-m,m]$, cover each by an integer interval of length $m$ containing zero. Its left endpoint belongs to $[-m,0]$. Split these $m+1$ integers into consecutive bins of at most $1+\lfloor m/4\rfloor$ elements. Each coordinate needs at most four bins. The message sends the two bins. Within $H_m$ select the triangles of the rectangle swept by the intervals of these bins.

Each side is at most $5m/4$. The largest possible area after imposing $|x-y|\le m$ is $3m^2/2$. Indeed enlarge to a square of side $5m/4$ and center its difference coordinate for maximum strip overlap, using the symmetric triangular density of $x-y$. The two clipped corners subtract $(m/4)^2$. All cuts are lattice lines, so there are at most $3m^2$ triangles. Every omitted inner point is outside the containing rectangle of the walk, in the unbounded face. Hence the selected points give the same distinctions as all inner punctures.

The exceptional case is a width of $n$ on at least one axis, since the path starts at zero and the total positive variation on each axis is $n$. Suppose it is $x$. From the minimum to maximum along the cycle all $E$ steps occur and no $D$, and conversely on the return. There is exactly one $E$ crossing and one $D$ crossing of each unit column. This fixes their cyclic order and the actual edges from the table. The intervening $N$ runs are forced by their endpoints. Free recovery is automatic.

For based recovery only two distinct visits to the origin could remain, one on each monotone portion. If zero is extremal there is only one possible visit on its single vertical run. Otherwise the two arcs from zero back to zero stay on opposite sides in $x$ and each has a nonzero winding on an incident triangle. To see the latter, cut the positive arc at $x=1/2$. Its east edge is at height $a\ge0$ and its descending edge at $1/2-b$ with $b\ge0$, both $a,b$ integers. The interval between them includes one of the half-unit sections of an origin triangle at this abscissa. On the negative arc at $x=-1/2$ the two heights are $a-1/2$ and $-b$. The same conclusion holds. Thus the two winding vectors restricted to the six central triangles are independent. Swapping the arcs changes the second exterior coefficient by twice their wedge. The $y$ case follows by interchanging coordinates. Send any bin pair containing $[-1,1]^2$ for these exceptional tables. Such a pair exists since $m\ge2$.

All selections depend only on the directed counts. The direct based check passes all 34,650 twelve-step words as well as the nine-step test. The gap between two and four fixed bits beyond nine steps remains a question about simultaneous, mutually compatible choices of cells.

## Finite price of sharing a sensor order

Use the first admissible menu in the archived bank for each count table, install twins and receive one reported loss or a clean report. Now disclose the full count table to the reader **before** its final choice of subpanel. This is a second information order. The reader chooses a sufficient set in a burst, obtaining one joint reduced word. Different menus may have different permutations but all count classes assigned to the same menu must share its ordering in the prefix experiment.

* Charge eleven bits for one of 1,076 count tables, two bits for the early message, and five for the status among at most 24 installed copies and the intact case.
* A remote command costs seven bits per addressed live physical copy in the doubled 54-cell inventory. Alternatively, with the menu and number $k$ of calls known and live copy selection local, rank the ordered subset among $(M)_k$ possibilities on a menu of size $M$. A reader holding the table and rule needs no address transmission. The archive prices all three.
* A nonempty answer has $\lceil\log_2(9k+1)\rceil$ bits of length and $\lceil\log_2(2k)\rceil$ per signed letter, including the cyclic reduction when free. Empty panels cost no answer bits. The ordered installation itself, if sent once instead of public, costs $\lceil\log_2(54)_M\rceil$ bits with its size known. All four descriptions together cost 266 based or 272 free.

For each panel subset $S$ and last site $j\in S$, price all classes first made sufficient on going from $S\setminus\{j\}$ to $S$. This depends only on the two subsets, by the obstruction test. Let $c$ be the sum of those charges and $d$ the largest. Extend each attainable pair of peak and sum $(p,t)$ to $(\max(p,d),t+c)$ and retain the nondominated pairs over all choices of $j$. Prices for classes stopping at the empty prefix are constant. All extensions preserve dominance, so this gives the exact frontier. Continuing past sufficiency cannot decrease this tariff. Projection can only shorten the reduced word. For unrestricted subpanels minimize total over the inclusion-minimal hitting sets within each assigned menu.

At each candidate peak use the **same cap** on every menu. Sum the least attainable totals below or at that cap. Between consecutive peaks in the union of menu frontiers no new option appears. A local peak minimum can discard a cheaper prefix whose larger maximum will be hidden by a later bill or another menu. The earlier orders attaining peak 144 cost 101,774 based and 63,491 free. Keeping the trade-offs reduces both totals at the same peak.

| Reading restriction | Based total | Based worst | Free total | Free worst |
| --- | ---: | ---: | ---: | ---: |
| Prefix in site-number order | 112,615 | 154 | 68,049 | 147 |
| Prefix minimizing total | 89,658 | 184 | 61,560 | 147 |
| Prefix minimizing worst, then total | 93,556 | 144 | 61,642 | 144 |
| Any sufficient subpanel, minimum total | 58,660 | 73 | 45,972 | 73 |

These are complete primary bills with remote physical addresses over the uniform list of 1,680 marked histories, excluding the optional once-only setup. The archive gives sums and maxima in column order for calls, answers, physical addresses, ranked addresses, primary total, ranked total and local total. A shared order chosen for mean price can actually raise the peak. The optima concern the indicated banks and assignments. Unrestricted joint coding or redesign of the banks for traffic is a different optimization. Eleven bits suffice to name a complete history directly in this finite example.

The [archive](../artifacts/campaign55/motionsummary.json) gives one attaining order per menu at each peak. The complete based frontier in (peak, total) is
$$
 (144,93556),\ (147,91564),\ (150,91467),\ (154,89904),
 (157,89777),\ (167,89701),\ (177,89685),\ (184,89658).
$$
The free frontier has just $(144,61642)$ and $(147,61560)$. A second dynamic program projects the actual words and minimizes only the sum under a fixed cap. It verifies every point by replaying the orders and checking the optimum **one bit below** every listed peak plus the uncapped optimum.

**Transfer.** Each legal swap of triangle circuits preserves its directed table. Taking the union over tables generates a connected incompatibility graph. Sending that graph back to the installation problem rules out a single early bit. The two triple demands then rule out the last three-menu candidates. Sending the installation inequalities back to actual ray paths reproduces full recovery at bounded degree here. Test the bounded-degree return at twelve steps, where higher degrees can already matter in other observation models. A collision of the bounded-degree reading inside a count class separated by the same full-word subpanel would refute that extension.

