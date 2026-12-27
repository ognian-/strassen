# Winding on a schedule and order on a moving walk

[Lead](campaign55_plan.md#lead-question) · [Integral quotient](campaign55_squares.md) · [Earlier walks](campaign54_punctures.md) · [Algorithms](fiftyfive/toward.py) · [Data](../artifacts/campaign55/toward.json) · [Checks](../test_composition55_toward.py)

**On two lists, one cell reading per variable frozen block is necessary and sufficient.** On triangular walks the spatial winding test has a missing time coordinate. Even after adjoining the based spatial word and *all* additive readings with that time coordinate, three marked faces suffice to defeat the test at nine steps. Five symbols in a single permutation reading on the full count states suffice and are necessary to restore all 22 components of this example.

## What to buy on two lists

Allow arbitrary missing arcs, require at least one path, and further allow specified square exchanges to be barred even when both orders are possible. Use the bit $b_{ij}$ for $X_i$ before $Y_j$. Its difference from the reference path is the relative winding of their loop about this cell, up to convention.

The arrays are monotone, decreasing in $i$ and increasing in $j$, with fixed margins $b_{i0}=0$, $b_{i,n+1}=1$, $b_{0j}=1$, $b_{m+1,j}=0$ on the respective rows and columns. Every such array gives a unique interleaving by inserting each $X_i$ after the number of zeros in its row. Deleting the arc for $X_i$ at height $j$ forces $b_{ij}=b_{i,j+1}$. Deleting the arc for $Y_j$ after $i$ X steps forces $b_{ij}=b_{i+1,j}$. These constraints are exact.

Collapse mutual implications of the inequalities and propagate the forced constants. The remaining blocks form a partially ordered set. Every pair of distinct remaining blocks differs on some assignment, by taking a principal up-set. Thus one can obtain the same blocks simply by grouping identical nonconstant columns of the table of legal words. Freeze every block of more than one cell and every block meeting the barred square list. All other changes by one block are adjacent legal swaps, since changing a single comparison between otherwise fixed total orders exchanges consecutive items.

Two assignments agreeing on the frozen blocks can be joined by shrinking both up-sets to their intersection, taking minimal excess elements first. This takes exactly their Hamming distance in cells. Conversely no permitted step changes a frozen block. For each frozen block its strict and weak principal up-sets differ only there. They prove necessity of a reading in that block, even if the other cells are free to read. This prices a fixed subset of individual cell sensors. A general integer with arbitrarily large weights is a different instrument.

The independent adjacency check combines the 39 and 207 live arc unions respectively with **every** barred square subset. Counts by minimum sensor number are

| Rectangle | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| $2\times2$ |169|280|150|24|1| | |
| $3\times2$ |1305|4198|4879|2356|471|38|1|

## Reverse test on the triangular walks

Use $n$ copies each of $X=(1,0),Y=(0,1),Z=(-1,-1)$, corresponding to the earlier steps $1,3,6$. All paths start and end at zero. Choose any set of open unit triangles marked at their centroids. An adjacent swap traverses the two sides of a unit rhombus. Allow it precisely when neither triangle in the rhombus is marked. All words are still possible. The diagrams, length and names of occurrences are fixed.

Use the same [parallel cuts](liv_pilot/punctures.py) on both sides. Count doubled area by summing determinants on successive vertices, winding by abelianized crossings, based order by free reduction and free order by cyclic reduction up to rotation. Area can **change** on a legal swap. It is an additional reading for a collision, generally invalid as a class label. In the fixed-endpoint experiment the start is public. When supplying a cut in an otherwise cyclic record, budget one of $3n$ phase addresses, hence $\lceil\log_2(3n)\rceil$ bits at fixed width, in addition to the stated record. This is a sufficient address tariff. The free comparison forgets conjugation, which can discard more than that address.

### An exact additive test using only single marks and pairs

Work first in the three-dimensional count box. Orient each square with normal $k$ by using coordinates $k+1,k+2$ in cyclic order. Fill the difference of two words in the full box by unrestricted bubble swaps. Write $c_f$ for the resulting signed face counts. The difference is zero modulo permitted square boundaries exactly when the coefficients on all forbidden faces can be made zero. All fillings differ by boundaries of integral cube chains, since the box contracts to a point. Dualize the forbidden faces to edges joining consecutive unit cubes, with a single exterior vertex. The required correction amounts to asking if $c_f$ on these edges is a gradient, with exterior potential zero. A spanning forest and sums around the remaining fundamental cycles decide this integrally.

For this geometry the test has an additional property. Each mark lifts under $(x,y,z)\mapsto(x-z,y-z)$ to a line parallel to $(1,1,1)$. The open interval in the count box runs from exterior to exterior and meets faces one at a time, since the three fractional coordinates are distinct modulo a common shift. Its crossed faces are **exactly** the square vetoes caused by that mark. Thus every mark prescribes a potential on every cube visited by its lift, integrating $c$ with the exterior value zero. It must return to zero, precisely the winding check for this mark. Any two marks through a common cube must prescribe the same value there. Conversely these pair tests glue to one potential, since all forbidden faces are covered. This proves single and pair sufficiency for **all additive readings** at every size. It also explains how two spatial windings can miss a necessary timing distinction in an individual cube.

### Where positive swaps separate

| $n$ and marks | Area | Winding | Free | Based | Additive on count box | Based and additive | Positive classes |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2, opposite |5|8|8|9|15|16|16|
| 3, opposite |10|14|14|21|50|58|58|
| 3, three marks |10|16|16|18|19|21|22|

The opposite centroids times three are $(-2,-1),(2,1)$. At six steps, among 276 choices of two marks, 66 lose distinctions in based order that additive readings restore. Nine more lose distinctions on **each** instrument separately and recover everything jointly.

At three and six steps the combined test works for *every* choice of marks. Here is how to check the $2^{24}$ masks in the second case. For each unordered pair of words form the graph of marks passing the single tests, with edges for pair compatibility on the lifts. Enumerate maximal cliques. If the based words disagree, reduce their quotient. Any successful subset must erase a letter present in this reduced word, since erasing all other letters leaves that quotient unchanged. Recurse on those deletions, removing duplicates. When the words agree, test connectivity by positive swaps. A success implies success for all subsets. The six-step census starts from 4,005 pairs and 10,500 maximal cliques counted with their pairs. The 10,536 distinct tests comprise 15 splits and 10,521 successful connections. At nine steps all 54 singletons and all 1,431 pairs pass the combined test by direct comparison.

Now mark the three centroids whose triples are
\[
 (-7,-5),\quad(-2,-1),\quad(-7,-2).
\]
The following pair has doubled area one and empty based word on both sides.
\[
                 \mathtt{YZZZYXXYX},\qquad \mathtt{ZYZZYXXXY}.
\]
The former can reach only itself and $\mathtt{YZZZYXYXX}$, the latter only itself and $\mathtt{ZZYZYXXXY}$. Yet the difference bounds the 36 permitted oriented squares in `failure.filling` of the archive. Each record gives the three lower coordinates, normal and signed multiplicity. The test accumulates their boundary arc by arc and checks the two triangles directly. Thus both length and number of marks at that length are minimal for failure of the combined test in this balanced family.

### Recovering all 22 components

Normalize a group reading by making the tree paths in order X then Y then Z have identity charges. This is a change of basis at each vertex and preserves comparisons with fixed endpoints. Keep a free letter on each remaining edge and impose the permitted squares as relations. Whenever a letter occurs just once in a relation, solve for it and substitute everywhere. These substitutions give equivalent presentations. The program finishes with no relations and the four letters $A,B,C,D$ numbered $11,22,32,113$ respectively. The only nonidentity edge charges are

| Full prefix count and step | Charge |
|---|---|
| 001Y, 002Y, 112Y, 113Y, 223Y | $D$ |
| 012X, 123X | $D^{-1}$ |
| 003Y, 013X | $A,A^{-1}$ respectively |
| 013Y, 023X | $B,C$ respectively |

The two words give $BC$ and $DBCD^{-1}$. Taking $D=(01)$, $B=(12)$ and the rest trivial separates them. An abelian group cannot, so three is the least permutation degree for this pair. No use of formal inverse steps can convert one to the other under the allowed relations. This differs from the [two missing arcs](campaign55_squares.md), where even group readings fail.

For all components take the following permutations in one-line notation, applied in traversal order on symbols starting at zero.
\[
 A=(3,0,2,1,4),\quad B=(1,0,2,4,3),\quad
 C=(0,3,4,2,1),\quad D=(1,2,3,4,0).
\]
They give 22 distinct products on the 1,680 walks. Five symbols are necessary. Among the reduced products are $D^{-1},1,D,D^2,D^3$, so the order of the image of $D$ must be at least five. No permutation of four symbols qualifies. This is a minimum degree for observing the **whole** product. It does not claim that tracking the image of just one of the symbols distinguishes 22 outputs.
