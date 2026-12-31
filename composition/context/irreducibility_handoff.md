# Geometry of Context — generalized irreducibility, depth and measured resolutions

**Research handoff for the main thread · 31 December 2026**

> **Source record.** This is the supplied proposal before independent assessment. Its status statements refer to that date. Local links now use repository paths and the [pinned poly_complex continuation](../../poly_complex_sources.md). See the [adopted scope](irreducibility_scope.md), [Jones assessment](irreducibility.md), [companion calculations](irreducibility_proofs.md) and [replay](irreducibility_check.py).
>
> Original file `irreducibility_context.md`, SHA-256 `d2d1d24aec12d8143fd81b147cff0de2cde6ea41c4abda5cdb008aea608ecf8b`.

## Purpose and status

The question that started this discussion was whether Gaussian integers could connect our observations of primes through angles, harmonics, polynomial geometry and spirals. It led to a more precise version of the original RDIC question. Can discrete arithmetic determine a continuously varying dimension through a specified geometry of observation? How much of the original arithmetic, topology and multiplication survives that passage?

**Recommendation.** Establish *Geometry of Generalized Irreducibility* as a cross-cutting investigation within Geometry of Context (GoC). Start with the four independently adjustable octonionic directions in §§5–10. They give a small experiment with an explicit multiplication table, an exact resolution, a topological link, a dual space of paths, an integral cost of separating harmonics and a measured realization driven by Gaussian angles.

**Evidence.** Historical links below identify work already in the two projects. External links identify standard results used. The constructions and deductions in this handoff were developed in the side conversation. The finite checks were run in memory. They have no archived checker, independent review, formal certification or literature-priority claim. No repository files were changed. Section 11 specifies replays and open questions. Treat this document as a proposal and proof sketch for independent verification.

| Result to reproduce first | Expected answer | Section |
|---|---|---|
| Distinct left multiplication images for the standard octonionic order at an odd prime | $8(p^3+1)-28(1+\chi_{-4}(p))$ | 2 |
| Gaussian angle, rotating window and compression | $\beta_p=1/2-\alpha_p$ | 3 |
| Four extra octonionic directions | One scalar, six pairs, one four-way term. Betti vector $(8,16,12,4,1)$ | 5 |
| Measured resolution with two pairs of directions | $b_0=2+5\beta_p$, $b_4=\beta_p$ | 6 |
| First transition in observer dimension | One real zero-set equation, two algebraic zero-set equations, four ideal generators | 7 |
| Link and complementary motion | 17 independent cycles each. Six ordinary winding readings miss eleven | 8 |
| Integral character lattices in the two cycle spaces | Indices $2^{14}$ and $2^{20}$. Restricted linking has Smith factors $4^{[17]}$ | 9 |
| Three triality frames | 24 shared midpoint directions, combined incidence graph of cycle rank 97 | 10 |

## 1. What the context must retain

For an object $X$ in a context $C$, study the space $\mathcal I_C(X)$ of **admissible proper intermediate configurations**. Record refinements, incidence, legal operations, symmetries, relations and their higher relations, transport along parameter paths, metric, measure and permitted changes of the context. Emptiness expresses irreducibility when the chosen intermediate objects are exactly the allowed nontrivial decompositions. Mark the precise meaning in each experiment.

| Context | Intermediate object or test |
|---|---|
| Multiplicative monoid | Proper product refinement modulo the declared units |
| Integral composition algebra | A nonunit product, or the intermediate lattice it realizes |
| Polynomial or scheme | Factor, component, reduced support, or infinitesimal structure, separately |
| Representation | Invariant subspace for irreducibility, commuting idempotent for direct-sum decomposability |
| Discrete Lie geometry | Compatible subspace, flag, apartment or fixed locus |
| RDIC | Intermediate projection satisfying the required multiplication and transport constraints |
| Gadgets and search | Admissible intermediate computation with explicit resources and future operations |

A diffuse von Neumann algebra admits subdivisions of every nonzero projection. Forgetting admissibility would erase the intended atomicity. A scalar commutant implies absence of nontrivial commuting idempotents. In general indecomposability, irreducibility and primality answer different questions.

[Theory 159](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-159.md) constructs addressed flags, ordered factor words and the proper divisor nerve. For $n>1$, its reduced degree $-1$ homology detects an empty proper divisor interval, and its reduced Euler characteristic is $\mu(n)$. Its squarefree sphere and repeated-prime contraction are accompanied by a cyclic extension test. [Theory 160](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-160.md) adds graded incidence, divided powers and exterior signs. [Theory 162](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-162.md) keeps the determinant orientation. These supply the first discrete model.

The [Strassen retrospective](../retrospective/composition.md) compares $x^2+y^2$ and $2xy$ with equal mass and first moments. The first is irreducible yet fails primality in $\mathbb N[x,y]$, and splits over $\mathbb C[x,y]$. See also [typed-complex §8.3–8.4](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/typed-complex.md). Changing units, coefficients and admissible operations is an experimental variable.

## 2. A prime viewed through three integral geometries

### 2.1 The actual orders and what is counted

