# Fixed and adaptive root prices after 571

[LIV lower bounds and measurement model](campaign54_rulers.md) · [Proof by construction](fiftyfive/halfprice.py) · [Layouts and counts](../artifacts/campaign55/halfprice.json) · [Independent replay](../test_composition55_halfprice.py)

Keep two occupied positions on a circle of $n$ dates, with the weight public and the incoming endpoint undisclosed. A stem query and an eighth-degree query are bought separately. Both cost one. The target is the indexed word. Write $T(r)=r(r+1)/2$. The new results are

* At $573\le n\le606$ the fixed cost is $n-33$.
* At $607\le n\le641$ it is $n-34$.
* At 572 it is between 539 and 540 inclusive.
* The adaptive price throughout is $\lceil n/2\rceil$.
* At **every** $r\ge1$ a fixed saving of at least $r$ is possible once $n\ge T(r)+\lceil r/2\rceil+128$. The former sufficient bound had linear term $10r$.

A cut begins a bin. Leave its start and the points after the successive specified spacings unmarked. Buy stems on the rest. The saving is the total number of spacings. By the [distance test](campaign54_rulers.md#1-the-distance-condition) all within-bin positive distances must be different and there may be at most one antipodal pair among all unmarked sites. With these conditions the panel distinguishes every word. Extra unmarked sites would change the conditions. Extra **marked** sites between bins are harmless subject to the antipodal check.

## Explicit longer records

For saving 33 take the following five nonsingleton paths. Append a separate path of one gap for each unused number from 1 to 33.
\[
 (8,31,26,20,28,13),\ (17,27,25,12),\ (23,11),\
 (10,30,15,21,22,32,19,16,33,14),\ (18,24,29,9).
\]
For 34 do the same through 34 with
\[
 (7,33,20),\ (9,34,14),\ (10,31,18,17),\
 (11,28,19,26,24,22,32,23,13,25,27,29,15),\ (12,30,21,16).
\]
Both use twelve paths, so the first fits at 573 and the second at 607. The second realizes all two-gap lengths 35 through 56. The LIV lower bound $T(r)+\lceil r/3\rceil$ forces these fixed prices up to the next transitions at 607 and 642. The archive permutes and reverses the paths separately at every length, checking the actual gaps at all installed cuts on every pair without a stem hit. If a probe hits $j$, the answer $G_j$ is twice the clockwise distance of the other endpoint. At 572 it replays the saving of 32.

The adaptive control uses the gap at zero to learn the ordinary separation $d$ of the two occupied positions. The remaining candidates $(i,i+d)$ are paths by residue modulo $d$. Take alternate vertices of each path, leaving the first edge of one component uncovered when all components are even. The panel verifies all pairs for every length. The lower bound is the [consecutive-pair default branch](campaign54_two.md#asking-for-the-actual-word-given-weight-alone). For odd $n$ equality at $\lfloor n/2\rfloor$ would require every question on that branch to test two consecutive-pair possibilities, leaving only stem questions and too many pairs of untested sites.

## A half-linear upper correction

Choose $q$ least with $4q\ge r$ and $\gcd(q,6)=1$. Then $q=2m+1$ and $0\le4q-r\le15$. First use gaps through $4q$. Keep the $q$ small gaps in singleton bins. For $1\le i\le q$ let $j$ be the representative of $i+m$ in $1,\ldots,q$ and take
\[
                        (q+j,\ 3q+i,\ 2q+j).
\]
The two adjacent sums are $4q+i+j$ and $5q+i+j$. The values of $i+j$ fill $m+2,\ldots,3m+2$ once, by interlacing the two parities. The bands are disjoint. For $q>1$ the triple sums $6q+i+2j$ are above both bands since $i+2j\ge m+4$. For $q=1$ the single triple $(2,4,3)$ gives adjacent sums 6 and 7 and total 9. They are mutually distinct since modulo $q$ their increments have slope three. Thus the distance condition holds. Discard excess gaps and split the affected triples into singleton paths on their remaining numbers.

For $1\le r<1200$ a direct finite bridge suffices. Assign paths in descending total length to whichever of two lists is currently shorter, charging one additional site per bin. Pack the first list tightly. On the second delay a bin just until none of its holes coincides with any hole of the first list in these coordinates. If $W$ is the longer final length, the largest $2W-T(r)-\lceil r/2\rceil$ is 52, first at $r=149$. The panel verifies all 1,199 cases. Use the two lists on opposite halves of any even calendar of length at least $2W$. For odd lengths concatenate with padding.

Here is the uniform extension for $r\ge1200$.

1. In each of the two stretches before and after the wrap of $j$, pair consecutive complete triples. Break any unmatched triple into singletons. Truncation at $r$ splits at most 15 triples into two singletons each. Thus the bin count is at most $2q+15+4\le r/2+27$. Put the exceptional singleton gaps larger than $q$ aside for the tail of list A. There are at most 36 and at least one, since $q$ is odd or there is a truncation. Write $H$ for their width, counting a gap $a$ as $a+1$ sites.
2. Take the least odd $k\ge21$ with $T(k)+k\ge H$. We have $21<k\le q$ since $q\ge301$, $H>q$ and $T(q)+q\ge36(r+1)$. Put the gaps $1,\ldots,k$ in the tail of list B. Pair the remaining small singletons consecutively. By minimality $D=T(k)+k-H<2k+1$. If $D>2$ transfer the gap $\max(1,\lfloor D/2\rfloor-1)$ to the very end of A. The two tail widths now differ by at most two.
3. Start A at zero and B at twelve. At each pair give the longer bin to the shorter list, ignoring the initial offset. The length discrepancy stays at most three. Within a triple the three differences of corresponding gaps have the same sign and magnitude one. Thus corresponding holes have displacements between 9 and 15 throughout. The only other gaps between successive holes on either list smaller than 22 are the unit steps from a bin end to the next start. An offset between 9 and 15 can hit neither a unit neighbor nor a hole beyond the next long gap. B's regular part ends 9 to 15 sites after A's.
4. Insert 20 blanks before A's tail. Start B's tail immediately. In $q+1$ consecutive positions there are at most three holes from A's tail, since the long gaps exceed $q$ and only the last gap could be short. With a free start $u$ on B and more than six gaps still to place, some remaining $j$ has both $u+j$ and $u+j+1$ free. At most six choices fail by the bound on $[u+1,u+q+1]$. For each of the last six gaps slide its two holes forward together until both are free. Among seven consecutive shifts each endpoint sees at most three exclusions, so the total slide cost is at most 36.

Before offsets, blanks and slides, the widths differ by at most five. The added cost per side is at most $\max(20,12+36)=48$. Thus twice the larger width is at most
\[
                 T(r)+r/2+27+5+96=T(r)+r/2+128 .
\]
This construction excludes **all** antipodal coincidences. The finite bridge does so too. Neither needs to exploit the one permitted coincidence.

## Remaining boundary

The lower correction $\lceil r/3\rceil$ and the sufficient correction $\lceil r/2\rceil+128$ are different. At 572, a saving of 33 would force exactly eleven paths with the 33 consecutive gaps, each used once. Searching near valid longer records did not settle that existence question. Only the displayed layouts and exhaustive replays enter the bounds.
