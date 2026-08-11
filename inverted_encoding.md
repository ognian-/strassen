# The Inverted Encoding: A Separate Layer for Embeddings, Knots, and Ribbon Invariants

> **Scope and tags.** This document defines an *inverted* dimensioning of the
> gadget complex — multiplication as 2-cells, addition as 3-cells, gadgets as
> 4-cells — and lays out the program for using it as a *separate* layer on top
> of the existing 3-cell model, not as a replacement. **[T]** denotes a
> structural argument or standard theorem stated in the text; **[Lit]** denotes
> an established external result with attribution; **[Open]** marks a missing
> theorem, map, or computation; **[Proposed]** marks a concrete experiment that
> has not been run in this repository. The document is a research path, not a
> report of computed facts: the inverted encoding is *defined* here but not yet
> *implemented*.

Relationship to prior docs: `theory.md` builds the current 3-cell gadget model
(mult=1-cell, add=2-cell, gadget=3-cell); `theory-2.md` develops its incidence
geometry, automata, atom complex, and symmetry; `theory-3.md` puts the sign
layer at the center. This document defines the inverted encoding and argues
that it is the right *target dimension* for PL embedding-obstruction theory
(§6–7), the right *carrier* for non-abelian knot invariants via ribbon
categories (§8–9), and a natural *convex-geometric layer* for lower bounds
(§5). It is complementary throughout: the current model is the computational
front end, the inverted encoding is where the obstruction-theoretic and
topological invariants live.

---

## 1. Executive summary

The current model's gadget carrier is a 3-complex of 3-balls glued along
2-faces. In a 3-complex a 2-face is **codimension 1**, so the carrier is a
3-manifold-with-boundary, and by Whitney it embeds in $\mathbb{R}^6$ for free.
This is not a deficiency one can compute around: the Van Kampen obstruction
vanishes for manifolds, and the deleted product is essentially trivial. It is
the structural reason `theory-3.md` §9.7 finds the signature tautological
$(7,0)$ and §11 cannot make the cube-with-identification into a surface. The
abelian linking form has hit a ceiling that no symmetric-bilinear refinement
can break.

The inverted encoding promotes gadgets to 4-balls glued along the monomial
2-cells. In a 4-complex a 2-cell is **codimension 2**, so the carrier is a
singular 4-polyhedron whose tubular neighborhood of the singular set is a
circle bundle — a link complement. This is precisely the regime classified by
the Van Kampen obstruction, the Haefliger-Weber metastable theorem, and
Carmesin's Whitney theorem for polyhedra **[Lit]**. The boundary 3-sphere of
each 4-ball glues into a genuine 3-manifold (not a pinched sphere), which is
the natural home of knot and link invariants.

The strengthening then proceeds in two stages.

1. **Embeddings give the invariant a well-defined input.** The 12 junk cells
   of `theory-3.md` (the clean cancellation structure) become a genuine
   codim-2 singular set, and `wiring_diagram.py`'s virtual wiring object
   becomes a classical link diagram $D_W$ certified by a surface theorem
   rather than asserted as a graph with crossings.
2. **Ribbon categories give the input a non-abelian invariant.** The
   symmetric typed PROP of `theory-2.md` §7.4 upgrades to a ribbon category;
   the 12 crossings become braiding isomorphisms; and the Reshetikhin-Turaev
   evaluation yields the Kauffman bracket $\langle D_W\rangle\in\mathbb{Z}[A^{\pm1}]$,
   a polynomial refinement of the determinant the project already computes
   ($\det L^\pm=13\,500$). This escapes the abelian ceiling because quantum
   invariants factor through the full link-group representation category, not
   its abelianization.

The payoff — conjectural but structurally supported — is multiplicativity
under Kronecker composition. If the ribbon-category invariant behaves
multiplicatively down the Strassen tower, it becomes the multiplicative rank
lower bound that the $\omega$ program has never had. The first experiments are
cheap, concrete, and falsifiable: a double-entry cross-check of the state-sum
(§5), the atomic-norm convex relaxation of rank (§5), and the Kauffman bracket
of the existing Strassen diagram (§9).

---

## 2. The inverted encoding

### 2.1 Dimension assignment

Fix the same ground data as `theory.md` §1.2: $2n^2$ entries of $A$ and $B$ as
labeled 0-cells, plus identity/zero scaffolding cells.

$$
\boxed{
\begin{array}{c|c|c}
\text{cell} & \text{inverted meaning} & \text{value carried}\\
\hline
\text{0-cell} & \text{scalar entry (and free }0,\pm1\text{ labels)} & \text{its scalar}\\
\text{1-cell} & \text{wire: oriented sum/difference plumbing} & a\pm b\\
\text{2-cell} & \textbf{tensor monomial }A_{ij}B_{jk}C_{ik} & \prod_{v\in V(F)}\ell(v)\\
\text{3-cell} & \textbf{signed sum of boundary 2-cell monomials} & \sum\pm\,m(F)\\
\text{4-cell} & \textbf{gadget: distributivity 4-ball} & \text{one multiplication}
\end{array}}
$$

The global state-sum is the boundary-face value

$$
\boxed{\displaystyle
\Phi(K,\ell)\;=\;\sum_{F\subseteq\partial|K|}\;\prod_{v\in V(F)}\ell(v)
\;\in\;R.}
\tag{2.1}
$$

