# An unordered menu over degree five, a marked surface over degree sixty

[Results](campaign61_scroll.md) · [Class field proof](campaign61_scroll_descent.md) · [Surface coordinates](campaign61_scroll_surface.md) · [Contact decision trees](campaign61_scroll_contacts.md) · [Stabilizer tests](../artifacts/campaign61/scroll_descent.json)

Use the Galois notation $(s,k)$ of the [descent calculation](campaign61_scroll_descent.md). Put $T=\xi^3$, $G=\sqrt{-11}$, and write $\bar\tau$ for the physical action on $Y$ induced by $\tau$ on $X$. The [two determinants](campaign61_scroll_surface.md) give two families $\epsilon$. In each use all 33 pullback shifts and optionally both transposes. Each marked surface is distinguishable by its associated primitive class, giving 132 distinct members. A field defining an unordered collection is allowed to permute the members. A field defining prescribed members must fix each of them.

| Geometric demand | Smallest degree over $\mathbb Q$ |
|---|---:|
| Unordered set of all 132 |5|
| One specified family, all 66 including transpose |10|
| One family and specified transpose, its 33 shifts unordered |20|
| Both families together at the displayed transpose, 66 unordered |20|
| A specified member |60|
| A specified member from each family |120|

The statements apply to the smooth cubic scrolls and to the corresponding total closures upstairs. All are defined over $L=E(b_0)$ of degree 120. To prove minimality, a defining field must fix the corresponding class or set of classes. For an unordered set a field of stability suffices for descent of the unordered data, for example by taking the finite reduced collection of points on the Hilbert or Chow scheme. We do not infer a marking of an individual surface over the smaller field.

## The two marked stabilizers

The physical eleventh power $\bar\tau^{11}$ multiplies the first five coordinates by $\xi^{11}$ with $w$ unchanged, as the first column of $33W^{-1}$ verifies. Thus its pullback changes $\theta$ to $\xi^{11}\theta$. The Galois generator $(1,1)$ negates $C$ and $D$ and changes $\theta$ to $\xi^{-11}\theta$ by the explicit root formulas. It acts on the primitive class by $-\xi^{-11}=\eta$. This realizes the relative order-six action geometrically.

For the unshifted marked classes, testing all 120 automorphisms gives stabilizers
\[
  H_+=\{1,(23,3)\},\qquad H_-=\{1,(23,0)\}.
\]
The two nontrivial lifts fix the actual surfaces. Indeed $\sigma_{23}$ fixes $T$ and inverts $\eta$. On $M$ it exchanges the columns $a,A$ and $b,B$, fixing the first column. It fixes $c$ and interchanges $r,s$. For each of the indicated lifts $h$ the [root identities](sixtyone/scroll_descent.py) are
\[
 h(\theta)=\theta,\qquad h(C)=D,\qquad h(D)=C .
\]
To check without adjoining a root put $C=c_0 b_0^3,\ \theta=t_0/b_0^2$ using the [explicit coefficients](campaign61_scroll_period.md). If $h(b_0)=\lambda b_0$, the checks are $\sigma_{23}(t_0)=t_0\lambda^2$ and $\sigma_{23}(c_0)\lambda^3 c_0 b_0^6=CD$. Also $CD$ is fixed. In the first two rows of the defining matrix, swapping both the rows and their first two columns now restores every minor equation. Thus the ideal and its total graph closure descend to the index-sixty fixed field.

A pullback shift $j$ changes the nontrivial lift from $(23,k_0)$ to $(23,k_0+2j)$, indices mod six. This follows either by conjugating the shift or from $\xi^{22j}=\eta^{4j}$. Hence members of one family share a degree-sixty field precisely on a fixed residue mod three, including either transpose. Occurrence of both families forces both parities of $k$, so even a pair needs degree 120. Eleven available shifts in one degree-sixty field span only ten rational dimensions, since a fixed row of the calendar has a single relation. This is a field obstruction to a universal one-family list at that marking.

## Why forgetting the family halves the unordered price

