# Compositions, proofs and polynomial geometry

[Campaign R](../campaignR.md) · [Typed cuts](cuts.md) · [Restricted topology](topology.md) · [Analytic transform](representation.md)

Sections 1–5 develop the argument from the pre-campaign note. Section 6 extends it with independent residue labels and tests the inverse on two families. These are deductions within the stated models. Priority is unassessed.

## 1. What should the representation remember?

Given an output, retain the space of ways to build it, the cuts into smaller pieces and the proofs relating different builds. Keep three questions separate.

1. Can an operation be performed on the specified boundary, with the given sharing, domain and order?
2. Which changes of construction induce the same mathematical result?
3. Which paths between equivalent constructions can themselves be deformed into one another?

A first model uses typed diagrams, directed rewrites and higher cells between rewrites. A second structure records allowed decompositions. A cut must remember its boundary, including the identity of a shared input. A comparison map can preserve answers while failing to preserve cuts or proofs. For positive polynomial arithmetic the construction in §2 supplies an explicit evaluation of diagrams and a topology to probe that evaluation.

There are concrete ancestors. The [typed gadget signature](../../gadget_prop.md) records real wire uses. The [hybrid architecture](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/egraph-polygraph-geometric-hybrid.md) retains proof cells after merging expressions. [Work 1783](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/hyperaddition-associativity-span-theorem.md) exhibits equal sets of outputs with different numbers of intermediate histories. A common space of source triples maps to both histories. Requiring a bijection at every stage would exclude this example.

For each law, test the two composites on a common labelled space. A canonical bijection gives one strong form of agreement. A common refinement with surjections to both gives a weaker one. Equality after evaluation alone is weaker still. For four inputs compare the two paths around the associativity pentagon. For exchanges test involution, braid relations and compatibility with reassociation. A missing proof cell leaves a question open. A nontrivial loop requires an independent obstruction to filling.