Use the standard coordinate Cayley–Dickson orders $\Lambda_d=\mathbb Z^d$, $d=2,4,8$, with Gaussian, Lipschitz quaternionic and Gravesian octonionic multiplication. Use [Theory 315's convention](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory315-rdic.md)
\[
(a,b)(c,d)=(ac-\bar d b,\ da+b\bar c).
\]
The norm $N$ is the sum of squares. A rational prime $p$ has a nonunit product decomposition here exactly when $N(a)=p$ is represented. Indeed the norms of the two factors must multiply to $p^2$, and the converse uses $a\bar a=p$. In the field $\mathbb C$ every nonzero element is a unit. The order is essential.

Count literal distinct images
\[
M_d(p)=\#\{a\Lambda_d:N(a)=p\}.
\]
Alternativity gives $L_a L_{\bar a}=pI$. Norm scaling gives index $p^{d/2}$. Hence $p\Lambda_d\subsetneq a\Lambda_d\subsetneq\Lambda_d$, and reduction modulo $p$ determines each image. These are multiplication images. Calling them a family of associative ideals would introduce an extra assumption for octonions.

For odd primes the proposed counts are
\[
M_2=1+\chi_{-4}(p),\qquad M_4=p+1,\qquad
\boxed{M_8=8(p^3+1)-28M_2}.
\]
Here $\chi_{-4}$ is $+1$ at $1\bmod4$, $-1$ at $3\bmod4$ and zero at 2. The Gaussian formula is the [sum of two squares law](https://crypto.stanford.edu/pbc/notes/numberfield/sumsquares.html). [Jacobi's square counts](https://websites.math.leidenuniv.nl/algebra/modularforms.pdf#page=45) give $r_4(p)=8(p+1)$ and $r_8(p)=16(1+p^3)$. In the associative quaternion order, equal images differ by one of the eight right units.

**Octonionic argument.** For odd $p$, equality of the images of $a,b$ implies $L_{\bar b}L_a=0\bmod p$. Put $E_i=L_{e_i}$ for the seven imaginary units. These skew matrices square to $-I$ and anticommute. The product expands on $I,E_i,E_iE_j$ for $i<j$. They are Frobenius orthogonal with squared norm 8. Products of one through four distinct generators have zero trace by conjugating by a generator inside the product for even length and outside for odd length. Independence survives every odd prime. The nonscalar coefficients are the minors of $a,b$ up to sign. Thus $a,b$ are proportional modulo $p$. Conversely proportionality gives equal reduced images and hence equal lattices.

Beyond the obvious pair $\pm a$, equality forces $a\cdot b=0$. The inner product is divisible by $p$ and strictly smaller than $p$ in magnitude. Then $\|a\wedge b\|^2=p^2$ and every minor is divisible by $p$. Exactly one minor is $\pm p$. Both vectors lie in the same coordinate two-plane. Each of the 28 such planes contributes eight vectors for a split prime, forming two classes of four under quarter turns instead of four sign pairs. No vector lies on an axis. This subtracts 56 classes at split primes and zero at inert primes. Only seven coordinate planes through the identity are the obvious unital Gaussian subalgebras. The count uses **all** coordinate planes.

At $p=2$ the multiplication table reduces to XOR of basis labels. Each norm-two vector has two occupied indices. The image is spanned by the paired sums for their nonzero XOR, giving $d-1$ different images.

| $p$ | $M_2$ | $M_4$ | $M_8$ |
|---:|---:|---:|---:|
| 2 | 1 | 3 | 7 |
| 3 | 0 | 4 | 224 |
| 5 | 2 | 6 | 952 |
| 7 | 0 | 8 | 2752 |

The side calculation enumerated the norm shells and compared reduced image spaces. At 5 the 2,016 octonionic vectors form 896 pairs and 56 quadruples. Recheck for other orders separately. Neither the Hurwitz count nor an $E_8$-order count follows from this argument.

### 2.2 The discrete Lie interpretation

For $L=\mathbb Z^2$, the lattices strictly between $pL$ and $L$ form $\mathbb P^1(\mathbb F_p)$, the $p+1$ neighbors of the standard vertex of the [Bruhat–Tits tree](https://math.huji.ac.il/~parzan/padic2023.pdf#page=14). See [Theory 201, §2](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-201.md). The quarter-turn $J(x,y)=(-y,x)$ selects Gaussian-stable lattices. The eigenline count is $1+\chi_{-4}(p)$, including the single line at 2. Since $\mathbb Z[i]$ is principal, these are exactly the Gaussian norm-$p$ images. The permutation trace with constants removed gives
\[
\operatorname{Tr}\big(J\mid\widetilde H_0(\mathbb P^1(\mathbb F_p),\mathbb C)\big)=\chi_{-4}(p).
\]
At odd $p$ the quaternion order reduces to $M_2(\mathbb F_p)$. The images of rank-one left multipliers are matrices whose columns lie in one specified line. This identifies the $p+1$ quaternionic images with a projective line after choosing a splitting. Multiplication by $i$ may be represented by $J$. Compare [the quaternionic projective-line count](https://escholarship.org/content/qt8k38q9kk/qt8k38q9kk.pdf#page=23). A local invariant line need not lift to a principal lattice in a different order. Preserve this local-to-global distinction.

## 3. From Gaussian directions to non-integer dimension

### 3.1 What the project had already studied

The [angular character and return study](../lvii_pilot/gln/angles.md) uses $\chi(z)=(z/\bar z)^2$ and $T=\chi^2$, circle returns, aperture overlaps and Hecke logarithmic derivatives. [Masks](../lvii_pilot/gln/masks.md) tested angular signs and residues on 39,175 split primes through one million. Preserve the hypotheses of its limiting joint-law argument. [Square spiral](../lvii_pilot/gln/square.md) distinguishes a Gaussian **coordinate norm** from the integer **spiral label**. The parity of $v_2(Nz)$ resolves the missing square-root sign. Side-labelled angular loss after centering is a cycle space, first of rank two at radius 180 in the reported full-side experiment. See [Conjugate labels](../lvii_pilot/gln/conjugate.md), [Twists](../lvii_pilot/gln/twists.md), [Global twists](../lvii_pilot/gln/global_twists.md) and [Probe space](../lvii_pilot/gln/probe_space.md). The search found no systematic comparison across all the orders and observers above.

### 3.2 Measured incidence

For an odd split prime write $p=z\bar z$ in $\mathbb Z[i]$. The two points $\chi(z),\chi(\bar z)$ have shortest separation in turns
\[
\alpha_p=\left\|\frac{4\arg z}{\pi}\right\|_{\mathbb R/\mathbb Z},
\qquad \beta_p=\tfrac12-\alpha_p .
\]
They are unchanged as an unordered pair under the Gaussian unit and conjugacy choices. The relative phase $(z/\bar z)^4$ has infinite order by unique factorization. Hence $\alpha_p$ and $\beta_p$ are irrational and strictly between 0 and $1/2$.

Move a fixed semicircular aperture uniformly around the circle. Retain the visible directions as isolated vertices of an augmented simplicial complex. Zero visible vertices give one dimension in reduced degree $-1$, one gives no reduced homology, and two give one dimension in degree 0. Integrating gives genuine module dimensions over $L^\infty(S^1)$ with Haar probability trace.

| Rational prime | Measured $\widetilde b_{-1}$ | Measured $\widetilde b_0$ |
|---|---:|---:|
| Inert | 1 | 0 |
| Ramified, with one distinct direction | $1/2$ | 0 |
| Split | $\beta_p$ | $\beta_p$ |

The two semicircles overlap in length $\beta_p$, as do their complements. By [Hecke angular equidistribution as reviewed by Rudnick and Waxman](https://arxiv.org/abs/1705.07498), folding the uniform phase gives limiting distribution $\Pr(\beta_p\le t)=2t$ for $0\le t\le1/2$ among split primes. This is a consequence of a known theorem for a declared observation window. It does not imply a law for prime labels in an Ulam spiral or a new statement about zeta zeros.

### 3.3 Finite observations, smooth projections and completion

Let $P$ denote the semicircle projection and $U$ implement rotation by $\alpha_p$. Then
\[
\tau(PUPU^*P)=\beta_p,\qquad
\tau(P-PUPU^*P)=\alpha_p.
\]
These are the retained dimension and the [Theory 170 compression defect](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-170.md) for $U,U^*$. Their sum is $1/2$.

For a finite set $S$ of split primes, allow the initial semicircle and rotations by all integer combinations of the relative angles. The group generated by measures of finite Boolean combinations is exactly
\[
G_S=\tfrac12\mathbb Z+\sum_{p\in S}\alpha_p\mathbb Z .
\]
All endpoints give the upper inclusion. The initial measure and pairwise overlaps give the reverse one. The family $1,(\alpha_p)_{p\in S}$ is rationally independent. Clearing denominators and exponentiating gives a multiplicative relation between Gaussian prime ratios. Each conjugate pair forces its own exponent to vanish. Consequently
\[
\operatorname{rank}_{\mathbb Z}G_S=1+|S|,\quad
G_S\cap G_T=G_{S\cap T},\quad G_S+G_T=G_{S\cup T}.
\]
This is a set-union and inclusion/exclusion law for the **groups** of attainable measurement differences.

For the irrational rotation algebra $A_{\alpha_p}$ the [Pimsner–Voiculescu and Rieffel trace range](https://msp.org/pjm/1981/93-2/pjm-v93-n2-p12-s.pdf) on projections is $(\mathbb Z+\alpha_p\mathbb Z)\cap[0,1]$. It excludes $\beta_p$. The sharp semicircle projection lives in the measurable model. Allow the single Gaussian phase $\chi(1+i)=-1$ as an extra half-turn. Together with the inverse relative rotation this gives a rotation by $\beta_p$, admitting a [smooth Powers–Rieffel projection](https://www.mathnet.ru/links/cfd7ebd0179db86c7f8f0e3c423c36eb/sigma894.pdf#page=3) of the required trace. The squared relative character of $1+i$ would lose this sign. The half-turn is a sufficient extra operation, with no uniqueness claim.

The [free ergodic irrational-rotation crossed product](https://www.math.ucla.edu/~popa/Books/IIunV15.pdf#page=23) is a type $\mathrm{II}_1$ factor. Its projection traces cover the full interval. Retain the generators to preserve arithmetic provenance. Equal traces by themselves give no map carrying the full incidence complex, its differential and multiplication to the smooth model. This transport remains open.

**RDIC predecessors.** [Theory 182](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory182.md) separates filtered incidence, trace dimension and persistence. [191](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory191.md) and [192](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory192.md) generate arithmetic real ranks from carries, valuations and places. [199](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory199-measured-psrdic.md) specifies the measured structure. [297](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory297-rdic.md) treats projection-resolving incidence and quaternionic rank $4t$. [315](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory315-rdic.md) realizes rank $8t$ with pointwise multiplication over central bounded sections. [316](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory316-rdic.md) classifies exact unital real-linear multiplicative folds. [362](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory362-rdic-adjudication.md) develops an actual smooth crossed product. Check bounded domains, traces and module actions when comparing these examples. An $L^2$ space need not be closed under multiplication.

## 4. Multiplication matrices, depth and the ambient geometry

### 4.1 Changing the ring changes the resolution

Use a characteristic-zero field $k$, the quadratic norm $q=\sum x_i^2$, the regular local ring $S=k[x_0,\ldots,x_{d-1}]_{(x)}$, $R=S/(q)$ and $M=\operatorname{coker}L_x$. Multiplication gives
\[
L_xL_{\bar x}=L_{\bar x}L_x=qI.
\]
Conjugation here is the composition-algebra involution extended linearly over $k$. The identity uses alternativity, which covers octonions. This is a matrix factorization over a **commutative** coefficient ring.

Over $S$ the map $L_x$ is injective by the displayed identity. The resulting length-one minimal resolution and [Auslander–Buchsbaum](https://stacks.math.columbia.edu/tag/090U) give
\[
\operatorname{pd}_S M=1,\qquad
\operatorname{depth}_S M=\operatorname{depth}_R M=d-1.
\]
Over $R$, alternating $L_x,L_{\bar x}$ gives an exact periodic resolution. Lift a kernel relation to $S$, write $L_xv=qw$ and cancel $q$ after multiplying by $L_{\bar x}$. The other step is identical. All entries vanish at the origin, proving minimality and infinite projective dimension. See [Eisenbud's hypersurface theorem](https://ssather.people.clemson.edu/fa11/790-3/eisenbud.pdf#page=18). Auslander–Buchsbaum requires a nonzero finite module of finite projective dimension. Its equality cannot be applied in the infinite case. It does not identify depth with a von Neumann trace.

Compare [Theory 116](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory116-factorization-boundary.md), [Theory 117, §3](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory117-dg-coderived-wall.md), [Theory 130's Koszul matrix](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory130-threefold-Koszul-matrix-factorization.md) and [Theory 146's split quadric](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory146-split-quadric-matrix-factorization.md). In particular 117 already uses the finite-projective-dimension hypothesis to force freeness and obtain a contradiction.

### 4.2 Lie geometry and indecomposability

Over a splitting field, a nonzero null vector gives a totally isotropic image of dimension $d/2$. Polarize the two multiplication identities at $x,y$ with nonzero polar pairing. They give exactness of the alternating maps at $x$. Both images are isotropic, forcing both ranks to be half. The projective null geometries are two points, $\mathbb P^1\times\mathbb P^1$ and a six-dimensional quadric for $d=2,4,8$. In the split octonions the point and the left and right families of four-planes enter the $D_4$ triality building, with conjugation conventions fixed as in [Cohen, Cuypers and Gramlich, §2](https://www.math.uni-kiel.de/algebra/de/ralf-koehl/public/triality.pdf). See [Baez on trialities](https://math.ucr.edu/home/baez/octonions/node7.html). The finite building, arithmetic lattices and smooth quadric require separate comparison maps.

A linear $T$ commuting with every $L_x$ satisfies $T(x)=xa$ for $a=T(1)$ and $(xy)a=x(ya)$. Thus the commutant is right multiplication by the right nucleus. Its dimensions are $2,4,1$. Over $\mathbb C$ the commutants are respectively $\mathbb C\oplus\mathbb C$, $M_2(\mathbb C)$ and $\mathbb C$. For the octonions this also follows from the basis argument below.

This controls indecomposable presentation blocks at the local origin. Lift any module idempotent to matrices satisfying $A L_x=L_x B$. Comparing linear terms gives $A_0=B_0$ from the coefficient of $x_0$, then commutation with every generator. A nontrivial direct summand must have a nonzero generator space modulo the maximal ideal by Nakayama's lemma. Conversely constant commuting idempotents split the presentation. Over $\mathbb C$ the minimal presentation sizes therefore break as $2=1+1$, $4=2+2$, and a single indecomposable 8. This statement concerns the module of the specified multiplication pencil. Polynomial irreducibility and irreducibility of a scalar element in an order remain separate.

## 5. Four independently adjustable octonionic directions

Index the extra generators by $i=1,\ldots,4$ and write $F_i=E_{i+3}$ to avoid confusing these coordinates with $E_1,E_2,E_3$. Keep the quaternionic constraints $[T,E_j]=0$ for $j=1,2,3$ and impose
\[
t_i[T,F_i]=0,\qquad i=1,\ldots,4.
\]
Write $B=k[t_1,t_2,t_3,t_4]$. The parameters describe which operations an observer must respect. They leave the multiplication table fixed.

### 5.1 The exact presentation

Let $D$ be the full matrix of these linear equations in the 64 entries of $T$, and put $C=\operatorname{coker}D^\top$. Each specialized fibre of $C$ is dual to the allowed observer space. Taking the kernel over the polynomial ring first would miss the jumps.

The seven imaginary multiplication matrices satisfy $E_iE_j+E_jE_i=-2\delta_{ij}I$. The 64 even ordered monomials form a basis of $\operatorname{End}(\mathbb O)$. Conjugation by each generator acts by $-1$ precisely when it belongs to the even subset. These distinct sign characters prove independence in characteristic different from two. The permanent conditions leave exactly the even subsets of the four additional indices. Multiplying each commutator equation by an invertible generator turns it into a conjugation difference. In this common basis the equations are diagonal by character, with each surviving label $S$ carrying the relations $t_i$ for $i\in S$. Thus
\[
\boxed{C=B\ \oplus\ \bigoplus_{i<j} B/(t_i,t_j)\ \oplus\ B/(t_1,t_2,t_3,t_4).}
\]
The three types have multiplicities $1,6,1$. At the origin, depth is $4,2,0$ and projective dimension $0,2,4$ respectively by regularity and Auslander–Buchsbaum. The equality between support codimension, number of independent conditions and projective dimension here uses coordinate complete intersections. An extension to arbitrary arity remains open.

Resolve each summand by its [Koszul complex](https://stacks.math.columbia.edu/tag/062D). For $z$ zero parameters the observer dimension is $1+\binom{z}{2}+\mathbf1_{z=4}$. The homology dimensions after specializing the **resolution** are

| $z$ | Degree 0 | 1 | 2 | 3 | 4 |
|---:|---:|---:|---:|---:|---:|
| 0 or 1 | 1 | 0 | 0 | 0 | 0 |
| 2 | 2 | 2 | 1 | 0 | 0 |
| 3 | 4 | 6 | 3 | 0 | 0 |
| 4 | 8 | 16 | 12 | 4 | 1 |

A block with any nonzero coefficient contracts. An all-zero block of length $r$ contributes $(1+u)^r$. At the origin the Betti polynomial is $1+6(1+u)^2+(1+u)^4$.

**A context fold.** Identify all four $t_i=t$. Ordinary base change gives $k[t]\oplus(k[t]/t)^7$ of projective dimension one at zero. Independent parameters give projective dimension four while the fully active and fully inactive endpoint dimensions still agree. Compare the derived pullback before replacing it by its degree-zero module. This is the operational difference between independent perturbations and a common control. See the [occurrence-derived fibre](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/koszul-occurrence-derived-fibre.md) and [Theory 134](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory134-graded-Koszul-reconstruction.md).

### 5.2 The historical tetrahedron and the Hodge star

[Theory 17, §6](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-17.md) treats the differential on ordered subsets. At unit coefficients it is the augmented simplex boundary, with Koszul degree $j$ corresponding to cellular dimension $j-1$. At a common zero its differential vanishes. The four-variable ranks $1,4,6,4,1$ are those of a single Koszul block. Its even exterior part has the $1,6,1$ dimensions of the surviving observer basis. This identifies vector spaces with ordered bases. Clifford multiplication and exterior multiplication differ on repeated generators.

Classical [Koszul self-duality](https://ssather.people.clemson.edu/DOCS/FreeResolutions_F19_200114b.pdf#page=48) uses the perfect wedge pairing into the determinant line. Give the four axes an oriented orthonormal metric and write $\Omega=F_1F_2F_3F_4$. In the historical convention
\[
\Omega=\operatorname{diag}(I_4,-I_4),\qquad
\star(F_iF_j)=-F_iF_j\Omega .
\]
Indeed $\star(12)=34$, $\star(13)=-24$, $\star(14)=23$ in compressed bivector notation. The operator distinguishing the two quaternionic halves implements the complementary-pair action. The self-dual and anti-self-dual three-spaces give the familiar splitting of $\mathfrak{so}(4)$. This calculation concerns the six bivector directions in the unrestricted eight-dimensional observer fibre. A general active subset need not be star-stable. The full direct sum has self-dual blocks of different lengths and no single palindromic Betti vector.

Compare [Theory 156](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory156-naive-koszul-curvature.md), [157](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory157-residual-Koszul-extension.md), [160](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory160-simplex-boundary-koszul.md), [162](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory162-koszul-comparison.md) and [179](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory179-Koszul-transfer-history-bridge.md). The present differential uses commuting scalar coordinates. Direct substitution of noncommuting multiplication operators requires a new square-zero or curvature calculation.

## 6. Measured resolutions and the angular experiment

Take bounded measurable parameter functions on a probability space $(X,\mu)$, and let $Z_i=\{t_i=0\}$. Specialize the global polynomial resolution as a finite complex over $L^\infty(X)$. Use reduced Hilbert-module homology, taking closures of images. Fibrewise projections are measurable and the trace integrates their ranks. This yields
\[
\boxed{
\mathcal B_\tau(u)=1+\sum_{i<j}\mu(Z_i\cap Z_j)(1+u)^2+
\mu(\cap_i Z_i)(1+u)^4 .
}
\]
The constant term is the measured observer dimension. Resolution degrees remain integral. No uniform bound on fibrewise inverses near a zero, equality with unreduced homology or general measured Auslander–Buchsbaum theorem is assumed.

Uniform even and odd parity distributions on four inactivity bits agree on the joint law of every proper subset. The exact measured Betti vectors are
\[
(21/8,7/2,9/4,1/2,1/8),\qquad (5/2,3,3/2,0,0).
\]
Their difference is $(1+u)^4/8$. This isolates a four-way term, giving a concrete transfer to digits, joint restoration, inclusion/exclusion, Jones geometry and arithmetic cohomology. The comparison concerns marginal laws. Simultaneous readings on the same history are stronger.

**Chosen Gaussian coupling.** For the two conjugate angular observations of §3 let each control two $t_i$, with inactivity when the direction is outside the moving semicircle. This grouping is a proposed experiment. There are two within-pair intersections of measure $1/2$, four cross-pair intersections of measure $\beta_p$, and a fourfold intersection of measure $\beta_p$. Consequently
\[
\mathcal B_p(u)=1+(1+4\beta_p)(1+u)^2+\beta_p(1+u)^4,
\quad b_0=2+5\beta_p,\quad b_4=\beta_p.
\]
The limiting distribution of $b_0$ among split primes is uniform on $[2,4.5]$ under this coupling. Compare different apertures, independent labels and other frames before claiming intrinsic status.

| $p$ | $\alpha_p$ | $\beta_p=b_4$ | $b_0$ |
|---:|---:|---:|---:|
| 5 | 0.409666 | 0.090334 | 2.451672 |
| 13 | 0.251332 | 0.248668 | 3.243341 |
| 17 | 0.311917 | 0.188083 | 2.940417 |
| 29 | 0.484476 | 0.015524 | 2.077621 |
| 37 | 0.210274 | 0.289726 | 3.448631 |
| 41 | 0.140893 | 0.359107 | 3.795534 |

## 7. Sharp height bounds and the price of retaining a scheme

Use the four real or complex parameters of §5. Let $\Sigma_j$ mean at least $j$ inactive directions and let $e_i$ denote elementary symmetric polynomials in the four parameters. The closed loci below refer to jumps in the dimension of the multiplication commutant. Scalar commutant is the chosen test.

| Locus | Observer dimension at least | Component height | Equations cutting out the algebraic set |
|---|---:|---:|---|
| $\Sigma_2$ | 2 | 2 | $e_4,e_3$ |
| $\Sigma_3$ | 4 | 3 | $e_4,e_3,e_2$ |
| $\Sigma_4$ | 8 | 4 | $e_4,e_3,e_2,e_1$ |

After one coordinate vanishes the next highest elementary symmetric polynomial is the product of those remaining. Induction proves sufficiency. Each component is a coordinate subspace of codimension $j$, so [Krull's height theorem](https://math.mit.edu/classes/18.705/2026fa/LectureSlides13.pdf#page=2) proves necessity over an algebraically closed field with algebraic set equality. It bounds the number of equations in the declared ambient ring. It does not bound a representation with arbitrary additional variables or a real-only test using positivity.

For $\Sigma_2$ the reduced ideal is
\[
I=(t_1t_2t_3,t_1t_2t_4,t_1t_3t_4,t_2t_3t_4).
\]
The three precise costs are **one** equation over the reals by summing the squares of the cubics, **two** equations over $\mathbb C$ for the point set, and **four** generators to preserve the reduced ideal. The four independent minimal cubics force the last bound.

The complete intersection $(e_3,e_4)$ has quotient resolution ranks $(1,2,1)$. At a generic two-plane take the other two coordinates to be units. The equations reduce locally to $ab=0$ and $a+b=0$ for the two vanishing coordinates, giving length two. The reduced quotient has ranks $(1,4,3)$. If $m_i=\prod_{j\ne i}t_j$, its three syzygies equate $t_i m_i$ to $t_4m_4$ for $i=1,2,3$. Reducing a general relation modulo each $t_i$ forces divisibility by $t_i$, proving generation and independence.

[Theory 70, §5](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-70.md) already treated the uniform matroid $U(2,4)$ appearing here. Its independence complex is the tetrahedral one-skeleton $K_4$ with these four minimal nonfaces. Hochster's labelled formula sees each missing triangle and the three cycles on the full vertex set. Compare the [subword Hochster calculation](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/subword-stanley-reisner-hochster.md). Distinguish the reduced support resolution, the thickened complete intersection and the observer module in §5. They answer different questions.

## 8. The topology of the transition and of motion around it

In the real parameter space let $L=\Sigma_2\cap S^3$. Six coordinate planes give six great circles meeting at the eight signed coordinate axes. The resulting graph is the one-skeleton of the 16-cell, or cross-polytope. Its sign quotient is $K_4$ of §7. Radial projection identifies the boundary of the cross-polytope with $S^3$. Removing the one-skeleton leaves a space retracting to the dual graph $Q$, the one-skeleton of the tesseract. In the barycentric subdivision, contract to the subcomplex on faces of dimension two and three.

| Graph | Vertices | Edges | Valency | Cycle rank |
|---|---:|---:|---:|---:|
| $L$ | 8 | 24 | 6 | 17 |
| $Q$ | 16 | 32 | 4 | 17 |

[Alexander duality](https://pi.math.cornell.edu/~hatcher/AT/AT-doublepage.pdf#page=133) gives $H_1(S^3\setminus L,\mathbb Z)\simeq H^1(L,\mathbb Z)$. The linking pairing between full integral cycle lattices is perfect. The complement retracts to a graph, so its fundamental group is free of rank 17. Keep ordered histories for tests beyond abelianized winding.

For $m\ge1$ put $\gamma_m(\theta)=(1,1,\cos m\theta,\sin m\theta)$. Every path has only scalar compatible observers throughout, with fibre Betti vector $(1,0,0,0,0)$ and the same full parameter distribution under uniform time sampling. Yet
\[
\frac1{2\pi}\int_{\gamma_m}
\frac{t_3\,dt_4-t_4\,dt_3}{t_3^2+t_4^2}=m.
\]
There are six such coordinate winding readings. Small meridians about generic points of individual planes realize the six unit readings separately. The map on $H_1$ is surjective onto $\mathbb Z^6$ with a rank-eleven kernel. This gives a direct test of the claimed sufficiency of angular, spiral, braid and RDIC observations. It concerns a parameter space of the multiplication experiment. A map from an actual moving spiral is a separate task.

## 9. Integral linking, signs and the Hodge star

Let $G=(\mathbb Z/2)^4$ flip coordinate signs. Label a character by the subset on which it takes the product of those signs. The rational eigenspace dimensions, **summed by support size**, are

| Support size | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| $H_1(L)$ | 3 | 8 | 6 | 0 | 0 |
| $H_1(Q)$ | 0 | 0 | 6 | 8 | 3 |

Each sign reversal changes the ambient orientation. Linking therefore pairs complementary characters. Separate the integral lattice in each rational eigenspace by intersecting with the full integral cycle lattice, then take the direct sum. This operation can have nontrivial index. Brackets below denote multiplicity.

| Inclusion of the separated lattice | Smith factors | Index |
|---|---|---:|
| Into $H_1(L,\mathbb Z)$ | $1^{[6]},2^{[8]},4^{[3]}$ | $2^{14}$ |
| Into $H_1(Q,\mathbb Z)$ | $1^{[3]},2^{[8]},4^{[6]}$ | $2^{20}$ |

The linking matrix in the following separated bases is four times a signed permutation. Its Smith factors are $4^{[17]}$. The check $2^{14}2^{20}=4^{17}$ agrees with unimodularity before separation. This is a candidate for an arithmetic tensor geometry (ATG) comparison. It is an index computation with a specified choice of harmonic sublattices, without a deduction about wire cost.

### Reproduction of the cycle calculation

1. Orient the cross-polytope edge $(i,j,a,b)$ from $a e_i$ to $b e_j$ for $i<j$, $a,b=\pm1$. In the trivial sector take the three oriented triangles through axis 1 on $K_4$, copying each coefficient to all four sign choices. For the singleton character $r$, take edges directed outward from axis $r$, weighted by the sign on $r$, and take differences between two neighboring axes using the smallest available neighbor as reference. This gives two cycles per $r$. For character $ij$ use the four edges on that pair with coefficients $ab$. The vertex boundary equations give exactly these primitive bases.
2. Orient each cube edge along $i$ from $x_i=-1$ to $+1$ at the other fixed signs. For each character $S$ of size at least two take $i=\min S$ and one $j\in S\setminus\{i\}$. Use edges in direction $j$ with coefficient $\prod_{h\in S\setminus\{j\}}x_h$ and in direction $i$ with coefficient $-\prod_{h\in S\setminus\{i\}}x_h$. Every other edge has coefficient zero. The boundary condition sums the direction coefficients to zero. Differences from $i$ span the primitive integral solutions.
3. For each graph project cycles to non-tree edges of a spanning tree. These give integral coordinates since a tree has a unique path between endpoints. Compute the Smith form of the resulting $17\times17$ integer matrix. The side check also used the full edge arrays as a cross-check.
4. Fill the cube cycle by the four oriented $ij$ squares, holding complementary coordinates $k<l$ at $a,b$. Weight each square by $\prod_{h\in S\setminus\{i,j\}}x_h$. Its radial projection meets the cross-polytope in the corresponding $kl$ edge with local sign $ab\,\operatorname{sgn}(k,l,i,j)$, using outward orientation of $S^3$. Evaluate each $L$ cycle against these fillings. The six pair cycles give the signed complementary Hodge pattern. The side check found 272 zeros, ten $+4$ and seven $-4$ entries with these orderings. Individual signs depend on orientations.

This distinguishes ordinary integral linking from the cost of insisting on separately integral Fourier modes. Compare the independent factor of four in the [CM Hodge measurement](../campaign54_hodge.md). A structural identification needs an actual map between the two lattices.

## 10. Triality and the self-dual 24-cell

The normalized midpoints of the 24 edges of $L$ are $(\pm e_i\pm e_j)/\sqrt2$, the normalized $D_4$ roots. Its eight vertices and the sixteen normalized cube vertices together form the 24 unit Hurwitz quaternions of the [regular 24-cell](https://math.ucr.edu/home/baez/platonic.html). Partition them into the signed coordinate axes, the even-parity half-sign vectors and the odd-parity half-sign vectors. The latter two have entries $\pm1/2$.

Use exactly the [Campaign LVII triality matrix](../lvii_pilot/gln/triality.md). Put $u=(1,-1,-1,-1)^\top$, $s=\operatorname{diag}(1,1,1,-1)$ and $z=(I-uu^\top/2)s$. The order-three map $z$ cycles the three eight-point frames. All three cross-polytopes have the same normalized edge midpoints. The combined vertex-to-midpoint graph has 48 vertices, 144 edges, is connected, and has cycle rank **97**. Each frame gives 24 edges before subdivision, each midpoint touches two endpoints per frame, and the shared midpoints connect the frames. The side check reproduced the three frames, the common midpoint set and the six fixed roots of the rotation. Compare [the project triality cycle study](../lvii_pilot/gln/cycles.md).

This is a finite geometric action of the same root-datum matrix. A transport to the actual representation-theoretic parameters, the octonionic multiplication law or an integral Langlands comparison remains to be constructed. Preserve the distinction between the 24 Hurwitz units here and the coordinate orders used in §2.

## 11. Discovery plan for the main thread

### Priority A. Reproduce the smallest connected experiment

1. Freeze multiplication, orientation, left/right, observer, units, trace and field conventions. Rebuild the multiplication tables from §2. Verify the norm matrix identities coefficientwise, odd-prime shell counts and the exception at 2. Compare the projective-line and image-space maps with a labelled basis. Test the counts outside the small panel. Keep Hurwitz and integral octonion orders separate.
2. Rebuild the 64 even Clifford matrices. Verify the conjugation signs and $\Omega$, then recover the observer module from the **transpose** presentation. Compare the direct constraints at all 16 activity masks to the specialized Koszul resolutions. Check the even/odd marginal example and a parameter identification before and after derived base change. Independently test the reduced ideal, the two-equation thickening, and a real-only test.
3. Reproduce both graph complexes with actual incidence matrices and check the signs of the oriented fillings in §9. Compute the linking form in full integral bases first. Then apply the two harmonic lattice restrictions. Test invariance under changes of tree and sign convention. Determine the cheapest additional observations that recover the eleven hidden cycle directions. Compare position-only, ordered and adaptive readings.
4. Independently reproduce the Gaussian rotation data, the measured Betti polynomial and the transition between Boolean, smooth and measurable observers. Check reflection, ramification, normalization and shared versus independent apertures. Preserve the existing distinction between prime-ideal norm and spiral label.

### Priority B. Seek transfers that could fail

| Research direction | Proposed test and decisive evidence |
|---|---|
| Discrete Lie, Coxeter, representations and Langlands | Compute integral triality action on the 97-cycle graph. Transfer marked flags and orientation to the $D_4$ building and compare with its $G_2$ geometry. Test higher-rank and noncommuting compatible operations. Demonstrate equivariance of the proposed maps. [Theory 252](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory252-w33-normalizer.md) gives a finite normalizer precedent. |
| RDIC and discrete–smooth geometry | Construct a smooth representative carrying incidence, multiplication and transport across the aperture boundary. Compare trace, spectral, Hausdorff and filtration dimensions independently. Study a measured depth formula only after defining the coefficient category, domains and finiteness conditions. |
| Knots, braids, chiral geometry, folds and search | Build explicit paths with identical six windings but distinct classes. Then test commutators with identical abelianization. Use continuation witnesses, ordered readings, relative periods and compatible covers. [Oriented loop example](../campaign59_edge.md). |
| Angles, Niven, returns, Ulam, harmonics and zeta | Compare finite-order and irrational phases, marked first returns, prime-ideal Euler products and actual moving-center data. Preserve coordinate norms, integer labels, radii, signs and the coarser spiral centering. Use matched controls before claiming distributional or predictive information. |
| Moving frames, Julia dynamics and octonions | Feed the hidden cycles into explicitly transported directions. Compare winding, holonomy, associator and complex critical-orbit decisions. Check whether each observation is invariant under allowed frame changes. [Moving octonion study](../campaign56_octonions.md). |
| Hodge, digits, arithmetic cohomology and union geometry | Transfer the four-way marginal obstruction to actual incidence datasets. Compare the labelled Hochster invariant, orientation, local-to-global obstructions and primitive classes. Test the intersection law for the Boolean angle groups. [Sheaf and determinant example](../campaign54_pinch.md). |
| Polynomial and Jones atlases, gadgets and rotations | Distinguish equations defining a point set from ideal generators and extension data. Track variables, degrees, auxiliary coordinates and permissible coefficient changes. Compare resolution cost before and after tying parameters together. For gadgets require actual legal compositions and a map of intermediate computations. [Quarter-turn gadget measurements](../campaign59_multiply.md). |
| Factorization and ATG | Compare empty refinement spaces, operator indecomposability, Smith profiles and costs of keeping compatible labels. Test tensor powers only after specifying the local maps and resource. Separate the geometry of known configurations from an algorithmic claim. |

### Recurring GoC protocol

Start with known topology, arithmetic, metric and angles, differential structure, algebra, symmetry, measure and operational cost. Ask which contexts were supplied externally. Make one change at a time and record the map, first lost distinction and a recovery witness or lower bound.

- Which proper intermediate configurations are legal, and under which symmetry or unit equivalence?
- What is the topology of the locus where the decomposition changes, and what is the topology of its complement?
- What does self-duality exchange, and which orientation, metric and integral normalization does it need?
- Which distinctions survive point-set, scheme, derived, smooth and measured observations?
- What is the sharp equation count in the chosen ambient geometry? Which directions are independently adjustable?
- What can a path reveal when every instantaneous measurement agrees? Which joint laws escape all proper marginals?
- Which deep connections between recurring lines have appeared, and which maps or counterexamples would make them operational?

Keep the established recurring frontier and its omissions summary. Record untested cases, rejected identifications and any transferred assumptions explicitly.

### Evidence checklist and open boundaries

The side calculations used the small norm shells at $2,3,5,7$, angular cuts at $2,3,5,7,13,17,29,37,41$, interval checks at finite rotation horizons, the multiplication identities and commutant ranks at $3,5,7,11$, the 64 Clifford signs and orthogonality, exact parity enumeration, the two cycle bases and integral Smith calculations, oriented square fillings and the three-frame incidence check. The smooth projection theorem is imported. A numerical ramp check alone would not prove smoothness. Independent replay software remains to be written.

The proposed common object remains a research hypothesis. The strongest existing bridge in this discussion is a single explicit family with four observables. Height constrains the number of ambient equations, projective dimension measures the length of resolutions under its hypotheses, linking detects histories, and the trace measures visibility. Whether these observations determine a shared geometry across other contexts is the question to test.
