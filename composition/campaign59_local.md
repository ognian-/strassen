# LIX · Which changes of local data must be paid for?

[Forecast](fiftynine/local.md) · [Local comparison](context/liu-local.md#e-use-one-genuinely-local-arithmetic-example) · [LVIII arithmetic experiments](campaign58_geometry.md) · [Checks](fiftynine/local.py) · [Results](../artifacts/campaign59/local.json)

## 1. A wild character, a uniformizer and an operator

Use geometric reciprocity throughout. A uniformizer maps to a lift of geometric Frobenius in the abelianized Weil group. It has degree $-1$ in the [local Lean convention](lvii_pilot/gln/normalization.md). Inversion changes both the unit and the uniformizer reading. Work over an algebraically closed characteristic-zero coefficient field with a primitive $p$th root $\zeta$, at an odd residue characteristic $p$. On $\mathbb Q_p^\times$ define
\[
  w(u)=(1-u^{p-1})/p\bmod p,\qquad
  \chi_i(p^n u)=\zeta^{ni+w(u)},\qquad i\in\mathbb F_p .
\]
Here $u$ is a unit. Multiplication gives additivity of $w$ by expansion modulo $p^2$, and $w(1+px)=x$. This is a fixed nontrivial wild character, trivial on $1+p^2\mathbb Z_p$. Its tame unit extension is fixed. One may also give $\chi_i(p)$ any common known nonzero multiplier. We take that multiplier to be one.

After replacing $p$ by $pu$, the reading is $\zeta^{i+w(u)}$. Holding this fixed leaves precisely $p$ possible original scalars. Hence a sender who knows the unit needs **$p$ messages** by the time the original scalar is due, even with access to the new scalar. Any one reading $\chi_i(u^j)$ with $p\nmid j$ suffices by multiplication by the inverse phase raised to $j^{-1}\bmod p$. Arbitrarily many multiples of $p$ give no information. At $p=5$ this costs three fixed-width bits or one fifth-root phase. With the complex embedding and Euclidean error on that one phase, the sharp open error radius is $\sin(\pi/5)$ by adjacent vertices. At equality the common midpoint defeats recovery. Exact arithmetic is used in the panel. This metric assertion requires the stated embedding.

**After forgetting monodromy.** On the two eigenlines take
\[
   \rho_i(g)=\chi_i(g)\operatorname{diag}(p^{\deg g},1),
   \qquad N_b=bE_{12},\quad b=0,1 .
\]
All Weil traces agree between the two $b$ values. With $i$ fixed an intertwiner must be diagonal, say $(x,y)$, and must satisfy $xb=b'y$. This is the additional operator test required by [Theory 160](file:///home/ogi-agent/poly_complex/poly_complex/theory160-wd-small-category.md). For different $b$ it excludes every isomorphism. For different $i$ the two spectra at the original uniformizer already differ. When $i$ is known, the [Theory 152 recurrence](lvii_pilot/gln/normalization.md#2-varying-the-operation-and-the-center) computes every whole symmetric trace from the trace and determinant. It cannot supply the operator test.

Wild twisting also destroys the ordinary local-factor test at degree one. There are no inertia invariants. **Among positive symmetric powers the first informative degree is exactly $p$.** At other degrees prime to $p$, inertia still acts by a nontrivial scalar. At degree $p$ the scalar disappears. The invariant kernel has dimension $p+1$ for $b=0$ and one for $b=1$, since $N$ on the monomial with $k$ copies of the second vector has coefficient $k$ toward its predecessor. These dimensions are the degrees of the inverse factors. No collection of these factors recovers $i$. Even in a mixed tensor word with $r$ direct and $s$ dual copies all inertia invariants vanish unless $p\mid r-s$, when the unknown scalar has already canceled. The word with one direct and one dual copy detects $N$ at cost two by the commutator kernel, dimensions four and two. One supplied inverse unit-character extension with value one at $p$ does more. Tensor by it and the degree-one inverse factor has roots governed by $\zeta^i/p$ and optionally $\zeta^i$. It identifies both $i$ and $b$. Such a reference has to arrive with a known normalization.

This gives an operational consequence of separating a block from its chosen equivalence in the [Shurui Liu assessment](context/liu-local.md). It uses elementary local characters and the displayed Weil–Deligne representations. It relies on no assertion of categorical compatibility. The [24 split $\mathrm{Spin}_8$ parameters](lvii_pilot/gln/unramified.md) on the genus-five curve in characteristic 17 all have trivial wild restriction. This label cannot distinguish them. Keep the four-leg comparison and the global occurrence hypotheses separate from the local example and from [Jihao Liu's global source](lvii_pilot/gln/whittaker.md).

## 2. Seven eighths is attained by genus-two Jacobians with the node measurements

The [LVIII local inverse](campaign58_geometry.md#5-at-a-single-place-one-bit-and-two-smooth-counts) showed that smooth Kummer counts at a place and its quadratic extension, together with $[f\in\{1,8\}]$ for the number $f$ of rational two-torsion points, recover the second coefficient $b$. The [component theorem](lvii_pilot/gln/density.md) then gives isogeny over the number field after a quadratic twist at upper Dirichlet density **strictly above** $7/8$. The remaining attainment question was whether the limiting examples could themselves be Jacobians without changing the node measurements.

**Yes, over a common number field.** In fact the two symplectic two-torsion modules are globally isomorphic, and on the agreement set all residue extensions give equal smooth counts. The base field below is a fixed field in a finite extension. No claim over $\mathbb Q$ follows.

### Two small primes certify the available changes of basis

Use the curves over $\mathbb Q$
\[
 E:y^2=x^3-x,\qquad F:y^2=x^3+1
\]
and the three independent signs for $\mathbb Q(i),\mathbb Q(\sqrt{-3}),\mathbb Q(\sqrt5)$, recorded by bits $u,v,w$ with $1$ the nonidentity bit. Write $\chi$ for the last character. At each level $\ell=13,37$ both CM fields split. In symplectic bases of the two $\ell$-torsion modules, chosen with the same primitive Weil pairing, use the two eigenlines of the automorphism of order four or three, respectively. Their eigenvalues are distinct, since the nontrivial automorphisms satisfy $X^2+1$ or $X^2+X+1$ and have determinant one. Galois acts by monomial matrices, exchanging the lines precisely for $u=1$ or $v=1$, respectively. Both determinants are the cyclotomic character at that level.

Take the compositum of the two levels for both curves with the three quadratic fields. **Over signs $000$ the image contains every diagonal tuple with equal determinants within each level.** Here is an explicit verification with no independence assumption on the four torsion fields. A diagonal tuple at level $\ell$ is specified by the determinant and one eigenvalue on each curve. Write the three in powers of a generator of $\mathbb F_\ell^\times$. The point counts at two rational primes splitting all three quadratic fields give the following exponents. Since these are actions on torsion, use arithmetic Frobenius for this table. Inverting every row gives the same generation test.

| Prime | Traces on $E,F$ | At 13, determinant and two unordered pairs | At 37, same order |
|---:|---|---|---|
| 61 | $-10,14$ | $8,(2,6),(5,3)$ | $29,(9,20),(1,28)$ |
| 109 | $6,2$ | $9,(0,9),(2,7)$ | $19,(7,12),(4,15)$ |

For reproducibility use base 2 at both levels. The checker sums the two quadratic characters over each residue field and solves $X^2-aX+p=0$ at the two levels. For each prime the assignment of the unordered pair to the two lines is unknown. Conjugate that Frobenius by an element reversing only the first CM sign, and divide by the original. This supplies the eigenvalue ratio on $E$ at both levels with trivial determinant and leaves $F$ unchanged. The two ratio vectors from the table are $(\pm4,\pm11)$ and $(\pm9,\pm5)$. All possible determinants have absolute value 79 or 119. For the second curve do the same, obtaining $(\pm2,\pm27)$ and $(\pm5,\pm11)$ with absolute determinants 113 or 157. Each is coprime to six. Finally the two determinant vectors $(8,29),(9,19)$ have determinant $-109$. Thus each two-coordinate group $\mathbb Z/12\oplus\mathbb Z/36$ is generated, since each corresponding matrix is invertible modulo 36. First fill both eigenvalue coordinates, then lift the determinant generators. In particular no alignment of eigenline labels across primes was assumed.

### Keep the signs independent while gluing different levels

At each level put
\[
 S=\begin{pmatrix}0&1\\1&0\end{pmatrix},\quad
 D=\operatorname{diag}(1,-1),\quad
 L=\begin{pmatrix}1/2&1/2\\1&-1\end{pmatrix}.
\]
It has $\det L=-1$, so $L:E[\ell]\to F[\ell]$ reverses the Weil pairing. Identify the geometric module of the twist $F^\chi$ with that of $F$. Take the subgroup satisfying both intertwining equations
\[
 Y_{13}=L X_{13}L^{-1},\qquad
 Y_{37}=(-1)^w L X_{37}L^{-1}
\]
for the representations $X,Y$ on $E,F$. Let $k$ be its fixed field. All eight sign triples still occur. Indeed take $X=S^uD^v$ at each level. Conjugating $S$ gives $D$ and conjugating $D$ gives an antidiagonal matrix, as required on $F$. The indicated $Y$ has the correct determinant. Start with any element of those three signs and adjust by an element of sign $000$ using the diagonal assertion. Its required correction at each level is diagonal of equal determinants, which proves simultaneous attainment. Requiring both equations for the same $L$ at the same odd level would force $w=0$.

Over $k$ quotient $E\times F$ by the graph of $L$ at 13, and $E\times F^\chi$ by its graph at 37. By [Frey–Kani gluing](https://www.queensu.ca/academia/kani/sites/acadkaniwww/files/uploaded_files/Papers/FreyKani1989.pdf) and the [prime-degree irreducibility criterion](https://warwick.ac.uk/fac/sci/maths/people/staff/visser/thesis_draft.pdf#page=190), both are genus-two Jacobians over $k$. The factors are geometrically nonisogenous since their endomorphism algebras are distinct imaginary quadratic fields. Equivalently, the pullback of each glued principal polarization is $\ell$ times the product polarization. The only possible geometric elliptic factors come from the axes, and the quotient is injective there, so their induced polarizations have degree $\ell$ as divisors. No degree-one elliptic factor is possible. The degree of the gluing isogeny is $\ell^2$, odd, and the polarization multiplier is odd. It therefore identifies the symplectic modules on two-torsion. Quadratic twisting acts trivially there as well. This is the point at which using an arbitrary isogeny in the earlier product example would fail.

### Counting the agreement

Degree-one primes of $k$ have density one. Away from the finite bad set, at such a place of norm $p$ the trace of $E$ vanishes for $u=1$ by $x\mapsto-x$. It is nonzero for $u=0$ since $E$ has full rational two-torsion and $p+1\equiv2\bmod4$. For $F$ the cube bijection gives zero when $v=1$, and the rational flex $(0,1)$ of order three rules out zero when $v=0$. The untwisted product has second coefficient $2p+a_Ea_F$. The twisted product changes the last term by $(-1)^w$. These differ precisely at $(u,v,w)=(0,0,1)$ on this density-one set. Elsewhere on it the full local polynomials agree up to $T\mapsto -T$, so every exterior polynomial and every count of nodes on every extension agrees. Finite Chebotarev gives disagreement density $1/8$. It precludes a common quadratic twist up to isogeny, which would preserve every good exterior coefficient away from finitely many places.

This is a deduction for the current study. The gluing theorem and component bound are separate inputs. No equations for the two resulting genus-two curves or priority claim are asserted.

## 3. A stronger global threshold without the quadratic extension

The [one-count experiment](campaign58_geometry.md#if-the-extra-extension-is-unavailable) gave the universal sufficient upper-density threshold $719/720$. With the same single smooth count and same bit, **$23/24$ suffices**. This preliminary estimate will be sharpened to the optimal threshold of $15/16$ below.

Use the [moving and finite components](lvii_pilot/gln/density.md#2-what-one-component-detects) of the primitive exterior representation. Refine the component group to include the joint two-torsion image. On each component $f$ is constant. Thus equality after adding $f$ to the normalized exterior trace still forces equality of the moving characters on any component where the equality holds identically. The old multiplicity-one argument applies unchanged. An inequivalent moving orbit has nonconstant difference on at least $1/(2t)\ge 1/8$ of components. A constant correction cannot erase it. Hence above $7/8$ the moving modules agree, and the difference of the remaining finite characters has absolute value at most four by the same dimension and determinant bound. This step uses the component-density theorem in that comparison.

Consequently on the agreement set the two permutations of the six labels must have the same class in
\[
   \{1\},\quad\{2,4\},\quad\{8\},\quad\{16\}
\]
where the numbers denote $f$. In particular the bit groups 1 and 8 together, but a difference of seven is too large.

Suppose the two permutation actions have different kernels. In the joint finite image, project the kernel of one action onto the other, choosing the order to get **nontrivial** $K\triangleleft H\subset S_6$. Conditional on a value of the first image, the second is uniform on a coset of $K$. Even permitting the first class to be chosen afresh for each coset, the fraction of forced discrepancies is at least
\[
   \frac1{|H|}\sum_{Y\in H/K}\left(|K|-\max_c\#\{y\in Y:c(y)=c\}\right).
\]
Its minimum over all such pairs is $1/24$. This is an exact finite check in [the subgroup panel](fiftynine/_local_groups.py). Starting with the identity group, adjoin one generator at a time, checking one from each left coset and recording all conjugates. This reaches every subgroup by induction on a generating set. There are 1,455, in 56 conjugacy classes. For each nontrivial representative test all contained subgroups for normality under the selected generators. Count fixed unordered pairs plus one and retain a histogram of the four classes on each coset. The [ledger](../artifacts/campaign59/local.json) records group order, generating permutation indices in lexicographic order from zero, least forced count, order of a minimizing kernel, and number of tested nontrivial normal subgroups. The minimum occurs already at order 24. This lower estimate relaxes the possible opposite classes, so it need not be sharp for a joint image.

By finite Chebotarev above $23/24$ the kernels therefore agree. The two permutations at every place have the same order. By the [cycle table](lvii_pilot/gln/nodes.md#2-one-bit-is-sufficient) the bit now forces $f$ to agree at every compared place. Thus $b$ agrees there and the earlier global comparison applies.

### Cubing the hidden discrepancy sharpens this to 15/16

The previous coset calculation throws away the odd part of the permutation order. Restoring it and requiring a **common quotient** gives the sharp answer.

**Theorem.** For two genus-two Jacobians over a common number field, equality at upper Dirichlet density strictly above $15/16$ of the smooth Kummer count and the bit $[f\in\{1,8\}]$ implies isogeny over that field after a quadratic twist. Equality at $15/16$ can occur without such an isogeny.

Continue with the identical moving modules already proved above. At one good place of odd norm $q$, equality of the count says
\[
                        (b_A-b_B)/q=f_B-f_A .
\]
This sign is important. For the finite orthogonal parts of common dimension at most three and common determinant, cancel every common determinant eigenvalue needed to leave at most a reciprocal pair on each side. In dimension two with determinant minus one both spectra are $1,-1$. In dimension three remove the common determinant eigenvalue. Write $x,y$ for the sums of the remaining pairs when such pairs are needed. Their entries are roots of unity.

If $f_A=f_B$, the entire normalized exterior spectra agree, by equality of the moving parts and the finite traces. The permutation on one two-torsion space then has power-of-two order exactly when the other does. Indeed on reducing the exterior spectra modulo two, they consist only of ones exactly when the original four eigenvalues all reduce to one. For the reverse implication, all six products equal to one force all four eigenvalues equal with square one. The characteristic polynomials used here are those of good Frobenius, so reduction is available independent of the auxiliary characteristic-zero realization. A matrix in characteristic two has all eigenvalues one precisely when it has power-of-two order.

The only unequal possibility left by the bit and width test is $f_A=2,f_B=4$ after interchanging the sides. Thus $x-y=2$. At the square the normalized exterior difference is $x^2-y^2$, which is rational from the two exterior polynomials. Hence $x+y$ is rational and the two algebraic integers $x,y$ are integers in $[-2,2]$.

* For $(x,y)=(1,-1)$ the reciprocal pairs reduce to primitive third roots on both sides. By the [cycle table](lvii_pilot/gln/nodes.md#2-one-bit-is-sufficient) the branch permutation orders must be six and three. Their types are $(3,2,1)$ and $(3,1,1,1)$. At the cube the fixed counts are therefore eight and sixteen. The reciprocal traces become $-2,2$ since $x^3-3x=-2$. In particular the normalized exterior spectrum on the first side contains $-1$. The original four eigenvalues are two reciprocal pairs with respect to $Q=q^3$. A product of $-Q$ between different pairs forces the corresponding two remaining eigenvalues to be their negatives. Thus the original trace on side A at the cube is zero. Write $B_A,B_B$ for the two unnormalized exterior traces at this cube. The abelian surface A has point count $1+B_A+Q^2$, divisible by eight. For the abelian surface B both its count and that of its quadratic twist are divisible by sixteen, so adding them gives $8\mid 1+B_B+Q^2$. This contradicts $B_A-B_B=-4Q$. **No equality of the observed counts at the cube was assumed.**
* For $(x,y)=(2,0)$ or $(0,-2)$, both reciprocal pairs reduce to ones. Along with the polarization line, this gives at least three ones among the six exterior eigenvalues. The order-six and order-three possibilities above each give eigenvalues $1,1,\omega,\omega^2$ on the four-dimensional even-subset quotient modulo two, with $\omega$ a primitive third root. Their exterior square would contain only two ones. Thus the unequal case has orders four and two.

Refine the earlier partition by testing whether the order is a power of two and allowing $2,4$ to merge **only** on that side. The [finite check](../test_composition59_local.py) needs only the groups passing the previous necessary bound at strict loss below $1/16$. For each, start with the trivial kernel, adjoin an element with all its conjugates, generate the subgroup, and repeat until no new normal subgroup appears. These are all normal subgroups by induction on a set of normal generators. Discard a nontrivial kernel if the sum of minority sizes over its cosets reaches $|H|/16$. The exact survivors are below, using the same lexicographic numbering of the 720 permutations. Homogeneous cosets are suppressed.

| Generators of $H$ | Order of $H$ | Order of $K$ | Quotient order | Class sizes in the mixed cosets |
|---|---:|---:|---:|---|
| 7,32 | 20 | 5 | 4 | 1 and 4 |
| 3,126 or 7,322 or 9,316 | 24 | 4 | 6 | 1 and 3 |
| 7,320 | 48 | 4 | 12 | 1 and 3 twice |

In the joint finite image, the two projections determine an isomorphism between the quotients by the respective images of the opposite kernel. Indeed changing a lift changes its partner by exactly that opposite kernel image. Over corresponding cosets the two elements are independent and uniform, because the joint group contains both kernels separately. If just one kernel is nontrivial, every element of that kernel except the identity already disagrees with the opposite identity. This costs at least $1/16$ in each row. If both are nontrivial, quotient order forces the same row. The first two rows lose at least $8/(5^2\cdot4)$ and $6/(4^2\cdot6)$ from the identity cosets alone. In the last row pairing the two mixed cosets with mixed cosets costs at least $2\cdot6/(4^2\cdot12)=1/16$. Each unpaired mixed coset costs at least $1/(4\cdot12)$ against a homogeneous one, so misaligning them cannot improve this. The kernels therefore agree. The bit now determines $f$ given the order, as before, and the global twist implication follows.

### Two octahedra sharing only their axes

Use the [Bolza curve](https://u.math.biu.ac.il/~scheinm/text61.pdf#page=7)
\[
                           C:\quad y^2=x^5-x .
\]
The six branch points $0,\infty,\pm1,\pm i$ are the vertices of a regular octahedron. Its rotation group $O$ consists of the 24 signed axis permutations of determinant one. They act by Möbius transformations. Each lifts in two ways since the transformed double cover has the same branch divisor. Call the group of 48 lifts $G$ and let $\pi:G\to S_3$ forget the signs of the axes. Enlarge the base number field so all these automorphisms are rational.

Here is why the trace calculation uses the actual Jacobian. On the two-dimensional space $U$ of holomorphic differentials, projectivization recovers the action on the canonical projective line. More precisely, the projective action on the canonical image is the octahedral action on $\mathbb P^1$. The representation $U$ is irreducible, since an invariant line would give a common fixed point for the rotations. It is not self-dual. For $(x,y)\mapsto(ix,\zeta_8 y)$ the two eigenvalues on $dx/y,x\,dx/y$ are $\zeta_8,\zeta_8^3$ with nonreal sum. The hyperelliptic involution acts by $-I$. Thus $\det U$ factors through $O\simeq S_4$, and every character of $S_4$ is trivial on its normal four-group, the kernel of the axis permutation. In particular $\det U$ factors through $\pi$.

Hodge decomposition and the characteristic-zero comparison for this finite action give $U\oplus U^\vee$ on degree one after extending coefficients. At good places Galois commutes with the action, so Frobenius acts by scalars on these two different simple summands. Their product is $q$ by the polarization. After twisting by a lift $g$ the exterior square has two determinant terms depending on $g$ only through $\pi(g)$, and a cross term
\[
             q\operatorname{tr}(g\mid U\otimes U^\vee)
                   =q(1+\text{rotation trace of }\bar g).
\]
In fact the ratio of the two eigenvalues of $U(g)$ and its inverse are the two non-axial eigenvalues of the rotation. Reversing the convention for the twist gives the same comparison. On two-torsion only the permutation of the branch points remains.

Choose a common number field $k$ carrying two Galois twists whose joint image is $G\times_{S_3}G$. For an elementary existence argument embed this finite group by its regular permutation action in $S_{384}$. Over the preliminary field choose a monic polynomial of degree 384 with three separable reductions of cycle types $(384)$, $(383,1)$ and $(2,1^{382})$ at three sufficiently large prime ideals. The Chinese remainder theorem supplies its coefficients. Its Galois group is transitive, then doubly transitive by the second cycle, and contains a transposition, hence is the full symmetric group. Take the fixed field of the embedded subgroup as $k$. The two projections are cocycles since the automorphisms are defined over the preliminary field. Ordinary Galois descent gives the two curves. This constructs a field of definition without minimizing its degree.

The joint rotation image has 96 equally likely elements. Count rotation trace plus $f$ on the six sets of lifts of an axis permutation.

| Axis action | Rotation type | Trace | $f$ | Sum |
|---|---|---:|---:|---:|
| Identity | Identity | 3 | 16 | 19 |
| Identity | Half-turn | $-1$ | 4 | 3 |
| Transposition | Half-turn | $-1$ | 4 | 3 |
| Transposition | Quarter-turn | 1 | 2 | 3 |
| Three-cycle | Third-turn | 0 | 1 | 1 |

Every transposition has two lifts of each type in $O$. All four rotations above a three-cycle have the same type. The original bit agrees for every joint rotation. Exactly six pairs disagree in the smooth count, those over the identity with exactly one identity rotation. Thus the density is $90/96=15/16$. Only 66 pairs agree in the exterior trace. Different exterior traces on a positive-density set rule out isogeny after any common-field quadratic twist. The [test](../test_composition59_local.py) enumerates the 96 pairs directly. This proves sharpness over number fields allowed to vary. No priority claim or assertion over the rationals is intended.

The distinction between two and one extension counts is therefore genuine globally as well as locally. The point of the upper proof is to **use a power to rule out a purported agreement without purchasing that power as data**. In the lower example, the shared axis permutation accounts for the two determinant terms. Discarding all three signs can conceal a difference in the rotation trace already compensated by the change in the node count.


### A different single bit recovers the optimal seven-eighths threshold

The result above is sharp for the **specified** bit. Is there a better one? Yes. At each place mark just
\[
                               [f=4].
\]
Together with a single smooth count this has sharp upper-density threshold **$7/8$** for the same quadratic-twist conclusion over the number field. This is the best possible using *any* function of $f$, even the full two-torsion count, by §2.

Indeed, above $7/8$ the moving parts already coincide. The difference $\Delta$ of the two remaining finite characters, of equal dimension at most three and common determinant, is integral on every component. Each conjugacy class of components contains a good Frobenius up to conjugacy, at which the value is the rational number $(b_A-b_B)/q$. Character values are algebraic integers. On an agreeing component one has $\Delta=f_B-f_A$. Since $|\Delta|\le4$, the new bit permits only $\Delta=0,1,-1$. The residue of size one corresponds to a single possible pair of counts, one versus two.

Here is a useful finite-character statement. For such a pair of finite orthogonal characters with integral difference,
\[
           \Delta\ne 0\ \text{as a character}
              \quad\Longrightarrow\quad
           \Pr\bigl(|\Delta|\ge2\bigr)\ \ge\ 1/8
\]
on the uniform finite image. To prove it, suppose that probability is $d<1/8$. The squared character norm of a nonzero difference would be at least two by equality of dimensions, and at most $1+15d<3$. Thus after removing the shared part there are two different irreducible characters of equal dimension, each with multiplicity one. If $|\Delta|=1$ never occurs then the squared norm is at most $16d<2$, already impossible.

Dimension one is impossible by determinant. In dimension two the remaining representations are orthogonal with equal determinants. Indeed the only possible cancellation was a common line, which is real since the original representations were self-dual and the other summands have dimension two. In both dimensions two and three one may work with real orthogonal matrices. For example, on a complex irreducible the invariant symmetric form gives an equivariant antilinear operator via an averaged Hermitian product. In an orthonormal basis the product of that operator with itself is a positive scalar by symmetry and irreducibility. Normalize it to a conjugation.

**Dimension two.** For $|\Delta|=1$ both matrices are rotations, since two reflections give zero. Let $x,y$ denote the two traces. They differ by one up to sign and their squared-matrix traces differ by $x^2-y^2$, also an integer. Thus $x,y$ themselves are integers between $-2$ and $2$. Squaring gives $|x^2-y^2|$ equal to one or three. In the first case the next squaring gives three, since the new traces are $-2,-1$ in some order.

Count on the joint image. A rotation pair with traces $2,-1$ has at most **two** square roots with trace difference of absolute value one. The second root has trace either $1$ or $-1$, which forces the first root to be $I$ or $-I$, respectively. Only the latter pair can have further such roots, because the first trace on the intermediate step has to be $-2$. There are at most four, two choices in each rotation circle. The reversed order gives the same count. Therefore $\Pr(|\Delta|=1)\le6\Pr(|\Delta|=3)$. This gives
\[
           \|\Delta\|^2\le16d-7\Pr(|\Delta|=3)+\Pr(|\Delta|=1)<2 .
\]

**Dimension three.** Multiply both representations by their common determinant so that the images are rotation groups. This preserves $|\Delta|$. Here are details of the small classification needed in the count. In an irreducible finite rotation group of order $N$, write $r_i$ for the stabilizer orders of representatives of the orbits of poles of nonidentity rotations on the sphere. Counting the two poles of each such rotation gives
\[
                         \sum_i(1-1/r_i)=2-2/N .
\]
Two orbits would give a fixed axis. There must be three, and solving the inequality on reciprocal orders gives $(2,2,r)$ or $(2,3,r)$ with $r=3,4,5$. In the first case $N=2r$ and the group preserves an orbit of two poles, hence a line. The remaining possibilities have orders 12, 24 and 60. The allowed rotation traces are $3,-1,0,1,(1+\sqrt5)/2,(1-\sqrt5)/2$.

Absolute difference one now requires a rotation of order three paired with one of order two or four. Raise that element to the fourth power. The first projection contains a normal subgroup $K$, the image of the other kernel, with a rotation of order three. This subgroup acts irreducibly. Otherwise it preserves a real line, necessarily the unique axis of that rotation. Normality makes the axis invariant under the entire first projection. Every trace on $K$ is integral by pairing with the identity. Thus $|K|=12$ or $24$. A full first projection of order 60 is impossible. In that case the order-three rotations are all conjugate, since their twenty oriented poles form one orbit and the stabilizers have order three. A normal subgroup containing them has size at least 21, whereas 24 does not divide 60.

Consequently the first projection has order 12 or 24, and integrality of the difference forces the other projection to have integral traces as well. The common quotient has size at most two. The counts at traces $(3,1,0,-1)$ are $(1,0,8,3)$ at order 12 and $(1,6,8,9)$ at order 24, directly by the pole counts. For trivial quotient the projections are independent. In the three pairings the probabilities of absolute difference at least two are
\[
                           22/144,\quad 52/288,\quad 154/576 .
\]
All exceed $1/8$. For quotient order two each kernel contains the identity and all eight rotations of order three. Thus both groups have order 24. The kernels each have order 12 and contain no rotation of order four. Indeed such a kernel is irreducible by the order-three argument, hence has pole orders $2,3,3$. In the other cosets there are six quarter-turns and six half-turns. Conditional independence on those cosets alone gives disagreement of size two with probability $1/4$ overall. This proves the finite-character statement.

By the component theorem, agreement above $7/8$ therefore forces the full exterior traces to agree, giving the conclusion. There is also a classification among **fixed Boolean functions of $f$**. The earlier [cubic and quarter-turn examples](lvii_pilot/gln/nodes.md) force different bits on 1 and 4 and on 4 and 8, respectively, even to get a conclusion at density one. They have identical smooth counts and no other unequal node counts. After possibly complementing the bit, its values on $1,4,8$ must be $0,1,0$. The value on 16 is immaterial above $7/8$ since its gap to every other count exceeds four. Giving 2 the value one yields the original $15/16$ threshold. Giving it zero yields $7/8$. This classifies all 32 choices including the failures.

This changes the return prediction for the [arithmetic compatibility question](context/liu-local.md). A local ambiguity can be tolerated if the group law forces its powers or companion cosets to incur a larger discrepancy elsewhere. Optimizing one place in isolation can choose the worse of two equally cheap measurements.

## 4. Paying once for two kinds of genus-five observation

Keep the [integral menus](campaign58_geometry.md#3-five-integral-outputs-one-unavailable-place) with their fixed list of triples. Require also the [first-order test of the two branches](lvii_pilot/gln/jets.md#3-comparing-two-entire-families) in the rotated rows, column two, $m\ge2$ in the Arthur specializations. Keep one formal deformation at every place. After any one closed place is lost, the remaining positions must both generate the old integral order and distinguish the two **families** up to formal changes of coordinates at first order. This second contract uses the further specializations on the same curve. It is not a tangent assertion about the 24 undeformed points alone.

**Within these installations, retaining the optimal integral prices but permitting new choices of their physical markings, the additional shared degree is ten.** The totals are 23 and 24. Here the price counts additional inputs, with spherical reads at an installed point free. Buying a separate two-copy coordinate test and two-copy contrast would cost twelve.

To see the sharing, use arithmetic Frobenii here as in the marked quotient computation. Right multiply **every** marked group element by the same degree-zero-mod-four element. Every ratio $g_jg_i^{-1}$ is unchanged. For the degree-13 installation take $(0,3,1,2)$ in $(a,b,c,\nu)$ coordinates and for the degree-14 installation take $(0,0,1,2)$. These are choices of new physical places and paths, with no free action of right multiplication on the curve assumed.

* At fourteen exchange A with C, B with D, and J with L, using the old matched paths. Q becomes the old V. W becomes $(0,1,1,0)$, the quadratic coordinate sensor at $(T,y)=(3+2D_0,1+6D_0)$.
* At thirteen the new A and E require $c=1$ and odd $a+b$. Use the old D point $(3,6)$ and its other sheet $(3,7)$, since $4\cdot6=7\bmod17$. The new B uses C. The new J of type $(c,a+b\bmod2)=(0,0)$ uses $(13z^2,1+9z+15z^2)$ with $z^3=z+2$. K uses L. Q is now the same quadratic coordinate sensor. V uses W with the second coordinate shifted by two. The [known path adjustments](lvii_pilot/gln/descent.md#3-a-panel-of-minimum-size) supply the displayed rotated representatives. For odd degree they permit any shift of even sum.

For each panel add a second copy of the coordinate sensor on the sheet $4y$. Also take two sheets $y,4y$ at the [explicit quartic point](lvii_pilot/gln/jets.md#3-comparing-two-entire-families) over $T=(10,8,5,0)$ with $y=(12,9,16,1)$, in the basis of powers of $\lambda$ with $\lambda^4=3$. The full degree of each $T$ makes different sheets different closed places. All choices of paths are shared across the compared families. The ratio checks and individual surviving menus are in [the panel](fiftynine/local.py). Thus both required degrees survive. The full quadratic coordinates and the quartic first-order difference now recover the algebra $R\times_{R/I}R$ under the linked formal comparison.

For necessity even the comparison through first order needs a surviving degree divisible by four and a surviving degree two modulo four. With only one type of even degree a global interchange or the identity aligns the families to first order. Thus two quartic-or-higher sensors must be added. If no other useful quadratic is added, losing one of the two quadratics in the original installation forces the other to supply a nonsymmetric first-order observation. Both would need $c=1$ (a reflection profile is symmetric) and odd $a+b$ in the rotated rows. Indeed in the [rotation calculation](lvii_pilot/gln/jets.md#2-a-place-and-its-differential) equal parities give profiles invariant under cycle exchange up to the lift sign. For the exceptional pure profile the odd traces are sign sensitive and their admissible products start in degree two.

At thirteen the O1 purchase involving both quadratic positions requires opposite $c$ on that pair. At fourteen O1 and O11 have the same rational pairing with opposite quadratic assignments. Two quadratics both with $c=1$ and odd $a+b$ would give the same parity of the residual on a given rational pair. The difference of their rotation vectors has even sum and its sum with its quarter turn vanishes modulo two. In the ratio reduction this sum is the correction when squaring the odd element. It cannot change $00$ to $11$. Neither installation can therefore share both required quadratics. This lower bound concerns the indicated integral designs and spherical branch comparison, with no search over designs trading more triple slots for other markings.

### A nonmonotone response to buying more triples

Hold the **old** seven marks at degree thirteen fixed and add entire triples certified by the same subgroup pullback. Compare all 180 nonempty strict inclusions $U\subset V$ of requested types, with the same one lost place throughout. First minimize messages for $U$, then minimize total refined histories for $V$. At a fixed first prefix one can keep its delivered triples. A type added later may be supplied by a separate surviving triple. Hence the exact [block recurrence](campaign58_geometry.md#all-nested-menus-of-requested-outputs) applies including the issued answers.

The first zero-premium purchase costs **five**. Buying ABJ (T) at that price removes all eight strict premiums, giving a $75$ slot menu. In the old $3,4,5$ example the early groups $AQ,BJV,EK$ can now keep $EK$ together since ABJ misses it. Split $BJV$ into $B,JV$ to attain four. In the fixed certification class, additions below five can only be one of ABV, BEQ and BEV. They leave respectively 8, 12 and 15 strict premiums. The original prediction of a surviving gap after ABJ failed.

More surprisingly **opening every certified triple brings back four premiums**. The first request O11 followed by O1,O11,O2 has prices $2,3,4$. The other failures are O11 to O1,O11,O3, O2 to O1,O11,O2, and O3 to O1,O11,O3. Each costs one extra terminal history. All 35 unordered distinct triples were tested in all orientations required by the old certificate. There are 14 additions to the 12 original purchases. An uncertified triple is outside this menu. No impossibility of acquiring information by another proof at that triple is inferred. Terminal prices alone cannot indicate whether attaining a cheaper first optimum will force a later split.

## 5. Interval readings, signed transport and changed weights

**Interval acquisition is sharp for every fixed number of holes.** In the [36-pair toric metric](campaign58_geometry.md#sending-the-same-obligations-into-the-toric-metric) set a public row-major order. A calibrated interval reading tells the number of missing edges in one contiguous interval. For $n$ positions with known $k$ holes put $r=\min(k,n-k)$. The exact fixed, nonadaptive number of intervals is
\[
                  n-\left\lfloor n/(r+1)\right\rfloor .
\]
Thus one hole costs 18 fixed intervals, two cost 24. For a single hole binary subdivision costs six adaptively, also optimal by the binary transcript bound.

Indeed, take the difference of the prefix counts of two candidates, equal to zero at both endpoints. Identify the endpoints to obtain $n$ boundaries on a circle. Each interval test identifies two boundary values. Contract these equality constraints. If there is a cut of at most $2r$ original circle edges, put value one on the side without the distinguished endpoint and zero elsewhere. Its jumps have alternating signs with at most $r$ of each. They give a genuine indistinguishable pair by adjoining the same extra holes off the jumps. Conversely a nonzero prefix difference gives a nontrivial cut by taking its maximum level, crossed only at jumps, at most $2r$ of them. Thus every cut must have at least $2(r+1)$ edges by evenness. Counting degrees bounds the number of contracted vertices by $\lfloor n/(r+1)\rfloor$, including the one-vertex case. Each test decreases that count by at most one. For attainment put $m=\lfloor n/(r+1)\rfloor$ and identify boundaries congruent modulo $m$ by consecutive length-$m$ intervals. The original cycle now travels at least $r+1$ full laps on $m$ vertices, with any residual prefix joined to its start. Every cut costs at least $2(r+1)$ crossings. This uses actual intervals of paid pair-support counts. It does not grant interval access at a physical compiler site with a different alphabet.

**A signed graph has a different deadline.** Take the [integral network](lvii_pilot/gln/network.md) at two on a directed square and the diagonal $0\to2$, all edge units independently $\pm1$. Use heights zero on the rim and one on the diagonal. After any one edge disappears, decide invertibility at precision $2^k$. Before the loss is disclosed, signs require one, two, then four messages at $k=1,2,3$ and stay at four. At one both signs agree. At two only losing the diagonal can leave an inconsistent square. At three all cycles have full sign sensitivity. Losing a rim edge tests the opposite triangle. The two triangle parities are independent, and their sum gives the rim parity. These two bits are sufficient before the lost edge is known and both are necessary. Disclosing the edge first always costs at most one sign bit. The finite check enumerates all unit diagonals normalized at the first vertex. Off-diagonal entries cannot rescue a failed cycle by the quoted network criterion.

**A two-edit check on the weighted polynomial.** Remove one coefficient and double a different one in the same 36 entries. The old optimum single-edit directions from [LVIII](campaign58_geometry.md#how-to-see-a-change-with-the-same-hull) give only 640 answers to 1,260 ordered changes. Write $\Delta$ for the matrix of edits, $r,c$ for its two marginal vectors. At unchanged total 49 the cross block of the log Hessian, scaled by $49^2$, becomes
\[
                   M=49\Delta-7(r\mathbf1^\top+\mathbf1 c^\top)-rc^\top.
\]
Its row and column sums are $7r,7c$, so the whole edit is recovered. Each entry has magnitude at most 43 by the centered single-coordinate formula. Taking $u_i=128^i,v_j=128^{6j}$ for zero-based indices reads all entries in one exact scalar. The difference digits have magnitude below 128, giving uniqueness by successive reduction. The least gap in the unscaled Hessian reading here is $27369043438593969/2401$. That number depends on very large input directions. No gain in precision at a fixed coefficient budget follows. The toric hull still cannot identify the doubled coefficient.

## 6. A reserve between the two decisions

On the [twenty coordinates](campaign58_geometry.md#1-two-decisions-on-the-twenty-coordinates), use the thirteen-vertex minimum-length path at two with either sign, always measuring against the corresponding sign's own prices. Allow integer regret $d$ above the informed optimum at **each** of the two dates. Take the installer blind to the second coordinate until the second date. For $0\le d<6$ the acceptable sets for X alone, Y alone, and a mixed pair are
\[
            I=[12-d,12],\quad J=[0,d],\quad K=[6-d,6+d].
\]
The following are exact. Count the largest single move, then at that cap count total terminal histories with the indicated first alphabet.

| Information, first messages | Minimum move cap | Histories at $0\le d<3$ | Histories at $3\le d<6$ |
|---|---:|---:|---:|
| Lookahead at sender, two | $\max(0,6-2d)$ | 4 | 2 |
| No lookahead, two | $12-2d$ | 5 | 3 |
| No lookahead, three | $6-d$ | 6 | 4 |

For two messages one initial placement must be in each of $I,J$. Use the near endpoints of both. With lookahead a neutral first question can go directly to the correct endpoint. A mixed continuation from X or Y needs exactly the distance to $K$. With no lookahead an assigned neutral first question may need either endpoint, forcing the full inter-interval gap. With three messages the best neutral position is 6, at distance $6-d$ from each interval. At that cap both endpoint prefixes must remain free of neutral questions. For $d<3$ the three nonneutral answer intervals are pairwise disjoint, forcing distinct descendants for each demanded one. For $3\le d<6$ the chosen endpoints both serve mixed demands. The counts follow. At $d\ge6$ a single fixed placement at 6 suffices. Where only message separation is involved the same lower bounds follow from the all-lattice cross inequalities. The movement claims require the marked path.

The same six-unit meet appears with opposite consequences here and in the fixed-place experiment. Giving a third initial placement prevents a large move but increases the number of late histories. Adding ABJ removes late histories until the expanded menu makes a different first optimum attainable. The common calculation is the intersection of legal late answers **within each already issued prefix**. Neither effect follows from the minimum number of final answers alone.

## 7. Charging names while both versions must coexist

The [five-edit proof experiment](campaign58_geometry.md#6-continuing-the-proof-audit-without-crossing-the-verification-boundary) allowed old names to disappear before charging the new closure. Instead require both selections present at each switch. Write $S,T$ for subsets of the five edited roots, with the old bit order. Using exactly the stopped-origin counts in the [checked table](../artifacts/campaign58/geometryproof.json), the additional bill over 386,190 original package names is now
\[
  W(S,T)=\sum_H n_H[(S\cup T)\cap H\ne\varnothing]
                  -o_H[H\subseteq S\cap T].
\]
If all old names of a particular class $H$ must be available until rollout ends, omit its negative term. This is a new condition on retention, irrespective of how quickly an elaborator could actually reclaim resources.

**The advantage of simultaneous switches disappears altogether.** Resolve any switch into single edits, visiting each changed bit once. Every intermediate selection lies inside the union of the two endpoints. This is true even for common names with different old and new origin sets, because each needed version of an individual origin appears in one endpoint. Temporary retention does not change this argument.

| Extra old class protected | Peak with any allowed step size | Order attaining it |
|---|---:|---|
| None | 119 | 2,16,4,1,8 |
| 13 | 119 | 2,16,4,1,8 |
| 18 | 120 | 4,1,8,2,16 |
| 13 and 18 | 128 | 4,1,8,2,16 |

For example the additional ten names protected in class 18 force a change of order. An ancestor shared by roots two and five need only be protected once in that rule. The protected set is specified directly as the entire observed class. No claim is made that any single declaration depends on exactly those ten names.

To check the first lower bound, any nontrivial switch pays 91 from class 31. In the remaining split into $13=4+1+8$ and $18=2+16$, a first switch in part 13 costs 23 in that part. A completed part 18 contributes five, an unfinished nonempty one fifteen. Conversely opening 18 with 13 nonempty costs at least $15+14$. For a path allowing reversals use the first moment when both parts are nonempty. This proves 119. Protection of 13 leaves the first order within that price. Protection of 18 makes opening 13 second cost at least $23+15$. If both are protected, part 13 contributes at least 22 once a bit of 9 is present. If 18 opens when only bit 4 is active, subsequently opening 9 still costs 23 in part 13. Equivalently consider the first coexistence of 9 and 18 and charge at least $22+15$. The [threshold check](../test_composition59_local.py) allows arbitrary reversals and block sizes below each bound and tests single edits at equality. Omitting package edges underprices all four peaks by one.

Reversing the unprotected traversal preserves its absolute peak. The extra charge **above the fully edited start** is then $119-22=97$. The package graph alone is enough for these statements. A new kernel check of an unchanged statement still requires the exact term and its dependencies. None of the counts measures Lean memory in bytes.


## 8. Proof status and return tests

The [MIT independent record](https://math.mit.edu/~drew/gln/) on reinspection still displayed the 30 December 15:40 UTC summary. Six of eight checks on the published solution passed, including the comparator with its reported allocator wrapper. Neither con-ron run returned a verdict. The [local clone and manifest comparison](lvii_pilot/gln/verification.md) relates the checked commit to the README-only successor used here. That record and the following local jobs have different inputs.

The [frozen checkpoint](../artifacts/campaign57_pilot/gln_checkpoint.json) reports progress 350,000 on the public-type comparison called *both*, 50,000 on *realperiod*, 100,000 on *g1*, 120,000 on *qb*, 160,000 on *tpu*, 60,000 on *tpualt*, and 120,000 on *five*. All seven were interrupted. Logs report declarations, independent of the name prices of §7. The earlier rejection at LVIITypeCheck17Forward is the negative control. The separate *qbalt*, *joint* and *intersection* tests still concern structural selections.

A fresh LIX verified one-worker run uses the preserved exports, starting from the beginning with con-leche 4.37.0-rc2 and a progress interval of 10,000. The *g1* parser consumed 120,582 records. A prefix checked in a fresh run cannot be added to a prefix in the old run. Use the [reproduction guide](lvii_pilot/gln/reproduce.md) for the frozen inputs. No clone, prior exported file or proof source has been changed here.

The first LIX *g1* attempt reached 90,000 declarations before external termination. In a separate fresh run the checker reported acceptance of **all 120,582 declarations** with exit status zero. This concerns the [dependency closure](lvii_pilot/gln/client/reproduce.md) of the original `AdmissibleClasses.T.step1G_of` declaration. The [manifest and log verifier](fiftynine/_exports.py) distinguishes declaration records from individual constant names. It also distinguishes this original closure from the previously accepted alternate proof. This check gives no verdict on an export containing a different chosen root.

For *g1* both the original and the [replacement](lvii_pilot/gln/client/README.md) now have independent acceptance records. The replacement has 120,771 declarations, a net increase of 189. Counting names instead gives eleven deletions and 202 additions, a net increase of 191. During coexistence all 202 new names must fit alongside the 123,951 original names if every original name is retained. The two counts answer distinct questions about storage and turnover.

The fresh *qb* run accepted **all 126,655 declarations** with exit status zero. This is the closure of `SolubleTowers.N.sep1`, containing 130,212 named constants. The selection for `SolubleTowers.N.sep1_replacement` is separate and gains no verdict from acceptance of the original.

The *realperiod* checker accepted **all 67,218 declarations** with exit status zero. This export contains 69,526 named constants. In this case the two [local deductions](lvii_pilot/gln/lattice/PeriodUse.lean) and the actual `Results.periodRings` proof closure occur together in the checked input. The first, `LVII.PeriodReading.reading`, uses both stated rank-one assumptions on the coefficient field and its unramified part. A restricted Frobenius determinant norm $p^{-a}$ then gives Hodge number at most $a$, with equality on the whole indicated module. The second, `LVII.PeriodReading.crystalline`, supplies the specified comparison with zero monodromy and the given degree-zero and degree-one transport identities under the crystalline hypothesis. These are formal implications under their Lean hypotheses. They do not identify the finite test family in §1 with a specific comparison module or formalize a new local Langlands correspondence.

The [period report](../artifacts/campaign59_verification/gln/period.json) identifies 14 added constants. Both deductions directly name the existing public proof. We checked the recorded input against the [export inventory](../artifacts/campaign59_verification/gln/exports.json). The [third substitution](campaign59_supports.md) has a direct and an indirect path to the single changed shared value.

### Completion of the seven independent checks

All seven runs in the [verdict record](../artifacts/campaign59_verification/gln/verdicts.json) finished with exit status zero. The [input manifest](../artifacts/campaign59_verification/gln/exports.json) identifies the files, declared names and checker. The second column records the old interrupted run, which never counted as acceptance. The third gives the actual new checker verdict. Declarations may be shared across exports.

| Checked input and raw log | Old progress | Fresh verified declarations |
|---|---:|---:|
| [g1](../artifacts/campaign59_verification/gln/g1.txt) | 100,000 | 120,582 |
| [qb](../artifacts/campaign59_verification/gln/qb.txt) | 120,000 | 126,655 |
| [realperiod](../artifacts/campaign59_verification/gln/realperiod.txt) | 50,000 | 67,218 |
| [tpu](../artifacts/campaign59_verification/gln/tpu.txt) | 160,000 | 372,819 |
| [tpualt](../artifacts/campaign59_verification/gln/tpualt.txt) | 60,000 | 372,834 |
| [five](../artifacts/campaign59_verification/gln/five.txt) | 120,000 | 378,971 |
| [both](../artifacts/campaign59_verification/gln/both.txt) | 350,000 | 386,044 in the solution and 114,424 in the specification |

The original `SolubleTowers.M.tpu` and the alternative using the reduced step and diagonal lemma were checked separately. Both contain the assembled auxiliary statement. The difference of fifteen is a difference of **declaration counts**. The `five` input is the original selection of five callers, as distinct from the [joint substitution experiment](lvii_pilot/gln/client/reproduce.md#replace-the-five-applications-simultaneously). The paired checker on `both` also reports **493 obligations justified by the solution**. The parser compares every name against the inventory and the six public names against that set. An equal number of changed names fails the check.

The last jobs crossed the pause for the scope review. The live processes were stopped, identified and continued with the same inputs. Their end records were collected during LX. The [procedure](fiftynine/protocol.md#six-support-sets-and-seven-separate-export-checks) includes the independent frozen rejection control. These verdicts apply to the indicated exported declarations and hypotheses. They do not prove that a support selection or a further replacement forms a valid proof, or that a mathematical interpretation outside the statements is valid.

### Transfers worth requiring in reverse

* [Arithmetic cohomology and local marks](context/liu-local.md#e-use-one-genuinely-local-arithmetic-example) supply an exact test of **which** reference was transported. The unknown unit at the new uniformizer is invisible on all inertia-invariant tensor words. The correct inverse character marked at the original uniformizer succeeds. Conversely a proposed spectral or arithmetic lift must specify the operator it transports as well as which reference character was supplied. Test it first without the inverse extension, then with the right unit and wrong unramified value.
* The Jacobian experiment transfers the [whole-family gluing question](campaign58_geometry.md#a-marking-that-must-be-issued-today-and-can-fail-tomorrow) to two **different** odd levels. Reusing the same level with the same marking collapses one sign. In reverse a detector budget valid after local loss can still fail if choices at different levels admit no common global subgroup. Try to preserve the same sign image with a smaller extension degree and charge the choices of sheets separately.
* The [menu at genus five](#4-paying-once-for-two-kinds-of-genus-five-observation) transfers a genuine arithmetic type test to the chronology of a paid cover. Asking only whether an extra triple helps has two answers under different deadlines. To test new joint menus keep all certified markings and charge both announcements. For a transfer back to proof contexts, ask when the old signed reference can be dropped midway through an accepted edit, using the coexistence peak as the control.

### Research omissions and limits

The calculations use explicit models, the cited earlier theorems and finite exact tests. They do not establish either theorem of Shurui Liu's early [manuscript](https://srliu.com/math_papers/categorical_local_langlands.pdf), replace any global occurrence hypothesis from Jihao Liu, or formalize this chapter in Lean. In particular wild restriction remains trivial for the 24 unramified genus-five parameters. A price for arbitrary redesigns of the integral place purchases, a bounded-height optimum for the two-edit Hessian, and minimal extension degree in the Jacobian construction remain open. No old interrupted check receives an acceptance verdict from the structural comparison.
