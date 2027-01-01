# LXII · What a motion can reveal about a marked product

[Question](campaign62_plan.md#1-can-the-ambient-multiplication-be-inferred-from-its-shadows) · [LXI calibration](campaign61_ruler.md)

## Predictions before the fresh checks

* Move all four binary roots. Interpolation should maintain the same marked moment, but moving away from a single opposite pair should remove the vertex of the five-dimensional cone. To distinguish an apparent common factor from a genuine support, vary only the binary quadratic in the legal family, asking which label permutations the marked class tolerates.
* In the weighted-plane experiment a multiplication with kernel should leave the corresponding extra tangent directions even after every mixed order in the motion. Compare two different kernels at degree seven to the old injective control, and test the full multiplication table on the surviving slice.
* Vary both heavy coefficients at once on the twenty coordinates. Interchange of complementary anchors should force a deficient eigenspace whenever the two increments agree. I expect at least one doubled test to retain a modular obstruction even though each of the relevant rational coordinates can be obtained from the two readings. Check the original Jones union and the dimension measurement on the actual signed rows.

[Root, multiplication and price controls](sixtytwo/ruler.py) · [Records](../artifacts/campaign62/ruler.json) · [Independent checks](../test_composition62_ruler.py)

## Moving every binary root

The [LXI cone](campaign61_rulerinverse.md#an-actual-rival-on-the-first-binary-pair) has two different neighboring geometries. Consider
$$
 F=P(x,y)+r^t D r,\quad
 r=(z_1^2,w_1^2,z_2^2,w_2^2,z_3^2,w_3^2)^t,\quad
 D=\operatorname{diag}(1,-1,1,-1,1,-1).
$$
Take $P=\prod_{i=1}^4(x-r_i y)$ with pairwise distinct finite roots. The hypersurface is smooth. Set $\sigma=\sum r_i$ and put
$$
  A_i=r_i^2-\sigma r_i,\qquad
  \gamma=\sum_i A_i\big([V(x-r_i y,z_j^2-w_j^2:1\le j\le3)]-2H^3\big)
$$
where $H$ is the hyperplane class. For rational roots this is a rational class, and integral for integer roots. For arbitrary roots we use complex coefficients and make no rationality claim unless the coefficients modulo a common constant are rational.

For all these markings the unique nonzero monomial moment is again $1/48$ on $xy\prod z_jw_j$. The normalized binary reading on $x^j y^{2-j}$ is $-r_i^j/(9P'(r_i))$, using the derivative of $P(x,1)$. For the sign and factor, change to $X=x-r_i y,Y=y$ with determinant one. Write $P=X B$ with $B(0,Y)=P'(r_i)Y^3$. The binary determinant is $B_Y$. In the monomial reading only its restriction at $X=0$ matters since $XB_Y=P_Y$. Write $\nabla P=M(X,B)^t$ with rows $(B_X,1),(B_Y,0)$. Express $(X,B)^t=N(X,Y)^t$ with second row $(B_X,B_Y)/3$ and first $(1,0)$. The matrix $MN$ and $\operatorname{Hess}(P)/3$ both map $(X,Y)^t$ to $\nabla P$, so their determinants agree modulo the gradient by the two-variable syzygy. Hence $\det\operatorname{Hess}(P)=-3B_Y^2$. This gives the claimed scalar. Lagrange interpolation gives
$$
 \sum_i A_i r_i^j/P'(r_i)=(0,1,0)_j,\quad j=0,1,2.
$$
The remaining factors and normalization are [unchanged](campaign61_rulerinverse.md). The four primitive classes have **just one** relation, their sum. Three independent readings follow by Vandermonde, and the complete intersection of the three residual equations on the hypersurface has class $8H^3$.

The minimum degree is two. The annihilator still consists of the eight squares and their multiples. Write $h=q+c^t r$, $q=u x^2+v y^2$, $L=c^t D c$. Count opposite pairs among the four roots, excluding a singleton at zero. The following table is exact over $\mathbb C$.

| Opposite pairs | All minimum equations | Projective dimension | Singular locus |
|---|---|---:|---|
|0|$q=0,\ L=0$|4|empty|
|1, at $\pm a$|$q\in\langle x^2-a^2 y^2\rangle,\ L=0$|5|the vertex $[x^2-a^2 y^2]$|
|2|$(u,v)C^{-1}(u,v)^t+L=0$|6|empty|

Here in the last row $P=(x^2,y^2)C(x^2,y^2)^t$ with $C$ nonsingular symmetric. For example take integer root sets $(-2,-1,1,2)$, $(-1,0,1,2)$, $(0,1,2,3)$. The coefficients on the cycles are respectively $(4,1,1,4)$, $(3,0,-1,0)$ and $(0,-5,-8,-9)$. The [LXI smooth comparison](campaign61_rulerinverse.md) has roots $\pm1,\pm i$ and weights $1,1,-1,-1$ modulo reordering.

Over $\mathbb Q$ with rational roots all three quadrics are split, with the indicated vertex in the middle case. More generally if $P$ is rational and there is a unique opposite pair, its equation is rational by uniqueness. In the even case write $P=x^4+b x^2 y^2+d y^4$. The last quadratic form is three hyperbolic planes plus the inverse of the binary matrix with diagonal $1,d$ and off-diagonal $b/2$. Its Witt index is four if $b^2-4d$ is a rational square and three otherwise. In the nonsplit case the displayed normalized weights on the two pairs differ by an irrational square root. Dividing by that difference supplies a rational marking on the same line at the cost of changing the normalization. Rational equations on the parameter variety do not guarantee rational cycle representatives on each support.

### Why a binary family of loops decides the full problem

For necessity use **only** the subfamily $F+hg$ with $g$ a binary quadratic. A class supported on $V_X(h)$ is fixed under every loop of this family by the [constant support argument](campaign61_invariant.md#support-is-the-fixed-part). Complete the square:
$$
 r'=r+\tfrac12 D c g,\qquad
 F+hg=P_g+(r')^t D r',\qquad P_g=P+qg-Lg^2/4 .
$$
On the open set with smooth hypersurface, four distinct finite roots of $P_g$ and nonzero leading coefficient, the same four complete intersections continue using the new roots and the three differences $r'_{2j-1}-r'_{2j}$. These are flat cycles. Indeed fix a root locally, set $x$ equal to the corresponding multiple of $y$, and the three equations are monic in distinct $z_j^2$. Thus loops permute the classes exactly as the roots. Invariance requires the weights constant on each orbit since a permutation difference has sum zero. This argument does not identify cohomology on unrelated fibers.

* If $L=0$ and $q\ne0$, precisely the roots in $\gcd(P,q)$ stay fixed. All others lie in one orbit. Away from the zeros of $q$, prescribing the root $t$ imposes just the affine equation $g(t,1)=-P(t,1)/q(t,1)$, giving an irreducible incidence. Restriction over the nonempty smooth open preserves connectedness of this cover. The function $t^2-\sigma t$ cannot agree at three different values. Therefore two roots must be fixed, hence opposite. The remaining two have equal weights precisely as required.
* If $L\ne0$, the root incidence is given by
$$
 (q(t,1)-L g(t,1)/2)^2=q(t,1)^2+L P(t,1).
$$
Changing one coefficient of $g$ to its value at $t$ makes this the product of a double cover and an affine plane. Unless the right side is a polynomial square there is a single orbit, impossible. In the square case write it as $B^2$. The two factors of $P$ from $B\pm q$ are degree two and coprime since $P$ is squarefree with no root at infinity. Each pair is transitive by the same incidence argument. In each pair the root sum must be $\sigma$. Adding gives $\sigma=0$, so **both** pairs are opposite.

Conversely, in the even case the entire split form with matrix $C\oplus D$ applies by [LXI](campaign61_rulerframe.md). The marked vector is a nonzero multiple of the corresponding primitive class since the degree-eight annihilator quotient is one-dimensional and middle primitive periods separate classes. With $L=0$ extend the residual vector to a maximal isotropic space in the original ruling as in [LXI](campaign61_rulerinverse.md#recovering-the-entire-second-locus). For $q=0$ this carries all four cycles. With one opposite pair subtract the common weight of the two remaining roots and carry only the opposite pair. Each binary equation divides $q$. Ambient corrections use $[V_X(h)] H^2/2$. This proves sufficiency without assuming that invariance on arbitrary smaller families would imply support.

### How many tests distinguish the defects?

The shared moment gives the first eight directions. Testing $F\in I^2$ separates exactly the even case, where one common calibrated quadratic reading suffices. Outside it, the odd part is $xy(A x^2+B y^2)$. A surviving binary direction must be proportional to $A x^2+B y^2$ and this form must divide the even part as well, with two distinct roots. This detects the extra equation directly. In the one-pair case it recovers the vertex. If no pair survives, two independent linear constraints remove both binary coordinates. In all three cases the residual quadratic on the remaining six coordinates is indispensable. The loop criterion proves the necessity of the extra constraints without assuming higher-order sufficiency of the Hessian.

For a separate local check, on binary sextics the divergence reading of $x^j y^{6-j}$ is
$$
 D_j=[x^{-1}]_{\infty}\frac{(x^2-\sigma x)x^j}{P(x,1)^2}
       -\sum_i\frac{(2r_i-\sigma)r_i^j}{P'(r_i)^2}.
$$
Indeed write the sextic as $P_x U+P_y V$, dehomogenize and sum the residues of the fraction. Integrating the derivative of $(U-xV)/P$ gives the weighted values of $U_x+V_y$ and the correction term. The checker verifies every monomial divergence identity. It takes the resultant of $D(y^2 q^2),D(x^2 q^2)$ as in [LXI](campaign61_rulerinverse.md#recovering-the-entire-second-locus). Among all 330 four-subsets of the integers $-5,\ldots,5$, the resultant is zero on exactly the 160 single-pair and ten double-pair cases. This finite agreement alone would not prove the orbit test.

## A kernel that survives every higher order of the motion

Keep exactly the [weighted plane germ](campaign61_invariant_slice.md) with $p\ge2,\ d\ge6,\ \lambda\in\mathbb Q\setminus\{0,1\}$. In its last binary variables $z,w$ write $Q=(z-aw)(z-bw)$ and $G=(z^d+w^d)/Q$. Take a nonzero homogeneous $K(x)$ of degree $d-2$ in the first $p$ surviving variables. Keep the same complementary subspace $N$ of dimension $c-m$ used to eliminate the independent linear equations. Put
$$
 B=\mathbb C[x_1,\ldots,x_p]/(x_1^{d-1},\ldots,x_p^{d-1}),\qquad
 T=\sum_{i\le j}t_{ij}x_i x_j,\quad m=\binom{p+1}{2}.
$$
Choose the extra transverse form $J$ of degree $d-2$ by $J(a,1)=\lambda G(a,1)$, $J(b,1)=G(b,1)$. Consider $F+sQK+n+JT$, $n\in N$. In the local analytic ring after the same implicit elimination of $n$ the ideal of **all** the weighted period equations is
$$
 \boxed{\quad (\ [T^2]\ \text{in the ordinary polynomial ring},\quad
                    s [KT]\ \text{in } B\ ) .\quad}
$$
Brackets generate by every coefficient. This extends [LXI equation (6)](campaign61_invariant_slice.md#returning-the-transverse-calculation-to-an-actual-motion) even when multiplication has a kernel. The tangent excess along the entire small punctured motion is exactly $\dim\ker(K:B_2\to B_d)$.

Here is the missing all-order containment. At each $s$, both planes remain literally fixed. Restriction to one plane at $r=a,b$ and reduction by its complementary factors give the moment ring
$$
 B[w]/\big(w(H_r w^{d-2}+sK)\big),\qquad H_r=G(r,1).
$$
The last complementary factor before nonzero scalar removal is $(r-r')w(H_r w^{d-2}+sK)$, where $r'$ is the other root. The other complementary factors restrict to nonzero multiples of $x_i^{d-1}$. These are exactly the individual complete intersection moment quotients by the [determinant calibration](campaign61_rulerframe.md#comparison-including-the-sign). Their top coefficient is represented by $(\prod x_i^{d-2})w^{d-2}$. Its period stays constant with $s$. Indeed the ordered split determinant in this quotient is a nonzero constant multiple of that monomial, independent of $s$. In the determinant the first $p$ pairs occupy their own variable blocks. The last restricted derivative contributes a constant times $(d-1)H_rw^{d-2}+sK$, whose second term vanishes after multiplication by the first socle. The period of the determinant is constant by the fixed self-intersection and the residue comparison.

For a quadratic $T$ killed by $K$, the restriction of $JT$ in this ring is
$$
 \mu_r(H_r w^{d-2}+sK)T,\qquad \mu_a=\lambda,\quad\mu_b=1 .
$$
It annihilates $w$. Thus in any first derivative only the $w$-constant part of the complementary factor remains. This part is independent of the last root. The two coefficients cancel exactly as at $s=0$, since the individual top measurements there are proportional to $r$ and $aH_a=-bH_b$. This proves vanishing of every first differential in these transverse directions for every $s$. The same argument applies modulo the linear relations $s[KT]$, without dividing by $s$.

At $n=0$, the pure $s$ terms vanish along the pair locus, the terms of transverse degree one vanish modulo $s[KT]$ as proved, and every higher transverse term has the factor $T^2$ before pole reduction. Hence all period equations belong to the displayed ideal. The implicit solution $n$ also belongs to it by invertibility of the independent first derivatives. Conversely the [two moving numerator tests](campaign61_invariant_slice.md#returning-the-transverse-calculation-to-an-actual-motion) recover at quadratic order every coefficient of $T^2$ and then exactly the coefficients of $sKT$ in $B$. Their first derivatives vanish on the entire space, so solving for $n$ cannot alter these quadratic terms. Higher differences in the displayed homogeneous ideal lie in its product with the maximal ideal. Nakayama gives equality. At small nonzero $s$ this supplies at least the claimed differential rank and the surviving $JT$ directions are still independent modulo the tangent of the smooth pair locus by openness. This proves equality of the excess also in the full ambient space. The mixed kernel therefore measures a genuine failure of first-order recovery along the motion, although the old common-square test still removes all reduced transverse points.

For $p=2,d=7$ and $K=x_1^j x_2^{5-j}$ the monomial of $T$ with $x_1$ exponent $i$ is detected linearly exactly when $2\le i+j\le5$. The full tangent codimensions along the motion are $48,49,50,50,49,48$ for $j=0,\ldots,5$. The transverse lengths at nonzero $s$ are $3,2,1,1,2,3$ versus five at the origin. At $j=5$ the surviving coordinates are $t_{11},t_{12}$ and **all** their quadratic products vanish. At $j=4$ only $t_{11}$ survives with square zero. These lengths concern the specified slice. The conclusion uses the orientation of the two weights. At equal weights the linear cancellation on the joint perturbation changes and the quadric smoothing of LXI still applies.

## Two heavy coefficients on the twenty coordinates

Use the [signed middle kernel](campaign61_rulermiddle.md#return-to-the-twenty-coordinates-with-a-different-measurement) on the twenty triples of six labels. On the first four light labels take every pair $S$. Write $i,j$ for the last two labels. Move from one heavy coefficient to the polarization
$$
 y_T=a^{[i\in T]} b^{[j\in T]}x_T,\qquad a,b>0 .
$$
Multiply the old Lefschetz coefficients at the two labels by $a,b$, with overall normalization immaterial. The integer experiment below uses the transported signed basis, with no saturation after changing the coefficients. Put $X_S=x_{S+i}$ and let $R$ be complementation of a pair among the four light labels. Then $x_{S+j}=-(RX)_S$. The six $X_S$ sum to zero and **give the full integral lattice** in that hyperplane by the unit minors of LXI. Complementation has a two-dimensional plus eigenspace and three-dimensional minus eigenspace there over $\mathbb Q$.

For positive integer weights the transported lattice has index $\gcd(a,b)^2$ in its saturation. Indeed regard $X$ as a weighting of the six edges of the light tetrahedron with sum zero. Single-heavy coordinates demand $\gcd(a,b)X$ integral. The light triples are the four vertex sums up to sign and permutation, by deletion and complementation. Double-heavy coordinates are their complementary values times $ab$. The vertex-sum map onto integral zero-sum quadruples is surjective, since the difference of two incident edges maps to a difference of their other endpoints. Its kernel is free of rank two. Hence exactly its two independent coordinates can take arbitrary denominators dividing the gcd. In particular **both orders of $(2,3)$ are already saturated** with primitive intersection pairing six times the old one. The equal shift $(2,2)$ has index four, even though either individual doubling was saturated.

Pin the Jones gate's $A=1$, take $B$ to be membership of $i$, and $C,D$ the two memberships of $S$. Keep the individual $ACD$ measurement, the union $AB+ACD-ABCD$ and the earlier dimension $1+\binom{z}{2}+[z=4]$, where $z=A+B+C+D$. As operators on $X$ they are respectively
$$
 M=(a-1)I-(b-1)R,\quad U=-I-(b-1)R,\quad
 V=(2a-1)(2-b)I+2(a-1)(b-1)R .
$$
For $M$ use the vanishing lower marginals. $AB$ still vanishes and $ABCD$ contributes $aX$. For the dimension, besides $M$ and the fourfold term, the two single light memberships supply $(a-1)(b-1)$ times $\sum_{s\in S}x_{sij}$ and the two pairs with $i$ supply $a(b-1)$ times the same sum. This sum is $-(I-R)X$ by the deletion relations. This derivation needs both lower marginals once the second site moves.

As in the plane motion, the first defect is exactly a multiplication kernel, here in the ring $R^2=1$. At equal weights greater than one the separate marginal has rank three, with the whole plus space invisible. At $b=2$ the union has rank two **regardless of $a$**. With $a=b=2$ the three readings have ranks $3,2,5$. Returning to the earlier $(1,2)$ makes the last rank zero. Reversing the change to $(2,1)$ gives three full ranks. The archive checks all twenty triples on each diagram. A rational rank does not yet buy the corresponding integral observation.

### An erased scalar after a double motion

Install distinct scalar sensors from the three kinds on the six pairs. The polarization is disclosed at decoding and one installed scalar can be lost. Require integral readout of the original signed basis after every such erasure. The exact minimum sizes are

| Allowed $(a,b)$ | $M,U$ only | $M,U,V$ |
|---|---:|---:|
|$(2,3)$|9|8|
|$(3,2)$|impossible|12|
|Either, disclosed later|impossible|12|

For $(3,2)$ even before loss the two Jones readings agree modulo three and only see the plus combination. The dimension reading $4R$ separates the missing directions there. For each complementary pair at least **two** dimension sensors are needed since a loss must leave one to detect the supported antisymmetric vector modulo three. Modulo two the dimension readings vanish, so at least two other sensors on that pair are also required to survive one erasure on that same vector. Buying both $M$ and both $V$ on every pair suffices for either order. The finite certificates also price the other orientation.

For the proof by enumeration write each of three complementary pairs as a two-column block with sensor rows $(h,k),(k,h)$ for each operator $hI+kR$. Test over $\mathbb Q$ and modulo every prime up to the largest absolute two-row determinant or single-row difference. Larger primes cannot change any of these zero tests. In each field every block must see the difference direction, since the total sum is zero. At most one may have rank less than two. Conversely those conditions suffice because the only remaining unknown is resolved by the total sum. The integer criterion is full rank over every field by Smith reduction. In each block list the six possible rows in $M,U,V$ order, original and complement interleaved. Reject masks losing their difference test before or after a deletion. A block deficient before the loss may never meet a different block deficient after a loss in the same orientation and characteristic. This is necessary and sufficient. Check all unordered triples of surviving masks, including repetitions across blocks. The minimum mask triples are $(13,13,13)$ and $(12,25,25)$ for the first row of the table and $(51,51,51)$ for the other finite optima. These prices concern the stated geometric sensors and lattice.

**Return.** A detector killed by a multiplication in the plane germ is still tested by the square, but remains invisible to *all* linearized orders along the specified motion. In the discrete panel a multiplication annihilating the antisymmetric part modulo three can be repaired by a third physical observable, at a price forced by the independent failure modulo two. In the quartic family the two moving factors define a root cover, whose invariant weighted combinations distinguish what the initial moment cannot. A concrete next experiment is simultaneous variation of two independent monomials $K$ with intersecting kernels. Ask whether the exceptional directions over the parameter plane and the price of two independent Jones replacements are both determined by the individual rank loci or require the relative position of the kernels.
