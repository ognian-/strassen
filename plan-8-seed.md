# Plan 8 seed — a toric occurrence atlas for Strassen-like algorithms

> **Status.** This is a research atlas, not an implementation plan. It maps
> the mechanisms, alternative entrances, proof obligations, and possible
> feedback loops that could become several future execution plans. It does not
> authorize a production search, claim a new rank bound, or turn a proposed
> topological construction into a theorem.
>
> **Sources.** The immediate inputs are `u3_plan7.md` (current executable
> status), `cross_project_audit.md` (exact occurrence--Segre and certificate
> imports), `inverted_encoding.md` and `inverted/readme.md` (the proposed
> polyhedral, rewrite, incidence, and ribbon layers), together with the scope
> guards in `theory-2.md`, `theory-3.md`, `intrinsic_descent.md`,
> `strassen_classification.md`, and `wiring_diagram.md`.
>
> **Tags.** **[Established]** means proved or exactly replayed in the named
> source. **[Campaign-exact]** is a new finite observation replayed during the
> campaign that produced this document but not yet installed as a repository
> theorem/regression. **[Campaign-derived]** is a new elementary theorem whose
> proof was found and independently sanity-checked during the campaign but is
> likewise not yet repository infrastructure. **[Program]** is a viable
> exploration route.
> **[Bridge]** is a missing map or theorem. **[Stop]** is a scope boundary that
> must prevent an attractive analogy from becoming a claim.

---

## 1. Campaign result

The four focal documents do not compose most naturally as the linear pipeline

```text
GF(2) search -> signs -> inverted 4-complex -> knot invariant.
```

They compose as a **stratified atlas of fixed-target decomposition fibers**.
Plan 7 explores a discrete base of support words. Over each support word sits
an exact occurrence--Segre fiber of coefficient realizations. Symmetries,
support moves, sandwich transformations, and degenerations connect these
fibers by isomorphisms or correspondences. The product-of-simplices geometry
is the toric/polyhedral skeleton of each local Segre factor. Convex,
topological, ribbon, tensor-network, and deformation constructions are then
parallel enrichments of this atlas, each with its own descent gate.

The central mechanism is

$$
\boxed{
\text{local multiplicative rank-one relations}
\quad\cap\quad
\text{global additive occurrence cancellation}
}
$$

organized over a support atlas with explicit symmetry transport, and only
then quotiented. This is the mechanism to explore if the goal is both to find
and to classify Strassen-like algorithms.

The campaign also found a concrete new consequence of this organization. In
the all-distance-one, minimum-curvature seed family proposed by the audit, the
four positive-curvature seed boxes are always pairwise disjoint. Consequently
the advertised four-term nonlinear core does not couple at all: every
GF(2)-valid completion using only flexible one-goal fringe terms has an
explicit integral $\{\pm1\}$ lift. This gives the first especially plausible
future U3 lane in which **every completed GF(2)-valid word in the declared
family is automatically a rational hit**.
Section 7 records the exact finite observation and proof.

Two other campaign results determine the layering. First, the labelled
occurrence diagram has an exact additive simplex resolution with augmentation
$Q_W$, but the local toric relation lattice does not precede $Q_W$ in a chain
complex; their failure to compose is the nonlinear coupling to classify.
Second, the obvious finite signed-atom polar has the exact Fourier value
$\nu_n(M_n)=n^3/2$; every completed target-covering $q_{\rm goal}=0$ word
passes its typed Minkowski relaxation, and the analogous partial-root
relaxation collapses when distinctness and global correlations are dropped.
The useful convex descendant must therefore retain selection, parity, and
cross-cell correlations in a lifted formulation rather than operate only in
tensor-cell coordinates.

---

## 2. Ground truth that the atlas must preserve

### 2.1 Current U3 status

Plan 7 has a connected orbit-first discovery path and an executable
known-start path, but no scientific success criterion has been met
(`u3_plan7.md` §§1--3, current scientific result).

What is already real and should be reused:

- 182,942 exact four-matching orbits, independently checked by Burnside;
- 12,238,382 concrete seed-tuple orbits representing
  15,731,678,979 raw configurations;
- exact active-domain, closure, residual-span, partial-sign, and local-energy
  state;
- deterministic zero-, one-, and two-column fringe decoding;
- independent GF(2), incidence, sign, and 729-equation terminal gates;
- a bounded block-26 Lane-A layer and a connected Lane-B vertical slice; and
- a production gate that correctly remains closed because full-domain pilots
  and a resource projection are absent.

These are a discrete support-atlas compiler and its bounded solver services.
They are not a completed search and should not be rebuilt under new names.

### 2.2 The exact coefficient object

For a fixed word $W$, with gadget boxes

$$
\mathcal B_g=I_g\times J_g\times K_g,
$$

the audit identifies the exact rational lift fiber

$$
\boxed{
\mathcal L_W=
\left(\prod_{g\in W}X_g^\circ\right)
\cap Q_W^{-1}(\Phi_3),
}
\tag{2.1}
$$

where $X_g^\circ$ is the exact-support Segre torus and $Q_W$ forgets
occurrence tags and sums coefficients at physical tensor cells
(`cross_project_audit.md` §3). Its saturated ideal presentation is

$$
I_W=
\left(
\left\langle\sum_{g:p\in\mathcal B_g}t_{g,p}-\Phi_{3,p}\right\rangle_p
+\sum_g I_{\rm Seg}(\mathcal B_g)
\right):\left(\prod_{g,p}t_{g,p}\right)^\infty .
\tag{2.2}
$$

This is the lawful dirty-lift object. A rational point plus factor
reconstruction is a positive witness; a replayed localized unit identity is
an algebraic UNSAT witness; everything else is unknown.

### 2.3 The inverted theory's correct position

The scalar face polynomial is a complete invariant of expanded polynomial
semantics, but all matrix-multiplication algorithms evaluate to the same
target polynomial. It is therefore a verifier, not a classifier. Rank and
factorization survive only when the gadget/circuit cell is retained
(`inverted_encoding.md` §3; `inverted/readme.md` §§4.1, 8.1, 13.1).

The inverted layer is most reliable initially as:

- the product-of-simplices/Newton geometry of a rank-one support;
- a semantic macrocell model for tagged occurrences;
- a possible dual-cell carrier for cancellation ports;
- a source of toric circuits, subdivisions, and rewrite candidates; and
- a downstream geometric enrichment of verified coefficient data.

Its literal 4-ball, manifold-boundary, embedding-to-link, and ribbon arrows
remain separate bridge problems. They cannot define the foundation on which
the coefficient theory depends.

---

## 3. What is being classified?

Several objectives have been mixed under the word “classification.” They
require different atlases and different terminal evidence.

| objective | object being classified | sufficient terminal evidence |
|---|---|---|
| support discovery | cap-two support words in a declared GF(2)/clean stratum | independently replayed terminal word |
| rational discovery | exact decompositions of $M_3$ in a declared support chart | rational factors and 729 Brent equations |
| fixed-chart-family classification | all rational points over every declared support chart | exhaustive support cover plus complete fiber/certificate atlas |
| known-orbit intersection | whether a known rational algorithm's sandwich orbit meets the cap-two chart | exact common sandwich witness, or exhaustive localized exclusion |
| rewrite classification | presentations connected under a declared complete move system | complete generators, normal forms, and coherence/coverage proof |
| local moduli classification | components and singularities near a verified point modulo equivalence | exact tangent/deformation complex and quotient action |
| rational exact-rank lower bound | exclusion of $M_n$ from $\bigcup_{s<r}\Sigma_s((\widehat{\operatorname{Seg}}^\times(\mathbb Q))^s)$ | complete rational chart cover, quantified substitution theorem, or other rank certificate |
| algebraic border-rank lower bound | non-membership of $M_n$ in the $(r-1)$-st secant closure over the declared algebraic closure | a global equation or other closure-stable obstruction |
| asymptotic lower bound | growth under Kronecker powers | a descended, subadditive, atom-calibrated, multiplicative invariant |

The cap-two support atlas is a meaningful locus, but it is not invariant under
arbitrary nonmonomial sandwich transformations. The Plan-7 GF(2) word base is
complete for its declared clean unit-reduction branch; it is not automatically
an atlas for all dirty rational supports. A full rational atlas must also
allow coefficient valuations that reduce support at a prime, repeated support
boxes, and charts reached only after a nonmonomial sandwich.

---

## 4. The master object: the fixed-target decomposition atlas

Fix the exact discovery field as $k=\mathbb Q$ unless another field is
declared. Algebraic-closure and projective-closure statements will be marked
separately.

Let $\widehat{\operatorname{Seg}}^\times$ be the nonzero part of the affine
rank-one cone in the typed tensor space. For ordered essential length $r$,
the universal addition map is

$$
\Sigma_r:(\widehat{\operatorname{Seg}}^\times)^r\longrightarrow
A^*\otimes B^*\otimes C,
\qquad (x_1,\ldots,x_r)\longmapsto\sum_i x_i.
\tag{4.1}
$$

The object of interest is the fixed-target fiber

$$
\mathfrak D_r(M_n)=\Sigma_r^{-1}(M_n).
\tag{4.2}
$$

