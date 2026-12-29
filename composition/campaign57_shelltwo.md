# Two spare rows on the ordered spiral

[Forecast](fiftyseven/shellstep.md) · [Construction plan](fiftyseven/shelltwo.md) · [First partial square](campaign57_shellstep.md) · [General capacity](campaign57_readbanks.md) · [Tests](../test_composition57_shell.py)

On every jump $1\le r\le 5$ the complete ordered spiral now has **sharp** costs on both budgets. The same holds for any finite square cut off at radius at least $r$, and on the first $(r+1)^2$ centres at arbitrary jump. At a public jump, send an integer column for each destination. Only the receiver knows the earlier centre and the one missing output coordinate. Require a signed integral reading for any requested coefficient in any superposition on its list of later destinations at Chebyshev distance $r$.

| Coordinates | Minimum reads | Writes needed at this minimum |
| --- | --- | --- |
| $8r+1$ | $4r+1$ | 4 |
| $8r+2$ | $2r+1$ | 4 |

In both cases [the capacity bound](campaign57_readbanks.md) holds with unlimited writes. The [one-spare proof](campaign55_shellcuts.md) excludes three writes via a leaf of a binary tree. The analogous exclusion with two spares is subtler. A three-write column can now be a triple, even after reduction modulo two.

## Why three writes still fail with two spares

Take the origin list. Put $d=2r$, $N=4d+2$ and $k=4d$. Reduce modulo two. The $N$ rows have a two-dimensional space of checks. Choose a basis and attach to each coordinate its two bits of membership. No coordinate has label zero since dropping it preserves rank. Write $a\ge b\ge c$ for the three frequencies, with labels $A,B,C$ in that order. The transmitted space consists exactly of vectors with the three class parities equal.

For two coordinates of type $A$, the vector with ones just there belongs to the space. Request a symbol nonzero in its preimage. Any reading differs on those two coordinates. The readings avoiding the first and avoiding the second differ by a check containing the whole class $A$. At budget $d+1$,
\[
                 2d+2\ge a+c=N-b,\qquad b\ge 2d,\qquad c\le2.
\]
Every column with at most three writes is either a same-class pair or a triple with one member of each class.

* If $c=0$ we have two trees, one on each class. Losing a leaf in the larger tree needs at least $2d$ reads.
* If $c>0$, project onto $A,B$. The image is the full even subspace there, since the common parity can be supplied on $C$. Each projected column is now an edge or zero. The graph is connected. A leaf would read its incident symbol directly. When lost, replacing it by a check needs at least $b+c-1\ge 2d$ reads. For $c=1$ the projected graph is a tree, ending that case.
* For $c=2$, $a=b=2d$. If there is a zero column in projection, the rest form a tree. Otherwise, in the absence of a leaf we have a cycle on $4d$ vertices. Adding all columns gives zero there, and gives both $C$ entries equal to one by independence and parity. Erase the second $C$ coordinate. The reader for **every** edge must use the first one. Thus on the cycle, readings of two consecutive edges sum to the singleton on their common vertex modulo the all-ones vector, since the two $C$ contributions cancel and a connected incidence matrix has just the constant relation. Starting with a representative and flipping the intervening vertex at each step lifts this circuit to a path to the bitwise complement. Some representative has weight exactly $2d$ and so does its complement. That edge costs $2d+1$.

All three contradictions use $d\ge2$. This gives the four-write lower bound even for a single list, including at jump one. It leaves open how many reads three writes need if the optimum is relaxed. Two writes on the entire translated family have [sharp price $4r$](campaign56_twostars.md).

## One assignment on all ordered lists