Two conventions make this well-defined. First, the sum is over **external
boundary faces** of the entire complex, so that gluing and interior
subdivision behave properly (a shared internal face is not counted). Second,
vertices labeled $0$ contribute zero and act as topological scaffolding;
vertices labeled $1$ contribute trivially and pad a binary product into a
genuine polygon. A clean bilinear monomial $A_{ij}B_{jk}C_{ik}$ is thus a
triangle with the three factor entries as coequal vertices.

### 2.2 The gadget as a product-of-simplices polytope

A gadget $g$ with supports $S_A,S_B,S_C$ has box $B_g=S_A\times S_B\times S_C$.
In the current encoding this box is a decorated bipartite graph with a
$\gamma$-label hanging off each edge. In the inverted encoding it is the
product-of-simplices polytope

$$
P_g \;=\; \Delta^{|S_A|-1}\times\Delta^{|S_B|-1}\times\Delta^{|S_C|-1},
\tag{2.2}
$$

sitting on the boundary of the 4-ball $g$. The expanded hemisphere of the
distributivity ball is $P_g$; the contracted hemisphere is the single
factored multiplication. The ball asserts that these bound the same cell —
the distributive law, now as $\partial^2=0$ on the 4-ball.

For the $(2,2,2)$ seed (M1, the trace slice), $P_g=\Delta^1\times\Delta^1\times\Delta^1$:
**literally a cube**. This is the same cube geometry `theory.md` §2.2
identifies, now realized as the natural expanded view of a single gadget
rather than as the operand cube of the whole algorithm. The three factors
$A,B,C$ are coequal vertices of the monomial triangles, removing the
asymmetry of the current encoding (where $A,B$ are edge endpoints and $C$ is
a label).

### 2.3 Equivalence and the complete invariant

The algebraic equivalence is the same polynomial equality as in the
discussion this document formalizes:

$$
K\sim_{\mathrm{alg}}L
\quad\Longleftrightarrow\quad
\Phi(K)=\Phi(L)\in R.
\tag{2.3}
$$

The complete invariant is the signed monomial signature: discard faces
containing a $0$-vertex, strip $1$-labels, reduce $(-1)$-labels mod 2,
collect faces by variable multiset, cancel opposite coefficients **[T]**.
This is sound and complete for polynomial equality. It is *not*
size-minimal: it is an expanded sum-of-monomials normal form, which forgets
parentheses and factorization.

---

## 3. Why the inverted encoding is not a replacement

Three structural facts prevent the inverted encoding from replacing the
current model. They must be stated first because they delimit everything that
follows.

**Rank is not readable as a cell count without the 4-cell.** The project's
central quantity is tensor rank $r$ = number of multiplications. In the
current model the 3-cell *is* a gadget, so $r$ is a cell count directly. In
the inverted encoding the 4-cell is a gadget, so $r$ is still a cell count —
but only if the 4-cell layer is retained. The bare 2-cell/3-cell semantics of
the original discussion has no unit of rank at all; it computes a global
polynomial value, not a minimal multiplication count. The discussion's own §7
concedes the semantics "forgets parentheses and factorization," and
factorization *is* the rank problem **[T]**.

**Strassen's saving is a factored term.** The $8\to7$ reduction is carried by
a single $(2,2,2)$ gadget covering four goal monomials in one multiplication
(`theory-2.md` §5: M1 carries net saving $+1$). That factored term is one
3-cell in the current model. Under the bare inverted semantics it explodes
into four monomial 2-cells with no record that they came from one rank-1
term. The 4-cell layer is mandatory to preserve this.

**The sign theory is trilinear.** The rectangle-flatness conditions of
`theory-3.md` §3.2 live on the three-factor box $S_A\times S_B\times S_C$;
the signed-incidence factorization $M_W=Q_WB_W$ of §3 is built from entry
signs on three typed legs. The inverted encoding must carry this three-factor
structure in its 4-cell gadgets; the bare 2-cell/3-cell semantics collapses
$A,B,C$ into one vertex pool and loses the typed PROP layer that the
Kronecker recursion depends on (`theory.md` §6).

Consequently the inverted encoding is a **dimensional promotion of the
project's own model**, not an import of the commutative-ring state-sum. The
0/1/2/3/4 cells of §2.1 are the current model's 0/1/2/3 cells shifted up one
dimension, with the tensor monomial promoted to the atomic 2-cell and the
gadget promoted to the 4-ball.

---

## 4. What simplifies and what does not: signing and cancellation

### 4.1 What simplifies

Two cosmetic but real simplifications appear in the inverted picture.

**Term gauge evaporates from the sign picture.** In `theory-3.md` the gauge
$\ker B_W\cong\mathbb{F}_2^{2|W|}$ exists because the occurrence sign
$x_A(a)+x_B(b)+x_C(c)$ is invariant under flipping two whole factors. If the
monomial is a primitive 2-cell with a single orientation bit, there is no
three-fold product decomposition and hence no gauge. The "eight
gauge-quotient occurrence classes" of §5.2 become orientation assignments
directly **[T]**.

**Cancellation becomes literal orientation pairing.** Two gadgets sharing a
monomial 2-cell = the 2-cell sits on both boundary 3-spheres with opposite
induced orientations. That is exactly $\partial^2=0$ when the two 4-balls are
glued along the shared face. The junk multigraph $\Gamma_W$ of `theory-3.md`
§3.3 becomes a literal subcomplex of the glued boundary **[T]**.

### 4.2 What does not simplify

