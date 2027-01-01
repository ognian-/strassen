# Two shifted coordinates still force the same sextic

[Forecast](campaign65_product_forecast.md) · [One shift](campaign64_product.md) · [The original rows](campaign63_product.md) · [Program](sixtyfive/product.py) · [Receipt](../artifacts/campaign65/product.json)

For the marked twenty-character summand on the degree-33 Fermat fourfold, a detector with **rational equation** must have degree at least **21**, allowing a mixed rational primitive Hodge witness. In degree twenty the first-order equations alone accept precisely the rational quadratic multiples of
\[
                        h_6(x^3)=\sum_{|u|=6}x^{3u}.
\]
Order two excludes them all. For complex coefficients see instead [the loop obstruction at ten](campaign65_product_grid.md).

## The first reading

Use the [separated coefficient grades](campaign64_product.md#which-part-of-the-tensor-is-changed). For a term $x^{3u+r}$ with $0\le r_i\le2$, the ordinary residue $r$ must agree in any contributing first-order row within one grade. For each of the 20 mandatory labels $v$ test the targets
\[
          3u+v=z,\qquad z+r\le32\mathbf1 .
\]
An active term requires another $t\ne u$ with $3t+w=z$, among all possible 2,880 exceptional labels $w$. The exceptional support consists of entire twenty-element orbits, with the same orbits in both grades. Use the same names $A,B,C,D$ for the four [label shapes](campaign63_product.md#the-fifteen-coordinate-lines-must-all-be-filled).

The first elimination repeats the mandatory-label test until stable. For $|u|=3,4$ nothing survives. For $|u|=5$ the only surviving residue vectors, up to cyclic rotation of the first five slots, are
\[
                      002210,\quad 021110,\quad111110.
\]
There are respectively 158, 206 and 207 surviving monomials. Thus the fixed mandatory-label test alone no longer removes the unwanted degrees.

### Transport the shifted slots too

Repeat the [orbit and monomial test](campaign64_product.md#force-an-aligned-term-and-repair-the-missing-implication), carrying $r$ as well as the entire set $J$ of axes at which some active orbit has a multiple of eleven. Each orbit has one such special axis. A state $(u,r,J)$ is expressed in the coordinates putting one required orbit in the marked order. Thus $5\in J$. Use a cyclic rotation of the first five coordinates to put $r$ in least order. When considering a partner $(t,w)$ as above, require all three states for

1. $t$ in the current order,
2. $u$ in the order putting the orbit of $w$ in marked position,
3. $t$ in that same new order.

The second and third transport $J,r$ together. Matching each value of $w$ to the corresponding position on a marked label of its sorted shape gives such an order. In any actual solution all monomials occur simultaneously with all active orbits. This proves by induction that eliminating a state without a required partner never loses a real solution. In particular a quintic state transported outside the short list of three is impossible. Beginning even with all 252 quintics on each of the three positions, the totals over $J$ go from $(8064,8064,8064)$ to $(136,400,4992)$, then $(0,0,2112)$, then zero.

For $|u|=6$, $r=e_j+e_k$, where $j=k$ is allowed. To force a $5+1$ monomial with the five on some axis in $J$, assume there is none. Apply the same test to the five normalized shift types, starting each with 14,224 states after this prohibition. All disappear after thirteen passes. Hence in every nonzero sextic slice at least one such aligned pair of a monomial and an orbit occurs.

### Repair seven failures of binary propagation

Put the aligned monomial at $(0,0,0,0,1,5)$ and its orbit in the marked order. There are 21 choices of $j\le k$. Use all permutations of the [seventeen two-term rows](sixtythree/product.py) which fit the target bound. Each row forces its other term and its entire other orbit when its first term and first orbit are present. On fourteen placements this already forces all 144 orbits and all thirty ordered $5+1$ terms. Call a placement successful when these consequences hold. The following table gives the seven remaining placements in proof order.

| Shifted sites | Available monomials | Available orbits | Monomials left at rejection |
|---|---:|---:|---:|
|00|456|120|376|
|01|456|120|167|
|02|456|112|146|
|03|458|124|0|
|04|454|108|185|
|05|453|102|22|
|22|444|108|27|

For each placement let $F,V$ denote the terms and orbits already forced by the binary rows. Suppose the alleged solution avoids all previously successful placements. Forbid a pair if it aligns the five of a $5+1$ with a special axis and, on reordering it as above, takes the shifted sites to a successful placement. Delete any candidate monomial forbidden with any orbit in $V$, and any candidate orbit forbidden with any term in $F$. This gives the two middle counts.

Now for a remaining monomial require a partner for every live row on every orbit in $V$. Both the proposed partner term and partner orbit must be available, and both monomials must also be allowed on the partner orbit. Delete failures in lexicographic monomial order, repeating until a forced term in $F$ is lost. Each of the seven cases reaches that contradiction. Hence it too forces a successful placement, and we can append it to the successful list. This proof only needs to hit **one** forced term, which explains the large remaining counts. It repairs the failed prediction one would get by using only binary implications.

## The coefficient constraint

Let $F$ now denote any active rational sextic slice and $T_{ij}=[y_i^5 y_j]F$ in $y=x^3$. All $T_{ij}$ and all exceptional coefficients are nonzero.

For two distinct shifted sites, the grade-one targets are undamaged. Thus [the four $D$ rows](campaign64_product.md#recover-the-coefficient-law-without-the-damaged-grade) apply exactly as before. In particular the directed five-cycle transports the rational ratios and forces ordinary alternation, then the special swap gives full alternation. All coefficients of types $51,411,3111,321$ equal one common $t\ne0$. At the grade-two $B$ target $(0,2,6,8,9,10)$, place the 6 and 8 on any desired pair and the 10 away from both shifted sites. This gives every $33$ coefficient equal to $t$. All six of the original final grade-one rows are available.

For a **double shift** at $a$, either grade loses targets having compressed entry 10 at $a$. To replace the lost inference, place the special entry at $a$ in the same $B$ row. It is the 6 slot. The 8 slot can go to any $j\ne a$, leaving the 10 harmless. Hence the coefficient ratio for swapping the special entry from $a$ to $j$ is
\[
                 \rho_j=-[y_a^3 y_j^3]F/T_{ja}.
\]
This is a nonzero rational number independent of the four other assignments. By [transport under units](campaign63_product.md#then-the-coefficients) this holds for every ordinary entry at $j$, on every shape. In fact units preserving the $B$ shape cycle the ordinary entries.

On $D$ with special entry at $a$ all ordinary permutations are possible without damage. The first two comparisons of ordinary entries on the other five sites give $r_{ij}=-T_{ij}/T_{ji}$ for swapping 1 and 5, and $r_{ik}=-r_{ij}r_{jk}$. This is the [same five-cycle calculation](campaign64_product.md#recover-the-coefficient-law-without-the-damaged-grade) on five sites. Write $r_{ij}=-s_i/s_j$ and transport around the cycle of ordinary values by units. The last edge forces $(s_i/s_j)^5=1$, hence ordinary alternation with special entry at $a$. Unit transport gives the same conclusion for all shapes there.

The swap rule $\rho_j$ now extends alternation among the ordinary entries to **each** special position. Indeed for any assignment with special position $j$ swap back to $a$ and divide by $\rho_j$. This bijects all assignments with those for special position $a$ by a fixed transposition, preserving all relative signs. Thus the ratio $R_{ij}$ of moving the special entry between two arbitrary positions is independent of every other entry on that shape.

Use the four $D$ comparisons again. For any required assignment of the occupied sites of $51,411,3111$ or $321$, the terminal 10 can be placed on an unused site away from $a$. The first three comparisons give their [usual consequences](campaign63_product.md#then-the-coefficients) for the first three types, with one common value $t$. In the fourth, for fixed destination $j$ the ratio $R_{ij}$ equals $-t/[y_k^3 y_l y_j^2]F$ for distinct $k,l$ outside $i,j$. Again put the 10 on one of the two remaining sites away from $a$. Varying $k,l$ makes the ratio independent of the source at fixed destination. Reciprocity and a circuit transposing two ordinary labels force it to be $-1$. This gives full alternation and all $321$ coefficients. The $B$ row recovers all $33$ coefficients by keeping the 10 away from $a$.

Subtract $t h_6$, which solves the first-order rows by [the interlacing determinant](campaign63_product.md#a-converse-before-the-second-observation). Use the same six rows there on the difference. For types $42,6,222,2211$ the new unknown has a zero at the terminal 10 and at least one more zero, so the 10 can avoid $a$. For $21111$ this fails when the unique zero is at $a$. With $a$ first, the uncompressed grade-two target $z=(5,20,14,23,26,29)$ has exactly one contributor among these unresolved terms and $111111$. That contributor is $(0,2,1,1,1,1)$. Permute the last five slots and then apply the final row for $111111$. This finishes the double shift too.

## A second reading distinguishes the quadratic coefficients

Thus $f=h_6(x^3)Q(x)$ with $Q=\sum u_i x_i^2+\sum_{i<j}b_{ij} x_ix_j$. Conversely every such rational $Q$ passes first order for the actual [symmetrized marking](campaign63_product.md#a-converse-before-the-second-observation). At second order again separate the grades since $f$ is rational. Use any permutation of the multiplier
\[
                      h=(31,28,16,10,4,1)
\]
of [the degree-eighteen square](campaign63_product.md#the-geometric-obstruction), subtracting a nonnegative vector of total four from it to obtain a degree-86 multiplier. The signed value before the subtraction is nonzero, a common factor times $6c_v/99$ with the matching permutation of the required shape $D$. Permuting two multiplier entries changes its sign by the proved alternation. A repeated entry gives zero.

First subtract $2e_i+2e_j$ with the corresponding entries large enough. This residue modulo three occurs only once among quartic exponent vectors. It therefore forces
\[
                        b_{ij}^2+2u_i u_j=0
\]
for every pair. In particular at most two of the $u_i$ can be nonzero over the rationals. Now suppose $u_i\ne0$. Put 31 at $i$ and 28 at a site $j$ with $u_j=0$. Subtract $4e_i$. The other quartic terms of that residue have exponents $e_i+3e_k$ with $k\ne i$. For $k\ne j$ their effective multiplier has two 28s, so gives zero by alternation. At $j$ the multiplier has the two entries exchanged, but the coefficient is $2b_{ij}u_j=0$. The surviving value is $u_i^2$ times the original nonzero value, a contradiction. All $u_i$ vanish, and the pair equations then kill all $b_{ij}$. This proves the claimed lower bound. No existence at 21 follows.