At $r=1,2$ split the [known scalar names](fiftyfour/_ringplans.py) equally between one or two banks. Within a bank of $m+1$ coordinates, $m=8r$ or $4r$, use the balanced path on the $m$ names. At larger jump use this path near the centre but allow odd-length chords elsewhere. Each destination receives one triple $(b,i,j)$ consisting of bank and endpoints. Write only in that bank,
\[
                     e_i+e_j-e_0-e_m .
\]
The name on each original path edge is used exactly as in the [LV construction](campaign55_shellcuts.md). Additional chords must pass an independent cut check on **every** list on which they appear. Nothing is selected using the unknown loss or the centre.

The chart retains signs, dominant axis, the smaller magnitude $u$ and the difference $v$ of magnitudes. Fold each of $u,v$ individually by subtracting multiples of $2r+1$ above $2r-1$ until it lies in $[2r-1,4r-1]$, leaving lower values alone. For a centre with $u\ge5r$ decrease both magnitudes by $2r+1$. Every destination keeps its signs, comparisons, relative ring and side order, including ties on the southeast seam. Its new smaller magnitude is at least $5r-r-(2r+1)=2r-1$. With $v\ge6r$ decrease only the greater magnitude. The dominant side stays fixed throughout the boundary and the new gap is at least $6r-2r-(2r+1)=2r-1$. In both reductions the observed keys are unchanged. Thus centres through radius $11r-2$ suffice, with destinations allowed **outside** that radius. Clipping a list only drops columns.

The [constructor](fiftyseven/_shelltwo.cpp) keeps the LIV radius-six or radius-$(r+2)$ inner names on the path, allows a permutation of the names and then tries remaining path edges followed by increasing odd widths in spiral order. The first $(r+1)^2$ proof supplies another seed but the successful whole-board assignments use the LIV seed. Seed zero means no permutation. The [replay](fiftyseven/shelltwo.py) indexes exactly the folded sites reached by at least one request in the finite proof, in spiral order. In each archive the `slots` array gives the zero-based slot on each such site. Slots are ordered by width, bank, then smaller endpoint. At $r=4$ the 1,905 used sites omit sixteen unused positions from the [older chart](campaign55_shellcuts.md). Here a list is counted before coincidences between **different** physical keys with the same assigned edge.

For an edge to be read, remove it and find a union of remaining components containing 0, excluding $m$, and separating its endpoints. Try both orientations. From the unforced components use subset sums to make the difference of the counts of even and odd vertices zero or one in this union. Toggle odd vertices, then complement if necessary to get weight $m/2$. The checker contracts the indicator with **all** assigned columns in that bank. It requires a unit at exactly the requested symbol, zero at the rest. Sign to make the unit positive. For a loss within the bank subtract the lost entry everywhere there. This complements the support precisely on $m/2$ of the $N$ possible losses. A loss in the other bank costs nothing extra. This accounts for every signed erasure row using the exact column sums.

| $r$ | Banks | Seed | Sites | Centre lists | Requests | Request and loss pairs | Reads at worst |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 1 | 0 | 1,048 | 1,625 | 21,155 | 528,875 | 13 |
| 3 | 2 | 5 | 1,048 | 1,625 | 21,155 | 550,030 | 7 |
| 4 | 1 | 0 | 1,905 | 2,965 | 51,396 | 1,696,068 | 17 |
| 4 | 2 | 0 | 1,905 | 2,965 | 51,396 | 1,747,464 | 9 |
| 5 | 1 | 0 | 3,016 | 4,705 | 101,865 | 4,176,465 | 21 |
| 5 | 2 | 0 | 3,016 | 4,705 | 101,865 | 4,278,330 | 11 |

[First three assignments](../artifacts/campaign57/shelltwo.json) · [Remaining three](../artifacts/campaign57/shellfive.json) via [second driver](fiftyseven/shellfive.py). The tests walk the spiral without the index formula on selected interior, seam and exterior lists and actually delete each lost coordinate in the integer products.

The same initial greedy search stopped early at six and seven on both budgets and at eight with two banks. This observation concerns specific orderings and initial names. The general simultaneous problem remains open there. Unlike the independent-list optimum, its difficulty already involves having to satisfy partially filled neighbouring lists.
