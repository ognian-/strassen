# poly_complex and arithmetic tensor geometry

**A research reference for strassen · 17 December 2026**

How much of a computation survives when we keep only its result? In `poly_complex` this question leads to histories, attachments, choices of lift, integral models, analytic domains and actual equations for cycles. OpenAI's arithmetic tensor geometry (ATG) asks what transformations can achieve given the positions of tensor legs, the coefficient field and the maps allowed at each place. The two questions meet whenever a computation forgets a label and later needs it back.

**The strongest common ground is a map with specified fibres.** Take a finite family of derivations and send each to its endpoint. The matrix of this map sees which endpoints are reached. Its kernel remembers alternatives. Its transpose followed by summation counts them. Insisting on a symmetric way to choose a lift can introduce a denominator even when the map itself has unit Smith factors. [Section 4](#4-a-calculation-that-connects-the-programs) makes this precise. It explains why one can get a different answer to an arithmetic question without changing the underlying set of computations.

The most promising use of the two programs together is to take a concrete obstruction from `poly_complex`, give the missing information its own tensor legs, and bound what it costs to supply, communicate or erase those legs. The hardest remaining step is to show that **every** permitted implementation has to pay. The complementary direction is equally important. When the ATG value is fixed, use the actual fibre to classify what can still vary. Many of the most informative examples below have equal prices.

One result of that approach is an [exact finite cost of restoring a label](#when-is-a-missing-label-already-supplied). With a full record at the sender and a summary at the receiver, count how many different answers occur within each summary class. At unit distance the worst extra cost in bits is the binary logarithm of the largest count. It is one bit for the failure class of the archived Plan 29 trials given the external term lists. Adding the initial missing-input count makes it zero on those trials.

## 1. How to use this reference

| If the question is about… | Start here | Read alongside it |
|---|---|---|
| A paper, theorem or cost model | [2. ATG from geometry to arithmetic](#2-atg-from-geometry-to-arithmetic) | [10. Periods and heights](#10-periods-heights-and-the-limits-of-transfer) |
| The original polyhedra, rewriting or categorical operations | [3. Objects and maps](#3-what-the-polyhedral-program-keeps) | [6. Work2 and proof geometry](#6-work2-and-proof-geometry) |
| Lifting a result back to a computation | [4. Fibre calculation](#4-a-calculation-that-connects-the-programs) | [8. Expression languages](#8-expression-languages-and-execution) |
| Factorization, Pascal carries, primes or Fourier analysis | [5. Arithmetic](#5-factorization-carries-and-primality) | [7. RDIC and spectra](#7-rdic-metrics-and-spectra) |
| Operators, noncommutative products or spectral geometry | [7. RDIC and spectra](#7-rdic-metrics-and-spectra) | [9. Mellin transforms](#9-fox-h-functions-clocks-and-inverse-data) |
| The geometric compiler, K3 or octic examples | [11. Cycle construction](#11-the-geometric-compiler) | [12. Other receiving theories](#12-other-receiving-theories) |
| Discrete Lie groups, categorical Kähler geometry or condensed and perfectoid coefficients | [Second comparison](poly_complex_atg_global.md) | [One building example through all three lines](poly_complex_atg_global.md#7-one-example-through-all-three-lines) |
| Discovering a connection or designing a test | [13. Discovery and verification](#13-discovery-and-verification) | [14. Research agenda](#14-research-agenda) |
| Matrix multiplication, exact visits or Plan 29 | [8. Expression languages](#8-expression-languages-and-execution) | [The gadget comparison](atg_comparison.md) |
| Locating an earlier result by number | [Register of Theories 1–442](poly_complex_sources.md) | [The original polynomial model][t1] |

**Scope.** The source snapshots are [`poly_complex`, `audit-4-continuation`][pc] at `b0b5416e2567c51dce4047d60ee34fdc2055e96f`, [OpenAI's mathematical manuscripts][history] at `d8a83e95f2784780115951f4e26343f0de305676` and `strassen` at `a332c9c`. The ATG survey follows the October precursors, the November tensor family and the December developments and applications through the December 14 release. The [wider catalogue][catalogue] contains many other topics. The October algebraic-cycle papers enter through a separate geometric connection. They have a different role from the tensor theorems.

**Evidence.** I matched the 82,382 top-level Markdown files in the trimmed continuation to the public Git tree by blob ID. They include 42,655 numbered Work files. The [source register](poly_complex_sources.md) gives a reading path through every numbered Theory. This is a scope comparison based on selected arguments, calculations, counterexamples and later syntheses. File identity verifies provenance. It gives no mathematical certification. I did not replay the full computational archive, check every individual Work or audit the OpenAI proofs. The [OpenAI verification statement][openai] and the continuation's [own qualifications][pc442] govern attribution.

Unless explicitly marked **derived here**, statements about a paper or a campaign report the linked source within its hypotheses. **Checked** refers to a finite test described here or in the linked companion. **Proposed** denotes work still to do. A later source can strengthen a bound, change a receiver or withdraw an argument. Dates and similarities establish no priority claim. In this document a *receiver* is the concrete mathematical object on which a claimed construction must work, such as a specified lattice, circuit, operator domain or host state.

### The short comparison

| Coordinate | ATG | poly_complex | What a transfer must supply |
|---|---|---|---|
| Object | Array with factors at named sites | Typed cell, diagram, map, witness or marked realization | A finite encoding and a statement of what it forgets |
| Transformation | Local linear maps with field, integrality or norm conditions | Rewrites, transport, elimination, restriction, lift or deformation | A map at each site and a proof that the original guards survive |
| Product | Independent external factors with legs grouped by site | Also substitution, shared-base products, relative tensor products and gluing | Which choices remain independent |
| Sum | Full block sum on every site has a specified price | Alternative routes, signed sums and quotients can identify or cancel terms | A block label and the map that later erases it |
| Arithmetic | Local valuation, scale, global height and compatible choices | Lattices, divisors, carries, torsion, branches and deck actions | An integral model of the same object at the places compared |
| Geometry | Euclidean placement, filtration displacement and frequency windows | Attachments, moduli, metrics, monodromy and actual varieties | A construction relating those geometries |
| Quantifier | Uniformity over tensors, maps or powers in a theorem | Often a complete classification in one bounded model, sometimes a family theorem | State exactly what varies and which constants stay uniform |
| Output | Cost, inequality or existence of a functional | Often a reconstructing witness, counterexample or missing input | An extraction theorem if a numerical conclusion is to produce a witness |

### Reading across the numbered series

These are routes through the mathematics. A connection marked **comparison** requires a new identification before results can be transferred.

* **From a repeated variable to a period.** [Occurrence equality][w198] leads to the [branch action on ordered factors][t20]. A [sheeted EML computation][t157] can hide this action, while an [ordered attaching word][t55] can retain it. **Comparison** with the [complex Schanuel proof][osc] concerns exactly which path data survive taking the exponential.
* **From an arithmetic cut to a local price.** [Nested blocks][t159] acquire [shuffle multiplicities][t161]. The [Pascal chart][t191] measures carries in those multiplicities. [The diagonal calculation](#from-pascal-rows-to-a-measured-tensor) turns the same integers into an ATG price and identifies the address information lost in the process.
* **From a network to an inverse problem.** A [boundary elimination][t72] has [marked derivatives][t73]. A [Mellin residue][t213] can require a jet whose order grows with pole multiplicity. **Comparison** with [masked reconstruction][t218] asks whether a fixed set of measurements can still identify the parameters.
* **From a determinant to a stochastic operator.** The [logarithmic trace][pc353] gives a Bernstein exponent. It feeds an [RDIC generator][rdic362] and a [Mellin obstruction][pc365]. These constructions share a function, with different inputs and different conclusions.
* **From rewrite topology to an integral class.** [Higher rewrite comparisons][pc359] keep deck labels. [The period curve][t409] actually maps to a Work2 skeleton. [The marked cochain comparisons][t432] encounter denominators. **Comparison** with [integral orbit sums](#k3-arithmetic-descent-and-the-octic-lattice) asks what part of a denominator comes from symmetry and what part comes from the chosen lattice.

## 2. ATG from geometry to arithmetic

### October and November

The [October 2 paper][oct] reports the upper bound $\omega_{\mathbb C}\le9/4$. The relevant maneuver is separating blocks that still share a leg. It uses a Fourier label and a degeneration penalizing mismatched labels, with an auxiliary dot product. The polynomial multiplication tensor $\sum_{i,j}x_i\otimes y_j\otimes z_{i+j}$ then constrains spectral points. A family of marked terms supplies a plausible index set. To apply the proof one must show the required block independence on the other legs and account for the field, degeneration and auxiliary resources. Calling the terms distinct cannot accomplish that.

The [November 23 preliminary separation][ovp] is subsumed by two entries in the [November 24 family][novhistory]. The following are the reported statements and the nearest operational tests in the continuation.

| Paper | Mechanism and scope | What to compare |
|---|---|---|
| [Euclidean geometry of tensors][onov] | Over any field one can choose compatible spectral measurements for finite placements in a real Hilbert space. A bit shared across a set costs its normalized mean width. | The boundary of a gluing must say where a shared value already exists. |
| [Matrix multiplication][omm] | Reports $\omega_F=9/4$ over every field. The lower bound uses replicated trivalent networks and independent tests. For side $n$, asymptotic rank is $n^{9/4}$ and geometric border rank is at least that large. | [Theory 147][t147] prices one chosen factorization. The [gadget study](atg_comparison.md#why-euclidean-placement-gives-only-exponent-two-here) explains why optimizing a Euclidean triangle gives only exponent two. |
| [Graph state sums][opath] | Paths, trees and grids separate formulas, branching programs, circuits and VNP, including the stated degree-component border bounds. The variables and growing graph family are part of the result. | A tree and a shared DAG for a fixed expression give a measured size difference. A separation of complexity classes needs a family and a bound against all circuits in the smaller model. |
| [Hamiltonian cycle and permanent][operm] | Quantitative lower bounds for the directed Hamiltonian polynomial over every field and the permanent outside characteristic two. | A Hamiltonian cycle describing a legal rim is one witness. Computing the polynomial over all cycles is another problem. |
| [Finite Fourier transforms][offt] | For the stated abelian groups and splitting fields with invertible group order, binary linear gate count has order $N(\log N)^{1/2+o(1)}$. | A character basis may identify algebras over a field. Circuit cost and integrality of the inverse require separate checks. |
| [Multiplication on tapes][otape] | One deterministic multitape machine achieves $n(1+\log n)^{1/2+o(1)}$ time with linear space. The matching exponent lower bound assumes variable-count Weak ETH. | Include input preparation, motion, alphabet, precision, dispatch and output in a machine comparison. |
| [Sunflowers][osun] | For fixed $r\ge3$ the bound is exponential in the maximum set size, independent of the ground set. | A common core in a family of supports still needs compatible sign, ownership and boundary data. |

### Which functional is in use

Fix a finite set $S$ of sites. Group all legs at each point. A restriction applies a linear map to each group. An equality test on two indices can be made by a single contraction when they meet. At distinct points one product of scalar maps has rank at most one and cannot impose a higher-rank equality test. A wire is a shared index on two points. For a set $S$ the more general shared label is

$$
D_S(q)=\sum_{j=1}^q \bigotimes_{s\in S}e_j .
$$

Write $w=W(S)$. In the plane this is half the perimeter of the convex hull, counting a segment twice. In higher dimensions use the normalized mean width. The November paper measures bits. Below we rescale to natural logarithms except where a binary estimate is stated.

For $w>0$ the geometric value is $H=w\log F_S$ for a normalized spectral point. $F_S$ multiplies on tensor products, adds on full direct sums, and is monotone under restriction. At a finite place a local value $P$ has the corresponding product and block rules for **integral** maps, with a different scalar value. See the [definitions][rules] and the [criterion for asymptotic restriction][criterion].

| Operation | Exact rule or bound |
|---|---|
| Independent tensor product | Values add. The logarithm of zero is $-\infty$. |
| Full direct sum on $S$ | Values $a_j$ combine as $w\log\sum_j e^{a_j/w}$. For zero width take the maximum. |
| Sum in a common format | Fold the direct sum locally to get an upper bound. Cancellation may be complete. |
| Scalar $c\ne0$ | $H(c)=0$. At a place above $p$, $P_\lambda(c)=\lambda\log\lvert c\rvert_v$ with $\lvert p\rvert_v=p^{-1}$. |
| Shared label | Both prices equal $w\log q$. Moving a $q$-dimensional leg distance $d$ changes either price by at most $d\log q$. |
| Record a function $f$ of the summation variable | Append $e_{f(x)}$ at a chosen point to each $S(x)$ in $T=\sum_x S(x)$. Erasure is a restriction. For nonzero $T$, the increment is nonnegative. |

For a fixed field and fixed set of at least two sites, $F(U)\le F(T)$ for **every** spectral point is equivalent to realizing $U^{\otimes k}$ from a full direct sum of $\exp(o(k))$ copies of $T^{\otimes k}$. The theorem quantifies over the spectrum. One chosen compatible $H$ provides a necessary inequality. Equal values do not construct the conversion.

### How the proofs use more than cuts

The [November proof strategy][flat] distinguishes what the rules force on a Euclidean flat from why such flats exist in every finite dimension. Wire composition gives the triangle inequality. Interpolation and exterior powers control the cost when positions move, and a crossing argument gives nonpositive curvature in the spectral space. On a flat, interior points add no cost to a shared bit. Triangle and support-function calculations determine the width. The existence part argues against a largest flat dimension. Concentration on high-dimensional frames then gives compatible prices for the prescribed Hilbert space. An arbitrary metric on a proof graph has none of this structure guaranteed.

The [December cut example][cuts] shows exactly what a library of flattenings misses. Put $D_S(d)$ and the following tensor on the unit equilateral triangle,

$$
U_d=\sum_{j=2}^{d}(e_1\otimes e_j\otimes e_j+
 e_j\otimes e_1\otimes e_j+e_j\otimes e_j\otimes e_1).
$$

For $d\ge2$ all three nontrivial flattenings of both tensors have rank $d$. In each flattening of $U_d$ the rows have disjoint, nonempty unit supports, so even the integral nonzero Smith factors agree. Yet each of the three sums is a wire with a fixed vector on the remaining leg. Folding a full direct sum gives

$$
H(U_d)\le\log(d-1)+\tfrac32\log 3,\qquad
H(D_S(d))=\tfrac32\log d .
$$

At $d=32$ the gap is already strict since $27\cdot31^2<32^3$. It grows without bound. This provides a ready-made negative control for any proposed reconstruction of a three-site price from two-site data.

### December changes the quantifiers

1. **Two simultaneous errors.** The [December 11 ATG manuscript][dec] treats a product $Y$ of shared indices. Write $Y=Z+G+L$, where $2^b Z$ is integral, $G$ is divisible by $2^q$ entrywise, and $L$ is small in relative Frobenius norm. In the power version take $b/q\to0$, relative norm error tending to zero, and subexponentially many restricted wire products in $Z$. Some product must pay the target cost up to sublinear loss. The finite theorem uses a supremum of geometric values. A modular equality and a numerical approximation on unrelated lifts do not meet the joint hypothesis.
2. **All places of one field.** [Adelic comparison][ad] uses a totally imaginary number field $K$. For each positive scale it supplies distributions on local functionals. With normalized place weights $n_v$ and local array norms $F_v$ (maximum at finite places and Euclidean at infinity), the expected nonnegative gaps $H+\lambda\log F_v-P_v$ have weighted sum at most $\lambda$ times logarithmic height. At infinity the direct-sum width is $W+\lambda/2$ and contractions are norm controlled. That shift matters when translating a metric example.
3. **Common samples across tensors and scales.** The [December 14 simultaneous theorem][sim] supplies one $H$ over $\overline{\mathbb Q}$ and a probability law for each prime on a place and a scale-one functional. Use $P_\lambda(T;x)=\lambda P_1(T;x/\lambda)$. For every nonzero algebraic-integer tensor and every positive scale,

$$
P_\lambda(T)\le H(T),\qquad
\sum_p\mathbb E_p\!\left[H(T)-P_\lambda(T)\right]\le \lambda h_\infty(T).
$$

The first inequality holds on the support. The second is an expectation. For rational integers $h_\infty(T)=\log\|T\|_F$. For a number field average the log norms over complex embeddings. For a [record][record] $T'$ this gives a useful test. Write $c_\Pi=\Pi(T')-\Pi(T)$. Then

$$
\sum_p\mathbb E_p\lvert c_{P_\lambda}-c_H\rvert
\le\lambda\bigl(h_\infty(T')+h_\infty(T)\bigr).
$$

Both evaluations inside one difference must use the **same local sample**. Choosing the best functional separately for each representation would answer a different question. Zero residuals also require care. Compare tagged nonzero sides of an identity before erasing the tags.

The [two-error proof outline][twoerrors] explains the scale change. Divisibility gives a lower bound for a nonzero minor while singular values give an upper bound. Individual cuts lack the sum rule needed for traces. Many copies are arranged in a lattice box and contracted to its boundary. The external data grow with the boundary while the error estimates benefit from the number of tiles. The argument must control both errors through substitutions. In the [adelic proof][adelicproof] high powers and a grid comparison are combined with lifts to a field with many embeddings and an unnormalized trace. Regularization and simultaneous selection then give the functionals. Repeating one fixed finite gadget without these estimates would leave the crucial growth comparison missing.

### From finite rings to windows

The [construction of a reading][powerread] starts from powers of an input. For height $h>0$ and positive valuation parameter $s$, the limiting diagonal term has value $-h\log(1-e^{-s/h})$. A variable ranges over a full finite ring with only its floor record. One subtracts the contribution at input zero, keeping the auxiliary variables. First increase the precision and residue supply at fixed $b$, then rescale the radius $\rho=r/b$ and let $b$ grow in the stated regime with $b\lambda_b$ bounded. These are successive limits, taken with the paper's ultrafilters. The [sector argument][sector] places auxiliary labels far away, subtracts a common cost, and uses additivity under angular subdivision. Its multiplication step controls rare carries when residue computations are lifted. The exact Witt carry in Section 12 is a useful finite input to test. Counting a carry once provides no asymptotic rarity estimate.

The [frequency-window computation][windows] measures a function of fresh ring variables after specified successive limits. For a bounded nonnegative height $F(n,r)$ on a compact positive radial interval the capacity uses $d\omega(n)\,dr/r$. A second window $G$ on the same input in the same sector has maximal additional increment given by integrating $(G-F)_+$. For a polynomial with fixed possible exponents on independent fresh inputs recorded at the floor, the corresponding integrand is

$$
(F(n,r)-\beta/r)_+,\qquad
\beta=\min_{\nu\ne0}\lim_b b\,\mathrm{val}(c_{\nu,b}).
$$

Thus a many-to-one power can have full capacity. A fixed finite-field function, a finite detector list or an interval of eigenvalues need not obey this formula. One must identify the ring tower, coefficient scaling, previous records, sectors, order of limits and input independence. Sections 5 and 10 show where those requirements matter.

## 3. What the polyhedral program keeps

### From faces to circuits

In [Theory 1][t1] a variable or a scalar labels a vertex. Multiply the labels around an external face and sum over the active external faces. Internal faces and zero scaffolding require a convention. With the original constant alphabet $0,\pm1$, collect the exponent vector $\alpha$ and sign of each nonzero face. The signed measure

$$
\Phi(K)=\sum_F \epsilon_F [\alpha_F],\qquad
\operatorname{ev}(\Phi)=\sum_\alpha \Phi_\alpha X^\alpha
$$

is complete for equality as formal commutative polynomials. Quotient equality modulo relations and equality at a numerical point are weaker. Independent polynomial indeterminates make the coefficient vector faithful. They do not reconstruct a cellulation. Conversely, bare homotopy type has no reason to determine vertex labels. The same ball can carry distinct polynomials.

A face contributes at most one signed monomial. Therefore $\sum_\alpha |\Phi_\alpha|$ is a lower bound for active face count, attained by the monomial pyramids. A triangle has degree at most three in the literal model. Changing the allowed face weights, introducing macrofaces or pricing a shared circuit changes this optimization. The [early correction][w2] is worth reading before using endpoint claims. A reversible certificate reaches an endpoint under a stated structural equivalence. Equality of $\Phi$ alone cannot certify that path.

The original program also explores Pachner moves, incidence, braids, knots, ribbon categories, Newton supports and discrete Morse reductions. Each asks for an invariant of a different collection of moves. Subdivision can introduce new evaluated faces. A crossing needs ordered strand and braiding data. A Morse reduction needs a compatible matching and chain transport. One cannot read any of these choices out of a commutative coefficient.

**A small test of sharing.** [Work 144][w144] and [Work 198][w198] keep fresh occurrences separate. For $p=x_Ly+x_Rz$ and $\delta=x_R-x_L$,

$$
p-x_L(y+z)=\delta z,\qquad p-x_R(y+z)=-\delta y .
$$

Equality on the diagonal has an explicit lost normal direction. If $z=0$, the first comparison also vanishes off the diagonal. A proof of universal factorization must specify the quotient or verify the identity before specialization. In a tensor network the equality tensor copying a basis label can implement a shared discrete choice. A linear map copying basis states does not clone an arbitrary linear combination into its tensor square. The algebra of variables, the wiring of labels and the equality of values are three separate inputs.

### What changes in a fold

The sequence from [Theory 8][t8] through [Theory 11][t11], [Theory 35][t35], [Theory 55][t55] and [Theory 138][t138] replaces a scalar quotient by a map $q:X\to Y$ together with the collapsed data, their external and higher attachments, any chosen section and the first datum that cannot be recovered. The elementary identity $X\cong\coprod_{y\in Y}q^{-1}(y)$ needs no choice. A section needs a lift on every fibre. A uniform product model needs compatible identifications of the fibres. Transport of chosen lifts through a commuting square is stronger still.

For example, [Theory 138][t138] removes 116 duplicate vertices and 116 internal edges on the specified presentation. The enriched version reconstructs the incidences. The raw quotient need not preserve the spectrum of the graph. The mathematical distinction matters for ATG. A price of erasure measures a comparison of marked arrays. Reconstruction requires a map in the reverse direction, often one natural in boundary changes or equivariant for a group.

A **residual** is whatever the chosen test still fails to match. It might be a coefficient, a word in a fundamental group, an integral quotient, a compatibility equation or a missing analytic estimate. Before adding residuals, identify a common target and check that addition is meaningful. Two unsatisfied relations can cancel after taking a scalar sum. A path whose endpoint residual is zero can still use an unavailable input.

### Object per dimension

The original idea becomes more useful as a set of independent indices. [Work 129][w129] tests group and crossed-module models. Two consecutive chain differentials have zero composite, so a nonzero direct operation skipping a rank cannot be their composite. A private intermediate factorization needs a separate semantic readout. [Work 845][w845] places generators, relations and their successive identities at relative degrees. Suspension can change every absolute degree without changing these roles.

[Work 1162][w1162] and [Work 1185][w1185] describe $O(D;a,b,e,q,r\mid C)$ with support $D$, arity $a$, exposed boundary rank $b$, eliminated rank $e$, chain degree $q$, coherence degree $r$ and carrier type $C$. Here are some of the laws that justify the distinction.

| Operation | Changes that are justified | Consequence |
|---|---|---|
| Graft operations of arities $a,a'$ at one slot | Arity $a+a'-1$ in the typed operad | No Euclidean point has yet been chosen. |
| Eliminate within a fixed boundary tower | $b+e$ is fixed on that tower | Different orders can give the same response and different intermediate objects. |
| Glue along rank $g$ in the specified boundary calculus | $b'=b_1+b_2-2g$, $e'=e_1+e_2+g$ | The seam is shared. Treating the two sides as independent can double-count it. |
| Take a forest numerator of a response minor of order $k$ | Forest degree $\#I+k$ for interior $I$ | A coefficient jet in an edge parameter has another order again. |
| Pass from a toric cone to its orbit | Complementary dimensions and reversed closure order in [the toric example][w2128] | Even the direction of a rank comparison depends on the map. |

[Work 1924][w1924] permits specified jumps over ranks. [The later product comparison][pcopd] separates chain, cell, jet and trace ranks. An ATG site is determined by the joint maps allowed there. Two operations in different chain degrees may share a site, and two occurrences in the same degree can be far apart.

One concrete interface already has an optimality theorem. In [the two-point filling problem][pc328] write $x=\sum_j r_j u_j$ with $r_j$ independent over $\mathbb Q$ and $u_j$ rational. Fix a nonzero rational multivector $\beta$ annihilated by wedging each $u_j$. The minimum number of admissible rational-direction segments filling $[x]\beta-[0]\beta$ equals $\dim_{\mathbb Q}\operatorname{span}\{u_j\}$. A path must span the displacement even with extra vertices. Choosing a rational basis and contracting $\beta$ constructs a filling. This prices the number of segments. The ATG wire bound prices length times log dimension. A long rational segment and a short irrational displacement need not be ordered alike.

## 4. A calculation that connects the programs

### Reachability, alternatives and symmetry

[Work 898][w898] linearizes a set $P$ of factorizations through a middle witness and a set $D$ of direct lifts. Let $q:P\to D$ be pasting, $m_d=\#q^{-1}(d)$ and $r$ the number of nonempty fibres. Over a field the two-term complex $k[P]\xrightarrow{A} k[D]$ has

$$
A_{dx}=\mathbf1_{q(x)=d},\qquad
\dim H_0=\#D-r,\qquad
\dim H_1=\#P-r=\sum_{m_d>0}(m_d-1).
$$

Each reached row has its own set of unit columns. Picking one per row proves the rank and gives an unrestricted section on the image. With only these two terms, $H_1$ measures alternative paths. Adding allowed higher identifications changes that answer. The source checks 15,547 bounded configurations over three fields and proves the averaging condition for torsor fibres.

**Derived here.** Put the two indices of $A$ one unit apart, assume $r>0$, and also form the matrix $B=AA^{\mathsf T}$ in the given occurrence bases. These are two different tensors. By the [two-site Smith rule][smith],

$$
\begin{aligned}
H(A)&=P_{p,\lambda}(A)=\log r,\\
B&=\operatorname{diag}(m_d),\\
H(B)&=\log r,\qquad
P_{p,\lambda}(B)=\log\sum_{m_d>0}p^{-\lambda v_p(m_d)} .
\end{aligned}
$$

The first line follows from $r$ unit pivots. In the last line the zero rows drop out. The diagonal entries need not be globally ordered Smith factors. At a fixed prime the local valuation multiset gives the same answer. Transpose here uses a chosen pairing. Forming $B$ is a new construction with its own contraction, so there is no assertion that one can transform $A$ freely into $B$ at separated sites.

Require a section on each reached fibre invariant under permutations acting transitively on that fibre. Its coefficients there must all equal $1/m_d$. Consequently the following tests agree **for this family** at every positive scale.

* All reached fibres allow invariant sections integral at $p$.
* Every positive $m_d$ is a unit at $p$.
* $H(B)-P_{p,\lambda}(B)=0$.

The assertion concerns sections supported on the specified fibres. Smaller symmetry groups, nonuniform weights and competing orbits require their own calculation. A linear average can also fail to select any single legal route.

### Why the full scale matters

Set $L_p(\lambda)=H(B)-P_{p,\lambda}(B)$ and $a_d=v_p(m_d)\log p$ on the $r$ reached rows. Then

$$
L_p(\lambda)=-\log\left(r^{-1}\sum_d e^{-\lambda a_d}\right),\quad
L_p'(0^+)=r^{-1}\sum_d a_d,\quad
L_p''(\lambda)=-\operatorname{Var}_{\lambda}(a_d).
$$

The variance uses weights proportional to $e^{-\lambda a_d}$. Differentiation proves both identities. Concavity and the ordinary product formula give the elementary bound

$$
\sum_p L_p(\lambda)\le\frac{\lambda}{r}\sum_d\log m_d
\le\lambda\log\!\left(\frac{\|B\|_F}{\sqrt r}\right).
$$

This sharpens the general height estimate on this positive diagonal family. It uses no global construction of local functionals. With $r$ known, the full curve at one prime recovers the histogram of valuations by the polynomial in $p^{-\lambda}$. It also recovers the maximum valuation, hence the $p$-part of the least denominator making the symmetric section integral. It forgets the addresses and the matching across primes.

**A collision even with every scale.** The lists $(1,6)$ and $(2,3)$ have identical valuation histograms at every prime and the same Smith factors $(1,6)$. Their sums are 7 and 5. Thus the associated $A$ matrices both have rank two, yet their kernels have dimensions 5 and 3. The heights of the two $B$ matrices differ. This example compares the local price curves and geometric price alone. Adding the size of the source already resolves this particular ambiguity.

### When is a missing label already supplied?

The December paper uses a stronger concept than a zero increment on one input. A context [supplies a reading][supply] when that reading has zero cost in **every extension** of the context. For its additive probes in a common sector the [defect bound][defect] identifies the maximal extra increment with a particular test on the first probe's input. This quantifier closely matches [observer descent][t228] and the need to keep prerequisites when a computation is reused.

**A finite theorem derived here.** Let $X$ be a nonempty finite set, $q:X\to D$ a retained summary and $f:X\to E$ the desired observation. Place a full record of $x$ at $a$ and a record of $q(x)$ at $b$, at distance $\ell>0$. Allow arbitrary finite tensor factors $S_x$ in a common format, including zeros. Keep both records throughout the comparison. Define

$$
T=\sum_x [x]_a\otimes[q(x)]_b\otimes S_x,\qquad
T^+=\sum_x [x]_a\otimes[q(x)]_b\otimes[f(x)]_b\otimes S_x.
$$

Brackets denote basis vectors. Let $s=\max_{d\in q(X)}\#f(q^{-1}(d))$. For the geometric price and for each fixed local tensor functional with the wire rule,

$$
\max_{(S_x):\,T\ne0}\bigl(\Pi(T^+)-\Pi(T)\bigr)=\ell\log s.
$$

*Upper bound.* Enumerate the possible $f$-values separately inside each $q$-fibre using labels from 1 to $s$. Multiply by a wire of size $s$. At $a$ use the explicit $x$ record to retain just the matching label at that end of the wire. At $b$ use the other end and $q(x)$ to append $f(x)$. The two maps have entries zero or one, hence are integral at every prime. Erasure gives the reverse inequality $0\le\Pi(T^+)-\Pi(T)$.

*Attainment.* Choose a fibre attaining $s$ and one $x$ per distinct $f$-value there. Set $S_x=1$ on that set and zero elsewhere. The first tensor is a product of primitive vectors, of price zero. The second is a size-$s$ wire up to local integral embeddings and projections. This proves equality. For independent repetitions with unrestricted joint contexts of the same form the largest fibre image has size $s^k$, so even joint encoders face the same worst-case cost per copy.

It follows that the increment vanishes in this whole family **exactly when** $f$ is constant on every $q$-fibre, equivalently $f=g\circ q$ for a function on the reached summaries. This theorem uses ordinary basis records and explicit access to $x$ at the sending site. It does not assert the converse for the paper's general probes. A physical implementation also has to realize the enumeration and local maps.

**Two applications at unit distance.** For $S_x=1$ everywhere the rows of each matrix contain a single unit. The observed increment is $\log(\#(q,f)(X)/\#q(X))$. It is a log mean of fibre image sizes, while the maximum above is the log of the largest. Both quantities can be computed without optimizing a tensor decomposition.

| $X$ and question | Reached summaries | Reached pairs | Increment on all rows | Worst increment |
|---|---:|---:|---|---|
| The partitions below, retain shape and recover the partition | 4 | 32,032 | $\log 8008$ | $\log 15400$ |
| The [70 host trials](atg_comparison.md#what-can-the-external-terms-predict), retain the two external term multisets and recover failure class | 12 | 14 | $\log(7/6)$ | $\log 2$ |
| Same trials, also retain the initial missing-input count | 14 | 14 | 0 | 0 |

In the last row the zero statement holds for every allowed weighting or selection **within the archived set**. It says nothing about a new host. This separates a precise finite descent theorem from a prediction of success in the next search.

### An order-twelve laboratory

**Derived here.** Take a labelled twelve-element set. Retain the shape $(a,b)$ of a partition into $a$ indistinguishable blocks of size $b$. Forget the actual partition. Under the action of $S_{12}$ each shape is transitive with stabilizer of size $(b!)^a a!$. The multiplicity is $m_{a,b}=12!/((b!)^a a!)$. Compare it to the cyclic extension associated to the same numerical cut in [Theory 159][t159].

| $(a,b)$ | Partitions | $v_2$ | $v_3$ | Cyclic extension splits | Symmetric section integral at 2 |
|---|---:|---:|---:|---|---|
| $(2,6)$ | 462 | 1 | 1 | No | No |
| $(3,4)$ | 5,775 | 0 | 1 | Yes | Yes |
| $(4,3)$ | 15,400 | 3 | 0 | Yes | No |
| $(6,2)$ | 10,395 | 0 | 3 | No | Yes |

For all four shapes $A$ has rank four. At scale one both geometric masses are 4, while $\exp P_2(B)=21/8$ and $\exp P_3(B)=46/27$. These are exact rational sums. Changing to **ordered** blocks multiplies each count by $a!$. The cyclic extension is unchanged. The two middle rows alone refute identification of a split group extension with the availability of an integral invariant average. This example fixes its own partition convention. It makes no claim that every address in [Theory 159][t159] carries this symmetry.

The [reproduction section](#15-reproducing-the-finite-controls) checks the table by counting partitions directly. For later applications record the endpoint set, its unreachable part, the action on each fibre and whether one needs an actual selection, a linear section or an invariant section. In particular a supplier in the matrix search must exist in the host. A convex combination of unavailable suppliers does not qualify.

## 5. Factorization, carries and primality

### Four ways to factor

| Input | Meaning of factorization | Residual when information is erased |
|---|---|---|
| A polynomial with repeated variables | Distribute, collect, impose COPY or split into polynomial factors | The occurrence defect in [Section 3](#3-what-the-polyhedral-program-keeps) and changes in the Newton support |
| A morphism | Paste through a specified intermediate witness | Missing endpoints and kernels in [Section 4](#4-a-calculation-that-connects-the-programs) |
| An integer or port count | Decompose a finite set into nested blocks, factor words or subgroup layers | Permutations, isotropy, carries and extension classes |
| A tensor | Restrict a diagonal, contract a network or change the rank-one presentation | New resource counts, local integrality and cancellation patterns |

The use of *matrix factorization* in singularity theory is another construction. A pair of maps whose two composites equal a potential times the identity may yield a two-periodic complex on the zero fibre. The [curved and categorical line][t28] needs its differential and potential. An ordinary low-rank decomposition has neither by default.

### Arity, divisibility and extension

[Theory 159][t159] starts before cardinality. Disjoint union of corollas adds ports. Uniform substitution multiplies them. An addressed flag of blocks forgets to an ordered word of nonunit factors. Adjacent mergers forget cuts. A chain of proper prefix products lies in the poset of divisors strictly between $1$ and $n$. Adjoining the one-block word makes the merge category contractible, so taking the proper part matters.

For $n>1$ the reduced Euler characteristic of the open divisor complex is $\mu(n)$. Squarefree support yields a sphere of dimension $\omega(n)-2$, where $\omega(n)$ here counts distinct primes. For a prime use the empty complex in degree $-1$. If $p^2\mid n$, the closure $d\mapsto\operatorname{lcm}(d,p)$ stays proper and contracts the complex. [Theory 160][t160] gives a second description through odd generators. A repeated prime kills the exterior product. In the squarefree case the top determinant line remembers the sign of a prime permutation. The unweighted complexes for 12 and 18 agree. Marked local lengths distinguish them.

A binary cut $n=ab$ also gives
$$
0\longrightarrow C_b\xrightarrow{x\mapsto ax}C_{ab}\longrightarrow C_a\longrightarrow0 .
$$
Its class is a generator of $\operatorname{Ext}^1(C_a,C_b)\cong C_{\gcd(a,b)}$ up to convention. It splits precisely when the factors are coprime. All proper binary cuts split precisely in the squarefree case. This matches the topological dichotomy by two independent arguments. A tensor label $D_S(ab)$ always splits as $D_S(a)\otimes D_S(b)$ by a set bijection. It cannot see that extension unless one records additional structure.

The one-object multiplicative monoid in [Theory 160][t160] gives $\Delta[n]=\sum_{ab=n}[a]\otimes[b]$. Ordered triples prove coassociativity and dualization gives Dirichlet convolution. Ordinary multiplication of basis vectors fails to respect this coproduct. The coefficient at $[2]\otimes[2]$ in $\Delta[4]$ is one, and in $\Delta[2]^2$ it is two. On exponent coordinates the divided-power convention introduces binomial coefficients. This is a reason for Pascal data to occur in a factorization problem. The identity is a convolution law. It implies no conclusion about zeros of a Dirichlet series.

### What changes when the multiplication table is kept

For a finite abelian group $G$ put $T_G=\sum_{g,h}e_g\otimes e_h\otimes e_{g+h}$. Over a characteristic-zero splitting field the Fourier basis diagonalizes multiplication. All ordinary one-versus-two integral flattenings have unit nonzero Smith factors. At a prime dividing the order, Fourier inversion can require a forbidden division. The group operation now matters.

The [order-12 comparison and proof](atg_comparison.md#an-exponential-cost-in-one-direction) considers $U=T_{C_{12}}$ and $V=T_{C_2\times C_6}$. In characteristic two their spans of squares have dimensions 6 and 3. Equal-format restriction would require three bijections because the flattenings have full rank. For unital commutative algebras an isotopy $C(xy)=F(x)G(y)$ normalizes to an algebra isomorphism by dividing $C$ by $C(1)$. Thus exact conversion at a place above two fails in both directions.

The stronger obstruction is directional. With three separated sites, if integral maps there send $V^{\otimes k}\otimes D_S(m)$ to $U^{\otimes k}$ then

$$
\log m\ge k\left[\mathcal H((4,3,2,1)/10)-2h(1/3)\right]
=\frac{k}{30}\log\frac{10^{30}2^{10}}{3^{69}} .
$$

Here $\mathcal H$ and $h$ are Shannon and binary entropies in nats. Reduction gives truncated polynomial multiplication of length four versus two length-two products, each with a common order-three label. The [tight-support theorem][tight] bounds asymptotic subrank from the digit distributions. This gives a concrete test for lifting residue-field information. The inequality alone cannot put a separating functional in the simultaneous law of December.

### From Pascal rows to a measured tensor

The [Pascal simplex study](composition/pascal.md) generalizes this calculation
to any number of letters, traces the assignment formula back to Theory 134
and computes which ordered gadget coefficients disappear on the diagonal.

[Theory 191][t191] assigns $\rho_p(n,k)=v_p(\binom nk)\log p$ from carries. At an interior Pascal addition $u+v$, the nonnegative excess $v_p(u+v)-\min(v_p(u),v_p(v))$ is an addressed cancellation statistic. [Theory 192][t192] keeps all finite places in one divisor vector and uses the scalar product formula. These data include which parent contributed where.

Start from $n$ copies of the shared binary label. Independently at each site map each basis word to the basis vector for its Hamming weight. By the scalar and full block rules,

$$
\begin{aligned}
B_{n,S}&=\sum_{k=0}^n\binom nk\bigotimes_{s\in S}e_k,\\
H(B_{n,S})&=w\log(n+1),\\
P_{p,\lambda}(B_{n,S})&=w\log\sum_{k=0}^n\exp(-\lambda\rho_p(n,k)/w).
\end{aligned}
$$

This is exactly the multiplicity problem of Section 4 with the Boolean cube as domain. For $n=6$ the valuations at 2 are $(0,1,0,2,0,1,0)$. At unit scale and width the local mass is $21/4$ and loss $\log(4/3)$. A permutation preserves that curve. It need not preserve the Pascal edges. The continuation has more addressed information in this example. ATG has a law across arbitrary algebraic-integer tensors, well beyond weighted diagonals.

### Prime decisions, evidence and cost

* [The binomial test][pc189] asks whether $(1+x)^N-1-x^N$ vanishes modulo $N$ for $N\ge2$. The full interior row answers the question. [Theory 191][t191] records the address of the first failure for a composite. As an integer column, the row has a single nonzero Smith factor $d=\gcd_{0<k<N}\binom Nk$. The two-site price curves determine $d$ and hence whether $N\mid d$. They discard the position of an individual failure.
* [Theory 235][t235] separates exponent, carry, logarithm sheet and modular phase. Powers of a base have a transient on the prime-power components supported on the base, then a cyclic part on the coprime component. Treating every component as a permutation loses the transient. Folding the primality polynomial modulo $x^2-1$ gives the composite false positives 341, 561 and 645 up to 1,000. The full row has exponential length in the bit size of $N$. An identity test at this representation size is no speed claim relative to [polynomial-time primality testing][aks].
* The [Lucas data][pclucas] give 167 successful odd-prime roots, 168 shared nodes including 2 and 1,372 visits in separately expanded proof trees. [Work 38381][w38381] checks a specific producer and verifier pair. The [recursive helper][pc193] assumes correct association between a map key and the integer inside a packet. In the companion's isolated negative test, a valid packet for 3 under key 9 passed that helper. The stored data were correctly keyed. Any reuse across certificate sets must bind the cache to its inputs. This is also the distinction between a syntactically shared subproof and an admissible one.
* An observer returning one of a few summaries need not construct the full row. Conversely a fast query against a previously built summary can conceal its build cost. [Theory 192][t192] makes that distinction for adaptive observations. The tape and Fourier papers specify what is paid during the entire computation.

## 6. Work2 and proof geometry

The [Pascal and Work2 follow-up](composition/pascal_routes.md) constructs
a marked map from the prism graph to gadget cycles. It checks which
angle and cochain data survive the map and computes the induced inner
product for independent Gamma inputs.

### Which loop is being discussed

There are several distinct sources of loops. [Work 2][w2] in the continuation is an early rewrite log. [Work 145][w145] uses the [frozen predecessor][oldpc] as a separate source of Work2 evidence. Its selected records come from Works 41, 46 and [50][old50] on that predecessor. The adapter can compare schemas, counts and digests for rows that were never serialized. It cannot enumerate the original in-memory witnesses. The later route graph, group comparison and cochain corrections have their own spaces. Even matching ranks do not canonically identify the generators.

| Carrier | What the source establishes | Extra datum needed to transfer it |
|---|---|---|
| [The frozen histories][w145] | On one skeleton 267 joins reduce first homology rank from 315 to 48. A different family of 315 guarded inverse bigons is reported to kill the fundamental group by presentation reduction. There are common extensions for 436 bounded endpoint gaps. | Which joins are legal, which paths are reversible, and whether choices agree on overlaps |
| [A finite shell][w123] | Two parallel pastings use all nine faces once and realize a primitive boundary kernel by one three-cell. | The ordered globular boundary. A cycle in an incidence matrix need not be such a pasting. |
| [Native prism routes][pcroute] | A connected graph on 41 routes with 54 edges gives $F_{14}$. Fourteen four-face circuits form an integral homology basis. The specified disk attachments admit collapse to a tree. | The actual collapse and the admissibility of each disk. A homology basis alone would be insufficient. |
| [The chosen group map][pc358] | Four selected chords survive as meridians, ten are killed and six commutators imposed to reach $\mathbb Z^4$. | A choice of chords, basepoint and transport. Another choice need not implement the same comparison. |
| [The lifted comparison][pc359] | For $R=\mathbb Z[\mathbb Z^4]$ the abelianized kernel is $R^{10}\oplus\operatorname{im}(d_2:R^6\to R^4)$ of fraction-field rank 13. A nonzero higher sphere can vanish on forgetting deck labels. | The $R$-module and attaching words. An ordinary integer cycle count forgets the action. |

### Why a scalar score misses a loop

For a based presentation with generators $x_j$ and attaching words $r_i$, [Theory 55][t55] keeps the individual matrices $\rho(r_i)-I$. Fox differentiation gives

$$
\rho(r_i)-I=\sum_j\rho\!\left(\frac{\partial r_i}{\partial x_j}\right)(\rho(x_j)-I).
$$

For two words the derivative satisfies $D(rs)=D(r)+rD(s)$. The transport by $r$ matters. Applying the augmentation erases it. A commutator can have zero exponent vector but a nonzero Laurent Fox derivative. In the cited finite tests twisted homology jumps on 156 of 455 characters. The cellwise zero condition is the intersection of the relations. A single aggregate or maximal minor can lose the distinguishing obstruction. **Fox differentiation here and Fox H-functions in Section 9 are unrelated operations.**

If an edge is charged by $f(\mathrm{end})-f(\mathrm{start})$, its total around a closed path is zero. This applies to every ATG state price evaluated with a fixed sample. A path maximum can distinguish schedules. Nontrivial holonomy requires an ordered transport, such as a product of transition matrices, and a check of the law on every filled face. Switching the local sample mid-path would destroy the comparison.

### Correction on the original cochains

A different question asks for the least supremum norm in a cochain class allowing exact coboundaries and integral shifts. [Theories 359][pc359] through [361][pc361] retain 324 entries, 486 primitive coordinates and 85 period constraints. For $f=(e_0-e_{111})/10$, the periods on two eight-face cycles are $\pm1/10$ modulo integers. Every corrected representative has norm at least $1/80$. The [explicit sparse witness](atg_comparison.md#work2-and-the-geometry-of-a-history) attains it and preserves all 85 periods. This improves the earlier feasible certificate $17/720$ on that particular input. The operation being optimized is a correction within a class, with its own coefficient lattice.

A later parametric problem has several different endpoints. [Theory 431][t431] gives a competitor at 0.60, [Theory 432][t432] locates the first transition near 0.5920422814 with 576 sector certificates, and [Theory 433][t433] follows the secondary branch to a multiplier change near 0.6114615987. [Work 43208][w43208] reports the next branch globally optimal through $3/4$ across 192 sectors. Its optimality conditions **within its own sector** extend to about 0.803204. The longer interval is insufficient for a global conclusion. These bounds belong to that family's parameter, distinct from $\lambda$ in ATG.

### A link to higher composition and cycles

[Theory 159][t159] compares the reversed $q=7$ Work2 response with a Koszul model for $\operatorname{Gr}(2,5)$. Surjectivity onto degree five forces a chain map into a zero-differential target to vanish there. Compatibility with a Lefschetz map represented by $[5]$ then forces another vanishing over a torsion-free target. The integral cokernel $\mathbb Z/5$ disappears rationally. The fifth-order information sought in that comparison cannot be provided by a second-order EML computation. This is a concrete meeting of homotopy, factorization, jets and cycle geometry.

The planar line gives a second warning. [Theory 191][t191] has 132 triangulations and 330 flips in the octagon model. [Theory 192][t192] adds orientation. [Theory 208][t208] distinguishes an all-size source theorem about rotation addresses from the actual comparison checked through size eight. The [rank-six construction][t214] supplies 36 native relative six-cells on the stated Temperley–Lieb carrier, killing the preceding rank-36 fifth homology. Only 12 survive the stricter construction after quotienting. The order of constructing a filler and passing to a quotient matters. The word *native* here means constructed by the declared operations of that model.

For `strassen` the 45,739 pairs among 3,342 presentations in 236 fibres give an undirected comparison graph of cycle rank 42,633 before any faces. The retained forest has cycle rank zero. Neither calculation gives the topology of executable histories. The [Plan 29 analysis](atg_comparison.md#what-can-the-external-terms-predict) finds identical external multisets with different effects on hosts. Vertices of a new path complex must therefore include the relevant host data.

## 7. RDIC, metrics and spectra

### What is real-valued

The real-dimensional incidence work (RDIC) asks what can carry noninteger rank while retaining a valid boundary theory. The early [bridge][t177] and [attachments][t178] lead to the distinctions in [Theory 182][t182] and [the filtered synthesis][rdic186]. The incidence degree still tells us which boundary map to apply. A birth parameter tells us when an object enters. A projection trace can be fractional. A spectral exponent depends on an operator and a limiting regime. A categorical dimension needs a trace convention. A Euclidean site has a position. None of these definitions forces two of the numbers to agree.

[Theory 182][t182] gives projection ranks $1/2,3/2,1$ with a boundary going from trace rank $1/2$ to $3/2$. Ordering by trace alone breaks the desired filtration. A second example is particularly close to ATG.

**Derived comparison on the original three-vertex path.** Give the edges of $v_0-v_1-v_2$ birth times 3 and 4. In $X$ the vertex births are $(0,1,2)$, in $Y$ they are $(0,2,1)$. At every threshold the two unlabelled graphs are isomorphic, so the scalar Laplacian spectra agree. The finite bars in degree zero are $[1,3),[2,4)$ for $X$ and $[1,4),[2,3)$ for $Y$. Both also have $[0,\infty)$.

Retain the **map** from time 1 to time 3. In $X$ both old classes go to the component of $v_0$. In $Y$ they reach different components. In component bases these integral maps are

$$
A_X=\begin{pmatrix}1&1\\0&0\end{pmatrix},
\qquad A_Y=\begin{pmatrix}1&0\\0&1\end{pmatrix}.
$$

At two sites one unit apart, the respective prices are 0 and $\log 2$ for the geometric functional and every finite place. All nonzero Smith factors are units. **The newly visible information came from recording continuation.** The same idea applies to the circle with holonomy $+1$ or $-1$ in [Theory 182][t182]. In the second case the boundary is multiplication by $\pm2$, giving $H_0=\mathbb Z/2$ and $H_1=0$. The one-entry nonzero boundary has loss $\lambda\log2$ at 2. In the first case the boundary is zero, so compare ranks before attempting a finite loss.

### Elimination, electrical response and information

In [Theory 72][t72] partition the vertices into ordered boundary $B$ and interior $I$. If $L_{II}$ is invertible, eliminate the interior by

$$
\Lambda=L_{BB}-L_{BI}L_{II}^{-1}L_{IB}.
$$

For [Theory 73][t73] let $g_e$ be the vector giving the voltage drop on edge $e$ from boundary data via harmonic extension. Varying conductance gives $\partial_e\Lambda=g_e g_e^{\mathsf T}$. With interior incidence columns $a_{e,I}$, put $S_{ef}=a_{e,I}^{\mathsf T}L_{II}^{-1}a_{f,I}$. The mixed derivative is $-S_{ef}(g_f g_e^{\mathsf T}+g_e g_f^{\mathsf T})$. Thus two networks agreeing at one set of conductances can respond differently to a marked perturbation. [Theory 74][t74] treats a positive grove partition function. Its log gradient is a mean and its Hessian a covariance. [Theory 75][t75] retains boundary partitions, ordered pairings and histories to compose nested eliminations. Singular problems in [Theory 76][t76] require a relation or a specified inverse on a valid subspace.

**Derived example.** Two unit conductances in series have the same two-terminal response as one conductance $1/2$. For the series network $c_{\rm eff}=c_1c_2/(c_1+c_2)$, the mixed derivative is $2c_1c_2/(c_1+c_2)^3$, equal to $1/4$ at $(1,1)$. The one-edge model has no two independent input parameters until we supply a map. Eliminating the centre also divides by 2. Over $\mathbb Q_2$ the harmonic extension of $(1,0)$ takes value $1/2$ there. Consequently this specific elimination fails integrality on the standard lattice. Multiplying the equation by two changes the arithmetic data. This is a practical test for every proposed site-local Schur reduction.

Section 4's variance formula is an exact one-parameter instance of log-sum-exp differentiation. A common formula for sensitivities does not make an electrical boundary response a spectral point. To use ATG one still needs the placed array, its tensor product law and its allowed changes of coordinates.

### Matrix, tracial and analytic spectra

* **Where to assemble arrows.** For a scalar quiver [Theory 89][t89] compares $\sum_e[R_e^*,R_e]$ with $[T^*,T]$ for $T=\sum_e R_e$. The second includes cross terms from common sources and targets. A live two-arm fork can have off-diagonal terms absent from the source sum. Store the edge label until the intended quadratic operation is chosen. This is the operator analogue of asking whether to collect terms before measuring them.
* **A multiplication with an associator.** [The octonion construction][pc315] retains the signed XOR multiplication table. Its relative reassociation sign is the coboundary of the sign table, satisfying a pentagon without implying ordinary associativity. For $E=(pM)^8$ over the stated commutative algebra, $\tau(p)=t$, the balanced square has trace dimension $64t$ and multiplication satisfies $\mu\mu^*=8I_E$. The kernel has trace dimension $56t$. An independent external square would carry two projection factors. The distinction invalidates a proposed multiplicativity test using the balanced square. Pointwise multiplication on bounded sections also need not extend from $L^2\times L^2$ to $L^2$.
* **A second product failure.** [Theory 157][t157] has a swap module with translation coinvariant dimension 1 whose ordinary tensor square has coinvariant dimension 2. Passing to coinvariants before tensoring changes the question. A multiplicative spectral point would have to pass that test.
* **Metric and domain.** [The singular example][rdic322] separates complex multiplicity $\operatorname{rank}(p)n$, normalized trace $\operatorname{rank}(p)/n$ and an infinite spatial spectrum. [The later cluster analysis][rdic325] follows isolated clusters with specified domains. The [smooth crossed-product case][rdic362] uses a nonconstant metric on $\mathbb T^3\times C_3$, the deck action of $C_3^4$ and a generator $\Psi(L_{\rm geo}+qL_{\rm deck})$. Identifying finite matrices at one truncation gives no convergence of unbounded operators.
* **Entropy and time.** [Theory 419][t419] distinguishes a fixed-algebra conditional entropy from an invariant marginal contribution and corrects a factor of two in one rate convention. [Theory 432][t432] gives a faithful bounded density in the generator domain with finite entropy and infinite entropy production. [Theory 433][t433] supplies a criterion in a stated coherence family. Thus a derivative of entropy can require extra logarithmic integrability. This is separate from the finite probability law on tensor functionals in ATG.

There is a useful diagnostic here. In the ATG **asymptotic spectrum** an element is a monotone semiring homomorphism. An eigenvalue spectrum, a persistent barcode, a trace distribution and a pressure function each describe a different operation. A matching eigenvalue plot provides a candidate comparison. The map between the objects must do the rest.

## 8. Expression languages and execution

### EML in both directions

The Exp–Minus–Log operator from [Odrzywołek's source][emlsource] is $E(a,b)=e^a-\log b$. The continuation asks for construction with this primitive, recovery of expressions or parameters from observations, and execution with sharing and branch information. They are separate inverse problems.

[Work 127][w127] provides a useful derivation. Set $X(x)=E(x,1)$, $L(x)=E(1,X(E(1,x)))$ for $x>0$, and $S(a,b)=E(L(a),X(b))=a-b$ for $a>0$. Then $G(x)=S(X(x),x)=e^x-x\ge1$. With $A$ denoting its safe addition construction and $P(u,v)=X(A(L(u),L(v)))$ for positive inputs, write $x=X(x)-G(x)$ and similarly for $y$. Group the two positive products together and the two negative products together. The final subtraction has a positive first argument everywhere on the real plane. This changes the expanded tree from 1,097 gates to 361 with 79 distinct gate subterms. Having a proof on the intended domain is the essential part of this refactor.

| Recoverable object | What the source retains | What still cannot be inferred |
|---|---|---|
| A common subexpression | [Theory 128][t128] adds copying, deletion and symmetry to the term syntax. Structural sharing gives a canonical DAG for that convention. | Which physical cache was used or the order in which the consumer ran |
| Local analytic response | The same theory checks values, gradients and full Hessians on 471 admissible terms with explicit sheets and domains. | Equality on the whole domain from a finite jet |
| A restricted parameter | [Theory 218][t218] and the [parameter evaluator][pc218] recover six power exponents and four Gamma packets in the designated families. | Uniqueness against unrestricted analytic expressions or unprovided pole data |
| An internal logarithm sheet | [Theory 157][t157] keeps branch assignments at occurrences. | Some inner choices are invisible even to the complete local output function. |
| A machine history | [The recorder work][recorder] and [Work 41999][w41999] keep finite-alphabet data, branch and length registers. | A total inverse for arbitrary programs or a physical runtime from a symbolic step count |

For the sheet obstruction let $u=E(x,1)$, $v=E(u,u)$ and $z=E(v,u)$. Changing the logarithm in $v$ shifts it by an integral multiple of $2\pi i$. The outer exponential removes that shift. No output jet can identify it. By contrast, if $f(x)=x^\alpha$ on a positive chart then $xf'(x)/f(x)$ identifies $\alpha$ in this family. The family promise and the missing history are different kinds of information.

**Measured execution.** In [Theory 306][t306] the [three-output EML implementation][pccode] shares 938 gates. Counting a leaf as zero and each gate as one plus both expanded input counts gives 172,830, 383,673 and 44,940 occurrences, totaling 601,443. [Theory 357][recorder] uses a different 230-gate primitive DAG and checks all 230 logarithm guards in its fixture. [Theory 434][t434] reports three actual unary Gamma arithmetic steps and retains the host and timing obligations. These counts do not give a separation in the polynomial models of November. A comparison would need a family, cost per transcendental gate at a prescribed accuracy, branch witnesses, a storage model and an account of large intermediate values.

An ATG record is directly applicable to a **finite** set of admissible traces after specifying the coefficients and where each trace label is visible. The computational work is to choose a model in which adding the label is legitimate. A continuous branch parameter, a private stack and an unrestricted integer exponent do not become finite for free.

### ETP and cochain operations

The Equational Theories Project (ETP) enters at the level of laws of one binary operation. [The frozen source import][etp290] records 4,694 laws. Its two status matrices distinguish arbitrary from finite magmas, with 820 implications true only in the finite class and two then-unknown finite entries. These are counts at that import. For example, `63 → 1692` has a finite proof and a general countermodel there. A finite-dimensional rational vector space is an infinite set.

[The cochain realization][etp291] gives an actual rational vector space of dimension 11 from two triangles sharing an edge. On inhomogeneous cochains the ordered Alexander–Whitney product sums the products of the front and back faces at each cut. The carrier, operation and model class are now explicit. [The next comparison][etp292] gives an identity-linear $A_\infty$ comparison with the Whitney transfer through arity three for the stated complexes. A homotopy comparison does not imply equality of the two binary operations. [Theory 431][t431] reports a later all-arity rational comparison for the original marked cochains. [Theory 433][t433] gives a sparse integral Gysin comparison. One must identify source, coefficients, maps and normalizations before using a later theorem on an earlier fixture.

A useful test for an asserted EML law is to choose a domain closed under the operation, fix a single-valued branch and verify every occurrence. Failing that, the object is a partial or multivalued operation. [Theory 91][t91] keeps witnesses to a quotient operation. In particular two marginally possible outputs need not arise from consistent representatives for one repeated input. An ATG record of a representative can preserve that dependency in a finite model.

### Matrix multiplication as one client

[Theory 147][t147] explicitly reconstructs the eight-term and seven-term decompositions of the side-two product. Its [scalar comparison][pcost] gives $8M+4A$ versus $7M+18A$. A gain in this convention requires $M>14A$. A product-count saving, an occurrence-count saving, reuse on a machine and an asymptotic exponent have four different denominators.

The original [output fans](theory.md) assign each required triple once. In a general rank-one decomposition $\sum_g u_g\otimes v_g\otimes w_g$ the **signed sum** at each wanted cell must be one and at every other cell zero. With no off-target visits a Cartesian support can cover at most one goal, since two labels determine the third. The [binary census](atg_comparison.md#what-visiting-each-cell-once-means) splits 36 presentations into classes of 4, 24 and 8 by visits. The last eight visit one goal three times. The [joint gadget and cell record](atg_comparison.md#the-difference-survives-separating-the-sites) separates two integral presentations even with exactly the same 29 touched cells, including when the three original legs occupy distinct nearby sites. Removing the record recovers the same multiplication tensor.

This client connects all three languages. An ETP law can justify a reassociation only on an appropriate carrier. An EML compiler can change the expression while tracking domain constraints. A bilinear decomposition requires rank-one factors and a coefficientwise identity. None of those witnesses alone is a schedule in a constrained host.

## 9. Fox H-functions, clocks and inverse data

### The analytic object

A Mellin–Barnes representation integrates a meromorphic product of Gamma factors against $z^{-s}$ on a specified contour. The slopes, signs, multiplicities, cancellation order, contour, branch of $\log z$, convergence sector and normalization are part of the input. [Theory 213][t213] treats a Fox H-function as a global operation. EML can generate local elementary ingredients. A contour integral and its convergence proof are additional operations.

An order-$r$ pole needs the regular jet through order $r-1$. For example, the residue of $\Gamma(s)^2z^{-s}$ at zero is $-2\gamma-\log z$. Sharing the evaluation of the two Gamma factors preserves the square. Discarding an occurrence changes the pole. [Theory 214][t214] checks this calculus through order six and gives a continuous spectral example with Mellin moment

$$
4^{-s}\frac{\Gamma(1/2-s)}{\sqrt\pi\,\Gamma(1-s)},\qquad \Re s<1/2 .
$$

There is no atom at zero in this example. The edge still imposes a convergence wall. [Theory 215][t215] adds rational-slope collisions, [Theory 285][gamma285] keeps occurrence data in a divisor normalization, and [Theory 286][gamma286] restores local coefficients by jets. Equal divisors alone leave an invertible factor undetermined. This is the analytic analogue of remembering a support while losing the coefficient.

### A bound against an entire representation class

The [original determinant calculation][pc353] starts from a noncommuting matrix model with $\det A_t=2x^2(x^2+3t/4)$. Subtracting the zero-parameter logarithmic trace gives

$$
\Psi(t)=\frac12\int_0^\infty e^{-x}\log(1+3t/(4x^2))\,dx,\qquad
L_u(t)=\mathbb E e^{-tZ_u}=e^{-u\Psi(t)} .
$$

The pushforward by $x\mapsto 4x^2/3$ gives a positive measure for a log integral. Its derivative is a Stieltjes transform. This yields a Bernstein exponent and the probability construction in the source. The operator $\Psi(L_{\rm geo}+qL_{\rm deck})$ in [the RDIC model][rdic362] uses that function on a different carrier. To identify the two operators one would need the spectral measures, domains and intertwiner.

The [finite Fox H obstruction][pc365] is one of the cleanest places to study how a finite ansatz fails. For $c=\sqrt{3t/4}$ the [exponential-integral expansion][gamma] supplies a term $(1-\cos c)\log c$ in $\Psi$. Its first logarithmic coefficient is $3t\log t/16$. Each log costs at least one full power of $t$. Consequently

$$
[t^n(\log t)^n]\,L_u(t)=\frac{(-3u/16)^n}{n!}.
$$

In $0<\Re w<1/2$ use $w/\Gamma(1-w)$ times the integral of $(1-L_u(t))t^{-w-1}$. Subtracting the small-$t$ expansion gives the meromorphic continuation. At each integer $n\ge1$ the integral has pole order $n+1$ and the reciprocal Gamma factor removes one. For $u>0$ the precise statement is

$$
\lim_{w\to n}(w-n)^n\mathbb E Z_u^w=n!(3u/16)^n .
$$

The continuation is intended on the left. The literal moment strip is $-u/2<\Re w<1/2$. A fixed finite Gamma quotient has bounded pole order. So does a finite sum under the stated common-strip, scaling and power-prefactor conditions. These cannot realize the given law. The proof also treats its specified selection. It leaves continuous mixtures, infinite expansions and larger function classes available.

This is a genuine comparison with the logic of a lower bound. First prove a quantity bounded for **all** candidates of a given form, then show that the target violates it. A tensor application needs a quantity obeying the allowed tensor operations. Pole order has no such general law here. Products can add orders, sums can cancel leading terms and parameter specialization can merge poles.

### Inversion after the obstruction

A negative representation result can coexist with a positive inverse problem. [Theory 218][t218] fits a fixed Gamma family from supplied pole sequences. [Theory 419][t419] explicitly rejects an earlier raw-noise condition and retains the corrected preconditioned observation event. [Theory 431][t431] reports finite-prefix Gamma/Beta sampling and signed inversion in a specified range. [Theory 432][t432] has certified local complex inverse domains and a location Fisher threshold $\alpha+a>2$ for the selected family. The hypotheses differ at every arrow from a probability law to moments, measured samples, a parameter estimate and an actual machine that produces samples.

An ATG frequency window concerns records of ring inputs after rescaling. A Mellin strip concerns integrability, and a heat window concerns a spectral measure. A plausible comparison would first discretize the same measured object on both sides, certify the truncation and conditioning error, and prove that its arithmetic normalization meets the two-error inequality. Geometric resemblance between the intervals supplies none of those steps.

## 10. Periods, heights and the limits of transfer

The December papers contain several different mechanisms. This section follows which result feeds which other result. All large conclusions in the tables are **claims of the pinned manuscripts**. The project examples are finite or model-specific comparisons.

### Filtrations, monodromy and transcendence

[Adelic comparison][ad] uses changes of basis for weight-zero polarized integral variations on punctured lines. Subject to the height, admissibility and embedding hypotheses, at each scale one pair of embeddings serves a prescribed bounded list of tests. Their normalized squared displacements agree in the indicated ultrafilter limit. This common-pair statement has substantially more content than minimizing each discrepancy separately. It supplies neither a finite bound on a chosen basis entry nor equality of the variations.

[The periods paper][oper] uses the comparison for several filtrations and develops tests for orders of vanishing. Its settings include smooth quasi-projective objects over number fields and the specified relative systems. A polynomial relation over the algebraic numbers on the period matrix propagates along the orbit of the connected 2-adic algebraic monodromy group in Betti coordinates. The dimension of this group then gives a transcendence lower bound. To use it on a marked period table one must construct the relevant algebraic family and identify the integral local system, comparison bases, group action and tests. An exact evaluation of one period does not supply these inputs.

| Reported application | Mechanism in the source | Nearest project question and missing step |
|---|---|---|
| [Complex Schanuel][osc] | Realize arguments as integrals of $du/u$, adjoining the loop period $2\pi i$. Scaling and translation of paths feed period tests. The reported transcendence bound is at least the rational rank of the arguments. | The EML sheet calculation also changes a path by a loop. It concerns a fixed expression. The period proof must control relations in families. The real exponential field consequence gives no shortest EML term. |
| [The $p$-adic Schanuel conjecture][opsc] | On the open convergence disk one lacks the complex loop ambiguity. The paper uses choices of roots and Galois conjugates to create translation coordinates. | A stored root tree has addresses. To transfer it one needs enough conjugations, comparison of embeddings and height bounds. |
| [Leopoldt and Gross–Kuz'min][oll] | The independence statement concerns rationally independent normalized $p$-adic logarithms of algebraic numbers, with consequences for regulator ranks. | The Iwasawa and finite-level calculations record module structure and extension data. A finite tower does not establish independence of the logarithms. |
| [Odd zeta values][ozeta] | The paper passes from motivic word relations to numerical periods. It reports algebraic independence of $\pi,\zeta(3),\zeta(5),\ldots$ and the stated Hoffman basis result. | A free word basis, shuffle rule or formal period relation in the continuation requires an injectivity statement after numerical evaluation. |
| [Mumford–Tate][omt] | The paper uses a period orbit estimate on matrix units and interpolation at Hecke points to compare the connected $\ell$-adic and Mumford–Tate groups for abelian varieties. It also treats 1-motives. | A finite graph projector or deck representation is an input to a comparison. It does not identify a connected arithmetic monodromy group. |

**A precise shared obstruction.** In [Theory 20][t20] the inverse germs of $t^3-3t$ have $S_3$ monodromy. The two displayed quartics of dihedral type have group $D_4$, and $t^4+t^3$ gives $S_4$. An ordered list of linear factors transports under this permutation. The product is invariant. A local radical/EML chart for the chosen examples needs an extra path class to recover that order. This shows why an invariant function on an orbit can forget a moving object. The group in the period theorem is a connected algebraic group acting on a comparison matrix. A permutation of inverse germs is a different representation.

**Derived here.** For a finite branch value $b$ of the complex polynomial in that theory, put $\beta_b=\sum_{c\mapsto b}(e_c-1)$, with $e_c$ the local degree. The local permutation matrix $P_b$ has one cycle per preimage of length $e_c$. On a cycle of length $e$, the image of $P_b-I$ is the lattice of coordinate vectors with sum zero, generated by adjacent differences. All $e-1$ nonzero Smith factors are units. Thus a nonzero two-site record $P_b-I$ at distance one has geometric and local values $\log\beta_b$ at every finite place. Cycle types $(3,1)$ and $(2,2)$ both give $\log 2$ even though their orders differ. Recording the ranks of $P_b^j-I$ for successive $j$ already separates them at $j=2$. This gives a specific refinement to try on a monodromy computation before constructing a new price.

### Three Diophantine branches and the zeta paper

| Paper | What is controlled | Why a local example falls short |
|---|---|---|
| [Vojta and strong Bombieri–Lang][ovl] | Truncated counting, bounded degree, discriminant, height, an exceptional set and an additive constant. A separate geometric exceptional-locus assertion is made for log general type. | A valuation vector gives multiplicities for one divisor. Truncation counts a place once. The exceptional set and control over varying points must be proved. |
| [The abc conjecture][oabc] | For coprime $a+b=c$ the explicit bound uses the line with three marked points and the truncated inequality. The manuscript also gives a separate height-range argument. | Factor words and Möbius data can calculate radicals on known inputs. They supply no uniform bound on height relative to that radical. |
| [Effective Zilber–Pink][oec] | A recursive degree bound for optimal subvarieties in a fixed embedded mixed Shimura variety. Listing them is stated with further level and algebraicity conditions. | A compiler spanning a selected target space neither bounds the degrees of all candidate subvarieties nor computes their special closures. |
| [Dedekind zeta functions][oz] | The manuscript claims the critical-line statement for all number fields. Its proof uses an arithmetic analogue of multiplicity counting and places tensor legs to balance vanishing at a prime against retained information elsewhere. | A heat zeta function or a finite Fourier census is a different object. Euler factors, estimates uniform over the range of primes, and an analytic argument about zeros are all essential. |

The [December 14 authors' comparison][simprior] makes an important distinction. A supremum over local choices can bound an individual object. A calculation subtracting two prices or comparing many inputs needs common samples. This is also the difference between exhibiting a lift for each test in isolation and finding one lift respecting every test.

### From windows to powerful numbers

[Simultaneous comparison][osim] supplies the window calculus in Section 2. [The powerful-progressions paper][oemw] develops a product formula for those measurements in Theorem 6.6. In its application the target value and the first-order coefficient both enter. The construction uses fields of definition, conjugate coordinates, weights and a frequency band. It reports bounds on the step of powerful progressions and excludes triples at steps one and two. A powerful number has every occurring prime exponent at least two.

[Absolute spectral height inequalities][oheight] uses the product formula for approximation to rational targets at several finite places on the projective line. Its first bound has a balance condition and no degree-dependent error. A second result removes the condition for nonrational points. [The Beal paper][obeal] applies these inequalities to covers of the line, with additional arguments including prime orders. It reports the common-factor conclusion for $A^x+B^y=C^z$ with positive bases and exponents at least three, and other exponential Diophantine applications. The paper separates this proof from the enumeration of powerful pairs.

The nearest project data are the first jet of a marked coordinate, the full place vector and the ordered cover. A useful finite test is to take two coordinates agreeing at a point and having different derivatives, then track both through a change of integral basis. The substantial missing theorem is a compatible comparison across all required places, conjugates and scales. A single derivative matrix cannot serve as that theorem.

## 11. The geometric compiler

### The input and the actual output

[Theory 328's compiler][pccubic] takes a smooth projective $X$, a specified rational Hodge subspace $V$, actual cycles $Z_i$ with classes in it, and a **complete** comparison into coordinates. If the class matrix $C$ has rank $\dim V$, solving $Cc=\alpha$ constructs a signed rational cycle for any supplied target in $V$. Ideals, the marking and the comparison are part of the proof. A rank calculation on a matrix of partial pairings does not verify the premises.

For an integral target, unimodular operations yielding $UCV=D$ reduce the problem to divisibility. Put $y=U\alpha$. Zero rows of $D$ require the corresponding $y_i$ to vanish. If that condition holds, the least positive multiplier realized by these generators is

$$
m(\alpha)=\operatorname{lcm}_{d_i\ne0}\frac{d_i}{\gcd(d_i,y_i)}
$$

for positive Smith factors $d_i$. This follows by requiring $d_i\mid m y_i$ in every row. The local price of $C$ knows the distribution of depths. It does not know the alignment of the target with the rows of $U$. For $\operatorname{diag}(1,8)$ the first basis target needs multiplier 1 and the second needs 8, with exactly the same matrix prices. Even the least multiplier is relative to the supplied generators unless an ambient saturation argument is available.

A signed rational recipe, an integral cohomology representative, an effective irreducible ideal, a Chow equivalence, a bounding singular chain and a model over the base field are separate deliverables. An unsuccessful search for one of them does not establish a failure of the others.

### Which October papers apply

The [CM abelian variety manuscript][ocm], the [paper on Weil classes and powers][oweil] and the [Gale correspondence theorem][gale] belong to the algebraicity discussion. In the Gale construction the coordinatewise product from complementary spaces $P,P^\perp$ yields a map to a Fermat variety and a pairing on the stated full-support character sectors. [Theory 349][t349] and the [explicit source reading][pc349] make this a documented connection. [Theory 357][pc357] corrects a coordinate, constructs a degree-16 morphism from the elliptic product, maps a graph divisor with degree eight to a ruling and checks the projection formula. This is actual use of a source, distinct from the analogies elsewhere in this document.

The October [Kuga–Satake][oks] and [products of K3 surfaces][ok3] notices withdraw the proofs after a sign error in a stabilization-trace argument. The [release history][history] records the related withdrawal and revisions. The continuation's particular K3 computations do not rely here on either withdrawn conclusion. Likewise, a theorem propagating a relation among periods does not itself produce a defining ideal for a cycle.

### Following a class across the campaigns

| Stage | What was obtained | Why the next stage is separate |
|---|---|---|
| [Theory 148][t148] | A Čech–de Rham model of the line with residue and Gysin comparison, and a rational cycle construction on the degree-seven Fermat fourfold | A comparison on that fibre gives no deformation of the cycles to a different variety. |
| [Theory 240][t240], [Theory 246][t246], [Theory 248][t248], [Theory 250][t250] | A selected collision model, then complementary join constructions on the Fermat octic. The $5,701+180$ primitive directions plus the ambient class give 5,882 rational directions on that special fibre. A first variation test constrains continuation. | The original geometry and character decomposition may disappear on a nonsplit deformation. A tangent condition is necessary, with higher orders still to check. |
| [Theory 328][t328], [Theory 349][t349] and [Theory 357][t357] | Explicit class matrices and cycle outputs, then a source-based comparison with a geometric correspondence | Equality of classes need not give a cycle-level identity or transport an integral lattice. |
| [Theory 407][t407] and [Theory 409][t409] | Rational and then integral signed equations for the specified marked Hodge40 lattice on a fixed K3–abelian product, including primitive divisor and graph corrections | Producing individual conic ideals is stronger than giving signed representatives of their classes. An alternative recipe may need a Chow witness. |
| [Theory 431][t431] through [Theory 434][t434] | Prym maps and period marking, an octic Pham inverse using 16,807 affine intersections and degree, graph projectors and local excess calculations | Actual comparison matrices, filtration, conductor and local intersection multiplicities remain separate from a representation character. |
| [Theories 435–442](poly_complex_sources.md#theories-435-442) | Focused K3 and octic manuscripts, supplements and sharpened arithmetic qualifications | The concentrated paper scope leaves many earlier analytic and categorical questions active. |

**An actual link to Work2.** [Theory 409][t409] constructs a continuous map from the period curve to the original open Work2 three-skeleton, surjective on $H_1$. Compact deck compatibility has a chain homotopy. Strict equivariance fails for the specified puncture-preserving affine action. Later cochain comparisons in [Theory 431][t431], [Theory 432][t432] and [Theory 433][t433] must be read with their markings and coefficients. A denominator-three obstruction and index 81 remain for a fixed Hodge section even when another map works integrally. This is an example of a real mathematical connection that would disappear in a comparison of dimensions alone.

### K3, arithmetic descent and the octic lattice

The [K3 manuscript][pck3] uses a cyclic order-three quotient of two specified elliptic curves. Monodromy selects an index-three integral extension in the transcendental comparison. An explicit sextic resolvent and a correspondence with a scalar twist supply concrete algebraic models. At $a=2$ the good-reduction counts at 5 are 96 and 56 for the compared models. [Theory 442][t442] explains the discrepancy by divisor traces 70 and 30 with vanishing transcendental traces at that specialization. The authors distinguish earlier constructions from their marked identification. One Frobenius value separates models. It is not a classification of the full Galois action.

The [octic manuscript][pcoctic] reports an orbit lattice of rank 36, discriminant $2^{276}$ and saturation in ambient integral cohomology. Adjoining $h^2$ gives a saturated rank-37 sector. In the rank-six fixed lattice the norm image has index 256. The class $b_{000}/2$ pairs integrally with the internal algebraic lattice but gives $1/2$ against a topological cycle. Thus even a full internal Gram calculation can miss failure of ambient integrality. The later inverse problem uses normalized periods and an actual degree-one plane. The [moving companion][moving] separates the family arguments and their outstanding inputs.

These numbers answer different questions from the [plane matrices][pcpart]. For a fixed coordinate partition one starts with a rank-344 plane lattice and 64 orbit sums of 512 planes. Reading the matrix as a tensor between sites at distance one gives the following **checked** comparison from the [companion calculations](atg_comparison.md#geometric-compiler-and-integral-cycle-data).

| Generators | Fixed rank | Nonunit Smith factors | Index | $H-P_{2,1}$ |
|---|---:|---|---:|---|
| Orbit sums for $(01)(23)(45)$ | 35 | none | 1 | 0 |
| Orbit sums for $(01)(25)(34)$ | 43 | 2 and 8 | 16 | $\log(344/333)$ |
| Second system enlarged by $h^2$ | 43 | 2 | 2 | $\log(86/85)$ |

The last two rows have equal rational rank. The middle mass is $41+1/2+1/8$, and the enlarged mass is $42+1/2$. The new generator removes an order-eight obstruction from the quotient. The marked matrix identifies the direction that changed. The new scalar value alone cannot construct the missing cycle. A norm image, a span of chosen generators and full integral Chow descent are different images.

In particular **5,882 rational Hodge directions**, **344 plane directions**, the **37-dimensional saturated sector** and the **six fixed directions** should never be combined as counts of interchangeable objects. They refer to different test spaces, sublattices and actions. To combine producers one needs explicit maps into the same marked lattice and the intersection of their images.

## 12. Other receiving theories

The [second comparison](poly_complex_atg_global.md) develops these three lines in detail. It connects the determinant lemma to building distances, tests which loop moments a placement can detect and distinguishes ordinary completion from Theory 271's positive solid result. The [first-order calculation](poly_complex_atg_global.md#5-a-first-jet-separates-two-extensions) separates two extensions from Theory 432 that have identical local prices at every scalar specialization.

The atlas returns repeatedly to four large questions. Classical Hodge theory is covered above. The other three, together with the auxiliary theories below, make good controls on what a placement or a price might omit. [Theory 433][t433] explicitly leaves the broad benchmark obligations open.

### Categorical Kähler geometry, positivity and admissible actions

The categorical line tracks moment equations, positivity, metric transport, admissibility and the action of operations on harmonic representatives. [Work 2658][w2658] and [Theory 113][t113] distinguish a scoped comparison from the larger conjecture numbered 5.8 in the project. [Theory 222][t222] supplies a concrete obstruction. Seven cap slots have Gram adjoints in the stated degree-three model at $x=4$, but they require nonlocal data. A local formula in the original coordinates and a linear map on the whole space have different meanings.

[Theory 224][t224] finds that closing the proposed repair under the whole tested action in degrees zero through four fills the ambient spaces and leaves a zero quotient. [Theory 225][t225] exhibits rank-37 leakage under the reverse operations. [Theory 226][t226] tests alternative constructions. This is a useful stress test for a new fold. Check stability under all permitted operations **and** that the desired quotient survives. If a Gram-adjoint map needs a joint site, specify the wire or intermediate state supplying it. The width formula cannot decide which category action or positive metric exists.

For a unital completely positive map $E$, [Theory 147][t147] retains the defect
$$
\Gamma_E(a,b)=E(a^*b)-E(a)^*E(b),\qquad
\Gamma_{E\circ F}(a,b)=E(\Gamma_F(a,b))+\Gamma_E(Fa,Fb).
$$
The second identity follows by adding and subtracting $E(F(a)^*F(b))$. It transports the earlier error through the later observer. A scalar log-price increment telescopes. This matrix-valued defect retains where multiplication failed to commute with observation. Neither construction is a replacement for the other.

### Discrete groups, buildings and arithmetic representation theory

* [Theory 103][t103] and [Theory 104][t104] keep valuation apartments, cosets and transition data. [Theory 138][t138] exhibits a rational Schottky deformation with nonconstant real character response and unchanged 2-adic closure in its prescribed range. At $t=4/17$ the mixed trace changes to $-696202/289$ while the listed congruence orders through level six are $3,12,96,768,6144,49152$. An unchanged finite-place subgroup can coexist with moving real data. A joint adelic height inequality does not say a single local test is injective.
* [Theory 152][t152] keeps the rank-one geometric $PGL_2$ and $SL_2$ settings separate. The former has dual $SL_2$ and $V_1^2=V_2+V_0$. The latter has dual $PGL_2$ and $W_1^2=W_2+W_1+W_0$. Forgetting the lattice and centre can give the wrong fusion law. [Theory 201][t201] makes the operator, trace, grading and coefficient field explicit in comparing Hecke, Frobenius and cellular data.
* [Theory 153][t153] gives a full twist acting by $q^3$ in the displayed rank-two model. At $q=1$ the response vanishes from view. At $q=1+\epsilon$, $\epsilon^2=0$, one sees $1+3\epsilon$, with the expected characteristic-three qualification. The quiver $k\xrightarrow{a}k$ has the same class for $a=0$ and $a\ne0$ but endomorphism dimensions two and one. A semisimplified class loses extension data, just as a scalar rank can lose a marked integral direction.
* On the actual genus-49 curve, [Theory 432][t432] obtains 144 deck maps. [Theory 433][t433] constructs twelve nonzero Jacobian factors by graph projectors and rules out the proposed rational $H^1$ route to the primitive CM15 factor. [Theory 434][t434] identifies abstract oriented integral group lattices by path lifting on six inner classes. A specified ribbon matrix and Hodge filtration still need their own comparison. Abstract existence, a marked map and a transported period are three different results.

### Condensed and perfectoid coefficients, precision and completions

[Theory 105][t105] illustrates Witt addition. The Teichmüller lift is multiplicative but binary XOR misses a carry. One carry bit at each stage suffices for the stated four-level table. A Hensel step for $x^2+x+2$ at 2 has unit derivative. This makes its correction a particularly simple addressed lift. A tower of such lifts requires compatible transition maps. A list of valuations alone need not supply the next residue.

[Theory 192][t192] obtains finite cyclic duality and the compact/discrete Pontryagin pair $\mathbb Z_p,\mathbb Q_p/\mathbb Z_p$. A further claim about a completed product has an explicit obstruction in [Theory 182][t182]. For its integral root tower $A$ the displayed comparison
$$
A\widehat\otimes_{\mathbb Z_2}\prod_i\mathbb Z_2
\longrightarrow\prod_i A
$$
fails surjectivity. Modulo two an element on the left has coordinates in a finite-dimensional coefficient span. The sequence $(t^{1/2},t^{1/4},t^{1/8},\ldots)$ on the right has unbounded span. Finite truncations do not detect this failure. The finite-ring limits in ATG have their own prescribed order and estimates. Substitution of an arbitrary completed tensor product would need a theorem interchanging those operations.

### How these tests interact

[Theory 162][t162] asks which more informative object makes a comparison into a map. One way to use the question is to keep the **same failed example** and change just one coordinate.

| Failure | Smallest useful change to try | What could falsify the proposed repair |
|---|---|---|
| A relation holds after augmentation | Keep a Laurent or group-ring coefficient | It still fails on a chosen nonabelian lift. |
| A moment or spectrum agrees | Keep a labelled perturbation and a transition map | The continuation maps still agree but a higher product differs. |
| A rational class has integral pairings | Add an ambient dual cycle and its normalization | A half-period remains, as in the octic example. |
| A local lift exists in every chart | Record overlap, inertia and higher coherence | The choices cannot be glued, or only a homotopy commutes. |
| A finite precision comparison works | Keep a compatible tower and a uniform bound | New independent coefficient directions appear at each level. |
| A degree-wise action preserves the quotient | Check the joint closure including reverse maps | The quotient vanishes or loses the target class. |

## 13. Discovery and verification

### The atlas is part of the mathematical comparison

An atlas entry can suggest that two objects have the same residual. Turning that suggestion into a usable map is a further task. In particular, a hyperedge requiring two fillings and a common marking cannot be traversed from either filling alone. This is the same logical issue as asserting that independent optimal local choices have a common realization.

| Source | What changed | Practical lesson for this repository |
|---|---|---|
| [Theory 125][t125] | The witness graph requires base, coefficient ring, domain, marking, incidence, response order, nullhomotopy and authority where applicable. Tests reject replacing the required multi-input steps by unary ones. | Preserve coinputs explicitly. A missing input is a result worth keeping. |
| [Theory 222][t222] and [Theory 224][t224] | The construction engine distinguishes reviewed, provisional and opaque interfaces, and tracks relative boundary information. | A possible diagram and an executable composition occupy different stages. |
| [Theory 228][t228] and [Theory 232][t232] | The observer criterion says that a function descends through a surjection precisely when it is constant on every fibre. Realization tests look for actual representatives. | Preserve a pair with equal summary and unequal answer. It is a reusable disproof of sufficiency. |
| [Theory 236][t236] | In its temporal holdout top-five recall rises from 0.7837 to 0.8702 while top-one accuracy stays 0.5096. | A learned order may reduce search time. It does not justify deleting untried routes. |
| [Theory 238][t238] | On 59 held-out clients, adaptive feedback finds 24 exact and 35 conditional routes in 171 checker calls. The earlier hierarchy gets the same 24 exact routes and 19 conditional ones in 741 calls. | The additional coverage here is conditional. Report both counts and the obligations that remain. |
| [Theory 250][t250] and [the mechanism protocol][mechanism] | An over-budget multi-input construction can be retained as partial. Source mechanisms have roles, hypotheses, counterexamples and a target test. | Reuse the comparison by supplying the missing input and replaying the target test, without changing its original scope. |
| [Theory 433][t433], [Theory 434][t434] and [Theory 442][t442] | The late program separates identified constructions, source uses, written results, separately callable checks and native rules. Theory 442 reports 4,389 reviewed records and 449 services. | A service can test an externally supplied witness without knowing how to construct it. Record counts are not counts of theorems. |

There is a useful asymmetric comparison with ATG. The atlas has instruments for **which witness, on which carrier, with which remaining preconditions**. ATG has instruments for **what all legal restrictions or approximations must cost under a common measurement**. A failed search is weak evidence for the latter. An existential lower bound is weak guidance for reconstructing the former. Their intersection is a set of specified search instances on which both a witness and a necessary inequality can be checked.

### Which source to trust for which claim

1. Start with the [source register](poly_complex_sources.md) and follow the named Work or manuscript to the construction, including the coefficient and domain conventions. The [global roadmap][roadmap] is useful for older links. Its displayed frontier is earlier than the paper campaigns.
2. Check later corrections before using a number. The finite Work2 ledger, the [later adapter][w145] and the route graph do not have the same row-level evidence. The corrected [Gale coordinate][pc357] and [observer noise condition][t419] are examples where an early formula alone is insufficient.
3. Distinguish an explicit construction, a conditional reduction, a finite validation, a formal lemma and a broad conjecture. The [continuity notes][continuity] preserve obligations beyond an individual campaign. The public Git tree is a good way to recover specific manuscripts omitted from a trimmed copy.
4. Put the candidate into the target language. If a cost changes under an allowed isomorphism, ask what marking the construction depended on. If a cost stays constant, exhibit two examples with different answers before abandoning it. If the class of admissible maps has changed, restate the result.

## 14. Research agenda

### Where each program goes further

**ATG goes further on uniformity.** The key achievements claimed in the manuscripts are a compatible geometry over many placements, bounds that survive powers and specified errors, common arithmetic comparisons and global applications. A list of Smith forms and successful finite examples does not construct such a system. The continuation also has genuine family theorems, for instance on factorization topology and Mellin pole growth. Their quantified families differ from the ATG families.

**The continuation goes further on reconstruction in particular examples.** The symmetric lift in Section 4, the host dependence in Work2 and Plan 29, and the marked generator matrices in Section 11 are examples of information one scalar measurement cannot carry. A class-to-equations compiler and a proof history can answer questions outside the output of the ATG papers. That is a gain in specificity for these models. It is no general superiority theorem over all possible marked tensors. ATG can itself price new records once supplied.

**The central unresolved issue is the cost of restoring a forgotten witness.** A marked price can vary under a harmless change of presentation. A lower bound for an unmarked problem needs a reason why every implementation can be equipped with the required record cheaply, or why that record is forced by the task. This also applies to the choice of a sheet, a symmetry-compatible lift and an integral cycle representative.

### Proposed tests in order of usefulness

| Priority and inputs | Work to do | Result that would change the next decision |
|---|---|---|
| 1. Factorization and execution. [Work 898][w898], [the Plan 29 host data](u3_plan29.md) | Build the endpoint map separately for each legal host of the 16 directed L1 orientations, beginning with both `b478` alternatives. Distinguish raw derivations from distinct reachable paths and from paths identified by certified faces. | A new source-ready construction must satisfy the original guards. For prediction, beat the existing external-term plus missing-count baseline on fresh cases. If equal matrices hide a different host result, preserve the counterexample. |
| 2. Symmetry and denominators. [Factor flags][t159], [divided powers][t161], [octics][pcoctic] | For each transitive orbit compare selection, orbit sum, average and the actual image lattice. Test one case with nontrivial stabilizer and one with repeated orbit generators. | A denominator explained by free permutation symmetry should change in the predicted way after a label is fixed. Residual index after adding real generators requires a different explanation. |
| 3. Continuation and history. [RDIC][t182], [route graph][pcroute], [cochain comparison][t409] | Use matrices of maps between stages and products around loops. Compare ordinary, integral and deck-labelled chains. Check the attaching words before adding faces. | Find the smallest record distinguishing two paths with equal endpoint price, or prove that the proposed transport is flat on the allowed faces. |
| 4. Integral conversion. [Order-12 tensors](atg_comparison.md#an-exponential-cost-in-one-direction), [simultaneous comparison][osim] | Bound the shared-label cost in the opposite direction. Keep sites separate and use odd primes as controls. Ask separately whether a member of the common law distinguishes the two at 2. | An explicit conversion provides an upper bound. An inequality for all eligible local functionals or a witnessed gap in the law would decide a different question. |
| 5. Analytic information. [EML][t128], [Fox H][pc365], [frequency windows][windows] | Specify a bounded family and retain values, jets, pole orders and path records one at a time. Include branch collisions and the unbounded-pole example as negative controls. | Demonstrate a reconstruction with explicit domain and error bounds, or two indistinguishable inputs. Apply window laws only after constructing the ring variables and proving the limiting hypotheses. |
| 6. Geometric realization. [The period comparison][oper], [K3][pck3], [moving octic][moving] | Select one existing marked family. List the local system, cycle producers, matrices, field of definition, filtration and known descent obstructions. Compare the same target before and after extension of scalars. | Identify one genuinely new comparison map, or an exact obstruction to it. A rational rank increase alone cannot settle integral descent. |

These are separate investigations. Nothing in this agenda depends on settling all six at once. For the first, the 70 archived trials contain no successes. The known failures can test whether a new summary loses information. They cannot establish its ability to recognize a successful construction.

### A reusable statement for each proposed transfer

| Field | What to write down |
|---|---|
| Domain and target | Exact carrier, coefficients, chosen basis, marking, operators and admissible inputs |
| Transformation | The map or ordered list of moves, sites and data allowed to meet there |
| Forgotten information | The quotient, its fibres, the first counterexample to descent and the requested kind of lift |
| Payment | Scalar normalization, wires, extra labels, denominators, domain changes and any approximation |
| Comparison | Fixed scale, shared local sample when needed, height and what happens under products and direct sums |
| Evidence | Actual witness or bound, a hostile control, source location, and the largest family for which it has been checked or proved |
| Remaining step | A named missing map, uniform estimate, compatible choice or separate theorem |

## 15. Reproducing the finite controls

The standard-library code below verifies the new partition table without using the factorial formula to generate the partitions. It checks the local masses, the all-prime collision, the two continuation maps, the Pascal example and the summary sizes in the finite supply theorem. Run it at the root of this repository with Python 3.11 or later. The exact counting convention fixes the smallest remaining element in the next block. This counts every unordered partition once.

```python
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
import json
from itertools import combinations, product
from math import comb, factorial, gcd

def partitions(xs, b):
    if not xs:
        yield ()
        return
    x = min(xs)
    for rest in combinations(sorted(xs - {x}), b - 1):
        block = frozenset((x, *rest))
        for tail in partitions(xs - block, b):
            yield (block, *tail)

def depth(d, p):
    assert d > 0
    v = 0
    while d % p == 0:
        d //= p
        v += 1
    return v

def mass(ds, p):
    return sum(Fraction(1, p**depth(d, p)) for d in ds)

sizes = []
for a in (2, 3, 4, 6):
    b = 12 // a
    m = sum(1 for _ in partitions(frozenset(range(12)), b))
    assert m == factorial(12) // (factorial(b)**a * factorial(a))
    sizes.append(m)
    print((a, b), m, depth(m, 2), depth(m, 3), gcd(a, b) == 1)
assert sizes == [462, 5775, 15400, 10395]
assert sum(sizes) == 32032 and max(sizes) == 15400
assert mass(sizes, 2) == Fraction(21, 8)
assert mass(sizes, 3) == Fraction(46, 27)

for p in (2, 3):  # All other primes have depth zero in both lists.
    assert sorted(depth(d, p) for d in (1, 6)) == sorted(
        depth(d, p) for d in (2, 3))

def continuation(births):
    old = [i for i, t in enumerate(births) if t <= 1]
    # At time 3 the only active edge joins 0 to 1.
    components = [{0, 1}, {2}]
    return [[int(i in block) for i in old] for block in components]

assert continuation([0, 1, 2]) == [[1, 1], [0, 0]]
assert continuation([0, 2, 1]) == [[1, 0], [0, 1]]
assert mass([comb(6, i) for i in range(7)], 2) == Fraction(21, 4)

report = json.loads(Path("artifacts/plan29/plan29.json").read_bytes())
trials = report["focus"]["shell_context"]["selector_frontiers"]["trials"]
assert len(trials) == 70
def fibre_sizes(add_count):
    images = defaultdict(set)
    for row in trials:
        key = tuple(tuple(sorted(t["term_sha256"] for t in
                                 row[f"external_{side}_terms"]))
                    for side in ("required", "produced"))
        if add_count:
            key += (row["old_defect_vector"][0],)
        images[key].add(row["pareto_class"])
    sizes = [len(v) for v in images.values()]
    return len(sizes), sum(sizes), max(sizes)

assert fibre_sizes(False) == (12, 14, 2)
assert fibre_sizes(True) == (14, 14, 1)
```

Here is an independent finite check of the supply calculation, continuing the same session. Use all pairs of binary-valued functions on three inputs. Scalar weights can be zero, one, two or three. Discard the all-zero context. Each matrix has disjoint column supports, so its geometric mass is the number of nonzero columns and its local mass is computed from their gcds. The maximum ratio must equal the largest number of answers in a summary class. There are 4,032 weighted cases, each tested geometrically and at 2 and 3.

```python
def column_mass(labels, weights, p):
    ds = defaultdict(int)
    for label, weight in zip(labels, weights):
        if weight:
            ds[label] = gcd(ds[label], weight)
    return mass(ds.values(), p) if p else Fraction(len(ds))

cases = 0
for q, f in product(product(range(2), repeat=3), repeat=2):
    joint = list(zip(q, f))
    s = max(len({y for x, y in joint if x == d}) for d in set(q))
    peaks = {p: 0 for p in (None, 2, 3)}
    for weights in product(range(4), repeat=3):
        if not any(weights):
            continue
        cases += 1
        for p in peaks:
            ratio = column_mass(joint, weights, p) / column_mass(q, weights, p)
            assert 1 <= ratio <= s
            peaks[p] = max(peaks[p], ratio)
    assert set(peaks.values()) == {s}
assert cases == 4032
```

**Checked scope.** The examples above were run from this document. The [companion reproducibility section](atg_comparison.md#8-reproducing-the-comparison) gives separate runnable checks of the matrix presentations and of all 70 archived host equations. Its partial Plan 29 replay and missing original database checks remain qualified there. No new search campaign, full proof verification or change to `poly_complex` is implied.

[t1]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-1.md
[pc]: https://github.com/ognian-/poly_complex/tree/b0b5416e2567c51dce4047d60ee34fdc2055e96f
[history]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/history.md
[catalogue]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/CONTENTS.md
[openai]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/README.md
[pc442]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory442-synthesis-v1.md
[oct]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Matrix-Multiplication-Nine-Fourths-October-2-2026/build/paper.tex#L47-L112
[ovp]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/VP-and-VNP-are-different-November-23-2026/README.md
[novhistory]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/history.md#november-24-2026
[onov]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/README.md
[omm]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/The-matrix-multiplication-exponent-is-nine-fourths-November-24-2026/README.md
[t147]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-147.md
[opath]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Paths-trees-and-grids-separate-Valiants-hierarchy-November-24-2026/README.md
[operm]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Circuit-lower-bounds-for-Hamiltonian-cycle-and-the-permanent-November-24-2026/README.md
[offt]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/The-logarithmic-exponent-of-finite-Fourier-transforms-November-24-2026/README.md
[otape]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/README.md
[osun]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/An-exponential-bound-for-sunflowers-November-24-2026/README.md
[rules]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/build/main.tex#L112-L193
[criterion]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/build/main.tex#L343-L368
[flat]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/build/intro.tex#L166-L217
[cuts]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex#L306-L335
[dec]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex#L234-L301
[ad]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Adelic-comparison-for-tensors-and-Hodge-filtrations-December-11-2026/build/main.tex#L336-L444
[sim]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/build/main.tex#L192-L241
[record]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/build/main.tex#L313-L339
[twoerrors]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex#L392-L421
[adelicproof]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Adelic-comparison-for-tensors-and-Hodge-filtrations-December-11-2026/build/main.tex#L474-L501
[powerread]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/build/main.tex#L418-L471
[sector]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/build/main.tex#L546-L586
[windows]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/build/main.tex#L474-L511
[w2]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-2.md
[w144]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-144.md
[w198]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-198.md
[t8]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-8.md
[t11]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-11.md
[t35]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-35.md
[t55]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-55.md
[t138]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-138.md
[w129]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-129.md
[w845]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-845.md
[w1162]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-1162.md
[w1185]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-1185.md
[w2128]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-2128.md
[w1924]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-1924.md
[pcopd]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory214-OPD-product-rank.md
[pc328]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory328-incident.md
[w898]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-898.md
[smith]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/build/main.tex#L258-L268
[supply]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/build/main.tex#L2750-L2770
[defect]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/build/main.tex#L2936-L2950
[t228]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-228.md
[t159]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-159.md
[t28]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-28.md
[t160]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-160.md
[tight]: https://staff.fnwi.uva.nl/j.zuiddam/diss/diss_v2.pdf#page=77
[t191]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory191.md
[t192]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory192.md
[pc189]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory189-binomial-primality-iff.md
[t235]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-235.md
[aks]: https://annals.math.princeton.edu/wp-content/uploads/annals-v160-n2-p12.pdf
[pclucas]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory192-lucas-n-plus-one-certificates.json
[w38381]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-38381.md
[pc193]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/apoly/theory193_recursive_lucas.py
[w145]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-145.md
[oldpc]: https://github.com/ognian-/poly_complex/tree/a06cdf89ddd4526251a034eedc9ba3c3e2e5bf5e
[old50]: https://github.com/ognian-/poly_complex/blob/a06cdf89ddd4526251a034eedc9ba3c3e2e5bf5e/work-50.md
[w123]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-123.md
[pcroute]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work2-native-prism-presentation-theorem.md
[pc358]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory358-work2-group.md
[pc359]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory359-work2-adjudication.md
[pc361]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory361-work2-adjudication.md
[t431]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory431-synthesis-v1.md
[t432]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory432-synthesis-v1.md
[t433]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory433-synthesis-v1.md
[w43208]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-43208.md
[t208]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-208.md
[t214]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-214.md
[t177]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory177-RDIC-bridge-synthesis.md
[t178]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory178-attachment-synthesis.md
[t182]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory182.md
[rdic186]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory186-fold-spectral-synthesis.md
[t72]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-72.md
[t73]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-73.md
[t74]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-74.md
[t75]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-75.md
[t76]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-76.md
[t89]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-89.md
[pc315]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory315-rdic.md
[t157]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-157.md
[rdic322]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory322-rdic.md
[rdic325]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory325-rdic.md
[rdic362]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory362-rdic-adjudication.md
[t419]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory419-synthesis-v1.md
[emlsource]: https://arxiv.org/abs/2603.21852
[w127]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-127.md
[t128]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-128.md
[t218]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-218.md
[pc218]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/apoly/theory218_parameters.py
[recorder]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory357-computation-adjudication.md
[w41999]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-41999.md
[t306]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory306.md
[pccode]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/apoly/theory306_eml.py
[t434]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory434-synthesis-v1.md
[etp290]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory290-etp.md
[etp291]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory291-etp.md
[etp292]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory292-etp.md
[t91]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-91.md
[pcost]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory147-Strassen-cost-frontier.md
[t213]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-213.md
[t215]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-215.md
[gamma285]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory285-mellin.md
[gamma286]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory286-mellin.md
[pc353]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory353-levy.md
[pc365]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/campaign-code/theory365/clock-object/finite-foxh-pole-obstruction-proof-v1.md
[gamma]: https://dlmf.nist.gov/6.6#E2
[oper]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Monodromy-and-algebraic-relations-among-periods-December-11-2026/README.md
[osc]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Schanuels-conjecture-December-11-2026/README.md
[opsc]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/The-p-adic-Schanuel-conjecture-December-11-2026/README.md
[oll]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/The-conjectures-of-Leopoldt-and-Gross-Kuzmin-December-11-2026/README.md
[ozeta]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Algebraic-independence-of-odd-zeta-values-December-11-2026/README.md
[omt]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/The-Mumford-Tate-conjecture-for-abelian-varieties-December-11-2026/README.md
[t20]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-20.md
[ovl]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Vojtas-conjecture-and-strong-Bombieri-Lang-December-11-2026/README.md
[oabc]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/The-abc-conjecture-December-11-2026/README.md
[oec]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Effective-Zilber-Pink-for-mixed-Shimura-varieties-December-11-2026/README.md
[oz]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/The-extended-Riemann-hypothesis-for-Dedekind-zeta-functions-December-11-2026/README.md
[simprior]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/build/main.tex#L245-L256
[osim]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/README.md
[oemw]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/The-Erdos-Mollin-Walsh-conjecture-and-gaps-in-powerful-progressions-December-14-2026/README.md
[oheight]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Absolute-spectral-height-inequalities-on-the-projective-line-December-14-2026/README.md
[obeal]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Beals-conjecture-and-primes-of-order-three-December-14-2026/README.md
[pccubic]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory328-compiler.md
[ocm]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/The-rational-Hodge-conjecture-for-CM-abelian-varieties-October-6-2026/README.md
[oweil]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Weil-classes-and-Hodge-classes-on-abelian-powers-October-6-2026/README.md
[gale]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Abelian-covers-Gale-correspondences-and-the-Hodge-conjecture-for-powers-October-6-2026/build/paper.tex#L2810-L2835
[t349]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory349-main-integration.md
[pc349]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory349-source-reading.md
[pc357]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory357-geometric-adjudication.md
[oks]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Algebraicity-of-Kuga-Satake-Correspondences-for-K3-Surfaces-October-3-2026/README.md
[ok3]: https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/The-rational-Hodge-conjecture-for-products-of-K3-surfaces-October-4-2026/README.md
[t148]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-148.md
[t240]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory240.md
[t246]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory246.md
[t248]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory248.md
[t250]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory250.md
[t328]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory328.md
[t357]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory357-main-integration.md
[t407]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory407-synthesis-v1.md
[t409]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory409-synthesis-v1.md
[pck3]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/campaign-code/theory442/k3/manuscript-v3.md
[t442]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory442-synthesis-v1.md
[pcoctic]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/campaign-code/theory442/octic/manuscript-v1.md
[moving]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/campaign-code/theory442/moving/manuscript-v1.md
[pcpart]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/campaign-code/theory442/octic/supplement/partition_arithmetic_v1.py
[w2658]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-2658.md
[t113]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-113.md
[t222]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-222.md
[t224]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-224.md
[t225]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-225.md
[t226]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-226.md
[t103]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-103.md
[t104]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-104.md
[t152]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-152.md
[t201]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-201.md
[t153]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-153.md
[t105]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-105.md
[t162]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-162.md
[t125]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-125.md
[t232]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-232.md
[t236]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-236.md
[t238]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-238.md
[mechanism]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/mechanism-discovery-protocol.md
[roadmap]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/global-relation-complex-roadmap.md
[continuity]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/research-continuity-protocol.md
[t161]: https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory-161.md