For a fixed family the lifts above 1 and 23 preserve its menu with both transposes. For the union there is an additional symmetry that changes the family. Put $\lambda=-T^{-3}$, $P$ the permutation exchanging the two pairs of columns, and
\[
  D_0=\operatorname{diag}(T^{3U_i^2}),\qquad U=(1,3,9,5,4).
\]
The [exact matrix test](sixtyone/scroll_descent.py) gives
\[
 \sigma_{10} M=\lambda D_0 M P,\qquad
 D_0=\bar\tau^{21}\big|_{y_0,\ldots,y_4}.
\]
It also gives $\sigma_{10}(c)=\lambda^3 c$ and $\sigma_{10}(r)=\lambda^3 s$, with the reversed relation for $s$. Since $G$ changes sign, letting a prime denote the other family, we get
\[
 \sigma_{10}(CD)=C'D',\qquad
 \sigma_{10}(C^2)=(D')^2,\qquad
 \sigma_{10}(\theta^3)=\lambda^3(\theta')^3 .
\]
Thus a lift of 10 exchanges the roots with the pair $D',C'$ up to simultaneous sign. Swapping the first two rows and columns restores the two-row template apart from a common scalar on the first two columns, harmless for their minors. After removing the global scalar $\lambda$, the remaining cube phase of the hyperplane is a power of $\bar\tau^{11}$. Hence each such lift permutes the surfaces, with shifts and possibly transposition. Composition supplies the lifts above $32=23\cdot10\bmod33$ as well.

For completeness the [set tests](../artifacts/campaign61/scroll_descent.json) check all 120 possibilities on the class menus. Testing one representative per shift orbit suffices by semilinearity. The stabilizers for one family with both transposes have order 12, precisely the lifts above 1 and 23. Their fixed field is $\mathbb Q(T)$. For the full set the stabilizer has order 24, all lifts above $1,10,23,32$, fixing $\mathbb Q(T+T^{-1})$. For one transpose in a single family six lifts remain, the even $k$ above 1 and those of the corresponding parity above 23. For both original transposes together the surviving six are the even lifts above 1 and odd lifts above 32. The geometric actions just verified permute the larger menus and have the same permutations on their distinct classes, so these smaller stabilizers suffice geometrically too.

## A return to the sign experiment

The deck cube $(1,3)$ is the simultaneous transpose at unchanged hyperplane. This preserves the complete unsigned observations in the [intersection experiment](campaign61_scroll_contacts.md). The degree-ten set of one family therefore does not select a polarization. Choosing which of the two transpose lists to use doubles that degree, even before selecting a shift. Conversely the [paired support construction](campaign61_traces_paired.md) tests the hidden **relative** transpose of two families. Their mixed entry at shift one is $+1$ before a single transpose and $-1$ after it, while their two internal arrays stay unchanged. There the added sign can be used before fixing the list of literal surfaces. No equality between field degree, number of contacts and section degree is being assumed.

These comparisons separate three effects. A short class may require a larger field than some longer class. A collection as a set may be defined over a much smaller field than any of its members. Finally passing from the given surfaces to arbitrary signed sums removes the need to identify an individual surface over the smaller field. The [trace-one construction](campaign61_scroll_descent.md) makes that last step explicit.

## The degree-51 equation lives over a smaller field

The [independent single-lift test](campaign61_single.md) proves the unique minimum equation for one full physical lift is its cleared hyperplane. This makes its field measurable independently of the parameter field of the class. In old coordinates let $l$ be the first row of $M^{-1}$. Normalize the coefficient of $w$ to one. The other coefficients for shift $j$ are
\[
  -\theta\,l_m\,\xi^{7j(33W^{-1})_{m0}},\qquad 0\le m<5.
\]
Clearing the identical Laurent poles on the Fermat side does not change this coefficient field. The monomials remain distinct, already in the normal form with $x_5$ exponent below 33. Writing $\theta=t_0/b_0^2$, the action on the coefficients after removing the shared $b_0^{-2}$ uses $\sigma_s$ on $E$ and the scalar $(\eta^k\alpha^{e(s)})^{-2}$. The [literal calculation](sixtyone/scroll_hyperplane.py) finds [66 distinct hyperplanes](../artifacts/campaign61/scroll_hyperplane.json), each fixed precisely by
\[
 (1,0),\quad (1,3),\quad (23,2j),\quad (23,2j+3)
\]
with indices modulo six. Thus the unique degree-51 equation has absolute field degree **30** and the specified surface has degree **60** as a field requirement. There is a quadratic step from equation to sign. Two equations from different families already share the same degree-30 field if their shift labels agree mod three. Otherwise the pair requires degree 60. In either case the two individually specified surfaces require degree 120. Equality of equation fields therefore fails to guarantee compatibility of the markings.
