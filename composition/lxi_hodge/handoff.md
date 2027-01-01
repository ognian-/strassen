# Geometry of Context and the rational Hodge conjecture

**Research handoff to the main thread · 1 January 2027**

**Proposed continuing investigation — Geometry of Algebraic Realization**

The strongest next question is whether one can start with a rational Hodge class, **discover an algebraic subset supporting it**, then recover an actual cycle on the original variety. Keep the two directions of the bridge separately testable. From a geometric construction, predict exactly which observations will survive. From those observations alone, try to reconstruct a geometric construction and list the choices still needed.

This note proposes an extension to the recurring Hodge research. It records a calculation made in the side conversation, deductions for an explicit family, prior results in the two projects and prospective experiments. It makes no claim to a proof of the general conjecture, to literature priority or to completion of any pending main-thread work. The local links assume the paths on this host.

## 1. What the conjecture asks of a context

Let $X$ be smooth and projective over $\mathbb C$, of dimension $n$. Write
\[
  \operatorname{Hdg}^p(X)=H^{2p}(X,\mathbb Q)\cap H^{p,p}(X)
\]
using the complexification of Betti cohomology. The rational Hodge conjecture asks whether
\[
 \operatorname{cl}\colon \mathrm{CH}^p(X)\otimes\mathbb Q
       \longrightarrow \operatorname{Hdg}^p(X)
\]
is onto. Rationality of the **input** is a hypothesis. The desired conclusion is algebraicity with rational coefficients. A rational Hodge class can be represented by a signed rational combination of subvarieties. Requiring a single effective irreducible representative would strengthen the problem.

Three specific distinctions matter to the research design.

