# LV follow-up · A summary at twelve steps

After the [nine-step optimum and uniform four-bit construction](campaign55_motionsummary.md), test every balanced twelve-step walk with the same compass, rays and message contract. The exact question is whether four messages again suffice at half the decoder-only installation of 54 cells. Use only count summaries, no public first edge. Retain every bounded face in the primary observation and test based and cyclic targets separately. Try to prove a lower bound from classes forcing specified cells. If a candidate bank exists, verify it on the actual ray words for every walk. Use the same compartment between copy losses and whole-cell losses. This is a new size, explored after the nine-step results.

## Result

At twelve steps the two targets split. **Based recovery needs exactly three messages and free recovery exactly four.** Both take two fixed bits once. Over two independent count tables a product of the three-message alphabets still costs four bits. Over five, $3^5=243$ fits in eight bits, compared with ten for the product of four-message alphabets. These are product constructions with separate installations. A collective optimum would need its own lower bound.

There is also a limit to the three-message phenomenon. **For all sufficiently large $n$, at least four messages are necessary for both targets.** The proof below derives a constraint on location sharing from actual coupled triangle exchanges, using the geometry of the count box.

[Verifier](fiftyfive/motionlarger.py) · [Banks and obstruction census](../artifacts/campaign55/motionlarger.json) · [Independent replay](../test_composition55_motionlarger.py)

## Twelve steps

There are 34,650 walks and 16,641 count tables. The archive stores witnesses in the original [one-based cell numbering](liv_pilot/punctures.py). Each menu contains 27 of the 54 inner sites.

* The three marked menus serve 11,693, 3,169 and 19,788 histories when the first suitable menu is used. Trying them on free readings leaves classes containing 1,058 histories unserved. In particular walks 290 and 1,207 in zero-based generator order remain confused on all three.
* A cyclic bank uses three full sectors of the inner hexagon (one per indicated ordering of the three coordinates), the two cyclic coordinate rotations of this choice, and a fourth menu containing the 24 sites of the radius-two hexagon plus sites 5, 53 and 69. The four menus serve 20,971, 4,337, 3,897 and 5,445 histories.
* The verifier projects a full reading. An independent test places each panel directly and demands recovery on every class. A selection from the larger fixed inner installation has the same message price. Double each site for a reported copy failure, replacing the cap by 54. The lower bounds below concern compulsory cells, each of which must then have two copies. Loss of an entire compulsory cell remains fatal.