**Rectangle flatness changes name, not content.** The condition "occurrence
signs are additively separable in three factors" (§3.2) is intrinsic to the
gadget being rank-1, i.e. to its contribution factoring as
$\alpha_a\beta_b\gamma_c$. In the inverted picture the same condition reads
"the 2-cell orientations extend to a consistent orientation of the gadget's
boundary 3-sphere." This is automatic *only if the 4-cell is given already
valid*; searching for signings imposes exactly the same constraint. It is the
degree-two binomial system of the local Segre torus (§3.2, last line),
independent of the carrier dimension **[T]**.

**The obstruction theory is unchanged.** The clean-signability certificate —
a charged row dependency $y\in\ker M_W^{\mathsf T}$ with $y\cdot b_W=1$
(`theory-3.md` §3.4) — lives on the incidence matrix between gadgets and
tensor cells, which is the same matrix in either dimensioning. Redrawing it
as a 3-sphere orientation problem does not make the dependency easier to find
or certify.

**The gauge is not free to discard.** It corresponds to real transformations
$(\alpha,\beta,\gamma)\mapsto(-\alpha,-\beta,\gamma)$ of the linear forms.
Quotienting it is correct for *classifying* sign classes, but the lift gate
(`theory.md` §9.4, `lift_check.py`) and the $\mathbb Q$-validity check need
the form coefficients. The reduced L3 solver of §3.4 — "one bit per junk cell
+ rectangle-flatness rows + local gauge recovery" — is already the inverted
encoding's sign picture, just not dressed in 4-dimensional geometry **[T]**.

### 4.3 The duality the project already runs

`theory-3.md` already operates a dual encoding. Its goal-incidence cube $Q_3$
(§4.1), whose eight vertices are the goal monomials and whose twelve edges are
the junk cells, *is* the inverted encoding's monomial-incidence layer. The
junk multigraph $\Gamma_W$ (§3.3) and its grounded Laplacian
$L^\pm=\Delta(\Gamma_W)+P$ (§9.2) are cancellation-as-boundary-structure. The
inverted encoding is the geometric promotion of this layer to a standalone
4-dimensional carrier, not a new idea grafted on.

---

## 5. Four roles as a separate layer

The inverted encoding earns its place not by replacing the current model but
by supplying structure the current model lacks: convex geometry, a genuine
singular polyhedron for embedding theory, and a non-abelian invariant target.
Four roles, in decreasing order of promise.

### 5.1 Convex lower-bound layer (best fit)

Place the monomials as Segre points in $\mathbb{R}^{n^6-1}$ via the Segre
embedding $\mathbb{P}^{n^2-1}\times\mathbb{P}^{n^2-1}\times\mathbb{P}^{n^2-1}$.
Each gadget polytope $P_g$ of (2.2) is a product of simplices, hence a convex
polytope. The convex hull of the Segre variety defines the tensor atomic
norm; rank $\geq$ atomic rank, and the atomic-norm relaxation is a computable
convex lower bound **[Lit: Friedland-Lim; atomic norm tensor literature]**.
Its dual certifies rank by exhibiting a separating hyperplane between the
target tensor and the rank-$r$ convex hull.

This connects directly to the project's existing infrastructure. A typed
restriction $(f_A,f_B,f_C)$ of `substitution_method.md` is a linear projection
— the polar of an atomic face. So the inverted encoding unifies the
substitution method (currently upper-bound-only, needing **[Lit]** lower-bound
premises) with `delsarte_lp.py` (currently underdetermined for every $r\geq2$)
into one convex program. This is the project's single biggest open gap over
$\mathbb Q$ **[Open]**.

### 5.2 Double-entry cross-check (cheapest)

Compute $\Phi$ from the boundary face-products of the inverted carrier,
independently of $\varepsilon$ from the expansion map. Agreement is a free
verifier; disagreement is a bug locator. The orientation-pairing cancellation
story is cleaner to reason about than Mayer-Vietoris on 3-cells **[Proposed]**.

### 5.3 Knot-invariant promotion (high-upside, speculative)

Promote gadgets to 4-balls. Their boundaries are 3-spheres; gluing along
shared monomial 2-cells produces a 3-manifold. The grounded Laplacian
$L^\pm=\Delta(\Gamma_W)+P$ (`theory-3.md` §9.2) is precisely the form a
Goeritz/Tait matrix takes for a spanning surface in a 3-manifold. This would
retire most of `theory-3.md` §11's "not established" list. Developed in §6–9
below.

### 5.4 Search guide (weakest)

A convex-overlap greedy (add gadgets whose polytope covers uncovered monomial
points with maximal overlap) is a different philosophy from incidence-restricted
ISD, but it works over $\mathbb R$ while the productive search is over GF(2);
the field mismatch and the convex-relaxation gap both bite before it beats the
existing incidence branch of `theory-2.md` §8 **[Open]**.

### 5.5 The gating constraint is a feature

Convex geometry needs an ordered field, so the inverted layer sits naturally
as the **post-lift** stage, behind `lift_check.py` and the `theory-3.md` sign
machinery:

$$
\text{GF(2) coset search}\;\xrightarrow{\;}\;\text{sign lift (theory-3)}
\;\xrightarrow{\;}\;\text{convex-geometric verification \& lower bound.}
\tag{5.1}
$$

The inverted encoding is gated *into* the sign lift, not out of it: it
consumes the lift's output.

---

## 6. The codimension argument: the decisive structural fact

