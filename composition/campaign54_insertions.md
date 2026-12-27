# Campaign LIV · Memory before the next labelled branch arrives

[Current-image theorem](campaign54_branches.md) · [One-point and multiple-point formulas](fiftyfour/_insertions.py) · [Actual image partitions](../artifacts/campaign54/branchstates.json) · [Transmission test](campaign54_branchtransmission.md)

**A prescribed future point can require more memory than the whole current image. Delaying its disclosure can cost more again.** With four labelled branches at contact one over seven symbols and four digits, the exact numbers are 14, 686 and 4,802 states on the same histories. At higher precision no menu of single points at that contact can eliminate every nontrivial merge.

### Observation and minimality

Let $R$ be a discrete valuation ring with residue size $q$, $\pi$ a uniformizer, $R_N=R/\pi^N$. All points are distinct modulo $\pi^N$. A history is an ordered list $a$ of $n$ points. A continuation appends a permitted labelled list $Z$. The observer must decide membership of **any** input vector in the image $E_N(a,Z)$ of ordinary joint polynomial evaluation. The empty continuation is included. Two histories share a stored state precisely when their legal domains and all those images coincide. Unequal images at a common continuation are distinguished by a vector in one only. With equal lengths a particularly simple choice is the point tuple from one list. It generates that list's unital evaluation algebra, so membership on the other list would force equality.

A representative of each class suffices. Where further insertions are allowed, append the disclosed point to that representative and pass to the remaining continuation class. This is well-defined by the equality of all the tested responses. Testing only maximal lists suffices if all legal lists are their prefixes, since projection takes an evaluation image onto the image on the shorter list. Order changes just permute coordinates. All counts below are exact alphabet sizes for zero error. Fixed length binary storage costs their ceiling logarithms. An address or a runtime is charged separately.

## One point on an arbitrary contact tree

Assume the old points share a residue. At least two of them are fixed anchors. Keep the whole labelled contact tree with the fixed menu of new points, including all its distances to the old points. This includes the case of one prescribed point. For a finite labelled list $A$ write
$$
 h(A)=\max_{B\subseteq A}\left(N|B|-\sum_{i<j\in B}v(a_i-a_j)\right).
$$
Here and below the sum runs over unordered pairs. This is the length of $E_N(A)$ by the [branch theorem](campaign54_branches.md). Let $P$ consist of all fixed anchors and the menu points. Give each anchor weight $N$ and each possible insertion $z$ weight
$$
                  \lambda_z=N+h(a)-h(a,z).
$$
Define
$$
 H(P)=\max_{B\subseteq P}\left(\sum_{i\in B}\lambda_i
                             -\sum_{i<j\in B}v(i-j)\right).
$$
Within the fixed tree **every state contains $q^{h(a)-H(P)}$ histories**. The numerator for the state count is obtained by assigning labelled child digits at each depth below $N$. With $b$ children already occupied by pinned addresses among $m$ children of a cluster, the factor is $(q-b)_{m-b}$, the falling factorial. Include the anchors and all menu points among those pins. Divide the product by the class size.

Here is why a maximum over the contact tree can give the exact price even though it does not identify the admissible vectors.

1. For an old value list $F(a)$ fixed modulo $\pi^N$, the possible values at $z$ form a coset of an ideal in $R_N$. The kernel of projection from the enlarged image has length $h(a,z)-h(a)$, so this ideal is $(\pi^{\lambda_z})$. The old list determines $F(z)$ through **exactly** $\lambda_z$ digits.
2. Within the current class a change in the generator is $a'=a+F(a)$ with $F$ zero on the anchors. To keep the same image after a given insertion it is necessary and sufficient that some representative of $F(a)$ vanish at $z$. This is precisely $F(z)=0\bmod\pi^{\lambda_z}$. A different representative is allowed for each alternative. These changes preserve all required contacts. In fact fixing the two distinct colliding anchors makes the derivative of $X+F(X)$ equal to one modulo $\pi$ on their common residue, by their divided difference. Therefore distances in this residue are preserved, also to a fixed insertion by using its own representative. Points in a different residue have contact zero. Equal lengths turn inclusion into equality.
3. The length of the simultaneous readings of $F$ on $P$ with these individual precisions is $H(P)$. For a direct proof append the diagonal columns $\pi^{\lambda_i} e_i$ to the ordinary Vandermonde evaluation matrix. The length of the quotient by this lattice is the minimum valuation of a full minor. On choosing diagonal columns outside $B$ one adds their weights and the minimum minor valuation on $B$, the pair contact sum there by the Vandermonde determinant. Subtract from the sum of all weights. The reading map from $E_N(a)$ onto this image is well-defined by step 1 and surjective by polynomial evaluation. Its kernel is the class of changes just described.