The [triangle argument](campaign55_motionsummary.md#why-one-bit-cannot-suffice) rules out two messages. To rule out three for free loops keep only singleton obligations. In a class delete one puncture at a time from the complete reading. A collision makes that cell compulsory. It suffices to try unit triangles whose three edges occur. Even one such family of obstructions would suffice for the lower bound. Let $D_v$ consist of all cells compulsory in a class also forcing $v$, including $v$ itself. This is a union over all such classes. Every inner site occurs. The cyclic closed neighborhoods have sizes 9, 11, 13, 22 and 37 with multiplicities 12, 6, 12, 18 and 6.

Suppose three menus solve this relaxed problem, and delete occurrences until the total number is minimal. Call $v$ private to menu $i$ if present only there. Then $D_v$ is contained in menu $i$. Conversely if $D_v$ is contained there, $v$ must be private. Otherwise drop it everywhere else. Every class forcing it can now be sent to menu $i$ in the relaxed problem.

For each menu enumerate the union $A_i$ of all $D_v$ of its private sites. Start with zero, successively adjoining each neighborhood or skipping it, and reject unions above the cap. The private set $P_i$ is exactly $\{v:D_v\subseteq A_i\}$. This gives 2,267 candidates per menu, including the empty private set, and 2,266 with a nonempty private set. The largest private set has eleven sites. There must be at least 27 private cells in total because three budgets give only 81 appearances on 54 compulsory sites. Hence all three private sets are nonempty and the candidates must be distinct.

Order by decreasing private size and break ties deterministically. Require $A_i\cap P_j=\varnothing$ for $i\ne j$ and
$$
 \sum_i |P_i|\ge 27+|A_1\cap A_2\cap A_3|.
$$
The intersection contains sites needing three appearances. After imposing the size constraints and the first candidate's incompatibilities, the remaining 15,987 triples all fail. For based readings the parallel calculation leaves 2,526 triples. To find the positive witness one can pin such a triple, allow the unused slots to be filled and impose the [full face obligations](campaign55_motionsummary.md#an-exact-test-for-any-size). The certificate requires just the direct decoding replay.

## An asymptotic obstruction from the geometry of possible visits

Scale a prefix-count cube to $[0,1]^3$, projecting by $\pi(a,b,c)=(a-c,b-c)$. Permute coordinates to represent a given point by $(r,t,0)$ where $0\le t\le r\le1$. Write $d=1-r$. The region of other points visitable on the same monotone path through that point is the union of two projected boxes.

* Before the given point choose the largest lift $(1,t+d,d)$. Every point of the box from zero to this lift can occur earlier.
* After it choose the smallest lift $(r,t,0)$. Every point of the box from this lift to $(1,1,1)$ can occur later.

Both assertions are exact on the integer lattice before scaling, since each lift is integral and comparable points extend to a coordinate-step path. A projected box of side lengths $a,b,c$ has area $ab+ac+bc$, by splitting into three parallelograms. The two areas here sum to $1+4d+d^2$. Their intersection has
$$
 -d\le y\le t+d,\quad -d\le x-y\le1-t,\quad -d\le x\le1.
$$
The last condition clips two triangles of side $d$ from a rectangle in $(y,x-y)$. The area of the union is therefore
$$
 V(r,t)=1+2d-t(r-t).
$$

To transfer this area to actual compulsory cells take a base path with $n-6$ steps of each type, visiting two chosen vertices in that smaller lattice. At each visit insert **three** triangle circuits. The first ends in the same letter as the original outgoing step. Then place a desired incident triangle and an auxiliary incident triangle. Pick the auxiliary so that swapping these last two changes the cyclic turn counts. Such a choice always exists by the six-vertex check with equal incoming and outgoing letters. The other insertion remains unchanged. This makes both desired cells compulsory in one and the same count class, even in the free problem. Distinct visits suffice, and coincident vertices affect only a bounded number of cells.

It follows that the neighborhood of a cell incident at the given vertex contains at least
$$2(n-6)^2 V(r,t)-O(n)$$
cells. Indeed take triangles contained in the projected boxes. Their boundary loss is $O(n)$ uniformly because the number of linear sides is bounded. The outer strip of the full inner installation beyond $H_{n-6}$ itself has only $O(n)$ cells. Thus a cell private to any one menu of size $3(n-1)^2$ must have $V(r,t)\le3/2+o(1)$, except for a negligible fraction. Choosing any incident vertex shifts scaled coordinates by $O(1/n)$.

In the sector of area $1/2$ this inequality in the limit requires
$$
 t(r-t)\ge 3/2-2r .
$$
It holds on the whole slice for $r\ge3/4$, nowhere below $r_0=\sqrt{22}-4$, and on a slice of length $\sqrt{r^2+8r-6}$ between. This length is at most $(3/4)\sqrt{(r-r_0)/(3/4-r_0)}$, by factoring the quadratic and bounding its larger factor at the top. Hence the fraction of all possible private sites is at most
$$
 1-(3/4)^2+(3/4-r_0)+o(1)
 = 5.1875-\sqrt{22}+o(1)<1/2 .
$$
The passage to fractions uses ordinary lattice area sums, with the equality curves of area zero. Three menus at half capacity would need at least half the sites private. This proves the claimed eventual obstruction.

The turn census now constrains a planar area, and the area makes a falsifiable prediction about actual menu incompatibilities. The direct lattice projection check recovers the exact union area on each grid through side seven. The twelve-step marked example also guards against a stronger assertion at every finite size. A next question is whether four messages eventually suffice, or a further obstruction comes from sites appearing in exactly two menus. The current general upper bound is sixteen messages. No onset threshold is inferred from this limit.