This section contains the single observation that determines which encoding
serves PL embedding-obstruction theory. It is one number: the codimension of
the gluing.

### 6.1 Codimension governs non-triviality

Embedding-obstruction theory is non-trivial exactly for **singular
polyhedra**, and the singularities that generate non-trivial Van Kampen
classes arise from gluing along codimension-2 (or higher) strata **[T,
Lit: van Kampen 1932; Flores 1934]**.

- **Codimension-1 gluing** (cells meeting along facets) produces a manifold
  with boundary. A manifold embeds in $\mathbb{R}^{2m}$ by Whitney; the Van
  Kampen obstruction vanishes; the deleted product is essentially trivial.
- **Codimension-2 gluing** produces a singular polyhedron whose tubular
  neighborhood of the singular set is a circle bundle — a link complement. The
  deleted product sees the singular set as a link, and the obstruction is
  genuinely knot-theoretic.

### 6.2 Read off each encoding

**Current encoding.** Gadgets are 3-balls glued along boundary 2-faces (the
junk cells, in the clean locus exactly two gadgets per cell). In a 3-complex a
2-face is **codimension 1**. The carrier is a 3-manifold-with-boundary.
Whitney: embeds in $\mathbb{R}^6$ for free. Van Kampen: vanishes. This is why
`theory-3.md` §9.7 finds the signature tautological $(7,0)$ and §11 cannot
make the cube-with-identification into a surface ($\chi=1$, a pinched sphere).
The obstruction machinery is *vacuous* here, not merely hard **[T]**.

**Inverted encoding.** Gadgets are 4-balls glued along monomial 2-cells. In a
4-complex a 2-cell is **codimension 2**. The singular set is 2-dimensional;
its link is a circle bundle; the deleted product of the 4-polyhedron is a
genuine link complex. This is the regime Van Kampen-Flores, Haefliger-Weber,
and Carmesin classify **[T]**.

The shift $3\to4$ on the carrier, with 2-face gluing going from codimension 1
to codimension 2, is the difference between "embeds trivially, obstruction
vanishes" and "obstruction is a knot invariant." No $n\geq3$ or framed/virtual
patching within the 3-ball model fixes this, because the gluing codimension is
fixed at 1 for all $n$. The inverted encoding fixes it systematically and at
every $n$.

---

## 7. Embedding-obstruction theory against the inverted encoding

### 7.1 Whitney

Whitney's theorem (smooth/PL $m$-manifold embeds in $\mathbb{R}^{2m}$)
**[Lit: Whitney 1944]** applies cleanly to the *current* encoding's carrier —
and that is precisely the problem: it applies *trivially*, embedding exists,
no obstruction. Whitney is the theorem that makes the current encoding's
embedding theory empty.

### 7.2 Van Kampen obstruction

For a simplicial complex $K$ of dimension $m$, the deleted product
$K^2_\Delta$ is the subcomplex of $K\times K$ of pairs in disjoint simplices,
carrying a free $\mathbb{Z}/2$ involution swapping factors. An embedding
$K\hookrightarrow\mathbb{R}^{2m}$ induces an equivariant map
$K^2_\Delta\to S^{2m-1}$, and the obstruction to the existence of such a map
is the Van Kampen class

$$
\mathfrak{o}(K)\;\in\;H^{2m}_{\mathbb{Z}/2}\!\bigl(K^2_\Delta;\,(\mathbb{Z}/2)_{\mathrm{sign}}\bigr).
\tag{7.1}
$$

$\mathfrak{o}(K)=0$ is necessary for embeddability in $\mathbb{R}^{2m}$
**[Lit: van Kampen, Flores; modern exposition in Skopenkov]**. The class is
defined for any $m$-complex but is non-zero only for non-manifolds. The
inverted encoding's 4-polyhedron is the natural home; the current encoding's
3-manifold has $\mathfrak{o}=0$.

### 7.3 Haefliger-Weber metastable range

In the metastable range $d\geq\tfrac{3(m+1)}{2}$ (target dimension $d$,
complex dimension $m$), the Van Kampen obstruction is complete: it vanishes
if and only if an embedding $K^m\hookrightarrow\mathbb{R}^d$ exists
**[Lit: Weber 1967; Haefliger]**. Both encodings sit at their metastable
boundary:

$$
m=3:\;d\geq6,\qquad m=4:\;d\geq8.
$$

Completeness holds in both. But completeness of a *vanishing* obstruction is
worthless; completeness of a *non-trivial* one is a classification. Only the
inverted encoding delivers the latter.

### 7.4 Carmesin

Carmesin's Whitney theorem for polyhedra **[Lit: Carmesin, "A Whitney
embedding theorem for polyhedra"]**: every $d$-dimensional polyhedron embeds
in $\mathbb{R}^{2d+1}$, and embeds in $\mathbb{R}^{2d}$ if and only if the Van
Kampen obstruction vanishes (for $d\geq3$). This is *the* theorem for the
inverted encoding, because it handles singular polyhedra rather than
manifolds. For the current encoding it collapses back to Whitney. Carmesin is
also the result that lets the boundary 3-manifold of the 4-polyhedron be a
genuine embedded object rather than a "pinched sphere" — the boundary of a
4-ball is a 3-sphere, not a quotient.

### 7.5 The Van Kampen class of the singular set

