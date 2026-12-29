# What an odd period changes in the twist test

[Infinite-order problem](real_traces.md) · [Calculation](odd_twists.py) · [Data](../../../artifacts/campaign57_pilot/gln_odd_twists.json)

One control for the two-axis test originally treated the failure criterion as independent of the phase group. An exhaustive calculation at period 17 disagreed. Here is why. This is a finite model of a local moment, with the phase alphabet restricted for **both** the unknown and the test. It imposes no such restriction on any global theorem.

Use additive exponents in $\mathbf Z/n$ for $n\ge3$ odd, a primitive $n$-th root and all four complex power sums. As before a test has angular exponents $(A,B)$ and the four offsets are $\pm(A+B)$ and $\pm(A-B)$. The labels are the four rank-one products in the same order. Equality at a row means equality of unordered multisets after applying its offsets.

**All obstructions.** A list fails precisely when it is contained in one of

* a **single** horizontal or vertical line, or a single line $A\pm B=c$,
* a progression $P,P+V,P-V$.

The coordinates, offsets and containments are taken modulo $n$. This works at composite odd periods too. Two points always lie on a progression. The worst lists with at least four distinct points are contained in one of the four kinds of line. In particular every list of $n+1$ distinct rows works. For an odd prime period, the $n$ points $(j,j^2)$ even allow loss of **any $n-3$** tests. Every allowed line has at most two intersections and a midpoint of two distinct parabola points cannot be on the parabola because $2$ is invertible. This gives the optimal length $e+3$ for $0\le e\le n-3$.

### Proof

The sum of the four exponents gives twice the common opposite sum. Divide by four to remove the same centre from both arrays, leaving $(x,-x,y,-y)$ and $(X,-X,Y,-Y)$. Thus the ambiguity of opposite products disappears. If exactly one coordinate changes, one diagonal is constant by cancellation of the other pair and invertibility of two.

If both change and some row matches the pairs without swapping them, translate it to zero. Then $(X,Y)=(-x,-y)$ and no other unswapped row is possible. At every remaining row the same two disjunctions as in [the general proof](real_traces.md#on-two-axes-the-bad-complex-lists-are-exactly-three-shapes) hold. If $x+y$ or $x-y$ vanishes they force $B=0$ or $A=0$, respectively. Otherwise only opposite rows can occur.

Suppose every row swaps. The two equations are
\[
 X=y-2B\ \text{or}\ -y-2A,\qquad
 Y=x+2B\ \text{or}\ -x-2A.
\]
At three or more distinct rows the first equation forces repetition of $A$ or of $B$. Two rows with equal $A=a$ force $X=-y-2a$ and $Y=-x-2a$ since their $B$ values differ. At a row with $A\ne a$, both other alternatives must hold. Adding those two equations to the two already fixed gives $X=x$ and $Y=y$, impossible. The case of repeated $B$ is symmetric. This is where a half-turn could have survived at even order.

Conversely, if $A=a$ is constant, replace $(x,y)$ by $(-y-2a,-x-2a)$ and use a pair that changes. For constant $B=b$ use $(y-2b,x+2b)$. For a diagonal, invert one shifted coordinate. For a progression translate its centre to zero and take $x=V_2-V_1,\ y=V_1+V_2$ against their negatives. At least one changes for a nonzero step, and the two pairs match at all three tests. Singletons are already on lines.

### How often is a distinction lost?

In fact the complete collision set of any two different arrays is **empty, a whole line, or exactly three rows in progression**. This gives another proof of the criterion. Different centres have disjoint observations. At common centre choose the unique translation solving
\[
  2(A+B)=-x-X,\qquad 2(A-B)=-y-Y .
\]
In translated coordinates compare $(u,v)$ with $(-u,-v)$, where $u=(x-X)/2,\ v=(y-Y)/2$. The origin matches by inversion. If $u$ or $v$ vanishes the agreement is exactly a diagonal. If $u=\pm v\ne0$ it is exactly a horizontal or vertical line by the swapped equations. Otherwise, besides the origin precisely the rows
\[
                      \pm((u-v)/2,(u+v)/2)
\]
match by swapping. The four lines of exceptional differences have pairwise intersection just zero, even over an odd composite modulus.

Counting unordered pairs yields $2n^3(n-1)$ line collisions and $n^3(n-1)(n-3)/2$ three-row collisions, excluding the lines from the latter count. Indeed choose a first array, a nonzero difference vector and divide by two. Each line occurs $n^2(n-1)/2$ times. Each nonline progression occurs $n$ times, once for each common centre. Its middle row is unique, since if $3V=0$ the two coordinates of $V$ lie in a subgroup of size at most three and must obey one of the four exceptional relations. For instance at period 15, among 3,375 arrays there are 94,500 pairs matching on a whole line and 283,500 pairs matching on exactly three rows. There are no pairs matching only once or twice.

### Checking whole lists at once

For each period in the archive the program forms all $n^3$ labelled arrays and all $n^2$ tests. For every unordered pair of arrays it records the mask of tests on which they agree by inverting the observation buckets. Every predicted maximal failure mask occurs, and every observed failure lies inside a predicted mask. For masks of size at most two this last check uses the progression fact. This verifies all list lengths, including repetitions, at those periods. The proof above establishes the infinite family.
