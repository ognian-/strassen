# LXI · A Catalan algebra transverse to a Hodge locus

[Two intersecting planes](campaign61_invariant_planes.md) · [Earlier closure derivative](campaign26_knots.md#5-the-integral-closure-derivative-at-every-size) · [Replay](sixtyone/invariant_planes.py) · [Evidence](../artifacts/campaign61/invariant_planes.json)

Keep the Fermat equation of dimension $2p$, $d\ge6$, and the primitive weighted class $\gamma_\lambda$ of $P_a,P_b$ in the preceding chapter. Work in a small simply connected neighborhood of $F$ among smooth equations, with flat Betti marking. The **period scheme** means here the complex analytic germ cut out by pairing the continued class with $F^{p+1}$ of the moving Hodge filtration. The reduced germ forgets nilpotents. No assertion about a preferred global scheme structure is needed.

For $\lambda\in\mathbb Q\setminus\{0,1\}$ the reduced germ is exactly the local incidence of the two planes continuing to meet in a hyperplane. This is also the germ for the two individual marks together. In contrast, the single weighted test has $\binom{p+1}{2}$ additional tangent directions. On an explicit transverse slice its local algebra is
\[
 \mathcal A_p=
 \mathbb C[t_{ij}:1\le i\le j\le p]\ \big/\,
              \big(\text{coefficients of }T(x)^2\big),\qquad
             T(x)=\sum_{i\le j}t_{ij}x_i x_j .                       \tag{5}
\]
It has length $C_{p+1}=\binom{2p+2}{p+1}/(p+2)$. This is a length in the specified slice at the Fermat point. It does not assert that a whole component has this multiplicity at a general point. Compare [Kloosterman, introduction](https://arxiv.org/pdf/2401.10775#page=1) on the different question at a very general point and on the earlier results about singularity. The following proof uses a moving numerator as well as a moving equation.

## The smooth pair locus

Write $W$ for the degree-$d$ perturbation space. The pair of planes sharing a hyperplane has a smooth local parameter space of dimension $p(p+2)+2(p+1)$. Choose the common vector $p$-space inside $\mathbb C^{2p+2}$, then the two distinct extra lines in the quotient. Containment in a hypersurface imposes
\[
                2\binom{d+p}{p}-\binom{d+p-1}{p-1}
\]
independent linear conditions for fixed planes. Indeed any two restrictions agreeing on their common hyperplane extend by taking their sum minus the common restriction in adapted coordinates. Thus the incidence is smooth. Its projection to $W$ is immersive at our marked planes. A variation of just one of these planes inside the fixed Fermat hypersurface would give a linear relation with linear coefficients among the $p+1$ powers of exponent $d-1$ on that plane, by the normal derivative of $F$. All the resulting monomials are distinct, so the variation vanishes. Restrict to a neighborhood where the projection is an embedding, with smooth image $S$.

Its codimension $c$ agrees with the joint individual tangent rank in the [preceding calculation](campaign61_invariant_planes.md#same-tangent-rank-different-complete-intersection-cost). To see the count, the unrestricted conditions have series $(1-t)^{-p}(1+2t+2t^2+\cdots)$ at degree $d$. Truncating each of the $p$ first variables to exponent $d-2$ loses $p^2+2p$ monomials. Cutting the last series off at $d-2$ loses another $2p+2$. This gives exactly the parameter dimension just subtracted. The planes in the incidence carry the individual classes by flat continuation, so both individual period systems vanish there. They have $c$ independent differentials. By the implicit function theorem they cut out this smooth germ, including scheme structure.

For a nonzero weight the single tangent codimension is $c-m$ with $m=\binom{p+1}{2}$ by the final coefficient change and $d-2\ge2$. The extra tangent directions modulo $T_FS$ are
\[
                   JT(x),\qquad T\in\mathbb C[x_1,\ldots,x_p]_2 .
\]
Indeed the last-pair form $J$ from the preceding inverse calculation gives the missing one-dimensional kernel at degree $d-2$, and the first variables freely realize the degree-two part of the remaining evaluated quotient.

At equal weights choose $J=G$. Each such tangent integrates by varying the equation to $F+tGT$ and the quadric to $Q+tT$ in the fixed linear space $V(L_1,\ldots,L_p)$. The entire weighted locus at $\lambda=1$ is smooth locally. Vary all the factors in the complete intersection presentation $F=\sum f_i g_i$. These variations carry the quadric cycle by flatness of nearby complete intersections and span the degree-$d$ part of $(f_i,g_i)$ on differentiation. This ideal equals the colon ideal in the preceding chapter. Indeed the binary pairs $(L_i,g_i)$ and $(Q,G)$ are relatively prime within each pair, giving exactly the calculated tensor product Hilbert series and containment by the adjugate argument. The resulting family is submersive onto the smooth zero germ of any $c-m$ independent period equations. The remaining period equations vanish there. The same proof with one plane gives the $\lambda=0$ assertion. Taking $T$ nondegenerate in the shared variables gives a smooth quadric for $t\ne0$. Already the first derivative for the individual plane marks need not vanish, because $G(a,1)$ and $G(b,1)$ are both nonzero.

## A quadratic obstruction independent of acceleration

For a degree-$p(d-2)-4$ polynomial $R$ only in $x_1,\ldots,x_p$, use the pole-$p$ test with numerator $Q R$, of the required degree $p d-2p-2$. Its first differential is zero against **every** direction, since $Q$ vanishes on both planes. Along
\[
                         F+tJT+t^2 U+\cdots
\]
the quadratic coefficient is therefore independent of $U$. It is the pairing of the pole-$(p+2)$ residue of
\[
                     \binom{p+1}{2}\,R T^2\, QJ^2
\]
with $\gamma_\lambda$. Only the coefficient of $\prod_i x_i^{d-2}$ in $RT^2$ contributes. This follows by the diagonal character or directly by one pole reduction. The last pair has degree $2d-2$, so the reduction to middle type must occur there, and every remaining first pair needs total degree $d-2$.

For a binary homogeneous $B$ of degree $2d-2$, the reduced last-pair reading on $P_r$, with common factors omitted, is
\[
                  \frac{r}{d(p+1)}
             \big((d-1)B(r,1)-r\,\partial_z B(r,1)\big).
\]
Indeed for $z^j w^{2d-2-j}$ with $j\le d-2$ reduce in $w$, obtaining $(d-1-j)r^{j+1}/(d(p+1))$. At $j=d-1$ the result is zero. At $j\ge d$ reduce in $z$ and use $r^d=-1$ to get the same expression. Apply this to $B=QJ^2$ and add the two weighted readings. The result is
\[
                 -\frac{d}{(p+1)(a-b)}\left(1-\lambda^{-1}\right).
\]
The remaining scalar factor is
$\binom{p+1}2(2\pi\mathrm i)^p\prod_i c_i^{d-1}/(p!\,d^{p+1})$
in [the plane period convention](https://arxiv.org/pdf/1812.03964#page=20). In particular all these scalar readings have a common **nonzero** multiplier at unequal weights. Since $d-2\ge4$, every monomial of $T^2$ has a complementary $R$ reaching the stated first-pair coefficient. The tests read the entire ordinary polynomial square. Over $\mathbb C$ these readings vanish jointly only at $T=0$.

## From the square to the actual analytic germ

Choose a complement $N$ in $W$ to the kernel of the $c-m$ independent first derivatives. Their equations cut out a smooth germ $Y$ containing $S$. On the transverse affine slice $F+N+J\,\mathbb C[x]_2$, solving them by the implicit function theorem gives $F+n(t)+JT$ with $n(0)=n'(0)=0$. More generally on $Y$ use local coordinates $(s,t)$ extending those on $S$, with $S$ given by $t=0$ and the indicated normal derivatives $JT$ at the origin. Such a choice follows by the inverse function theorem, using a local parametrization of $S$ in place of its tangent plane and solving in $N$.

For each $s$ choose linear equations for the two moving planes in their common $(p+1)$-space, with coefficients varying holomorphically and extended to the ambient space. Take the product $Q_s$ of those two equations, agreeing with $Q$ at zero. Use the numerators $Q_s R$ on $Y$. They still give valid period tests as holomorphic combinations of the fixed monomial tests. At each $(s,0)$ both their values and **all** first derivatives vanish. The derivative of the numerator has pole $p$, hence pairs to zero by Hodge type. For differentiation of the denominator, $Q_s$ belongs to the ideal of each plane, so the new pole-$(p+1)$ term vanishes by the complete intersection determinant and adjugate argument on that fiber. The planes nearby need no Fermat coordinate description.

The vector of these tests is therefore $B_s(t,t)+O(\|t\|^3)$ uniformly on a smaller neighborhood. At $s=0$ its quadratic part reads every coefficient of $T^2$ up to the nonzero scalar computed above. Its norm has a positive minimum on the complex unit sphere in $t$. By continuity there is a uniform positive quadratic lower bound for $B_s(t,t)$ at small $s$. The remainder cannot cancel it for sufficiently small nonzero $t$. This proves equality of the reduced germ with $S$. Vanishing of the first derivatives **along** $S$ is essential. Checking the quadratic term only at $F$ would give no such conclusion.

On the specified transverse slice let $I$ be the ideal of coefficients in (5) in convergent power series. Before solving in $N$, setting $n=0$ makes **every** period equation vanish modulo $I$. Indeed the first derivative annihilates $JT$, and all terms of order at least two in the residue expansion contain $T^2$ as a polynomial factor. Modulo $I$ the implicit solution therefore has $n(t)=0$, by the invertible Jacobian in $N$, or by multiplying by the inverse of the analytic difference matrix between $n$ and zero. Thus every remaining equation lies in $I$. The special tests have quadratic parts generating $I$, and every higher-order difference in $I$ belongs to $(t)I$ since the generators are homogeneous quadratics. Nakayama's lemma gives equality of the slice ideal with $I$. The finite-dimensional calculation below identifies the analytic quotient with the polynomial quotient (5).

For two shared variables the relations in $T=A x^2+Bxy+C y^2$ are
\[
                       A^2,\ AB,\ B^2+2AC,\ BC,\ C^2 .
\]
They leave basis $1,A,B,C,AC$. The three extra tangent coordinates in degree seven disappear on the reduced germ, yet leave transverse length five. The second derivative returns the same equal-weight criterion as the inverse complete intersection test, now without imposing a choice of algebraic construction on a continuing class.

## The Catalan basis from two colors

Put exterior generators $u_i,v_i$ in each position. The map
\[
           t_{ii}\mapsto u_i v_i,\qquad
           t_{ij}\mapsto u_i v_j+u_j v_i\quad(i<j)
\]
respects (5) since it sends $T$ to $(\sum x_i u_i)(\sum x_i v_i)$. Here juxtaposition on the right is exterior product. The coefficients have even exterior degree so commute.

Every monomial is a multigraph of loops and ordinary edges. The coefficient relations of $T^2$ in characteristic zero give $t_{ii}^2=t_{ii}t_{ij}=0$, $t_{ij}^2=-2t_{ii}t_{jj}$ and $t_{ij}t_{ik}=-t_{ii}t_{jk}$ for distinct $i,j,k$, using symmetric subscripts. Thus a repeated position can be made a loop, and any position used more than twice gives zero. What remains is a matching on the singly used positions. On four distinct indices $i<j<k<l$ the relation
\[
                    t_{ik}t_{jl}=-t_{ij}t_{kl}-t_{il}t_{jk}
\]
removes a crossing. This terminates by drawing arcs in the upper half-plane and smoothing an actual crossing locally. The two remaining diagrams can be redrawn as semicircles without increasing the number of crossings, since a pair with alternating ends must cross in every such drawing. We get a spanning list consisting of empty positions, loops, and noncrossing matchings of the remaining positions.

Their exterior images are independent. Distinguish the three occupancy numbers at each position first. With occupancy fixed, the leading term for the order preferring $u$ on earlier single positions selects $u$ at the smaller endpoint of every arc and $v$ at the larger. It has coefficient $\pm1$. This word recovers its noncrossing matching by stack pairing, so the leading terms are distinct. This proves faithfulness of the map and gives an integral basis for the **image lattice** generated by these exterior expressions. Straightening uses integer coefficients after removing the common factors of two in the relations. We do not reduce the raw period equations in characteristic two.

To count degree $j$, the single positions form a balanced parenthesis word. Allow a simultaneous opening and closing for each loop. Equivalently choose two $j$-subsets (opening positions and closing positions) with the first count never behind the second on any prefix. By reflection at the first violating step their number is
\[
             \binom pj^2-\binom p{j-1}\binom p{j+1}.
\]
Their sum is $\binom{2p}p-\binom{2p}{p-2}=C_{p+1}$. In particular the top degree $p$ has dimension one. In degree seven on the fourfold the five resulting basis elements are the two loop choices, the one arc, the empty diagram and the two loops together.

## The pairing is a direct sum of closure measurements

Take the integer lattice just specified and pair by the coefficient of $\prod_i u_i v_i$ in the product. A nonzero pairing requires complementary occupancies. Permute the opposite columns by swapping empty and full positions. For a fixed set of $2q$ single positions, and each assignment of full or empty elsewhere, one block remains. Its entries, up to independent row and column signs, are
\[
                       G_q(2)_{AB}=2^{\#\text{loops}(A,B)}
\]
for the overlaid noncrossing matchings, including $G_0=(1)$. Indeed reorder each product once by positions. Each arc now carries the alternating two-color tensor, with an overall sign fixed by the matching. Its endpoints have opposite parity in the ordered list of single positions. Orient every arc from odd to even, absorbing fixed signs. For a surviving term the first matching uses opposite colors at adjacent endpoints of every overlaid edge, and the second uses the complementary colors pointwise. There are two assignments on each loop. Flipping one loop changes the signs of both sets of alternating arc tensors and the local exterior products an even total number of times. In the assignment with $u$ at all odd positions in the first product the sign is independent of the matchings after the reorderings. This proves the claimed integer block equivalence with multiplicities $\binom p{2q}2^{p-2q}$.

At $p=5$ (for instance the degree-seven tenfold) the blocks are 32 copies of $(1)$, 80 copies of $(2)$ and 10 copies of the matrix with diagonal 4 and off-diagonal 2. Thus the Smith factors are
\[
                        1^{[32]},\quad 2^{[90]},\quad 6^{[10]} .
\]
This pairing has ranks 32 and 122 modulo two and three. The [earlier 132-state centered derivative](campaign26_knots.md#5-the-integral-closure-derivative-at-every-size) has one discarded direction and factors $2^{[121]},4^{[10]}$. Equal Catalan counts hide different integral costs. The number six here is directly a loop-two measurement cost on the four single positions. For example, on one such block the difference of the two states has nonzero reading modulo three whereas their sum disappears. The integral state is still present in the exterior coordinates.

This transfer goes both ways. The Hodge obstruction supplies the quadratic relation making crossings resolvable, with repeated labels converted to loops. Conversely the planar evaluation at two predicts which arithmetic directions disappear in the trace pairing. The [replay](sixtyone/invariant_planes.py) tests the blocks by multiplying exterior polynomials, as well as by closing arcs. These integral prices concern the chosen trace lattice of (5). They are neither integral Betti indices of cycles nor the denominators of the Taylor coefficients in the original comparison frame.

One further open test is to replace the two intersecting planes by three with a common hyperplane and ask whether tests with a moving common numerator still detect the reduced germ.

## Returning the transverse calculation to an actual motion

A path along the pair locus allows an exact test of the transverse algebra at nearby points. For $p\ge2$ add a longitudinal parameter $s$ and take
\[
           F+sQK(x)+n+JT,\qquad n\in N,\qquad K=x_1^{d-4}x_2^2 .
\]
This stays on the marked pair locus at $n=T=0$ because both planes are literally unchanged. More generally the calculation works for any degree-$(d-2)$ monomial in the first $p$ variables whose exponents are all at most $d-4$. In this larger slice the exact analytic local algebra of the single weighted period condition, after solving the same independent equations for $n$, is
\[
 \boxed{\quad \mathbb C\{s,t_{ij}\}\ \big/\,
       \big(s\,t_{ij}\ \text{for all }i,j,\ \text{coefficients of }T(x)^2\big).\quad} \tag{6}
\]
Again $\lambda\ne0,1$. Thus an actual pair-preserving deformation removes all the extra directions from the first differential at every sufficiently small nonzero $s$. All the positive degrees of the Catalan algebra survive in the scheme at the special point and are annihilated there by the longitudinal parameter in (6).

To prove the assertion, reduce the period equations at $n=0$ modulo the proposed ideal. The pure $s$ terms vanish along the geometric motion. The pure $t$ terms vanish as in (5). Every mixed term is divisible by one of the $s\,t_{ij}$. Thus the implicit solution and all remaining tests vanish modulo this ideal. It suffices again to recover the quadratic generators. There is no linear part of the implicit solution since $QK$ and $JT$ are tangent. As before use only tests whose first derivatives vanish in the entire $W$, so the second derivative of the implicit solution drops out.

The $QR$ tests already read every coefficient of $T^2$ with zero mixed term. In their mixed term the binary factor is $Q^2J$, with degree $d+2$. Its degree is strictly between $d-2$ and $2d-2$, whereas a nonzero contribution would require one of these two degrees by summing exponents within that pair modulo $d$. Next take test numerators $JR'$ with $\deg R'=(p-1)(d-2)-2$ in the first variables. They have zero first derivative since $J$ is in the weighted annihilator. The mixed term now has the very same binary factor $QJ^2$ as the preceding obstruction. After subtracting any pure-$t$ terms, the readings recover the coefficients of $s K T$ in
\[
                  \mathbb C[x_1,\ldots,x_p]/(x_1^{d-1},\ldots,x_p^{d-1})
\]
with twice the previous nonzero constant, by varying the complementary monomial $R'$. Multiplication by this $K$ on quadratics is injective since all the products have exponents at most $d-2$. We recover every $s\,t_{ij}$ and (6) follows by Nakayama's lemma. For the degree-seven pair, $x_1^2x_2^3$ gives all three mixed readings while $x_1^5$ would give only one. The latter is a limit on the first mixed test, without a claim about all higher orders on that path.

The full period scheme has embedded structure at the marked Fermat point for $p\ge2$. Here is the local reasoning. Along the chosen path away from the origin, the derivative in the slice has rank $c$ by (6) and the $c-m$ eliminated equations. The full rank cannot exceed $c$ because the smooth incidence $S$ of that codimension is contained in the zero locus. Thus the scheme is smooth there. Its reduced germ at the origin is $S$, irreducible, but its tangent dimension there exceeds that of $S$. The nonzero nilradical is supported on a proper closed analytic subgerm of $S$, since it vanishes at those nearby points of full rank. An associated prime of that submodule in the analytic local ring lies strictly above the unique minimal prime and is also associated to the ring itself. This proves existence of an embedded prime without identifying its full support. The one-variable slice (6) by itself would not imply this conclusion without the reduced-germ and full-rank checks.

The next geometric question is the locus of motions where some extra directions remain. One mixed test now has a precise answer, the kernel of multiplication by $K$ in the truncated ring. Try to identify which higher tests remove this kernel and what the planar pairing can still detect there.