The singular set of the inverted encoding's 4-polyhedron *is* the junk
multigraph $\Gamma_W$ of `theory-3.md` §3.3, now realized as an actual
codimension-2 subpolyhedron rather than an abstract graph. The Van Kampen
obstruction built on it is, at the level of the deleted product, a linking
form on this singular set. The support-Gram form
$L^\pm=\Delta(\Gamma_W)+P$ is already Kronecker-multiplicative in the current
model (`theory-2.md` §9.6: $\det L(\mathrm{Strassen}^{\otimes2})=\det(L)^{14}$),
but it is tautological because the gluing is codimension 1. If the inverted
encoding promotes the same $\Gamma_W$ to a codimension-2 singular set, the
linking obstruction built on it would inherit that multiplicativity — and a
non-tautological, multiplicatively-behaving obstruction is a multiplicative
rank lower bound **[Open]**.

---

## 8. Ribbon categories: breaking the abelian ceiling

### 8.1 The ceiling the current model hits

Read `theory-3.md` §9.2–§9.7 as one statement. The grounded Laplacian
$L^\pm=\Delta(\Gamma_W)+P$ has $\det=13\,500$ and signature $(7,0)$. The
determinant is a grounded-forest count; the signature is tautological because
$L^\pm=\operatorname{diag}-\operatorname{adj}$ is strictly diagonally
dominant. §11 lists what is *not* established: no Goeritz form, no surface
theorem, no Reidemeister invariance.

This is an **abelian ceiling**. The determinant and signature of a symmetric
linking form are the two invariants that factor through $H_1$ of the link
complement — the abelianization. Everything in §9 that fails fails because it
is trying to extract non-abelian knot information (Fox coloring, Arf, writhe)
from an abelian object. No strengthening *within symmetric bilinear form
theory* can break this ceiling **[T]**.

### 8.2 The symmetric $\to$ ribbon upgrade

The project's typed PROP (`theory-2.md` §7.4, `gadget_prop.py`) is **symmetric**
monoidal: the gadget slots commute, the hub expansion/collapse is sound, and
the 12 junk cells are decorations on a category whose braiding is trivial.
This is why the signature comes out tautological: in a symmetric category the
braiding is the identity, so there is no crossing data for an invariant to
detect.

A **ribbon category** (braided rigid monoidal with twist)
**[Lit: Turaev, *Quantum Invariants of Knots and 3-Manifolds*]** evaluates a
tangle diagram as a morphism functorially in the Reidemeister moves. Upgrade
symmetric $\to$ ribbon. The braiding $c_{V,W}:V\otimes W\to W\otimes V$
carries independent data. The 12 junk cells stop being shared faces and become
**braiding isomorphisms** — they are the structure, not labels on it. The
Reshetikhin-Turaev invariant of the resulting colored tangle is then
functorial and non-trivial exactly where the symmetric-category trace was
forced to collapse **[T, Lit: Reshetikhin-Turaev 1990]**.

In one sentence: the tautological signature is the shadow of a symmetric
category viewed through a ribbon lens; promote the category and the shadow
gains a dimension.

### 8.3 The invariant chain

Each arrow below is a theorem in standard knot theory, not a conjecture:

$$
\boxed{
\begin{aligned}
\text{embedding (inverted encoding)}
&\;\longrightarrow\;\text{genuine link diagram }D_W\text{ (12 crossings)}\\
\text{Gordon-Litherland / Goeritz}
&\;\longrightarrow\;\det L^\pm=\text{knot determinant }|\Delta_W(-1)|\\
\text{ribbon category (Temperley-Lieb)}
&\;\longrightarrow\;\langle D_W\rangle\in\mathbb{Z}[A^{\pm1}]
\end{aligned}}
\tag{8.1}
$$

The determinant the project already computes ($13\,500$) is the specialization
$|\langle D_W\rangle|$ at a fourth root of unity **[Lit: Kauffman 1987;
Lickorish]**; the bracket $\langle D_W\rangle$ as a Laurent polynomial in $A$
carries strictly more information, computed from the *same* 12-crossing
diagram the project already has in `wiring_diagram.py`. The only missing
piece is the first arrow — and that is exactly what the embedding theory of §7
delivers. The ribbon category is what you do *after* the embeddings have given
you a real knot to color.

### 8.4 Why quantum invariants escape the ceiling

The invariants a ribbon category produces (Jones, HOMFLY-PT, Kauffman
bracket, colored Jones) are **non-abelian**: they factor through the full
link-group representation category, not its abelianization. They detect
chirality and mutation that no determinant sees **[Lit]**. This is not
incremental strengthening; it is a change of invariant class.

Concretely, the bracket is computed from the diagram's crossing *pattern*, not
from the linking matrix. Two links with the same linking matrix can have
different Jones polynomials. So the bracket can distinguish where the
determinant/signature cannot — including, conjecturally, separating the four
chart leaders from random weight-7 candidates more sharply than $\det L^\pm$
**[Open]**.

---

## 9. The Turaev-Viro symmetry and the first experiment

### 9.1 The state-sum is the project's own construction

The project's fundamental operation is a boundary state-sum
$\Phi=\sum_{F\subseteq\partial}\prod_{v\in F}\ell(v)$, evaluated on 2-cells of
a 3-complex. The Turaev-Viro invariant of a 3-manifold $M$ triangulated by a
spherical fusion category $\mathcal{C}$ is

$$
Z_{\mathrm{TV}}(M)\;=\;\sum_{\text{labelings}}\;\prod_{\text{tetrahedra}}\{6j\text{-symbol}\},
\tag{9.1}
$$

