# Campaign LIV · When a common basis costs an extra unit of height

[LIV scope](campaign54_plan.md) · [Integral classification](campaign54_integral.md) · [Earlier lifts](campaign53_pairing.md#5-every-binary-list-at-equality-lifts-to-the-integers) · [Bases](../artifacts/campaign54/ternary.json) · [Paths](../artifacts/campaign54/framegraphs.json) · [Counts](../artifacts/campaign54/heights.json) · [Examples](../artifacts/campaign54/cuberoutes.json)

Fix every binary product individually. Height means the largest absolute coefficient of any of its three factors. Start with the canonical signed pairs. A common update adds one intact row to another with either sign, for **both** output bits and every product, with the inverse action on input rows. A local update adds one output column to another within a single equal signed short group, again with the inverse action on inputs. Allow signed permutations of intact coordinates, product order and transfers of signs between factors. A path pays the maximum height at any step, including its endpoint. The **ordered** variant completes all common operations before the local ones. We also price the largest entry of a common basis and its inverse separately.

For three pairs with the same missing corner, height one or two always suffices. **Every optimal endpoint height can be reached along a path at that height.** Requiring the common basis first costs a unit on 160,260,408 classes. Here a class forgets product order and the order of the three intact blocks only. Edited blocks keep their names.

| Minimum endpoint height | Minimum path height | Minimum ordered height | Classes |
| ---: | ---: | ---: | ---: |
| 1 | 1 | 1 | 11,711,633,920 |
| 1 | 1 | 2 | 160,260,408 |
| 2 | 2 | 2 | 1,621,034,184 |

A sign parity test on the full tensor decides height one exactly in this family. Some individual parity solutions miss integer cells by four. The test answers the existence question.

## Removing the short signs when minimizing a maximum

This reduction applies to arbitrary sizes and mixed corners. Use $X,Y=X^{-1}$ for the common intact basis and inverse. In [the classification](campaign54_integral.md), let $t_s=(i_s,c_s)$ be the pivot of a short group and use the diagonal matrices $D_g^a,E_j^b$ of its canonical output and input coefficients. Restrict on the group side to the contributing pairs. The actual factors at the pivot have form

$$
 W_g^a=X_a D_g^a R_g^{-1}R_{i_s} T_s,\qquad
 B_j^b=T_s^{-1}L_{c_s}L_j^{-1} E_j^b X_b^{-1}
$$

with $T_s$ unimodular and the same type-preserving operators as in (1). Indeed both factorizations of the pivot are primitive and differ by a basis. For all other bits, conjugation by this basis gives the corresponding diagonal short ratios.

Replace $P,Q$ by identity, keeping $X$ and the $T_s$. All reductions stay unchanged. For a label occupying both rows, the row involution on its contributing pairs is diagonal with signs in this basis. This follows by comparing two occupied short bits in one column. Removing it changes only column signs on the affected long block. The column argument is dual. For a label occupying only row $i_s$, inspect the canonical coefficients. At intact outputs the other bit is either zero or repeats bit $i_s$. At edited outputs it repeats that bit on a subset of the types and vanishes elsewhere. This follows directly for the horizontal side, and for a singleton by separating the two possible missing corners. So after replacement these entries are bounded by the maximum already present **at the pivot row**. The dual statement holds for labels occupying only one column. Thus maximum height cannot rise. Individual entries may move within that bound.

The same reduction works modulo four for a putative ternary solution. The linear calculation in the classification gives (1) at precision two. Pivot factors are split of full rank over the local ring by their binary reductions. The two central triple comparisons still give commuting involutions since the ratios of odd short entries are signs modulo four. No splitting by division by two is needed for this reduction. The pivot formula, sign removal and the comparisons of the two bits apply to residues in $\{0,1,-1\}$. In particular, fixing the original short signs costs nothing for the height-one test, even though the signs matter for counting.

## Six tests for one common pair of matrices

Take missing corner zero, by the bit symmetries. Each short group has its own $T=T_s$, with $M=XT$ and inverses denoted $U=T^{-1},V=M^{-1}$. The binary reduction of $X$ and of every $T$ is known from [LIII](campaign53_pairing.md). Read the six canonical factors. After sign removal, the complete height test consists of bounding the entries of just the matrices indicated here.

| Short mask | Matrices exposed on long legs | Basis stored for testing |
| ---: | --- | --- |
| 14 | $T,U,M,V$ | $T$ |
| 2 | $T,U,M$ | $T$ |
| 4 | $T,U,V$ | $T$ |
| 10 | $M,V,T$ | $M$ |
| 12 | $M,V,U$ | $M$ |
| 15 | $M,V$ | $M$ |

For example, on mask 2 the input uses the edited central coordinate only. The output uses both roles. Thus $V$ is absent. Conversely any such matrices give actual factors by applying $X$ on the intact blocks and then $T_s$ on the columns of the corresponding group. Although $M,T$ may be small, their ratio $X$ need not be.

### A hand obstruction with one changed label

Take $\bar X$ with binary rows $1,2,5$ in least-significant-bit order. Only mask 14 has a nonidentity binary basis, with columns $3,6,7$. At height one, unchanged $T_2$ must be a diagonal sign matrix, so $X$ is visible with its entries bounded. In the triple, the four-entry rectangles of $T$ must have zero determinant because the cofactors of a unimodular matrix are entries of its inverse, here bounded by one. The two rectangles exhaust the sign cycles. By row and column signs one obtains

$$
 T=\begin{pmatrix}1&0&1\\1&1&1\\0&1&1\end{pmatrix},\qquad
 X=\begin{pmatrix}1&0&0\\0&1&0\\\epsilon&0&1\end{pmatrix}.
$$

With $\epsilon=1$ the last entry of $XT$ is 2. With $\epsilon=-1$ the bottom left entry of $T^{-1}X^{-1}$ is 2. This rules out height one even if the original signs were free. The bound two is attained. The [example archive](../artifacts/campaign54/cuberoutes.json) also gives an XOR certificate using the actual tensor cells.

### Enumerating coherent choices

A binary basis up to unordered columns has $168/6=28$ choices in dimension three. The ordered positions of the intact frame can be restored by a factor of six, the same for every row of the result. For the other six bases, column order is product order. There are $28^7$ cases for a fixed common corner.

Enumerate the $\binom{13}3$ triples of ternary projective columns. Among those invertible modulo two, 12 have determinant of magnitude three and do not have a ternary inverse modulo four. Of the unimodular triples another 48 have a coefficient congruent to two in the inverse. The remaining 97 have exact ternary inverses. Each binary basis has a single orbit under row signs, verified by generating the orbit. These facts are small [integer checks](fiftyfour/ternary.py).

For the triple label choose the reductions of $X$ and $T$ in $28^2$ ways. Both $T$ and $XT$ belong to the catalogue of 97. Use the independent signs of edited and intact coordinates to pick their row representatives. Restore the required column orders and try the four relative sign choices up to common negation. Form $X=MT^{-1}$ and normalize row and column signs on a spanning forest of its nonzero positions. This gives one to four choices per binary input pair, 541 different representatives overall. The same list suffices for the congruence test, since both ternary matrices and their ternary inverses are exact. A modular solution may have several integer representatives for $X$.

For each choice of $X$ test the 97 stored bases for each remaining label. On the labels storing $M$, record the **binary basis of $YM$**, since that is what was prescribed. For label 15 all 28 choices occur. The admissible choices of $2,4,10,12$ form a Cartesian product at fixed $X$. Take the union across the frames. One count uses inclusion–exclusion over at most four boxes. A second starts with every candidate frame and intersects their surviving masks as each basis is chosen. It also counts how many of the six binary label bases differ from identity. [Both agree](fiftyfour/heights.py).

For the ternary congruence test repeat the construction with entries reduced modulo four. Every modular box is contained in a single exact box with the same prescribed binary data for the triple and frame. Across 2,323 modular boxes the numbers with one through four such replacements are $1795,414,102,12$. The replacement can be essential. Among the 541 frames, 339 admit extra local basis choices modulo four. The [signed example](../artifacts/campaign54/cuberoutes.json) hits 22 cells with an error of magnitude four. Its binary list is repaired with an exact ternary solution on a different frame.

Of the $28\cdot27$ tests where only one label is changed, 54 force height two for the triple, 18 each for masks 2, 4, 10 and 12, and none for mask 15. The first ordering penalty requires four changed labels. It occurs 294,180 times with exactly four.

## Why a path exists

The graph on the 97 bases joins two whenever a signed column addition gives the other up to column signs and order. The [graph calculation](fiftyfour/framegraphs.py) finds 306 edges, diameter six and maximum distance three to the identity class. At each of the 541 frames, for each of the six labels separately, keep only the bases meeting the corresponding height constraints from the table. All these induced graphs are connected. This uses the actual stored basis, so a column addition on $M$ or $T$ is the same local update.

Take a height-one solution with canonical short signs. Move each group to the triple's $T$ up to signed permutations, using $M=XT$ when appropriate. Both matrices and their inverses are now ternary on every group. By transposing the full graph, reduce $M$ to a signed permutation by **common row operations**. The resulting intact frame is a signed row permutation of $T^{-1}$ and it and its inverse are ternary. At this new frame use connectivity again to move all the local bases to identity. Finally reduce the common frame to a signed permutation just as before. All steps have height one. Reversing this path gives the requested construction. The connecting argument uses all heights of the hidden frame allowed by the actual factors.

If a frame $X,Y$ itself has height one, omit the first move to the triple and go directly to identity in the local graphs. Conversely, in an ordered path the common phase ends with both $X,Y$ directly exposed. Thus the ordered count is obtained by restricting the candidate frames to those with both heights one. At height two, take any of the 28 ternary intact representatives and keep the vertices of the full 97-basis graph for which both mixed products $XT$ and $T^{-1}Y$ have height at most two. The retained graph in every case is connected to identity and projects onto all 28 binary bases. This gives height-two ordered paths for the entire family.

For a concrete ordering penalty use the [catalogue](../artifacts/campaign54/ternary.json) with indices starting at zero. The sequence of basis indices for $X$ by rows and $14,2,4,10,12,15$ by columns is $(6,12,12,0,13,12,0)$. Its sole feasible normalized frame is number 129. The [path](../artifacts/campaign54/cuberoutes.json) returns to pairs in three common and twelve local additions. The [implementation](fiftyfour/cuberoutes.py) translates each graph edge to actual signed product positions, and checks every intermediate tensor and height.

## Returning to the earlier 340 examples

For each tensor cell with $r$ contributing binary terms a ternary lift needs exactly $\lfloor r/2\rfloor$ negative contributions. Its parity is a linear equation on signs of all occupied factor positions. This is equivalent to agreement modulo four since the binary target is zero or one and the desired sum has the same parity as $r$. Fixing the first short and first input signs only uses the two term sign transfers. In a negative certificate XOR the indicated equations. Each factor position occurs evenly and the right sides sum to one modulo two.

For the [seeded lists](campaign53_pairing.md#5-every-binary-list-at-equality-lifts-to-the-integers), 23 certificates prove impossibility, all at four pairs. For all 317 other cases fix the canonical short signs, then project the linear solution space onto the remaining multiplicity tests. Cells of multiplicity one or two are already settled. At even multiplicity a common sign flip has no effect on the balance. At most eleven binary directions remain. The [checked lists](../artifacts/campaign54/signheight.json) give an exact solution in every consistent case.

On the 317, recover $X$ and each $T_s$. The [search](fiftyfour/_heightpaths.py) decreases the sum of absolute entries of these matrices and their inverses, taking any best legal unit addition that keeps physical coefficients within one. It reaches signed permutations throughout. On the other 23, a signed intact frame followed by signed adjacent group additions gives the matching upper bound two. A restricted trial using that latter order, no new nonzeros in $X$, and the displayed adjacent group word missed 20 attainable ternary cases. This trial does not prove a general ordering penalty at four pairs. The exact penalty above comes from the three-pair count.

The [independent replay](fiftyfour/heightaudit.py) checks all 5,112 [updates](../artifacts/campaign54/heightpaths.json), including every off-target zero, and the final signed permutation of pairs. For the packed lists, subtract two from each digit to recover the short, input and output vectors of lengths $4,4h,4h$. A move $(0,i,j,z)$ adds $z$ times intact coordinate $j$ to $i$ on outputs and subtracts $z$ times input $i$ from $j$. For type 1 use product positions instead of intact coordinates. Paths run from a lift to canonical pairs up to signed relabeling. The [costs](../artifacts/campaign54/heightaudit.json) count common moves, local moves and the two corresponding numbers of scalar writes. These paths certify a minimum peak. Write optimality is a separate question.

## Unequal corners and the exact boundary through three pairs

Retain the order on the edited blocks and forget intact order as above. The entries in the first two numeric columns have height one. The second requires interleaving, and the third has height two, also attainable in the ordered model.

| Missing corners | Ordered at one | Interleaving needed at one | Two needed |
| --- | ---: | ---: | ---: |
| 0 | 1 | 0 | 0 |
| 00 | 2,187 | 0 | 0 |
| 01 or 02, each | 27 | 0 | 0 |
| 03 | 81 | 0 | 0 |
| 001 or 002, each | 1,684,395 | 1,584 | 92,133 |
| 003 | 16,012,416 | 9,216 | 574,080 |
| 012 | 63,504 | 0 | 0 |

Together with the equal triple above this covers all types up to permutations of the edited blocks and symmetries of the square. A bit permutation or transposition relabels the example, interchanging the long legs and taking inverse transpose where necessary. A row addition still acts as a row addition on the dual basis with exchanged indices and opposite sign.

Here is an independent way to analyze the missing entries. Collect the four triple-group bases into a single type-preserving basis $Z$. Their central edited coordinates expose $Z,Z^{-1}$ and the corresponding intact coordinates expose $XZ,(XZ)^{-1}$. These are the same ternary tests as for one homogeneous triple, with the binary columns of $Z$ now restricted to single types. For one or two pairs add dummy coordinate axes to the small matrix enumeration. All four matrices are block diagonal with respect to the dummy extension, since a ternary entry over a binary zero must be zero.

For every allowed frame $X$ recompute the actual canonical long factors $W,B$ of each label, after the common change. Choose any odd square minor on the output columns. The values of one column of $WT_s$ on those rows determine the entire basis column over the rationals, and independently modulo four. Try every ternary vector up to sign on those rows. In the exact calculation require divisibility of the adjugate products by the signed determinant. In both calculations check the remaining rows. Enumerate independent tuples of surviving columns, require a unimodular basis in the integer calculation or an odd determinant in the congruence calculation, and check $T_s^{-1}B$ entry by entry on the input side. This allows hidden coefficients beyond one in $T_s$ or its inverse.

The [enumeration](fiftyfour/mixedbases.py) checks that the graph of exact choices at each label and frame is connected under unit additions up to column signs and order. The common choice $Z$ restricted to the label is always legal, since the four matrices exposed by the triples are ternary. Thus one can first align all labels with $Z$, then reduce $XZ$ by common row operations, exactly as above. The frame after this reduction is among the cases checked, up to coordinate signs and intact permutation. For height two the calculation independently checks connected choices projecting onto every requested label basis using a ternary common phase. This supplies paths in both columns requiring ordered solutions.

The [counts](../artifacts/campaign54/mixedheight.json) again use both intersections of admissible frames and inclusion–exclusion. Every modular box is covered by one exact box. Thus for **every** binary list with at most three pairs the linear parity equations decide height one, and two is always sufficient even with the common phase first. Two adjacent-type calculations illustrate the need to keep the same frame throughout. In each of 001 and 002, two of the 76 normalized frames admit extra local choices modulo four. The complete choice sets stay covered by exact frames.

## Beyond the enumerations

At four pairs with one of each corner, the [first parity gap](campaign54_square.md) gives a different boundary. At any size the classification gives two finite exact algorithms even without a closed counting formula.

* For a trial endpoint height $H$, use canonical short signs. Enumerate the exposed triple bases $Z$ preserving types and $M=XZ$ on intact blocks with their prescribed binary columns and with each matrix and its inverse bounded by $H$. These are read on the central and intact coordinates of the triple factors. Test every surviving $X=MZ^{-1}$ once. For each label, choose an odd minor of its canonical output matrix after applying $X$. Try the finitely many values in $[-H,H]$ on those rows for each requested output column, recover the rational basis columns and keep integral solutions giving the full column within the bound. Form bases of determinant $\pm1$, check both binary reductions and the input rows with the inverse basis. A common frame works precisely if every label has a choice.
* For a trial path height, explore the finite graph of signed product arrays with coefficients within the bound, starting at the canonical list. Keep a second phase flag if common updates must precede all local ones. Every edge is an allowed update or a free signed permutation. Accept exactly the specified binary target. The test can also restrict the endpoint to the previously found minimum height.

These tests terminate when run in increasing height. For an explicit ceiling use the elementary lift of [LIII](campaign53_pairing.md#5-every-binary-list-at-equality-lifts-to-the-integers). In one pivot round, a signed permutation and additions of one row into any subset of the other rows give a step matrix and inverse of maximum absolute row sum at most two, also for partial rounds. Use the inverse operations in reverse order when implementing a common left action. For the label column actions one builds the right products with those step matrices. After at most $h$ rounds, both matrices of each basis pair have maximum absolute row sum at most $2^h$ even at intermediate stages. Each column sum is at most $h2^h$. Thus $(h2^h)^2$ is a sufficient height for the common-then-local construction. To impose the additional requirement of a particular optimal endpoint, factor its recovered integer bases by ordinary integral row operations and use the height of that path as a finite ceiling. This last assertion concerns an endpoint with canonical short signs, which always exists at the minimum by sign removal. These finite procedures need not be efficient and do not give a dimension-independent bound.
