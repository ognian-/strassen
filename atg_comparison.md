# Arithmetic tensor geometry and the gadget calculus

**Research resumption · 17 December 2026 · after [Plan 29](u3_plan29.md)**

Consider an algorithm for multiplying two $2\times 2$ matrices using seven products. Its target is the matrix multiplication tensor. Its decomposition is a sum of seven rank-one terms. Its execution must produce, route and cancel individual contributions in a legal order. **Which of those three objects does a proposed measurement distinguish?** This question connects this repository to OpenAI's arithmetic tensor geometry (ATG) and to [poly_complex][pc].

The most useful result for resuming work is a pair of examples in [Section 4](#4-pricing-a-gadget-record). Two integral Strassen decompositions use seven products, touch the **same 29 coefficient cells**, and give different arithmetic losses at 2 and 3. Recording the cell together with the gadget exposes the difference. The difference persists when the two inputs and the output occupy distinct nearby sites. Erasing the record recovers exactly the same tensor.

**Recommendation.** Continue the [Plan 29 prerequisite problem](#7-the-next-experiments) in this repository. In the 70 archived trials even the complete external signed term lists, taken as multisets, leave two ambiguities about how a host changes. One count from the initial host resolves both [on these trials](#what-can-the-external-terms-predict). Any proposed record should be tested against that simple baseline on fresh cases.

There is a second, independent result in [Section 5](#an-exponential-cost-in-one-direction). Two order-12 multiplication tables agree in complex rank and every ordinary flattening's Smith factors. Converting powers of one to powers of the other by maps integral at 2 requires an exponentially large auxiliary label in one direction. This gives a test for how much of a conversion obstruction a local ATG price can detect.

| Question | What the OpenAI program supplies | What the projects add | Open problem here |
|---|---|---|---|
| What must a product cover? | A bound on the number of products for every size | The [Brent equations](brent.py) and [complete binary census](gf2_exhaustion.py) give actual visit patterns | Which presentations admit single goal visits after allowed changes of basis? |
| What does sharing cost? | Compatible prices for placed labels, wires and arithmetic records | Gadget matrices and position-by-position Pascal valuations | Which distinctions survive erasure of the record? |
| Which identities can be executed? | Local maps certify tensor conversions | Signed occurrences and host substitutions in [Plan 29](u3_plan29.md) | Supply all required inputs while preserving every guard |
| Which paths can be identified? | Changes in one fixed price telescope around loops | The [Work2 route graph][pcroute] and [group comparison][pc358] retain ordered histories | Build a complex from executable rewrites and justify its faces |
| What survives tensor powers? | Bounds uniform in the power and the realization | An exponential obstruction for one integral conversion of group tensors | Link such an obstruction to a simultaneous local price |
| What survives a rational comparison? | Rational algebraicity and conditional comparisons of Hodge data | Explicit integral generators, periods and indices on [particular varieties][pc442] | Determine which integral classes descend over the chosen field |

## 1. Scope and evidence

The baseline is `strassen` commit `22df441ca37880eb3f3581690a1c9319aa5a7180`. The external references are pinned to [OpenAI's release history][history] at `d8a83e9` and to [poly_complex, audit-4-continuation][pc] at `b0b5416`, through [Theory442][pc442]. The latter stays a separate research project. Work2 denotes the earlier research lineage discussed in [Work 145][pc145], distinct from the file named `work-2.md` in the continuation.

The paper survey covers the October matrix multiplication precursor, November family 379 and December families 382 and 385. It locates the related October Hodge papers and December families 383–384 in that sequence. [OpenAI's catalogue][catalogue] describes a wider collection. Its [verification note][openai] distinguishes manuscript claims from formalized results. Here **reported** means attributed to a linked source, **checked** means a finite computation was replayed, **derived** means the argument is given here, and **proposed** marks future work. A check of an example does not validate the general paper. Similarities imply no claim about priority.

**Reading guide.** [The paper sequence](#2-what-the-openai-papers-add) gives the external results. [The dictionary](#3-from-cells-to-placed-tensors) fixes the common objects. [Records](#4-pricing-a-gadget-record) and [arithmetic examples](#5-arithmetic-examples-and-their-limits) give calculations. [Histories and geometry](#6-what-the-continuation-adds) compares the other research lines. [The handoff](#7-the-next-experiments) specifies the experiments and [the replay](#8-reproducing-the-comparison) checks the main example.

## 2. What the OpenAI papers add

### October · separating shared blocks

[The October 2 manuscript][oct] reports $\omega_{\mathbb C}\leq 9/4$. The important step for us is the distinction between sharing one leg and having independent blocks on **every** leg. A Fourier projection proposes the missing block label. A degeneration weighted by the square of a label mismatch selects the correct blocks, with an auxiliary dot product to account for. This procedure consumes resources and has hypotheses on the other two legs.

For polynomial multiplication the tensor is

$$
C(a,b)=\sum_{0\le i<a,\ 0\le j<b}x_i\otimes y_j\otimes z_{i+j}.
$$

The [character argument][octgrowth] writes the value of square multiplication as $n^{3t}$. A symmetrized profile for $C(a,b)$ satisfies $P(a,a)\ge a^{4/3}$ while interpolation gives $P(a,a)\le (2a-1)^{1/t}$. Hence $t\le 3/4$. This is an argument about every relevant spectral point and arbitrarily large sizes. In this repository a successful local move or a cheap decomposition at a single size supplies a different kind of evidence.

**Transfer test.** Before borrowing the separation argument, exhibit simultaneous block decompositions on two legs, list the variables shared on the third, and account for the field, auxiliary factors and degeneration. Disjoint gadget IDs alone give none of those independence conditions.

### November · compatible prices and computational models

The [November 24 release][novhistory] has seven papers in this family. The [November 23 VP/VNP paper][vp] is an earlier version of part of the complexity program.

| Manuscript | Reported conclusion and relevant condition | Consequence for this project |
|---|---|---|
| [Euclidean geometry in the asymptotic spectrum][nov] | Compatible prices for all tensor placements in a real Hilbert space, over any field | Fixes the price of shared labels and wires. Placement determines which maps are local. |
| [The matrix multiplication exponent][mm] | $\omega_F=9/4$ over every field. The paper attributes the upper bound over general fields to intervening work and supplies the matching lower bound. | Separates asymptotic rank, geometric border rank and finite exact rank. See the triangle calculation below. |
| [Paths, trees and grids][path] | Strict inclusions $\mathrm{VF}\subsetneq\mathrm{VBP}\subsetneq\mathrm{VP}\subsetneq\mathrm{VNP}$ via families of graph state sums | To compare with EML or gadget networks, specify a growing polynomial family, its variables and its circuit model. |
| [Hamiltonian cycle and permanent][perm] | Superpolynomial circuit lower bounds for Hamiltonian cycle over every field and for permanent outside characteristic two, including the stated border model | Finding a legal cover and computing the polynomial summing all covers are different tasks. |
| [Finite Fourier transforms][fft] | Logarithmic exponent $1/2$ for the stated finite abelian transforms over splitting fields with group order invertible | An invertible Fourier basis change in tensor rank still has a circuit cost. Bad primes matter. |
| [Integer multiplication on tapes][tape] | One deterministic multitape machine takes $n(1+\log n)^{1/2+o(1)}$ time. The matching exponent lower bound assumes variable-count Weak ETH. | Our term counts omit transport, precision and machine scheduling. |
| [Sunflowers][sun] | For fixed petal count $r\ge3$, a sunflower-free family of distinct sets of size at most $k$ has size at most $B_r^k$. | Repeated support patterns suggest a test. A common intersection does not guarantee compatible signs, owners or executable substitutions. |

The November papers use bits. We use natural logarithms for the December comparisons. A change of logarithm base rescales a price consistently.

### December · errors, places and simultaneous comparisons

**December 11 manuscripts, released December 12.** [Arithmetic tensor geometry][dec] controls two different approximation errors for products of shared indices. Write $Y=Z+G+L$ with $Z$ dyadic of denominator dividing $2^b$, $G$ divisible entrywise by $2^q$, and $L$ small relative to $Y$ in Frobenius norm. In the tensor-power application, with relative error tending to zero, $b=o(q)$ and subexponentially many restricted wire products in the approximation, some product must pay the target cost up to sublinear loss. A binary support solution tests a congruence. A small real residual tests a norm. Neither test controls the other error or the cost of clearing denominators.

[Adelic comparison for tensors and Hodge filtrations][ad] gives local distributions at all places over a totally imaginary number field. For each scale $\lambda>0$, finite places use direct-sum width $W$, while the archimedean rule uses $W+\lambda/2$ with operator-norm constraints. The comparison bounds a weighted sum of expected gaps by a height. The Hodge part compares normalized displacements for bounded lists of tests on specified weight-zero variations, with height, embedding and limit hypotheses.

[Periods and monodromy][per] propagates algebraic relations on a period matrix along a connected 2-adic monodromy orbit under the paper's assumptions. The other papers in [family 382][f382] concern complex and $p$-adic Schanuel, odd zeta values, Mumford–Tate, and Leopoldt and Gross–Kuz'min. For EML, the [real exponential field consequence][sc] concerns first-order decidability. It supplies neither an optimal expression nor a record of how it was evaluated.

[Family 383][f383] treats $abc$, truncated height inequalities and mixed Shimura varieties. [Family 384][f384] treats Dedekind zeta functions. The [December 14 comparison][simprior] explicitly distinguishes the earlier use of local suprema in the Dedekind paper from using a common sample for multiple tensors. The project examples below address finite measurements. They provide no independent verification of those number-theoretic conclusions.

**December 14.** [Simultaneous adelic comparison][sim] supplies a single geometric functional $H$ over $\overline{\mathbb Q}$ and one probability law per prime on places and local functionals. The same choices work for **every** nonzero algebraic-integer tensor and **every** positive scale. With $P_\lambda(T;x)=\lambda P_1(T;x/\lambda)$ the reported inequalities are

$$
 P_\lambda(T)\le H(T),\qquad
 \sum_p\mathbb E_p[H(T)-P_\lambda(T)]\le\lambda h_\infty(T).
$$

Here $h_\infty$ averages log Frobenius norms over embeddings. For rational integers this is $\log\|T\|_F$. The first inequality holds throughout the support. The second uses expectations. Selecting a different best local measurement for each of two computations would invalidate their comparison.

The same paper computes [polynomial measurements on frequency intervals][windows]. For a fixed exponent set, fresh independent full-ring inputs recorded only at the floor in a common sector, and the prescribed successive limits, a window of height $F(n,r)$ contributes the integral of $(F(n,r)-\beta/r)_+$ against $d\omega(n)\,dr/r$. Here $\beta$ is the least limiting rescaled valuation of a nonconstant coefficient. A fixed finite-field lookup or a fixed Pascal row has different inputs. In particular, a many-to-one polynomial can have full window capacity.

[Absolute spectral height inequalities][height] uses these tools for approximation on the projective line. The applications in [family 385][f385] concern Beal's conjecture and gaps in powerful progressions. A factorization flag in a finite cyclic group does not furnish those uniform height inequalities.

## 3. From cells to placed tensors

A site is a point where legs can be grouped and acted on together. A restriction applies an independent linear map at each site. Moving a leg to a different site changes what can be done for free. For a finite planar set $S$, write $W(S)$ for half the perimeter of its convex hull, counting a segment twice. At positive width a geometric price has the form $H=W(S)\log F_S$ for a normalized spectral point $F_S$. Such a point is monotone under restriction, multiplicative on tensor products and additive on direct sums with separate blocks at every site. Enlarging $S$ by unused sites preserves $H$. See the [definitions][rules] and the [asymptotic criterion][criterion].

The criterion over a field quantifies over **all** spectral points. The inequalities $F(U)\le F(T)$ for all of them are equivalent to obtaining $U^{\otimes k}$ by restriction from $m_k$ direct-sum copies of $T^{\otimes k}$ with $\log m_k=o(k)$. A particular compatible geometric price gives one test. For a finite-place price the maps must be integral at the chosen place to guarantee monotonicity. At scale $\lambda$ the price of an integer scalar $c\ne0$ is $-\lambda v_p(c)\log p$. For both prices a full direct sum with summand prices $a_i$ costs $w\log\sum_i e^{a_i/w}$ at width $w>0$.

| Here | Tensor operation | Qualification |
|---|---|---|
| A gadget $(u_g,v_g,w_g)$ | One rank-one tensor $u_g\otimes v_g\otimes w_g$ | Its support is a Cartesian product in the chosen bases. |
| A list of $r$ gadgets | Images of the common label $D_S(r)=\sum_g\bigotimes_{s\in S}e_g$ | At three sites the three maps have columns $u_g,v_g,w_g$. This is an exact restriction. |
| [Parallel expressions](gadget_prop.md) in one format | Ordinary addition after folding blocks together | A spectral point adds on a full direct sum. The fold can cancel entries. |
| Kronecker composition | Tensor product with matching legs grouped | Term counts multiply for this construction. The optimum may improve on the product. |
| A typed hub or signed rewrite | Equality after verifying the entire augmented residual | [Hub closure](gadget_prop.md) checks companion factors and endpoints. A scalar balance omits those conditions. |
| [Simultaneous factor matroids](intrinsic_descent.md) | Ranks of restricted column families | They descend under specified changes of presentation. A general restriction can change the families. |
| [Unsigned support Gram rate](theory.md) $\log\det L/r$ | A statistic of a presentation when the determinant is positive | Kronecker additivity alone is insufficient. Its block rule is a rank-weighted mean, and a basis change can alter the support. |

### Why Euclidean placement gives only exponent two here

Use the repository's output convention $C_{ik}$. In the trace convention the dual index is $ki$. A basis transpose relates them. With sites $A,B,C$ the target

$$
 T_n=\sum_{i,j,k}e_{ij}\otimes e_{jk}\otimes e_{ik}
$$

is a product of three independent $n$-valued wires. Let $P$ be the sum of the three distances. The target costs $P\log n$. A decomposition is a restriction of a shared $r$-valued label, costing $(P/2)\log r$ in the plane. Thus for $P>0$ the price comparison gives **$r\ge n^2$**. Optimizing the Euclidean triangle cannot change this ratio.

The [November lower-bound argument][tripod] explains the critical nonflat comparison through a unit-arm tripod. Pairwise distances sum to six and a shared-label rate of $8/3$ would give $6/(8/3)=9/4$. The proof develops a contradiction from a hypothetical strict saving via compression of replicated trivalent networks and a lower bound for independent list-distinctness tests. Drawing a tripod, or replacing the width in the planar axioms by $8/3$, does not establish those steps.

For each $n\ge2$ the [reported corollary][mm] gives asymptotic rank $n^{9/4}$, geometric border rank at least $n^{9/4}$ and hence exact bilinear rank at least $\lceil n^{9/4}\rceil$. For general formal circuits the bound on nonscalar multiplication or division gates has a factor of $1/2$. At sides 2 and 3 the bilinear bounds round up to **5 and 12**. They leave the exact seven-product classification and the restricted search for a 23-product side-three construction very much alive. The [pinned side-three corpus](data/n3/manifest.json) already catalogues unrestricted 23-term examples. Our question concerns the chosen support and construction rules.

The same paper reports $\max\{ab,bc,ca,(abc)^{3/4}\}$ as a lower bound for both geometric border rank and asymptotic rank of the rectangular tensor for multiplying $a\times b$ by $b\times c$. When a search isolates a rectangular subproblem, first exhibit a restriction onto that full product. A count of the rows, columns and shared indices appearing somewhere in a partial residual does not suffice.

### What visiting each cell once means

Write $m$ for a triple of entry labels, including the output. Let $D$ be the $n^3$ desired triples among the $n^6$ coefficient cells. Expand slot $g$ to column $x_{\cdot g}=u_g\otimes v_g\otimes w_g$. The [original output fans](theory.md) partition the required products. For an arbitrary bilinear algorithm the condition is

$$
 \sum_g x_{mg}=\mathbf 1_D(m)\qquad\text{for every }m .
$$

**Derived.** Any two labels of a desired triple fix the third. A nonempty Cartesian product contained in $D$ can therefore contain just one cell. Over a field, if no expanded gadget ever touches a cell outside $D$, at least $n^3$ gadgets are necessary. Beating the naive count in this coordinate model requires cancellation outside $D$. It need not preserve single visits inside $D$.

**Checked.** The binary [exhaustion verifier](gf2_exhaustion.py) excludes six or fewer terms and returns 36 unordered seven-term presentations in one orbit. Counting nonzero contributions before reduction gives the following split. Untouched cells are omitted.

| Presentations | Largest support of a single factor | Targets visited once | Targets visited three times | Other cells visited twice | Touched cells |
|---:|---:|---:|---:|---:|---:|
| 4 | 2 | 8 | 0 | 12 | 20 |
| 24 | 4 | 8 | 0 | 19 | 27 |
| 8 | 4 | 7 | 1 | 23 | 31 |

[Theory 2](theory-2.md) identifies precisely the four optima in the support-two chart. This later classification resolves the earlier census qualification in `theory.md` for that chart. In those four presentations the seed hits a body diagonal of the goal cube. The six remaining gadgets form the rim of a wheel. In the [minimum signing problem](theory-3.md), if $x_i=1$ chooses a successor rim edge, each edge must receive $x_i+1-x_{i+1}=1$. This forces the two coherent rim orientations. In the [intrinsic reconstruction](intrinsic_descent.md) the rim picks one of three trichromatic Hamiltonian cycles of a colored $K_{3,3}$. These are finite constraints. They do not evaluate the Hamiltonian polynomial of the November paper.

At side three the [support-two incidence theorem](u3_incidence_proof.md) gives 91,125 columns, each meeting at most two goals. If $a_j$ counts **selected** columns meeting $j$ goals and $e$ counts pairs of extra goal visits in a binary solution, then

$$
 a_2-a_0=n^3-r+2e .
$$

Indeed $a_1+2a_2=n^3+2e$ and $a_0+a_1+a_2=r$. At 23 terms this requires at least four more double hits than zero hits. The equation gives a necessary budget. It says nothing about cancellation of the other 702 cells or about signing.

## 4. Pricing a gadget record

**Derived here from the [December record operation][record].** In a sum $T=\sum_x S(x)$, a record attaches a basis vector $e_{f(x)}$ at a chosen point. Forgetting the record by summation is a restriction. The price increase $c_\Pi=\Pi(T')-\Pi(T)$ is nonnegative. For nonzero integral tensors the paper bounds $\sum_p\mathbb E_p|c_{P_\lambda}-c_H|$ by $\lambda(h_\infty(T)+h_\infty(T'))$, evaluating each pair on the same local sample.

**Placement for the following calculation.** Group all three coefficient legs at site $a$, place the record at $b$ one unit away, and use assignment $(m,g)$ with weight $x_{mg}$. This deliberate grouping makes the calculation a matrix problem. It gives no license to group the original input and output legs in a three-site lower bound.

| Label at $b$ | Matrix, with row $m$ at $a$ | Rank |
|---|---|---|
| None | $\sum_g x_{\cdot g}$ | 1 for a nonzero result |
| Gadget $g$ | $X=(x_{mg})$ | Dimension of the span of the rank-one terms |
| Cell $m$ | $\operatorname{diag}(\sum_g x_{mg})$ | $n^3$ for a correct multiplication |
| Pair $(m,g)$ | $J_{m,(m',g)}=\mathbf1_{m=m'}x_{mg}$ | Number of distinct touched cells |

For an integer matrix of rank $q>0$ with nonzero Smith factors $d_i$, the [unit-distance rule][smith] is

$$
 H=\log q,\qquad P_{p,\lambda}=\log\sum_{i=1}^{q}p^{-\lambda v_p(d_i)} .
$$

**A row formula for the joint record.** Put $d_m=\gcd_g |x_{mg}|$ and omit zero rows. The nonzero rows of $J$ have disjoint column supports. Integral column operations within each row's block reduce it to one entry $d_m$. The resulting diagonal entries need not be in divisibility order. The direct-sum rule already gives

$$
 H(J)=\log|\{m:d_m>0\}|,\qquad
 P_{p,\lambda}(J)=\log\sum_{m:d_m>0} p^{-\lambda v_p(d_m)} .
$$

Every goal row has gcd one since it sums to one. **All finite-place loss of this two-site joint record comes from cancelled rows.** If every nonzero $x_{mg}$ is $\pm1$, every touched row has gcd one. Thus the loss vanishes throughout a signed unit chart, regardless of how difficult a port is to supply. It cannot rank their readiness. Aggregating occurrences before recording them may change the gcds.

### Two controls and an arithmetic separation

Start with [the integral seven terms](brent.py). For integers $t,s$, take

$$
 Q_t=\begin{pmatrix}1&-t\\0&1\end{pmatrix},\qquad
 R_s=\begin{pmatrix}1&0\\-s&1\end{pmatrix}.
$$

Apply the algorithm to $AQ_t$ and $Q_t^{-1}BR_s$, then multiply the result on the right by $R_s^{-1}$. These substitutions leave $AB$ intact. They act by an integral unimodular change on the rows of $X$. The original $X$ has a unit minor of order seven, obtained by choosing one exclusive goal per gadget. Hence every such $X$ has seven unit Smith factors.

**Checked.** At scale one the last two columns below give $\exp(P_{p,1}(J))$. The notation $d^{[k]}$ means $k$ rows with gcd $d$.

| $(t,s)$ | Ranks for gadget / cell / pair | Nonzero row gcds of $X$ | $p=2$ | $p=3$ |
|---|---|---|---:|---:|
| $(0,0)$ | 7 / 8 / 20 | $1^{[20]}$ | 20 | 20 |
| $(1,1)$ | 7 / 8 / 31 | $1^{[31]}$ | 31 | 31 |
| $(2,0)$ | 7 / 8 / 29 | $1^{[20]},2^{[9]}$ | $49/2$ | 29 |
| $(3,0)$ | 7 / 8 / 29 | $1^{[19]},2,3^{[8]},6$ | 28 | 23 |

* At $(1,1)$ the seven contributions to $A_{21}B_{11}$ in $C_{21}$ are $(-1,0,0,1,0,1,0)$. The geometric cost of adding a cell to the gadget record changes from $\log(20/7)$ to $\log(31/7)$ between the first two rows.
* The last two rows have identical touched sets. The geometric price of $J$ is $\log 29$ in both. The losses at 2 are $\log(58/49)$ and $\log(29/28)$. At 3 they are zero and $\log(29/23)$. These substitutions leave the support-two chart. They test the meaning of the measurement across presentations.
* Forming $X$ commutes with the displayed coordinate changes. Recording a particular coordinate $m$ first splits the terms by that coordinate. A subsequent change of basis mixes them. This accounts for the variation of $J$ without contradicting invariance of $H$ on any one tensor under invertible local maps.

For the literal Kronecker composition of two fixed presentations, the joint matrices tensor together up to permutations. The touched counts multiply and the row gcds multiply pairwise. The geometric and local log values therefore add. An independently optimized decomposition of the product may mix slots. No lower bound on its joint price follows from this calculation.

### The difference survives separating the sites

**Derived.** Keep the record at $b$. Now place the two input legs and the output leg at three distinct points within distance $\epsilon$ of $a$. Write $J_t$ for the resulting four-site record with $s=0$ and $t=2,3$.

1. The geometric values still agree **at every placement**. For each touched $m$, the vector $\sum_g x_{mg}e_{(m,g)}$ lives in its own block at $b$. Over the field, an invertible map on that block takes one presentation's nonzero vector to the other's. Combining these maps acts only at $b$. An integral inverse at a specified prime need not exist.
2. Moving one leg of dimension four by distance $d$ changes any one price by at most $d\log 4$, by [wire transmission][wire] in both directions. Each local value therefore changes by at most $3\epsilon\log 4$. Since the geometric values agree, the **difference of the losses** changes by at most $6\epsilon\log 4$.
3. At the grouped placement the loss of $J_2$ exceeds that of $J_3$ by $\log(8/7)$ at 2. At 3 the order reverses with gap $\log(29/23)$. Both gaps exceed $6\epsilon\log 4$ for $\epsilon=1/100$. Thus the opposite orderings persist at scale one for every common local sample at the respective prime.

For example take $a=(0,0)$, $b=(1,0)$ and leg positions $(0.01,0)$, $(0,0.01)$, $(-0.01,0)$. This establishes a separation for **marked presentations** with distinct sites. It leaves the cost of the unmarked matrix product unchanged between the two descriptions.

## 5. Arithmetic examples and their limits

### RDIC and Pascal rows

[Theories 191][pc191] and [192][pc192] compute $\rho_p(n,k)=v_p(\binom nk)\log p$ from carries. They keep each address, the excess over the smaller parent valuation in the Pascal recurrence, and the divisor vector over all primes. The product formula for a nonzero integer $a$ gives $\sum_p v_p(a)\log p=\log|a|$.

**Derived.** Take $n$ copies of the shared binary label. Independently at every site send each basis word to the basis vector for its Hamming weight. The resulting integer tensor on a set $S$ of width $w>0$ has the following forced prices by the scalar and full direct-sum rules.

$$
 B_{n,S}=\sum_{k=0}^n\binom nk \bigotimes_{x\in S}e_k,\qquad
 H(B_{n,S})=w\log(n+1),\qquad
 P_{p,\lambda}(B_{n,S})=w\log\sum_{k=0}^n \exp(-\lambda\rho_p(n,k)/w).
$$

For $n=6$, the valuations at 2 are $(0,1,0,2,0,1,0)$. At $w=\lambda=1$ the price is $\log(21/4)$ and the loss is $\log(4/3)$. The right derivative of the loss at scale zero is the average $\sum_k\rho_p(n,k)/(n+1)$. The whole curve recovers the histogram of valuations, since exponentiating the scaled price gives a polynomial in $p^{-\lambda/w}$. Permuting the coefficients leaves that polynomial unchanged. RDIC also knows which coefficients are adjacent and where cancellation occurred.

This is exact on weighted diagonals. It does not construct local functionals for arbitrary tensors. Even the product must be specified. In [Theory315][pc315] a module of trace dimension $8t$ has balanced tensor square of dimension $64t$ because the two copies share a projection. ATG multiplies independent external factors. In [Theory157][pc157] translation coinvariants of a swap module have dimensions 1 on the module and 2 on its ordinary tensor square. Taking that dimension as a multiplicative spectral point would already fail on this example.

### Factorization and convolution

[Theory159][pc159] records nested blocks, ordered factor words and a filtration of the cyclic group $C_{ab}$. Its extension $0\to C_b\to C_{ab}\to C_a\to0$ splits exactly when $\gcd(a,b)=1$. [Theory160][pc160] gives a graded incidence coproduct and describes the divided-power normalization behind binomial convolution. Copy tensors permit any label bijection between $[a]\times[b]$ and $[ab]$. They retain the product cardinality without specifying an addition law on the labels.

**Checked separation.** Give the labels a group operation and form

$$
 T_G=\sum_{g,h\in G}e_g\otimes e_h\otimes e_{g+h}.
$$

Over a splitting field of characteristic zero, the character basis identifies the multiplication algebra with a product of fields. Each tensor below has complex rank 12 and the shared-label price $W(S)\log 12$. Every ordinary one-versus-two integral flattening has twelve unit Smith factors, since each column is a standard basis vector and every row occurs.

| $G$ | Rank of squaring on $\mathbb F_2[G]$ | Number of distinct squares |
|---|---:|---:|
| $C_{12}$ | 6 | 64 |
| $C_3\times C_4$ | 6 | 64 |
| $C_2\times C_6$ | 3 | 8 |

In characteristic two squaring is linear here and sends $e_g$ to $e_{2g}$. Its rank is $|2G|$. This distinguishes the multiplication algebras. Squaring uses a specified relationship between inputs and output. It does not directly give a monotone under independent three-leg restrictions.

**Derived obstruction for equal formats.** At three distinct sites there is no restriction integral at 2 in either direction between the first and last rows. Indeed, reduce a putative restriction modulo the place. All three flattenings still have rank 12, so each map must be invertible. Reading the first two legs as inputs gives linear bijections $F,G,C$ between the two residue algebras satisfying

$$
C(xy)=F(x)G(y).
$$

Setting one argument to $1$ shows that multiplication by $F(1)$ and by $G(1)$ is bijective. Both are units. Since the algebras are commutative, $C(xy)C(1)=C(x)C(y)$ and $x\mapsto C(x)/C(1)$ is an algebra isomorphism. This contradicts the ranks of the spans of squares, which remain 6 and 3 over any residue field extension. The same proof works for equal positive tensor powers, where these dimensions become $6^k$ and $3^k$ by the direct product of groups.

At every odd prime the Fourier transform on the order-four component and its inverse are integral over a splitting extension. Both groups there yield four blocks of the $C_3$ multiplication table.

### An exponential cost in one direction

**Derived using [Strassen's tight tensor theorem, Theorem 5.3 and Corollary 5.4 in Zuiddam][tight].** Let $U=T_{C_{12}}$ and $V=T_{C_2\times C_6}$. Keep the three sites distinct. Suppose $V^{\otimes k}\otimes D_S(m)$ restricts to $U^{\otimes k}$ by maps integral at a place above 2. The label $D_S(m)$ permits $m$ independent copies of the source. Then

$$
\log m\ \ge\ k\delta,\qquad
\delta=\frac1{30}\log\frac{10^{30}2^{10}}{3^{69}}>0 .
$$

**Proof.** Reduce the maps and tensors at the place and extend the residue field to its algebraic closure $K$. Write $B_d$ for the multiplication tensor of $K[x]/(x^d)$. The $C_3$ component diagonalizes. In characteristic two, $z^4-1=(z-1)^4$ and $z^2-1=(z-1)^2$. Thus the reduced tensors are equivalent over $K$ to

$$
\bar U\simeq D_S(3)\otimes B_4,\qquad
\bar V\simeq D_S(3)\otimes B_2^{\otimes2}.
$$

Reversing the output basis of $B_d$ gives support $i+j+\ell=d-1$ on digits $0,\ldots,d-1$. This is tight, meaning each leg admits injective integer weights whose sum is zero on the support. Use $i,j,\ell-(d-1)$. The diagonal label is tight using $i,i,-2i$, and products stay tight by combining weights in a sufficiently large base.

Subrank is the largest diagonal label obtainable by restriction. Its asymptotic version $\widetilde Q$ takes the limiting root over tensor powers and is monotone. For a tight three-tensor the cited theorem gives $\log\widetilde Q$ as the maximum, over distributions on its support, of the minimum of the three marginal entropies. Write $\mathcal H$ for entropy in nats and $h$ for binary entropy.

* **Target.** Take independent uniform labels and uniform triples on the ten compositions of 3 in each $B_4$. Each leg has digit distribution $p=(4,3,2,1)/10$. Hence $\log\widetilde Q(\bar U^{\otimes k})\ge k\log 3+k\mathcal H(p)$.
* **Source.** Take any distribution. The diagonal part contributes at most $\log m+k\log 3$ to each marginal. For each of the $2k$ binary triples exactly one bit is set. Its three probabilities of a one sum to one, so concavity bounds the average of their entropies by $h(1/3)$. By subadditivity the minimum leg entropy is at most the average, which is at most $\log m+k\log 3+2k h(1/3)$.

Monotonicity gives the claim since $\mathcal H(p)-2h(1/3)=\delta\approx0.006826$. Positivity follows by integer comparison. This proof permits arbitrary maps on the full grouped powers at each site. It uses no assumption that the copies are processed separately.

This is a lower bound on the shared label needed for a particular integral conversion. It neither gives the optimal rate nor identifies a local functional in the December comparison law that witnesses the gap. A spectral point over the residue field need not lift to a member of that law.

### Primality as a test of what the record retains

Write $v_N=(\binom N1,\ldots,\binom N{N-1})^t$ over the integers. The [binomial defect][pc189] is its reduction modulo $N$. It vanishes exactly for prime $N\ge2$. For composite $N$ the first failure is at the least prime divisor. The [Pascal implementation][pcprimes] records that location. As a one-column integer matrix, $v_N$ has just one nonzero Smith factor $d=\gcd_k\binom Nk$ over the interior indices. All its local prices together determine $d$ and hence the decision $N\mid d$, without the address of the failure.

Folding the polynomial modulo $x^2-1$ instead aggregates even and odd coefficients. [Theory235][pc235] gives the composite false positives 341, 561 and 645 through 1,000. The full row has $N-1$ entries. Its size is exponential in the input bit length. This comparison concerns representation and verification, with no speedup over [established primality algorithms][aks] implied.

The [Lucas certificate data][pclucas] give 167 successful odd-prime roots, 168 shared nodes including 2, and 1,372 visits if their proof trees are expanded separately. For reuse, bind each node key to its internal integer and the cache to its certificate set. The [recursive helper][pc193] assumes the builder's key convention. A mismatched map placing the valid packet for 3 under key 9 passes the helper in isolation. That issue affects arbitrary supplied maps. The stored roots were keyed correctly.

## 6. What the continuation adds

### Work2 and the geometry of a history

[Work 145][pc145] describes two completions of a frozen predecessor. Adding 267 joins to an existing skeleton takes first homology rank from 315 to 48. A different choice of 315 guarded inverse bigons is reported to give trivial fundamental group by presentation reduction. A further 436 bounded endpoint gaps have common extensions, while coherence of the choices still needs higher cells. The allowed relations matter as much as the counts.

The [native prism theorem][pcroute] is especially useful here. Its connected graph has 41 complete routes as vertices and 54 faces as edges. It has free fundamental group $F_{14}$. Fourteen specified four-face cycles form an integral homology basis. Attaching disks along them makes this complex collapse to a tree, but each attachment requires a separate justification as an admissible law. A zero coefficient residual alone cannot supply such a disk.

[Theory358][pc358] chooses four chords as meridians, kills ten others and imposes six commutators to map to $\mathbb Z^4$. For $R=\mathbb Z[\mathbb Z^4]$, [Theory359][pc359] describes the abelianized kernel as $R^{10}\oplus\operatorname{im}(d_2:R^6\to R^4)$ of fraction-field rank 13. The higher comparison includes a nonzero sphere upstairs whose ordinary chain vanishes after forgetting deck labels. The four-chord choice is part of the map.

**A quantitative example.** On the separate 324-cell cochain problem, take $f=(e_0-e_{111})/10$ with zero-based addresses. An integral shift changes the periods on the eight-face cycles at roots 2 and 27 by integers. Their periods are $-1/10$ and $1/10$. Hence every correction $f+\delta h+J$ with integral $J$ has supremum norm at least $1/80$. For a short witness, set $J=0$ and use the following entries of $80h$, zero elsewhere.

| Coefficient | Two-cell addresses |
|---:|---|
| 1 | 0, 3, 9, 15, 16, 55, 166, 178, 221, 324, 327, 336, 340 |
| −1 | 1, 18, 167, 171, 184, 330 |
| −2 | 165 |

The corrected cochain has 32 nonzero entries, norm $1/80$ and exactly the original 85 periods. This checks an instance of [Theory361][pc361]. The earlier [Theory359][pc359] value $17/720$ was a feasible upper bound. The distinction between an optimum and the cost of a particular witness is equally important for gadget searches.

### Object-per-dimension and typed folds

[Theory 8, §17][pc8] distinguishes operation cells, histories, chain degrees and metric dimensions by their attachment maps. [Theory138][pc138] keeps a quotient, the data it collapses, their outside attachments and any reconstruction section. In ATG the placement dimension controls admissible maps. A degree-three cell does not automatically prescribe a three-dimensional placement.

[Theory328][pc328] proves an exact two-endpoint filling cost. Write $x=\sum_j r_j u_j$ with the real numbers $r_j$ independent over $\mathbb Q$ and $u_j$ rational vectors. Fix a nonzero rational multivector $\beta$ with $u_j\wedge\beta=0$ for all $j$. The minimum number of allowed rational-direction segments filling $[x]\beta-[0]\beta$ equals the dimension of the rational span of the $u_j$, even with extra vertices. A path between the endpoints gives the lower bound. A rational basis and contraction against $\beta$ supply a filling. This is a linear rank theorem for a specified boundary. Extending it to multi-terminal networks with shared resources requires a new argument. [Theory335][pc335] gives useful examples of actual cellular maps and nonunique homotopies.

### EML composition and decomposition

Odrzywołek's [elementary-function operator][emlsource] is $E(a,b)=e^a-\log b$. [Work127][pc127] reduces a safe real multiplication expression from 1,097 to 361 expanded gates, the latter with 79 distinct gate subterms. [Theory128][pc128] separates sharing, logarithm sheets and derivative data.

In [Theory306][pc306] the [compiler][pccode] shares 938 gates among three outputs. Counting a leaf as zero and each gate as one plus both expanded input counts gives 172,830, 383,673 and 44,940 occurrences, totaling **601,443**. The exact tests compare values, gradients and Hessians on a specified fixture. These counts describe the chosen expressions. Analytic gates, branch conditions, and potentially very large intermediate numbers prevent a direct comparison with polynomial circuit lower bounds.

The inverse problem has an exact obstruction. In [Theory157][pc157] let $u=E(x,1)$, $v=E(u,u)$ and $z=E(v,u)$. Shifting the logarithm in $v$ by $2\pi i k$ leaves $e^v$ unchanged. Even the full local output function cannot reconstruct that inner choice. [Theory218][pc218] instead fits within specified families, recovering six power exponents from jets and four Gamma packets from separately supplied pole sequences. An execution record can distinguish histories that analytic observations identify.

### Fox H-functions

[Theory213][pc213] treats a Mellin–Barnes integral as a global operation with a contour, branches and factor multiplicities. For example, the residue of $\Gamma(s)^2z^{-s}$ at zero is $-2\gamma-\log z$. Merging identical factors without their multiplicity changes the result.

The [finite Fox H obstruction][pc365] is a useful independent model for proving that compression fails. In the [original clock law][pc353] let $L(t)=\mathbb E[e^{-tZ}]=e^{-u\Psi(t)}$, $u>0$, where

$$
 \Psi(t)=\tfrac12\int_0^\infty e^{-x}\log(1+3t/(4x^2))\,dx.
$$

With $c=\sqrt{3t/4}$, the [exponential-integral series][gamma] leaves a logarithmic term $(1-\cos c)\log c$ in $\Psi$. The coefficient of $t^n(\log t)^n$ in $L$ is $(-3u/16)^n/n!$. In the Mellin integral for $\mathbb E[Z^w]$ this gives a pole of order $n+1$ before division by $\Gamma(-w)$ and of order $n$ afterwards. These are poles of the continuation. Actual moments have $-u/2<\Re w<1/2$.

Finite Gamma quotients have bounded pole order. So do finite sums under the common-strip, scaling and power-prefactor conditions of the linked proof. This excludes the specified finite Fox H representation, leaving mixtures and broader representations open. The transferable idea is to prove a bound for **every** representation in a class and then exhibit its failure on the target. Pole order itself has no established tensor restriction law here.

### Geometric compiler and integral cycle data

OpenAI's October [CM Hodge result][cm] concerns rational algebraic classes. Its [Gale theorem][gale] uses the coordinate product from complementary spaces $P,P^\perp$ to a Fermat variety, giving perfect pairings for full-support characters under its hypotheses. [Theory349][pc349] explicitly reads that source. [Theory357][pc357] specializes it to two elliptic intersections of quadrics mapping to a quadric surface, with degree 16, a degree-eight ruling calculation and signed rational cycle formulas. This is a documented source adaptation. The [cubic compiler][pccubic] similarly starts from specified plane ideals and a complete class comparison. It reconstructs a target in the supplied span.

**Source status matters here.** OpenAI withdrew the October manuscripts on [products of K3 surfaces][k3notice] and [Kuga–Satake correspondences][ksnotice] over a sign error in the construction they relied on. The K3 example below uses the continuation's own marked comparison. Neither withdrawn proof is used.

The [Theory442 octic manuscript][pcoctic] reports a saturated rank-36 residual lattice, a saturated rank-37 extension including $h^2$, and a rank-six fixed lattice with norm image of index 256. It exhibits a concrete limitation of internal pairings. The class $b_{000}/2$ pairs integrally with the displayed algebraic lattice and pairs to $1/2$ with a topological cycle. The latter rules out ambient integrality.

**Separate plane calculations** in §9 give the following [reproducible matrices][pcpart]. Each partition starts from a rank-344 plane lattice and 64 orbit sums of 512 planes. The entries below concern the image of those generators in the fixed lattice.

| Partition and generators | Fixed rank | Nonunit Smith factors | Index | Loss at $p=2,\lambda=1$ |
|---|---:|---|---:|---|
| (01)(23)(45), orbit sums | 35 | none | 1 | 0 |
| (01)(25)(34), orbit sums | 43 | 2, 8 | 16 | $\log(344/333)$ |
| Second partition with $h^2$ added | 43 | 2 | 2 | $\log(86/85)$ |

For the middle row the local mass is $41+1/2+1/8$. For the last it is $42+1/2$. The new geometric generator removes an order-eight class while leaving the rational rank fixed. This is more information than the scalar loss alone gives. The remaining index measures the specified generators, with full integral Chow descent still open. The [K3 manuscript][pck3] gives a related warning about changing fields. A marked complex comparison coexists with distinct good-reduction counts 96 and 56 at the displayed specialization.

The finite checks establish the plane matrix arithmetic given the presentation. They do not prove the geometric saturation arguments or the general Hodge and period results. The useful contribution here is explicit control of representative cycles, integral multipliers, markings and residual quotients on specified varieties.

## 7. The next experiments

### Where the search stopped

The programs answer different questions. ATG measures what restrictions can accomplish, including after taking powers. Our side-three search also demands a sequence of available operations in a particular host. A **port** here requests an exact signed term with context. A **supplier** is an operation that can provide it if its own inputs exist. Two requests in the same coefficient column can require different witnesses.

* [Plan 12](u3_plan12.md) and [Plan 13](u3_plan13.md) exclude specified binary support families. [Plan 18](u3_plan18.md) found 368 cross-owner exchanges in its bounded grammar but no complete rooted histories for using them from the fixed block.
* [Plans 24](u3_plan24.md) and [25](u3_plan25.md) isolate a protected occurrence and the signed relation `d602 + R2 → X`. Here `R2` is the specific companion `476dcea0…@62158`. [Plan 26](u3_plan26.md) finds no source-ready identity or one-service solution for its 15 demands. [Plan 27](u3_plan27_partial.md) remains paused with an incomplete checker. Its producer counts are outside the accepted negative evidence.
* [Plan 28](u3_plan28.md) produces a bounded grammar of live operations. [Plan 29](u3_plan29.md) groups 3,342 terminal presentations into 236 exact-state fibers. It evaluates 45,739 pairs and keeps a 3,106-edge spanning forest. Of these edges, 3,089 give typed local relations and 17 are context-blocked. The 290 support-minimal zero-effect supplier multisets are possible deletions only where all their terms already occur.
* Twelve producing orientations in the smallest shell, called `L1`, cover all twelve requested witnesses once. **None of 70 tested port hits improves the host.** Forty affect only costs, thirty also worsen the missing-source coordinate. Nineteen inherited selectors remain budget-limited. These are bounded facts about [the archived campaign](artifacts/plan29/plan29.json).

The clearest case is demand `b4789152…`. An atomic joint gives `0bc21ffe… → d6029da8… + fe931fdc…` while a proposed stepwise realization has a transient collision. The two exact producers of `0bc21ffe…` introduce `a9f28c3d…` or `274745f3…`. For each, the [six coordinates](plan-29.md) change as follows.

| State | Missing inputs | Blocked dependencies | Collision columns | Missing R2 | Suppliers | Peak weight |
|---|---:|---:|---:|---:|---:|---:|
| Before | 2 | 1 | 0 | 1 | 0 | 25 |
| After | 1 | 1 | 0 | 1 | 3 | 28 |

The remaining input is new. Using only the first column as a score would make the wrong decision.

### What can the external terms predict?

**Checked against the archived trials.** Key each trial by the ordered pair of multisets of its external required and produced signed term IDs. This retains multiplicities and the two sides of the equation. It forgets the host, intermediate operations and which port had been missing. The 70 trials have just 12 keys. Ten keys occur five times each with a single outcome. Each of the remaining two splits evenly between the two failure classes.

| Required IDs | Produced IDs | Example trial with one missing input before | Example trial with two before |
|---|---|---|---|
| `a1896e5a`, `fe7f142b` | `d6029da8`, `fe931fdc` | `a148d434be` | `d79f3a43cd` |
| `00d06807`, `a1896e5a` | `948ea3c3`, `d6029da8` | `8f2ca71650` | `c4d15e728e` |

IDs are abbreviated here. Each example ends with two missing inputs. In the first trial column the missing count worsens, while in the second only supplier cost changes. Each side of these equations touches 12 cells. Every nonzero external occurrence in all 70 trials has coefficient $\pm1$, so its two-site joint record has zero finite-place loss.

Even a perfect lookup using only the two external multisets can classify at most **60 of 70** trials by failure class. This limit also applies to every price computed solely from those multisets. Adding the initial missing-input count produces 14 keys with a single class each. That is an in-sample observation. All 70 trials failed to improve the host, so the data cannot test recognition of a success.

### A. Classify minimal prerequisite sets first

This is the [existing Plan 30 recommendation](u3_plan29.md), refined with a comparison experiment. No new search is claimed here.

1. Start with the two `b478` alternatives, then classify all 16 directed `L1` orientations. For each host retain the exact consumed and produced multisets, physical cooutputs, protected terms, owner and resource constraints, dependencies, collisions, `R2` and peak. Enumerate inclusion-minimal prerequisite multisets within the declared depth. Keep ties and incomparable outcomes.
2. Normalize only by deletions present literally in that host. Test one bounded additional composition. Replay all 729 coefficients, all required intermediate states and the final signed substitution. Keep an atomic proof separate from a schedule of its parts.
3. On the same trials compare a record of the column, the signed occurrence, and the occurrence together with its owner and prerequisite. Define the assignment and placement before ranking trials. For each nonzero two-site record compute exact rank and Smith factors. If the total residual is zero, use a nonzero tagged input or output as baseline. A difference of two $-\infty$ prices is undefined.
4. **Decision.** A positive construction must be source-ready with the required companion, preserve every guard, and improve the declared Pareto vector. A useful measurement must separate an actual execution outcome missed by a cheaper baseline. Use a held-out host and the known failures as controls. If all scores tie, record that failure. Permit pruning only after a proof over all allowed continuations. A budget exit remains unknown.

### B. Determine which closed paths have computational fillings

The complete undirected graph of within-fiber pairs described by Plan 29 would have cycle rank $45{,}739-3{,}342+236=42{,}633$ before attaching faces. That is a count for the comparison graph, distinct from the 290 zero-effect multisets. The retained forest has no cycles at all. Neither count is the homology of an executable rewrite system.

Build a small directed graph of actual host states. Keep an edge only with its replay and preserve distinct routes to the same state. Start with commuting independent moves, verified inverse pairs and admissible atomic-versus-sequential comparisons as candidate faces. Require both boundary paths to exist. The transient collision in `b478` is a negative control. Compute the boundary matrices over the integers and keep the ordered attaching words. A homology class and a nontrivial fundamental-group element require different proofs.

A price difference assigned to each edge from the same state function telescopes to zero around every loop. It can never by itself detect Work2 holonomy. A path's maximum live record price can still vary. Compare that peak with the existing peak weight on paths with identical endpoints. Only after an explicit transport law is supplied should one test order-sensitive loop invariants.

### C. Separate the sites and test a genuine three-leg obstruction

Keep both inputs and the output at distinct points. Section 4 gives a four-site example whose distinction relies on a record. Section 5 already gives an exponential lower bound for converting the unmarked group tensor $V$ to $U$ at 2. Seek explicit upper bounds in that direction and test the reverse conversion. Independently ask whether a common finite-place sample distinguishes the two at some placement and scale. For a conversion as above, monotonicity forces $P(U)-P(V)\le W(S)(\log m)/k$. A lower bound on $\log m$ alone gives no positive lower bound on that price difference. For polynomial multiplication $C(a,b)$, test which label merges can actually be performed independently at the chosen sites.

### D. Set a higher bar for an asymptotic claim

For any candidate invariant, state its field, coefficient ring, site grouping, allowed maps, and whether it measures the tensor, a marked presentation, or an execution. Test basis changes, extra cancelling pairs, regrouping of co-located legs, full direct sums, ordinary sums, powers, and changes of scale. Specify how the extra marks can be erased and bound the cost of restoring them. To turn a fixed presentation cost into a tensor lower bound one needs control over **every** competing realization, including mixed decompositions of powers. To claim an adelic comparison one also needs compatible laws and a uniform height bound. These are the main gaps to the OpenAI program.

## 8. Reproducing the comparison

Run from the root of this repository with Python 3.11 or later. The first command verifies the committed binary exhaustion certificate. The Python examples use only this checkout and the standard library. The first uses the orbit routines and the integral terms in `brent.py`. A factor is flattened in row-major order. Index 34 means $A_{21}B_{11}\to C_{21}$.

```sh
python -B gf2_exhaustion.py
```

```python
from collections import Counter
from fractions import Fraction
from itertools import product
from math import gcd
from brent import strassen_decomposition
import gf2_exhaustion as ex

cells = list(product(range(4), repeat=3))
goal = [int(i//2 == k//2 and i%2 == j//2 and j%2 == k%2)
        for i, j, k in cells]
profiles = Counter()
for slots in ex.declared_orbit_rows(strassen_decomposition(ex.GF2), ex.FORMAT_222):
    visits = [sum((a >> i) & (b >> j) & (c >> k) & 1 for a, b, c in slots)
              for i, j, k in cells]
    assert [v % 2 for v in visits] == goal
    largest = max(v.bit_count() for slot in slots for v in slot)
    assert max(visits) <= 3
    profiles[largest, visits.count(1), visits.count(3), visits.count(2)] += 1
assert profiles == {(2, 8, 0, 12): 4, (4, 8, 0, 19): 24, (4, 7, 1, 23): 8}

def terms(t, s):
    for term in strassen_decomposition().terms:
        (a,b,c,d), (A,B,C,D), (e,f,g,h) = term.factors
        yield ((a-t*b, b, c-t*d, d),
               (A, B-s*A, C+t*A, D+t*B-s*(C+t*A)),
               (e+s*f, f, g+s*h, h))

def rows(t, s):
    slots = list(terms(t, s))
    X = [[x[i]*y[j]*z[k] for x,y,z in slots] for i,j,k in cells]
    assert list(map(sum, X)) == goal
    return X

def mass(ds, p):
    def weight(d):
        scale = 1
        while d % p == 0:
            d //= p
            scale *= p
        return Fraction(1, scale)
    return sum(weight(d) for d in ds if d)

original = rows(0, 0)
assert all(any(r[g] == 1 and sum(map(abs, r)) == 1 for r in original)
           for g in range(7))
assert rows(1, 1)[34] == [-1, 0, 0, 1, 0, 1, 0]
assert list(map(any, rows(2, 0))) == list(map(any, rows(3, 0)))
for t, s in [(0, 0), (1, 1), (2, 0), (3, 0)]:
    ds = [gcd(*r) for r in rows(t, s)]
    print((t, s), Counter(d for d in ds if d), mass(ds, 2), mass(ds, 3))
```

The second example checks the 70 recorded equations and the ambiguity count independently of the search. It reads the stored terms and outcomes. It does not construct schedules.

```python
from collections import Counter, defaultdict
from pathlib import Path
import json

report = json.loads(Path("artifacts/plan29/plan29.json").read_bytes())
trials = report["focus"]["shell_context"]["selector_frontiers"]["trials"]
boundary, enriched = defaultdict(Counter), defaultdict(Counter)
for trial in trials:
    sides, totals = [], []
    for side in ("required", "produced"):
        terms = trial[f"external_{side}_terms"]
        sides.append(tuple(sorted(t["term_sha256"] for t in terms)))
        total = [0] * 729
        for term in terms:
            for m, x in term["entries"]:
                assert 0 <= m < 729 and abs(x) == 1
                total[m] += x
        totals.append(total)
    assert totals[0] == totals[1]
    key = tuple(sides)
    old = trial["old_defect_vector"][0]
    label = trial["pareto_class"]
    boundary[key][label] += 1
    enriched[key, old][label] += 1

assert len(trials) == 70 and len(boundary) == 12 and len(enriched) == 14
assert Counter(tuple(sorted(c.values())) for c in boundary.values()) == {
    (5,): 10, (5, 5): 2}
assert sum(max(c.values()) for c in boundary.values()) == 60
assert all(len(c) == 1 for c in enriched.values())
```

**Local replay.** The binary verifier and both Python examples passed. The [Plan 29 checker](plan29_wire.py) rebuilt the relation basis and shell, checked the selector and host trials, and verified the Plan 30 decision. **The full replay remains incomplete.** The [final pause check](plan29_check.py#L1268-L1284) requires fresh metadata from six original Plan 27 SQLite databases, all absent here. I separately verified that all six archived metadata records agree exactly between Plans 28 and 29, and recomputed the Plan 29 campaign and embedded report IDs. Agreement of the archives cannot establish the current state of those databases.

The [input check](plan29_check.py#L141-L158) also requires the Plan 28 commit `655ac6e` in local ancestry and compares the serialized absolute path in the [input binding](plan29_input.py#L605-L613), even though the binding marks that path as outside the scientific identity. I fetched that parent and exposed this checkout read-only at the archived path in a private mount namespace for the replay. The two examples above work at ordinary checkout paths without the old databases.

**External evidence.** The retained Theory357, Theory359 and Theory306 tests passed (21 tests) using the pinned [group data][pcgroup] and [flow certificate][pcflow] in temporary storage. The $1/80$ witness can be checked by applying `arithmetic_delta(2, h)` and the period evaluator used in the [Work2 tests][pcgraph]. The [Pascal checks][pcrdic], [Lucas data][pclucas], [parameter fits][pc218] and [octic orbit matrices][pcpart] are separate finite evidence. The reported geometric and asymptotic results retain their source hypotheses. No full replay of the external atlas, formal proof audit, or resumed Plan 27 computation is implied.

[pc]: https://github.com/ognian-/poly_complex/tree/b0b5416e2567c51dce4047d60ee34fdc2055e96f
[pcroute]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work2-native-prism-presentation-theorem.md
[pc358]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory358-work2-group.md
[history]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/history.md
[pc442]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory442-synthesis-v1.md
[pc145]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-145.md
[catalogue]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/CONTENTS.md
[openai]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/README.md
[oct]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Matrix-Multiplication-Nine-Fourths-October-2-2026/build/paper.tex#L47-L112
[octgrowth]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Matrix-Multiplication-Nine-Fourths-October-2-2026/build/paper.tex#L113-L136
[novhistory]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/history.md#november-24-2026
[vp]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/VP-and-VNP-are-different-November-23-2026/paper.pdf
[nov]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/build/intro.tex#L38-L58
[mm]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/The-matrix-multiplication-exponent-is-nine-fourths-November-24-2026/build/intro.tex#L1-L86
[path]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Paths-trees-and-grids-separate-Valiants-hierarchy-November-24-2026/build/intro.tex#L1-L78
[perm]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Circuit-lower-bounds-for-Hamiltonian-cycle-and-the-permanent-November-24-2026/build/intro.tex#L1-L42
[fft]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/The-logarithmic-exponent-of-finite-Fourier-transforms-November-24-2026/build/intro.tex#L1-L56
[tape]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/build/intro.tex#L1-L88
[sun]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/An-exponential-bound-for-sunflowers-November-24-2026/build/intro.tex#L1-L40
[dec]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex#L234-L301
[ad]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Adelic-comparison-for-tensors-and-Hodge-filtrations-December-11-2026/build/main.tex#L336-L444
[per]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Monodromy-and-algebraic-relations-among-periods-December-11-2026/build/main.tex
[f382]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/CONTENTS.md#family-382
[sc]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Schanuels-conjecture-December-11-2026/build/main.tex
[f383]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/CONTENTS.md#family-383
[f384]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/CONTENTS.md#family-384
[simprior]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/build/main.tex#L245-L256
[sim]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/build/main.tex#L192-L241
[windows]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/build/main.tex#L474-L511
[height]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Absolute-spectral-height-inequalities-on-the-projective-line-December-14-2026/build/main.tex
[f385]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/CONTENTS.md#family-385
[rules]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/build/main.tex#L112-L193
[criterion]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/build/main.tex#L343-L368
[tripod]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/The-matrix-multiplication-exponent-is-nine-fourths-November-24-2026/build/intro.tex#L131-L210
[record]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/build/main.tex#L313-L339
[smith]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/build/main.tex#L258-L268
[wire]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/build/main.tex#L283-L297
[tight]: https://staff.fnwi.uva.nl/j.zuiddam/diss/diss_v2.pdf#page=77
[pc191]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory191.md
[pc192]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory192.md
[pc315]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory315-rdic.md
[pc157]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-157.md
[pc159]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-159.md
[pc160]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-160.md
[pc189]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory189-binomial-primality-iff.md
[pcprimes]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/apoly/theory191_pascal_prime.py
[pc235]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-235.md
[aks]: https://annals.math.princeton.edu/wp-content/uploads/annals-v160-n2-p12.pdf
[pclucas]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory192-lucas-n-plus-one-certificates.json
[pc193]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/apoly/theory193_recursive_lucas.py
[pc359]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory359-work2-adjudication.md
[pc361]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory361-work2-adjudication.md
[pc8]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-8.md
[pc138]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-138.md
[pc328]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory328-incident.md
[pc335]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory335.md
[emlsource]: https://arxiv.org/abs/2603.21852
[pc127]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-127.md
[pc128]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-128.md
[pc306]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory306-eml.md
[pccode]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/apoly/theory306_eml.py
[pc218]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/apoly/theory218_parameters.py
[pc213]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-213.md
[pc365]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/campaign-code/theory365/clock-object/finite-foxh-pole-obstruction-proof-v1.md
[pc353]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory353-levy.md
[gamma]: https://dlmf.nist.gov/6.6#E2
[cm]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/The-rational-Hodge-conjecture-for-CM-abelian-varieties-October-6-2026/build/main.tex
[k3notice]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/The-rational-Hodge-conjecture-for-products-of-K3-surfaces-October-4-2026/README.md
[ksnotice]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Algebraicity-of-Kuga-Satake-Correspondences-for-K3-Surfaces-October-3-2026/README.md
[gale]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Abelian-covers-Gale-correspondences-and-the-Hodge-conjecture-for-powers-October-6-2026/build/paper.tex#L2810-L2835
[pc349]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory349-source-reading.md
[pc357]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory357-geometric-adjudication.md
[pccubic]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory328-compiler.md
[pcoctic]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/campaign-code/theory442/octic/manuscript-v1.md
[pcpart]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/campaign-code/theory442/octic/supplement/partition_arithmetic_v1.py
[pck3]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/campaign-code/theory442/k3/manuscript-v3.md
[pcgroup]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/campaign-code/theory358/root/work2-poly-group-comparison.json
[pcflow]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/campaign-code/theory358/work2/unit-flow-certificate.json
[pcgraph]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/tests/test_theory359_work2.py
[pcrdic]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/apoly/theory192_adelic_rdic.py