All ordered exact-support multisets $W$ give locally closed charts of (4.2):
each nonzero rank-one term is restricted to an exact-support Segre torus
$X_g^\circ$, and (2.1) is that chart fiber in tagged occurrence coordinates.
Repeated supports are allowed at this universal level. The current cap-two
Plan-7 words form only a finite subatlas.

The charts and their transition data must be built **before** quotienting.
Slot permutations and target-preserving sandwiches act on the total fiber,
but a nonmonomial sandwich generally moves a point out of a cap-two chart.
After chart transport is explicit, form the quotient stack/groupoid by slot
permutations, target-preserving sandwiches, legal factor symmetries, and term
gauges when factor triples rather than tensors are retained. Support-wall and
Rees/valuation degenerations are noninvertible arrows in a compactified
atlas, not equivalences in that groupoid.

Exact rank and border rank also remain separate. Rational exact rank asks for
a point of $\mathfrak D_r(M_n)(\mathbb Q)$. After base change to an algebraic
closure, the geometric image of the addition map is constructible, but a
$\overline{\mathbb Q}$-point does not supply a rational decomposition. The
affine Zariski closure of the image is the cone over the corresponding
projective secant variety and governs the declared algebraic border-rank
notion. Zero padding is not silently allowed in the essential length-$r$
fiber.

The whole program can be drawn as follows.

```text
                   essential ordered fixed-target fiber
                              Sigma_r^{-1}(M_n)
                                       |
                 all exact-support multiset charts L_W
                    |             |              |
       invertible transports   rewrite spans   degeneration arrows
                    |             |              |
             quotient stack   correspondence   compactified boundary
                    \             |              /
          components / intrinsic data / deformation / classification

        entrances into the chart atlas: Plan 7 | known orbits | global geometry
                                       |
                         tagged occurrence chart O_W
                    /             |              \
             local Segre      cell sums Q_W    labelled multinerve
              lattices             |              / hypergraph
                    \              |             /
                             exact fiber L_W
                              /          \
                    scoped shadows      optional enrichments
```

The arrows to parity/signs or convex relaxations are scoped shadows; those to
topology are enrichments. None may be reversed without a theorem.

---

## 5. The universal local relation lattice

This is the main hidden identity tying together the source documents.

For a profile $(a,b,c)$ define

$$
A_g:\mathbb Z^{\mathcal B_g}\longrightarrow
\mathbb Z^{I_g\sqcup J_g\sqcup K_g},
\qquad e_{ijk}\longmapsto e_i+e_j+e_k,
\tag{5.1}
$$

and let

$$
\boxed{\Lambda_g=\ker_{\mathbb Z}A_g.}
\tag{5.2}
$$

The columns of $A_g$ are the vertices of

$$
P_g=\Delta^{a-1}\times\Delta^{b-1}\times\Delta^{c-1}.
\tag{5.3}
$$

Since $P_g$ has $abc$ vertices and dimension $a+b+c-3$,

$$
\operatorname{rank}\Lambda_g
=abc-(a+b+c-3)-1
=abc-(a+b+c-2)
=\kappa(a,b,c).
\tag{5.4}
$$

The same count is also the dimension of the secondary polytope (equivalently,
of regular-triangulation height space modulo affine weights) of $P_g$:

$$
abc-\dim(P_g)-1=\kappa(a,b,c).
\tag{5.5}
$$

This is initially a dimension-level bridge. It does not canonically identify
an arbitrary parity-row basis with edges or circuits of the secondary
polytope.

Thus one lattice has five realizations.

1. **Polyhedral.** $\Lambda_g$ is the integral affine-relation lattice of
   the product-of-simplices vertex configuration. Its primitive circuits
   support flips and walls of the secondary fan.
2. **Toric.** Every $\lambda\in\Lambda_g$ gives a Segre binomial
   $t^{\lambda_+}-t^{\lambda_-}$. Rectangle swaps generate the local Segre
   ideal; primitive oriented-matroid circuits and a chosen quadratic
   generating set need not be the same list.
3. **Sign.** The entry-to-occurrence map is
   $B_g=A_g^{\mathsf T}\bmod2$, so
   $\operatorname{im}B_g=\Lambda_g^\perp$ over $\mathbb F_2$.
   Rectangle-flat sign patterns are the mod-two character shadow of the
   same lattice. More precisely, $\operatorname{im}A_g$ is saturated, so
   $\Lambda_g/2\Lambda_g\cong
   \ker_{\mathbb F_2}(A_g\bmod2)$: reduction introduces no extra local
   relation directions.
4. **Tangent.** Logarithmic differentiation of the toric binomials gives the
   same linear normal relations at a nonzero coefficient point.
5. **Rewrite.** Circuit binomials and regular subdivisions supply candidate
   local refactorings and relations among triangulations, subject to a
   separate arithmetic-conservation and cost theorem.

This is a reduction of an integer character lattice modulo two, not base
change to $\mathbb F_2^\times$.

It is also essential not to promote Plan 7's stored RREF rows to integral
toric generators. For a $222$ cube the stored masks
$0x0f,0x33,0x55,0x96$ are a convenient basis of the four-dimensional
mod-two row space. The first three can be read as face-parity rows, but
$0x96$ is the parity tetrahedron, whose four vertices are affinely
independent over $\mathbb Z$. It can arise by reducing a five-point integral
circuit in which the fifth coefficient is even; it is not a four-point
binomial. Integral circuit, quadratic Segre-generator, and chosen RREF row
are three related but non-interchangeable notions.

### 5.1 The cap-two taxonomy becomes conceptual

| profile | $P_g$ | $|\mathcal B_g|$ | $\kappa$ | interpretation |
|---|---|---:|---:|---|
| 111 | point | 1 | 0 | simplex/flexible |
| 112, 121, 211 | segment | 2 | 0 | simplex/flexible |
| 122, 212, 221 | square | 4 | 1 | one independent toric relation |
| 222 | cube | 8 | 4 | six rectangle faces spanning a rank-four lattice |

Flexible elimination in `cross_project_audit.md` §4 is therefore elimination
of all simplex factors. The curvature core consists exactly of the
non-simplicial local configurations.

### 5.2 Leader calibration

A U2 leader contains one $222$ cube and six curvature-one squares. Hence

$$
|O_W|=8+6\cdot4=32,
\qquad \sum_g\kappa(g)=4+6=10,
\qquad \operatorname{rank}B_W=32-10=22.
\tag{5.6}
$$

At the calibrated rigid Strassen point, the exact tangent layers are

$$
0\longrightarrow G_{\rm term}^{14}
\longrightarrow T_{\rm supp}^{17}
\longrightarrow T_{\rm occ}^{3}
\longrightarrow0,
\tag{5.7}
$$

and

$$
0\longrightarrow T_{\rm supp}^{17}
\longrightarrow T_{\rm orb}^{23}
\longrightarrow N_{\rm chart}^{6}
\longrightarrow0.
\tag{5.8}
$$

The three occurrence directions are the relative diagonal-sandwich fiber;
the six chart-normal directions are the off-diagonal sandwich motions. This
$14+3+6$ split is the calibration any general atlas should reproduce. Here
$T_{\rm orb}$ is the sandwich/group-orbit tangent; it must not be renamed the
full decomposition tangent in a setting where genuine deformations may exist.

The same leader also carries the audit's exact decorated $W_7$ bridge: its
seven rank-one boxes have the same signed pairwise intersection table as the
independently constructed M2 factorization complex. This gives a useful
**calibration square** among local relation rank, occurrence cancellation,
the overlap nerve, and factor-coordinate tangents. It is deliberately not a
chain equivalence: the cell multiplicities, diagonals, and ground modules of
the two complexes differ.

---

## 6. Globalization: a two-law factor graph, not one chain complex

Let

$$
O_W=\{(g,p):g\in W,\ p\in\mathcal B_g\}
$$

be the tagged occurrence set. Let $P$ be the full ambient set of physical
tensor cells and $P_W^{\rm touch}\subseteq P$ the subset touched by $O_W$.
The full aggregation map
$Q_W^{\rm full}:\mathbb k^{O_W}\to\mathbb k^P$ retains zero rows on untouched
cells; hence a missed goal makes the exact target fiber empty. After this
coverage gate passes, all untouched target coordinates are zero tautologies.
Write $P_W^{\rm eff}=P_W^{\rm touch}$ and $Q_W^{\rm eff}$ for the restricted,
nonredundant map used in tangent and resolution constructions.
There are two kinds of constraint on
$(\mathbb G_m)^{O_W}$.

- For each gadget $g$, the restriction $t_g$ lies in the torus
  $X_g^\circ$, cut out by $\Lambda_g$.
- For each physical cell $p$, the incident occurrences lie in
  $$
  H_p(\Phi_p)=
  \left\{(t_{g,p})_{g\ni p}:\sum_{g\ni p}t_{g,p}=\Phi_p\right\}.
  \tag{6.1}
  $$

Then

$$
\mathcal L_W=
\bigcap_g\pi_g^{-1}(X_g^\circ)
\cap
\bigcap_p\pi_p^{-1}(H_p(\Phi_p))
\subset(\mathbb G_m)^{O_W}.
\tag{6.2}
$$

This is an exact algebraic factor graph, or a limit/intersection of local
constraint varieties. It is also the concrete instance of the rig-category
idea in `inverted/readme.md`: multiplication is internal to a rank-one term,
addition is the occurrence sum, and copying records repeated entry use.

