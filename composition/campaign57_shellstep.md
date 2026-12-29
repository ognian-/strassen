# The first partial square and a minimum repair

[Prediction](fiftyseven/shellstep.md) · [First side](fiftyseven/shellstep.py) and [profiles](../artifacts/campaign57/shellstep.json) · [Joint corner](fiftyseven/shellcorner.py) and [controls](../artifacts/campaign57/shellcorner.json) · [Balanced senders](campaign57_shelltwo.md) · [Tests](../test_composition57_shell.py)

For every jump $r\ge1$ a fixed alphabet of $8r$ names suffices for the **first $(r+1)^2$ centres** on the unbounded square spiral, with the entire later list visible to each. Even the partial lists whose destinations lie outside that centre square are kept. Consequently four writes at $8r+1$ rows achieve the optimal $4r+1$ reads under any one known loss on this enlarged family. At $8r+2$ they achieve the optimal $2r+1$. The [LVI construction](campaign56_shellanchor.md#a-positive-formula-on-the-ordered-core) handled exactly the first $r^2$ centres, and fails on the very next one at every $r\ge2$ if its names are frozen.

## Why the first extension fails

In local coordinates the initial centres are $[0,r-1]^2$. Send $(x,y)$ to $(x+g,y+g)$ with $g=\lfloor r/2\rfloor+1-r$, then negate both coordinates for odd $r$. The next $2r+1$ centres are, in order, the extra left side $(-1,b)$ with $b$ decreasing from $r-1$ to zero, the corner $(-1,-1)$, and the bottom $(a,-1)$ with $a$ increasing from zero to $r-1$. This follows from the one-based order with the southeast corner last. Every point of the initial square is already earlier at those new centres.

The old destinations form the square $[-r,2r-1]^2$ outside the initial one. Use the actual LVI names in these coordinates. For the first new receiver $(-1,r-1)$, all $r$ points
\[
                  (r-1,r+i),\quad 0\le i<r
\]
are later, all have the same old name $T$, and each is already on an old full list. Neither new names on new points nor a larger reading budget for those identical columns can resolve this collision. In fact the $5r-1$ old destinations there retain just $4r$ distinct names. The same count holds on the first $r$ added lists. The duplicate at the second receiver occurs on the opposite side too.

## A local change with an exact price

Regard each destination as a subset of old **centres** seeing it. Each $T_i=(r-1,r+i)$ represents a complete row $i$. Use the following two families of hooks, indexed by $1\le j<r$.
\[
 B_j=\{(v-j,v-r):0\le v<j\},\qquad
 A_j=\{(r+v,r+v+j):0\le v<r-j\}.
\]
Take $B_0=A_r=\varnothing$. The sites of $B_j$ cover each cell of the lowest $j$ rows exactly once. Indeed each southwest hook covers the row to the left of its corner inclusive and the column below, peeling the top row and rightmost column off the rectangle. The northeast hooks of $A_j$ fill the complementary rows by the opposite rule. The original LVI name $C_j$ labels $B_j\cup A_j$, by substitution in its two diagonal formulas. Thus $T,C_1,\ldots,C_{r-1}$ are $r$ distinct names, and the new classes
\[
                  B_i\ \cup\ \{T_i\}\ \cup\ A_{i+1},\qquad 0\le i<r
\]
are still exact covers. This conversion moves the cut between two complementary rectangles past a single exposed row.

Put $m=\lfloor r/2\rfloor$. Label the new class $i$ by $C_{i+1}$ for $i<m$, by $T$ at $m$, and by $C_i$ for $i>m$. This changes exactly
\[
               r-1+\sum_{j=1}^{r-1}\min(j,r-j)
                    =r-1+\lfloor r^2/4\rfloor
\]
old assignments. It is the minimum if the other names are fixed and these $r$ names are retained. The first new receiver needs all $T_i$ distinct. Each of these names must fill all the core rows once. Its row $i$ excludes every northeast hook touching a lower row and every southwest hook touching a higher row, since each such hook would also touch row $i$. What remains is forced. The top right cell of the lower rectangle can only be covered by the hook at that cell, and induction peels the rectangle. Use the opposite corner in the upper rectangle. Thus $B_j$ and $A_j$ must split, at least the smaller part changes, and at most one $T_i$ can keep $T$. The displayed permutation attains every charge. More general changes of the sender remain a separate question.

## Coupling two turns

Use the same change after reflecting $y\mapsto r-1-y$, and then both changes after exchanging $x,y$. The four changed palettes are disjoint. They use the four axial names at the exposed end of an axis block and the two open triangles at opposite corners for each. The four corner diagonals stay fixed. For clarity write $T_i,D_i,R_i,L_i$ now for the four **new names** indexed by their axial sites
\[
      (r-1,r+i),\quad(r-1,-1-i),\quad(r+i,r-1),\quad(-1-i,r-1).
\]
Call the four unchanged diagonal names NE, NW, SW, SE, by the location of their square. The remaining $4(r-1)$ axial names are the ordinary vertical and horizontal groups of $2(r-1)$ each. Cost on the old sites is four times the one-side change above.

For $(-1,b)$ all known old sites on its shell outside the initial square have different names, even if some are dropped by chronology. Here is a count by disjoint groups.

* The ordinary horizontal names occur once each. The old part of the right side uses $T_0,\ldots,T_b$ and $D_0,\ldots,D_{r-1-b}$, including the two ends.
* In the southwest square the bottom side has the missing $T_{b+1},\ldots,T_{r-1}$, the diagonal SW and $R_{r-b},\ldots,R_{r-1}$. These three cases use the local corner coordinate $u>b$, $u=b$, $u<b$ in $(u-r,b-r)$.
* The northwest part of the top side likewise has $D_{r-b},\ldots,D_{r-1}$, NW and $L_0,\ldots,L_{r-2-b}$. Empty ranges cost nothing.

Thus the new vertical line $x=-r-1$ can use the $2r-2$ ordinary vertical names plus $R_0$, SE, NE. Repeat these $2r+1$ names with that period, putting NE at $y=-r-1$. Each complete new side sees one copy. By transposition use the ordinary horizontal names plus $T_0$, NW, NE along $y=-r-1$, with the same phase at the joint corner. There the old sites still visible can use only the $D_i,L_i$ groups. The two new lines use disjoint names except at their actual common point. This proves the claimed extension. The certified counts cover the chronological sublists, including the change at the seam on the last corner.

Finally use the balanced path readback from [LVI](campaign56_shellanchor.md#a-positive-formula-on-the-ordered-core) on the $8r$ names or on two equal blocks of $4r$ names. The lower bounds already hold at the origin. At the next centre $(r,-1)$ the bottom plain axial label at $x=0$ still repeats at $(0,-r),\ldots,(0,-2)$ for $r\ge3$. At $r=2$ the line assignment also repeats that label at $(0,-3)$. This defeats the **specified** new sender. Changing the sender can continue service, as the [complete ordered tests](campaign57_shelltwo.md) show.