* A polynomial with rational coefficients in a de Rham or Jacobian presentation need not represent a rational Betti class in the chosen comparison. Record the period normalization and the rational structure.
* An abstract surjection from a space with known algebraic generators to the target becomes useful when the map itself has an algebraic realization. If its correspondence already contains the sought classes as coefficients, declaring it algebraic assumes the main step. See the [LIV audit of reference slots](../campaign54_hodge.md#what-survives-the-source-audit).
* Integral generation, integral recovery by intersection, rational algebraicity, algebraic equivalence in families, descent to a specified field and rational equivalence of cycles are different questions. An index greater than one can be informative for GoC while disappearing after tensoring with $\mathbb Q$.

The [GoC study protocol](../context/README.md) suggests the following interventions on a fixed subject.

| Bridge | Begin with | Change one context | Ask for a certificate |
|---|---|---|---|
| Polynomial and geometric | Equations, ideals, components | Replace a scalar decomposition by a matrix factorization or resolution | A sheaf or a cycle on the actual variety and its class |
| Discrete and smooth | Branch incidence, multiplicity, orientation | Pass to an oriented chain, current or residue | Agreement on tested periods with all normalizations exposed |
| Topological and metric | Betti class | Change polarization, harmonic representative or Green operator | Specify the invariant class and changes of representative or projection |
| Arithmetic and complex | Rational lattice and comparison map | Forget the lattice, then restore it | A rational preimage, with any separate integral index |
| Local and global | Primitive on an open chart | Glue across a cover, then around a loop | An overlap calculation and global support or a specific obstruction |
| Static and moving | One algebraic cycle | Transport its class and its representative separately | Monodromy, field of definition and the actual continuation of the cycle |

The candidate common object remains open. A useful working record for each example consists of an ambient variety, a class, allowed supports, allowed constructions, distinguishing observations and the time when each choice is made. These records should themselves be compared under changes of coordinates, marking and presentation.

## 2. A concrete bridge through the octonions

### 2.1 A matrix factorization from the existing table

Use the [signed Cayley–Dickson convention](../sixty/lieorders.py) of the project. Let $E_j=L_{e_j}$ on the eight-dimensional algebra for $1\le j\le7$. The multiplication is nonassociative, while the endomorphism matrices compose associatively. Alternativity makes the two associator terms cancel when the two left multiplications are symmetrized. Thus
\[
 E_jE_k+E_kE_j=-2\delta_{jk}I_8.
\]
Use commuting indeterminates, complex-linear extension and algebraic octonion conjugation. There is no conjugation of the complex coefficients in the quadratic form. Define
\[
 A(y)=y_0I_8+\sum_{j=1}^7 y_jE_j,\qquad
 B(y)=y_0I_8-\sum_{j=1}^7 y_jE_j,\qquad
 D(y)=\begin{pmatrix}0&A\\ B&0\end{pmatrix}.
\]
Then $AB=BA=qI_8$ and $D^2=qI_{16}$ for $q=\sum_{j=0}^7 y_j^2$. The scalar quadratic is irreducible over $\mathbb C$ since a product of two linear forms has rank at most two. The matrix factorization exists despite that scalar irreducibility. The determinant hypersurface, its multiplicity and the associated sheaf contain different data.

**What was checked in this side conversation.** The sign function of the existing table was evaluated on all $7\cdot7\cdot8=392$ ordered generator and basis-vector tests. All Clifford relations passed. Applying $E_1\cdots E_7$ from right to left to each basis vector gave its negative. This fixes the orientation sign
\[
 E_1\cdots E_7=-I_8.
\]
The extra finite checks in §8 were run while preparing the handoff. The family and support results below are written deductions. No campaign code or verification archive was added.

With supertrace defined as upper diagonal block trace minus lower, put $\Gamma_j=\partial_{y_j}D$. The ordered product $\Gamma_0\cdots\Gamma_7$ has diagonal blocks $E_1\cdots E_7$ and $-E_1\cdots E_7$. Consequently
\[
              \operatorname{str}(\Gamma_0\cdots\Gamma_7)=-16.
\]
Changing the grading or the orientation can reverse the sign. Keep a fixed order in any comparison. An ordinary trace of the same product gives zero.

### 2.2 An infinite family with a cycle supplied independently

Let $m\ge1$, let $F_m=\sum_{j=0}^7x_j^{2m}$ and let $X_m=\{F_m=0\}\subset\mathbb P^7$. This is a smooth sixfold. Substitute $y_j=x_j^m$ and write $D_m=D(y(x))$. Then
\[
 D_m^2=F_m I_{16},\qquad
 \operatorname{str}\left(\partial_{x_0}D_m\cdots\partial_{x_7}D_m\right)
          =-16m^8\prod_{j=0}^7 x_j^{m-1}.
\]
The degree is $8(m-1)=4(2m-2)$, precisely the primitive $(3,3)$ Jacobian degree. The monomial survives the quotient
\[
 R_{F_m}=\mathbb C[x_0,\dots,x_7]/(x_0^{2m-1},\dots,x_7^{2m-1}).
\]

Independently, let $i^2=-1$ and define, for $0\le j<4$,
\[
 f_j=x_{2j}^m+i x_{2j+1}^m,\qquad
 g_j=x_{2j}^m-i x_{2j+1}^m.
\]
Then $F_m=\sum f_jg_j$. The equations $f_0=f_1=f_2=f_3=0$ define a complete intersection $Z_+$ on $X_m$, of dimension three and degree $m^4$. Each pair of variables supplies $m$ distinct linear branches. Over $\mathbb C$ the top-dimensional cycle is the sum of $m^4$ projective three-planes, each with multiplicity one.

For $H=(f_0,g_0,\ldots,f_3,g_3)$, each successive two-by-two Jacobian block has determinant $-2i m^2 x_{2j}^{m-1} x_{2j+1}^{m-1}$. Hence
\[
 \boxed{\operatorname{str}(\partial_{x_0}D_m\cdots\partial_{x_7}D_m)
                 =-\det\operatorname{Jac}(H).}
\]
[Villaflor Loyola, Theorem 1.1](https://arxiv.org/pdf/1812.03964#page=1) identifies the primitive class of this complete intersection using the residue of $\det\operatorname{Jac}(H)\Omega/F_m^4$ with the theorem's constants. Here $\Omega$ is the homogeneous projective volume form. The hyperplane term in $[Z_+]$ is $(m^3/2)h^3$, with $h=c_1(\mathcal O_{X_m}(1))$.

The polynomial identity is exact in the declared order. Interpreting it as a normalized Chern character of a particular sheaf requires fixing grading shifts, the sheaf, residue conventions and the comparison isomorphism. The independent cycle gives an algebraic representative without assuming this extra identification. Keep [Theory 146's normalization audit](README.md#historical-sources) visible when consulting [Favero and Kelly](https://arxiv.org/abs/2609.12759). The historical audit concerned v1. Check any revised formula afresh.

### 2.3 The branch calculation gives both a lower bound and a detector

The following refinement gives an exact incidence experiment for the main thread. Let $\epsilon\in\{0,1\}^4$ choose $f_j$ at 0 and $g_j$ at 1. Write $Z_\epsilon$ for the resulting cycle. With any three equations fixed, the remaining equation on $X_m$ is the product of the last two alternatives. The three imposed divisors meet properly and the two alternatives have no common top-dimensional component. Thus in the Chow group
\[
 [Z_\epsilon]+[Z_{\epsilon+e_j}]=m^3h^3 .
\]
Addition of labels is binary. The smaller intersection of the two branches is relevant to the singular geometry, even though it contributes no new component to this top-dimensional cycle sum. This is a cycle identity, distinct from a point-count inclusion/exclusion formula.

Put $Z_-=Z_{0001}$ and $\gamma_m=[Z_+]-[Z_-]$. Moving along edges of the four-cube gives
\[
 \boxed{2[Z_\epsilon]=m^3h^3+(-1)^{|\epsilon|}\gamma_m.}
\]
The class $\gamma_m$ is primitive. Its intersection with $h^3$ vanishes by equal degrees, and the complementary degree eight cohomology is generated over $\mathbb Q$ by $h^4$ by Lefschetz and duality. There is a direct check of nonvanishing. The opposite vertex $1111$ has the same class as $0000$ and their supports are disjoint, since all eight simultaneous equations force all projective coordinates to vanish. Thus $[Z_+]^2=0$ in top degree. Using $\int_{X_m}h^6=2m$ gives
\[
       \int_{X_m}\gamma_m^2=-2m^7,\qquad
       \int_{X_m}[Z_+]\gamma_m=-m^7.
\]

**Decision experiment.** Take the uniform law on the eight even labels and the uniform law on the eight odd labels. Every proper coordinate marginal agrees. Their average classes differ by exactly $\gamma_m$. All additive observations of the labels formed from functions on at most three coordinates agree, since each such function integrates against a common marginal. The single four-way parity separates them. On the geometry side, intersection with $Z_+$ already separates the two mean classes. This gives a sharp arity statement for the specified marginal observer, together with a geometric reading of arity one in the cycle description.

A second arithmetic check is available on the Fermat family. The class $\gamma_m/2=[Z_+]-(m^3/2)h^3$ is integral for even $m$. For odd $m$ its pairing with any one of the degree-one three-planes is half-integral. This proves the exact test for division by two, without deciding divisibility by higher integers.

| $m$ | Degree of $X_m$ | Planes per branch choice | $\int\gamma_m^2$ | $\gamma_m/2$ integral |
|---:|---:|---:|---:|---|
| 1 | 2 | 1 | −2 | No |
| 2 | 4 | 16 | −256 | Yes |
| 3 | 6 | 81 | −4374 | No |

A useful physical intervention multiplies one coordinate by a primitive $2m$th root of unity. It preserves $F_m$ and swaps one branch pair, negating the primitive class. In the residue calculation the monomial and the projective volume form together contribute the sign. Dropping the volume factor gives an incorrect prediction. This is a controlled instance of roots, marking and homology determining one another under a specified action.

### 2.4 Change the polynomial chart and predict what survives

There is a useful extension of the derivative calculation. Replace the powers by any eight homogeneous polynomials $G_0,\dots,G_7$ of the same positive degree $m$ with no common projective zero. Assume that $X=\{\sum G_j^2=0\}$ is smooth. The graded Clifford relations imply
\[
  \operatorname{str}\left(\prod_{a=0}^7\partial_{x_a}D(G)\right)
       =-16\det\operatorname{Jac}(G).
\]
Indeed a repeated Clifford index reduces the word to even length below eight. Conjugate by an unused odd generator. This preserves that even word and negates its supertrace, proving vanishing. The surviving permutations give the determinant. Pairing $G_{2j}\pm iG_{2j+1}$ independently gives the opposite Jacobian determinant as before. The map $[x]\mapsto[G(x)]$ is finite since it pulls back the hyperplane line bundle to an ample bundle. The linear branch configurations on the quadric pull back with the expected dimensions. In the presence of ramification retain scheme multiplicities. Only the diagonal example above used an explicit decomposition into $m^4$ planes.

**Test the limitation immediately.** For quartics in eight variables the parameter space of eight quadrics has dimension $8\binom{9}{7}=288$, while the vector space of quartics has dimension $\binom{11}{7}=330$. Thus most quartics cannot have this eight-square presentation. This dimension bound limits the construction. It says nothing about algebraicity of Hodge classes on an excluded quartic.

Another failure to test is whether nonassociativity is essential. The trace derivation only used a graded Clifford representation. Repeat it with an equivalent representation built from exterior multiplication and contraction, and with an orientation reversal. Ask whether retaining the octonionic product, the unit, or triality gives an extra prediction about which algebraic cycles are reachable. Agreement of the two Clifford implementations alone provides no evidence for an extra octonionic invariant.

## 3. The proof target with the best chance of concentrating the search

### 3.1 Reduce the support by one dimension

For a smooth projective $X$ define geometric coniveau at least $c$ by the existence of a closed algebraic $Z\subset X$ of codimension at least $c$ such that
\[
                 \alpha|_{X\setminus Z}=0.
\]
Write $N^c$ for this filtration. For rational classes on smooth projective varieties this equals strong coniveau, which uses pushforwards from smooth varieties of dimension at most $n-c$. The distinction and the dependence on properness and coefficients are reviewed in [Benoist and Ottem, introduction](https://arxiv.org/pdf/2003.02199#page=1).

For degree $2p$ a support of codimension at least $p$ gives algebraicity by this description, since only degree-zero source classes can contribute. Conversely an algebraic representative supplies such a support. More interesting for discovery is the following smaller-looking statement.

> For every smooth complex projective variety and every positive-codimension rational Hodge class, find a proper algebraic support, allowing codimension one.

This statement, with the full quantifiers, is equivalent to rational Hodge. Here is the induction.

1. For a supporting subset of positive codimension, use the rational strong-coniveau description to write the class as a sum of proper pushforwards from smooth projective sources $Y_j$. If $\dim Y_j=n-c_j$, the source degrees are $2p-2c_j$, with $c_j\ge1$. Terms of negative degree vanish.
2. After the appropriate Tate twists the sum of pushforwards is a morphism of polarizable rational pure Hodge structures. The image admits a rational Hodge section by taking a polarized complement to the kernel. A rational class of type $(p,p)$ therefore has a lift consisting of rational classes of types $(p-c_j,p-c_j)$. A generic rational preimage need not have these types.
3. Apply the statement inductively to these classes. At degree zero use components. At codimension one use the Lefschetz $(1,1)$ theorem. Push the resulting rational cycles forward.

In particular, for a rational $(2,2)$ class a single algebraic divisor support suffices. Components of support of codimension two already contribute cycles directly. This offers a concrete target on a fourfold. The hard step is proving that suitable supports exist for an arbitrary rational Hodge class. Rephrasing the quantifiers does not supply that proof. See also [Voisin on Hodge structures, Lefschetz and coniveau](https://cmsa.fas.harvard.edu/media/Voisin_HSTAVharvardrevision.pdf).

### 3.2 A geometric prediction that rules out a tempting shortcut

Let $X$ be a smooth projective fourfold or sixfold and let $\alpha$ be a nonzero primitive middle class for the hyperplane polarization. A smooth divisor $D$ in $|kh|$, $k>0$, cannot support it. For $n=\dim X$, the Gysin sequence would place $\alpha$ in the image of $H^{n-2}(D)\to H^n(X)$. Weak Lefschetz identifies $H^{n-2}(D)$ with the restrictions from $X$. By the projection formula the image is $h H^{n-2}(X)$ over $\mathbb Q$. This has zero intersection with the primitive middle summand by Lefschetz decomposition.

This is a reason to search singular or reducible hyperplane sections. On $X_m$ the support $f_0=0$ contains both $Z_+$ and $Z_-$. Each linear factor gives a hyperplane $x_0=\lambda x_1$, $\lambda^m=-i$. Substitution cancels the first two powers, leaving a cone over the degree-$2m$ Fermat fourfold on the other six coordinates. The vertex is singular. Blowing up that vertex gives a projective-line bundle over the fourfold. This is a concrete place to test the dimension reduction above. Reconstruct the two residual cycles downstairs, lift them along the ruling, then push them to $X_m$ with multiplicities. Compare with a generic smooth hyperplane section of exactly the same degree.

The comparison predicts where the extra information must reside. A count of degrees or of equations alone cannot distinguish the two sections. Their links, relative cohomology and allowable Gysin images can.

## 4. Green's theorem, currents and polynomial roots

The local bridge is rigorous. In one complex variable a small oriented circle reads the multiplicity of a zero by $\frac{1}{2\pi i}\int df/f$. More generally, with the convention $dd^c=(i/\pi)\partial\bar\partial$, the Poincaré–Lelong identity reads
\[
               dd^c\log |f|=[\operatorname{div}f]
\]
for a nonzero local holomorphic function. For a section of a Hermitian line bundle include the curvature term, giving $dd^c\log\|s\|=[\operatorname{div}s]-c_1(L,\|\cdot\|)$. See [Demailly, Lelong–Poincaré equation and first Chern class](https://people.math.harvard.edu/~demarco/Math274/Demailly_ComplexAnalyticDiffGeom.pdf#page=271).

Thus zeros and multiplicities can be recovered as currents. A principal divisor is globally cohomologically trivial. The curvature and transition functions explain why a local zero count must be supplemented before it becomes global geometry.

The existing [Green measurement work](../campaign59_spiralgreen.md) showed that a change in chart or a displaced receiver can mimic a change in geometry. Its actual measurements concern thresholds, scale and harmonic modes. The proposed use of currents and residues is a new extension. Carry over the discipline of transporting both object and measurement when comparing charts.

For a fixed closed representative $\omega$ of $\alpha$, seek a proper algebraic $Z$ and a primitive $\eta$ on $U=X\setminus Z$ with $d\eta=\omega|_U$. Such an exactness certificate over $\mathbb C$ suffices for vanishing of the rational restriction by extension of scalars. A cover requires higher overlap data. Individual local primitives always exist on small balls. Their existence alone cannot detect support.

**First boundary experiments**

1. On a projective curve, compare roots, repeated roots, winding, curvature and the boundary of a punctured chart. Preserve the points at infinity. Move roots around a collision and compare a labelled braid with its unlabelled divisor.
2. On the cone sections of §3.2, compare tubes around the singular stratum with a nearby smooth section. Compute oriented boundary periods, the maps in the relative cohomology sequence and the Gysin images. Check that the signed primitive class is detected with the predicted sign and that the aggregate loses it.
3. Move a branch through a degeneration. Use the [historical cut-pole and Picard–Fuchs calculation](README.md#historical-sources) and [the actual tubular and overlap construction](README.md#historical-sources) as precedents. Include the derivative of the moving chain as well as that of the form. A boundary term omitted during differentiation can create a false invariant.
4. For a prescribed singular support, try a current with controlled algebraic or logarithmic singularities. Require proper intersections or an explicit regularization before multiplying currents. A harmonic solution or a singularity of an arbitrary analytic potential need not be supported on an algebraic subset.

For the longer route, compare these experiments to [Brosnan, Fang, Nie and Pearlstein on singular admissible normal functions](https://arxiv.org/abs/0711.0964). Their theorem concerns the specific Griffiths–Green formulation equivalent to Hodge. The Green in that name and the planar Green theorem are historically distinct. The promising common question is which degeneration makes a previously hidden class acquire a detectable boundary obstruction. A nonzero numerical boundary signal alone does not establish a singularity of the required normal function.

## 5. Cobordism as a test of inclusion/exclusion

In an algebraic double-point degeneration with smooth general fibre $Y_t$ and special fibre $A\cup B$ meeting transversally along $D$, the relation over a common target $X$ has the form
\[
 [Y_t\to X]=[A\to X]+[B\to X]
        -[\mathbb P_D(\mathcal O_D\oplus N_{D/A})\to X].
\]
The projective bundle can equivalently be described using the opposite normal line. The correction retains the dimension of the original fibre. [Levine and Pandharipande](https://arxiv.org/pdf/math/0605196#page=3) prove the equivalence of double-point cobordism and algebraic cobordism in their setting.

This provides a precise test for the project's object-per-dimension and inclusion/exclusion studies. Record the normal line and the map to the target along with the incidence diagram. Compare the same degeneration as a set, a chain, a Chow cycle, a cohomology class and an algebraic cobordism class. For example, the projective bundle maps through the lower-dimensional $D$, so its ordinary top-dimensional Chow pushforward along that map is zero. Its cobordism contribution can survive. This predicts a particular loss of information on changing the observation.

Try two legal orders of degeneration on three components. Check all double intersections and the triple intersection, record excess terms, then compare the results after changing one bracketing. At four components test the five bracketings around the associahedral pentagon. Prove that the required smoothings exist for each move before pricing an intermediate. A combinatorial union alone supplies no degeneration. Topological bordism permits maps without algebraic provenance, and algebraic cobordism starts with such provenance. Neither observation alone proves the algebraicity of an arbitrary Hodge class.

## 6. What the two projects already contribute

These are prior project results or source reports, with their original hypotheses. They are the controls for a new campaign. They have not all been recomputed in this side conversation.

### Historical geometry to reopen

* [Theory 123](README.md#historical-sources) found a degree-seven example whose differentiated data look different while its cycle and residue split into previously available plane contributions. Use it to reject claims of novelty based solely on a new tangent rank.
* [Theory 125](README.md#historical-sources) separated the carrier, rational class, actual cycle, equality of classes, deformation and descent obligations. Retain the last two when a family or field claim is made. For the absolute rational conjecture on a fixed complex target, the key obligations are the cycle and class equality.
* [Theory 146](README.md#historical-sources) posed the inverse problem from a Jacobian target to sheaves and periodic resolutions. Its [two-by-two split quadric](README.md#historical-sources) supplies a sign control. [Theory 147](README.md#historical-sources) emphasizes checking the degree and algebraic source of a regulator before comparing it with a cycle class.
* [Theory 150's Fermat coefficient lattice as revisited in XIII](../campaign13_labels.md) has identical column Gram matrices before and after restoring direction labels. At seven the ranks are 1 and 36 and the relative lattice index is $7^{180}$. A metric equality can hide arithmetic loss. This is a useful diagnostic for period tables, with a separate obligation to identify which lattice a target carries.
* [Theory 347](README.md#historical-sources) constructed an actual CM product surface, rational Hodge maps and algebraic divisor kernels over the indicated complex model. Its switch permutes two types. The broader existence question survives the example.

### Developments in the Strassen campaigns

| Result | What it contributes to an inverse search |
|---|---|
| [LIV CM sector](../campaign54_hodge.md#a-sharp-algebraic-readback-price-on-the-actual-cm-target) | On the specified rank-two sector of $C^{2p}$ for $C:y^2=x^3-x$, integral algebraic generators saturate their span, while all integral algebraic probes together read exactly $2^p\mathbb Z^2$. Probing only with the two generators costs $2^{2p-1}$. |
| [LIV non-permutation switch](../campaign54_cm.md) | Over the CM field $\mathbb Q(i,\sqrt2)$ the construction gives four saturated coefficient classes. The least algebraic round trip costs 8 using direct synthesis and 32 using the specified unscaled surface generators. Its conjugate signs still admit cancelling pairs. The product-of-curves argument explains why a switch admitting no such partition needs a different construction in that setup. |
| [LIV primitive and matching calculation](../campaign54_hodge.md#correcting-the-primitive-identification) | On $(\mathbb P^1)^{2p}$ with equal areas the middle primitive kernel is unsigned deletion. Noncrossing products of differences give an integral basis of rank $\binom{2p}p-\binom{2p}{p-1}$. A generic zero-sum condition gives the wrong dimension. Product cycles also realize the loop-polynomial comparison with Temperley–Lieb geometry. |
| [Digits and Collatz](../campaign54_bridge.md) | On the 20 weight-three words of length six, two positive laws differing along a primitive contrast agree on every pair marginal and all six initial cyclic mean offsets. A single adjacent swap reveals a difference of $6/5$. The optimal informed code costs $116/80$ versus $120/80$ for the common minimax code. Compare the sharp four-bit branch test in §2.3. |
| [Arithmetic cohomology](../campaign54_cohomology.md) | Four-branch profiles with identical pair contacts and prices still give 30 different images on the reported 3,750 normalized labellings. Use actual overlaps and forward continuation tests when trying to glue local cycles. |
| [LV–LVII label transport](../campaign57_jointlifts.md) | An independently moving label, a jointly chosen turn and a cycle that must remain in a specified sector impose different requirements. Recover the class after a loop and the actual chosen representatives in separate tests. |
| [LVII metric comparison](../campaign57_horizons.md#twenty-coordinates-integer-recovery-and-orthogonal-projection) | The same twenty coordinates have saturated coordinate observations and a joint orthogonal-projection multiplier 60 under the specified metric. Two seven-edge supports of the same primitive dimension cost two and five. Vary polarization while retaining integral coordinates. |
| [LVII K3 graph](../lvii_pilot/gln/k3graph.md) and [marked rotations](../lvii_pilot/gln/k3lattice.md) | From the historical equations came an explicit isomorphism for the particular K3 models with a field-of-definition calculation. The rational invariant ranks for two marked rotations are 14 and 10. The integral sums $1+\tau+\tau^2$ have ranks four and six modulo three on full second cohomology. Keep the marking when comparing projectors. |
| [LIX general lift criterion](../campaign59_middle.md#a-criterion-for-arbitrary-lifts) | The same unsigned deletion kernel supplies integral algebraic representatives on the specified elliptic product sector. An integer-valued Walsh table with prescribed orbit sums prices a common lift. On eight legs the price is 128, compared with 256 for the best single pairing. A sum of realizations can outperform every single pairing. |
| [LX nonlinear translation](../campaign60_horizons_integral.md) and [graded reassociation](../campaign60_horizons_cyclic.md) | In the stated three-bit family, 64 of 128 systems defeat every linear choice through the allowed affine spaces. All 128 attain the base price with nonlinear translations. The quadratic correction's polar gives the octonionic reassociation sign on all 512 basis triples, with 168 disagreements. |
| [LX Jones sections](../campaign60_sections.md) and [control ideals](../campaign60_pencil.md) | Three answers can first fail together while every pair is legal. The two-generator derived comparison detects mixed terms on private axes. Use these as counterexamples to relying on pairwise compatibility or undeformed ranks alone. |

The octonion connection in LX was exact for the indicated binary labels. For $X(z)=(z_2z_3,z_1z_3,z_1z_2)$ one has
\[
 r\cdot\bigl(X(u+v)+X(u)+X(v)\bigr)=\det(r,u,v)
     =[(e_re_u)e_v\ne e_r(e_ue_v)]
       \quad\text{over }\mathbb F_2 .
\]
This is a different mechanism from the characteristic-zero Clifford calculation in §2. To connect them, exhibit a map preserving the relevant class or obstruction through the coefficient change. Reducing the scalar $16$ modulo two destroys it. Any divided normalization must have an explicit integral domain and proof of divisibility.

### Native operands still missing from the checked trees

[Theories 440](README.md#historical-sources), [441](README.md#historical-sources) and [442](README.md#historical-sources) report more ambitious results. The local syntheses and [44202 evidence manifest](README.md#historical-sources) are accessible. The cited campaign-code directories were absent from both local project roots checked in this conversation. File names and digests alone do not reproduce the results. Reuse the [LIV inventory and exact checklist](../campaign54_hodge.md#what-is-still-gated-by-source-material).

* **442, Fermat octic.** Recover the actual rank-37 basis, normalized Pham periods, an actual degree-one plane and the cycle recipes. Test $b_{000}/2$ and $h^2/2$ against the full ambient lattice. The family of §2 at $m=4$ is an octic **sixfold**. It is not a replay of the historical rank-37 test in degree four.
* **441, fixed lattices.** Reconstruct the two rank-344 presentations with reported fixed ranks 35 and 43 and orbit quotients $0$ and $\mathbb Z/2\oplus\mathbb Z/8$. Identify the obstructing functional and the field of each proposed extra generator. A defect of one generating list does not exclude other algebraic cycles.
* **440, continuation.** Check the two factors 64 separately in the reported pointwise bound 4096 and the continuing sector's 128 recipe. Keep the pointwise rank-24 result, local rank-16 order-four sector and actual extension over a base distinct. The independent K3 graph work has different inputs.

## 7. Recommended campaign sequence

Give **discovering the geometry that forces a representation** and **maintaining a representation under successive decisions** equal standing. Preserve the existing recurring assignments. The following comparisons can serve as shared experiments across them.

### A. Reconstruct the primitive class from independent inputs

1. Freeze the orientation, basis, grading, projective form, Betti comparison and costs before computing. Start with $m=1,2,3$ in §2. Use the scalar equations and the matrix table in independent implementations.
2. Enumerate the 16 branch choices, verify the adjacent sums and disjoint opposite pairs, and recover the primitive direction from the ordered derivative trace. Blind the choice of branch and compare proper marginals, parity, degree and geometric intersections. Report whether a single actual cycle can recover the class, its sign and its integral scale separately.
3. Substitute a nondiagonal homogeneous $G$ satisfying §2.4. Vary its orientation and the chart, then hide one. Demand the same class from the two computations. For a held-out negative control, use an example outside the proposed family or an explicit failure of one specified construction. A parameter count alone does not exclude a named polynomial.
4. Send the predicted sign back to the original circuit. A correct full matrix multiplication computes the same polynomial product regardless of gadget. Vary the available intermediate blocks and ask which bracketing still exposes the graded result at the required date. Use ordinary trace and isolated commuting substitutions as controls.

### B. Search for a support before seeing the cycle

Give the search only the rational target class, its normalized periods and the ambient equations. Withhold the defining branch list. Predict a singular supporting section from residues, multiplication annihilators in the Jacobian ring, or degeneration data. Test the restriction of the class to its complement. Resolve the proposed section and reconstruct a lower-dimensional source class with its type and rational structure. Verify the pushforward against a full separating family of cohomology probes.

For $X_m$ compare the cone with the smooth-section obstruction in §3.2. Then run the same procedure against a different fourfold target. Record how much geometry the successful search was supplied in advance. A hidden label can be recovered cheaply if the codebook already contains the desired cycle. Discovery of that codebook is a separate achievement.

### C. Leave the complete-intersection family

Use [Theory 146's Fermat fourfold target](README.md#historical-sources) of degree 33. The exceptional character is $(19,7,13,10,28,22)$ with Jacobian monomial exponents $(18,6,12,9,27,21)$ of total degree 93. Check the full rational character orbit. A single complex eigendirection does not provide a rational cycle. The odd degree and fourfold dimension already exclude a literal reuse of the eight-square ansatz.

The [historical scroll route](README.md#historical-sources) uses the cubic coefficient $y_0y_4y_5$, an algebraic scroll and a rational Shioda map. Preserve the [pullback scalar](README.md#historical-sources), resolve the map or give a correspondence and test its pushforward. Separate the [tested complete-intersection failure](README.md#historical-sources) from an unrestricted exclusion of all Koszul presentations. Use the case as a known benchmark for discovering a different type of support. The source paper reports a solution for this target.

For the next CM example choose signs with no common cancelling partition across conjugates. Attempt a geometric realization of a sum of lifts inspired by LIX and LX. The first requirement is an actual surface, sheaf or correspondence with verified rational maps. A successful binary lookup table alone cannot supply the source variety.

### D. Repeated movement and gluing

Ask whether one geometric representative can survive two requested chart changes, a loop and a degeneration. Compare a separately optimal representative at each date with one transported choice. Test the same class through two different orders of resolving branch overlaps. Record which local readings agree, where a higher overlap first matters, and which extra oriented or arithmetic measurement repairs the discrepancy. Return any repair rule to the earlier digits, incidence, knot and matmul experiments with their original legal operations.

Polynomial irreducibility, geometric components, indecomposable endomorphism modules, primitive cohomology and arithmetic irreducibility each have their own operations. Use them as competing hypotheses about what an observer can split. A common numerical rank or an analogy with prime behavior cannot establish an identification. Keep the integer geometry comparison at the level of marked incidence, ordering, multiplicity and changed observers until a map with a proved invariant is available.

## 8. Minimal independent replay and evidence standard

The following Python check reads the table convention from the existing repository. It uses no numerical tolerances or generated archives. Run from the Strassen repository root with Python 3 and the standard library. The direct computation uses signed permutations of the 16 graded basis vectors. It checks the ordered supertrace, the repeated-index control for adjacent equal factors, the parity marginals and the sample arithmetic. The geometric claims rely on the arguments above.

```python
from collections import Counter
from itertools import combinations, product
from pathlib import Path

source = Path("composition/sixty/lieorders.py").read_text()
definition = source[source.index("def sign("):source.index("def cd(")]
namespace = {}
exec(definition, namespace)
sign = namespace["sign"]


def left(i, v):
    s, j = v
    return s * sign(i, j, 8), i ^ j


def word(indices, j):
    v = (1, j)
    for i in reversed(indices):
        v = left(i, v)
    return v


hits = 0
for i, j, k in product(range(1, 8), range(1, 8), range(8)):
    a = word((i, j), k)
    b = word((j, i), k)
    expected = (-1, k) if i == j else (-b[0], b[1])
    assert a == expected
    hits += 1
assert hits == 392
assert all(word(range(1, 8), j) == (-1, j) for j in range(8))


def traces(indices):
    ordinary = graded = 0
    for block, j in product(range(2), range(8)):
        s, k, b = 1, j, block
        for i in reversed(indices):
            if i:
                s, k = left(i, (s, k))
                if b == 0:
                    s = -s
            b = 1 - b
        if (b, k) == (block, j):
            ordinary += s
            graded += (-1)**block * s
    return ordinary, graded


assert traces(range(8)) == (0, -16)
assert traces([1, 0, 2, 3, 4, 5, 6, 7]) == (0, 16)
assert traces([0, 0, 2, 3, 4, 5, 6, 7])[1] == 0
labels = list(product(range(2), repeat=4))
for length in range(4):
    for sites in combinations(range(4), length):
        marginals = [
            Counter(tuple(w[j] for j in sites)
                    for w in labels if sum(w) % 2 == parity)
            for parity in (0, 1)
        ]
        assert marginals[0] == marginals[1]

for m, square in [(1, -2), (2, -256), (3, -4374)]:
    assert 8 * (m - 1) == 4 * (2 * m - 2)
    assert m - 1 < 2 * m - 1
    assert -4 * m**3 * m**4 + (m**3)**2 * (2*m) == square
print("392 Clifford cases, orientation, traces, proper marginals and sample arithmetic passed")
```

**What would count as progress.** For each new example name the target, available context, candidate support, class construction, independent verifier and first failed transfer. Distinguish a known target rediscovered with less supplied information from a genuinely new realization. Preserve the worst counterexample when a restricted family fails. Record omitted source operands, unresolved normalizations and any unverified geometric step in the campaign's final disclosure.

**Most revealing next test.** Hide the branch decomposition of the Fermat example, recover a singular supporting divisor from the class, and use the recovered divisor to construct the signed class upstairs. Then try the same procedure with the degree-33 example while withholding the scroll. The first experiment checks the mechanism. The second asks whether it can find geometry beyond the form of its starting example.