There is a genuine **additive cell-labelled multinerve** inside this diagram.
For each physical cell $p$, let $O_p$ be its set of tagged occurrences and
take the augmented simplex chain complex on $O_p$. Summing over cells gives

$$
\cdots\longrightarrow
C_1(W;\mathbb k)\longrightarrow
C_0(W;\mathbb k)=\mathbb k^{O_W}
\xrightarrow{\ Q_W^{\rm eff}\ }
\mathbb k^{P_W^{\rm eff}}\longrightarrow0,
$$

exact cell by cell. It retains physical-cell labels, parallel overlaps, and
all higher multiplicities. A signed or mod-two null word is an additive
zero-cycle here; a choice of pairings/fillings is a generally noncanonical
one-chain, and higher simplex chains give its tautological cancellation
coherence. Extending the augmentation to the full ambient $\mathbb k^P$
leaves untouched-cell cokernel classes; those are precisely the elementary
coverage obstructions and must not be erased by calling the touched complex
surjective.

What does **not** exist automatically is a toric--Čech chain complex. The
local constraints are multiplicative binomials while $Q_W$ is additive. For
an isolated square box, $Q_W$ is the identity on four distinct physical
cells, so its nonzero local toric relation has nonzero $Q_W$ image. Thus

$$
\bigoplus_g\Lambda_g\longrightarrow
\mathbb k^{O_W}\xrightarrow{Q_W^{\rm eff}}
\mathbb k^{P_W^{\rm eff}}
$$

is not a complex. The additive multinerve explains cancellation but does not
impose rank-one factorability. Their nonlinear intersection (6.2), rather
than a common differential, is the central dirty mechanism.

An ambitious canonical enhancement is the derived fixed fiber

$$
\left(\prod_gX_g^\circ\right)
\times^{\mathbf R}_{\mathbb A^{P_W^{\rm eff}}}
\{\Phi_3|_{P_W^{\rm eff}}\},
$$

whose ordinary truncation is $\mathcal L_W$. At a verified nonzero point
$t$, its linear shadow is the two-term tangent/obstruction complex

$$
\left[
T_t\!\left(\prod_gX_g^\circ\right)
\xrightarrow{\ Q_W^{\rm eff}|_{T_t}\ }
\mathbb k^{P_W^{\rm eff}}
\right].
\tag{6.3}
$$

In logarithmic factor coordinates modulo the local parametrization gauges,
the inclusion into occurrence-coordinate tangents has matrix
$\operatorname{diag}(t)D_W$, where
$D_W=\bigoplus_g A_g^{\mathsf T}$, so the displayed differential is
$Q_W^{\rm eff}\operatorname{diag}(t)D_W$ in those coordinates. Its kernel
is the infinitesimal fixed-fiber deformation space and its cokernel records
first-order failure of transversality. Dually, a cell covector is a tangent
dependency exactly when its $(Q_W^{\rm eff})^{\mathsf T}$ pullback lies in the sum of the
local conormal spaces. On the unit $\{\pm1\}$ locus—or a compatible
unit-valued reduction in which $\operatorname{diag}(t)$ reduces to the
identity—this becomes the audit's charged-dependency relation modulo two. It
is not a reduction theorem for an arbitrary rational point or valuation
chart.

A second, separate literal Čech construction may be built from a proved
Zariski localization cover of $\mathcal L_W$ to glue solver charts and unit
certificates. Koszul or toric free resolutions are also lawful, but their
higher homology cannot be discarded unless the relevant regular-sequence or
exactness theorem is proved.

### 6.1 The overlap object

For every physical cell $p$ touched by $m_p$ gadgets, retain a labeled
$m_p$-ary incidence cell. In the clean locus, every junk cell has $m_p=2$,
so suppressing cell nodes yields the weighted multigraph $\Gamma_W$. Dirty
cells produce genuine higher-arity overlap blocks. Parallel physical cells
must remain distinct even when they touch the same gadget set.

This explains several prior facts at once.

- $\Gamma_W$ is a **dual overlap nerve**, not the physical two-dimensional
  singular set of any promoted carrier.
- A clean leader has pairwise overlap nerve $W_7$ even though its local seed
  polytope, global goal-incidence cube, and operand/wiring cube are distinct
  objects.
- Clean is not closed under Kronecker: two twofold junk blocks produce a
  fourfold block. A graph-only cabling law must fail before any quantum
  invariant is considered.

The U2 leader gives the exact calibration. Its seed $222$ box labels two goal
vertices plus the six incident junk edges of the separate goal cube; each of
the six rim square boxes labels one remaining goal plus three incident junk
edges. Together they cover the goal cube's zero- and one-dimensional cells,
while their gadget-overlap nerve is $W_7$. This is the cleanest model of local
product-polytope geometry meeting global cancellation without identifying the
local cube, goal cube, or overlap graph.

### 6.2 Curvature is local; difficulty is coupled curvature

The scalar

$$
\kappa(W)=\sum_g\operatorname{rank}\Lambda_g
$$

measures the number of local nonlinear relation directions. It does not
measure how those relations interact through $Q_W$. If $c_p$ is the number
of positive-curvature occurrences at cell $p$, define

$$
\iota(W)=\sum_p\max(0,c_p-1).
$$

This is a first scalar interaction count, still weaker than the labeled
incidence type. A better family key is

$$
\boxed{
\left(
\kappa(W),
\iota(W),
\mathcal N_{\rm core}(W),
Q_W|_{O_{\rm core}},
(f_p)_{p\in\operatorname{im}O_{\rm core}}
\right),
}
\tag{6.4}
$$

where $\mathcal N_{\rm core}$ is the labeled overlap hypergraph of
positive-curvature gadgets and $f_p$ counts flexible occurrences available to
absorb the core residual at $p$.

Core interaction treewidth, not $\kappa$ alone, is the likely solver-width
parameter. A positive-curvature core can be trivial when $Q_W$ keeps its
boxes disjoint; a small connected core can be difficult. After flexible
elimination, the reduced fiber factors over connected components of the
decorated core incidence graph. Reuse across components or words requires an
explicit isomorphism preserving profiles, occurrence order, labeled cell
hyperedges, target RHS, flexible multiplicity class, and localization data.

### 6.3 The Mackey--toric seed fibration

The audit's E/N masks give the natural discrete base under the target action.
A matching edge of Hamming distance one has a fiber of nine seed boxes: one
square of curvature one and eight cubes of curvature four. Distance-two and
distance-three edges have one forced curvature-four cube. Consequently a
four-matching with distance histogram $(\nu_1,\nu_2,\nu_3)$ has the exact
seed-curvature enumerator

$$
(x+8x^4)^{\nu_1}x^{4(4-\nu_1)}.
\tag{6.5}
$$

This composes two previously separate ideas: a Mackey/association-scheme
compiler organizes the support base, while the product-of-simplices relation
rank grades each fiber above it. It explains why the all-distance-one stratum
is the unique place where total seed curvature can fall to four, and §7 shows
that even this local curvature can globally decouple.

The full E/N mask, not merely Hamming distance, must survive after a partial
matching fixes a stabilizer. Characteristic-zero averaging idempotents do not
transfer to the even-order GF(2) search; the lawful import is the orbital
compiler, exact stratum counts, stabilizer-local refinement, and curvature
grading.

---

## 7. Campaign-exact path: the disjoint-core lift theorem

The audit identifies 81 Hamming-distance-one goal edges. Each such edge has
nine two-goal seed columns: one curvature-one square and eight curvature-four
cubes (`cross_project_audit.md` §5.1).

The campaign replayed the current compiled dictionary and found:

1. every distance-one edge has exactly one $\kappa=1$ seed of profile
   $122$, $212$, or $221$;
2. among all 2,835 pairs of vertex-disjoint distance-one edges, the two
   corresponding minimum-curvature seed boxes have disjoint physical tensor
   support; and therefore
3. in every one of the 706,239 all-distance-one four-matchings, the four
   minimum-curvature seed boxes are pairwise disjoint: 16 distinct core
   cells, and $Q_W$ is injective on the seed-core occurrences.

The pairwise replay implies the complete four-matching statement; it is not a
sample. This should become a small permanent regression before a later plan
treats it as infrastructure. The campaign certificate is the replay tuple

```text
compile_columns + seed_pair_index + goal_cells
-> 81 low-seed edges; 2,835 disjoint-edge pairs; 0 box overlaps;
   706,239 four-matchings.
```

No repository regression currently names this result, so its status remains
**[Campaign-exact]** in this seed document.

### 7.1 Why the low seed boxes are disjoint

There is also a structural proof behind the replay. A goal is indexed by a
triple $(i,j,k)$. A Hamming-distance-one edge varies exactly one of these
colors. In its unique low-curvature seed box, a physical tensor cell can
mismatch the matrix-multiplication incidence rule only in that varying color.

If low seed boxes for two differently colored edges share a physical cell,
the shared factor entries force the cell to be a common goal endpoint. If the
edges vary the same color, intersection forces the same two fixed colors and
a common varying value, again a common endpoint. Thus intersecting low seed
boxes imply intersecting goal edges. The edges in a matching have disjoint
endpoints, so their boxes are disjoint.

This proof should be formalized alongside the finite replay: the replay guards
the coordinate conventions, while the proof makes the statement portable.