[Polynomial functors](https://arxiv.org/abs/0906.4931) describe a useful source of substitution laws. [Higher-dimensional rewriting](https://arxiv.org/abs/1011.0558) supplies tools for comparing proofs. [Decomposition spaces](https://arxiv.org/abs/1404.3202) supply conditions under which decompositions can be iterated coherently. Check those conditions separately in each example.


### A sufficient condition for associativity

Suppose each piece has a set of realizations and each exposed port records a value in its declared type. Glue pieces by keeping tuples of realizations that agree on all identified ports. Retain the seam values as witnesses. For a fixed three-piece diagram the two orders of gluing are then canonically bijective. Both consist of triples satisfying exactly the same seam equations. For four pieces the pentagon commutes because the bijections preserve every coordinate. Disjoint pieces admit an exchange by the same argument. Swapping the inputs of a particular gate requires an additional symmetry of that gate. This separates associativity of gluing from associativity or commutativity of a binary operation built by gluing.

The hypothesis has content. If the contracted interface kept only the two marginal bit sets of a shared pair $(u,u)$, a later requirement that the two bits differ would pass the marginal test while admitting no realization. Retaining the joint relation repairs the gluing argument. For a binary operation itself the two bracketings generally have different diagrams. One must construct the comparison between their solutions or exhibit its failure.

## 2. A concrete geometry for positive polynomial arithmetic

For a space $X$, write $S(X)=\coprod_{n\ge0}\mathrm{Sym}^n X$, where $\mathrm{Sym}^n X=X^n/\mathfrak S_n$ allows repeated points. A point of $S(S(X))$ is a finite unordered family of finite unordered families of points of $X$.

- One inner family records the factors of one monomial. The empty family gives the unit.
- The outer family records the summands, with repetitions. The empty outer family gives zero.
- Add by disjoint union of the outer occurrence sets. Multiply by forming all pairs of outer occurrences and joining the inner families in each pair.

For a discrete alphabet this gives $\mathbb N[X]$. At height $n$, the monomials on $r$ letters have exponent vectors in the Pascal simplex. An ordered expansion has $n!/\prod_i\alpha_i!$ words over site $\alpha$. This multiplicity counts preimages of a quotient.

Retain the ordered, addressed construction before taking that quotient. The two products $(A B) C$ and $A(B C)$ index the same triples via rebracketing. The pentagon commutes because all paths preserve the same four addresses. Exchange swaps the two addresses. The law $A(B+C)=AB+AC$ follows from the bijection sending a pair to the summand indicated by its second address, as in [Theory 159](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory159-distributivity-square.md). In reverse, merging the two uses of $A$ into a shared gate requires a compatible source and permission to share. Equality of values alone cannot identify the original wiring.

The full permutation quotient **chooses** commutativity. To study emergence, start with ordered configurations and allow only exchanges proved legal by the geometry. A first independent reason for commutativity occurs in §4. In a directed path space, switching the order of two steps may be impossible.

## 3. A reconstruction theorem for a family of geometric observations

Let $b\ge1$ and let $T=(S^1)^b$ with coordinatewise multiplication. A useful evaluation of the inner family multiplies its points in $T$. The outer family remains a multiset. The operations on $S(T)$ are disjoint union and pairwise multiplication with multiplicity.

For $P=\sum_\alpha c_\alpha x^\alpha\in\mathbb N[x_1,\ldots,x_r]$, put $m=P(\mathbf1)$. Send a tuple of singleton inputs to

$$
F_P:T^r\longrightarrow\mathrm{Sym}^m T,\qquad
(z_1,\ldots,z_r)\longmapsto
\left[\prod_i z_i^{\alpha_i}\text{ repeated }c_\alpha\text{ times}\right]_\alpha .
$$

Write $M_\beta(P)=\sum_\alpha c_\alpha\prod_i\alpha_i^{\beta_i}$ with $0^0=1$. In particular $M_0=m$. All cohomology in this section has rational coefficients.

**Proposition.** For fixed $b,r$, the data of $m$ and the induced map $F_P^*$ on cohomology are equivalent to the moments $M_\beta(P)$ with $|\beta|\le b$. They distinguish every polynomial of total degree at most $b$. This bound is sharp as a uniform degree guarantee for this observation.

**Proof of extraction.** For $1\le k\le b$, write $u_1,\ldots,u_k$ for the first $k$ circle classes of $T$, and $w=u_1\smile\cdots\smile u_k$. On $T^m$ the class $\sum_{\ell=1}^m\mathrm{pr}_\ell^*w$ is permutation invariant. It descends uniquely to a class $p(w)$ on $\mathrm{Sym}^m T$ by the [finite group transfer theorem](https://arxiv.org/pdf/1502.01862#page=1). This works with repeated points and stabilizers. The zero polynomial is handled separately by $m=0$.

Choose $i_1,\ldots,i_k$ with multiplicities $\beta_i$. Move a test $k$-torus in $T^r$ by sending circle $j$ to coordinate $j$ of input $i_j$, leaving all unused coordinates at the identity. Even multiple uses of one input occupy distinct circle coordinates. In an ordered lift of $F_P$, one summand $\alpha$ has winding matrix $\operatorname{diag}(\alpha_{i_1},\ldots,\alpha_{i_k})$ in the selected coordinates. Its top degree is the determinant. Pairing $F_P^*p(w)$ with the test torus therefore gives $M_\beta(P)$. Reordering the lift has no effect.

**Proof of sufficiency.** The cohomology of $T^m$ is the graded tensor power of the exterior algebra on $b$ generators. Its permutation invariants are generated over $\mathbb Q$ by the classes $\sum_\ell\mathrm{pr}_\ell^*w$ for positive-degree exterior monomials $w$. Indeed, expand a product of these sums. Terms with repeated slots are sums with fewer distinct slots, using cup products within each coincident slot and the graded permutation signs. By induction the sum over distinct slots is generated too. These sums span the symmetrizations of pure tensors, which span the invariants by averaging.

For any degree-$k$ exterior monomial the pullback on a single summand replaces each $u_j$ by $\sum_i\alpha_i u_{i,j}$ on the input. Summing over the summands gives coefficients consisting of degree-$k$ moments. The same holds for all products of these generators by multiplicativity of pullback. This proves sufficiency.

**Recovery and cutoff.** Each coefficient of $P(\mathbf1+z)$ is
$$
[z^\beta]P(\mathbf1+z)=\sum_\alpha c_\alpha\prod_i\binom{\alpha_i}{\beta_i}.
$$
The product of binomials is a polynomial in $\alpha$ of degree $|\beta|$, so the available moments determine the translated polynomial through degree $b$. Translation back recovers $P$ under the degree bound. Conversely split $(x-1)^{b+1}$ into its positive and negative parts. The two nonnegative polynomials have equal moments of orders $0,\ldots,b$ since $(x\,d/dx)^j(x-1)^{b+1}$ vanishes at one for these $j$. Their next moments differ by $(b+1)!$. This proves the claimed cutoff.

This is a loss in passing to cohomology. For $b=1$ the sum of the actual output phases already gives $P(e^{i\theta_1},\ldots,e^{i\theta_r})$, retaining all the Fourier coefficients. The theorem concerns the induced cohomology maps. It gives no bound on general homotopy classification or evaluation complexity.

## 4. Why these circles arise in Work2

The [native route graph](../../composition/pascal_routes.md#4-a-work2-transformation-on-the-actual-loops) has 41 vertices and 54 edges. Contracting a spanning tree gives a bouquet of 14 circles. Take this graph **before** attaching the 14 specified disks. Earlier work used a subdivision in selected Pascal layers. Passing to the full symmetric product of the graph is a further choice of geometry.

For a connected graph of cycle rank $b$, $\mathrm{Sym}^n X$ is homotopy equivalent to the $n$-skeleton of the $b$-torus in its product cell structure. This follows by graph contraction and [Kallel and Salvatore, Lemmas 2–3](https://arxiv.org/pdf/math/0510176#page=2). For $n\ge b$ the torus itself is the model. In the bouquet model multiply positions along each petal, with the common vertex acting as identity. This realizes the inner evaluation used in §3 after passing to the torus. It discards the original edge lengths and depends on a chosen basis.

At height two there is a direct explanation for the change in fundamental group. For two based loops $a,b$ the square $(s,t)\mapsto[a(s),b(t)]$ has boundary the commutator of the two loops embedded by adjoining the basepoint. Thus their classes commute. For the unfilled Work2 graph, $\pi_1$ changes from $F_{14}$ to $\mathbb Z^{14}$ and the new space has $\binom{14}{2}=91$ independent two-dimensional homology classes. The 91 classes come from pairwise motion within the new space. They do not give 91 fillings of the original graph.

The 14-circle model supplies the ingredients for the degree-14 guarantee in §3 if the graph is used as the input alphabet of independent phases. The original Work2 histories have no given polynomial assignment. Producing a natural assignment from their operations remains open. Attach the archived disks first and the chosen complex collapses to a tree, destroying this source of circle probes. An ordinary finite rooted tree has the same limitation. A Collatz fragment would need to retain direction, root and admissible attachments. Forgetting them and symmetrizing the underlying tree erases its branching up to homotopy.

## 5. Transfers and tests

**A common geometry for computation and analysis.** The measurements satisfy
$$
M_\beta(P)=\left.\partial_t^\beta P(e^{t_1},\ldots,e^{t_r})\right|_{t=0},\qquad
M_\beta(PQ)=\sum_{\gamma\le\beta}\binom{\beta}{\gamma}M_\gamma(P)M_{\beta-\gamma}(Q).
$$
The second formula follows by adding the two exponent vectors in each pair of monomials. Equivalently these are moments of the finite exponent measure $\sum c_\alpha\delta_\alpha$. This supplies a common calculation by winding, formal differentiation or convolution. A Mellin or Fox H representation of a larger analytic family needs its own domain and convergence argument.

For a monomial map with exponent matrix $A$, the action on first homology in circle coordinates is $A\otimes I_b$. Substitution gives matrix multiplication. Compare the [EML occurrence law](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory129-occurrence-PROP-functor.md). At a product of sums one must specify whether the occurrences belong to the original syntax or the distributed polynomial. In $x(y+z)$ the input $x$ occurs once in the tree and twice after expansion. EML's [nonassociative example](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory161-EML-nonassociative-stop.md) blocks a general transfer from syntax rotations to equal analytic functions.

**Irreducibility.** Put $P=x^2+y^2$ and $Q=2xy$. Both have mass two and first moments $(2,2)$. Even multiplying all the output points together gives $x^2y^2$ in both cases. The mixed two-circle pairing gives 0 and 2. In $\mathbb N[x,y]$, $P$ is irreducible. Mass is multiplicative, so some factor must have mass one and must be a monomial dividing both terms. Only 1 does. Meanwhile $Q=x(2y)$, and $P$ itself splits after changing to $\mathbb C[x,y]$.

A nonzero nonunit is irreducible if its space of nonunit product decompositions is empty. Primality asks whether divisibility of a product forces divisibility of one factor. In this example $P$ fails the **prime** condition in $\mathbb N[x,y]$. With $A=x^6+y^6$ and $B=x^4+x^2y^2+y^4$,
$$
AB=P(x^8+x^4y^4+y^8).
$$
The unique quotient of $A$ by $P$ in the integer polynomial ring has negative middle coefficient. Evaluating at $(i,1)$ rules out divisibility of $B$ by $P$. The difference between the two geometric questions survives within a very small example.

**Matrix multiplication.** For an integer bilinear output $\sum_g w_g(u_g\cdot A)(v_g\cdot B)$ keep the positive and negative occurrences separately and subtract their additive pairings. Send $A_i$ around the first circle and $B_j$ around the second, holding other inputs at the identity. The mixed pairing equals $\sum_g w_g u_{g,i}v_{g,j}$. This is exactly the signed visit count. Keeping the two input alphabets separate is crucial. On the [archived seven-product example](../../test_pascal.py#L148-L162) the only errors are $+2$ on $A_{12}B_{21}$ and $-2$ on $A_{21}B_{12}$ in $C_{22}$. Identifying the alphabets cancels them. The construction certifies the coefficient table without reconstructing the gadget decomposition or claiming a faster algorithm.

## 6. A second way to buy degree

Fix $m_0\ge1$. Attach to each output term its exponent vector modulo $m_0$. Take the symmetric product separately on each labelled component. Read its multiplicity and all the same induced cohomology classes. The label is additional information exposed by the construction. It cannot in general be read back from unlabelled cohomology.

**Theorem.** These observations distinguish every polynomial with
$\sum_i\lfloor\alpha_i/m_0\rfloor\le b$ on its support. In particular the sharp uniform total-degree guarantee is
$$D=m_0(b+1)-1.$$

**Proof.** In the residue class $a$ write $\alpha=a+m_0q$. Its moments through degree $b$ determine the sums of
$\prod_i\binom{(\alpha_i-a_i)/m_0}{\nu_i}$ for $|\nu|\le b$ by polynomial expansion. These are precisely the Taylor coefficients at one of the polynomial with exponents $q$. Apply the inverse translation of §3, then restore $a+m_0q$. In the other direction the positive and negative parts of $(x^{m_0}-1)^{b+1}$ have just the zero label and agree in every moment through $b$. The next signed difference is $m_0^{b+1}(b+1)!$. Sufficiency in §3 proves equality of the entire retained cohomology action.

**Walsh interpretation.** For parity, the channel for frequency $w$ is $\sum_\alpha c_\alpha(-1)^{w\cdot\alpha}\alpha^\beta$. These are log derivatives at the sign vertices. Orthogonality in $w$ recovers every parity fibre. With $r$ variables a full frequency bank has $2^r$ entries per moment. Over the integers the inverse includes division by $2^r$ on compatible data. In characteristic two this argument fails. More generally the finite Fourier characters of the residue group supply the same inversion over the complex numbers. At each frequency the product follows the binomial moment law in §5. At each residue the rule instead convolves over the residues of the two operands. For example $x\cdot x$ moves from two odd inputs into the even output. Pointwise multiplication of the two residue vectors places it in the wrong component.

**What contexts respect the quotient?** Fixed sign-point jets through a common degree survive sums and products by Leibniz. Polynomial substitution requires the inner values at the test points to land back in the observed set, or extra observations at the new values. The finite Taylor formula proves sufficiency. At a lone basepoint, $1+x^2$ and $2x$ both give mass and first moment $(2,2)$. Substituting $x+1$ gives $(5,4)$ versus $(4,2)$. The [81 multiplier controls](../../artifacts/campaignR/observations.json) preserve the original tie. A geometric simplifier allowed to substitute for input letters must carry more information than one allowed only to multiply the current expression.

### Finite checks and reverse transfer

[Exact inversion](moments.py) · [Archive](../../artifacts/campaignR/moments.json) · [Gadget replay](gadgets.py) · [Signatures](../../artifacts/campaignR/gadgets.json)

| Bivariate family | One circle | Two | Three | One with parity |
|---|---:|---:|---:|---:|
| Quadratics with coefficients 0–2, 729 cases | 293 | 729 | 729 by inclusion | 729 |
| Cubics with coefficients 0–1, 1,024 cases | 305 | 1,008 | 1,024 | 1,024 |

These are arithmetic computations of induced pairings. In every tested regime within the guarantee the code recovers the actual input coefficient lists. The count 1,008 is specific to the indicated cube of coefficients.

Return to the [full signed census](../pascal.md#6-what-happens-on-actual-gadgets). The existing generator supplies all normalized lifts passing the square modulo four on 36 binary minima. Recompute the signed pairings directly from each triple of factors and compare **every entry** with the independently flattened tensor error. Of 3,136 lifts, 872 pass the exact square. Among the latter there are 360 distinct ordered error signatures, including the zero signature shared by all 288 correct presentations. Each of the 36 supports admits eight exact presentations. This exhibits both directions of the comparison. A second labelled motion recovers the required table, yet the entire table forgets the construction. Splitting any first term $T$ into $2T+(-T)$ verifies the same point across lengths seven and eight over the integers. This leaves the normalized sign family and makes no claim about the minimum rank of another tensor.
