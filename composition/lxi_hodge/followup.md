# Geometry of algebraic realization — periods, supports and monodromy

Follow-up to the [original handoff](handoff.md) and the [main discussion](discussion.md). Prepared for the main thread as a mathematical review. The computations below use exact integers. The geometric deductions are arguments for independent review. There is no claim of priority, formal verification or a solution of the rational Hodge conjecture.

## 1. What changes after the review

**Ask which geometry can be recovered from a class before supplying a cycle.** The most useful output of the sixfold example is the parameter space of all cheapest supports. One can recover its defining quadric by measuring second derivatives of periods. A separate loop measurement distinguishes the two signs that the quadric forgets.

| Question | Finding | Status |
|---|---|---|
| What is the least section degree for the sixfold class? | $m$, with all optimal equations parametrized by a smooth dual quadric | Main discussion, proof reviewed |
| How much local differential information recovers that quadric? | For $m\ge2$, first variation gives eight coordinates and second variation recovers the quadratic form up to scale | Deduction in §3 |
| Do all derivative tests together force support? | A smooth divisor on a Fermat variety passes all orders for a nonzero primitive class | Counterexample in §4 |
| What global observation detects support? | The fixed vectors of the full family $F+fg$ are exactly the supported classes under the hypotheses in §4 | Argument using global invariant cycles, priority for review |
| What does one rational vector in the degree-33 orbit require? | Section degree at least **29** | First variation and a replayable finite elimination |
| What does one divisor supporting the entire orbit require? | Proposed lower bound **33** | Second variation and a finite certificate. Audit the residue step independently |
| What happens in degree 29 for one vector? | Fifteen monomials outside the common annihilator survive the elimination | Open weighted compatibility problem |

The last two lower bounds concern different demands. They establish neither an exact minimum nor a strict gap between the minima. The original degree-21 argument remains a useful short, computation-free baseline.

**Correction to §1 of the main discussion.** At $m=2$, the irreducible support with $m^7$ ordinary double points has **128 nodes**. The comparison with two cones at the same section degree still holds.

## 2. Input, support and the first variation

Work over $\mathbb C$ with rational Betti coefficients. Let $X=V(F)\subset\mathbb P^{n+1}$ be smooth, of even dimension $n=2p>0$ and degree $d$. Take a nonzero primitive rational $(p,p)$ class $\alpha$, with the Betti–de Rham comparison specified. A support means a closed algebraic set $D$ such that $\alpha|_{X\setminus D}=0$. A section of $\mathcal O_X(k)$ has section degree $k$. We use $D=V_X(f)_{\mathrm{red}}$ for a nonzero section of positive degree. Multiplicities in an equation can affect a deformation test even when the underlying support is unchanged.

Keep four outputs separate.

1. An equation passing derivative tests.
2. A support certified by restriction, homology or global transport.
3. A rational algebraic cycle of the requested class, including coefficients and comparison.
4. A choice of that cycle that can be transported as the context changes.