### 7.2 General disjoint-core lift theorem

**Disjoint-core lift theorem [Campaign-derived, elementary proof].** Let
$W=C\sqcup F$ be any GF(2)-valid support word for a $0/1$ target such that:

- the complete physical boxes of the terms in $C$ are pairwise disjoint; and
- every term in $F$ has flexible profile $111$, $112$, $121$, or $211$.

Then $W$ has an exact integral $\{\pm1\}$ realization on the same support.
No goal or junk cleanliness assumption is required.

**Proof.** Put coefficient $+1$ on every core occurrence; this is rank one on
each core box. At a physical cell $p$, let $c_p\in\{0,1\}$ be its number of
core occurrences, let $f_p$ be its number of flexible occurrences, and let
$T_p\in\{0,1\}$ be the target coefficient. The flexible signs must sum to

$$
d_p=T_p-c_p\in\{-1,0,1\}.
$$

GF(2) validity says $f_p\equiv d_p\pmod2$. Therefore

$$
n_+(p)=\frac{f_p+d_p}{2},
\qquad
n_-(p)=\frac{f_p-d_p}{2}
$$

are nonnegative integers summing to $f_p$. Assign that many flexible
occurrences signs $+1$ and $-1$ at $p$. A flexible profile has no local
Segre relation, so arbitrary nonzero occurrence values on its box reconstruct
rank-one factors. The choices made cell by cell therefore give an integral
factorization whose occurrence sum is $T_p$ everywhere. $\square$

### 7.3 Why this changes the map

The audit described this family as a four-term nonlinear core of total
curvature four. Locally that count is correct, but globally the core is four
isolated square factors with an explicit all-one section. The flexible fringe
absorbs every residual by parity. For this family:

$$
\boxed{
\text{GF(2) support discovery}
\Longrightarrow
\text{exact rational discovery}.
}
\tag{7.1}
$$

This makes it a particularly viable future Plan-8 execution seed. A complete
miss would still exclude only this exact invariant family; a hit would be a
new rational 23-term algorithm immediately, not a dirty export awaiting a
solver.

### 7.4 Generalization to seek

The proof is an instance of a broader **core-absorption lemma**.

Let $W=C\sqcup F$, with $F$ flexible. Choose a rational point on every core
torus $X_g^\circ$, $g\in C$. Put

$$
r_p=\Phi_p-\sum_{g\in C,\,p\in\mathcal B_g}t_{g,p}.
$$

The flexible terms can absorb the residual exactly when

| flexible multiplicity $f_p$ | rational condition |
|---:|---|
| 0 | $r_p=0$ |
| 1 | $r_p\ne0$ |
| $\ge2$ | no condition over $\mathbb Q$ |

as proved in `cross_project_audit.md` §4.3. The unexplored classification is
therefore not “solve all core equations” but:

- classify core overlap types;
- find simple sections of the core tori;
- test their residual against the $f_p=0/1/\ge2$ boundary profile; and
- reuse the resulting absorption theorem on entire support-orbit families.

Disjointness, acyclicity, bounded overlap-treewidth, and total unimodularity
of suitable linearizations are progressively broader possibilities.

---

## 8. The forked shadow and certificate architecture

The same occurrence diagram supports several scoped projections. They are a
workflow of cheap necessary tests where their hypotheses apply, not a tower
of nested base changes.

```text
declared exact-support chart W
├── Plan-7 GF(2) support shadow ──> residual-span / decoder certificates
├── clean unit locus ────────────> C2 sign flatness / charged dependencies
├── flexible/core split ────────> absorption theorem or reduced core fiber
└── saturated rational fiber ───> factor reconstruction / Brent replay
                                      └── deformation and optional enrichments
```

A rational chart with nonunit valuations need not retain the same support
after reduction modulo two, and the clean sign equivalence does not govern a
dirty additive fiber. Conversely a GF(2) hit certifies a rational point only
under an explicit theorem such as the all-flexible or disjoint-core lift.

| layer | positive witness | negative witness | scope |
|---|---|---|---|
| GF(2) residual | exact subset/decoder hit | left separator from active span | declared active pool |
| clean sign | flat sign solution | charged dependency | fixed clean support or proven closed subtree |
| flexible lift | explicit cellwise assignment | failure of exact residual table after core fixed | fixed flexible/core split |
| rational toric fiber | rational point and factor reconstruction | localized ideal-unit identity | literal support/localization chart |
| deformation | tangent family | exactness/rigidity certificate | neighborhood of verified point |
| orbit family | transported witness | transported certificate | only with full naturality contract |

The residual projector and clean sign projection are two instances of the
same cokernel pattern. Their dual witnesses should share a generic proof
interface, but their matrices, fields, RHS values, and scopes remain distinct.

For nonlinear fibers, the three-valued result contract is mandatory:

```text
verified rational witness | verified algebraic UNSAT | unknown.
```

Every pivot denominator creates a boundary-cover obligation. A certificate
on $D(h)$ says nothing about $V(h)$ until that fiber is covered. A proper
saturated ideal need not have a rational point.

---

## 9. The quotient and transport groupoid

At least six actions or equivalences must remain separate.

1. **Term gauge.** Occurrence tensors quotient the two factor-rescaling
   directions per slot, but factor reconstruction and deformation still need
   the gauge torsor.
2. **Slot permutation.** All three factor families move on one common ground
   set.
3. **Plan-7 chart action.** The verified order-1,296 action moves support
   words, matchings, domains, residuals, and decorated affine systems.
4. **Partial-word stabilizer.** Once an object is fixed, use its stabilizer;
   when both objects move, act on the pair.
5. **Full sandwich action.** Nonmonomial sandwiches can leave the cap-two
   chart and change support profiles, overlap graphs, and grounded Gram data.
6. **Rewrite, support-wall, and isotopy relations.** These are different
   arrow types with different effects on rank, support, and geometry.

For affine data, transport must move the complete decorated system:

$$
C_tU_X=U_YC_s,
\qquad b_t=U_Yb_s.
\tag{9.1}
$$

For nonlinear data it must give an occurrence-ring isomorphism preserving
cell equations with RHS, local Segre ideals, the localization monomial, and
the saturated ideal (`cross_project_audit.md` §7.3).

Stabilizer $H^1$ can obstruct a fixed choice of witness in a nonempty torsor.
It does not prove the fiber empty. Averaging is unsafe in characteristic two
and may be meaningless outside a convex linear action.

The invertible part is therefore a groupoid or stack of decorated support
charts. Adding rewrite spans and support-wall degenerations produces a larger
category/bicategory of correspondences. Invariants are functors only after
their transport law is proved for the arrow class being claimed.

---

## 10. Four independent entrances to the atlas

No single entrance should carry the whole research program.

### 10.1 Support-first: Plan-7 Lane B

This remains the broad finite-chart discovery entrance:

```text
matching orbit -> concrete seed orbit -> propagated active domains
-> residual/sign shadows -> fringe decoder -> exact fiber gate.
```

The atlas adds new family coordinates rather than another generic DFS:

- the local lattices $\Lambda_g$ and their circuit types;
- the coupled-curvature record (6.4);
- exact flexible/core absorption status;
- reusable core-isomorphism classes and certificate atlases; and
- lifted parity/correlation width and transported dual certificates when
  available.

### 10.2 Known-start: Lane A plus coefficient fibers

Lane A explores the support transition graph from naive-27 and block-26.
Attach the sign or rational fiber to every visited word. Signed atom lifts
give spans between fibers, not automatically functions. The result is a
known-start exploration of the total realization space rather than only its
support projection.

### 10.3 Known algorithm to chart: the Smirnov entrance

The factor-rank obstruction excludes the declared sandwich orbits of
Courtois--Bard--Hulme, Laderman, and Oh--Kim--Moon. Smirnov remains open
(`cross_project_audit.md` §11).

This entrance solves for one common sandwich triple $(P,Q,R)$ taking all 23
terms into cap-two supports. Intrinsic factor matroids, quiver ranks, cyclic
characteristic polynomials, and support-forced rank constraints filter its
support-pattern branches. A hit becomes a chart and fiber record in the same
atlas as a Plan-7 hit. A miss is global only with a finite support-pattern
cover and localized unit certificates for every denominator boundary.

Geometrically this is a simultaneous projective-frame/flag realization
problem. The cap-two patterns impose incidences with coordinate hyperplanes,
while $(P,Q,R)$ must choose three common frames for all terms at once.
Plücker/flag ideals, matroid strata, oriented circuits, and realization-space
monodromy are therefore natural exact coordinates for this entrance. They
supplement rather than replace the literal common-sandwich equations.

### 10.4 Global coefficient geometry

The fourth entrance ignores the finite GF(2) word base and attacks
$\mathfrak D_r(M_n)$ through rational addition-map image/point arithmetic,
secant-closure equations, substitution, flattenings, deformation, or
tropical/valuation methods. This is necessary for a global rank theorem
because Plan 7 does not cover every rational dirty or repeated-support
presentation.

The output should still be chart information: excluded strata, forced
intrinsic invariants, or new coordinate systems that can feed the finite
atlas.

---

## 11. Exploration constellation A — toric and secondary-polytope structure

### 11.1 Local circuit templates

For each cap-two profile, retain:

- the matrix $A_g$ and lattice $\Lambda_g$;
- primitive circuits and a chosen Segre/Markov generating set;
- syzygies among redundant rectangle generators;
- the secondary fan and regular subdivisions of $P_g$;
- the sign and tangent realizations of the same relations; and
- the effect of all typed coordinate symmetries.

For $\kappa=1$, the core equation is one square binomial. For $222$, the six
face rectangles span four directions and already exhibit relations among
relations. These are natural reusable local proof templates.

### 11.2 Global Cayley configuration

Tag the vertices of every $P_g$ by their term slot and form a Cayley
configuration. Its mixed subdivisions may provide candidate indexing for:

- simultaneous support degenerations;
- alternative factorizations of the same occurrence measure;
- circuit moves between presentations;
- higher coherence among local flips; and
- normal cones of useful exposed faces.

**[Bridge]** Local circuits of $P_g$, global null moves among gadget columns,
and intrinsic factor-matroid circuits live on different ground sets. A Cayley
or occurrence map must be written explicitly before any are identified.
Ordinary Cayley data sees support convexity and Minkowski structure, but not
signed cancellation or the affine RHS $Q_Wt=\Phi_3$. A signed,
$Q_W$-decorated comparison theorem is required before a subdivision may be
interpreted as an alternative algorithm or global move.

### 11.3 Toric fiber product or hierarchical model?

It is tempting to call the full signed/unit or rational fiber a toric fiber
product of the local Segre factors. The additive cell equations are the first
obstruction: a sum of occurrence coefficients is not a monomial grading.
A Sullivant-style toric fiber product requires the component ideals to be
homogeneous for a proved common multigrading; the affine equations
$Q_Wt=\Phi_3$ supply no such grading by themselves.

Viable questions are narrower.

- After rank homogenization and introduction of cell-sum slack variables,
  does a controlled toric or Lawrence lifting exist?
- Do disjoint or tree-like core overlap types decompose as ordinary fiber
  products?
- Which global cycle moves supplement local rectangle moves?
- Can a bounded-treewidth hierarchical model give complete Markov bases by
  gluing local templates?

A proof would turn Lane A's incomplete move catalog into a complete move
system on a declared fiber. Failure would still reveal the genuinely global
relations that must be added.

### 11.4 Incidence realizations and monodromy

For a verified factor tuple, bracket coordinates and incidence ideals give an
alternative coordinate system for its projective factor configurations.
Oriented-matroid circuits can stratify realization spaces, constrain common
sandwich frames, and suggest wall crossings. This branch meets the Smirnov
entrance and the intrinsic factor-matroid record, but it is not the same
circuit system as $\Lambda_g$: its ground set is factor vectors or incidence
points, not monomial occurrences.

Families of such realizations may have nontrivial monodromy. Configuration-
space or braid-group actions then belong as transport around the discriminant
of a verified realization family, not as knot data of an abstract support
word. Realization-space complexity is itself a classification coordinate; it
is not evidence that a generic solver has covered the space.

---

## 12. Exploration constellation B — Fourier collapse and the lifted successor

The generic tensor atomic-norm claim in `inverted_encoding.md` needs a
normalization theorem. The most natural finite normalization is exact—but it
collapses too far to classify Plan-7 roots.

For every cap-two support box $g$ with
$1\le|I_g|,|J_g|,|K_g|\le2$ and flat occurrence-sign state
$t\in\operatorname{im}B_g$, define the unit signed atom

$$
a_{g,t}=\sum_{p\in\mathcal B_g}(-1)^{t(p)}e_p.
\tag{12.1}
$$

Let $\mathcal A_n$ be the finite set of these atoms and
$P_n^{\pm}=\operatorname{conv}(\mathcal A_n)$. Setting all signs on one
factor to minus shows $-a\in\mathcal A_n$, so this body is centrally
symmetric. Its Minkowski/atomic gauge has the dual formula

$$
\nu_n(T)=
\max\left\{\langle h,T\rangle:
|\langle h,a\rangle|\le1\ \text{for every }a\in\mathcal A_n
\right\}.
\tag{12.2}
$$

If a box has $d$ legs of size two, identify its vertices with
$\mathbb F_2^d$. Its flat signed atoms are the affine characters,
equivalently the signed linear Walsh characters. Hence the local support
function is

$$
\sigma_g(h)=
\max_{t\in\operatorname{im}B_g}\langle h,a_{g,t}\rangle
=\left\|H_d(h|_{\mathcal B_g})\right\|_\infty.
\tag{12.3}
$$

where $H_d$ is the unnormalized Walsh--Hadamard transform.

This is a clean Fourier realization of the $\Lambda_g\bmod2$ layer. It also
reveals the relaxation gap.

### 12.1 Exact signed-atom collapse

**Cap-two signed-atom collapse [Campaign-derived].** For $n\ge2$,

$$
\boxed{\nu_n(M_n)=\frac{n^3}{2}.}
\tag{12.4}
$$

For the lower bound, put weight $1/2$ on every goal cell and zero on junk.
Every cap-two box contains at most two goals, so every signed atom has absolute
pairing at most one. For the upper bound, take any two goals $p,q$. The union
of their factor supports is a cap-two box. Averaging its characters subject
to $\chi(p)=\chi(q)=+1$ gives exactly $e_p+e_q$ by character orthogonality.
A fractional one-factor of the complete graph on the $n^3$ goals then writes
$M_n$ with total atom mass $n^3/2$.

Thus

$$
\nu_2(M_2)=4,
\qquad
\nu_3(M_3)=\frac{27}{2},
$$

not seven and 23. The raw polar gives only the integer lower bounds four and
14 in the unit cap-two model.

The campaign independently replayed the U2 case over all eight goals and all
28 goal pairs: every conditioned character average isolates its pair, and
the maximum absolute goal sum of any unit atom is two. This verifies both
sides of $\nu_2(M_2)=4$ without relying on a floating-point LP.

There is a stronger typed collapse. Averaging all characters normalized to
$+1$ at a single goal gives $e_p$; the two-goal average above gives
$e_p+e_q$; central symmetry gives zero for a zero-goal box. Therefore every
completed GF(2)-valid $q_{\rm goal}=0$ support word—so every goal has
multiplicity one—places the target in the Minkowski sum of its
**goal-pinned local atom polytopes**, the convex hulls of local atoms fixed to
$+1$ at that box's goal occurrences. This holds regardless of junk incidence
or signability. A partial Plan-7 matching root or concrete seed tuple passes
the compiler relaxation only when each uncovered goal has a nonempty
goal-pinned slot domain and the relaxation drops distinctness and global
state correlations; that precise weakened statement, not arbitrary domain
nonemptiness, is the root-level collapse.

Convex mixing has erased precisely the needed information: it can average
junk coordinates to zero, leave the exact-support Segre torus, and forget
that one discrete sign state—not an independent mixture—must be chosen for
each term. No tensor-cell linear separator can repair this.

### 12.2 The viable lifted route

Retain the Walsh atoms, but lift the relaxation before convexifying. A useful
extended factor graph has:

- discrete support-selection and distinctness variables;
- one local Walsh-character/sign-state variable per selected gadget;
- exact goal quotas, junk multiplicities, and GF(2) support syndrome;
- local $\Lambda_g\bmod2$ flatness constraints;
- closed-cell anti-match or higher cancellation-block factors;
- residual-span cocircuit cuts and glued charged-dependency cuts; and
- joint marginal consistency on a junction tree, or a measured level of a
  Sherali--Adams-style correlation hierarchy.

Its dual variables live in selection, parity, occurrence, and correlation
space, not merely the 729 tensor-cell coordinates. Residual separators and
charged dependencies are exact only for their fixed active pool or a proved
closed subsystem; with live support-selection variables they must be guarded
or reified implication cuts. They and real atomic duals remain three distinct
witness types.

The sharp U2 calibration target is now:

1. reject all 60 noncompleting seeds at an explicitly measured width;
2. for each of the four completing seeds, recover its unique six-gadget wheel
   completion and the eight gauge-quotient occurrence-signing classes;
3. decompose every negative certificate into replayable quota, distinctness,
   marginal/correlation, residual, and charged-$\Lambda_g$ pieces with their
   exact guards; and
4. transport certificates under the fixed-seed stabilizer inside $G_{16}$,
   or another explicitly proved signed-natural action, without weakening them
   by full-group averaging.

Only after this succeeds should the lifted closure be tried on U3 tuple
orbits, stratified by the core factor-graph width already recorded by Plan 7.
Pseudocodewords surviving small widths and prohibitive upper-tail treewidth
are explicit failure modes, not reasons to silently increase production
scope.

### 12.3 Scope guards

- The unlifted gauge is an exact negative control, not a useful U3 prune.
- Even all facets of the local Walsh-atom marginal polytopes do not close the
  gap; $\Lambda_g\bmod2$ supplies flatness equalities, while the missing data
  is global integrality and correlation.
- Arbitrary dirty rational terms have unconstrained magnitudes and need not
  lie in the finite unit atom body.
- A normalized projective/nuclear norm controls coefficient mass, not the
  number of arbitrary-scaled rank-one terms.
- Pulling a dual through a typed restriction proves gauge monotonicity, not
  the substitution method's missing universal $+k$ occupancy theorem.