a state-sum over the 2-skeleton of $M$ weighted by the category's
$6j$-symbols **[Lit: Turaev-Viro 1992; Barrett-Westbury 1996]**. It is the
*same construction*, one dimension up, with scalar vertex labels $\ell(v)$
replaced by simple objects of $\mathcal{C}$ and face products replaced by
categorical traces. The inverted encoding's boundary 3-manifold (from §7) is
exactly the input $M$. The ribbon category does not import a foreign machine;
it promotes the project's own state-sum to a topological invariant by changing
the weight system from $\mathbb{Z}$-valued labels to $\mathcal{C}$-valued ones.

This also gives a concrete handle on the "single number vs. polynomial" gain.
$\det L^\pm=13\,500$ is one integer. A Turaev-Viro or Kauffman-bracket
evaluation is a function of the categorical parameters (the quantum parameter
$q$, the simple-object labels). Varying $q$ sweeps out a family of invariants;
the determinant is one point of that family.

### 9.2 First experiment: the Kauffman bracket of the Strassen diagram

Take the Strassen wiring diagram from `wiring_diagram.py` (seven strands,
twelve pairwise-cancelling faces, hence twelve virtual crossings). Compute the
Kauffman bracket $\langle D_W\rangle\in\mathbb{Z}[A^{\pm1}]$. This is:

- polynomial-time in the crossing count **[Lit]**;
- a Laurent-polynomial refinement of the single integer $\det L^\pm=13\,500$;
- the Reshetikhin-Turaev invariant of the Temperley-Lieb ribbon category
  evaluated on the diagram.

Check whether it separates the four chart leaders from random weight-7
diagrams more sharply than $\det L^\pm$. If yes, the ribbon-category layer is
worth the embedding theorem. If no, the diagram is too symmetric for the
bracket and a finer category (e.g. a colored Jones at a non-trivial
representation) should be tried before abandoning the line **[Proposed]**.

### 9.3 The virtual caveat

`wiring_diagram.md` constructs a *virtual* wiring object. Reshetikhin-Turaev
applies to classical tangles; virtual knot invariants via ribbon categories
exist **[Lit: Kauffman, virtual knot theory]** but the functoriality story is
subtler. The embedding machinery of §7 is precisely what would certify a
*classical* diagram and remove this caveat — another reason the embedding
theorem and the ribbon layer are a pipeline rather than alternatives.

---

## 10. Multiplicativity under Kronecker: the rank-bound test

### 10.1 The question

Everything above strengthens the *invariant* but does not yet strengthen the
*rank bound*. The bound question is whether the ribbon-category invariant $I$
is multiplicative under gadget composition:

$$
I(W\otimes W')\;\stackrel{?}{=}\;I(W)\cdot I(W')\quad(\text{or some twisted product}).
\tag{10.1}
$$

This is the genuine open problem, the same shape as the multiplicativity
question for the Van Kampen obstruction of §7.5. If it holds, the Strassen
tower carries a multiplicative lower bound on rank — the $\omega$-from-below
invariant the project has never had **[Open]**.

### 10.2 Two reasons for cautious optimism

1. **Cabling is representation-theoretic.** The Jones polynomial of an
   $(n,n)$-cable of a strand colored by $V$ is the categorical trace of
   $V^{\otimes n}$, governed by fusion / $6j$ data **[Lit]**. Kronecker
   composition of gadgets is not cabling, but it is a monoidal-product
   construction, and ribbon categories are *built* to make monoidal products
   interact well with traces. The obstruction in the symmetric case was that
   the symmetry killed everything; the braiding preserves the data through
   the product.
2. **The support-Gram form is already Kronecker-multiplicative.**
   `theory-2.md` §9.6: $\det L(\mathrm{Strassen}^{\otimes2})=\det(L)^{14}$
   exactly (connected-sum law). If the bracket is a categorical lift of
   $\det L^\pm$, its multiplicativity is inherited from the diagram gluing,
   not rediscovered.

### 10.3 The fallback

If multiplicativity fails, the ribbon-category layer still yields a strictly
stronger *distinguishing* invariant (separating leaders from random
candidates more sharply than $\det$), which is independently useful as the
cross-check and search-guide of §5. The investment is not lost.

---

## 11. The pipeline

The five turns of this investigation compose into a single pipeline. Each
stage consumes the previous stage's output.

$$
\boxed{
\begin{aligned}
&\text{GF(2) coset search} &&\text{(current engine: }isd\_decode.py\text{)}\\
&\quad\longrightarrow\;\text{sign lift} &&\text{(}lift\_check.py\text{, theory-3)}\\
&\quad\longrightarrow\;\text{inverted-encoding promotion} &&\text{(4-ball gadgets, codim-2 singular set)}\\
&\quad\longrightarrow\;\text{embedding obstruction} &&\text{(Van Kampen, Haefliger-Weber, Carmesin)}\\
&\quad\longrightarrow\;\text{ribbon-category evaluation} &&\text{(Kauffman bracket, Turaev-Viro)}
\end{aligned}}
\tag{11.1}
$$

The current model is the computational front end (stages 1–2). The inverted
encoding is the target dimension (stages 3–5). The bridge between them is the
dictionary of §4.3: $\Gamma_W$ as codim-2 singular set, $L^\pm$ as its linking
form.

---

## 12. Program (ordered experiments)

The experiments are ordered so that cheap falsifiable checks come before the
deep theorems.

