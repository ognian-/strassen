# How many punctures preserve the order of a moving spiral?

[Moving centres](campaign54_flows.md) · [Interactive walks](campaign54_flows.html) · [Word and exterior algebra checks](liv_pilot/punctures.py) · [Evidence](../artifacts/campaign54_pilot/punctures.json)

**The starting mark changes the first effective ordered measurement.** Among 1,680 nine-step walks, fix all directed edge counts. Every remaining pair of distinct histories is separated by some two-point topological measurement if we keep the start. If we forget the start, every pair still distinct as a loop requires exactly three points. There is also an exact all-length answer to the separate question of how many points must be installed in advance.

These are results of the follow-up assessment on supplied index sequences. The small-family classifications rely on computation. The proofs below give the all-size bounds. No priority claim is intended.

## The family and two meanings of recovery

Use a fixed compass and restart on each gap. Let each of the gaps $1,3,6$ occur $n$ times in an arbitrary order. Their vectors are $E=(1,0)$, $N=(0,1)$, $D=(-1,-1)$. Starting at label 1 we end at label $10n+1$ and return to the origin. Every position is a lattice point in

$$
 H_n=\{(x,y):\max(|x|,|y|,|x-y|)\le n\}.
$$

Indeed after $a,b,c$ occurrences the position is $(a-c,b-c)$. Conversely every lattice point of $H_n$ can be visited. Take the triple $(x,y,0)$, subtract its minimum from all entries, use these counts in any order, then complete each to $n$.

The unit triangles of this grid have horizontal, vertical and southwest–northeast edges. Every edge has just one allowed orientation. A history with its initial visit specified is a **based** loop. For an **unbased** loop also allow cyclic shifts of the list of **spatial edges**. Merely shifting the direction string can translate the whole drawing.