- Cap-two atoms are not closed under Kronecker products, so a multiplicative
  crossnorm requires a different, tower-stable atom universe.
- The U2 chart's full GF(2) symmetry contains nonmonomial maps; atom transport
  uses only a proved coordinate action or explicit signed naturality.

---

## 13. Exploration constellation C — a dirty certificate atlas

For every coupled-curvature family, organize the localized solver as an
atlas rather than a single Gröbner call.

### 13.1 Atlas data

- literal tagged occurrences and cell RHS values;
- flexible/core split and the exact $f_p=0/1/\ge2$ projection;
- core overlap hypergraph and its automorphisms;
- chosen pivots and localization monomials;
- Fitting/rank strata and split-projector identities;
- local rational points or unit identities;
- every complementary divisor fiber; and
- exact $N_{\rm poly}$ transport to isomorphic support records.

### 13.2 Solver geometries worth separating

- **disjoint core:** direct product plus flexible absorption;
- **tree core:** eliminate from leaves and retain boundary resultants;
- **one-cycle core:** sparse resultant or cross-ratio closure equation;
- **bounded-treewidth core:** dynamic elimination over Laurent-polynomial
  boundary states;
- **dense small core:** Gröbner/F4, resultant, SMT, or exact homotopy followed
  by rational reconstruction;
- **positive-dimensional core:** component decomposition and arithmetic of
  rational points, not a SAT/UNSAT binary.

Minimal UNSAT cores and reusable parameterized identities can feed back into
the support atlas only when extension-monotonicity and transport are proved.
A completed-word unit identity is not automatically a partial-word prune.

### 13.3 Modular and valuation routes

Odd-prime points, nonsingular Jacobians, and Hensel lifting may construct
$p$-adic or rational candidates. Tropicalization can organize support walls
and valuations. Neither a tropical point nor a point over one finite field is
a rational witness. These are chart-discovery and obstruction tools with
their own lifting gates.

---

## 14. Exploration constellation D — realization fibers over rewrites

The current support transition graph should carry coefficient fibers.

For a candidate support move $A:W\rightsquigarrow W'$ with a declared exact
signed or rational lift, define a span