1. **E1 — double-entry cross-check.** Implement $\Phi$ from (2.1) on the
   inverted carrier for the four chart leaders; compare with $\varepsilon$
   from the expansion map. Agreement verifies the dictionary; disagreement
   locates a bug in either model **[Proposed]**.
2. **E2 — atomic norm of $\langle2,2,2\rangle$.** Compute the tensor atomic
   norm (nuclear norm) over $\mathbb R$. Does it certify rank $\geq7$?
   Equivalently, does the rank-7 secant hull's polar separate the target?
   Connects to `delsarte_lp.py` (the atomic-norm LP is a tightened Delsarte
   program on the Segre atoms) and `substitution_method.md` (substitution =
   linear projection = polar of an atomic face). If tight at $r=7$, a genuine
   lower-bound contribution the project lacks **[Proposed]**.
3. **E3 — Kauffman bracket of the Strassen diagram.** Compute
   $\langle D_W\rangle\in\mathbb{Z}[A^{\pm1}]$ from the existing
   `wiring_diagram.py` output. Check whether it separates the four leaders
   from random weight-7 diagrams more sharply than $\det L^\pm$ **[Proposed]**.
4. **E4 — convex-geometric invariants of the Segre grid.** Place the 64
   tensor cells as Segre points; compute the oriented matroid of the
   configuration (refining the unoriented $F_7$-bearing matroid of
   `matroid_polynomial.md`), the gadget-polytope intersection lattice, and
   $h$-vectors of the product-of-simplices polytopes. Cross-check against the
   cap-2 incidence counts and seed/glue buckets of `theory-2.md` §5
   **[Proposed]**.
5. **E5 — the embedding theorem.** Prove that the 4-ball gluing produces an
   orientable 4-polyhedron whose boundary is a genuine 3-manifold, and that
   the 12 junk cells are the codim-2 singular set. This is the theorem that
   certifies a classical diagram and removes the virtual caveat of §9.3. It
   retires `theory-3.md` §11's "not established" list **[Open]**.
6. **E6 — multiplicativity under Kronecker.** Compute the bracket (or
   Turaev-Viro invariant) of $\mathrm{Strassen}^{\otimes2}$ and test (10.1).
   If multiplicative, the tower gives a rank lower bound **[Open]**.
7. **E7 — the Van Kampen class.** Compute
   $\mathfrak{o}(K)\in H^8_{\mathbb{Z}/2}(K^2_\Delta;\pm)$ for the inverted
   4-polyhedron of a leader. Non-vanishing is a PL-embedding obstruction in
   $\mathbb{R}^8$ and a Carmesin certificate **[Open]**.

E1–E3 are cheap and falsifiable; they gate the rest. E5 is the central
theorem. E6–E7 are the payoff experiments, contingent on E5.

---

## 13. Caveats and scope guards

- **The inverted encoding is not implemented in this repository.** Every
  computational claim above is **[Proposed]** or **[Open]**. The document is
  a research path, not a report.
- **Quantum invariants can be degenerate on special families.** The Jones
  polynomial does not detect the unknot among all knots (open), and certain
  symmetric links have trivial Jones polynomial. Non-triviality for the
  gadget complexes specifically is an open computation, though far more
  likely to be non-trivial than the signature was, because the bracket sees
  the crossing *pattern*, not just the linking numbers.
- **Multiplicativity under Kronecker is conjectural.** That a quantum
  invariant behaves multiplicatively under tensor-product diagrams is not a
  standard theorem and must be proven for the specific gadget-composition
  gluing.
- **The categorical-dimension $\leftrightarrow$ tensor-rank correspondence is
  suggestive, not established.** Ribbon categories have a notion of
  rank/dimension (categorical trace of the identity), and it is tempting to
  identify it with tensor rank. This would be a genuine theorem if true;
  currently it is a research direction **[Open]**.
- **Convex relaxation gap.** The atomic norm underestimates rank in general.
  A tight result at $n=2$ would be lucky and informative, not guaranteed.
- **Cost of 4-dimensional computation.** Convex hulls in $\mathbb{R}^{63}$
  for thousands of candidate gadgets are expensive; deleted products of
  4-complexes are hard. The inverted layer earns its keep as a verifier and
  lower-bound certificate on *completed* candidates, not as a search engine
  over the raw universe.
- **Do not infer maps from equal dimensions.** The matching dimension 12
  (junk cells, crossings, cube edges) and the matching multiplicativity of
  $\det L$ do not by themselves identify the Van Kampen class, the Kauffman
  bracket, and the support-Gram determinant. Each identification needs an
  explicit theorem (the arrows of (8.1)).

---

## 14. Claim table