Choose marked points off the grid. The measurement is the homotopy class of the walk in the plane with those points removed, based or free as appropriate. For the full set use one point in every unit triangle. Each punctured triangle retracts onto its boundary and the exterior retracts onto the outer hexagon. In the resulting graph the walks have no immediate reversal. [Uniqueness of reduced paths and cyclically reduced circuits](https://pagesperso.g-scop.grenoble-inp.fr/~lazarusf/Enseignement/graphTopology.pdf#page=6) then gives precisely the two equivalences just described.

A puncture can participate in a whole word of crossings. All point counts below refer to spatial locations. A bit budget or a bound on crossing events would be a different resource.

## A sharp number of installed points

**Theorem.** The smallest fixed set of punctures retaining all the full-grid distinctions has the same size for based and unbased loops. It is

$$
 \begin{cases}
 5 & n=1,\\
 21 & n=2,\\
 6n^2-6 & n\ge3.
 \end{cases}
$$

Positions outside the hexagon cannot help. Placing several points in one triangle cannot add a distinction for walks confined to its boundary or outside it. One may surround the points by a disc in the triangle that all walks avoid.

### Organizing the cells

Permuting the three counts permutes the directions and the six sectors of the hexagon. In the sector $0\le y\le x\le n$, the outer strip consists of these triangles.

| Cell | Vertices | Range |
| --- | --- | --- |
| $U_j$ | $(n-1,j),(n,j),(n,j+1)$ | $0\le j<n$ |
| $V_j$ | $(n-1,j),(n-1,j+1),(n,j+1)$ | $0\le j<n-1$ |

There are $2n-1$ in the strip and $n^2$ in the sector. Each can be traversed as a three-edge directed loop, consuming one of each gap.

### Necessity

**At most one omission per strip.** The common shorter walk $E^{n-1}N^{n-1}D^{n-1}$ visits every attachment site $(n-1,j)$. Insert the directed circuit of any one outer triangle at a visited vertex. If two cells in the strip had no puncture, the two insertions would both contract to the same walk even with the start fixed. Their original winding fields differ. The same argument applies to each of the six strips.

**Every interior cell is compulsory for $n\ge3$.** Any unit triangle $A$ in $H_{n-1}$ has a vertex $v$ in $H_{n-2}$ by the strip description. Take a shorter walk with $n-2$ copies per direction visiting $v$. Let $p,q$ be the incoming and outgoing letters there, reading cyclically. Write the directed triangle based at $v$ as $A=abc$.

Choose the shorter walk so that $p\ne c$ or $q\ne a$. Away from the origin, the incoming letter can be any direction with positive prefix count. The outgoing letter can be any direction with positive remaining count. These two sets together contain all three letters and cannot both be forced singletons. At the origin one can choose the first letter freely.

Insert two triangles at $v$ in the orders $AB$ and $BA$. When $p\ne c$, take $B=bac$. The seam pairs $(p,a),(c,b)$ are exchanged for $(p,b),(c,a)$. When $q\ne a$, one may instead take $B=acb$. In that case the pairs $(c,a),(b,q)$ are exchanged for $(b,a),(c,q)$. In each case the cyclic adjacent-letter counts differ. The walks are thus distinct even without a starting mark. If $A$ has no puncture it contracts in both walks, giving the same based path up to homotopy. This proves the claimed lower bound $6n^2-6$.

For $n=2$ there are six shorter one-triangle walks from the origin. Every cell in $H_2$ can be inserted into at least two of them, since every vertex of $H_1$ belongs to at least two such walks. Two omitted cells cannot share a possible shorter walk, by the insertion argument. Hence at most three cells may be omitted. For $n=1$, all six cells attach to the empty walk. At most one may be omitted.

### Sufficiency

For $n\ge3$ leave only $U_1$ in each sector unpunctured. For $n=2$ leave the three outer triangles attached at $E,N,D$, one per named vertex, each having an edge on the outer boundary. For $n=1$ leave any one. Mark every other triangle at its centroid.

1. **Recover the directed edge counts.** The winding jumps across an edge by its signed traversal count. Every available direction has only one orientation. Consequently if two winding lists on the installed points agree, the difference between the two edge count lists is a sum of directed boundaries of the omitted triangles with integer coefficients. The triangles have disjoint edges. Each circuit uses one step of each kind, so the coefficients sum to zero.
2. **An extra circuit must occur consecutively.** On the side $x=n$ the walk can enter only once. All east steps must have been used and no southwest step can have occurred. Until it leaves, the only moves there are north. Thus if it uses all three edges of $U_j$ they occur consecutively as $END$, once. Removal gives a shorter walk through the attachment vertex. The same is true on all sides.
3. **Two different extra circuits cannot balance.** A walk can visit at most one open side of $H_n$. At such a visit one count is full, one is zero and one is strictly between. Monotonicity precludes a different such ordering later. Each chosen omission for $n\ge3$ uses an open side and attaches on an open side of $H_{n-1}$. Thus a nonzero difference would have one positive and one negative circuit. Remove those circuits from the two walks. The shortened edge counts now agree and their common support contains attachment vertices on two different open sides of $H_{n-1}$, impossible. At $n=2$ the omitted circuits each use an open side too. The shortened triangle visits just one of $E,N,D$, so the same contradiction applies. With one omission the zero-sum condition already suffices.
4. **Recover order.** The common directed counts give a common embedded graph. If no omitted triangle is itself a bounded face, each bounded face contains a retained point, since no two omitted cells share an edge. Retain one point per bounded face. The graph then preserves the path classes. One can see this by thickening the connected planar graph slightly and retracting each complementary punctured disc to its boundary, including the exterior with infinity removed. If an omitted triangle is a face, remove its forced three-step circuit from both paths. The shortened walks lie in the fully marked $H_{n-1}$, so their order is recovered there. The attachment vertex appears exactly once in the shorter cycle, since reaching its specified side fixes all three counts. Reinsertion restores the order. The empty shorter walk for $n=1$ poses no ambiguity.

The proof also shows that the listed menu recovers all directed counts from the windings alone. The extra order still needs ordered measurements. The [checker](liv_pilot/punctures.py) reconstructs the omitted points and all words through $n=4$. For $n=3$ it also finds actual collisions for every one of the 24 inner deletions and each of the 60 same-strip deletion pairs, even when requiring based equality after deletion and free inequality before it.

## Ordered crossings and the first visible degree

Cut from the marked points along disjoint parallel rays to infinity. A path crossing a cut in the positive direction reads its letter, in the opposite direction its inverse. The complement of the cuts is simply connected, so the ordered crossings give the free-group word. Cancel adjacent inverse pairs. For free loops also cancel across the ends and quotient by cyclic shift.

In the replay the points have coordinates $(x/3,y/3)$ and the cuts have direction $(6n+3,1)$. Their transverse coordinates $(6n+3)y-x$ are distinct and never divisible by three. Thus the cuts avoid grid vertices. Sorting crossings on each edge uses only integer comparisons.

Write $u_j=\pm e_i$ for the signed basis vector of the $j$th crossing and set

$$
 s=\sum_j u_j,\qquad K=\sum_{i<j} u_i\wedge u_j,\qquad Q=s\wedge K.
$$

Here $s$ gives all winding numbers. $K$ is the signed area from [the temporal calculation](campaign54_flows.md#which-frequency-samples-see-area), now computed in the space of crossing counts. A backtrack cancels in $s,K$. For the concatenation of two parts, $K$ adds with correction $s_1\wedge s_2$. Moving a prefix of displacement $v$ to the end therefore changes $K$ by $-2v\wedge s$. This term vanishes in $Q$. So $K$ needs a base point while $Q$ descends to an unbased loop.

These are integral calculations. Under the [Magnus substitution](route_words.py), $K_{ij}$ is the difference of the two ordered quadratic coefficients. The coefficient $Q_{ijk}$ is the alternating sum of all six orderings of three distinct letters in degree three. Expanding $s_i K_{jk}-s_j K_{ik}+s_k K_{ij}$ proves this directly by grouping triples of crossing times. It uses only these three points. Setting all other generators to one corresponds to filling in their punctures.

| $n$ | Installed sites | Windings $s$ | Based $(s,K)$ | Based words | Unbased $(s,Q)$ | Unbased loops |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 5 | 6 | 6 | 6 | 6 | 6 |
| 2 | 21 | 75 | 90 | 90 | 75 | 75 |
| 3 | 48 | 1,076 | **1,680** | 1,680 | **1,216** | 1,216 |
| 4 | 90 | 16,641 | 34,635 | 34,650 | 23,418 | 23,475 |

These are class counts for the explicit menus, with the full word as a control. At $n=3$ there are 972 unordered pairs of different based histories with the same windings. One point always gives only an integer winding, so at least two are required. The table shows that some $K_{ij}$ separates each pair. The best pair need not be common to all histories.

Of those 972 pairs, 438 still give different unbased loops. For each of these the [exhaustive test](liv_pilot/punctures.py) also uses **all 54** cells. For each choice of two cells it erases the other letters and compares the entire cyclically reduced word. All two-point words agree in every case. Points in a common cell or in the exterior cannot add a distinction. Since some $Q_{ijk}$ separates every one of the 438 pairs, **three points are necessary and sufficient per pair**. This combines a lower bound against all two-point topological readings with an explicit cubic upper bound. An observation such as the number of consecutive east steps need not be homotopy invariant and has no such lower bound.

### A hand calculation for the pair with identical Fourier power

For the [two nine-step walks](campaign54_flows.md#same-winding-everywhere-same-power-different-loop-order) name their vertices
$A=(0,0),B=(1,0),C=(2,0),D=(1,-1),E=(0,-2),F=(0,-1)$.
Collapse the spanning tree $BC,DE,FD,BF,FA$. Write $x,y,z,d$ for $AB,CD,EF,DB$ in the indicated directions. The walks give $xyzd$ and $xdyz$. Choose clockwise meridians around the left, right, bottom and middle faces,

$$
 l=x,\qquad r=yd,\qquad b=z,\qquad m=d^{-1}.
$$

The resulting words are

$$
 l r m b m^{-1}\qquad\text{and}\qquad l m^{-1} r m b.
$$

* Retaining just $r,m$ gives $r$ and $m^{-1}rm$. The based words differ. Without a starting point they are conjugate. Every other pair of faces also gives conjugate words, by substitution.
* Retaining $l,r,m$ gives $lr$ and $lm^{-1}rm$, of cyclically reduced lengths two and four. Putting $l=r=I$, $m=J$ in the quaternion convention of the [trace experiment](campaign54_flows.md#scalar-and-matrix-transport) returns the scalar matrices $-1$ and $+1$. This reading uses the three punctures. The earlier direction-weighted experiment used a different connection.
* The map simultaneously conjugating $r,b$ by $m^{-1}$ and leaving $l,m$ fixed carries the first meridian word to the second. Allowing an independent change of generator paths on just one side can therefore erase the comparison. The observations above use the **same calibrated cuts** on both walks. This is the distinction between changing a starting mark and independently changing the paths to the meridians in the [earlier braid study](campaign54_meridians.md). No realization of this particular substitution by a pure braid is assumed.

## Why stopping at any fixed degree will eventually fail

Let $A=(1,3,6)$, $B=(3,6,1)$, $C=(6,1,3)$ now denote three triangular walks based at the origin. They meet only there and surround three distinct cells. Name their free generators by the corresponding capital letters.

Already for $n=4$, $ABBA$ and $BAAB$ give different based histories with the same winding and quadratic data. Also $AABB$ and $ABAB$ give different cyclic words with the same $s,Q$. To see the latter, concatenate the four loops. Only the cross terms in $K$ depend on their order. The change is a multiple of $s_A\wedge s_B$ and $s$ is in the span of $s_A,s_B$. This proves equality of $Q$ for any common system of cuts. The table records the first failure of these particular exterior measurements, without claiming agreement of every higher invariant.

There is an all-degree construction for the stronger ordered-series question. Define

$$
 P_1=AB,\quad R_1=BA,\qquad
 P_{j+1}=P_j R_j,\quad R_{j+1}=R_j P_j.
$$

The words use $2^j$ triangular blocks. With $A\mapsto1+X$, $B\mapsto1+Y$, let $F_j$ be the difference of their Magnus series. It starts at degree $j+1$. Indeed $F_1=XY-YX$ and
$F_{j+1}=[F_j,M(R_j)]$, where the linear part of $M(R_j)$ is $2^{j-1}(X+Y)$. The coefficient of $XY^j$ in degree $j+1$ starts at one and is multiplied by $2^{j-1}$ at the next step. There is no pure $Y$ difference because the letter counts agree. This gives the nonzero coefficient $2^{(j-1)(j-2)/2}$ and proves the assertion by induction.

Without a start the two words are cyclic shifts. Append the **same** triangular block $C$ to both. In the quotient of each homogeneous component by cyclic rotation of monomials, the contribution of $F_j$ vanishes because it is a commutator. The remaining difference is $F_j Z$, where $C\mapsto1+Z$. The unique final $Z$ distinguishes the rotations and leaves the coefficient above intact. The first unbased cyclic difference is therefore at degree $j+2$. The [existing word engine](route_words.py) checks both orders through $j=5$.

The delay concerns these particular measurements. All three cells can be known in advance. Even on that fixed punctured plane the required degree grows with the length of the walk. Conversely, for the finite nine-step panel, three points per comparison suffice but **48 locations** are required to support every comparison. Degree, installation and the choice of a starting mark are separate costs.