For $(2,2)$, finding a divisor support suffices for algebraicity by resolution, rational Hodge splitting and Lefschetz $(1,1)$. For $(3,3)$ it generally leaves a $(2,2)$ problem on a resolution. Rational coefficients do not require individual subvarieties to be defined over $\mathbb Q$. Keep the [Theory 125 certificate](README.md#historical-sources) as the final test.

Write $S=\mathbb C[x_0,\dots,x_{n+1}]$, $R=S/(\partial F)$, $M=(p+1)(d-2)$ and let $P\in R_M$ represent the class. The socle degree is $2M$. For $1\le k\le d\le M$, the support lemma of the main discussion gives

\[
                    D\text{ supports }\alpha\quad\Longrightarrow\quad Pf=0\text{ in }R.
\]

Indeed the family $F+tf g$ fixes $D$ pointwise for each $g\in S_{d-k}$. Localization and duality lift the Poincaré dual of $\alpha$ to $H_n(D)$. Under a local smooth trivialization the inclusions of $D$ are homotopic, so their kernels agree. The image is the same Hodge quotient of the fixed mixed Hodge structure by strictness, with the usual duality twist. This explains why the transported class stays Hodge even for singular $D$. Differentiating the periods tests $Pfg$ against all numerators of degree $M-d$. Their products with $g$ span degree $M-k$, so perfect pairing gives the assertion.

[Movasati–Sertöz, §2](https://arxiv.org/pdf/1908.03221) give the period-ideal construction. [Villaflor Loyola](https://arxiv.org/pdf/1812.03964) gives the complete-intersection residue and tangent-space calculations. The passage from a possibly singular support to a fixed Hodge quotient is an important additional step in this application.

## 3. Recovering a quadratic geometry from second derivatives

Let $n=6$, $F=q(G)=\sum_{i=0}^7G_i^2$, with $\deg G_i=m$, no common projective zero, and $X$ smooth. The degree-$m$ map to projective space restricts to a finite flat map $\phi:X\to Q^6$ of degree $m^7$. Let $\gamma=\phi^*([L_+]-[L_-])$, where the two maximal three-planes represent opposite rulings. Then $\int_X\gamma^2=-2m^7$.

The complete-intersection computation in the main discussion gives the inverse image of $\operatorname{Ann}_R(P)$ in $S$ as $(G_0,\ldots,G_7)$. For $m\ge2$, the first possible degree is $m$ and the candidate space is $W=\langle G_i\rangle$. Write $f=c\cdot G\in W$.

### A second-order identity

Let $\mathcal P$ be a vector of local holomorphic Hodge equations in the affine coefficient space, obtained by pairing the flat continuation of $\gamma$ with a frame of the required Hodge filtration. Take $\mathcal P(F)=0$. For fixed $g\in S_m$ compare the curves

\[
 F+tfg,\qquad
 q(G+\tfrac t2 c g)=F+tfg+\tfrac{t^2}{4}q(c)g^2 .
\]

The second curve carries the pulled-back ruling difference throughout a small disk. Its relative cycle class is the flat continuation of $\gamma$. Differentiate twice at zero to obtain

\[
 \boxed{D^2\mathcal P_F(fg,fg)=-\tfrac12 q(c)\,D\mathcal P_F(g^2).}
\]

The affine coordinates matter here. This measures a straight line in the space of equations. A change of filtration frame multiplies the second derivative on these tangent directions by the frame change at zero because the constant and first terms vanish.

There exists a single $g$ with $D\mathcal P_F(g^2)\ne0$. Indeed $S/(G)$ is an Artinian complete intersection with socle degree $8(m-1)\ge 2m$. Its degree-$2m$ part is nonzero. Products of degree-$m$ forms span $S_{2m}$, and polarization expresses these products as linear combinations of squares. Some square survives modulo $(G)$, hence $Pg^2\ne0$, which the first derivative detects by perfect pairing. On the Fermat model at $m=2$ one needs a **sum** such as $g=x_0x_1+x_2x_3$. Its square reduces to $2x_0x_1x_2x_3$ modulo the coordinate squares.

For that one calibrated $g$, the second derivative vanishes exactly for $q(c)=0$. Any genuine support must pass this test. Conversely a tangent hyperplane to $Q$ contains a plane from each ruling through its tangency point. Pulling them back supplies the signed cycle. Thus the vanishing locus is exactly the optimal support locus in this family.

### An inverse experiment

Start with $F$ and the marked class. Recover $W$ from the first nonzero degree of the period ideal. Choose a basis of $W$ and one nonzero scalar component of $D\mathcal P_F(g^2)$. Evaluate the corresponding second derivative on the eight basis elements and their 28 pairwise sums. Polarization reconstructs the symmetric form in those coordinates up to scale. This is a sufficient panel of 36 readings. Its minimality has not been established. In a general basis, if $F=G^\top A G$, the recovered form on equation coefficients is proportional to $A^{-1}$.

Validate by independently expressing $F$ in $\operatorname{Sym}^2 W$, checking basepoint freeness and nondegeneracy, and pulling back actual planes. Test a nonisotropic candidate as a negative control. For $m=1$ all smooth quadrics stay of the same Hodge type and the derivative argument degenerates. The geometric tangency and pushforward argument still works.

**GoC interpretation.** First variation finds a linear space of candidate equations. Second variation supplies a metric in the sense of a nondegenerate complex bilinear form. Its null locus gives incidence geometry. The sign of $\gamma$ survives in the marked periods and disappears from their zero loci. This gives a precise test for which context supplies each distinction.

## 4. What all derivative orders forget, and how loops repair it

For fixed $k\le d$ define $\mathcal S_k^{(r)}(\alpha)$ to be the projective equations $[f]$ for which the Taylor coefficients of $\mathcal P(F+tfg)$ through order $r$ vanish for every $g\in S_{d-k}$. Use the actual section, with $f$ taken modulo $F$ at $k=d$. Adding a multiple of $F$ at $k=d$ merely reparametrizes the same pencil locally. The sets descend with $r$. Polarization tests all mixed derivatives in the indicated directions. Their intersection means that the flat class stays Hodge locally throughout this family, by analyticity. For fixed input the descending algebraic conditions stabilize by Noetherianity. This gives no effective stopping bound.

### A counterexample at every order

Use the Fermat sixfold of §3 with $m\ge2$ and $d=2m$. Let
\[
 F=\sum x_i^d,\qquad f=\sum \lambda_i x_i^d
\]
with distinct nonzero $\lambda_i$. Here $k=d$, so the multiplier is a scalar. The pencil $F+tf$ is locally trivialized by multiplying each coordinate by a chosen analytic $d$th root of $1+t\lambda_i$. Every Hodge class passes every Taylor test. But $V_X(f)$ is smooth. Proportional gradients would force all active coordinates to have the same $\lambda_i$, and a point of $X$ requires at least two active coordinates. A smooth ample divisor cannot support a nonzero primitive middle class by weak Lefschetz and Gysin.

A loop around just one $-1/\lambda_i$ multiplies the corresponding coordinate by a primitive $d$th root or its inverse. After taking $m$th powers this negates one quadric coordinate. The reflection exchanges the rulings and sends $\gamma$ to $-\gamma$. This is an explicit **one-bit loss** for the pair $\{\gamma,-\gamma\}$. Every local derivative test accepts both. A single marked loop detects the obstruction. The underlying family actually moves, unlike a change of frame on a fixed marked variety.

### Proposed general criterion for review

For smooth $X=V(F)$ as in §2, $1\le k\le d$, and a proper divisor section $f$, put
\[
 A=S_{d-k},\qquad B=\{g\in A:V(F+fg)\text{ is a smooth degree-}d\text{ hypersurface}\}.
\]
Use the entire connected smooth locus containing $0$ in this affine parameter space. It is a nonempty Zariski open set. Denote the middle monodromy representation by $\rho_f$. Then the following identity should hold over $\mathbb Q$ for all middle classes, independently of their Hodge type.
\[
 \boxed{
 \ker[H^n(X)\longrightarrow H^n(X\setminus D)]
       =H^n(X)^{\rho_f(\pi_1(B,0))}.}
\]

**Forward implication.** The image of $H_n(D)$ in each smooth fiber is generated by the same cycles transported around the family. Each image vector is fixed. Apply localization and Poincaré duality.

**Reverse implication.** Consider the incidence variety
\[
 T=\{(x,g)\in\mathbb P^{n+1}\times A:F(x)+f(x)g(x)=0\}.
\]
Over $B$ it is the smooth projective family. Over $U=\mathbb P^{n+1}\setminus V(f)$ its projection to $U$ is a Zariski locally trivial affine bundle. Indeed evaluation of $S_{d-k}$ is surjective at every point, and the equation there is one affine constraint. This includes rank zero when $k=d$.

Take a smooth projective compactification of the total space over $B$ that also retains $T|_U$ as an open set. To see the required compatibility, take the union of the two smooth opens in $T$. Their intersection is dense in both. The affine bundle is irreducible, and the smooth family over $B$ has connected smooth hypersurface fibers. Compactify this smooth union and resolve away from it. The [global invariant cycle theorem, Charles–Schnell, Theorem 33](https://arxiv.org/pdf/1101.3647#page=21) lifts an invariant vector to a degree-$n$ class on the compactification.

Restrict that lift to $T|_U$. The affine bundle identifies its degree-$n$ cohomology with $H^n(U)$, compatibly with mixed Hodge structures. The image of a smooth projective source in degree $n$ lies in $W_n H^n(U)$. By the [lowest-weight description for a smooth open variety](https://arxiv.org/pdf/0708.0130#page=1), this is the image of $H^n(\mathbb P^{n+1})$. That image is zero. Indeed $f$ trivializes $\mathcal O(k)$ on $U$, so $h|_U=0$ rationally, and $n>0$. Thus the lift restricts to zero on $T|_U$, hence on $X\setminus D$ at $g=0$. This proves the claimed implication.

**Scope and audit.** Check the two-open compactification, the lowest-weight step and the use of the full smooth parameter locus independently. The argument does not assume that $D$ is smooth. It also explains why working on a small disk or passing to a cover that kills the sign can change the answer. A pencil chosen inside the family when $k<d$ has extra fixed base points in general. Prove a monodromy surjection or an equivalent fixed-space statement before replacing the full family by that pencil.

### A more focused open question

For a primitive rational $(p,p)$ class passing all orders, analytic continuation on the universal cover keeps every monodromy translate of the class of type $(p,p)$ at the original fiber. Their rational span is monodromy stable. The primitive polarization is definite there up to sign, and the integral cohomology lattice modulo torsion cuts out a full lattice in this rational span. Its isometry group is finite. Thus the remaining obstruction for such a class is a **finite monodromy orbit**. Support asks whether the orbit is a singleton.

Can one bound or compute this finite action directly from the equation and the marked class? For $k<d$, under which hypotheses is every finite orbit already fixed? What is the least collection of loops that decides support on a given rational subspace? Test the hypotheses of [Otwinowska–Saito on monodromy with a fixed subvariety](https://arxiv.org/abs/math/0404469) before invoking an irreducibility theorem. Here the base locus and its degrees vary with the search.

This puts the recovery problem into the language of the braid, exchange and search lines. The exact support criterion still needs a candidate $f$. It supplies neither a universal degree bound nor a general cycle producer. For $k>d$, the displayed family has no nonzero polynomial multipliers and the argument does not apply.

## 5. Degree 33 — the difference between one vector and a common support

Use the Fermat fourfold $X=V(\sum_{i=0}^5x_i^{33})$ and the [Theory 146 character](README.md#historical-sources)
\[
 a=(19,7,13,10,28,22),\qquad a(t)=t a\bmod33,\quad t\in(\mathbb Z/33)^\times .
\]
Use least positive residues. There are twenty distinct characters, all of sum 99. The Jacobian algebra has relations $x_i^{32}=0$. A nonzero rational class confined to this orbit has
\[
 P=\sum_t c_t x^{a(t)-\mathbf1}\in R_{93},\qquad c_t\ne0\text{ for every }t.
\]
Indeed the character projectors are Galois conjugate on rational Betti cohomology. The coefficients in the residue basis need not agree or be rational. A single complex eigendirection has a different cost.

### 5.1 Common monomial annihilators

A monomial $x^b$ kills every summand iff for each unit $t$ there is some $i$ with $b_i\ge a_i(t)$, after replacing $t$ by $-t$. The last coordinate of $a(t)$ is either 11 or 22. Hence $x_5^{22}$ kills everything. For $b_5<22$, exhaustive threshold covering reduces to the following small counts on five coordinates. The budget is the sum of those five exponents.

| Fixed last exponent | Five-coordinate budget | Number of covers |
|---:|---:|---:|
| 0 | 31 | 0 |
| 0 | 32 | 15 |
| 11 | 21 | 0 |

For $0\le b_5<11$ the last coordinate covers nothing. For $11\le b_5<22$ it covers exactly the same ten units. Increasing any exponent preserves coverage, so the table exhausts all degrees through 32. The fifteen new monomials at 32 have last exponent zero and are cyclic rotations on the first five coordinates of
\[
 (32,0,0,0,0),\quad (29,1,0,0,2),\quad (28,2,0,0,2).
\]
Here the equations live in the polynomial ring, so even the terms $x_i^{32}$ must be retained for later derivatives.

### 5.2 One rational class — a lower bound of 29

The minimum half-$\ell^1$ distance between two characters is 21. Beyond that point products may collide, but every surviving output must admit cancellation. Use shifted row index $z=b+a(t)$, so an output survives precisely when every $z_i\le32$.

For a pair of distinct characters $v,w$, list all rows
\[
 z=\max(v,w)+e,\quad e\ge0,\quad |z|=99+k,\quad z_i\le32 .
\]
They exhaust rows with at least two possible contributors in degree $k$. Collect the corresponding monomial columns $b$. Columns with a surviving product and no collision cannot occur. For the collected columns rebuild **all** their surviving rows, including singleton rows. Remove every column that is the sole contributor to any row, then repeat. Its coefficient in $f$ is forced to vanish because the matching $c_t$ is nonzero. Common annihilators never enter a surviving row.

| Degree | Distinct collision rows | Columns initially collected | After one round | Stable columns |
|---:|---:|---:|---:|---:|
| 28 | 17,430 | 9,240 | 110 | 0 |
| 29 | 27,900 | 15,585 | 340 | 15 |

In degree 28 this proves that the polynomial inverse image of the kernel is exactly $x_5^{22}S_6$. The statement descends to smaller degrees by multiplying any putative lower-degree equation by a suitable power of $x_0$. A minimum supporting equation divisible by $x_5^{22}$ is impossible, since removing one $x_5$ leaves the same zero set at lower degree. Thus a divisor supporting this individual class has section degree at least **29**.

The fifteen surviving degree-29 monomials form five connected triples of columns under sharing a row. One triple has exponent vectors
\[
 (0,2,8,0,8,11),\quad(1,18,0,4,6,0),\quad(4,0,9,16,0,0).
\]
The remaining triples come from rotating the first five positions. The residual system has 25 two-term and 15 three-term rows. With unknowns $A,B,C$ in the displayed order, two rows read $A c_{17}+B c_{10}=0$ and $A c_{23}+B c_{16}+C c_{28}=0$. Determine the rank with the actual comparison coefficients. Preserve the free term $x_5^{22}S_7$ in any second-order test. The two sets of fifteen at degrees 29 and 32 are different objects.

### 5.3 One common divisor — proposed lower bound of 33

Now require a single $D$ supporting the whole rational orbit. After complexification each character is supported individually. Every term of $f$ must be a common monomial annihilator. Through degree 31 the result follows from §5.1. In degree 32 write
\[
 f=x_5^{22}q_{10}+\sum_{b\in L}u_bx^b
\]
where $L$ is the degree-32 list above, padded by a final zero.

**Second derivative.** Fix one character $v=a(t)$. A pole-two test form has numerator of degree $2\cdot33-6=60$. Differentiate twice along $F+sfg$ with $g$ linear. Polarization in $g$ and variation of the numerator span every $x^h$ of degree 62 multiplying $f^2$ at pole four. Reducing one pole via $\partial_jF=33x_j^{32}$ and pairing with $x^{v-\mathbf1}$ gives the necessary equation
\[
 \sum_{j=0}^5(33-v_j)\,[x^{32\mathbf1-v+33e_j-h}]f^2=0,\qquad |h|=62 .
\]
Negative exponents give zero. In detail the complementary pole-three exponent is $32\mathbf1-v$. A contributing pole-four monomial therefore has that exponent plus $33e_j$. After factoring out $x_j^{32}$, differentiation contributes $33-v_j$ and the pole reduction gives a common factor $1/(3\cdot33)$. A term with two coordinates at least 32 cannot contribute after one reduction. Lower poles pair trivially with the middle class. See [Lairez–Sertöz on Griffiths–Dwork reduction](https://archive.mpim-bonn.mpg.de/id/eprint/1781/1/preprint_2020_63.pdf#page=10). Independent review should check the varying test forms, pole filtration and the comparison convention.

**Isolation of each square.** For $b\in L$ let $i$ be its largest coordinate. Choose $v$ so that $h=32\mathbf1-v+33e_i-2b\ge0$. For the three seed vectors one may respectively use $(1,16,25,4,31,22)$, $(5,14,26,20,23,11)$ and the same latter vector. The finite check below tests existence for every rotation.

Every queried term in this equation is congruent to $2b$ modulo 33 in all coordinates. The only ordered pair in $L^2$ summing to that residue is $(b,b)$. Terms involving $q_{10}$ would have last exponent in $[22,32]$ or $[44,64]$, excluding the possible queried values 0 and 33. Only the $j=i$ term remains, giving $(33-v_i)u_b^2=0$. Thus every $u_b=0$. The same repeated-factor argument eliminates degree 32.

This would prove the common-support lower bound **33**. A degree-33 equation still requires real geometric verification. The diagonal pencil in §4 is a warning that even all derivatives can accept a false candidate at exactly this degree.

## 6. Connecting the experiments to the recurring lines

### Singularity geometry, Green measurements and cobordism

On $X_m$ with $G_i=x_i^m$, an explicit path through the optimal support locus is
\[
 c(s)=(1,i\sqrt{1+6s^2},s,s,s,s,s,s),\quad 0\le s\le1.
\]
It is isotropic. At $s=0$ it gives $m$ cones over the common Fermat fourfold on the last six coordinates. At $s=1$ it gives the discussion's all-active example up to permutation. For $s>0$ the squared entries have one negative value balancing all positive entries, so no nonempty proper subset sums to zero. Gradient dependence forces $[x_0^m:\cdots:x_7^m]=[c(s)]$. The power map is étale there. Each of the $m^7$ preimages is an ordinary double point. The complete intersection is connected, Cohen–Macaulay and smooth in codimension one, hence normal and irreducible.

Normalize $x_0=1$. At the endpoint each of the $m$ choices of $x_1$ retains a separate cone vertex, while the last six coordinates tend to zero. Thus $m^6$ nodes converge to each vertex. For $m=2$, **64 nodes approach each of the two vertices**. The common fourfold also becomes singular in the union, even though no moving node approaches it. This supplies a precise distinction between the limit of marked singular points and the singular locus of a limiting fiber.

* Add a separate transverse smoothing parameter. The path within the tangent locus keeps its nodes and does not by itself compute vanishing cycles. For a first local test perturb $c(s)$ by $\epsilon e_0$ and identify the exceptional parameter values.
* Measure the map from the sum of local vanishing groups to global homology, its relations and the specialization at $s=0$. Compare the trace to the one-node section downstairs. Do not equate 128 nodes with 128 independent measurements.
* Transport both a boundary chain and its measuring form. On $X\setminus D$ ask for a global primitive of the restricted class or a compatible system on overlaps. Compare Poincaré–Lelong currents, oriented tubes and Gysin images. The [Green work](../campaign59_spiralgreen.md) gives the measurement discipline. [Theory 329](README.md#historical-sources) and [Theory 331](README.md#historical-sources) supply historical checks for transport.
* For a cobordism calculation first produce a proper degeneration with the requisite smoothness and crossing properties, possibly after base change and resolution. Include exceptional components and multiplicities. An alternating count of the central components alone misses the new singular stratum.

### Inclusion/exclusion, observation cost and arithmetic cohomology

For the Fermat pencil the discussion derives the pairing $(J-dI)\otimes Q_Y$ on the $d=2m$ cone contributions from $V=H^4_{\rm prim}(Y)$. Its kernel consists of a common diagonal vector. For an input $\alpha$ define $(r_\lambda,v)_Y=(\alpha,C_\lambda(v))_X$. First verify $\alpha=-d^{-1}\sum C_\lambda(r_\lambda)$. When that passes, the minimum number of cones is $d$ minus the largest multiplicity among the vectors $r_\lambda$. The omitted-pair witness for $\gamma$ uses a residual plane in a fixed branch of the last three pairs. The incompatibility graph is $K_{m,m}$, giving precisely two minimum covers. This prices components inside the pencil. The irreducible example has a different component cost at the same section degree.

The degree-33 example develops this viewpoint further. Threshold covering handles individual annihilation. Incidence elimination handles possible cancellations. Weighted rows impose actual compatibility. Products of coefficients enter the second variation. Finally monodromy asks for a globally consistent choice. Can the weighted rows be realized as an overlap or boundary complex with identifiable obstruction classes? Specify the groups, maps and a verified square-zero relation before calling the result cohomology.

### Clifford grading, hypercomplexity, gadgets and signs

Keep the original handoff's order of generators, its grading, and the cokernels of $A,B:\mathcal O(-1)^8\to\mathcal O^8$ on the quadric. The reviewed exterior calculation gives
\[
 \operatorname{ch}_3(\phi^*E_A)=-m^3h^3/6-\gamma/2,\qquad
 \operatorname{ch}_3(\phi^*E_B)=-m^3h^3/6+\gamma/2 .
\]
Thus $\operatorname{ch}_3(\phi^*E_B)-\operatorname{ch}_3(\phi^*E_A)=\gamma$. The corresponding $c_3$ difference is $2\gamma$. With the indicated convention, ordinary trace of the ordered volume operator vanishes and supertrace gives $-16$. The integral divisibility of $\gamma$ in Betti cohomology is $\gcd(2,m^3)$ by combining the signed simplex evaluation $\pm2$, the three-plane evaluation $\pm m^3$, and $\gamma=2[Z_+]-m^3 h^3$. This fixes an integral normalization without deciding divisibility in a Chow group.

Compare an exterior-algebra implementation with the octonionic one and with a fixed multiplication circuit. Identify the first intermediate at which the sign can be read after erasing one block. The equality $AB=qI$ hides it. Ask which frame changes preserve the actual octonion multiplication and distinguished unit, and which only preserve the Clifford relation. Test a prediction that changes when passing to $G_2$ before attributing an effect to nonassociativity. The degree-33 character of monodromy and the sixfold's ruling sign are separate representations.

### Polynomial charts and the return to actual cycles

The six zero-weight triples in §7 recover the five cyclic columns $2e_j+e_{j-1}$ and $3e_5$. All entries of $a$ are $1\bmod3$, so each nonzero column in the prescribed invertible homogeneous monomial model has positive sum divisible by three. At minimum row degree three each column sum must be three. This forces the cyclic cubic
\[
 K(y)+y_5^3=\sum_{j=0}^4 y_j^2y_{j+1\bmod5}+y_5^3.
\]
Check $aW/33=(2,1,1,1,2,2)$ and the coefficient $y_0y_4y_5$ with the full [Theory 146 pullback scalar](README.md#historical-sources) $33^4$. [Favero–Kelly v2, §4.3](https://arxiv.org/pdf/2609.12759v2#page=25) reports the algebraicity result. The terminal variable printed in (4.1) conflicts with the substitution in (4.4). Verify the pullback with $y_5^3$ independently.

A genuine blind trial needs an observer who has not seen this chart or the scroll. Otherwise label the trial a reconstruction. Try hyperplanes $y_5=L(y)$ using the polar equations for singular sections, include vertical hyperplanes, and test linear determinantal presentations and surfaces cut out by two-row minors. Verify dimension, containment and the projected coefficient, then construct the graph correspondence with boundary contributions tracked. Distinguish the cubic chart, an actual surface, a nonzero exceptional projection and a normalized preimage of the requested rational vector.

## 7. Replayable finite certificate

The single Python block below uses the standard library. Run with Python 3 and assertions enabled. It checks the orbit, triple list, threshold covers, square isolation, collision counts, residual triples and sample rows. It does not evaluate periods or certify the geometric implications. A second enumeration during review generated all possible collision rows first and then subtracted every admissible character, reproducing the degree-28 and degree-29 counts.

```python
from collections import Counter, defaultdict
from itertools import combinations, combinations_with_replacement
from math import gcd

a = (19, 7, 13, 10, 28, 22)
A = {t: tuple(t*x % 33 for x in a) for t in range(33) if gcd(t, 33) == 1}
V = list(A.values())
assert len(set(V)) == 20 and {sum(v) for v in V} == {99}
assert min(sum(abs(x-y) for x, y in zip(v, w)) for v, w in combinations(V, 2)) == 42
assert {T for T in combinations_with_replacement(range(6), 3)
        if sum(a[i] for i in T) % 33 == 0} == {
    (0,0,4), (0,1,1), (1,2,2), (2,3,3), (3,4,4), (5,5,5)}

def parts(n, r):
    if n < 0:
        return
    if r == 1:
        yield (n,)
    else:
        for i in range(n+1):
            for tail in parts(n-i, r-1):
                yield (i,) + tail

def covers(budget, last):
    rest = [v for v in V if v[5] > last]
    mask = [[sum(1 << j for j, v in enumerate(rest) if v[i] <= k)
             for k in range(budget+1)] for i in range(5)]
    out = set()
    for b in parts(budget, 5):
        used = 0
        for i, x in enumerate(b):
            used |= mask[i][x]
        if used == (1 << len(rest))-1:
            out.add(b + (last,))
    return out

def rotate(b, r):
    return b[r:5] + b[:r] + b[5:]

assert not covers(31, 0) and not covers(21, 11)
L = covers(32, 0)
seeds = [(32,0,0,0,0,0), (29,1,0,0,2,0), (28,2,0,0,2,0)]
assert L == {rotate(b, r) for b in seeds for r in range(5)}
for b in L:
    i = b.index(max(b))
    assert any(all(32-v[j]+33*(i == j)-2*b[j] >= 0 for j in range(6))
               for v in V)
    assert [(p, q) for p in L for q in L
            if all((x+y-2*z) % 33 == 0 for x,y,z in zip(p,q,b))] == [(b,b)]

def eliminate(k):
    rows, cols = set(), set()
    for v, w in combinations(V, 2):
        m = tuple(map(max, v, w))
        for e in parts(99+k-sum(m), 6):
            z = tuple(x+y for x, y in zip(m, e))
            if max(z) <= 32:
                rows.add(z)
                for u in (v, w):
                    cols.add(tuple(x-y for x, y in zip(z, u)))
    counts = [len(rows), len(cols)]
    while True:
        incidence = defaultdict(list)
        for b in cols:
            for t, v in A.items():
                z = tuple(x+y for x, y in zip(b, v))
                if max(z) <= 32:
                    incidence[z].append((b, t))
        forced = {terms[0][0] for terms in incidence.values() if len(terms) == 1}
        if not forced:
            return counts, cols, list(incidence.values())
        cols -= forced
        counts.append(len(cols))

c, live, rows = eliminate(28)
assert c == [17430, 9240, 110, 0] and not live
c, live, rows = eliminate(29)
assert c == [27900, 15585, 340, 15]
assert Counter(map(len, rows)) == {2:25, 3:15}
p, q, r = (0,2,8,0,8,11), (1,18,0,4,6,0), (4,0,9,16,0,0)
groups = [{rotate(b, i) for b in (p, q, r)} for i in range(5)]
assert set.union(*groups) == live
assert all(any({b for b, t in row} <= G for G in groups) for row in rows)
assert all(any({b for b, t in row} == G for row in rows) for G in groups)
assert any(set(row) == {(p,17), (q,10)} for row in rows)
assert any(set(row) == {(p,23), (q,16), (r,28)} for row in rows)
print("All finite checks passed.")
```

## 8. Priorities and deeper questions for the main thread

1. **Audit the global criterion first.** Reprove §4 independently. On the diagonal Fermat pencil exhibit the actual loop, the vanishing derivative observations and the failed restriction test on the same marked vector. If the criterion holds, the general investigation becomes a search for a suitable family with a prescribed fixed vector.
2. **Reconstruct the dual quadric without being given its coefficients.** Use the 36 readings, hold out the expression of $F$ in $W$, then recover both rulings and check the sign by an independent normalized pairing. Does a similar first nonzero nonlinear variation recover a discriminant or a dual variety for another complete-intersection family?
3. **Resolve the fifteen degree-29 candidates.** Check the weighted triples using a specified rational Betti input. Test which relations follow from rationality alone, which use actual period ratios and which depend on a choice of basis. Audit the degree-32 square obstruction on the whole orbit. Compare the cyclic action on the five triples with the five-cycle in the cubic exponent matrix by constructing an explicit equivariant map or finding an obstruction.
4. **Compute the geometric cost of changing support.** Follow the two-parameter degeneration of §6. Which information is carried by local nodes, the common fourfold, relations among boundary measurements and the ruling local system? Does a minimal observation panel recover the same data in both geometries?
5. **Produce cycles and transport them.** For the cubic example return a verified surface and correspondence, then recover a requested vector. In higher codimension carry the induced class on the resolution into the next support search. Test whether a decrease in dimension actually decreases the difficulty of algebraic realization.

The deeper GoC problem is to determine when two contexts have the same acceptable realizations, when they have only the same infinitesimal observations, and when they agree on each chart yet differ around a loop. The Fermat reflection separates the last two possibilities exactly. The most useful generalization would relate an effective order of local testing, the size of the remaining finite monodromy action, and a bound on the complexity of producing cycles. Even the existence of a suitable low-degree supporting equation for an arbitrary rational Hodge class remains an open obligation in this program.