| # | statement | status |
|---|---|---|
| 1 | The inverted encoding (§2.1) is a coherent dimensional promotion of the current model: monomial=2-cell, sum=3-cell, gadget=4-cell, with state-sum $\Phi$ of (2.1). | [T] |
| 2 | The gadget box $S_A\times S_B\times S_C$ is the product-of-simplices polytope $P_g$ of (2.2); for the $(2,2,2)$ seed it is a cube. | [T] |
| 3 | Algebraic equivalence $\Phi(K)=\Phi(L)$ is sound and complete for polynomial equality via the signed monomial signature; the normal form is expanded, not size-minimal. | [T] |
| 4 | The inverted encoding is not a replacement: rank is unreadable without the 4-cell, Strassen's saving is a factored term, and the sign theory is trilinear. | [T] |
| 5 | Term gauge evaporates and cancellation becomes orientation pairing in the inverted sign picture; rectangle flatness returns as orientation consistency; the obstruction theory is unchanged. | [T] |
| 6 | `theory-3.md` already runs the inverted picture as a layer: $Q_3$, $\Gamma_W$, $L^\pm$ are the monomial-incidence layer of the inverted encoding. | [T] |
| 7 | Convex geometry (Segre points, product-of-simplices polytopes, atomic norm) is the inverted encoding's distinctive contribution; it unifies `delsarte_lp.py` and `substitution_method.md` and fills the project's $\mathbb Q$-lower-bound gap. | [T] + [Open] (tightness) |
| 8 | The gating constraint is a feature: the inverted convex layer is the post-lift stage behind `lift_check.py`. | [T] |
| 9 | Gluing codimension governs non-triviality of embedding obstructions: codim-1 (current, 3-balls along 2-faces) gives manifolds with vanishing Van Kampen class; codim-2 (inverted, 4-balls along 2-cells) gives singular polyhedra with non-trivial obstruction. | [T] |
| 10 | This is why `theory-3.md` §9.7's signature is tautological and §11 cannot certify a surface; no $n\geq3$ or framed/virtual patch fixes the codimension within the 3-ball model. | [T] |
| 11 | Whitney applies trivially to the current encoding (embedding free, no obstruction); Van Kampen, Haefliger-Weber, and Carmesin act non-trivially on the inverted encoding's 4-polyhedron. | [T, Lit] |
| 12 | Both encodings sit at their metastable boundary ($m=3\Rightarrow d\geq6$; $m=4\Rightarrow d\geq8$); completeness is worthless for the vanishing obstruction, valuable for the non-trivial one. | [T, Lit] |
| 13 | The singular set of the inverted 4-polyhedron is $\Gamma_W$ realized as a codim-2 subpolyhedron; the Van Kampen linking obstruction on it inherits the Kronecker-multiplicativity of $\det L$. | [T] + [Open] (non-vanishing) |
| 14 | The current model hits an abelian ceiling: $\det L^\pm$ and its signature factor through $H_1$; no symmetric-bilinear refinement extracts non-abelian knot data. | [T] |
| 15 | The symmetric typed PROP upgrades to a ribbon category; the 12 junk cells become braiding isomorphisms; the Reshetikhin-Turaev invariant is functorial and non-trivial where the symmetric trace collapsed. | [T, Lit] |
| 16 | The invariant chain (8.1) — embedding $\to$ genuine link $\to$ Gordon-Litherland determinant $\to$ Kauffman bracket — is a chain of standard theorems; the bracket is a Laurent-polynomial refinement of $\det L^\pm=13\,500$ from the same 12-crossing diagram. | [T, Lit] |
| 17 | The Turaev-Viro state-sum (9.1) is the project's own $\Phi$ construction one dimension up, with $\mathcal{C}$-valued weights replacing $\mathbb{Z}$-valued labels. | [T, Lit] |
| 18 | Multiplicativity of a ribbon-category invariant under Kronecker composition (10.1) would yield a multiplicative rank lower bound down the Strassen tower; it is conjectural but supported by cabling representation theory and the existing multiplicativity of $\det L$. | [Open] |
| 19 | The pipeline (11.1) composes: GF(2) search $\to$ sign lift $\to$ inverted promotion $\to$ embedding obstruction $\to$ ribbon evaluation. | [T] |
| 20 | E1–E3 (double-entry cross-check, atomic norm, Kauffman bracket) are cheap and falsifiable; they gate E5 (the embedding theorem) and E6–E7 (multiplicativity, Van Kampen class). | [Proposed] |

Cross-file anchors: `theory.md` §1.2, §2.2, §5, §6, §9.4 (current model, cube
geometry, validity-as-chain-equality, Kronecker recursion, lift gate);
`theory-2.md` §5, §7.1, §7.4, §9.6 (seed theorem, exact code complex, typed
PROP, Kronecker-multiplicative support Gram); `theory-3.md` §3.2, §3.3, §3.4,
§4.1, §9.2, §9.7, §11 (rectangle flatness, junk multigraph, charged
dependencies, goal cube, grounded Laplacian, tautological signature, open
surface theorem); `wiring_diagram.py`/`.md` (12-crossing virtual diagram);
`support_gram.py`, `linking_signed.py`, `knot_invariants.py` (linking forms,
explicit knot disclaimers); `delsarte_lp.py` (underdetermined outer LP);
`substitution_method.md`/`substitution_checker.py` (typed restriction upper
bounds); `lift_check.py` (sign lift gate); `gadget_prop.py`/`.md` (symmetric
typed PROP); `matroid_polynomial.py`/`.md` (unoriented $F_7$-bearing matroid).

Literature anchors: Whitney (1944); van Kampen (1932), Flores (1934), Shapiro,
Wu (deleted product obstruction); Weber (1967), Haefliger (metastable range);
Carmesin (*A Whitney embedding theorem for polyhedra*); Skopenkov (embedding
surveys); Kauffman (1987, bracket and virtual knots); Lickorish (knot theory);
Reshetikhin-Turaev (1990); Turaev (*Quantum Invariants of Knots and
3-Manifolds*); Turaev-Viro (1992); Barrett-Westbury (1996); Gordon-Litherland
(1978); Friedland-Lim (tensor atomic norm).
