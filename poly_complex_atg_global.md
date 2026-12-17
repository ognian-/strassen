# Buildings, moment maps and perfectoid coefficients in poly_complex and ATG

**Second comparison · 17 December 2026**

The [first comparison](poly_complex_atg.md#12-other-receiving-theories) treated these three lines mainly as tests of what a tensor price might miss. Each also shares a specific construction with the OpenAI papers. A question connects the three. **Which changes of coordinates can we choose independently?** The answer changes when we pass from a tensor to a loop, from a single apartment to a building, or from separate reductions to a compatible tower.

| Line | Shared mathematics | Extra structure that matters in `poly_complex` | Calculation here |
|---|---|---|---|
| [Discrete Lie groups](#2-discrete-lie-groups-and-buildings) | Log singular values, Euclidean apartments and convexity under a change of basis | Chamber incidence, isotropy and actions on chains and boundaries | Recover a squared building distance from a local price curve |
| [Categorical Kähler geometry](#3-categorical-kähler-geometry) | Balancing a positive metric under a group action | A common vertex frame, the adjoint, relations and compatibility of moves | Exhibit a moment defect that one placement sees and another misses |
| [Perfectoid coefficients](#4-perfectoid-coefficients) | The same evaluation of Witt vectors and its first infinitesimal layer after a choice of roots | Integral representatives, transition maps and the chosen untilt | Compute the loss of integrality all the way up the root tower |
| [Condensed mathematics](#6-which-completion) | Passing from finite tests to a uniform assertion | The tensor category, the functor and the objects used to test equality | Give an exact uniform Smith criterion for one ordinary completion |

**Main result of this comparison.** Two polynomial matrices from Theory 432 have identical local two-site prices at **every scalar specialization**, at every finite place and scale. Keeping the value and first derivative together separates them. [Section 5](#5-a-first-jet-separates-two-extensions) proves a classification for constant extension parameters under invertible polynomial changes of basis and follows all four classes through the Theory 433 tower. [Section 7](#7-one-example-through-all-three-lines) follows a different example, the actual link of a building vertex, through all three research lines.

**Scope and evidence.** I used the same [continuation][pc] and [OpenAI release][history] as the [first comparison](poly_complex_atg.md#1-how-to-use-this-reference), including the December 14 application papers. Here ATG includes applications that add their own constructions. I distinguish those from the axioms of a placed tensor functional. I read selected arguments and later decisions. The SHA-256 digests of the three public JSON records for [Work 42048][star], [43200][pd432] and [43204][pd433] match the local evidence manifests. The source claims retain [OpenAI's qualifications][openai] and the continuation's [late scope decisions][last]. This is neither a proof audit nor a priority claim. All results labelled **derived** are calculations in this note. The [finite tests](test_global_comparison.py) exercise examples without replaying the large archive.

## 1. What a price can recover

A [placed tensor][placed] has a position for each index. I use *price* for the logarithmic value assigned by a tensor functional. Indices at one point may be grouped. Integral linear maps there cannot increase the functional. A direct sum uses disjoint blocks at every participating point. Its price is a log-sum-exp with scale given by half the perimeter of the convex hull. For a common binary label at the points of $S$ this gives $W(S)\log 2$. Unsubscripted logarithms are natural.

The [simultaneous comparison][laws] uses one geometric functional $H$ and a law at each prime. One realization can evaluate the whole family of tensors and scales before averaging. For nonzero integral tensors the expected losses $H-P_{p,\lambda}$ sum over primes to at most $\lambda h_\infty$, where $h_\infty$ averages log Frobenius norms over embeddings. A common law leaves open the separate question of choosing compatible bases, lifting maps and minimizers.

For a nonzero integer matrix $A$ with its two legs at distance one, the [exact formula][smith] is independent of the random choice. Write $d_1,\ldots,d_r$ for the nonzero Smith factors and $e_i=v_p(d_i)$, with $v_p(p)=1$. Then

$$
H(A)=\log r,\qquad
Z_p(A,\lambda):=\exp P_{p,\lambda}(A)=\sum_{i=1}^r p^{-\lambda e_i}.
$$

I call $Z_p$ the mass and set it to zero for the zero matrix. Viewing $Z_p$ as a polynomial in $p^{-\lambda}$ recovers all local multiplicities. At $\lambda\to\infty$ it tends to rank modulo $p$. At $\lambda\downarrow0$ it tends to rational rank. Neither endpoint alone determines the intermediate curve.

**Derived.** For invertible square $A$, let $P=\log Z_p$ and take right derivatives at zero. Differentiating the finite sum gives

$$
-P'(0)=(\log p)\,\overline e,\qquad
P''(0)=(\log p)^2\operatorname{Var}(e),\qquad
r\big(P''(0)+P'(0)^2\big)=(\log p)^2\sum_i e_i^2.
$$

Here $\overline e$ is the arithmetic mean and the variance uses denominator $r$. The last quantity is precisely the squared log singular value norm in the December 14 determinant argument at scale one. Removing the uniform scalar direction leaves $rP''(0)$. For a rational relative basis matrix, clear denominators and subtract the known common valuation shift. This identifies a **distance** from a curve. Its endpoints in the building and their marked directions still have to be supplied.

## 2. Discrete Lie groups and buildings

### Three geometries that recur in the papers

1. **Positions of tensor legs.** The [adelic comparison][cat] embeds spectral spaces into complete geodesic CAT(0) spectral spaces. A leg moves along a geodesic and the value is convex. A Euclidean plane has the width above. The theorem starts with spectral functionals. An arbitrary building with its CAT(0) metric alone does not give those functionals.
2. **Metrics on presentations.** In the [finite-register argument][shear], a change from reading $Y$ to reading $Y-fX$ changes a Busemann function. With the stated temperature bounds on the product, zero defect detects invariance under the shear. The subgroup and quotient defects together are bounded by the original defect. The proof also tests a proposed product by exchanging one register between two copies. This is close to checking that a decomposition into labels actually preserves independence.
3. **Norms on coefficient spaces.** The [determinant lemma][det] uses integral isometries on distinguished legs, simultaneous invariance of the tensor value after arbitrary basis changes, and bounded spanning of the matrix units on each leg. For tuples of basis changes let $f$ be the sum of squared log singular values. Its [midpoint construction][midpoint] gives

$$
 f(C)\le \tfrac12(f(A)+f(B))-\tfrac14 f(BA^{-1}).
$$

The determinant values interpolate and the tensor value is bounded by the mean. The proof uses formal scalars of arbitrary real weight for half steps. For an $\varepsilon$-minimizer $M$ at fixed determinant values and under a tensor-value ceiling, compare $M$ and $MU$. The [conclusion][near] is $f(MUM^{-1})\le4\varepsilon$ simultaneously for the specified symmetries. The spanning hypothesis then turns control of symmetries into control of arbitrary matrix units. This is the closest direct use of Bruhat–Tits geometry. It does not construct an action on a particular simplicial chain complex.

### Why the apartment address survives

[Theory 103][t103] clips a nonnegative log-weight coordinate $r$ into $c=\min(1,r)$ and $e=(r-1)_+$. The sum recovers $r$, and distances add in the split $\ell^1$ metric. A shear of the coordinate system can keep the visible prefix and both numbers while changing the valuation of a named polynomial. [Theory 104][t104] retains transitions and stabilizers on overlaps.

**Derived.** Even before changing apartments, using $(c,e)$ as literal planar positions changes an ATG cost. The three collinear positions $0,1,2$ give width $2$. Their images $(0,0),(1,0),(1,1)$ give width $1+\sqrt2/2$. Multiply each by $\log 2$ for the shared bit. To preserve this cost, reconstruct $r$ first or justify a new metric. In particular, preserving the path length of two successive moves does not preserve the price of sharing a label across all three sites.

The later work makes the difference between addresses and observables quite explicit.

* [Theories 233][t233] and [234][t234] retain 81 apartment choices through a chamber in the $\mathrm{Sp}_4(\mathbb F_3)$ example and a 78-dimensional complement to the type aggregation. An exact transition on types can discard almost all the response space. [Theory 152][t152] separately shows how the central quotient changes the rank-one fusion rule.
* [Theory 357][t357] reports rational building and flag maps for a specified correspondence with coefficient gauges. [Work 42048][w389] gives an actual $\mathbb Q_2$ star. [Work 42436][w413] extends bounded boundary operators to a chosen Hilbert complex with squared norm bounds 28 and 9. These are progressively stronger tests of the maps being compared.
* [Work 42456][w414] gives a sharp obstruction. On the old bilateral counting orbit $U^{2^k}$ tends weakly to zero. On the proposed strongly continuous unitary target the same powers tend strongly to the identity because the unipotents converge to the identity in the group. A bounded intertwiner would therefore have every image vector equal to zero.
* [Theory 423][t423] reports a positive unital boundary kernel of rank 196 on 7,168 cylinders. It intertwines four compact shears. A later [rank-372 symmetrizer][w434] breaks two intertwining squares upon composition. Even positivity and a large image do not secure covariance.

The remaining [Lie questions][lie] separate an equivariant chain map, measurable boundary comparison, globalization across apartments and arithmeticity with the required covolume hypotheses. ATG offers an estimate on displacement under specified hypotheses. `poly_complex` asks whether the proposed representation actually exists and transports the marked data. Before invoking a metric estimate, test $d'T=Td$ and $T\rho(g)=\rho'(g)T$ on overlapping panels, with their stabilizers and orientations retained.

## 3. Categorical Kähler geometry

### What is balanced

The projective-line application gives a more specific comparison than convexity alone. Its [optimal archimedean metric theorem][metric] takes weighted complex rows $z_i$ of length two, with normalized masses $p_i$. For a determinant-one change of frame $L$ put

$$
 b_i=z_iL/\|z_iL\|,\qquad S=2\sum_i p_i b_i^* b_i .
$$

The [minimization argument][balance] drives $S$ to the identity. For a traceless Hermitian $D$, the derivative of $\sum_i p_i\log\|z_iL\exp(tD)\|$ at zero is $\tfrac12\operatorname{tr}((S-I)D)$. This is a moment equation for weighted lines. In the complex metric problem all Hermitian directions are available. For the real problem the paper assumes a conjugation-invariant weighted list. The equivalent edge problem assigns mass $q_{ij}$ only to independent pairs with $\sum_j q_{ij}=2p_i$. At half the mass on one line the infimum can be finite and unattained, for example when the remainder occupies two other lines. Approximate balancing and existence of a minimizing metric have separate tests.

The [categorical comparison nerve][nerve] concerns a different group action. It records a bounded result for the five-generator presentation groupoid in its Conjecture 5.8 and a finite split-apartment result for 7.10. A [linear change of generators][frames] can use a positive metric $W$ with $T^*WT=I$. In contrast, the [graph move][graph] adjoining $c=ba$ contributes the variation $\delta b\,a+b\,\delta a$. In a loop model the additional moment is $[ba,(ba)^*]$. The relation and its derivative must travel together.

**Derived.** For a nonzero family of loops $B_i$ at a common vertex and Hermitian $D$,

$$
\left.\frac{d}{dt}\right|_{0}
 \log\left(\sum_i\|e^{tD}B_i e^{-tD}\|_F^2\right)^{1/2}
 =\frac{\operatorname{tr}\big(D\sum_i[B_i,B_i^*]\big)}
        {\sum_i\|B_i\|_F^2}.
$$

Expand the derivative as $DB_i-B_iD$ and cycle the trace. In an eigenbasis of $D$ the second derivative is twice the variance of $d_j-d_k$ with weights proportional to $|(B_i)_{jk}|^2$. Both this calculation and Section 1 differentiate a log of a positive sum. Here the variable is a common change of frame and the weights use entries in that frame. There the variable is the price scale and the weights use invariant factors. Testing all traceless Hermitian directions recovers the normalized traceless moment, including off-diagonal entries. Testing just the coordinate torus misses those entries.

### An RDIC example with a placement that works

For $b_i=c_i a$, [Theory 297][t297] gives the exact difference between the new and old loop moments

$$
\sum_i[b_i,b_i^*]-[a,a^*]
=\Phi(aa^*)-aa^*-a^*(K-I)a,\qquad
\Phi(x)=\sum_i c_i x c_i^*,\quad K=\sum_i c_i^*c_i .
$$

Even both Parseval identities leave the fixed-point test $\Phi(aa^*)=aa^*$. Requiring it for every $a$ forces $\Phi$ to be the identity since positive matrices span. A single representation may require far fewer tests. [Theory 147][t147] adds the multiplicative defect $E(a^*b)-E(a)^*E(b)$, which tracks whether products also pass through an observer.

**Derived from the Theory 297 example.** Put $a=E_{11}$, let $X$ exchange the two coordinates and $Z=\operatorname{diag}(1,-1)$. Compare the two frames below. Both have $\Phi(I)=K=I$. To use integral tensors clear the common denominator and represent the split as $\sum_i e_i\otimes(5c_i a)$, with labels for generator, output and input.

| $(5c_1,5c_2)$ | Original-scale moment difference | Generator and output together | Generator and output one unit apart |
|---|---|---|---|
| $(3I,4Z)$ | $0$ | One primitive column | Smith factors $(1)$ |
| $(3X,4Z)$ | $\operatorname{diag}(-9,9)/25$ | One primitive column | Smith factors $(1,12)$ |

The input is supported on its first coordinate, which can be projected and reinserted integrally. When the two remaining labels coincide spatially, the columns differ by a permutation and have norm five. When separated, the vectors of lengths three and four are parallel in one case and orthogonal in the other. The second case gains $\log 2$ geometrically and $\log(1+|12|_p^\lambda)$ locally. No trace test distinguishes them.

**Limit of this remedy.** The single loops $A=\operatorname{diag}(2,1)$ and $XA$ have equal prices at every placement of their two legs, since the output permutation and its inverse are integral. Yet $[A,A^*]=0$ and $[XA,(XA)^*]=\operatorname{diag}(-3,3)$. A loop identifies its two copies of the vertex space. An ordinary tensor permits independent transformations of the ends. Even the whole family of prices on this tensor forgets the identification. A useful extension would supply a marked pairing and require simultaneous transport of the operator and pairing.

The [off-diagonal and geometric obligations][kahler] survive this example. [Theories 222][t222] and [225][t225] show that a reverse operation may need a nonlocal Gram adjoint and can leak out of a proposed quotient. [Theories 410–413][late] distinguish coefficients in $E$ from self-morphisms with coefficients in $\operatorname{End}(E)$. [Work 43205][w433k] tests a graded linking pairing on two relation lattices. A comparison that preserves only the diagonal mass cannot substitute for these maps. The same issue arises for a Hodge filtration when one changes the object on which the filtration lives.

## 4. Perfectoid coefficients

### Where the same ring really occurs

[Theories 105][t105] and [192][t192] treat Witt carries and compact/discrete duality. The closer match is [Theory 195's explicit untilt][untilt]. Choose compatible roots of 3 and write

$$
 K_\infty=\widehat{\bigcup_n\mathbb Q_3(3^{1/3^n})},\qquad
 t=(3,3^{1/3},3^{1/9},\ldots).
$$

The [kernel record][kernel] uses $W(\mathcal O_{K_\infty^\flat})$, $\theta([x])=x^\sharp$ and generator $[t]-3$. Embed the tower in $\mathbb C_3$. Inclusion of the compatible sequences followed by Witt functoriality gives a map into $A_{\rm inf}=W(\mathcal O_{\mathbb C_3^\flat})$ commuting with evaluation. With matching roots the generator goes to the **negative** of $\xi=3-\langle3\rangle$ in the [projective-line paper][slots]. The sign matters for first derivatives. This is a concrete map of the chosen rings. It does not assert equality with the larger ring or independence of the untilt.

The papers use this idea at three levels.

* [Simultaneous comparison][finitewitt] constructs two lifts of $p$ in a finite Witt ring. Their difference $X$ lies in the evaluation kernel. Powers of $X$ suffice for the construction without a description of the entire kernel.
* The [powerful-progressions paper][prism] works with the actual infinitesimal thickening. Under extension of the local field the kernel generator changes by a factor whose evaluated valuation measures the different. After inverting $p$, algebraic elements lift uniquely to the square-zero thickening.
* The [projective-line calculation][slots] uses $\theta_s=\theta\varphi^s$ and $\xi_s=\varphi^{-s}\xi$. It reads several orders at several Frobenius shifts of **one** lattice. It restricts later readings to the kernels of earlier ones. This is a concrete precedent for requiring successive corrections to preserve what has already been solved.

### The cost of the first layer up the explicit tower

**Derived.** Use the [two-layer definition][layers], which includes a square-root example. Let $e=3^n$, $t_n=3^{1/e}$, and choose compatible brackets $b_n=\langle t_n\rangle$ with $b_n^e=3-\xi$. In $A_{\rm inf}[1/3]/(\xi^2)$ write $\widetilde t_n$ for the algebraic lift. Since $\widetilde t_n^e=3$, factor the difference of the two powers and evaluate after dividing by $\xi$. Then

$$
 \partial t_n=\theta((\widetilde t_n-b_n)/\xi)=\frac{1}{e\,t_n^{e-1}},
 \qquad v_3(\partial t_n)=-n-1+3^{-n}.
$$

The recurrence $3t_n^2\partial t_n=\partial t_{n-1}$ gives the same answer from $\partial t_0=1$. The paper's pair of local numbers is therefore $(3^{-n},-n-1+3^{-n})\log 3$ for these positive valuations. The ordinary valuation tends to zero while the first-order valuation goes to minus infinity.

For $n\ge1$ the least nonnegative integer $k$ with $3^k\partial t_n$ integral is $n+1$. Indeed the integral kernel modulo $\xi^2$ is $\xi\,\mathcal O_{\mathbb C_3}$ under the coefficient identification. Multiplying $b_n$ by a nonnegative power of 3 preserves integrality, so the coefficient decides integrality of the lifted difference and hence of the lift. No fixed denominator works up the whole tower. This calculation concerns a first-order difference of two lifts after inverting 3, with a chosen generator. The division is by $\xi$. A Witt carry or a $p$-derivation of the form $(\varphi(a)-a^p)/p$ uses different data. The ordinary residue map $A_{\rm inf}\to W(k)$ used in [Work 42048][w389] instead sends $3-[t]$ to 3. Confusing the two evaluations loses the derivative altogether.

## 5. A first jet separates two extensions

[Work 43200][w432] and its [archived differential][pd432] compare two-term complexes with the same determinant and horizontal lengths. The family is

$$
 C_u(T)=\begin{pmatrix}(T-3)^2&u\\0&(T-6)^2\end{pmatrix}.
$$

At $T=0$ the determinant is 324. The gcd of the entries is $\gcd(9,u)$ for integral $u$. This gives the following local values at distance one. The last column is derived using Section 1.

| $u$ | Smith factors at zero | Exponents at 3 | $Z_3(C_u(0),1)$ |
|---|---|---|---|
| $1$ | $1,324$ | $0,4$ | $82/81$ |
| $3$ | $3,108$ | $1,3$ | $10/27$ |
| $9$ or $0$ | $9,36$ | $2,2$ | $2/9$ |

The determinant gives the same first derivative of $P$ in all rows. Its second derivative distinguishes the three rows. Only the first has a cyclic 3-primary cokernel of order 81. A separately marked class still requires a map into that cokernel.

### Scalar blindness and a complete test for constant parameters

**Derived.** For $u=0$ and $9$ the geometric and local two-site values agree at every scalar $T=a$ in $\overline{\mathbb Q}$, including the two roots, for every prime and scale. At any finite place at least one of $a-3,a-6$ has valuation at most that of 3, since their difference is 3. Thus 9 is a valuation-integral multiple of at least one diagonal entry. A row or column subtraction removes it, with integral inverse. The choice of operation may depend on the point and place. Both matrices also have the same rank. The archimedean Frobenius norms of the displayed matrices nevertheless differ.

Now put $T=3+\epsilon$, $\epsilon^2=0$, and **keep both coefficients** in the ordered basis $1,\epsilon$. Represent the linear map over the dual numbers as an ordinary integer matrix. The first input block is zero. After deleting it the matrix is

$$
 B_u=\begin{pmatrix}u&0\\0&u\\9&0\\-6&9\end{pmatrix}.
$$

The entry and minor ideals have generators $\gcd(u,3)$ and $\gcd(u^2,9u,6u,81)$. Consequently

| $v_3(u)$ | Smith exponents of $B_u$ at 3 | $Z_3(B_u,1)$ |
|---|---|---|
| 0 | $(0,0)$ | $2$ |
| 1 | $(1,1)$ | $2/3$ |
| 2 | $(1,2)$ | $4/9$ |
| at least 3, including $u=0$ | $(1,3)$ | $10/27$ |

**Classification.** For constant integral parameters, equivalence by invertible polynomial row and column maps over $\mathbb Z_3[T]$ holds exactly when $\min(v_3(u),3)$ agrees, using $v_3(0)=\infty$.

* Necessity follows because such maps induce invertible maps on the first jet over $\mathbb Z_3$. The four pairs differ.
* For equal finite valuations the ratio of parameters is a unit. Scale the first row and first column inversely. For the last row put $x=T-3$ and use
  $$
  27=(3+2x)(x-3)^2+(9-2x)x^2 .
  $$
  Adding multiples of the second row to the first and the first column to the second can therefore remove any constant multiple of 27 over $\mathbb Z_3$.

Thus a single ordinary matrix price at $p=3,\lambda=1$ **after** taking the first jet classifies these presentations. The proof does not classify marked extensions under changes fixing the subobject and quotient pointwise. It also explains why taking more scalar samples cannot replace the jet. This is a concrete instance of [Theory 113's][t113] proposal to retain a second observation when a first observation identifies distinct objects.

### Why the test persists through the Frobenius tower

**Derived, general form.** Let $R=\mathbb Z_p[T]$, let $f$ be monic of positive degree $d$, and let $g$ be coprime to $f$ over $\mathbb Q_p$. In the matrix $\left(\begin{smallmatrix}f&u\\0&g\end{smallmatrix}\right)$ allow constant $u\in\mathbb Z_p$. Write $G$ for multiplication by $g$ on the free module $A=R/(f)$ in its power basis. Its Smith exponents $r_1\le\cdots\le r_d$ are finite by coprimality. **The equivalence classes under invertible polynomial row and column maps are indexed by $\min(v_p(u),r_d)$.**

Indeed reduction modulo $f$ gives, after deleting the zero block of columns, the map $z\mapsto(uz,Gz)$. Diagonalize $G$ over $\mathbb Z_p$, compensating the change of input basis by its inverse on the upper output. Each column now has its own pair of rows. The exponents are

$$
 \min(v_p(u),r_i),\qquad i=1,\ldots,d .
$$

These are invariant under equivalence of the original matrices because invertible maps descend to the quotient. For integral polynomial data, any one fixed positive scale gives a strictly decreasing mass as the truncated parameter increases. Conversely $p^{r_d}A\subseteq gA$, so $p^{r_d}\in(f,g)$. All parameters in the last class can be removed by row and column additions. In the other classes the unit rescaling above suffices. This proves completeness for constant parameters. For $f=(T-3)^2$ the quotient is exactly the first jet used above.

[Work 43204][w433] and the [tower record][pd433] replace $T$ by $T^{3^n}$ in both diagonal entries. Put $h=3^n$ and $S=T^h$. Since each polynomial is uniquely $\sum_{j=0}^{h-1}T^j a_j(S)$, reduction modulo $(T^h-3)^2$ gives $h$ copies of $\mathbb Z_3[S]/((S-3)^2)$ as a module over $\mathbb Z_3[S]$. Multiplication by $(S-6)^2$ acts separately on each. **The same four classes persist at every stage.** The two-site mass of the reduced matrix is multiplied by $h$, so its price gains $n\log3$ regardless of the extension class. This uses the entire quotient along the pulled-back divisor. Taking a jet at just one chosen root could discard integral information.

### What the jet still omits

The tower supplies pullback compatibility by changing stages. A fixed horizontal support at $3,6$ is not invariant under taking cube roots. At $T=0$ every stage has the same matrix. In a separate direction, derived reduction of the vertical cokernel $M$ modulo $3^k$ has cohomology $M[3^k]$ in degree $-1$. In this description the transition from $k+1$ to $k$ multiplies by 3. After stabilization the groups may all be nonzero while composites of four transitions vanish. The inverse limit in degree $-1$ is zero. Replacing those transitions by identities changes the answer without changing any individual group or its Smith profile. A crystal, integral Frobenius and Verschiebung, and a comparison with a specified Nygaard filtration require further data.

## 6. Which completion?

The [early condensed atlas][atlas] already separates finite witnesses, maps between stages, continuous observers, almost isomorphisms and descent. The first comparison emphasized a failure of ordinary completion. There is also a substantial positive theorem. The following three constructions answer different questions.

| Construction | What is controlled | Where the argument stops |
|---|---|---|
| [Theory 182][t182] | For the indicated integral root tower $A$, $A\widehat\otimes_{\mathbb Z_2}\prod_i\mathbb Z_2\to\prod_i A$ misses a sequence of roots independent modulo two. | Every finite prefix lifts. The obstruction is unbounded coefficient span. |
| [Theory 271][t271] | For its fixed solid category and functor, tensoring commutes with **all small products** and hence countable inverse towers. | Changing rings, the completion functor or the geometric site requires a comparison. |
| [ATG local limit system][local] | The fields exhaust $\overline{\mathbb Q}$. A fixed finite list of positive-valuation formal elements is allowed. At each precision the image ring is finite, and a fixed nonprincipal ultrafilter is used. | Finiteness of these images gives no general theorem about derived inverse limits. |

In Theory 271 the precise data are

$$
 B=\mathbb Z[t,(1+t)^{-1}],\quad
 \mathcal S=\operatorname{Mod}_{B_\bullet},\quad
 E=\operatorname{Rlim}_n\iota(B/t^n),\quad L=E\otimes- .
$$

The [independent review][review] and [later assessment][solid] retain the result under the stated solid foundations. The key inputs are a uniform depth-two presentation of compact objects and a derived product/filtered-colimit interchange with **independently indexed** choices (AB6). Replacing all choices by one common index would lose the very uniformity issue at stake. Expressing a tower limit as the fibre of one minus shift then gives the countable conclusion.

A second distinction matters. [Theory 272][t272] compares $LM$ with $\operatorname{Rlim}_n\operatorname{cofib}(t^n:M\to M)$. [Theory 273][t273] reports a nonzero object in the resulting defect category that is invisible even to derived global sections. Exact exchange for $L$ does not identify it with every completion or make a single probe conservative. A geometric transfer still needs the actual site, coefficient object, base-change map, and tests detecting equivalences there.

### A uniform criterion in an ordinary model

**Derived.** Let $A$ be the $p$-adic completion of $\bigoplus_{i\ge1}\mathbb Z_p$, thus the sequences tending to zero. Set $B'=\prod_{j\ge1}\mathbb Z_p$. Consider the ordinary comparison

$$
 \lim_k\big((A/p^k)\otimes_{\mathbb Z/p^k}(B'/p^k)\big)
 \longrightarrow \prod_j A.
$$

Write the proposed output as a matrix with columns in $A$. For any finite submatrix $F$ let $n_k(F)$ count the nonzero Smith factors with $p$-exponent below $k$. For $p$-adic entries these are local elementary divisors. Integral representatives modulo $p^k$ give the same count, so Section 1 can supply it from a finite price curve.

**The output is in the image if and only if, for every $k$, $\sup_F n_k(F)<\infty$.** No bound uniform in $k$ is required.

At precision $k$, $A/p^k$ is a direct sum. The tensor on the left is precisely the matrices supported on a common finite set of rows at that precision, with arbitrary entries across each such row. These identifications are injective and commute with reduction. Common finite row support bounds $n_k$.

Conversely, if $n_k(F)\le d$ for all $F$, every finite submatrix has image of cardinality at most $p^{kd}$ modulo $p^k$ by Smith reduction. More than $p^{kd}$ distinct columns of the infinite matrix could be separated by finitely many rows, a contradiction. Each individual column has finite support at this precision, so the finitely many distinct columns have common finite support. This proves the criterion and gives compatible preimages.

For diagonal columns $p^{a_j}e_j$ this says $a_j\to\infty$. Bounded $Z_p$ on growing diagonal prefixes at one positive scale is sufficient but can be much stronger. For $a_j=\lfloor\log_p j\rfloor$ each full block $p^s\le j<p^{s+1}$ contributes $p-1$ at scale one, yet the comparison succeeds. Even the limiting ratio $P_{p,\lambda}/\log n$ on the first $n$ entries can be one both for the rejected $a_j=0$ and the accepted $a_j=\lfloor\log_p(1+\log_p j)\rfloor$. In the latter case the mass is between $n(1+\log_p n)^{-\lambda}$ and $n$. This explains which information can disappear upon normalizing finite costs. The criterion uses the displayed direct-sum model. Transferring it to an arbitrary perfectoid algebra or solid category would require a separate argument.

## 7. One example through all three lines

Start with the [archived star][star] at $L=\operatorname{diag}(4,2,1)\mathbb Z_2^3$. Its link has the seven points and seven lines of the projective plane over $\mathbb F_2$. With nonzero binary triples $x,y$ put $N_{xy}=1$ if $x\cdot y=0$, and zero otherwise. The 21 incident pairs give precisely the archived chambers after adjoining the apex. We use this unsigned incidence matrix. The oriented chain maps and coefficient gauges contain more information.

**Derived.** Each point lies on three lines and distinct points share one. Write $J$ for the all-ones matrix. Then

$$
 G=NN^{\mathsf T}=2I+J,\qquad
 G^m=2^m I+\frac{9^m-2^m}{7}J\qquad (m\ge1).
$$

**Lie and arithmetic.** The Smith factors of $N$ are $(1,1,1,1,2,2,6)$. Indeed $|\det N|=24$ by the Gram matrix. Modulo two the rows are the functions $1+x\cdot y$, spanning constants and the three coordinates by taking differences. Thus three factors are even, each exactly once, and divisibility puts the 3 on the last one. For $G^m$ the factors are

$$
 (1,\underbrace{2^m,\ldots,2^m}_{5},\,2^m9^m).
$$

To see this write $a=2^m$, $b=(9^m-2^m)/7$. For $1\le k<7$ all $k$-minors are divisible by $a^{k-1}$ since $J$ has rank one. A principal minor and one with a single column replaced by an outside column give $a^{k-1}(a+kb)$ and $\pm a^{k-1}b$. Since $b$ is odd the gcd is $a^{k-1}$. The determinant finishes the calculation. Consequently

$$
 H(G^m)=\log7,\quad
 Z_2(G^m,\lambda)=1+6\cdot2^{-m\lambda},\quad
 Z_3(G^m,\lambda)=6+3^{-2m\lambda}.
$$

These are powers under composition. For the tensor power $G^{\otimes m}$ the masses multiply and the geometric value grows as $m\log7$. Interchanging the two operations changes the prediction.

At 7 the matrix is unimodular. Yet the constant vector $\mathbf1$ and the integral zero-sum sublattice together span an index-seven lattice. Summing coordinates proves this immediately. The inclusion with columns $\mathbf1,e_1-e_7,\ldots,e_6-e_7$ has Smith factors $(1,1,1,1,1,1,7)$. The extra price loss at 7 belongs to the **map implementing the decomposition**. This is the same distinction as the [symmetric choice of a lift](poly_complex_atg.md#4-a-calculation-that-connects-the-programs).

**Kähler and RDIC.** Give the two seven-dimensional spaces the displayed coordinate bases and identify them for a loop test. Take one operator $E_{xy}/\sqrt3$ per incidence. Both sums of products with adjoints are the identity because both degrees are three. The family has zero total moment. The associated channel $\Phi$ kills off-diagonal entries and acts on diagonal entries by $N/3$. Thus $\Phi\Phi^*$, with the Hilbert–Schmidt adjoint, acts there by $G/9$. It fixes constants and multiplies every zero-sum diagonal by $2/9$. A loop $a=E_{11}$ split using the composite channel has moment difference $\operatorname{diag}((G/9-I)e_1)\ne0$ by Section 3. Balance of the operators and preservation of the moment of a particular loop are different statements.

**Completion.** Use $p=2$ in Section 6 and the infinite block diagonal with blocks $G^m$, $m=1,2,\ldots$. The integral splitting is available over $\mathbb Z_2$ because 7 is a unit. The constant direction contributes a unit $9^m$ in every block. Already $n_1$ is unbounded and the full comparison fails. Restrict instead to the zero-sum submodules in their difference bases. Each block becomes $2^m I_6$ and at most $6(k-1)$ directions survive at precision $k$. The comparison succeeds. Dividing by $9^m$ makes no difference at 2, so the normalized channel has the same behavior on these diagonal modules.

This gives a single example where the real contraction rate, the bad prime of the integral splitting, and the obstruction to ordinary completion can be computed independently. Recovering any one of the three from a scalar rank would miss the others.

## 8. Implications for the rest of the program

### Shared labels, shared frames and shared tests

The [October separation argument](poly_complex_atg.md#october-and-november) supplies extra labels to separate blocks sharing a leg. The [November flat formula][flat] specifies the cost of making a common label available at another site, even giving zero additional price on a segment between copies. The categorical example above puts a limit on this strategy. Giving a generator its own site can expose a rank change. Enforcing a common change of frame on the input and output requires a constraint on maps, even if the labels are already available everywhere.

Two further cross-checks concern the [geometric compiler](poly_complex_atg.md#11-the-geometric-compiler).

* In [adelic comparison for Hodge filtrations][hodge], under the paper's hypotheses one pair of embeddings per scale works for a bounded list of tests in a normalized displacement limit. Its [jet construction][flags] can vary the two flags independently. A compiler asked to return a rational filtered map on a named object must additionally identify the flags, conjugation, coefficient field and pairing along that map. The same choice serving many tests is a meaningful intermediate target.
* The [Mumford–Tate manuscript][mt] illustrates why scalar commutants alone cannot distinguish the symmetric-cube image of $\mathrm{SL}_2$ from $\mathrm{Sp}_4$. Conversely, in [Theory 428][t428] just one central commutator rules out the proposed $Q_8$-equivariant map from rank-four $H^1$ to the elliptic target. It acts by $-I$ on the source and $I$ on the target. Equivariance forces $2F=0$. **Derived.** On the free rank-eight integral Hom module this one equation has matrix $2I_8$. It disappears modulo two, has $Z_2=8\cdot2^{-\lambda}$, and kills every rational solution. This is a reason to price the map of equations as well as the objects it constrains.

### What changes in interpreting Campaign III

For an integer Jacobian $D$ and one residual column $b$, the limit at large scale of
$$
 Z_p([D\mid b],\lambda)-Z_p(D,\lambda)
$$
is the increment in rank modulo $p$. It is zero exactly when that digit can be repaired using the permitted columns. This is an interpretation of a linear test already in use. The choice of columns and the computation of $b$ carry the substantive information.

The [two fixed-support examples](composition/campaign3.md#the-fixed-family-stops-at-four) make this concrete. Use each normalized signing compatible modulo four, let $b=(T-F)/4\bmod2$, and allow the occupied entries to receive a further multiple of four. The [check](test_global_comparison.py) recomputes these ranks.

| Table mask | Compatible normalized signings | $\operatorname{rank}_2 D$ | $\operatorname{rank}_2[D\mid b]$ | $\operatorname{rank}_2 b$ |
|---|---:|---:|---:|---:|
| 10001720585 | 2 | 26 | 27 for both | 1 |
| 10001978130 | 1 | 25 | 25 | 1 |

In the first case even a further fixed-support digit fails. In the second it is available, while signing forbids that correction. Price equality for one choice of allowed maps would give the wrong answer for the other. The full quadratic over first corrections is still needed when the normalized choice varies.

### Research priorities before enlarging a search

1. **Start with the jet test.** On a family of presentations with the same scalar data, retain a first-order deformation and the maps identifying allowed changes of basis. Compare the Smith factors of the resulting block maps. Section 5 gives a complete positive control. The loop permutation in Section 3 gives a negative control for leaving the frame unconstrained. A successful test must be invariant under all permitted changes of presentation.
2. **Then test composition on marked maps.** For a shared linear form or a panel fold, keep the inclusion, projection, adjoint and overlap actions. Compute the cost of the splitting itself. Test whether the obstruction survives all allowed choices. The index-seven example separates this task from optimizing the value of the composite.
3. **Reserve claims about limits for comparisons with transition data.** First specify which directions survive at a fixed precision and what the bonding maps do to them. The direct-sum criterion and the vanishing Tor limit test different failure modes. A solid or perfectoid version needs a declared comparison functor and a proof that its probes detect the target.

The most promising contribution from ATG here is a uniform calculus for comparing many specified observations. The contribution in the other direction is a supply of exact examples where the observation has to include an action, a jet, or a transition map. Nothing in these comparisons gives a general lower bound on gadget composition or settles the broad geometric conjectures.

### Reproduction

Run `python -m unittest -v test_global_comparison` from the repository root with Python 3.11 or later. The checks use the repository's exact linear algebra and digit code. They reconstruct the archived 21 chambers, compute small Smith forms by gcds of minors, and test the channel, frame, root-valuation, extension and gadget examples. The tower check builds the multiplication matrix in the power basis and verifies the change of basis at $h=1,3,9$. No network or sibling checkout is needed. The proofs above handle the unrestricted parameters and limits.

[pc]: https://github.com/ognian-/poly_complex/tree/b0b5416e2567c51dce4047d60ee34fdc2055e96f
[history]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/history.md
[openai]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/README.md
[placed]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/build/main.tex#L121-L185
[laws]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/build/main.tex#L187-L255
[smith]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/build/main.tex#L257-L265
[cat]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Adelic-comparison-for-tensors-and-Hodge-filtrations-December-11-2026/build/main.tex#L533-L556
[shear]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Adelic-comparison-for-tensors-and-Hodge-filtrations-December-11-2026/build/main.tex#L7479-L7498
[det]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/build/main.tex#L9310-L9360
[midpoint]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/build/main.tex#L9370-L9403
[near]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/build/main.tex#L9445-L9465
[metric]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Absolute-spectral-height-inequalities-on-the-projective-line-December-14-2026/build/main.tex#L1316-L1345
[balance]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Absolute-spectral-height-inequalities-on-the-projective-line-December-14-2026/build/main.tex#L1385-L1469
[slots]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Absolute-spectral-height-inequalities-on-the-projective-line-December-14-2026/build/main.tex#L729-L791
[finitewitt]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/build/main.tex#L10882-L10911
[prism]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/The-Erdos-Mollin-Walsh-conjecture-and-gaps-in-powerful-progressions-December-14-2026/build/main.tex#L925-L955
[layers]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Absolute-spectral-height-inequalities-on-the-projective-line-December-14-2026/build/main.tex#L284-L345
[local]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/build/main.tex#L5575-L5604
[flat]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/build/intro.tex#L84-L94
[hodge]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Adelic-comparison-for-tensors-and-Hodge-filtrations-December-11-2026/build/main.tex#L134-L141
[flags]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Adelic-comparison-for-tensors-and-Hodge-filtrations-December-11-2026/build/main.tex#L13557-L13564
[mt]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/The-Mumford-Tate-conjecture-for-abelian-varieties-December-11-2026/build/main.tex#L118-L134
[last]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory441-synthesis-v1.md#L88-L95
[late]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory410-413-synthesis-v1.md#L11
[lie]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory316-blind-lie-condensed.md#L26-L52
[solid]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory316-blind-lie-condensed.md#L54-L79
[kahler]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory317-blind-hodge-kahler.md#L59-L83
[frames]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/kahler-moment-admissibility.md#L11-L49
[graph]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/kahler-nonlinear-moment-correspondence.md
[nerve]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/kahler-comparison-nerve-capstone.md#L5-L19
[atlas]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/condensed-perfectoid-atlas.md
[review]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory271-solid-independent-review.md
[untilt]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory195-explicit-untilt.json
[kernel]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory195-ainf-primitive-kernel.json
[star]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/campaign-code/theory389/integral-history/actual-valued-star-coefficients-v1.json
[pd432]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/campaign-code/theory432/analytic/pd-public-original-output-v2.json
[pd433]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/campaign-code/theory433/analytic/pd-public-original-output-v1.json
[t103]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-103.md#L115-L161
[t104]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-104.md
[t105]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-105.md
[t113]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-113.md
[t147]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-147.md
[t152]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-152.md
[t182]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory182.md#L18-L23
[t192]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory192.md
[t222]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-222.md
[t225]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-225.md
[t233]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory233-apartment_U-result.md
[t234]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory234-building_Markov-result.md
[t271]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory271-solid-all-object.md#L12-L47
[t272]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory272-solid.md
[t273]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory273-solid.md#L10-L46
[t297]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory297-kahler.md
[t357]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory357-geometric-adjudication.md#L32-L39
[t423]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory423-synthesis-v1.md#L91-L95
[t428]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory428-synthesis-v1.md#L53-L59
[w389]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-42048.md
[w413]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-42436.md
[w414]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-42456.md
[w432]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-43200.md#L13
[w433]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-43204.md#L13
[w433k]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-43205.md#L9
[w434]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-43208.md#L15
