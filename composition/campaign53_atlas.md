# Campaign LIII · Which coordinates and motions survive?

[Report](campaign53.md) · [Atlas questions and two local charts](campaign53_jones.md) · [Variables and degree conventions](jones_degree.md) · [Equations](residuals.py) · [Pilot figure](campaign53_atlas.html)

Keep $k$ fixed in the fourteen readings. For the two zeros and near-solutions $k=0$. All comparisons use supplied settings, variations of their inputs, or polynomial identities. No witness search. Factors and factorization are excluded.

## A sharper count of auxiliary coordinates

Three different requirements matter. A membership test returns a bit about existence and need not identify any setting. An invertible parametrization of the zero set must distinguish settings but has no obligation away from zero. A triangular graph with fourteen prescribed readouts is stronger still. Here every input has a unique consistent extension. Projection recovers it even at a failed reading. We use integer polynomials and require nonnegative auxiliary values on nonnegative inputs. Degrees count each named coordinate once per power, treating $k$ as a parameter. [The earlier universal bounds](jones_degree.md#which-relation-is-preserved) answer the first question. The dimension-eleven rank obstruction applies only to a smooth inverse on a local real success chart. Neither gives the cost of the third task.

| Maximum degree $D$ | Lower bound on extra coordinates | Constructed | Minimum with monomial coordinates only |
| ---: | ---: | ---: | ---: |
| 2 | **9** | **15** | 21 |
| 3 | **4** | **6** | 9 |
| 4 | **3** | **4** | 5 |
| 5 | **3** | **3** | 4 |
| 6 | 2 | 2 | 3 |
| 7 | 2 | 2 | 2 |
| 8 | 1 | 1 | 1 |
| 9–11 | 1 | 1 | 1 |
| 12 | 0 | 0 | 0 |

An allowance of $h$ adds $h$ defining equations to the fourteen and $h$ coordinates to the 25. The degree of the scalar sum of squares is twice the actual maximum. Its highest real homogeneous squares cannot cancel. Its zero set over the reals gives both consistency and success. Its differential vanishes there, erasing the rank information. Use the individual equations to measure rank. The [seven prior constructions, one-coordinate obstruction and six-direction common-line obstruction](jones_degree.md) were rechecked. The rows for intermediate caps reuse lower-degree constructions.

**Fifteen at degree two.** Keep $A=a^2$. Replace the three auxiliaries $\ell^2,ap,p^2$ of the earlier construction by two, $L=a\ell$ and $P=(a-p)^2$. Both are nonnegative on the orthant. The entire change is
$$
\begin{aligned}
 Q_9 &= L^2-\ell^2+1-m^2,\\
 Q_{13} &= q+y(a-p-1)+s(A-P+2a-2p-2)-x,\\
 Q_{14} &= z+\ell(A-P)-Lp+t(A-P-1)-pm .
\end{aligned}
$$
The two consumers of $A-P=2ap-p^2$ need different coefficients of $ap$. The correction in 14 comes from the same product $L$ that squares in 9. This gives **40 coordinates, 29 equations and a scalar quartic** on the fixed slice. The [symbolic checks](fiftythree/atlas.py) re-expand all fourteen readouts and the scalar degree. No encoding of an integer tuple is involved.

**Six at degree three.** Use four coordinates $A=a^2,E=e^2,U=u^2,R=ry^2$ for the [earlier cubic readouts](jones_degree.py) other than 11. In the following formulas expand $T=n+4dy$ each time. Use two further coordinates
$$
                     V=UT,\qquad W=UV+(a+1)T .
$$
Each definition has degree at most three with nonnegative coefficients. For reading 11 put
$$
 Q_{11}=W^2+2(1-a)VW+(A-2U)V^2-2T(V+W)+1-x^2-2xcu-c^2U .
$$
Indeed $(a+u^4-au^2)T=W-aV-T$. Squaring and subtracting $T^2$ seems to require a fourth-degree term $2aVT$. The coordinate equations give $aVT=VW-UV^2-VT$, keeping that term within the cap. The [expanded check](fiftythree/atlas.py) gives **31 coordinates, 20 equations and a scalar of degree six**. Only this readout changes. The signed difference itself never has to be kept as a nonnegative coordinate.

**Four at degree four.** Put $E=e^2(a+1)+a^2$, $R=ry^2$, $T=n+4dy$, $H=a+u^4-au^2+E$. The only possibly negative contribution is controlled by
$$
 4H=4a+(2u^2-a)^2+3a^2+4e^2(a+1).
$$
Write $C=E-a^2$ as a substitution, with no new coordinate. Replace the three high readings by
$$
 Q_5=C(C+2e(a+1))+1-o^2,\quad
 Q_7=16R^2(a^2-1)+1-u^2,\quad
 Q_{11}=((H-E)^2-1)T^2+1-(x+cu)^2 .
$$
The offset that keeps $H$ nonnegative is already needed to encode $Q_5$. All other readings have degree at most four. The gain is one equation and one variable at the same cap.

### Why degree five needs exactly three extra coordinates

This obstruction uses only readings 5, 7 and 11. Even two arbitrary **polynomials** in the inputs, permitted to take either sign and have any degree, cannot make all three readouts have degree at most five. One may pad a shorter list by zeros. The [construction at degree five](jones_degree.py) reaches three with nonnegative coordinates and the original degree cap. In particular at degree four only three versus four remains undecided.

Keep $a,e,r,d,u,y$ and set all other inputs to zero. The three readings on this slice are
$$
\begin{aligned}
Q_5&= e^3(e+2)(a+1)^2+1,\\
Q_7&=16r^2y^4(a^2-1)+1-u^2,\\
Q_{11}&=16d^2y^2\big((a+u^4-au^2)^2-1\big)+1.
\end{aligned}
$$
Call the two proposed polynomials $F,G$ after substituting all their definitions. Work over the rationals. A readout identity on the whole nonnegative integer grid is a polynomial identity by the univariate root bound applied successively in each variable.

**Finite projection.** Use six base quantities
$$
 \alpha=e-a,\qquad r,\qquad \gamma=d-y,\qquad \eta=u-y,\qquad F,\qquad G .
$$
Let $B$ be the ring generated by these six quantities. In $a,y$ over $B$ the left sides of the claimed readout identities for 5 and 11 have top terms $a^6,16y^{12}$ respectively. The right sides have degree at most five. Thus replacing $a^6$ or $y^{12}$ by the other terms lowers total degree in $a,y$. The original polynomial ring is a finite $B$-module spanned by the 72 products $a^i y^j$ with $i<6,j<12$. No independence of those 72 products is necessary. Its fraction field is algebraic over that of $B$. Therefore the six base quantities are algebraically independent, since the original field has transcendence degree six.

**Growth along the base.** Set the six base quantities to $t$ times six fixed algebraically independent complex numbers, for positive integer $t$. This embeds the base field in $\mathbb C$ for each $t$. Extend it in every possible way to the finite input field extension by taking complex roots. Uniformly for these choices all six original inputs have size $O(t)$. Indeed if $M=\max(t,|a|,|y|)$ had unbounded ratio to $t$, pass to a subsequence and divide the two identities by $M^6$ and $M^{12}$ respectively. The shifted inputs $e,d,u$ divided by $M$ have the same limits as $a,y,y$ respectively. Both $a/M$ and $y/M$ would tend to zero despite at least one having modulus one.

All three readings are now $O(t^5)$ by the proposed readouts. Fix a positive constant $\epsilon$ less than half the smaller of $|\gamma|/t$ and $|\eta|/t$.

* If $|y|\ge\epsilon t$, then $|r|$ and $|y|$ are both of order $t$. Reading 7 gives $a^2-1=O(t^{-1})$.
* Otherwise $|d|$ and $|u|$ are both of order $t$. In 11 the $u^4$ term dominates $a-au^2$ in modulus. The parenthesis after $16d^2y^2$ has modulus of order $t^8$. Thus $y=O(t^{-5/2})$.

Consequently the nonzero polynomial
$$
                         P=y^5(a^2-1)^6
$$
tends to zero in **every** extension. In the first case its magnitude is $O(t^{5-6})$, in the second $O(t^{-25/2+12})$.

**Contradiction.** Multiplication by $P$ sends the finite $B$-module into itself. Writing its action on the spanning list and taking the characteristic polynomial of that matrix gives a monic equation over $B$ annihilating $P$. The monic minimal polynomial over the fraction field also has coefficients in $B$ by Gauss's lemma, since $B$ is a polynomial ring. Its constant coefficient is nonzero. Up to sign this coefficient evaluates to the product of the conjugates of $P$. Every conjugate occurs above, since an embedding of the subfield generated by $P$ extends to the full input field. The product tends to zero. Yet a nonzero polynomial in the six base quantities evaluated on this ray is a nonzero polynomial in $t$, with leading coefficient nonzero by algebraic independence. This is impossible.

The [degree panel](../artifacts/campaign53/degree.json) checks the slice, leading powers and both growth inequalities. The field argument makes the conclusion independent of sharing, cancellation or common leading terms in $F,G$. The bound requires the prescribed polynomial observations on every input.

### Testing whether one of three quartic coordinates can be removed

On the same six-input slice, even two arbitrary signed polynomials $F,G$ cannot give readouts $(Q_5,Q_7,Q_{11})$ within either of the following **componentwise** degree budgets
$$
                              (5,4,9),\qquad (5,5,7).
$$
The extra degree in reading 11 compared with the elementary growth bound below requires a second argument. These tests are valid in any affine basis of the inputs and coordinates.

For example, consider three coordinates with the third defined quartically and used only in reading 11. Eliminate it by substituting its definition. A cube or fourth power of the third coordinate, or its square multiplied by a quadratic, must occur in every such quartic readout. Otherwise 11 has degree at most nine after substitution. In particular one cannot reserve the last quartic coordinate for $(a+u^4-au^2)T$ even if a signed value is permitted. The test also applies to removing a coordinate used by several readings. If its definition has degree at most two in the others, each readout term of original degree $d$ using it $i$ times costs at most $d+i$ after substitution. The second triple rules out using it at most once in 5 and 7 and at most three times in 11. These are restrictions on any three-coordinate solution. They do not prove four necessary.

**First scale.** Use the [finite projection](#why-degree-five-needs-exactly-three-extra-coordinates) above, again over the rationals. The argument still applies since the budgets for 5 and 11 are below six and twelve. In this proof $k'=1,2$ indexes the two cases, with
$$
 m=6-k',\qquad N=11-4/k',\qquad
 \deg Q_7\le m,\quad \deg Q_{11}\le N.
$$
Write the six base values as $t\mathbf b=t(\alpha,r_0,\gamma,\eta,f,g)$ in the order $e-a,r,d-y,u-y,F,G$, with entries of $\mathbf b$ algebraically independent. In particular $d=y+t\gamma$ and $u=y+t\eta$.

Consider $P=y^{k'}(a^2-1)$. For $|y|\ge\epsilon t$ the bound on 7 gives $P=O(1)$. In the complementary case the bound on 11 gives $y=O(t^{-2/k'+1/2})$. Lowering $N$ by one would already give $P=O(1)$ in every branch, impossible since the coefficients of its monic minimal polynomial would then be constant.

We spell out the stronger conclusion for the stated $N$. The coefficients $c_i$ at index $i$ below the leading term of the monic minimal polynomial of $P$ are polynomials in the six base quantities. Some are nonconstant, since $P$ is a nonconstant polynomial in the original inputs. Let $\delta=\max_i\deg(c_i)/i>0$ over nonzero coefficients. Divide the roots by $t^\delta$ and take $t$ to infinity. The resulting monic polynomial has convergent coefficients with at least one nonzero limiting coefficient below the leading term. Thus along a subsequence some roots converge after rescaling to $p\ne0$, integral over $\mathbb Q[\mathbf b]$. Indeed the rescaled roots stay bounded by the monic root bound, and if all tended to zero every lower coefficient would vanish. Extend the chosen roots to input values as in the preceding proof.

These roots are in the small-$y$ case. They require $a/t\to-\alpha$. Otherwise along a subsequence $|e|$ is of order $t$ and 5 gives $a+1=O(t^{1/2})$. With the small-$y$ bound this would give $P=O(1)$. Hence $e=o(t)$ and in fact $e=O(t^{3/4})$ by 5. We have $0<\delta\le k'/2$. After another subsequence,
$$
 \theta=2\delta/k'\in(0,1],\qquad
 \sigma=-2/k'+\theta/2<0,\qquad
 t^{-\sigma}y\longrightarrow Y,\qquad \alpha^2Y^{k'}=p.
$$
Reading 11 divided by $t^{N-1+\theta}$ tends to $16\gamma^2\eta^8Y^2$. Express its proposed readout in the six base variables, $e$ and $y$ by linear substitutions. Only terms of degree $N$ without $y$ can contribute. Among those let $j$ be the smallest exponent of $e$ with a nonzero coefficient $R(\mathbf b)$, homogeneous of degree $N-j$. There must be such a term. Since $e/t\to0$, this first term dominates the others at that degree. If $j=0$ we have $\theta=1$. If $j>0$, pass to a subsequence to get $t^{-\nu}e\to E\ne0$ with
$$
             \theta=1-j(1-\nu),\qquad 1-1/j<\nu\le3/4.
$$
In particular $j\le3$. In both cases
$$
                 16\gamma^2\eta^8Y^2=R(\mathbf b) E^j,
$$
where $E^0=1$.

**Possible cancellations in 5.** Suppose $j>0$. Group terms of its proposed readout as $L_{qis}(\mathbf b)t^q e^i y^s$ with $q+i+s\le5$ and $L_{qis}$ homogeneous of degree $q$. The actual leading order is $2+4\nu$, with coefficient $\alpha^2E^4$. At any larger order $q+i\nu+s\sigma$ there is at most one triple. Indeed $q\ge3$ is necessary. For $s=0$ the candidate orders are $3,3+\nu,3+2\nu,4,4+\nu,5$. The only tie is at $\nu=1/2$ and has the required order itself. For $s>0$ only $4+\sigma$ can exceed the required order, since $\theta\le\nu$. In that event $k'=2$ and it lies strictly between $3$ and $3+\nu$. Thus every term of higher order vanishes and
$$
             \alpha^2E^4=\sum_{q+i\nu+s\sigma=2+4\nu}
                            L_{qis}(\mathbf b)E^iY^s .
$$
For each summand the degree budget implies
$$
              (4-i)(1-\nu)\ge1+s(1-\sigma),\qquad 4-i>j(1+s).
$$
The [exact enumeration](../artifacts/campaign53/degree.json) also tests all 56 triples for each of the six choices of $k',j$.

**Second scale.** Now vary only $\gamma,\eta$ in the leading identities, replacing them by $z\gamma,z\eta$ for positive integers $z\to\infty$. This still embeds the base field because $\mathbf b$ is algebraically independent. There is a choice of conjugate of $p$ bounded away from zero at each large $z$. Its monic minimal polynomial over $\mathbb Q(\mathbf b)$ has polynomial coefficients by integrality and a nonzero constant term. The latter is a nonzero polynomial in $z$ and equals up to sign the product of those conjugates. Extend each such embedding to $Y$ and, for $j>0$, $E$, which are algebraic by the displayed identities. Thus $|Y|$ stays bounded below by a positive constant.

If $j=0$, the left side in 11 grows at least as $z^{10}$ and the right side is $O(z^N)$, impossible. Otherwise put $b=1+(10-N)/j$. From 11,
$$
          |Y|\le C z^{-jb/2}|E|^{j/2},\qquad |E|\ge c z^b.
$$
Divide the identity for 5 by $E^4$. Each term on the right is bounded by
$$
 C z^{q-sjb/2}|E|^{i+sj/2-4}
 \ \le\ C' z^{q-(4-i)b}.
$$
The exponent is negative since $q\le5-i-s$, $10-N\ge1$ and $4-i>j(1+s)$. This contradicts the nonzero constant $\alpha^2$ on the left. The two budgets are therefore impossible, independently of the degrees of the stored polynomials.

### Why eight quadratics do not suffice

Here is a general obstruction. Use rational coefficients for the lower bound. Let $H_j(r)$ be the dimension over $\mathbb Q$ of the span of polynomials of total degree at most $r$ in $n$ inputs and the first $j$ coordinates, after substitution. Each coordinate obeys a monic triangular equation of degree at most $D$. With a new *independent* variable, the span has dimension $\sum_{i=0}^r H_{j-1}(i)$ by grouping its powers. The relation times the whole such span at $r-D$ lies in the kernel of substitution. Multiplication by the relation is injective before substitution, since the ring is a polynomial ring over a subring of the input polynomial ring. Hence
$$
 H_j(r)\le\sum_{i=r-D+1}^r H_{j-1}(i)
 \le D H_{j-1}(r),\qquad H_h(r)\le D^h {n+r\choose n}.
$$
Negative levels count as zero. The proof allows arbitrary cancellations, shifts and sharing.

Fix a total-degree monomial order. For each polynomial available in that span at price $b$ put its leading exponent divided by $b$ into a convex hull $P$, including the origin and all coordinate unit vectors. Then
$$
                          n!\operatorname{vol}(P)\le D^h .
$$
Indeed, in an integral dilate $rP$ a lattice exponent is a nonnegative real combination of the selected exponents of total price at most $r$. Round each coefficient down, then supply the bounded nonnegative integral remainder in input variables. The product has exactly that leading exponent at price at most $r+O(1)$. Distinct leading exponents give independent polynomials. Dividing by $r^n$ and taking the limit gives the claim, by Riemann sums for a polytope. This argument also works after fixing any subset of input variables to zero.

For $D=2$ keep the twelve inputs appearing in the following leading monomials of readings $5,6,7,9,11,12,13,14$, setting the rest to zero. Use graded lexicographic order with $n,p,t$ ahead of the remaining letters.
$$
 a^2e^4,\ a^2y^2,\ a^2r^2y^4,\ a^2\ell^2,\ d^2u^8y^2,\ bn^2,\ p^2s,\ p^2t.
$$
These readings have price two. The [exact simplices](../artifacts/campaign53/degree.json) give normalized volume $1995/8$, greater than $2^7$. Suppose eight coordinates suffice. Any linear combination of inputs, constant and installed coordinates has price one. Adding its leading exponent to the hull must keep the bound at most 256. Through degree twelve the only nonlinear possibilities left by this test are
$$
 ae,\quad a\ell,\quad ay,\quad ae^2,\quad ar y^2,\quad d u^4y .
$$
There can be no later jump beyond the tested degrees. The first coordinate exceeding degree six after substitution could have degree at most twelve by triangularity. Thus every installed polynomial has degree at most six. Echelon reduction modulo affine functions now leaves **at most six independent coordinates**, since each pivot must use a distinct permitted leading exponent. Delete dependent coordinates in order, substituting their affine expressions in earlier coordinates. This preserves the degree cap. Even seven were insufficient. Therefore $h\ge9$.

At $D=3$ retain just the first five leading monomials on their seven letters. Volume $5056/243>9$ excludes two. Under a three-coordinate budget no exponents at degrees four through nine survive, so no first degree jump beyond three is possible. The resulting readouts have degree at most nine after substitution, contradicting degree twelve. This proves $h\ge4$.

### Integer certificate of the volume tests

[The verifier](fiftythree/degree.py) uses the rescaled points $D e_i$ and the leading exponents of the readings. For each recorded nonsingular matrix $B$ of $n$ point rows, let $w=|\det B|$ and $t=w B^{-1}\mathbf 1$. The vertices lie in $v t\le w$. These simplices with the origin have disjoint interiors. To check ties, perturb the right side at vertex $i$ to $1+\epsilon^{i+1}$. Each listed basis of active inequalities has strictly positive slack on every other vertex, checked at the first nonzero coefficient. Equivalently scale each point radially by the reciprocal of its perturbed right side. The cones over the resulting simplicial facets have disjoint interiors. Radial scaling leaves their cones unchanged.

An additional exponent $v$ at price one sees, for each such facet, a pyramid of normalized volume $\max(0,Dv t-w)/D^n$. Visible pyramids outside the old hull have disjoint interiors, since rays from the added point enter the hull first on a unique facet away from ties. Within a tied facet the bases have disjoint interiors by the perturbation check. Thus summing $\max(w,Dv t)/D^n$ gives a certified lower bound, sufficient even without a completeness assumption on the facet list. To prune a prefix of a sorted monomial, give every remaining letter the smallest coefficient still possible in each individual normal. This only lowers the sum. The [records](../artifacts/campaign53/degree.json) cover 2,704,143 exponents with 114 simplices and 11,432 with 19 simplices, respectively.

### How much sharing is necessary across input slices?

[Coefficients and degree certificates](../artifacts/campaign53/degree.json) · [Exact calculation](fiftythree/degree.py)

An auxiliary can serve several readings, and changing its name or adding an affine expression can obscure this. Here is a measure invariant under invertible affine changes of the installed coordinates. On a given input slice, substitute every definition. For each nonlinear monomial record its row of coefficients across the $h$ coordinates. Let $V$ be the row span over the rationals. A linear combination of coordinates is affine on this slice exactly when its coefficient vector annihilates $V$.

The minimum possible $\dim V$ on a slice is at least the minimum number of auxiliaries needed there with signed rational polynomials. Indeed remove any coordinate dependent modulo affine expressions on its predecessors, in installation order, by substituting the affine expression in all later equations. Readout degrees do not increase and exactly $\dim V$ coordinates remain. For two slices $A,B$ the **intersection dimension** satisfies
$$
     \dim(V_A\cap V_B)=\dim V_A+\dim V_B-\dim(V_A+V_B)
                      \ \ge\ \dim V_A+\dim V_B-h .
$$
All fixed inputs below, including $k$, are zero. The two slices meet only at the origin.

* On $A$ keep $u,d$ free and set $y=u+d$.
* On $B$ keep $a,b,e,\ell,n,p,r,s,t,y$ free.

| Cap | Minimum on $A$ | Lower bound on $B$ | Minimum size if the row spaces are disjoint, lower bound | Current construction, dimensions on $A$, $B$, intersection |
|---:|---:|---:|---:|---|
| 2 | 4 | 7 | 11 | 5, 10, 2 |
| 3 | 3 | 3 | 6 | 3, 4, 1 |
| 4 | 2 | 2 | 4 | 2, 2, 0 |

In particular a quartic improvement to three, or a cubic improvement to five, must have a common nonlinear coefficient direction on these two slices. At nine quadratics at least two such directions are necessary. The current quartic attains the disjoint lower bound. On the cubic program the common direction is the coordinate $W$. On the quadratic program the two are $Y=y^2$ and $W=aT+UV$. On $A$ the latter carries the high part of 11. On $B$ it supplies $an$. These claims concern intersections of coefficient spaces. Individual shared gate counts depend on the chosen basis.

**Slice $A$.** Only 11 has degree above two. Its value is
$$
       1+16d^2(u+d)^2(u^8-1).
$$
Write $T=4d(u+d)$. At cap two store $U=u^2,T,V=UT,W=UV$ and use $W^2-T^2+1$. At cap three store $U,V,W=UV+T$, with $T$ inlined, and use $W(W-2T)+1$. At four store $u^4,T$. Each construction has nonnegative values.

For the converse the degree-twelve top term has multiplicities $8,2,2$ on the three distinct linear forms $u,d,u+d$. At cap four, a single installed polynomial has degree at most four. If its degree is three, only a fourth power can supply degree twelve. If four, eliminate the fourth power and the cubic times a linear form in descending degree. Only a cube remains at degree twelve. Both are impossible.

At cap three, take two coordinates $F,G$ with respective substituted degrees $f,g$. Ignore affine gates. We need $g\ge4$ and $f=2$ or 3. Check terms $G^iF^j$ times an input form of degree $l$ with $i+j+l\le3$. At any possible degree above twelve there is at most one triple, so the coefficient must vanish, successively from the top. The following table gives all possibilities for degree twelve after imposing the definition of $G$. Subscripts on polynomials denote top homogeneous parts.

| $f$ | $g$ | Possible leading term up to scale |
|---|---|---|
| 2 or 3 | 4 | $G_4^3$ |
| 2 | 5 | $F_2^5 L^2$ for a linear form $L$, since $G_5=F_2^2 L$ |
| 2 | 6 | $F_2^6$ |
| 3 | 5 or 7 | none |
| 3 | 6 or 9 | $F_3^4$ |

For $f=3$ a gate of degree eight cannot occur, since the only term above seven is $F^3$. The [triple list](../artifacts/campaign53/degree.json) includes all higher degrees. The multiplicities exclude every displayed power. For $F_2^5 L^2$, even the required fifth power of a quadratic is impossible since only $u$ has multiplicity at least five, and its multiplicity is less than ten.

At cap two with three coordinates the first has degree two. A second of degree at most two gives final readout degree at most eight. If the second has degree three the third must have degree six with top part the square of the second's top part. This gives a fourth power. If the second has degree four it starts with the square of the first top part. The third must have degree six or eight. Its top term is then proportional to the third or fourth power of the first top part. In either case the only way to reach twelve gives the sixth power of that quadratic. These possibilities also fail.

**Slice $B$.** Reading 11 now gives $(a^2-1)n^2+1$. At four the two coordinates $e^2(a+1)$ and $ry^2$ suffice. A single gate would have degree $f=2,3,4$. For degree two the eighth-degree part of 7 would be a fourth power, impossible. For degree three, 7 requires its cubic top part squared times a quadratic. For degree four, 7 requires the square of its top part. In both cases the sixth-degree part of 5 must also be divisible by the gate's top part, by eliminating higher powers from the readout in descending degree. The common monomial divisor of $a^2e^4$ and $a^2r^2y^4$ has degree at most two.

At three, $a^2,e^2,ry^2$ suffice. To exclude two gates, apply the preceding volume argument to 5, 6, 7, 9 and 11. On the smaller slice keeping only $a,e,\ell,n,r,y$ the normalized volume is $1526/243$. The [ten simplices](../artifacts/campaign53/degree.json) exclude all price-one leading exponents of degrees four through nine under the two-gate budget. Thus every substituted coordinate on this smaller slice has degree at most three. If both top forms have degree three and are independent, their four cubic products are independent as well. A relation would give a constant-coefficient polynomial equation for their nonconstant ratio. No degree-eight term can follow cancellation of degree nine, since all other terms have degree at most seven. If the leading forms are proportional, subtract one multiple, preserving readout degrees.

This leaves degrees three and two. Denote the two top forms by $G_3,F_2$. Reading 7 forces $G_3^2F_2$ proportional to $a^2r^2y^4$. Thus $G_3$ is proportional to $ary$, $ay^2$ or $ry^2$, and $F_2$ to the square of the remaining letter with its required multiplicity. For 5, degrees nine and eight first force the cubic of the higher coordinate and its square times the lower to disappear. At seven the only terms are $G_3^2 L$ and a multiple of $G_3 F_2^2$. They cannot cancel since $G_3$ does not divide $F_2^2$. At six only $G_3^2,F_2^3,G_3F_2L$ remain. None has the required fourth power of $e$.

At two, suppose six coordinates suffice. Use the same volume argument in **pure lexicographic order** starting $p,n,t$, after subtracting freely available input terms of degree at most two from each readout. The proof of the volume inequality only uses multiplicativity of leading terms. The eight exponents are as in the full quadratic test with $a^2n^2$ replacing $d^2u^8y^2$. The 54 simplices give $231/4$. The price-one test rules out every nonlinear leading monomial containing $p$ through degree $2^6=64$, the absolute limit from triangularity. The prefix check accounts for $\binom{73}{10}-1=621{,}324{,}937{,}375$ possibilities by fixing one $p$ and testing the remaining one to 63 letters. Subtract the affine part of each coordinate. Any remaining dependence on $p$ would make its leading term contain $p$. Consequently all stored coordinates can be made independent of $p$ by affine shifts. No quadratic readout could then contain $sp^2$ in 13. This proves the claimed lower bound of seven.

The argument applies to the full polynomial observer because the original identities restrict to both slices. It does not impose disjointness. A candidate can be tested for the necessary intersection by a rank computation before experimenting with prices or derivative reconstruction.

### When a nonnegative coordinate costs one more equation

[Vary the input bound](campaign53_figures.html#jones) · [Symbolic check](fiftythree/degree.py) · [Coefficients and prices](../artifacts/campaign53/degree.json)

Keep twelve coordinates of the fifteen-coordinate quadratic graph. In order they are
$$
 A=a^2,\quad E=e^2,\quad U=u^2,\quad T=n+4dy,\quad B=E(E+2e),\quad
 Y=y^2,\quad R=rY,\quad S=R^2,\quad L=a\ell,\quad J=cu,\quad N=bn,\quad P=(a-p)^2 .
$$
Readings other than 11 already fit. Write $D=a+u^4-au^2$ in this section. Reading 11 is $(D^2-1)T^2+1-(x+J)^2$. Minimize **additional** coordinates under the quadratic cap with these twelve fixed. All definitions and readouts are integer polynomials. The following numbers are exact.

| Required domain for nonnegative auxiliary values | Further coordinates | Total inputs plus coordinates | Total equations |
| --- | ---: | ---: | ---: |
| Signed values allowed | 2 | 39 | 28 |
| All nonnegative integer inputs | 3 | 40 | 29 |
| All nonnegative real inputs | 3 | 40 | 29 |
| Either domain with a fixed upper bound on $a$ | 2 | 39 | 28 |

With signed values use $V=UT$ and $Z=aT+(U-a)V=DT$. With three nonnegative coordinates use $V=UT,W=aT+UV,H=aV$ and substitute $W-H$ for $Z$. The bounded construction is below. This comparison permits all possible choices of the last two coordinates in the lower bound. It leaves open a redesign of the twelve.

**Why the sign cannot be avoided.** Set all inputs except $a,u,n$ to zero. The available linear space is
$$
        \mathcal E=\langle 1,a,u,n,a^2,u^2\rangle .
$$
Write $\mathcal E^2$ for the span of pairwise products. The desired polynomial $1+(D^2-1)n^2$ has degree ten with leading form $u^8n^2$. A single added coordinate gives degree at most eight, even at $a=0$. Suppose two suffice. Write $F,G$ for their substituted values in installation order, and $\mathcal K=\mathcal E+\langle F\rangle$. Necessarily $F\in\mathcal E^2$, $G\in\mathcal K^2$, and the reading is
$$
                       cG^2+K G+M,\qquad K\in\mathcal K,\quad M\in\mathcal K^2 .
$$
Only $\deg F=3,4$ need consideration, as otherwise $G$ has degree at most four.

* If $c=0$ and $\deg F=3$, the maximum degree is nine. If $\deg F=4$, its leading form is independent of $n$. Then $G$ has degree eight or at most six, according as $F^2$ occurs or not. To reach ten in $KG$, the degrees of $(K,G)$ must be $(2,8)$ or $(4,6)$, since $M$ has degree at most eight. In both cases both leading forms are independent of $n$, which is impossible.
* Therefore $c\ne0$, $\deg G=5$ and the leading equation forces $c=1$ and $G_5=\pm u^4n$ by integrality. Put $Z=G+K/2$ and choose $\sigma\in\{1,-1\}$ with $Z_5=\sigma u^4n$. Then $(Z-\sigma Dn)(Z+\sigma Dn)\in\mathcal K^2$. The second factor has degree five. If $\deg F=4$, the only possible degree-eight term of the product is a multiple of $F_4^2$, independent of $n$. But a term of degree eight would have to be divisible by $n$ from the second factor. Hence $F^2$ drops out and the product has degree at most six. For $\deg F=3$ this bound is automatic. Thus $Z-\sigma Dn$ is affine or zero, giving
$$
                         G=\sigma Dn+\alpha F+E_0,\qquad E_0\in\mathcal E.
$$

In particular $Dn=FL+N_0$ with $L\in\mathcal E$, $N_0\in\mathcal E^2$, since $F^2$ exceeds degree five. Write $F=b_0+b_1n+b_2n^2$ and $L=l_0+l_1n$, with $b_2,l_1$ constant. If $b_2\ne0$, comparing the cubic then quadratic coefficients in $n$ forces $l_1=0$ and $l_0$ constant. The right side would have degree at most four. Thus $F$ is affine in $n$. If $b_1$ is nonconstant then $l_1=0$ from the quadratic coefficient. Hence $D=b_1l_0+[n]N_0$, where the last term has degree at most two. The degree-four term $u^4$ forces the quadratic parts of both $b_1,l_0$ to be multiples of $u^2$.

In all cases $G$ is affine in $n$ with slope
$$
                    \sigma D+c_1u^2+c_2a+c_3u+c_4 .
$$
For $\sigma=1$ take $a=2u^2$, and for $\sigma=-1$ take $a=0$. Either way the slope starts with $-u^4$. Choose a large integer $u$ and then a large integer $n$. This contradicts nonnegativity. The obstruction uses just the restricted space $\mathcal E$ of available values and the specified reading.

**The exact cost of a bounded shift.** Bound $0\le a\le b$ for an integer $b\ge0$. Continue to require every readout identity as a polynomial, with the bound imposed only for nonnegativity. Keep $V=UT$ fixed as the thirteenth coordinate. A fourteenth can be
$$
 Z=aT+(U-a)V+\lambda T+\mu V,\qquad
 Q_{11}=(Z-\lambda T-\mu V)^2-T^2+1-(x+J)^2 .
$$
Measure the height $\max(|\lambda|,|\mu|)$ of the correction in the slope on the above slice. Even with an arbitrary choice of the last coordinate, the proof gives that same slope $D+\lambda+\mu u^2$. The negative sign is excluded at $a=0$ and large $u$, and comparison of coefficients makes $\lambda,\mu$ integers. The height is a cost for the two correction parameters. It does not count the expanded coefficients of the readout or the working storage.

At height $h$, setting both parameters to $h$ gives the largest possible slope at every $u$, and the displayed construction achieves nonnegativity on the entire bounded domain if the slope is nonnegative. For $u^2\le1$ there is no deficit. Otherwise the worst $a$ is $b$. Thus the minimum height for integer inputs is
$$
   \max\left(0,\left\lceil\max_{u\in\mathbb Z_{\ge0}}
                 \frac{b(u^2-1)-u^4}{1+u^2}\right\rceil\right).
$$
Writing $t=u^2$, the fraction is $b+1-t-(2b+1)/(1+t)$, increasing and then decreasing about $t=\sqrt{2b+1}-1$. It suffices to test the two consecutive squares bracketing that point. Over real inputs the answer is $\max(0,\lceil b+2-2\sqrt{2b+1}\rceil)$. With $\mu=0$ use denominator one and bracket $b/2$ instead.

| $b$ | Both shifts, integer | Both shifts, real | Only $\lambda$, integer | Only $\lambda$, real |
|---:|---:|---:|---:|---:|
| 5 | 0 | 1 | 0 | 2 |
| 6 | 1 | 1 | 2 | 3 |
| 100 | 74 | 74 | 2,399 | 2,400 |
| 1,000 | 912 | 913 | 248,744 | 249,000 |

At $b=5$ the unshifted value can already be negative between integer inputs. Allowing both coefficients lowers the growth of the required height from quadratic to linear. No fixed finite shift extends this compression to the full orthant.

### When every stored coordinate must be a monomial

[Exact search](fiftythree/monomials.py) · [Selections and definitions](../artifacts/campaign53/monomials.json). Each monomial in the collected readouts must be a product of at most $D$ available monomials or original letters. Distinct monomials are independent, so cancellation cannot bypass this requirement. In an optimal list every added coordinate divides some required monomial, by tracing actual use and removing unused terms. A scaled monomial can be replaced by its unscaled version for this integer-coefficient problem. Constants and duplicate coordinates are unnecessary.

Enumerate all multiset partitions into two through $D$ parts. Suppress parts of size one and retain inclusion-minimal sets of remaining prerequisites. Repeated use of a part needs only one installation. Impose these disjunctions unconditionally on high readout terms and conditionally on installed monomials. Each recipe uses only shorter words, so the solution can be evaluated in length order. An installed term equal to a target supplies its own defining recipe for that target. Minimize selected count with a totalizer and CaDiCaL, then test the next lower count with a sequential counter and Glucose. Expand each selected recipe back to its original letters. The minima in the table are finite solver results in this subclass. In particular at degree four there is a strict, verified advantage to storing sums.


## Fourteen local directions and two smaller edit complexes

Use the [two base points](campaign53_jones.md#two-local-charts-including-the-boundary) exactly as supplied. The first is the real point with $o=\sqrt{4456449}$ and the second is [XXII's integer point](campaign22_prices.md#exact-simultaneous-switches), with the enormous coordinate $U$ kept formal. The [coordinate checker](fiftythree/coordination.py) recomputes the small minor, the integer pivot order and every Jacobian support. The columns in order are respectively `aefhjlmnopquvx` and `hjfeoxrvmlcnsp`. None is on a zero face. Their complementary inputs have active faces `bcdgirst` and `bgit`. The small determinant is $163200\sqrt{4456449}$, and the formal triangular pivots are those of the pilot. For the latter, univariate expressions in $U$ use leading-coefficient dominance at $2^{1440}$, removing a common positive power of $r$ from an individual partial where present. Thus the local charts have eleven free variables including eight and four one-sided inputs, respectively. All $3^{14}$ sign strata are locally realized with the eleven held fixed in the inverse chart. At success the energy Hessian is $2J^t J$ by differentiation, hence has rank fourteen. The tangent cone also retains the active inequalities.

**Minimum coordinated real support.** In the table $h>0$ is small and only the listed inputs change. The same number is minimal for a tangent giving a signed unit reading after positive rescaling and for a local curve isolating the label. Real changes at the integer point are evaluated in the real extension.

| Label | Small point | XXII point |
| --- | --- | --- |
| 4 | 2, raise $e$ and restore $o=\sqrt{B(e,a)}$ | same |
| 6 | 3, $x-h,c+h,s+h/9$ | 3, $x+h,c-h/U,s+h/(8a-17)$ |
| 9 | 3, $m-h,b+h/4,t+3h/4$ | 3, $m+h,b+h/(6a-10),t+3h/(6a-10)$ |
| 10 | 4, $\ell-h,v+h,b+h/2,t+3h/2$ | 1, $i+h$ |
| 7 | 2, $u=1+h,\ c=(H-1)/u$ as below | 1, $r+h$ |

Every other label costs one by a private input from the pilot. At the small point a **finite** change $u\mapsto0$ isolates 7 in one step even though a local curve needs two. For the tangent lower bounds, try every smaller support touching the desired row. In each case another row has just one nonzero entry on that support, ruling out that exact support. Even before imposing face signs, the [counts](../artifacts/campaign53/coordination.json) exhaust 25, 325 or 2,625 smaller choices. The curves attain the signs permitted by the orthant. A first-order obstruction alone would leave open motions with vanishing initial derivative. The following arguments also cover those motions.

* A change of $a$ keeping rows 5, 6, 9 zero requires three further inputs from disjoint sets $\{e,o\},\{x,y\},\{\ell,m\}$ near these points. For target 6 or 9 it still requires two. For target 6 with $a$ fixed, changing $y$ requires repairs of 8 and 13 on disjoint sets. Changing $x$ requires repairs of 11 and 13. A single shared repair through $y$ would violate 8. At the small point $y$ alone cannot change 6.
* For 9 with $a$ fixed, changing $\ell$ affects 8 and 10 with disjoint remaining inputs, or is prevented by 10 when $a=1$. Changing $m$ affects 12 and 14. Their common remaining variables are $a,p,\ell$, and $p$ alone also changes 4. For 10 at the small point with $a$ fixed, $\ell$ must change and 9 fixes $m=1$. Rows 8, 12 and 14 then need repair. Among their repair sets $n$ would require changing $f$ for 3, and $p$ alone also changes 4. The other sets are disjoint, requiring three further inputs.
* For 4 each single input also changes a different reading by the [monotonicity argument](campaign53_jones.md#a-sharp-bound-on-changing-one-input). For 7 at the small point only $u$ can act alone without disturbing 5 or 6. Near one its derivative in 11 is nonzero.

### Reuse on an entire box

The two [symbolic families](../artifacts/campaign53/coordination.json) are stronger than separate tangent vectors. Assign each label an independent amplitude $0\le b_j\le1/4$. For 4 use $e=32+b_4$ and $o=\sqrt{B(e,a)}+b_5$. Sum the table's remaining increments with $h=b_j$ for that label. Add $b_j$ to the corresponding private inputs $w,g,f,v,b,s,t$ for labels $1,2,3,8,12,13,14$. For XXII use the table's 7 and 10 and add $b_{11}$ to the already adjusted $c$. All these increments are reusable translations at fixed amplitudes.

At the small point set $x=1-b_6,\ u=1+b_7$ and use the following common update in place of separate $c$ increments.
$$
 H=\sqrt{1+4((1+u^2(u^2-1))^2-1)},\qquad c=(H-x)/u+b_{11}.
$$
Here $u\ge1$ and $H\ge1$, so $c\ge0$. This gives $Q_{11}=-u b_{11}(2H+u b_{11})$ and $Q_6=b_6(2-b_6)$. All other increments have the required signs and vanish only on their own zero face, as verified by substitution. This is a common continuous parametrization of all $2^{14}$ corners, coherent on shared faces. It preserves the minimal number of changed inputs on the missing directions. The $6,7$ square explains why the rule for $c$ depends on the state. Adding the two displayed isolated translations without updating gives $x+cu=H+b_6(u-1)$ and unintentionally breaks 11. On the other hand the shared $b,t$ increments for 9 and 10 add exactly. These are coordinated input motions. A serial implementation that changes the coordinates one at a time can display other labels en route.

### Why arbitrarily many simultaneous unit edits still miss the labels

Allow each input except $k$ one of $-1,0,1$ in a single jump, subject to nonnegativity. At the real point retain the same irrational offset. The missing labels are still exactly $4,6,9,10$ there and $4,6,9$ at XXII. The following eliminations cover the **whole** unit box for any proposed singleton in those lists. The [small finite tables](../artifacts/campaign53/coordination.json) retain the possibilities at each elimination.

1. Row 3 fixes $n=2,f=17$. Row 5 fixes $a,e,o$. In the real case a nonzero shift of $o$ leaves an uncancellable irrational term. In both cases the remaining possibilities are tested by integer equality.
2. Keep rows 9 and 10 except the targeted one. Always keep 12 and 14. On allowable $\ell,p,m,b,t,z$ the only surviving tuple has $\ell=1,p=3,\Delta m=0,b=t=0,z=9$. For instance XXII has $(6a-10)b+(p-3)=\Delta m$, so $b=0$ and $p-3=\Delta m$. Then $t=0$ and $z=2p^2-3p$ forces $p=3$. At the small point even when 10 is targeted, $p=1+2\ell+4b$ leaves only $\ell=1$.
3. At the small point 7 gives $u=1$ and 11 gives $x+c=1$. At XXII the number $r y^2$ cannot change by a nonzero integer with $|\Delta u|\le1$. Indeed the derivative of $\sqrt{1+16(a^2-1)w^2}$ exceeds one for $w\ge1$ here. Also $r>y+2$ follows from $U>a^8$ and $r^2=(U^2-1)/((a^2-1)(4a)^4)$. A unit change in $y$ changes the product even allowing a simultaneous unit change in $r$, since $r(2y-1)>(y+1)^2$. Thus $y,r,u$ stay fixed at XXII.
4. Row 13, with 4 or 6 whenever required, leaves only $\Delta y=\Delta x=\Delta s=\Delta q=0$. All possible target rows are then zero.

At the small point the obstruction to a simultaneous $7,11$ square also persists for fixed additive axes in this whole box. At a 7-only corner $a=x=1$. Here $u=2$ would give $a+u^2(u^2-a)=13$, $n+4dy\ge2$ and $x+cu\le3$, contradicting 11. Hence $u=0$. At an 11-only corner 7 fixes $u=1$. Adding these changes gives $u=0$ and 6 fixes $x=1$, so 11 vanishes again. This applies when every corner must stay inside the unit box. Consequently even with multi-input axes the maximum dimension is nine there and eleven at XXII. The [pilot cubes](../artifacts/campaign53_jones.json) attain both. XXII's larger, context-dependent switches have a different move set.


## Charts, chords and evaluation

Write $A=16(k+1)^3(k+2)(n+1)^2+1$ and $B=e^3(e+2)(a+1)^2+1$. The remaining 23 coordinates $\xi$ retain every input except $k,f,o$. The transverse chart maps to $(\xi,\tau=A-f^2,\sigma=B-o^2)$. Substituting $\sqrt{A-\tau},\sqrt{B-\sigma}$ recovers both readings whenever $\tau\le A,\sigma\le B$. Composing in the other order gives $|f|,|o|$, equal to the original nonnegative coordinates. Restriction to $\tau=\sigma=0$ gives the private zero graph and its projection. The inverse square roots require the original coordinates at zero for differentiability. On integers both radicands must separately be squares. The [checks](../artifacts/campaign53/horizons.json) include $f=0$, $o=0$, $A=289$, the two admissible squares at XXII and the nonsquare $4456449$ at the small fixture. The adjacent integers $2111,2112$ have readings $128,-4095$. Their chord and path lengths to the real root on this line are $|Q_5|/(o+\sqrt B)$, while one edge takes the first integer to the second. There is no integer edit along this line to the root.

For interior paths the transported squared element is
$$
 \|d\xi\|^2+(dA-d\tau)^2/(4(A-\tau))+(dB-d\sigma)^2/(4(B-\sigma)).
$$
As a curved control hold all other inputs fixed on the private graph and take $n$ from 2 to 3 with $f=\sqrt{1+32(n+1)^2}$. The curve can leave the other twelve zero rows. The projected displacement is one. The reconstructed chord lies in $[5.73732408029940,5.73732408029942]$. The transported length lies in $[5.73732408425,5.73732421286]$. The [integer enclosures](fiftythree/horizons.py) use 16,384 polygon chords with rounded-down square roots and an upper sum for the increasing speed. The initial lower sum for speed was too coarse to distinguish the chord. The polygon bound proves strictness. This is a geometric path with real points, not a string of integer unit edges.

At XXII each of $w,g,f,o$ can rise by one, isolating $9,14,-35,-(2o_0+1)$ respectively as signed residuals. Every displacement and mask weight is one. Scaling that row by 1,000 multiplies its unweighted energy by a million. Replacing the metric by $L^{-t}W L^{-1}$ for an invertible row operation $L$ preserves the old energy by substitution. For example adding row 1 to row 2 changes the first mask to two labels even though the transported length stays unchanged.

### From ports to signs

[Ordered archive](../artifacts/campaign53/atlas.json) · [Compiler replay](fiftythree/atlas.py). Each numbered node gives the opcode, then the load or the two ordered input ports, then the full ancestor set including itself. The 26 named inputs are in alphabetical order with $k$ a parameter. The four constant loads are separate. A square has two equal ports. Its derivative receives two contributions. Each of the fourteen roots and the final polynomial has an ordered signed occurrence list with numerical coefficients and uncollected words. Sorting the letters and summing coefficients gives the collected support, independently checked against the direct equations. The Newton polytope is the convex hull of those exponent vectors. To place terms at one Pascal level append a slack exponent equal to the degree cap minus word length. At $k=0$ delete words containing $k$ before taking that hull.

The fourteen readings have 188 expanded occurrences and 115 collected terms in total. The final polynomial has 13,922 occurrences, 917 terms and 420 surviving terms at $k=0$. Its degree with $k$ free is 25. Arity, degree, the coboundary rank of an actual cube, and circuit depth are different counts. A concrete comparison of evaluation histories here is to duplicate the second occurrence of $x+cu$ in its square, then identify the copies. Another replaces $cu$ by $c(u+1)-c$ by distributivity and cancellation. The common external ports and outputs agree in each move. On an actual $d$-cube of the earlier charts the cellular chain groups have $2^{d-j}{d\choose j}$ generators in dimension $j$ and boundary ranks $r_0=0$, $r_1=2^d-1$, $r_{j+1}=2^{d-j}{d\choose j}-r_j$ for $j\ge1$ by contracting the cube. These cells require compatible faces. The graph of an evaluator alone supplies no chain complex or pentagon.

### Gate equations and memory

For the arithmetic circuit put one signed coordinate on each computed gate. With gate equations first the gate Jacobian block is lower unit triangular. Eliminating it leaves exactly the direct fourteen-by-25 differential. This gives rank $m+14$ at both zeros with $m$ computed coordinates. It also proves the same statement with $m=h$ for a polynomial lift. The direct symbolic Jacobian including the parameter is replayed column by column against both ordered ports at every gate on the two near-solutions, the lower adjacent integer and the two $c=17$ settings. The unshared trees, shared gates, cloned port, rewritten product, collected expansion, seven pilot lifts, the new quadratic, cubic and quartic lifts and two shifted observers all agree. The independently collected polynomials prove agreement for every input and hence agreement of all their derivatives.

The table evaluates all fourteen readings and retains their answers. A live integer uses one sign bit and at least one magnitude bit. Load instructions execute where they appear. Charge the result before releasing operands on last use. These are attained bills in the generated topological orders. A clone can change the load order as well as fanout. The [archive](../artifacts/campaign53/atlas.json) also charges retaining the extra named coordinates and exports live traces for selected programs.

| Program | Operations | Peak values | Bits, small near-solution | Bits, large near-solution |
| --- | ---: | ---: | ---: | ---: |
| Shared | 120 | 33 | 125 | 3,369 |
| Arithmetic trees sharing loads | 150 | 27 | 93 | 2,440 |
| Cloned $x+cu$ | 121 | 28 | 97 | 2,982 |
| Rewritten $cu$ | 122 | 33 | 125 | 3,369 |
| Collected words | 393 | 47 | 173 | 4,886 |
| Five-coordinate quartic | 137 | 37 | 135 | 3,736 |
| Four-coordinate quartic | 143 | 39 | 160 | 4,465 |
| Seven-coordinate cubic | 143 | 39 | 141 | 4,287 |
| Six-coordinate cubic | 154 | 40 | 147 | 4,477 |
| Sixteen-coordinate quadratic | 136 | 42 | 159 | 4,480 |
| Fifteen-coordinate quadratic | 139 | 42 | 158 | 5,207 |

For the two cubics the bit comparison reverses on the larger example if the auxiliaries must survive. Their peaks become 4,665 and 4,489 bits respectively despite having 40 and 44 live values at peak count. The squared length of the unit $a$ tangent falls from 13 to 9 at the small near-solution.

Both quadratic programs have depth eleven. Retaining the auxiliary answers changes their respective peaks to 46 and 47 live values, with 5,253 and 5,614 bits on the larger example. At the small near-solution the squared length of the unit $a$ tangent in the input and auxiliary graph rises from 22 to 30. Reducing the number of named coordinates alone does not guarantee savings in either measure.

Length on the graph of **all gates** includes the square of each individual gate derivative. Cloning $x+cu$ increases the squared $c$ length by $u^2$. At $u=0$ the rewrite increases it by one while the shared program has squared length one. These coexist with identical input distances and identical vertical responses. The reported graph lengths use the actual computed coordinates, distinct from the lengths in the shorter polynomial lifts.

For the EML lowering write $X(t)=e^t$ and $L(b)=\log b$ for $b>0$. The construction $L(b)=E(1,X(E(1,b)))$, $E(a,b)=e^a-\log b$, has positive log arguments. $S(b,t)=E(L(b),X(t))=b-t$ needs positive first input. $G(t)=X(t)-t\ge1$ makes $S(X(t),S(G(t),s))$ valid for arbitrary $s$. In multiplication the four positive factors are $X(s),G(s),X(t),G(t)$. Each inner product uses their logs. The positive diagonal sum permits subtraction of the other sum. These identities establish the domain before the small numerical checks on $cu$ and $\exp(\log A/2)$. The [pilot counts](../artifacts/campaign53_jones.json) hold structurally. No giant formal EML evaluation or finite-precision recovery claim is needed.


## What must be retained for later edits?

Fix the integral small fixture with $o=u=0,c=j\in\{0,\ldots,31\}$. This is a declared variation of a near-solution. The response alphabet, edit prices and horizon are known before coding. The encoder sees $j$. The decoder receives a word of length at most one or two afterwards. At each step choose one of the 25 nonparameter coordinates and a sign, staying nonnegative. Report illegality at the first prohibited step. The current readings are public. Optionally disclose the initial active faces, so $[j=0]$ is known. Each edit costs a six-bit fixed address including sign when the caller must transmit it. A known fixed edit is free. The horizon is public. Answers in the following table are retained worst-case bits **before** the edit, in addition to the public information.

| Future observation | One step | With face | Two steps | With face |
| --- | ---: | ---: | ---: | ---: |
| Legal domain only | 1 | 0 | 2 | 1 |
| Mask | 1 | 0 | 2 | 1 |
| Sign vector | 1 | 0 | 2 | 2 |
| Signed readings or energy | 5 | 5 | 5 | 5 |

[The exhaustive partition](../artifacts/campaign53/horizons.json) intersects the response partitions for the 50 words and the 2,500 ordered pairs. A block must fit in one response class for every word, and sending the class index suffices. With public data take the largest number of classes within a public block. At one step mask and sign separate zero from positive. At two, masks separate $0,1,\{2,\ldots,31\}$. The pair $1,2$ agrees at every first edit and separates after $c-1,u+1$. Signs also split the last interval at thirteen. Two $u$ increments give $673-(1+2j)^2$. Signed answers and energy distinguish all 32 already at $u+1$. As a control, the two settings $f=16,18$ on the unmodified small fixture have the same mask but separate at $f+1$. These are explicit vetoes for merging current mask states. Conversely the intersection method from the search line certifies every remaining merge on this finite family.

At each start the stored arithmetic intermediates of the shared program agree. The named derivative $\partial_uQ_{11}=-2j$ and the rewritten product $c(u+1)=j$ each recover the sufficient statistic. The energy has zero $u$ derivative there, and its second derivative $8j^2-4$ is injective. The full first energy differential is constant across the starts. Reading the raw input or keeping the rewritten gate gives five unsigned value bits. An unreduced signed derivative in sign-magnitude takes seven and the second derivative fourteen, compressible to the same five-bit index. For a known prearranged source the address is free. In a generic message, a load among 25 takes five address bits, an arithmetic gate among 122 takes seven, and a partial among $14\cdot25$ takes nine. A charged reread of the load after disclosure thus costs ten bits in this fixed protocol, or five if its address is agreed. A free reread or full recomputation from freely available inputs brings the retained price to zero. The two extra arithmetic operations of the rewrite still count.

For the inverse design question require a single installed auxiliary reading that recovers the future signed vector, permit just the original consecutive $c$ edges with forced updates, and charge Euclidean length in input and auxiliary coordinates. At degree eight one auxiliary is necessary and $u^2+c$ suffices at length $\sqrt2$. Any integral injective readings on consecutive inputs have auxiliary displacement at least one, in any number of coordinates. So this threshold is optimal. A one-coordinate-at-a-time path on the exact graph cannot perform these nonconstant updates. If *every* original unit edge must retain unit length, every auxiliary is constant on the connected grid, hence polynomially constant. Only the cap at least twelve permits the prescribed signed readouts under that rule. The family $u^2+\rho c$ has the [earlier exact thresholds](jones_degree.md#what-rdic-detects-at-identical-counts-and-degrees) and the checker retains $\rho=0,1,17$.

### What the lifted degree does to derivatives

For each of four starts the [difference checks](fiftythree/horizons.py) take every simultaneous positive unit direction on one, two or three distinct inputs, keeping the others fixed. Maximum degrees on these lines are 8, 10 and 12. The directions $u$, $d+u$ and $d+u+y$ attain them in reading 11. Here a sum of letters means moving those inputs by the same parameter. The checker substitutes the exact lifted paths and stores the Taylor coefficients in every representation. In particular quadratic readouts along forced auxiliary paths can still have degree twelve. In the class of unrestricted univariate polynomials of degree at most $q$, derivatives through $q$ at one point suffice, and adding a multiple of the $q$-th power about that point proves the lower bound. On this known family an address or one derivative can be much cheaper. For instance $j$ is recovered by the first derivative and the current signed vector alone cannot recover it. The two statements use different admissible functions. This distinction also matters for the [Collatz extension](campaign53_fractal.md).


## Closure addresses and responses under erasures

This is the separate [LII box experiment](campaign52_decisions.md#closure-rows-under-erasure). Rebuild 2,092 signed boxes, sort within edit for stable names, then group all choices of surviving columns by their **public multiset**. Count only ambiguous groups. The receiver knows the finite tables. A query returns a whole sorted projected row, with a special answer past the last row. Its integer component is shifted by the common minimum $-39998270$ and ranges up to the shifted $54870559$. The absolute entries are at most 179354. Thus a direct fixed layout needs a presence bit, 27 bits for the integer and 18 per surviving entry. A conditional answer instead sends the index of its full value among those still possible, with a fixed width at each node. A zero-cost public lookup assumes both parties have the tables.

| Erased | Ambiguous groups | Histories | Different-box pairs | Fixed addresses needed | Raw bits per response | Conditional worst reads |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 6 | 6,144 | 12,366 | 6,348 | 3 | 100 | 1 |
| 7 | 4,233 | 9,054 | 6,720 | 9 | 82 | 2 |

[Verifier](fiftythree/erasures.py) · [Partitions and obligations](../artifacts/campaign53/erasures.json). A fixed panel must hit each unequal pair's set of separating rows. One call on a whole public group needs their intersection. Branching on an unmet obligation certifies both hit counts. At six erasures, four installed addresses suffice for the one-call strategy. At seven, exactly one group has empty intersection. It has eight distinct boxes. The 430 addresses induce just eight partitions of it. With each first address every nonsingleton answer is a pair, and each needs one further question. Thus all the two-call solutions below are physically feasible. In every other group every successful single address attains the ceiling-logarithm bound from its distinct box count.

Charge one visit per call. A pre-agreed public rule uses no selection message. In the transmitted version install each address at nine bits once, then send a fixed menu index with every call. In both versions include the conditional response bits. Totals use each ambiguous history once. They omit the common cost of generating and sharing the tables.

| Regime | Installed addresses | Visits | Bits with public rule | Bits with transmitted menu |
| --- | ---: | ---: | ---: | ---: |
| Six erasures | 4 | 12,366 | 12,417 | 37,185 |
| Seven, save response bits | 10 | 9,062 | 9,673 | 46,011 |
| Seven, save visits | 10 | 9,056 | 9,675 | 45,989 |

On the exceptional group, address 70 makes four pairs. Two bits and then one bit give exactly 24 response bits over eight histories, using sixteen visits. Address 169 instead makes six singletons and a pair. It needs three bits on the first answer and two one-bit follow-ups over the group, for 26 bits and ten visits. No first address gives fewer visits. This reverses which table wins when each selection costs four bits. The two ten-entry minima include the corresponding chosen first partition, every unresolved pair and all other groups' one-call obligations. The prices do not optimize arbitrary variable-length encodings or table transmission. With the raw layout the three response bills alone are 1,236,600, 743,084 and 742,592 bits.
