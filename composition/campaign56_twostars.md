# LVI · Two trees for every translate

[Plan](campaign56_plan.md) · [Concealed lists](campaign55_blindsuffix.md) · [Square channel](campaign54_shellbasis.md) · [Four-write model](campaign55_shellcuts.md)

## Predictions and tests chosen before execution

The [LV component obstruction](campaign55_blindsuffix.md#why-the-dimensions-and-reading-prices-are-sharp) predicts that two writes and one erased coordinate on $k+c$ rows require a worst cost at least $\lceil k/c\rceil$ on an integer channel containing a $k$-element list. Test the following two constructions on **all translates** of a square shell for $c=2$. In the return direction predict the same sharpness on the three concealed suffix problems for $c=3$. For that test try simultaneous list balancing and a separate edge placement in each of the three classes. Verify the signed cuts, including both sides of each erasure. No assertion about a particular search heuristic or seed is at stake. As a stricter control try four writes and the single-list optimum on the two banks of the ordered board. The balanced path construction requires fixed endpoints and a path on every saturated bank, a constraint that could obstruct this transfer.

## Exact two-write construction

For a public jump $r\ge1$ put $m=2r$. On the square shell of *any* centre there are $k=4m$ destinations. Keep two sets of $m+1$ coordinates $U_{i,b}$ and two sets of $m$ coordinates $V_{j,b}$, where $b$ is zero or one. At $(x,y)$ let
$$
i=x\bmod(m+1),\qquad j=y\bmod m,\qquad
a=\lfloor x/m\rfloor\bmod 2,\qquad b=\lfloor y/m\rfloor\bmod 2,\qquad c=a\oplus b.
$$
Write **one difference**. Two choices work.
$$
\begin{array}{ll}
\text{fixed banks}& U_{i,c}-V_{j,c},\\
\text{changing components}& U_{i,b}-V_{j,c}.
\end{array}
$$
This takes $k+2$ coordinates. Every translated full boundary gives two trees of $2m$ edges each.

Indeed, list the full top and bottom sides, corners included. The two sides have common $j=j_0$. For each of the $m+1$ consecutive values of $x$ the two values of $b$ are opposite. In the fixed version every $U_{i,c}$ joins $V_{j_0,c}$. In the changing version $U_{i,b}$ joins $V_{j_0,a\oplus b}$, where $a$ is determined by the **representative of $i$ in this interval**. Both versions make two stars on disjoint vertices. For each of the other $m-1$ values of $j$, the left and right side points have opposite $a$. They attach both $V_{j,c}$ as fresh leaves to the appropriate stars. In the changing version the two side values of $x$ are still the representatives of their residues in the horizontal interval. Thus each star gains $m-1$ leaves. Translating the interval one step can change the bank of an existing $U$ vertex. For instance replacing $x=0$ by $x=m+1$ reverses $a$.

Deletion of any subset of destinations keeps a forest. For one coefficient remove its edge, and sum the received entries on the side of its tree avoiding the erasure, with sign chosen by the incidence of the desired edge. This is a true integral inverse with at most $2m=4r$ reads. The lower bound on a full list is immediate by reducing modulo two. Each column has two odd entries since one could disappear. Independence forces a forest with exactly two components, including isolated vertices. A largest tree has at least $2m$ edges. Lose one of its leaf rows. For the incident coefficient a binary inverse must take value one on all remaining vertices of that tree. These give matching bounds for every board containing one full list, including any ordered board of radius at least the jump. At jump four even two writes therefore beat the previous dimension-33 price of 17 when a 34th row becomes available.

## A test for reusing a fixed change of coordinates

An appealing way to transfer the LV balanced readback is to apply a common integral matrix to the outputs of a fixed two-write sender. Here is a necessary condition even if there is **no** limit on the resulting writes. In one fixed bank with $k_0+1$ vertices, consider lists whose restrictions to the bank are spanning trees. Normalize the resulting coordinates so their unique relation is their sum. This is possible since every maximal minor is a unit up to sign, and works for all those trees at once since each ordinary tree spans the same zero-sum lattice.

For even $k_0=2d\ge4$ attaining $d+1$ reads under every single loss forces every reading modulo constants to be, up to sign, an indicator of a $d$-set. Indeed each distinct coordinate value must have multiplicity at least $d$ after taking all erasures in turn. There are exactly two such values and their difference is a unit, since the dot product on the desired column must be one. No two independent readings of this kind can have sum or difference of the same kind. If two $d$-sets overlap, all four membership patterns occur for distinct sets. The sum or difference then has at least three values. If they are disjoint, the union leaves only one vertex outside.

On the ordinary side the readings of a tree are indicators of edge cuts modulo constants. Their additive relations persist under any common change achieving an integral inverse, because the induced map on the zero-sum lattice is an isomorphism after the normalization above. Thus the appearance of two singleton cuts and their two-vertex union, possibly in **different** trees, prevents a common optimum.

This happens for the fixed banks on the translated squares at every jump. Choose a bank and an endpoint of a horizontal side with coarse parity $a$. Among the $m-1$ interior $y$ values exactly one can have the required parity $b=c\oplus a$. Slide the interval across a multiple of $m$ to arrange this. Removing that endpoint's horizontal edge isolates its $U$ vertex and just one $V$ leaf. The leaf can also be isolated alone. In another translate the same $U$ vertex is an interior horizontal point and can be isolated alone. At jump four this excludes nine reads **via a common postprocessing in either fixed bank** on all full translates. Independent mixing of the banks in a general sender is outside this exclusion, as is designing a different sender from scratch.

Return this test to the hidden-sender suffix family. Look for an obstructing triple in each two-bank LV assignment and the new three-bank one, using only lists that saturate the bank under study. If no such triple exists, the condition gives no conclusion there.

## The concealed control gives a positive and a negative test

For odd $k_0=2d+1\ge3$, the same argument forces cuts of exactly $d+1$ vertices. Disjoint cuts are complements and therefore dependent modulo constants. Two independent cuts overlap and again realize all four patterns, excluding the sum. This permits testing the smaller length-one banks too.

For the three-bank comparison I used the actual [independently constructed LVI assignment](campaign56_threebanks.md) on the common menus. A separately prepared assignment search was therefore unnecessary. Here [the panel](fiftysix/twostars.py) reconstitutes every list from the 32 public labels and checks all signed cuts on distinct lists. The count of losses with repetitions charged is in the companion study.

| Suffix length | Rows | Distinct lists | Edge and loss cases | Sharp reads | Banks obstructed in LV / LVI |
|---:|---:|---:|---:|---:|---|
| 1 | 19 | 703 | 68,400 | 6 | 2 of 2 / 3 of 3 |
| 2 | 159 | 5,207 | 9,428,382 | 52 | 0 of 2 / 0 of 3 |
| 3 | 1,095 | 3,119 | 106,407,720 | 364 | 0 of 2 / 0 of 3 |

The last column concerns only the three-cut obstruction on saturated lists. For instance in LV bank zero at length one the cuts are $\{2\},\{3\},\{2,3\}$ on nine vertices. List 2 and column 11 give the first, list 988 and column 16 the second, and list 2 and column 16 their union. At this length even unbounded writes cannot attain the separate one-bank read optima via a common linear change in each bank. At length two each bank had nine saturations and just four distinct singleton or two-vertex cuts in those saturations. No triple of the tested form occurs. At length three each bank has exactly one such list. For that one list by itself, the edge coordinates can be postcomposed with the [balanced code](campaign54_shellbasis.md) since the tree is an integral basis of the zero-sum lattice. This says nothing about readback on the nonsaturating lists.

For the public construction a direct check on all residue pairs through jump six compares fixed and changing components. Translation by $2m$ in $y$ leaves all labels unchanged and translation by $2m$ in $x$ rotates the $U$ residues together. At $(R,r)=(12,4)$ both versions use 404,755 reads across 262,752 coefficient and loss cases on the 621 nonempty ordered lists. The 16-read maximum is optimal with at most two writes. The [archive](../artifacts/campaign56/twostars.json) gives the indices of every positive obstruction in the last column. A `cuts` row gives capacity, saturated list count with repetitions, number of short cuts, two singleton vertices with their list and column addresses and the union's address. [Tests](../test_composition56_twostars.py) remove a coordinate literally.

One direction of the transfer extracted a geometry-free two-write price from the hidden component argument. The converse inserts overlapping translates into a common change of coordinates and predicts an obstruction in the shortest hidden menus, with longer lengths acting as controls. Pricing erasures per visible list does not guarantee simultaneous repricing of all the lists in one basis.