This proof works for arbitrary characteristic in the stated ring model. In the [calculator](fiftyfour/_insertions.py) the maximum is evaluated by taking the weights at the leaves, merging the children's decreasing marginal returns and subtracting $0,1,2,\ldots$ on each positive-depth cluster. Summing the positive returns at the root gives the optimum. The decreasing order is preserved at every step. The [literal census](fiftyfour/branchstates.py) checks 12,470 histories on 882 labelled contact trees, including binary residue fields, by reducing the actual images of all the polynomial rows.

### Cost of disclosing the address

With the old position list fixed, two alternatives give the same enlarged image iff their $\lambda$'s coincide and the alternatives agree through those digits. Necessity follows by projecting back to the old image and comparing the fibre over the identity polynomial. Conversely every integral polynomial preserves such a congruence, so the cosets agree over every old reading. Thus the exact number of address messages is the number of distinct pairs $(\lambda_z,z\bmod\pi^{\lambda_z})$. These pairs can be used uniformly in the stated tree. Without disclosure of any kind the observer can answer all alternatives with one answer just when there is a single address class.

For example, on the four normalized points of the [five-symbol pilot](campaign54_branches.md#exactly-how-many-labelled-images-are-hidden-by-contacts), use the missing leading residue for the new point. The three cohorts have disjoint current images because the anchors fix the leading residues. There are 1,250 histories per cohort. Each has ten current images and 250 distinct images after appending the prescribed representative. This gives **30 to 750** over all three cohorts. Within a cohort the new position at $N=4$ has 25 possible tails, all address-distinct. The state size remains 250 even when every such tail is possible, as the formula below confirms. We do not give the same fixed leading residue to a history already occupying it.

## Several positions and repeated leading residues in the menu

Suppose now that all old and actual new branches meet at common order $r$, $0<r<N$, with anchors $0,\pi^r$. Write the other $d=n-2$ old points as $\pi^r x_i$ and the possible new positions as $\pi^r u$. The normalized old residues are distinct, avoid 0 and 1 and come from a public set of size $w$. The new residues avoid this set and both anchors. There are $h$ new residue groups. A continuation may select any $s$ of those groups with $1\le s\le h$ and **any one** supplied address within each selected group. No group can be used twice.

The number of histories is
$$
             T=(w)_d q^{d(N-r-1)} .
$$
The current class size is $q^{\sum_{j=0}^{d-1}(N-(2+j)r)_+}$. With a single representative per new residue the future class size is
$$
        \boxed{q^{\sum_{j=0}^{d-1}(N-(2+\min(h+j,d+s-1))r)_+}} . \tag{1}
$$
In each case divide $T$ by the class size to get the least state count. A fixed list corresponds to $h=s$. With one representative per residue, a prior message partitioning the $h$ alternatives into $b$ classes for just one future insertion costs the worst storage in (1) with $h$ replaced by $\lceil h/b\rceil$. Use balanced buckets. No partition can avoid a bucket that large.

For the seven-symbol test, the old variable residues are 2 and 3 in either order. The new representatives have residues 4 and 5.

| Precision | Histories | Current | One fixed | Either address, disclosed later | Both together |
|---:|---:|---:|---:|---:|---:|
| 2 | 2 | 2 | 2 | 2 | 2 |
| 3 | 98 | 14 | 98 | 98 | 98 |
| 4 | 4,802 | 14 | 686 | 4,802 | 4,802 |

For example at precision four the tuples with last two entries $(2\pi+\pi^3,3\pi)$ and $(2\pi,3\pi+2\pi^3)$ agree after $4\pi$ and split after $5\pi$. The archive encodes a polynomial as its ordinary base-$q$ digit word. With at least $d$ distinct alternatives and one insertion, (1) leaves $d(N-nr)_+$ free digits. These are precisely the changes beyond the visibility of the enlarged image. Thus sufficiently many alternatives force individual histories through the visible precision, and at higher precision **all** single insertions at that contact still miss those digits.

### Exact rule including nearby alternatives

[Direct intersections](fiftyfour/branchmemory.py) · [Tested menus](../artifacts/campaign54/branchmemory.json)

Put $D=(N-2r)_+$ and $M=\min(D,(d+s-1)r)$. If $d=0$ or $D=0$, there is no nontrivial merge. Otherwise order the normalized addresses in each group $g$ by successively taking a point of smallest total contact with its earlier choices in that group. Write $\delta_{g,k}$ for this minimum with $k$ earlier choices. The first cost is zero. Make the following list of precisions.

* Include $h-s+1$ copies of $M$.
* For $j=1,\ldots,d-1$ include $\min(D,(d+s-1-j)r)$.
* For each group include $(M-\delta_{g,k})_+$ for $1\le k<|g|$.

Let $B$ be the sum of its largest $d$ entries. Then the common class size is
$$
                              \boxed{q^{dD-B}}. \tag{2}
$$
With one address per group this reduces to (1). When all lifts in a normalized residue are available, the first $d$ choices suffice since $d<q$. One may choose distinct next digits to get $\delta_{g,k}=k$ as long as there is a next digit. At $q=11,r=1,n=6,N=8$ with two future positions in two groups, one representative per group leaves ten free digits, two representatives differing at the next digit leave seven, and three leave the same seven. The counts concern possible histories within one class.

### Proof of the rule

Fix the old normalized $x_i$. A difference between equivalent generators is zero at the anchors and must vanish at the selected $s$ insertions in a representing polynomial. Move these $2+s$ fixed points first in Newton interpolation. A polynomial zero at these points modulo $\pi^N$ is equivalent on all the other points to one divisible by their monic product. Indeed the $j$-th Newton coefficient before the final product is divisible by $\pi^{(N-jr)_+}$ by induction on the ordered fixed points. Each term therefore vanishes everywhere in this cluster at precision $N$.

Remove the two anchor factors from the differences. Write the remaining coordinates as $f_i$ modulo $\pi^D$ so that
$$
             a'_i-a_i=\pi^{2r}x_i(x_i-1)f_i
$$
on the variable points. The factors $x_i(x_i-1)$ are units. For $P(X)=\prod_{\rm selected}(X-u)$ the vector $(f_i/P(x_i))$ must be a linear combination of evaluations of $X^j$ with coefficients divisible by $\pi^{(s+j)r}$ for $0\le j<d$. The higher monomials reduce by the monic old polynomial $V(X)=\prod_i(X-x_i)$ and add no possibilities. This test is also sufficient. With no selected positions it gives the current class size immediately.

For a polynomial or evaluable fraction $b$ write
$$
              [f,b]=\sum_i f_i b(x_i)/V'(x_i).
$$
All denominators are units. Pairing monomials in complementary degrees gives ones on the antidiagonal and zeros below total degree $d-1$, by extracting the leading coefficient in Lagrange interpolation. Therefore the exact tests are
$$
         [f,X^j/P]\equiv0\bmod \pi^{m_j},
         \qquad m_j=\min(D,(d+s-1-j)r),\quad 0\le j<d .
$$
Higher coefficients already satisfy at least as strong a divisibility test. This gives the equivalence by triangular elimination.

First take one address per group and set $W$ equal to the product over all $h$. Clearing $W$, the degree-zero tests use all products of $h-s$ distinct omitted factors. They span degrees through $h-s$. Take $h-s+1$ fixed addresses and use the products omitting one of those in turn. Their values there form an invertible diagonal matrix. Including tests through $j$ spans all degrees through $h-s+j$ by monicity. This gives the first two parts of the list.

Here are details for the last part, where denominators within a group need not be relatively prime. For group $g$ with ordered choices $u_0,\ldots,u_{b-1}$, the integral span of the simple fractions $1/(X-u_i)$ is generated by
$$
         \frac{\pi^{\delta_{g,k}}}{\prod_{i=0}^k(X-u_i)},
                   \qquad 0\le k<b .
$$
Indeed expand each simple fraction successively in these nested denominators. At order $k$ the numerator coefficient on the unscaled fraction is $\prod_{i<k}(u_j-u_i)$ for the choice $u_j$, $j\ge k$. This is divisible by $\pi^{\delta_{g,k}}$ with unit quotient on the diagonal. Earlier choices have coefficient zero. Thus both changes of generators are integral. The costs increase weakly since inserting a point only adds nonnegative contacts.

Products across different groups now have the sum of the costs as weight. For each new pole order $k+1$ in a single group, with $k\ge1$, keep its nested fraction times simple first factors in any other $s-1$ groups. This is available at precision $(M-\delta_{g,k})_+$. It supplies one additional direction at that precision. To see sufficiency, clear the nested denominators of any product test $X^j/\prod_g P_g$. If it uses a higher order in group $g$, subtract a multiple of that group's kept row to remove its last pole. Use the common denominator with all first factors and the needed additional ones. At the last root of this group the numerator of the kept row is a unit, because every factor outside this group has unit difference there. Polynomial division by the last linear factor is therefore integral. The row being subtracted has precision at least that of the test, since its cost does not exceed the sum of costs and $M\ge m_j$. Eliminate in descending order within each group. The result has only simple first poles and growth at infinity at most $X^{j-s}$. The first two parts of the list cover exactly this space at the required precision.

Finally sort the kept directions by decreasing precision, breaking ties by taking the initial simple span first and lower orders before higher ones. Every prefix through $d$ rows is independent modulo $\pi$. Before adding any higher poles use a monomial basis after clearing the simple factors. Every later degree adds a leading term and every additional pole adds one independent numerator by the same evaluation at its last root, also modulo $\pi$ where these roots coincide within a group. With the common denominator at that stage the numerator degrees run through at most the number of rows minus one. Evaluation on the $d$ distinct old residues preserves independence. If the initial span by itself reaches $d$, take the first $d$ monomials. Thus the first $d$ rows are an invertible system and later constraints follow by integral combinations with no greater precision. The kernel length is $dD-B$, as claimed.

The separate [row-space test](fiftyfour/branchmemory.py) computes actual annihilators of all joint evaluations, deletes the fixed coordinates of the difference and measures the joint kernel. It covers 178 experiments with 1,350 literal tests. It includes alternatives that differ only at the last available digit. This finite test does not replace the flag argument.

## Addressing a sequence

[Address census](fiftyfour/branchaddresses.py) · [Prices and separating words](../artifacts/campaign54/branchaddresses.json)

Suppose now that every tail is possible in each of $h$ allowed residues and $s$ distinct residues will be used. The support of the menu is public. Given the old list, or its sufficient continuation class, the following are exact alphabet sizes for the **addresses**, separate from the initial state.
$$
\begin{aligned}
 P_{\rm joint}&=(h)_s\,q^{\sum_{j=0}^{s-1}(\min(N,(n+j)r)-r-1)},\\
 P_{\rm separate}&=(h)_s\,q^{s(\min(N,(n+s-1)r)-r-1)} .
\end{aligned}
$$
A joint sender knows the ordered tuple, can use side information shared with the receiver and must let the receiver answer every prefix. Count the resulting image classes by interchanging the roles of the old list and the inserted coordinates. The differences must vanish at all $n$ old points and have length $\sum_{j=0}^{s-1}(N-(n+j)r)_+$ by the same Newton argument. The final image determines all prefixes. This proves the first formula.

For the second, each sender knows only its own new position and the publicly used residues. It cannot return to refine an earlier position. For any one coordinate hold **all** other positions fixed. The difference at this lone coordinate has to vanish through $\min(N,(n+s-1)r)$ by interpolation against $n+s-1$ fixed labels. Any earlier truncation fails on a common continuation. Different choices of the leading residue can already be distinguished at the current stage by the two anchors. Conversely disclosing those digits suffices by changing the positions one at a time. This proves the product bound including the decreasing choice of unused residues.

At $q=5,N=4,r=1$ start with $(0,\pi,2\pi)$ and two remaining residues. Ten first-address classes answer the immediate question, but 50 are needed to continue. Positions $3\pi$ and $3\pi+\pi^3$ agree now and split upon inserting $4\pi$. The two-address bill is **250 jointly and 1,250 separately**. All 1,250 ordered pairs were compared directly. This difference is about the sender's access to previous positions. It does not impose an extra cost on a joint encoder.

The [next comparison](campaign54_branchtransmission.md) realizes the hidden joint condition on a regular RDIC boundary with its actual vertical matrices.
