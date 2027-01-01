# Geometry of Algebraic Realization

Discussion of [the handoff](handoff.md), 1 January 2027. These are working arguments for review. The campaign remains paused. No new experiment, formal verification or priority claim is implied. The general rational Hodge conjecture remains open in this discussion.

**Correction from the [follow-up](followup.md).** The irreducible support at $m=2$ has $2^7=128$ nodes. An earlier version gave eight in the example. The formula $m^7$ is unchanged.

## The question I would put first

**Given the class and the equation, what is the least degree of a divisor that supports the class, and what is the geometry of the space of all such optimal divisors?** Once this space is known, ask what it costs to choose a cycle on it, then to keep a choice through a motion. The answers can have different symmetry groups.

Use the [Theory 125 certificate](README.md#historical-sources). An input is a rational Betti class on a smooth complex projective variety, with its comparison specified. A support of a class $\alpha$ is a closed algebraic set $D$ with $\alpha|_{X\setminus D}=0$. A divisor of section degree $k$ here means a section of $\mathcal O_X(k)$ for the displayed projective embedding. Its intersection degree for the sixfold below is $2mk$. Work over $\mathbb C$ on the geometric side. Rational coefficients on cycles do not force rational defining equations for their components.

For rational $(2,2)$ classes a divisor support would suffice by resolution, rational Hodge splitting and Lefschetz $(1,1)$. For $(3,3)$ it generally leaves a $(2,2)$ problem. The explicit family below has a way back to actual cycles. The argument for the general reduction uses properness and rational coefficients as in [Benoist–Ottem](https://arxiv.org/pdf/2003.02199). It supplies no general existence theorem for supports.

## 1. Recover a quadric from a class

Let $S=\mathbb C[x_0,\ldots,x_7]$, $m\ge1$, and suppose
\[
 X=V(F),\qquad F=G_0^2+\cdots+G_7^2,\qquad \deg G_i=m,
\]
is smooth, with no common projective zero of the $G_i$. Write $\phi:X\to Q^6$ for the map to the smooth quadric by these eight coordinates. The ambient map on projective spaces is finite by ampleness and has degree $m^7$. It is flat by smoothness of both ambient spaces and equality of dimensions. Restriction over the quadric is base change. The pullbacks include scheme multiplicities.

Let $L_+$ and $L_-$ be maximal linear three-planes of the two rulings on $Q$. Set
\[
 \delta=[L_+]-[L_-],\qquad \gamma=\phi^*\delta.
\]
Use the labels of the handoff so that the all-positive choice is $L_+$. On $Q$ the sum of the two classes is the hyperplane cube, same-ruling self-intersections vanish, and opposite rulings pair to one. Thus $\gamma^2=-2m^7$ after integration. In the following, any nonzero rational multiple of $\gamma$ gives the same support problem.

**Claim for discussion.** The minimum section degree supporting $\gamma$ is $m$. All the supports at this degree are given by
\[
                V_X(c\cdot G),\qquad \sum c_i^2=0,\quad [c]\in\mathbb P^7.
\]
In particular the parameter space of minimum supports is itself a smooth six-dimensional quadric, even when the degree of $X$ grows.

### Why the periods constrain all supports

For a smooth even-dimensional hypersurface $F$ of degree $d$ in $\mathbb P^{n+1}$ let $R=S/(\partial F)$, $M=(n/2+1)(d-2)$. The socle degree is $2M$. Write $P$ for the primitive middle Hodge class in the Jacobian presentation of degree $M$. The inverse image in $S$ of $\operatorname{Ann}_R(P)$ is the period ideal, via the perfect residue pairing. [Movasati and Sertöz, §2](https://arxiv.org/pdf/1908.03221) give this reconstruction framework. Their Proposition 2.5 and Corollary 2.6 identify the ideal for a complete intersection.

Here is a support test that also applies to a singular divisor on which one has yet to construct any cycle. Suppose $f$ of degree $k\le d\le M$ cuts out a support. For each degree $d-k$ polynomial $g$ vary $F$ to $F+tfg$. This fixes the supporting set pointwise. Over a sufficiently small disk the hypersurfaces are smooth. By localization and duality, the homology class dual to our input comes from $H_n(D,\mathbb Q)$. Its image in the fibers is flat since the inclusions of the fixed $D$ form a continuous family. The kernel is constant, and functoriality and strictness of mixed Hodge structures identify the image in each fiber with the same Hodge quotient of $H_n(D)$. This is where one needs more than pointwise topological transport. See [the mixed Hodge structure account, §5.2](https://webusers.imj-prg.fr/~fouad.elzein/Hodge.pdf#page=274).

The class therefore stays Hodge. Infinitesimal variation gives $Pfg=0$ in $R$ for every $g$. Equivalently differentiate the periods against forms of pole order $n/2$ with numerators of degree $M-d$. Their first derivatives test $Pfg$ against all of $R_{M-d}$. Multiplying all $g$ by all those numerators spans $R_{M-k}$, so perfect pairing gives $Pf=0$. In particular **every such supporting equation lies in the period ideal**. Membership alone need not suffice.

For the sixfold with $m\ge2$ we have $M=8(m-1)\ge 2m$. The four pairs $G_{2j}\pm iG_{2j+1}$ give the complete intersection in the handoff. Its primitive class is $\gamma/2$. The period ideal is exactly $(G_0,\ldots,G_7)$ by the complete intersection formula above, since all partials of $F$ are already in it. The [complete intersection residue formula of Villaflor Loyola](https://arxiv.org/pdf/1812.03964#page=1) also gives $P$ proportional to $\det\operatorname{Jac}(G)$, with the comparison convention specified there. One can check the annihilator independently. The adjugate applied to $\partial F=2\,\operatorname{Jac}(G)^\top G$ gives the containment. Any further kernel of multiplication by the determinant from $S/(G)$ would contain its socle, generated by that determinant. Its square is nonzero in $R$ by the nonzero self-pairing. This proves equality.

Thus $k\ge m$, and equality leaves precisely the linear system $W=\langle G_i\rangle$. For $m=1$ the linear system is simply that of all hyperplanes. The next step treats this case too.

### What the period ideal misses

If $\phi^*\delta$ is supported over a hyperplane $H_c$ on $Q$, push forward by $\phi$. Then $m^7\delta$ is supported on $Q\cap H_c$. A smooth hyperplane section cannot work. Weak Lefschetz and Gysin put its image in the hyperplane summand, disjoint from nonzero primitive classes. A tangent hyperplane, in contrast, contains maximal planes from both rulings through the point of tangency. Pull them back and take their difference. Tangency means $\sum c_i^2=0$. This proves the claim and constructs cycles of the right class on the original sixfold. There is still a choice of planes. Exchanging the rulings negates the class with no change in the space of available supports.

**Blind use.** Starting with $F$ and the rationally marked class, compute the first nonzero space of equations in the period ideal. Test degree $m$, dimension eight, and absence of common projective zeros. Try to write $F$ as a nondegenerate quadratic form in this space. The form is unique if it exists since the ambient map to $\mathbb P^7$ is surjective, so no quadratic relation is possible. Its inverse form defines the dual quadric of supporting equations. Even without knowing which class was supplied, the degree-$M$ quotient of $S/(W)$ is one-dimensional since $W$ is a regular sequence. Perfect pairing therefore leaves only one primitive line killed by $W$. Recover the signed multiple by comparing with a normalized nonzero pairing. A frame for $W$ and a choice of ruling require additional data. This is a way of discovering the geometric model without a branch dictionary. A failure at any of the tests rejects this particular construction.

### Two geometries at identical degree

On the Fermat example $G_i=x_i^m$ the pencil $x_0=\lambda x_1$ has $2m$ singular cones. A product of fewer than $m$ linear members cannot support $\gamma$. At $m$ members the only possibilities are the two halves $\lambda^m=\pm i$, since their product must be an isotropic linear combination of $x_0^m,x_1^m$. Both work.

Yet choose $c=(1,1,1,1,1,1,1,i\sqrt7)$. The same minimum section degree admits **one irreducible divisor with $m^7$ ordinary double points**. Indeed gradient dependence forces $x_i^m$ proportional to $c_i$ on the active coordinates. No nonempty proper subcollection of the $c_i^2$ sums to zero. Hence all coordinates are active. The singular points are exactly the $m^7$ preimages of $[c]$, and the power map is étale there. The tangent quadric section has an ordinary double point. The five-dimensional complete intersection is connected by its Koszul resolution, Cohen–Macaulay and smooth in codimension one, hence normal and irreducible. At $m=2$, two cones and one 128-node divisor realize the same support degree. This gives a test for a metric on realizations that distinguishes equation degree, singularity type, number of components and date of choosing a branch.

## 2. How much does a single pencil see?

This also gives an independent route to the exact component count without any search over equations. Put $d=2m$, and let $Y$ be the Fermat fourfold on the last six coordinates. Write $V=H^4_{\rm prim}(Y,\mathbb Q)$. For each of the $d$ cones let $C_\lambda:V\to H^6_{\rm prim}(X,\mathbb Q)$ pull back along the projective-line bundle resolving it and then push to $X$. The hyperplane component vanishes by pairing with $h^3$. For distinct $\lambda,\mu$ their images pair by the form of $Y$, since the cones meet transversely along $Y$ away from their vertices. Also $\sum_\lambda C_\lambda=0$ on $V$. The sum is invariant under scaling $x_0$ by $\mu_d$, and the quotient by that finite group is $\mathbb P^6$, with no primitive middle part. Thus the Gram form is
\[
                            (J-dI)\otimes Q_Y .
\]
Here $J$ is the all-ones matrix. The only kernel is the common diagonal. The cone's middle homology is obtained from $H_4(Y)$ by removing the vertex and applying the Thom isomorphism. The missing ambient class contributes only a hyperplane cube. Mayer–Vietoris gives surjectivity from components for a finite union in this pencil since each new intersection is $Y$ with $H_5(Y)=0$. Smooth members add only an ambient term.

For a primitive input $\alpha$ define $r_\lambda$ by $(r_\lambda,v)_Y=(\alpha,C_\lambda(v))_X$. First verify
\[
          \alpha=-d^{-1}\sum_\lambda C_\lambda(r_\lambda).
\]
If it fails, this entire pencil is insufficient. If it holds, the smallest number of cones needed is $d$ minus the largest multiplicity of a repeated vector $r_\lambda$, since one may subtract exactly one common vector. For $\gamma$ the two values are $\pm m$ times the analogous fourfold branch difference. A receiver must recover an entire vector on the lower-dimensional variety. Its normalizing coefficient alone can be misleading.

A simpler independent certificate uses the three-planes $P_\lambda$ over a fixed residual two-plane. Each omitted pair $\lambda,\mu$ has the same restriction of its two plane classes on every retained member, by transverse intersection along the residual plane. All such restrictions agree on the union since $H^5(Y)=0$. But the pairings with $\gamma$ are opposite, of magnitude $m^3$, whenever $\lambda^m$ and $\mu^m$ differ. This follows by transitivity among the $m^4$ planes in $Z_+$ and the total pairing $-m^7$, then by flipping one coordinate. The incompatible omissions form $K_{m,m}$. Its minimum vertex covers are exactly the two halves. This is a geometric origin for a decision problem from the search line.

## 3. Two normalization tests

### Integral divisibility in Betti cohomology

In the chart $x_0=1$, take the simplex $x_j=e^{\pi i/(2m)}t_j$, $t_j\ge0$, $\sum_{j=1}^7t_j^{2m}=1$. Apply $\prod_{j=1}^7(1-\tau_j)$, where $\tau_j$ multiplies the $j$th coordinate by a fixed primitive $2m$th root. Each face cancels, giving a closed integral chain. The power map sends the signed orthants once onto the sphere $y_j=i u_j$, $\sum u_j^2=1$. The alternating signs correct the orientation of the reflected orthants. This sphere meets $L_+$ transversely at the single point $u_1=1$, all other $u_j=0$. The three remaining complex linear equations have independent real and imaginary parts on its tangent space. The hyperplane bundle is trivial in the affine chart. Thus $\gamma=2[Z_+]-m^3 h^3$ pairs with the chain by $\pm2$. Summing the entire preimage would lose this normalization.

Together with the pairing of magnitude $m^3$ against a three-plane and the displayed branch identity, this gives the **largest integral divisor of the Betti class** as $\gcd(2,m^3)$, one for odd $m$, two for even $m$. The smooth basepoint-free tuples form a connected nonempty Zariski open set in the complex coefficient space. The universal pullback of $\delta$ transports the class integrally, so the value persists throughout the family. Cohomological primitivity for the Lefschetz operator and indivisibility in the integral lattice measure different things. No conclusion about divisibility in a Chow group follows from the chain alone.

### The graded sheaf sign

Use the handoff's order of the eight variables. On the quadric let $E_A$ be the cokernel of $A:\mathcal O(-1)^8\to\mathcal O^8$, and similarly $E_B$. Compare the Clifford representation on $\Lambda^\bullet\mathbb C^4$ with operator $\sum(f_j\wedge_j+g_j\iota_j)$. Wedges and contractions generate the full matrix algebra. The ordered volume operator acts there by parity, as each coordinate pair contributes $i(1-2N_j)$ for occupation $N_j$. Thus the upper block of the handoff, where the volume acts as $-I$, is odd. The map $A$ goes from even to odd.

On $L_+$, $f=0$ and the map is contraction by the four coordinates $g$. Put $K=\Omega^1_{\mathbb P^3}(1)$, the kernel of evaluation by $g$. Taking the quotient by the exterior powers of $K$ gives
\[
 E_A|_{L_+}=\mathcal O(1)\oplus K^\vee,\qquad
 E_B|_{L_+}=K(1)\oplus\mathcal O.
\]
Their third Chern characters integrate to $1/3,-2/3$. Interchanging one coordinate pair's $f,g$ changes grading and exchanges rulings. Since the two planes are dual under the cross pairing this predicts
\[
 \operatorname{ch}_3(\phi^*E_A)=-m^3h^3/6-\gamma/2,\qquad
 \operatorname{ch}_3(\phi^*E_B)=-m^3h^3/6+\gamma/2.
\]
The corresponding third Chern classes are $2[Z_-]$ and $2[Z_+]$. These formulas give a geometric check on the comparison, before using any printed residue scalar. They depend on the indicated grading and untwisted targets. Nonassociativity is unnecessary for this part. The separate octonion experiment should ask which changes of frame still come from preserving the multiplication, the distinguished unit and the actual triality labels. Continuous scalar phase corrections in a complex Hermitian transport experiment need not preserve this bilinear factorization.

## 4. Degree 33 with the scroll hidden

Keep the [Theory 146 character](README.md#historical-sources) $a=(19,7,13,10,28,22)$ and the entire 20-character rational orbit. An eigendirection in a complex polynomial basis is not a specified rational Betti vector. [Favero and Kelly v2, §4.3](https://arxiv.org/pdf/2609.12759v2#page=25) reports the algebraicity result on this fourfold. The task here is how far the inverse search gets before seeing the solution. A check of v2 shows that [the historical variable issue](README.md#historical-sources) is still visible. Equation (4.1) ends in $x_3^3$, whereas the displayed map in (4.4) uses $y_5=x_5^{11}$. Use $y_5^3$ in the target variables for the independent pullback test. This observation does not audit every normalization in the revised paper.

**Reject coordinate cone pencils.** The scaling $(x_i,x_j)\mapsto(\zeta x_i,\zeta x_j)$ for $\zeta^{33}=1$ fixes each cone in the corresponding pencil and acts along ruling fibers, leaving its homological contribution invariant. The same cone and Mayer–Vietoris argument now uses the residual surface with vanishing third homology. Smooth members contribute only the ambient class. Thus the sum of character entries at $i,j$ would have to vanish modulo 33. No pair does, and multiplying by a unit leaves the failure intact. This rules out any single coordinate pencil even if all its singular members are used. It does not exclude other singular divisors.

### A stronger lower bound to challenge

Here is a preliminary argument for a minimum of **at least 21** in section degree for any divisor supporting a single nonzero rational class confined to this orbit. It includes arbitrary mixtures of coordinates. It does not price an individual complex eigenvector. The support test of §1 applies with $M=93$ and $d=33$.

Write $a(t)$ for the six least positive residues after multiplication by a unit $t$ modulo 33. Each sums to 99. All 20 components of the class are nonzero by rationality and transitivity of the conjugate projectors. In the Jacobian algebra with relations $x_i^{32}=0$, the corresponding monomials have exponents $a(t)-\mathbf 1$. For a form of degree $k\le20$, the surviving products from two different character monomials cannot cancel. Indeed a common multiple requires at least $\frac12\|a(t)-a(u)\|_1$ extra degree.

* If $11\mid t-u$, all six differences have magnitude at least 11.
* If $3\mid t-u$ and $11\nmid t-u$, the first five differences divided by three give all five nonzero classes modulo 11 up to sign. Their absolute sum before division is at least 45.
* If $t-u$ is a unit, the first five residues up to a common negation and permutation are $\{7,10,13,19,28\}$ or $\{1,4,16,25,31\}$. This follows by reduction modulo 3 and the two square classes modulo 11. The sums of least absolute residues are 49 and 31. The last difference adds at least 11.

Thus every term $x^b$ in a candidate equation must annihilate every character monomial individually. Equivalently for every unit $t$ some $b_i\ge a_i(t)$, after replacing $t$ by $-t$. Here use indices $0,\ldots,5$. If $b_5\ge11$, it is below 22, so at least ten units still require covering and $\sum_{i<5}b_i\le9$. Each of the first five coordinates covers at most $b_i$ units. If $b_5<11$, it covers none. Give weight two to each unit except those that are 1 modulo 3 and nonsquare modulo 11, which get weight zero. Total weight is 30. For any of the first five coordinates the thresholds at positive weight are
\[
           2,5,7,8,10,13,14,17,19,20,23,26,28,29,32 .
\]
Indeed each of those five coefficients is 1 modulo 3 and nonsquare modulo 11. Each prefix of the list has total weight at most its final threshold. Hence all terms require degree at least 30 in this second case, again impossible. This proves the claimed obstruction through degree 20 under the stated rationality hypothesis. At larger degrees the possibility of cancellation must be reconsidered. A support for an entire orbit is a different demand from a support for one rational vector.

### The character forces a different chart

Restrict the inverse search to an invertible six-monomial homogeneous polynomial in six variables. Use rows of $W$ for the exponent vectors, and require the monomial substitution matrix $B=33W^{-1}$ to be integral, allowing negative exponents on the torus. For residue character transport from a target exponent-plus-one row $b$, the required congruence is $a\equiv bB\bmod 33$. Thus $aW=0\bmod33$.

Every entry of $a$ is 1 modulo 3. Every nonzero column must therefore have sum a positive multiple of three. The common row degree is at least three, and equality forces each column sum to be three. The nonnegative triples of weight zero modulo 33 are exactly
\[
             2e_j+e_{j-1}\quad(0\le j<5,\ \text{indices modulo five}),\qquad 3e_5.
\]
To see this, the repeated-index choices follow by looking up $-2a_j$. The sums of two distinct entries among the first five are $26,32,29,47,20,17,35,23,41,38$, none equal to $11$ or $44$ as required for a triple with 22. Among three distinct entries of the first five the sum lies between 30 and 60 and none equals 33, also seen by taking complements in the total 77. Invertibility forces all six columns once. Up to permutation of the target variables this recovers
\[
             \sum_{j=0}^4 y_j^2y_{(j+1)\bmod 5}+y_5^3.
\]
The matrix contains a five-cycle block $2I+P$, with $(2I+P)^{-1}=(16I-8P+4P^2-2P^3+P^4)/33$, and a last entry 3. Thus the map is indeed integral on exponents. The vector $aW/33=(2,1,1,1,2,2)$ gives the cubic coefficient $y_0y_4y_5$ after subtracting one. The full residue pullback must retain the [Theory 146 scalar](README.md#historical-sources) $33^4$. This recovers the intermediate chart within a declared model. It has not recovered an actual surface.

**Next blind trial.** On the recovered cubic $K(y)+w^3$, seek hyperplane sections $w=L(y)$ with multiple singular points by examining the polar fibers $\nabla K=-3L^2\nabla L$. Include vertical hyperplanes as a separate case. Test for linear determinantal presentations of the resulting cubic threefolds, then for a surface from the two-row minors. Check scheme dimension, containment and the projected coefficient before comparing against the source scrolls. A known rational cycle with nonzero exceptional component can yield the full rational orbit by the orbit projector and translates, since the first character entry has order 33. For pullback, use the closure of the torus graph as a correspondence. Cycle corrections supported in a coordinate hyperplane of the Fermat source are fixed by scaling that missing coordinate and vanish under the exceptional projector. This does not certify the interior coefficient or the actual graph correspondence by itself.

## 5. What to discuss before implementing

1. **Keep the three prices separate.** A support's section degree, the number of its components and the number of marked choices required to realize a particular cycle are all visible in the same example. Use the fixed quadric first. Choose a point of the dual quadric before the sign is revealed. Require both possible signed answers later, then ask for one marked ruling through an orientation-changing loop. Omission of the ruling preserves the support and can reverse the class. Varying the chart by a determinant-negative orthogonal map changes the sign, while its quadratic tensor and the supporting locus are unchanged. Compare a loop in a space of unmarked charts with parallel transport on a fixed $X$, where a constant cohomology class cannot change by itself.
2. **Make the return to topology quantitative.** The $m^7$ nodes in the irreducible support give local vanishing-cycle readings. Determine the image of the sum of their local groups in global cohomology before counting independent observations. Compare the trace to the one-node quadric and to the reducible pencil. Transport both chain and form as in [Theory 329](README.md#historical-sources) and [Theory 331](README.md#historical-sources). A count of nodes is not a rank calculation. For cobordism, start by constructing a valid double-point degeneration. A union of the pencil cones has a common fourfold intersection, so one cannot simply declare an arbitrary many-component union to be a normal-crossings test.
3. **Test which implementation supplies the missing orientation.** Compare an ordinary trace, the graded Clifford trace, the exterior model and a fixed product circuit before erasing a block. Their fully evaluated product is already forced by correctness. Price which intermediate conveys the ruling sign at the first required date. Use the [LIV readback distinction](../campaign54_hodge.md) to compare a constructed generator with an integral measurement of it.
4. **Hold out degree 33.** Give the observer the equation, normalized input and declared search class, hiding the lower-degree chart as well as the scroll. First demand a proof that easy supports fail. Then attempt to reconstruct the cubic, the surface and the correspondence in that order. Compare a single vector with a simultaneous realization of its rational orbit. Treat historical 440–442 results as separate until the missing inputs identified in the handoff are recovered.

The key question for GoC is whether the support parameter space can itself be reconstructed from the observations and then serve as a new subject of study. In the first family that space is a quadric with two rulings. In the second example the known character points to a different variety and a new geometric search. Whether these two reductions belong to a larger common procedure remains open.