$$
\mathcal L_W
\longleftarrow
\mathcal T_{W,A}
\longrightarrow
\mathcal L_{W'},
\tag{14.1}
$$

where $\mathcal T_{W,A}$ records realizations for which a chosen signed or
rational lift of the move anti-matches on the overlap. Composition uses fiber
products of spans.

This is the right setting because current signed atom transport is partial
and potentially multivalued (`theory-3.md` §10.1). Only on a subgraph whose
edge spans are proved bijective may they be replaced by a local system and
given a monodromy group.

### 14.1 Three rewrite systems

Three circuit vocabularies must not be merged.

1. **Local mesh flips.** Circuits of $P_g$ and faces of its secondary
   polytope change a triangulation of one semantic macroface. They do not
   change the rank-one tensor, support word, or decomposition.
2. **Dictionary null moves.** Plan-7/Lane-A atoms are codewords or circuits
   of the global finite expansion map. They express additive support parity,
   not a binomial relation inside one $P_g$.
3. **Signed zero-fiber correspondences.** For an oriented atom
   $A=A_+\sqcup A_-$, its exact lift scheme is
   $$
   \mathcal Z_A=
   \left\{(x_g)\in\prod_{g\in A}X_g^\circ:
   \sum_{g\in A_+}x_g=\sum_{g\in A_-}x_g\right\}.
   $$
   A point of $\mathcal Z_A$ acts on a current realization only when the
   overlap coefficients anti-match; this produces the span (14.1).

   This display is for an indexed unit set relation. Repeated slots or
   weighted atoms must retain their multiplicities and coefficients in both
   the product and the zero-sum equation.

A proposed local rule consequently passes three gates: preserve the inverted
theory's relative boundary semantics and correction cochain; preserve the
full typed occurrence tensor and target sums rather than only the expanded
scalar polynomial; and lift to the coefficient fibers with the declared
rank/support cost. These gates turn respectively a context-independent
polynomial rule, a matrix-multiplication identity, and an arrow of the
algorithm atlas into distinct notions.

### 14.2 The total classification object

Vertices are pairs $(W,x)$ with $x\in\mathcal L_W$ modulo the declared gauge.
Filters can record:

- support weight and maximum path weight;
- junk-buffer multiplicity;
- cleanliness and coupled curvature;
- sign energy $\beta_\sigma$;
- lifted parity/correlation width and dual status;
- field/valuation stratum; and
- deformation dimension.

Then the already meaningful support $H_0$ persistence becomes persistence of
realization components, not topology of the contractible unfiltered pair
groupoid.

### 14.3 Higher coherence

Candidate 2-cells come from:

- the 33,564 relations in the exact U2 transition presentation;
- hinge decompositions of weight-four atoms;
- syzygies among rectangle generators;
- cycles around secondary-polytope faces;
- PROP associativity/distributivity/coherence cells; and
- equality of composite sandwich/chart transports.

The missing theorem is a typed functor from low-shell support atoms to PROP
rewrites or to coefficient correspondences. Without it, these remain adjacent
layers rather than one move calculus.

Algebraic/discrete Morse theory belongs primarily on this rewrite or
resolution object, where it can remove redundant generators while
transferring coefficients. Ordinary homotopy reduction of a carrier does not
preserve arithmetic semantics by itself.

---

## 15. Exploration constellation E — chart walls and deformation feedback

At a verified rational point, start from the deformation complex

$$
G_{\rm term}\oplus\operatorname{Lie}(G_{M_n})
\longrightarrow T_{\rm param}^{\rm raw}
\xrightarrow{\ J_{\rm Brent}\ }
T_{\rm tensor}.
$$

Here $T_{\rm param}^{\rm raw}$ retains factor coordinates; passage to
occurrence coordinates quotients $G_{\rm term}$. The kernel of the group
action is the infinitesimal stabilizer, while

$$
\ker J_{\rm Brent}/
\left(G_{\rm term}+\operatorname{im}\operatorname{Lie}(G_{M_n})\right)
$$

is the space of genuine first-order deformations modulo the declared
equivalences. Compare four objects rather than conflating them, retaining
both raw and gauge-reduced dimensions where applicable:

1. the local occurrence/Segre tangent;
2. the support-fixed factor tangent and its term-gauge quotient;
3. the full Brent-kernel tangent and its term-gauge quotient; and
4. the target-preserving sandwich/group-orbit tangent and its quotient.

For the rigid U2 calibration, the last two agree and the split
(5.7)--(5.8) isolates six off-diagonal orbit directions normal to the chart.
At U3 their difference is itself important moduli data. These comparisons
could point to:

- the smallest support-cap enlargement containing the local orbit;
- adjacent support-wall strata worth adding to the dictionary;
- whether a found point is rigid, singular, or lies in a family;
- valuations leading to border degenerations; and
- which intrinsic matroid/quiver data stay constant across the component.

This is a post-hit diagnostic, not a feasibility prior. Failure to find a
unit minor does not reject the support. If the exact unit-minor target in
`cross_project_audit.md` §10 succeeds, it upgrades a verified point to an
all-characteristic local rigidity theorem under its integral hypotheses.

---

## 16. Exploration constellation F — higher-multiplicity cancellation

The clean graph is not monoidal. A tower-compatible theory must retain every
cell's full cancellation block

$$
\mathcal C_p=
\left\{(t_{g,p})_{g\ni p}:\sum_{g\ni p}t_{g,p}=\Phi_p\right\},
\tag{16.1}
$$

not choose one pairing and call it canonical.

In the unit sector, a fourfold junk block may have several pairings between
positive and negative occurrences. Pairings should be auxiliary resolutions
connected by recoupling moves. Possible algebraic homes include:

- a signed partition category;
- a special commutative Frobenius/hypergraph category;
- a braided partition category when crossings are retained; or
- a tensor-network factor graph that sums over pairing states.

This is where the inverted theory's copying, rig/bimonoidal, and categorical
arithmetic ideas become necessary rather than decorative. Kronecker fusion
would act on cancellation blocks and local Segre lattices. Transfer matrices,
fusion coefficients, block-state dimensions, and recoupling orbits could then
classify towers.

Only after this layer exists is a “cabling” or Kronecker law for a clean graph,
ribbon diagram, or sign budget well-posed.

---

## 17. Exploration constellation G — the corrected inverted carrier

The inverted carrier needs a dual-cell construction before embedding theory
can be applied.

### 17.1 Primal polytope versus monomial ports

$P_g$ has one **vertex** per monomial occurrence, whereas the proposed
inverted cell table calls a monomial a **2-cell**. For a $222$ gadget, the
cube has eight occurrence vertices but only six square facets. These cannot
be the same cell structure.

Plausible repairs include:

1. stabilize lower-dimensional $P_g$ to a typed 3-ball with zero scaffolding,
   then truncate every occurrence vertex and use the truncation facet as a
   monomial 2-port;
2. use a polar/normal-fan dual cellulation (the cube's polar octahedron has
   eight triangular faces); or
3. construct a regular neighborhood of an occurrence-indexed dual complex.

The construction must be functorial in the profile, equivariant under the
chart action, and compatible with semantic macrofaces. Profiles $111$ and
$112$ are lower-dimensional, so “expanded hemisphere of a 4-ball” requires
explicit stabilization rather than a picture.

### 17.2 Signed gluing

Arbitrary external-face gluing changes the face sum by its correction term.
Occurrence ports may be glued as cancellation faces only when their signed
coefficients anti-match, or when a signed relative cochain records the
interface. Thus sign/rational realization data selects legal gluing; topology
does not solve signability for free.

Dirty cancellation needs a resolution of the full block (16.1), not an
arbitrary pair matching.

### 17.3 Three different objects

- $P_g$ is the primal moment/Newton polytope of one rank-one support.
- $\mathcal K_W^{\rm port}$ would be the physical union of glued monomial
  2-ports in a
  promoted CW carrier.
- $\Gamma_W$ is the dual overlap graph in the clean twofold case.

$\Gamma_W$ cannot literally be the codimension-two singular set because it
has the wrong dimension. A future theorem may identify it as a dual nerve or
spine of a regular neighborhood.

### 17.4 The actual manifold gate

Gluing 4-balls along 2-disks does not automatically make the quotient
boundary a 3-manifold. A valid thickening needs local-link checks at interiors,
edges, vertices, and branch loci, plus compatible cyclic normal order and
framing. A circle normal bundle exists for a locally flat codimension-two
submanifold, not for an arbitrary branched 2-complex.

Once a literal finite carrier $\mathcal K_W^{\rm port}$ exists, its deleted
product and a Van Kampen-type embedding obstruction can be defined; that
branch does not require a manifold boundary. Only after a separate
local-link/thickening theorem may the program attach:

- a regular-neighborhood boundary 3-manifold;
- meridians and peripheral data;
- a circle normal bundle; or
- a classical framed link.

The Van Kampen obstruction and the link construction are parallel branches,
not a standard implication. A nonzero embedding obstruction prevents an
embedding; a zero obstruction neither chooses a unique embedding nor produces
a diagram in $\mathbb R^3$.

---

## 18. Exploration constellation H — ribbon and quantum diagnostics

There are two topological routes, and the cheaper one should come first.

### 18.1 Combinatorial/virtual route

Start from the exact presentation-relative rotations already exported by
`wiring_diagram.py`:

```text
wiring rotations --[bridge A]--> rotation system on labelled multinerve
                 --[bridge B]--> signed ribbon graph / medial virtual link
                 --[comparison theorems]--> graph polynomials and bracket traces
```

Bridge A must prove that operand/output rotations induce a consistent rotation
on the decorated overlap incidence object; bridge B must specify crossing,
framing, and sign conventions. The proved rooted-forest invariant
$\det(\Delta(\Gamma_W)+P)$ is a calibration target, but its comparison with a
ribbon-graph polynomial, and the latter's comparison with a medial virtual
bracket, are proposed theorems rather than automatic arrows. The grounded
matrix is not called Goeritz before such a theorem.

The twelve-crossing Strassen computation is small and worthwhile. Exact
Kauffman-bracket computation is not polynomial-time in crossing count in
general; only the bounded fixture is cheap. The bracket is also framed/regular-
isotopy data until the appropriate normalization and move theorem are fixed.

### 18.2 Geometric route

This route has three prerequisite levels.

1. A literal finite carrier already permits deleted-product/embedding
   obstruction experiments.
2. The local-link and thickening gates of §17 permit an abstract certified
   boundary 3-manifold and hence Turaev--Viro data for it.
3. A chosen or canonically controlled embedding, framing, and comparison with
   the wiring rotations are additionally required for meridians, peripheral
   systems, a classical framed link, a Goeritz theorem for $L^\pm$,
   Reshetikhin--Turaev link evaluations, and skein behavior under verified
   algebraic moves.

Declaring junk cells to be braidings is not enough. Copy/Frobenius structure,
distributivity, duality, twist, and the actual rotation system must be
compatible. Turaev--Viro weights solve Pachner identities and sum over
internal labels; the scalar face product is at most a boundary specialization
to be proved.

### 18.3 Classification scope

Until descent is proved under term gauge, target action, sandwich changes,
signed support moves, and embedding choices, a ribbon polynomial is a
presentation fingerprint. That can still be useful for corpus stratification
and heuristic ordering. It is not an algorithm invariant or rank bound.

---

## 19. Exploration constellation I — the rank-bound gate

The primary global geometry is the rank-one addition map and its closures, not
a knot polynomial and not an unnormalized convex hull. Rational exact rank
asks whether $M_n$ lies in the image on $\mathbb Q$-points of an $r$-term
addition map. Geometric constructibility is normally studied after base
change, while algebraic border rank asks for membership in the affine cone
over the corresponding projective secant closure. A closure equation can
prove both kinds of lower bound when it excludes the point. Membership in the
geometric constructible image gives an exact decomposition over
$\overline{\mathbb Q}$ but need not give one over $\mathbb Q$; membership only
known in the secant closure does not imply any exact decomposition.

For a numerical invariant $F$ to prove a rank lower bound, it needs at least:

1. **descent:** $F$ is a tensor invariant, or is unchanged under a complete
   presentation equivalence;
2. **uniform atom calibration:** $F(R)\le1$ for the full affine rank-one cone
   in the declared field/model, including arbitrary scalar multiples;
3. **subadditivity:** $F(T+S)\le F(T)+F(S)$, or an equivalent rank-cost
   inequality;
4. **scalar compatibility:** arbitrary term rescaling does not evade the atom
   bound;
5. **restriction/degeneration monotonicity** when those arguments are used;
   and
6. **multiplicativity or controlled supermultiplicativity** under Kronecker if
   an asymptotic result is intended.

Then an $r$-term decomposition implies $F(T)\le r$. Kronecker
multiplicativity alone only measures growth of a chosen tower presentation.

The following lower-bound programs remain distinct.

- global secant-closure equations, flattenings, Koszul/Young flattenings, and
  representation-theoretic obstructions, primarily suited to border bounds;
- rational addition-map image elimination and complete support/fiber covers
  for exact rank, with arithmetic control of rational points;
- typed substitution after proving its universal elimination premise;
- lifted parity/correlation or exact integer bounds for a declared unit chart,
  with the raw signed-atom collapse of §12 as a negative control;
- convex or SOS relaxations with an explicit normalization-to-rank theorem;
- tropical/valuation obstructions to secant membership; and
- a future categorical crossnorm calibrated on a tower-stable atom class.

The declared-unit-chart items are only chart lower bounds. They become tensor-
rank bounds only after a separate theorem puts every shorter arbitrary
decomposition into that chart or covers all other charts.

Support-Gram, $W_7$, and virtual-knot data currently fail descent under
nonmonomial sandwiches (`intrinsic_descent.md` §4). They cannot enter this
gate without a new invariant construction, perhaps by optimizing over the
entire presentation fiber rather than evaluating one representative.

---

## 20. The classification record

No single invariant is likely to classify all Strassen-like algorithms. The
atlas should assign a multi-coordinate record.

### 20.1 Local atom record

- typed support triple and profile;
- $P_g$, $A_g$, $\Lambda_g$, $\kappa(g)$;
- toric generators, primitive circuits, and secondary-fan data;
- flat sign states and local cost polynomial;
- E/N mask, goal pins, and chart stabilizer; and
- dual-cell promotion status.

### 20.2 Support-orbit record

- canonical word/multiset and exact chart action;
- matching, concrete seed tuple, stabilizers, and raw coverage;
- multiplicity-labeled overlap hypergraph;
- coupled-curvature key (6.4);
- residual, active domains, closure, and decoder intervals; and
- Lane-A parent or Lane-B work-unit provenance.

### 20.3 Fiber record

- literal occurrence order and $Q_W$;
- flexible/core split;
- localized ideal and chart-cover data;
- sign classes, charged dependencies, or rational components;
- factor reconstruction torsors;
- exact positive/negative/unknown status; and
- transport maps and proof scope.

### 20.4 Intrinsic and deformation record

- joint factor rank tables and oriented circuits;
- quiver ranks, cyclic characteristic polynomials, and stabilizer equations;
- support-fixed, full Brent-kernel, and sandwich-orbit tangent dimensions;
- chart-normal quotient and support-wall directions; and
- rigidity/unit-minor status.

### 20.5 Rewrite and enrichment record

- rewrite component and declared move catalog;
- path barrier, junk buffer, and fiber monodromy/endorelations;
- semantic macrocomplex and mesh map;
- overlap/ribbon/virtual diagram data;
- Fourier-collapse status, lifted dual certificates, and correlation width;
- only theorem-certified topological or categorical invariants.

Hashes authenticate these records but never replace full witnesses.

---

## 21. Feedback loops that are safe

The atlas is valuable because downstream work can improve upstream
exploration without silently becoming a prune.

### 21.1 Fiber to support search

- exact core-absorption theorems can turn support hits into automatic lifts;
- isomorphic coupled-core templates can reuse solver/certificate atlases;
- exact span, sign, or polynomial certificates can reject their declared
  support families;
- a convex exposed face can restrict local states only when an exact feasible
  dual and the branch's remaining term budget force equality; the raw atom
  body fails this test here, while a proved lifted face or parity cut may have
  authority; and
- measured core treewidth can choose a completion backend.

### 21.2 Known orbits to chart search

- a Smirnov chart hit supplies a new root and expected intrinsic signature;
- factor-rank and support-forced intrinsic contradictions can reject exact
  chart-intersection branches; and
- known tangent directions suggest useful coordinate frames.

### 21.3 Finalization to dictionary design

- chart-normal tangent directions identify missing supports;
- support-wall valuations suggest controlled cap enlargement;
- repeated fiber components suggest new canonicalization keys; and
- singular points motivate alternate primes or coefficient charts.

### 21.4 Topology/convexity to search

Presentation-relative convex, ribbon, or learned scores may order work. They
gain pruning authority only after a monotonicity, descent, or exposed-face
theorem covers the exact branch.

---

## 22. Non-identifications and stop rules

1. $P_g$'s occurrence vertices are not the inverted monomial 2-cells; a dual
   or truncation construction is missing.
2. The local $222$ support cube, global goal cube, and operand/wiring cube are
   three different objects.
3. $\Gamma_W$ is a dual overlap graph, not a two-dimensional singular set.
4. Gluing 4-balls along 2-disks does not automatically produce a 3-manifold
   boundary or circle bundle.
5. A Van Kampen obstruction does not choose a classical link diagram.
6. $L^\pm$ is a grounded Laplacian until a literal Goeritz theorem is proved.
7. The scalar face signature verifies the target but forgets rank syntax.
8. Rectangle flatness is toric factorability; it is not automatically an
   orientation-extension theorem for a 4-cell boundary.
9. The global gadget matroid's $F_7$, a word-local charged dependency, and an
   intrinsic factor-matroid circuit have different ground modules.
10. The decorated $W_7$ bridge is an incidence cross-calibration, not a chain
    equivalence or transfer of Hodge data.
11. Occurrence coordinates quotient term gauge but do not erase it from
    factor reconstruction or deformation theory.
12. Stabilizer $H^1$ obstructs an equivariant choice, not existence.
13. A proper saturated ideal is neither a rational witness nor an UNSAT
    certificate.
14. A localization pole is an uncovered boundary, not a survivor or a miss.
15. $\kappa$ is a workload coordinate, not a feasibility prune; coupled
    curvature is the relevant refinement.
16. Local toric circuits do not automatically generate global dictionary
    moves.
17. A Plan-7 mod-two RREF row is not automatically an integral circuit or a
    Segre-ideal generator.
18. The local relation lattice followed by occurrence summation is not a
    chain complex. The additive cell multinerve and a Zariski localization
    Čech cover are genuine but different constructions.
19. Markov connectivity in a multiset fiber does not imply connectivity in a
    clean, distinct-support, weight-filtered subspace.
20. Clean cancellation graphs and sign budgets are not Kronecker-stable.
21. The raw cap-two signed-atom gauge is already fixed at $n^3/2$. Every
    completed GF(2)-valid $q_{\rm goal}=0$ word passes its local Minkowski
    relaxation, as do goal-pinned partial roots when distinctness and global
    correlations are relaxed; tensor-cell linear inequalities cannot restore
    the discarded information.
22. A generic atomic norm measures normalized coefficient mass, not arbitrary
    tensor rank.
23. Substitution needs a universal elimination theorem to add killed terms to
    a lower bound.
24. Multiplicativity without descent, atom calibration, and subadditivity is
    not a rank lower bound.
25. A virtual or ribbon invariant of one presentation is not invariant under
    sandwich or tensor syzygy moves by default.
26. Turaev--Viro is not merely the current scalar state sum one dimension up;
    its categorical weights and Pachner identities are additional structure.
27. Rational exact rank is membership in the addition-map image on
    $\mathbb Q$-points; geometric constructibility enters only after base
    change. Algebraic border rank is membership in the corresponding secant
    closure. None of these statements substitutes for another.
28. A GF(2) support search does not cover every dirty rational support chart.
29. Local Segre quadrics do not imply low-degree global secant equations;
    eliminating summand and support variables can raise degree sharply.
30. No bounded work unit, solver timeout, or unexplored denominator boundary
    is a family exclusion.

---

## 23. Candidate future plans grown from this seed

These are independent research-plan shapes, not an execution order.

### P8-A — disjoint-core rational discovery

Center the all-distance-one, minimum-square-seed, flexible-fringe theorem of
§7. The scientific question becomes pure GF(2) support existence in a large
exact family whose every hit has a deterministic integral lift.

**Viable payoff:** a rational 23-term U3 presentation, or an exact exclusion
of the theorem-relevant family after every flexible-fringe completion over
all 706,239 matching roots—not merely the roots themselves—has been covered.

### P8-B — coupled-curvature atlas

Classify small core overlap hypergraphs, derive absorption/elimination
templates, and connect them to Plan-7 orbit records and localized proof
atlases.

**Viable payoff:** a hierarchy of dirty families solved without a generic
23-term nonlinear backend.

### P8-C — U2 Fourier--parity closure calibration

Use the exact $\nu_2(M_2)=4$ collapse as the negative control, then build the
lifted selection/sign factor graph with residual cocircuit cuts, charged
$\Lambda_g$ cuts, and bounded-width joint marginals. Seek the smallest level
that rejects the 60 noncompleting seeds and, for each of the four completing
seeds, recovers its unique six-gadget wheel completion and the eight
gauge-quotient occurrence-signing classes per leader. Transport certificates
only under $G_{16}$ or another action with explicitly proved signed
naturality.

**Viable payoff:** a correlation-aware finite-chart classifier that retains
the information erased by the atom polar and can be tested responsibly on U3
tuple strata.

### P8-D — complete unit-fiber moves

Use signed atoms, Lawrence/toric liftings, and global relation discovery to
seek a Markov/Graver basis for a declared unit chart. Attach sign fibers and
coherence cells to the resulting rewrite graph.

**Viable payoff:** complete generation or normal forms for a bounded class of
Strassen-like algorithms, repairing Lane A's incompleteness in that class.

### P8-E — Smirnov bidirectional atlas entry

Solve the common-sandwich cap-two intersection with exact intrinsic filters
and localized proof coverage, then normalize any hit into the occurrence
atlas.

**Viable payoff:** a known 23-term rational orbit entering the chart without
waiting for broad support-first production.

### P8-F — support-wall and deformation atlas

Use verified points to map chart-normal sandwiches, tropical walls, and
adjacent exact-support strata; seek component and rigidity classifications.

**Viable payoff:** a principled enlargement of the search chart and a local
moduli classification.

### P8-G — higher-multiplicity monoidal cancellation

Replace clean edges by full cancellation blocks, define recoupling coherence,
and determine Kronecker fusion rules before attempting tower invariants.

**Viable payoff:** the first type-correct setting for multiplicative
classification down Strassen towers.

### P8-H — dual-cell/ribbon calibration

Construct and verify the occurrence-port dual cellulation on U2 leaders,
prove local-link conditions or remain virtual, and test descent of
ribbon/forest refinements under declared moves.

**Viable payoff:** richer post-hit fingerprints and, only after further rank
gates, a candidate monoidal invariant.

### P8-I — global exact-rank and border-rank program

Treat the cap-two atlas as one chart family inside the full fixed-target
decomposition atlas. Combine rational addition-map image covers for exact
rank with secant-closure equations for border rank, typed substitution
premises, intrinsic invariants, and chart-cover arguments.

**Viable payoff:** an actual rank lower bound or global classification theorem,
which no presentation-dependent topological statistic can substitute for.

---

## 24. Final picture

The most ambitious coherent program is not “topologize the current search.”
It is:

```text
essential fixed-target rank-one addition fiber
└── all ordered exact-support multiset charts W
    ├── Plan-7 cap-two subatlas entrance
    ├── known-orbit/common-frame entrance
    └── global coefficient-geometry entrance
         |
         local Segre constraints Lambda_g
              ∩ additive occurrence constraints Q_W
         |
         exact fibers -> flexible absorption / coupled-curvature cores
         |
         exact witnesses and obstructions
         ├── invertible chart transport -> quotient stack -> components/moduli
         └── rewrite spans + degeneration arrows -> correspondence/compactification
                                                        |
                           optional lifted-convex / dual-cell / ribbon / monoidal
                           enrichments, each behind its own descent gate
```

This arrangement gives each existing idea its strongest lawful role.

- Plan 7 supplies the finite support base and exact bounded services.
- The cross-project audit supplies the coefficient fiber, curvature
  elimination, transport contracts, and certificate architecture.
- The inverted product-of-simplices supplies the local relation polytope,
  circuit geometry, semantic macrofaces, and possible dual-cell promotion.
- Rewrite, Morse, and categorical ideas organize relations among
  presentations and among proofs.
- Deformation and intrinsic data classify verified points and redesign the
  atlas.
- Ribbon and state-sum constructions become downstream diagnostics after
  their carrier and descent theorems.
- Exact-rank and border-rank lower bounds remain governed respectively by the
  addition-map image and its secant closure, together with the full rank-bound
  gate.

The likely “true mechanism” is therefore the local relation constraints from
$\Lambda_g$ intersected with the additive map $Q_W$: local multiplicative
rigidity meeting global additive cancellation, not two differentials of one
complex. The first viable new solution path is the case where this
coupling disappears—the disjoint low-seed core of §7. The broader research
program is to classify exactly when it disappears, when it has bounded
complexity, and when its residual interactions create new families,
obstructions, or moduli of Strassen-like algorithms.
