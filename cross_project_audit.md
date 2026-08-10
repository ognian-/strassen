# Cross-project audit — theorem-level imports from `~/theory/matrix/`

> Companion to `plan6_postmortem.md` and `plan-7.md`. This document supersedes
> the earlier audit. It was rebuilt from parallel algebraic, computational, and
> adversarial readings of the alternative matrix project, followed by direct
> replays against this repository.
>
> The governing question is deliberately narrow: **which results from the
> alternative project become correct, useful statements about the cap-2
> decomposition search after every module, field, support chart, affine right
> hand side, and symmetry action has been identified?** Similar vocabulary or
> matching dimensions do not count as a transfer.

Status labels used below:

- **[Imported-T]** — a proved result in the alternative project applies after
  the displayed identification;
- **[Cross-T]** — a theorem proved here by combining results from the two
  projects;
- **[Exact]** — recomputed on frozen repository data or on a
  checksum-verified payload declared by this repository;
- **[Engineering]** — a sound implementation consequence, not a new theorem;
- **[Open]** — a concrete experiment with a stated failure boundary; and
- **[No-transfer]** — an attractive analogy that does not supply a lawful map
  or prune.

When labels are joined by `+`, each applies to the corresponding component of
the statement; the combination does not promote an open component to a
theorem.

## 1. Executive result

The alternative project does contain deep and useful ingredients, but the
three headline claims in the previous version of this audit were not those
ingredients. The strongest transfers are these:

| priority | connection | status | immediate use here |
|---:|---|---|---|
| 1 | fixed-word **occurrence–Segre fiber** | [Cross-T] | correct arbitrary-rational dirty-lift object |
| 2 | **flexible-profile / curvature-core elimination** | [Cross-T+Exact] | proves a large dirty class liftable and shrinks dirty systems containing flexible terms |
| 3 | Mackey \(E/N\) orbitals become the exact **Hamming seed compiler** | [Cross-T+Exact] | stratifies all 233,107,875 tight matchings before orbit search |
| 4 | split projectors and cokernels become **residual and sign decoders** | [Cross-T+Engineering] | sound span compression, affine projection, and replayable witnesses |
| 5 | affine naturality becomes the **symmetry transport contract** | [Imported-T] | makes representative-level exclusion genuinely orbit-wide |
| 6 | Strassen's two models share a **decorated \(W_7\)** and a six-dimensional chart-normal space | [Cross-T+Exact] | cellwise and tangent-level cross-calibration, not merely matching numerology |
| 7 | Fitting/localization/unit methods give a **dirty UNSAT compiler pattern** | [Engineering+Open] | exact algebraic certificates with explicit boundary coverage |
| 8 | the \(M_2\) unimodular deformation proof gives a **post-hit \(U_3\) upgrade** | [Engineering+Open] | all-characteristic rigidity and smoothness, if new unit minors exist |
| 9 | factor-rank descent gives **three pinned-orbit no-goes** | [Cross-T+Exact] | Courtois–Bard–Hulme, Laderman, and Oh–Kim–Moon cannot meet the cap-2 chart |
| 10 | the **Smirnov common sandwich intersection** survives | [Open] | the only live pinned-orbit-to-chart system |

The principal correction is equally important:

> The alternative project's incidence-lattice Smith theorem solves one
> specified rank-one weighting. It does **not** solve an additive sum of 23
> rank-one tensors. The dirty lift problem is a fiber of a product of Segre
> tori under an occurrence-summing map; its surviving equations are nonlinear.

This distinction turns the alternative project from a supposed magic SNF
solver into something more useful: a precise local geometry, a disciplined
elimination/certificate architecture, and several exact compilers for the
global search.

## 2. Corrections to the previous audit

### 2.1 One-term Smith holonomy is not a dirty-word solver

`~/theory/matrix/stratified_segre_holonomy_adapter.md`, Propositions 4.4–4.5,
tests whether one nonzero weighting on one sparse support is one decomposable
tensor. The source itself states the boundary explicitly:
`phase_holonomy_campaign_extensions.md` §2.2 calls it a complete **one-term**
theorem and says that sums and cancellation are where it stops.

For the present dictionary every term support is already a full Cartesian
box. Its one-term factorability is governed by the Segre swap quadrics and is
automatic for the coefficient variables produced from three factors. The
global question is instead

$$
\sum_{g:p\in\mathcal B_g} t_{g,p}=\Phi_p,
$$

which is additive across terms. Applying one Smith form per term says nothing
about these sums; applying a single incidence map to the aggregate would ask
whether \(M_3\) itself were rank one.

The sparse square-class example

$$
\{000,011,101,110\}
$$

from the alternative project is therefore not a termwise obstruction in this
chart: it is not one of this dictionary's exact Cartesian supports.

### 2.2 Theory-3 signs are not coefficients in \(\mathbb F_2^\times\)

The previous audit called the clean sign system a field-\(\mathbb F_2\) shadow
of multiplicative holonomy. That is false because
\(\mathbb F_2^\times=\{1\}\). Theory-3 uses exponents for the sign character

$$
\{\pm1\}\cong C_2,
$$

so addition modulo two encodes multiplication of rational signs. The lawful
relationship is reduction of an **integer character lattice** modulo two, not
base change of factor coefficients to \(\mathbb F_2^\times\).

Moreover, a local relation for one term and a charged dependency after
occurrences have been summed live in different modules. Their exact bridge is
the occurrence map in §3.4 below; they are not automatically the same kernel.

### 2.3 \(M_2\) rigidity is not a \(U_3\) search prior

The alternative theorem freezes one ordered Strassen representative. It does
not imply that a 23-term \(M_3\) point is regular, isolated modulo gauge, or
even present in this cap-2 chart. The current repository also already has the
substantial infrastructure that the old audit claimed was absent:
`n3_sparse_tangent.py` constructs the \(729\times621\) Jacobian, gives exact
\(\mathbb Q\) rank certificates from a modular lower minor plus an exact
rational kernel, and compares it with the 73-parameter action.

What transfers is only the stronger **unimodular-minor and smoothness proof
pattern**, after a candidate has been found. Section 10 states the conditional
test precisely.

### 2.4 Capacity and support-alias results do not prune this search

`sector_capacity_globality_audit.md`, SCGA-C, concerns a fixed ambient linear
lower-bound map that factors through the 27 classical tensor coordinates. A
restricted dictionary exact-cover search is not such a map. SCGA-C therefore
does not explain the weakness of the incidence arithmetic, and the alternative
project's Koszul/capacity computations cannot replace `delsarte_lp.py`.

Nor did the alternative campaign prove that every possible linear method caps
below 23: it closed named, bounded families. A failure to prove a lower bound
is not an existence prior for a decomposition.

These capacity results remain valuable negative knowledge for global
lower-bound work, but they have no direct branch-pruning authority here.

## 3. The common exact object: a product of Segre tori over occurrences

Let \(W\) be a fixed word. For each selected gadget \(g\), write its exact
support box as

$$
\mathcal B_g=I_g\times J_g\times K_g.
$$

Introduce a nonzero occurrence variable \(t_{g,p}\in\mathbb Q^\times\) for
every pair \((g,p)\) with \(p\in\mathcal B_g\). Keeping occurrences separate
is essential: two terms that touch the same physical tensor cell still have
two coefficient variables.

### 3.1 Local term variety

Let \(X_g^\circ\subset(\mathbb G_m)^{\mathcal B_g}\) be the exact-support
Segre torus. It is cut out by the \(2\times2\) minors of all three mode
flattenings, equivalently all one-coordinate swap quadrics, for example

$$
t_{ijk}t_{i'j'k'}-t_{i'jk}t_{ij'k'}=0,
$$

and the analogous \(I\)-\(K\) and \(J\)-\(K\) equations. By
`stratified_segre_holonomy_adapter.md`, Theorems 4.1, 4.3, and 8.3, these
conditions are complete for a full box and reconstruct rational factors from
any rational nonzero occurrence point by choosing a pivot.

Let

$$
Q_W:\bigoplus_{g\in W}\mathbb Q^{\mathcal B_g}
   \longrightarrow \mathbb Q^{729}
$$

sum all occurrences above each physical cell. Then the exact fixed-support
lift fiber is

$$
\boxed{
\mathcal L_W=
\left(\prod_{g\in W}X_g^\circ\right)\cap Q_W^{-1}(\Phi_3).
}
\tag{A1}
$$

Let \(R_W=\mathbb Q[t_{g,p}]\), let \(J_W\subset R_W\) be the sum of the
cell equations and local Segre ideals below, and put
\(s=\prod_{g,p}t_{g,p}\). The exact open scheme is
\(\operatorname{Spec}((R_W/J_W)_s)\). Its contraction back to \(R_W\) is the
saturated ideal

$$
\boxed{
I_W=J_W:s^\infty=
\left(
 \left\langle\sum_{g:p\in\mathcal B_g}t_{g,p}-\Phi_{3,p}\right\rangle_p
 +\sum_g I_{\rm Seg}(\mathcal B_g)
\right):s^\infty.
}
\tag{A2}
$$

### 3.2 Fixed-support lift theorem [Cross-T]

For a word \(W\), the following are equivalent:

1. \(W\) has an exact rational realization with exactly the declared nonzero
   entries in every factor;
2. \(\mathcal L_W(\mathbb Q)\ne\varnothing\); and
3. the additive cell equations and every local Segre swap equation admit a
   rational solution with all occurrence coordinates nonzero.

The forward direction expands each rank-one term into its occurrence
coefficients. The reverse direction reconstructs three rational factors for
each full box and then uses \(Q_Wt=\Phi_3\). Occurrence coordinates quotient
the two term-gauge directions automatically: different factorizations of the
same occurrence tensor do not enlarge (A1).

This is the correct arbitrary-magnitude rational extension of theory-3's
clean sign layer. The full-box Segre statement itself works over other fields,
but the later rational-sign comparison has its declared characteristic-zero
scope.
It also gives a better dirty solver presentation than the present
scalar-times-three-sign parameterization: the equations are linear cell sums
plus quadratic binomials, with nonzeroness handled by localization.

### 3.3 Certificate boundary

The proposed algebraic-closure/unit backend must retain a three-valued result
type:

- a rational point of (A1), followed by factor reconstruction and Brent
  replay, is a **verified rational witness**;
- \(1\in I_W\), replayed from the original equations by either an identity
  \(s^N\in J_W\) or a Rabinowitsch identity
  \(1\in J_W+\langle zs-1\rangle\), is **verified algebraic UNSAT**, hence
  also rational UNSAT; and
- every other solver result is **unknown**.

A proper saturated ideal can have no rational points, so “not unit” is not a
positive result. A timeout, a bad pivot, a failed localization, or absence of
a Gröbner/SMT backend is likewise unknown **for this backend**. A separate
replayable real, \(p\)-adic, valuation, or power-class obstruction could prove
rational UNSAT without making the ideal a unit. The alternative repository
contains no ready-made SAT/SMT/ILP proof backend that changes this boundary.

### 3.4 Exact relation to the clean sign system

For one term let

$$
A_g:\mathbb Z^{\mathcal B_g}
   \longrightarrow\mathbb Z^{I_g\sqcup J_g\sqcup K_g},
\qquad e_{ijk}\mapsto e_i+e_j+e_k.
$$

Its transposed character map, reduced modulo two, is theory-3's local
entry-to-occurrence sign map. Taking the direct sum over terms and then
aggregating occurrences gives exactly

$$
M_W=Q_WB_W.
$$

Consequently a word-level row dependency obeys

$$
y\in\ker M_W^{\mathsf T}
\quad\Longrightarrow\quad
Q_W^{\mathsf T}y\in\bigoplus_g\ker B_g^{\mathsf T}.
\tag{A3}
$$

Equation (A3) is the lawful local-to-global relation: a charged dependency is
a family of local relations glued through physical occurrences. It is not a
single one-term Smith relation.

On a clean word, taking rational signs maps (A1) to the binary affine system;
conversely a binary sign solution itself gives a \(\{\pm1\}\)-valued rational
point. Thus theory-3's clean rational-lift equivalence remains exact. For a
leader, the oriented integer character matrix in **factor coordinates** has
Smith form \(1^{19}\), so its solution fiber is a split connected
17-dimensional torus: 14 term gauges plus three relative diagonal sandwich
directions. The occurrence formulation (A1) has already quotiented the 14
term-gauge fibers, so the corresponding clean leader occurrence fiber is
three-dimensional. Neither dimension statement extends to dirty additive
fibers.

## 4. New theorem: flexible profiles and the curvature core

For a cap-2 profile \((a,b,c)\), define the local curvature load

$$
\kappa(a,b,c)=abc-(a+b+c-2).
$$

This quantity is the exact lawful remnant of the alternative incidence-lattice
theory. For the full box, the integer incidence map of §3.4 has

$$
\operatorname{rank}A_g=a+b+c-2,
\qquad
\kappa(a,b,c)=\operatorname{rank}_{\mathbb Z}\ker A_g
=\operatorname{codim}\!\left(
X_g^\circ\subset(\mathbb G_m)^{abc}
\right).
$$

Thus \(\kappa\) is the rank of the local character-relation lattice: it
measures how many independent torus directions are constrained, although it
need not equal the number of generators in a chosen Segre ideal presentation.

The profile table is

| profile | 111 | 112 | 121 | 122 | 211 | 212 | 221 | 222 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| \(\kappa\) | 0 | 0 | 0 | 1 | 0 | 1 | 1 | 4 |

Call \(111,112,121,211\) **flexible** and the other four profiles the
**curvature core**. A flexible box has at most one varying leg, so it has no
nontrivial character-relation lattice or Segre swap equation: every assignment
of nonzero occurrence weights factors. Profiles \(122,212,221\) each have one
independent relation direction, while \(222\) has four.

### 4.1 All-flexible lift theorem [Cross-T]

Every GF(2)-valid word made entirely from flexible profiles has an explicit
integral \(\{\pm1\}\) lift on the same support.

**Proof.** At a physical cell \(p\), let \(m_p\) be its occurrence
multiplicity and \(T_p=\Phi_{3,p}\in\{0,1\}\). GF(2) validity says
\(m_p\equiv T_p\pmod2\). Give

$$
\frac{m_p+T_p}{2}
$$

occurrences sign \(+1\), and the remaining
\((m_p-T_p)/2\) occurrences sign \(-1\). Their integer sum is \(T_p\).
Assignments at different cells are independent, and every flexible term
factors because only one leg can vary. Hence the resulting factors replay the
integer Brent equations. \(\square\)

This is the first exact theorem here that reaches a genuinely dirty locus; it
is stronger than a sign-only heuristic and requires no external solver.

### 4.2 Replayed dirty fixture [Exact]

`u3_search_check.py::DIRTY_EXPORT_FIXTURE` has weight 30,
\(q_{\rm goal}=1\), profile inventory

$$
27\times111+3\times112,
$$

and cell-multiplicity histogram

$$
\{1:26,\;2:2,\;3:1\}.
$$

The cellwise construction above produces only coefficients in
\(\{-1,0,1\}\). Reconstructing factors and calling the exact rational
`check_brent` succeeds. The existing v1 `U3LiftCertificate` can represent the
witness with unit term scalars.

Therefore this fixture should no longer assert only “export/unknown.” It is a
positive regression for a deterministic `flexible_lift` adapter. A second
dirty fixture containing at least one \(122/212/221/222\) term must remain to
exercise the genuinely nonlinear route.

### 4.3 Exact curvature-core projection over \(\mathbb Q\) [Cross-T]

For a general word, let \(f_p\) be the number of flexible occurrences at cell
\(p\). After assigning the core occurrence weights, put

$$
r_p=\Phi_{3,p}-
\sum_{\substack{g\text{ core}\\p\in\mathcal B_g}}t_{g,p}.
$$

Eliminating all flexible occurrence coordinates gives exactly:

| flexible occurrences \(f_p\) | residual condition |
|---:|---|
| 0 | \(r_p=0\) |
| 1 | \(r_p\ne0\) |
| at least 2 | no condition |

For \(f_p=1\), exact support forces the sole value to be nonzero. For
\(f_p\ge2\), every rational number is a sum of \(f_p\) nonzero rationals;
because the flexible local varieties impose no cross-cell relation, these
choices are independent.

This is an exact statement about rational points and a constructible
projection. The \(f_p=1\) case is open, not a closed elimination equation.
It is not field-uniform—for example two nonzero elements of \(\mathbb F_2\)
cannot realize every residual.

### 4.4 Consequence for the tight weight-23 lane [Exact+Engineering]

Inside the current \(U_3\) dictionary the flexible subdictionary has

$$
(N_0,N_1,N_2)=(8{,}802,675,0),
$$

including exactly 25 flexible one-goal columns at each goal. Every two-goal
seed has positive curvature. The other 17,010 one-goal columns—630 per
goal—also have positive curvature, so flexibility is not automatic. This
exposes a restricted but exact sublane of
the tight \((q_{\rm goal},z,u,s)=(0,0,19,4)\) stratum:

> choose four nonlinear seed boxes and require the 19 one-goal columns to come
> from the flexible subdictionary, so their variables eliminate cellwise.

On this sublane the dirty algebraic problem is controlled by a four-term core,
not by all 23 terms. General tight words may use positive-curvature one-goal
columns and do not enjoy this reduction. Define the word's workload

$$
\kappa(W)=\sum_{g\in W}\kappa(g).
$$

It is invariant under the declared coordinate/permutation chart group and is
a solver-ordering and family-stratification key, not a feasibility prune.
Arbitrary sandwich equivalence can change support profiles. When the
flexible-fringe restriction is combined with the
lowest-curvature all-distance-one seeds, the nonlinear core has four
codimension-one boxes, 16 occurrence variables, and total curvature four.

## 5. Mackey orbitals become the exact seed compiler

The alternative Mackey compiler organizes a product action by \(E/N\) masks:
coordinates are **equal** or **not equal**. The current target group

$$
G=(S_3^3)\rtimes S_3
$$

acts on the 27 goal triples in exactly this way. The outer \(S_3\) fuses the
three masks of a given Hamming distance at the root, but the full mask must be
retained after a stabilizer has fixed other data.

### 5.1 Exact pair and seed table [Exact]

| mask | Hamming distance | unordered goal pairs | two-goal columns per pair | distinguished low-curvature column |
|---|---:|---:|---:|---|
| EEN | 1 | 27 | 9 | \(1\times122\), plus \(8\times222\) |
| ENE | 1 | 27 | 9 | \(1\times221\), plus \(8\times222\) |
| NEE | 1 | 27 | 9 | \(1\times212\), plus \(8\times222\) |
| ENN | 2 | 54 | 1 | \(1\times222\) |
| NEN | 2 | 54 | 1 | \(1\times222\) |
| NNE | 2 | 54 | 1 | \(1\times222\) |
| NNN | 3 | 108 | 1 | \(1\times222\) |

For a fixed goal this gives

$$
6\cdot9+12+8=74
$$

two-goal root choices, recovering the Plan-6 root count for structural—not
accidental—reasons. Distance-two and distance-three pairs have forced seeds;
only distance-one pairs branch nine ways.

### 5.2 Complete four-matching stratification [Exact]

Let \((\nu_1,\nu_2,\nu_3)\) count the four matching edges of Hamming distances
1, 2, and 3. Direct enumeration gives all 15 strata:

| \((\nu_1,\nu_2,\nu_3)\) | matchings |
|---|---:|
| (0,0,4) | 2,186,757 |
| (0,1,3) | 12,697,884 |
| (0,2,2) | 28,150,740 |
| (0,3,1) | 28,246,320 |
| (0,4,0) | 10,823,058 |
| (1,0,3) | 6,338,088 |
| (1,1,2) | 27,940,788 |
| (1,2,1) | 41,783,040 |
| (1,3,0) | 21,199,968 |
| (2,0,2) | 7,089,444 |
| (2,1,1) | 21,041,532 |
| (2,2,0) | 15,884,343 |
| (3,0,1) | 3,614,220 |
| (3,1,0) | 5,405,454 |
| (4,0,0) | 706,239 |
| **total** | **233,107,875** |

A matching with \(\nu_1\) distance-one edges has \(9^{\nu_1}\) concrete seed
tuples. Hence the tight layer contains exactly

$$
\sum_M9^{\nu_1(M)}=15{,}731{,}678{,}979
$$

raw concrete seed tuples before junk interaction. Aggregating by \(\nu_1\):

| \(\nu_1\) | matchings | concrete tuples |
|---:|---:|---:|
| 0 | 82,104,759 | 82,104,759 |
| 1 | 97,261,884 | 875,356,956 |
| 2 | 44,015,319 | 3,565,240,839 |
| 3 | 9,019,674 | 6,575,342,346 |
| 4 | 706,239 | 4,633,634,079 |

Since every orbit under the order-1,296 target group has size at most 1,296,
there are at least 179,868 matching orbits and 12,138,642 concrete-tuple
orbits. This proves that tuple
materialization is a qualitatively larger problem than matching generation;
Plan 7 needs lazy generation, stabilizer-local branching, and early structural
cuts rather than a flat seed list.

### 5.3 Curvature-refined seed polynomial [Cross-T]

For a fixed matching, the seed-curvature enumerator is

$$
(x+8x^4)^{\nu_1}x^{4(4-\nu_1)}.
\tag{A4}
$$

Each distance-one edge has one curvature-one and eight curvature-four choices;
every other edge is forced curvature four. The minimum possible seed curvature
is

$$
16-3\nu_1.
$$

The all-distance-one/minimum-seed root family is therefore an exact,
meaningful first production interval:

- 706,239 raw matching roots;
- one minimum-curvature seed tuple per matching;
- at least 545 target-group orbits; and
- four codimension-one core terms, total curvature four.

Combined with the flexible-fringe restriction of §4.4, this family is large
enough to be scientifically meaningful while its dirty nonlinearity is
minimal. Failure on it excludes only that explicitly restricted invariant
family, not the full weight-23 stratum.

### 5.4 Safe compiler import

The Mackey transfer is combinatorial. The characteristic-zero averaging
idempotents used elsewhere in the alternative project are not portable to
GF(2) when the group order is even. Plan 7 should ingest only:

1. the \(E/N\) mask compiler;
2. exact pre-orbit stratum counts as regression identities;
3. setwise-stabilizer refinement after each matching choice;
4. automatic commitment of the unique distance-two/three seeds; and
5. the low-curvature versus inflated distance-one type.

A Hamming-distance histogram is a useful stratum key, not a complete orbit
classifier.

## 6. Split projectors: one algebraic pattern, two live search uses

The alternative polynomial-kernel campaign repeatedly certifies a basis,
left inverse, and projector by

$$
CB=0,\qquad DB=I,\qquad P=BD,\qquad P^2=P.
\tag{A5}
$$

The identities, rather than a preferred pivot frame, are the transferable
ingredient.

### 6.1 Residual-span decoder [Cross-T+Engineering]

For one frozen active pool over GF(2), choose a canonical full-column-rank
basis

$$
B:\mathbb F_2^r\hookrightarrow\mathbb F_2^{729}
$$

for its column span, a left inverse \(D\), and \(P=BD\).

- A residual \(R\) is attainable only if \(PR=R\). If the \(i\)-th coordinate
  of \((I-P)R\) is nonzero, then
  \(\lambda=e_i^{\mathsf T}(I-P)\) satisfies
  \(\lambda B=0\) and \(\lambda R\ne0\), giving a separator bound to the
  active pool.
- If \(PR=R\), replace every active mask \(c\) by the exact \(r\)-bit key
  \(Dc\), and replace \(R\) by \(DR\). Since \(D\) is injective on the span,
  subset-XOR equality is preserved exactly.

This joins Plan 7's residual-span rejection and its MITM decoder. It can make
hash keys dramatically shorter without identifying two word states. Collision
lists must retain every preimage subset, and every decoder hit must be
re-XORed in 729 coordinates before the candidate gate.

### 6.2 Exact existential sign projection [Cross-T]

For a partial signed system split into eliminated/internal variables \(u\)
and retained boundary variables \(v\),

$$
A_Iu+A_Bv=b,
$$

existence of \(u\) is equivalent to

$$
[b-A_Bv]=0\quad\text{in }\operatorname{coker}A_I.
\tag{A6}
$$

Over GF(2), a basis \(L\) of the left nullspace of \(A_I\) emits the complete
projected affine system

$$
LA_Bv=Lb.
\tag{A7}
$$

This is precisely the missing middle of the Plan-6 chain

```text
closure -> demand equations -> existential projection -> charged dependency.
```

Equations (A6)–(A7) hold for arbitrary \(A_I\); when solvable, the internal
solution fiber is a torsor under \(\ker A_I\), not a unique point. To invoke
the injective split-slaving statements PRX-C and PRX-D from
`phantom_repair_campaign_extensions.md`, first quotient the internal variables
by \(\ker A_I\), or choose a complement on which \(A_I\) injects into its
image. Those results justify changing that splitting gauge; they do not
license dropping the affine right hand side.

### 6.3 Occurrence and affine provenance are mandatory

Compression must retain physical occurrence labels until after the relation
module and RHS have been formed. Two literal rows can have the same
homogeneous coefficients and different affine demands; collapsing them first
can erase an immediate charged dependency.

Likewise, if an oriented junk pair is encoded as

$$
(o_0,o_1)=(u,u+1),
$$

reversing its occurrence order sends \(u\mapsto u+1\). A bare homogeneous
matrix or digest misses this affine offset. Every projected-state record must
bind:

- the closure proof and active domain;
- physical occurrence ordering and boundary orientation;
- retained/eliminated variable provenance;
- the matrices \(A_I,A_B\) and RHS \(b\);
- the splitting/projector identities; and
- reconstruction data or a charged left witness.

## 7. Affine naturality is the symmetry proof contract

`core_framework_campaign_interplay_audit.md`, CIA-V6-A, transfers directly.
For a symmetry arrow \(s\to t\), a decorated affine system

$$
C_s:X_s\to Y_s,\qquad b_s\in Y_s
$$

may be transported only with coherent isomorphisms satisfying

$$
C_tU_X=U_YC_s,
\qquad
b_t=U_Yb_s.
\tag{A8}
$$

Then kernels, images, cokernels, solution torsors, and obstruction classes
transport. A charged certificate transports contragrediently:

$$
\lambda_t=\lambda_sU_Y^{-1},
\qquad
\lambda_t(b_t)=\lambda_s(b_s).
\tag{A9}
$$

### 7.1 Two direct applications

1. **Residual span:** \(C_s\) is the active-column map and \(b_s=R_s\).
   Canonicalization must move both the active pool and the residual.
2. **Projected sign system:** \(C_s\) is the retained affine sign map and
   \(b_s\) is the closed-cell demand. Canonicalization must also move
   occurrence order, orientations, closure evidence, and reconstruction
   gauges.

Thus an orbit-wide **affine** exclusion needs three separately replayable
facts:

```text
L — the literal representative interval was solved correctly;
A — augmentation and orbit arithmetic exhaust the declared family;
N — the complete decorated state and certificates transport naturally.
```

Representative exhaustion plus an orbit-size sum proves nothing about an
affine sign prune if \(N\) is absent.

### 7.2 Stabilizer \(H^1\): useful warning, not a prune [Cross-T]

The alternative source presents CIA-V7-A as a candidate-general statement, so
the small specialization needed here is rederived rather than imported. First
verify a coherent stabilizer action and a nonempty solution/certificate fiber
\(T\), which is a torsor under the homogeneous kernel \(K\). Choose
\(t_0\in T\) and put \(a_h=U_h(t_0)-t_0\in K\). Coherence gives
\(a_{gh}=a_g+g\cdot a_h\); changing \(t_0\) changes \(a\) by a coboundary.
Thus \([a]\in H^1(H,K)\) is well-defined, and it vanishes exactly when a
translate of \(t_0\) is fixed by the stabilizer.

This matters for canonical witness selection and post-hit symmetry. It warns
against imposing “the coefficients must be stabilizer-invariant,” which can
create false negatives even when the support orbit is valid. It never proves
that the fiber is empty. Averaging a solution is especially unsafe in
characteristic two.

This \(H^1\) is also not theory-2's fixed-section class: the groups, modules,
and filtration stages differ, and no comparison map has been proved.

### 7.3 Nonlinear ideal transport needs a stronger gate

CIA-V6-A transports two-term affine module data. It does not by itself
transport the nonlinear localized ideal (A2). For a symmetry
\(\gamma:W\to W'\), orbit-wide dirty UNSAT additionally requires an explicit
ring isomorphism

$$
\theta_\gamma:R_W\overset\sim\longrightarrow R_{W'}
$$

that permutes physical occurrence variables and satisfies all of:

$$
\theta_\gamma(J_W)=J_{W'},
\qquad
\theta_\gamma(s_W)=s_{W'},
\qquad
\theta_\gamma(J_W:s_W^\infty)
=J_{W'}:s_{W'}^\infty.
\tag{A9b}
$$

The first equality must be checked on the literal cell equations **with their
RHS** and on the full local Segre generator modules. It cannot be inferred
from support covariance or homogeneous ranks.

Transporting a serialized unit certificate is stronger still. Given

$$
s_W^N=\sum_i a_i f_i,
$$

the transporter must supply exact expansions of every
\(\theta_\gamma(f_i)\) in the declared destination generator list, transport
the coefficients, and replay the resulting identity. Abstract equality of
ideals does not transport a compiler's pivots, substitutions, or literal
certificate bytes.

Accordingly, the orbit-exclusion contract is

```text
L      — literal representative solve/certificate;
A      — exhaustive augmentation and orbit arithmetic;
N_aff  — decorated affine naturality for span/sign exclusions;
N_poly — ring, generators, localization, and identity transport for dirty UNSAT.
```

Without \(N_{\rm poly}\), every nonlinear miss or unit certificate remains
scoped to its literal representative.

## 8. The exact decorated \(W_7\) bridge

The most elegant cross-project identification is not a shared determinant or
dimension. It is a cell-by-cell match between the alternative \(M_2\)
factorization complex and this project's signed Strassen leader.

`m2_exact_calibration.md` (M2.26) gives exactly the same seven ordered factor
triples as `strassen_cube.py`, including signs. For import-safe code, the
current canonical source is `brent.strassen_decomposition(Z)` because
importing `strassen_cube.py` executes its report. Map cellular cycle
\(\gamma_r\) to rank-one term \((u_r,v_r,w_r)\). Two term boxes meet precisely
when their A/B product-edge supports and their output supports both meet.

### 8.1 Pairwise intersection table [Exact]

The cycle-intersection graph has hub \(1\) and rim

$$
2-4-7-5-3-6-2,
$$

hence is exactly \(W_7\). Every adjacent pair shares one A/B edge and one
output coordinate, producing the following tensor cell:

| pair | cellular A/B edge | shared tensor cell |
|---|---|---|
| 1–2 | \(e_{14}=(d,e)\) | \((A_{22},B_{11},C_{22})\) |
| 1–3 | \(e_{13}=(a,h)\) | \((A_{11},B_{22},C_{22})\) |
| 1–4 | \(e_{14}\) | \((A_{22},B_{11},C_{11})\) |
| 1–5 | \(e_{13}\) | \((A_{11},B_{22},C_{11})\) |
| 1–6 | \(e_1=(a,e)\) | \((A_{11},B_{11},C_{22})\) |
| 1–7 | \(e_7=(d,h)\) | \((A_{22},B_{22},C_{11})\) |
| 2–4 | \(e_{14}\) | \((A_{22},B_{11},C_{21})\) |
| 2–6 | \(e_2=(c,e)\) | \((A_{21},B_{11},C_{22})\) |
| 3–5 | \(e_{13}\) | \((A_{11},B_{22},C_{12})\) |
| 3–6 | \(e_4=(a,f)\) | \((A_{11},B_{12},C_{22})\) |
| 4–7 | \(e_6=(d,g)\) | \((A_{22},B_{21},C_{11})\) |
| 5–7 | \(e_8=(b,h)\) | \((A_{12},B_{22},C_{11})\) |

The bridge also carries the signs. If \(c_{rs}\) is the shared output
coordinate on an adjacent pair, then

$$
(B_2^{\mathsf T}B_2)_{rs}
w_{r,c_{rs}}w_{s,c_{rs}}=-1.
\tag{A10}
$$

Thus the signed cellular A/B overlap, twisted edgewise by the output signs,
is exactly the tensor cancellation sign on every junk cell. This produces the
\(-A(W_7)\) off-diagonal part of theory-3's grounded signed Laplacian.

### 8.2 What is not identified

There is no chain map between the two complexes yet:

- \(B_2^{\mathsf T}B_2\) has diagonal
  \((4,3,3,3,3,4,4)\), not the tensor-box diagonals
  \((8,4,4,4,4,4,4)\);
- same-side connector edges in the cellular cycles are not tensor cells;
- one cellular edge such as \(e_{13}\) or \(e_{14}\) can label several tensor
  cells after different output intersections;
- pairs 2–3 and 4–5 meet on the output side only and are not tensor-box
  intersections, showing why the output decoration cannot be discarded;
- the alternative augmented operand graph's eight vertices are not the eight
  goal monomials of theory-3's goal cube; and
- equal \(W_7\) incidence does not transport Hodge spectra, homology, or
  presentation-sensitive Gram data.

### 8.3 Safe ingestion [Engineering]

Add a cross-verifier that derives, rather than hard-codes:

1. M2.26's factor supports and signs;
2. the seven current boxes obtained from `brent.strassen_decomposition(Z)`,
   matched by their three support sets, and membership of that word in
   `plan6_fixtures.u2_leader_indices()` (currently the word is
   `(88,355,434,543,666,890,909)`, zero-based element `[1]`, but the verifier
   must not trust either frozen ordinal);
3. eight goal cells of multiplicity one and the 12 tabled junk cells of
   multiplicity two;
4. the \(W_7\) hub/rim structure and all cancellation signs; and
5. the corresponding embedded Strassen core in `block26_u3_fixture()`.

This upgrades the leader geometry from a chart-only observation to an exact
cross-calibration of two independently authored presentations. It is a Lane-A
regression and a useful label/ordering source, not a \(U_3\) feasibility prune.

### 8.4 The six normal sandwich directions [Cross-T+Exact]

The two projects also compute complementary tangent spaces at this same
ordered point. Theory-3 gives the support-fixed factor-coordinate tangent

$$
T_{\rm supp}=G_{\rm term}+D_{\rm diag},
\qquad
\dim T_{\rm supp}=14+5-2=17.
$$

M2D-B gives the full orbit tangent

$$
T_{\rm full}=G_{\rm term}+D_{\rm sandwich},
\qquad
\dim T_{\rm full}=14+11-2=23.
$$

Inside \(\mathfrak{gl}_2^3\), the diagonal source contributes the five
effective directions already seen by theory-3, while the six off-diagonal
matrix units inject into the quotient because the sandwich-action kernel is
diagonal. Therefore

$$
\boxed{
T_{\rm full}/T_{\rm supp}
\cong (\mathfrak{gl}_2^3)_{\rm offdiag},
\qquad \dim=6.
}
\tag{A10b}
$$

So the cap-2 leader torus is an exact 17-dimensional support-preserving
subspace of the 23-dimensional locally open orbit, and the six missing
directions are precisely first-order sandwich motions that leave the fixed
coordinate support chart. This is a model for a post-hit \(U_3\) diagnostic:
compare the candidate's support-fixed tangent with its full orbit tangent and
identify the chart-normal quotient explicitly. It supplies no regularity or
search prior before a \(U_3\) point exists.

## 9. Dirty algebraic certificate compiler

The alternative project's deepest practical contribution is a proof
architecture for nonlinear branches, not a finished solver.

### 9.1 Proposed exact pipeline [Engineering+Open]

For the curvature core of a fixed word:

1. build the literal occurrence system (A2), preserving every occurrence and
   affine RHS;
2. eliminate flexible variables by §4.3;
3. slave one core occurrence per eligible cell using the linear sums;
4. substitute into the remaining Segre quadrics and localize every core
   occurrence, every residual \(r_p\) with \(f_p=1\), and every slaved
   expression required to remain nonzero;
5. compute exact circuit/syzygy relations and constant-rank/Fitting strata;
6. on each valid chart, certify split bases with identities of the form (A5);
7. prove UNSAT only by a replayable unit identity; and
8. reconstruct and Brent-check every rational witness in the original
   coordinates.

### 9.2 Localization is a cover obligation

If a preferred pivot introduces a denominator \(h\), a unit certificate on
\(D(h)\) covers only that open chart. The alternative
`canonical_unit_lift/local_global_unit_patch.md` supplies the right pattern:
combine the generic unit with a literal fiber-unit certificate on every
irreducible nonunit factor of \(h\). Only then does the family have a global
unit certificate.

A pole, bad pivot, vanishing certificate coefficient, or rank-changing frame
is not a survivor. It is an uncovered boundary branch until separately
compiled. This is directly relevant to partial-word projection and to any
future parameterized dirty family.

### 9.3 Proof authority

Store the full polynomial identity and original-variable replay data. A
second checker that imports the same projected constructor is dependent replay,
not independent verification. The minimum independent checker should rebuild
the literal equations from the word, verify every localization multiplier,
expand the ideal identity coefficientwise, and replay any reconstructed
factors against the 729 Brent equations.

## 10. Deformation rigidity: a conditional post-hit upgrade

`m2_deformation_rigidity.md`, M2D-B, proves for the frozen ordered Strassen
point over every field

$$
\operatorname{rank}J=61,
\qquad
\operatorname{rank}A=23,
\qquad
JA=0,
\qquad
\ker J=\operatorname{im}A,
$$

using determinant-\(\pm1\) rank-size minors. Its smoothness corollary then
shows that the gauge orbit is open in the unique local component near the
Strassen point; it does not identify the entire global fiber with that orbit.

### 10.1 Exact \(U_3\) target

For a verified 23-term \(U_3\) realization:

- \(J\) is \(729\times621\);
- the action source has \(46\) term-rescaling plus \(27\) sandwich parameters,
  hence dimension 73;
- the three central sandwich directions compensated by uniform term gauges
  give a universal action kernel of dimension at least three; and
- 70 is therefore the **maximal target** action rank, attained only if there
  are no additional stabilizer directions.

The all-characteristic rigidity target is

$$
\operatorname{rank}J=551,
\quad
\dim\ker J=70,
\quad
\operatorname{rank}A=70,
\quad
\dim\ker A=3,
\quad
JA=0,
\tag{A11}
$$

with a unit \(551\times551\) rank-size minor of \(J\) and a unit
\(70\times70\) rank-size minor of \(A\). For the conclusion over every field,
the point and both matrices must be integral, and the ordered factors must
have primitive integral representatives so all 23 slots remain nonzero after
reduction. If (A11) holds under those hypotheses, then over every field

$$
\ker J=\operatorname{im}A,
\qquad H^1_{\rm def}=0,
$$

and the \(M_2\) group-scheme argument can be replayed to prove a smooth local
fiber of dimension 70 with locally open orbit. For a merely rational point
defined over \(\mathbb Z[1/N]\), the same argument covers only
characteristics not dividing \(N\).

Section 8 has already established coefficientwise identity between M2.26 and
the import-safe `brent.strassen_decomposition(Z)`. Therefore the current
canonical \(U_2\) Strassen point inherits M2D-B after the explicit coordinate
and convention permutation. The remaining implementation task is to bind that
permutation in a local verifier and replay the unit minors; numerical rank
equality alone would not substitute for that binding. This direct inheritance
still says nothing about an unknown \(U_3\) point.

This belongs only in the independent candidate finalizer. A failed unit-minor
search is inconclusive and cannot reject a support.

## 11. Known sandwich orbits: three no-goes and one open lane

The current repository declares a checksum-pinned manifest for four external
exact integral 23-term \(M_3\) presentations and provides import/verification
machinery in `n3_experiment.py`; their payloads are not presently stored in
`data/n3`. After fetching or otherwise supplying the checksum-pinned cache,
the orbit-intersection question has a decisive first invariant.

The wording **23-term** is intentional. These presentations prove an upper
bound but the corpus contract does not claim that tensor rank is exactly 23.

### 11.1 Factor-rank orbit obstruction [Cross-T]

Every cap-2 coordinate factor is a \(3\times3\) matrix with at most two
nonzero entries, hence has matrix rank at most two. Under a sandwich action a
factor is multiplied on the left and right by invertible matrices, so its
matrix rank is unchanged. Term gauges, slot permutations, transpose, and legal
square factor permutations only rescale or permute the three rank values.

Therefore:

> If any term of a presentation has a rank-three factor, its entire declared
> gauge/sandwich/permutation orbit is disjoint from the cap-2 chart.

### 11.2 Exact pinned-corpus replay [Exact]

The campaign imported a complete checksum-verified cache with
`n3_corpus.import_cached_scheme` and computed the exact \(3\times3\) factor
ranks using `exact_linalg.rational_rank`. Term numbers are one-based:

| presentation | unimodular rank-three term witnesses | cap-2 orbit intersection |
|---|---|---|
| Courtois–Bard–Hulme | 18: \((3,2,1)\), \(\det U=-1\); 20: \((3,1,2)\), \(\det U=-1\) | **empty** |
| Laderman | 1: \((3,1,1)\), \(\det U=1\); 3: \((1,3,1)\), \(\det V=1\); 6: \((1,1,3)\), \(\det W=1\); 10: \((3,1,1)\), \(\det U=-1\); 11: \((1,3,1)\), \(\det V=-1\); 14: \((1,1,3)\), \(\det W=-1\) | **empty** |
| Oh–Kim–Moon | 7: \((3,1,1)\), \(\det U=1\) | **empty** |
| Smirnov | none | **open** |

Because every displayed determinant is \(\pm1\), the three exclusions are
unimodular and remain valid in every characteristic; they are not numerical
or solver-derived misses. A replay first runs

```text
python n3_experiment.py verify-cache --cache-dir <verified-cache-dir> \
  --require-complete-corpus
```

and then imports each entry with `n3_corpus.import_cached_scheme`. The same
rank triples are returned by the exact arrow ranks in
`intrinsic.quiver_data(decomposition, n3_experiment.FORMAT_333)`.

The Smirnov matrix-rank-triple inventory is

$$
11\times(1,1,1)+3\times(1,1,2)+3\times(1,2,1)
+2\times(2,1,1)+4\times(2,2,2).
\tag{A12}
$$

These triples are intrinsic **matrix ranks**, not the coordinate-support
profiles used by the curvature compiler. Passing this gate is necessary only;
it does not say that a common sandwich basis sparsifies all 69 factors.

### 11.3 Smirnov orbit-to-chart system [Open]

For the surviving Smirnov presentation, solve for one **single common** triple
\(P,Q,R\in GL_3(\mathbb Q)\) satisfying the following equations
simultaneously for all 23 terms:

$$
U'_s=P^{-\mathsf T}U_sQ^{\mathsf T},
\qquad
V'_s=Q^{-\mathsf T}V_sR^{\mathsf T},
\qquad
W'_s=PW_sR^{-1},
\tag{A13}
$$

subject to at most two nonzero coordinates in each transformed factor, plus
term gauges and slot permutations where legal. Use determinant localization,
forbidden-coordinate equations, and support-pattern branching.

Further exact filters come first:

- a rank-two two-entry support must use distinct rows and distinct columns;
  a same-row or same-column pair has rank one; and
- support-forced coordinate-span and matrix-rank bounds may reject a pattern
  before solving.

The factor matroids, path ranks, and cyclic characteristic polynomials in
`intrinsic_descent.md` are preserved intrinsic data, but a support pattern
does not generally determine them. Use their exact values as polynomial/rank
constraints inside a branch. They become pre-solver rejections only when the
support itself forces a contradiction, or when an exhaustive no-realization
certificate proves incompatibility.

A verified hit requires one exact rational invertible common triple
\((P,Q,R)\), reconstruction of all transformed factors, the declared cap-2
supports, and a fresh 729-equation Brent replay. A certified miss requires an
exhaustive finite support-pattern cover together with replayable localized
ideal-unit certificates and every denominator boundary. Only such a miss
excludes the Smirnov orbit's intersection with this chart. Timeout, a proper
ideal with no found rational point, or an uncovered boundary is unknown.

The other three intersections are already empty by §11.2. These intrinsic
constraints are not complete orbit classifiers, and a rational hit need not
lie in the GF(2)-unit lane.

This is a genuinely different discovery direction from Plan 7's support-first
Lane B and should run independently of it.

## 12. Methodological transfers worth keeping

The alternative campaign accumulated several small rules because it repeatedly
had to certify large exact computations. They fit this project when stated
concretely:

1. **Validate before canonicalizing.** Reject malformed objects before a
   quotient can identify them with a valid representative.
2. **Serialize the quotient state, not an accidental search frame.** Bind
   affine offsets, orientations, domains, and provenance, not only a matrix
   digest.
3. **Retain a full witness before reducing to a digest.** A hash authenticates
   an artifact; it is not the artifact.
4. **Decode schema-aware records.** A consumer must verify version, field,
   coordinate order, target, support mode, and proof scope.
5. **Separate identity, implementation, semantic, evidence, and
   proof-source independence.** Two programs sharing the same constructor can
   catch arithmetic bugs but do not independently validate the model.
6. **Mutation tests must reach the intended gate.** A changed byte rejected by
   an outer checksum does not test the inner algebraic certificate.
7. **Support walls are typed.** Dirty overlap between terms, shrinking a
   term's Segre support, and a Rees degeneration are different operations;
   certificates do not cross these walls without a new theorem.

## 13. Explicit nontransfers and stop rules

| tempting import | why it stops |
|---|---|
| one-term incidence SNF as dirty solver | additive cross-term sums retain Segre nonlinearity |
| the sparse square-class obstruction termwise | current gadgets are full Cartesian boxes |
| \(\mathbb F_2^\times\) holonomy | that group is trivial; signs use the \(C_2\) character |
| SCGA-C as an incidence-search no-go | it concerns fixed ambient linear lower-bound maps, not restricted exact cover |
| Koszul/capacity as a Delsarte replacement | different optimization and proof scope |
| “all linear methods cap below 23” | only named bounded families were closed |
| \(M_2\) smoothness as a \(U_3\) prior | one frozen point supplies no regularity theorem for unknown \(U_3\) points |
| cellular/Hodge spectra on the leader | no chain map; diagonals and cell meanings differ |
| presentation spectra as intrinsic filters | presentation-sensitive and already scoped as chart diagnostics here |
| dense nonabelian holonomy \((I,I,P)\) termwise | every cap-2 \(3\times3\) factor matrix is singular |
| characteristic-zero Mackey idempotents in GF(2) | group order is not invertible; only orbit combinatorics transfers |
| stabilizer \(H^1\) as infeasibility | it obstructs a coherent fixed choice, not existence of a point |
| proper saturated ideal as a rational witness | it may have no \(\mathbb Q\)-point |
| a localization pole as a survivor | it is an uncovered boundary obligation |
| low-degree global secant equations | SISR-B gives a degree floor \(d\ge23\) for the relevant global attack; restricted chart equations may still be quadratic |
| support extension as inverse specialization | it is a correspondence; no-retroactivity and wall data must be preserved |

## 14. Recommended ingestion order and acceptance gates

### Wave A — immediate, exact, cheap

1. Add the all-flexible lift adapter and convert
   `DIRTY_EXPORT_FIXTURE` into a verified positive fixture.
2. Compile \(\kappa(g)\), flexible/core occurrences, and the exact projection
   table of §4.3 into every dirty export.
3. Add the \(E/N\)/distance seed metadata and reproduce all pair, matching,
   and \(9^{\nu_1}\)-weighted totals in §5.
4. Add the decorated M2/\(W_7\) cross-verifier.

**Gate:** all identities replay from dictionary/factor data with no table used
as an oracle; mutations of a profile, occurrence sign, goal pair, or output
coefficient reach the intended assertion.

### Wave B — connect the existing Plan-7 machinery

1. Build canonical basis/left-inverse/projector records for active residual
   pools.
2. Use \(D\)-coordinates in the MITM decoder while retaining full collision
   preimages and exact 729-bit replay.
3. Implement (A6)–(A7) for compiler-proven closed sign subsystems.
4. Implement CIA-V6-A transport \(N_{\rm aff}\) for the full decorated affine
   state.

**Gate:** a residual outside the active span returns a replayable left witness;
a projected sign failure returns a replayable charged dependency; transported
solutions and certificates satisfy (A8)–(A9) coefficientwise.

### Wave C — nonlinear dirty backend

1. Export only the curvature core after exact flexible elimination.
2. Implement localized occurrence–Segre solving with the three-valued result
   contract.
3. Add unit-identity replay and explicit nonunit-factor boundary coverage.
4. Either implement the full \(N_{\rm poly}\) contract of §7.3 or keep every
   nonlinear result scoped to its literal representative.

**Gate:** positive witnesses reconstruct factors and pass all 729 Brent
equations; negative results replay as \(s^N\in J_W\) or as a Rabinowitsch unit
identity in the original equations; orbit-wide promotion additionally replays
\(N_{\rm poly}\); all other backend outcomes remain unknown.

### Wave D — discovery experiments

1. Exhaust the all-distance-one/minimum-curvature seed family with the
   flexible-fringe completion domain as the first theorem-relevant Lane-B
   interval.
2. Record the three factor-rank orbit exclusions and run only the surviving
   Smirnov sandwich-orbit/cap-2 intersection as a separate exact-rational lane.

**Gate:** reports state the precise matching/tuple or pinned-orbit domain;
the Smirnov lane reports verified rational witness, exhaustive certified miss,
or unknown; neither lane promotes a scoped miss to a chart-wide exclusion.

### Wave E — post-hit finalization

Attempt the unit-minor \(U_3\) rigidity certificate (A11) only for a verified
candidate. Retain the existing exact-\(\mathbb Q\) tangent report even if the
all-characteristic upgrade fails.

## 15. Source and evidence map

| source | lawful content imported or replayed here |
|---|---|
| `stratified_segre_holonomy_adapter.md` | full-box Segre equations, one-term character lattice, rational reconstruction, gauge fibers |
| `phase_holonomy_campaign_extensions.md` | explicit one-term/sum boundary; projector identities and typed holonomy cautions |
| `phantom_repair_campaign_extensions.md` | split slaving, splitting-change invariance, protected affine evaluators |
| `core_framework_campaign_interplay_audit.md` | affine naturality CIA-V6-A; candidate CIA-V7-A pattern rederived in §7.2; nonlinear generator/ideal transport obligations; local-to-global unit architecture |
| `campaign_certification_methodology.md` | validation, serialization, evidence, independence, and mutation-test practice; no mathematical theorem imported |
| `lie_representation_campaign/forward_program/mackey_diag_s3/quadratic_compatibility/kappa_branch_lift/branch_modules/fitting_rank/polynomial_kernel_followup/README.md` | certified basis/decoder/projector pattern \(CB=0,DB=I,BD=P,P^2=P\) |
| `lie_representation_campaign/forward_program/mackey_diag_s3/quadratic_compatibility/kappa_branch_lift/canonical_unit_lift/local_global_unit_patch.md` | generic-chart plus nonunit-fiber unit gluing |
| `lie_representation_campaign/forward_program/mackey/mackey_orbit_compiler.md` | \(E/N\) orbital compiler, used only at the combinatorial level |
| `m2_exact_calibration.md` and `computations/verify_m2_factorization_complex.py` | frozen M2.26 factorization, cellular cycles, and decorated \(W_7\) cross-check |
| `m2_deformation_rigidity.md` and `computations/verify_m2_deformation_complex.py` | unimodular rank, deformation exactness, smoothness, and the 23-versus-17 tangent calibration |
| `marked_multirank_exact_adapter.md` | support-wall, correspondence, and no-retroactivity discipline |
| `sector_capacity_globality_audit.md` | a scoped nontransfer: fixed-map legality and support-only lower-bound no-go |
| `lie_representation_campaign/stabilizer_invariant_secant_reduction.md` | a scoped nontransfer: global secant degree floor |
| current `theory-3.md`, `u3_search.py`, and `u3_search_check.py` | curvature table, flexible capacities, occurrence maps, and the dirty 729-equation replay |
| current `u3_symmetry.py` and compiled dictionary | order-1,296 target action and exact \(E/N\)/matching strata |
| current `brent.py`, `plan6_fixtures.py`, and `intrinsic.py` | import-safe Strassen point, registered leader matching, and support-derived cross-verifier target |
| current `data/n3/manifest.json`, `n3_corpus.py`, and `intrinsic_descent.md` | checksum-pinned 23-term corpus, exact factor-rank orbit no-go, and Smirnov survivor filters |

## 16. Bottom line

The alternative project does not provide a shortcut around the global
23-term search. It provides something more durable:

1. the correct algebraic object for a dirty fixed support;
2. a new theorem eliminating every curvature-zero term and completely solving
   the all-flexible dirty locus;
3. an exact orbital/curvature stratification that exposes the smallest
   nonlinear weight-23 family;
4. a shared projector/cokernel language that finally connects Plan 7's
   closure, sign, span, and decoder components;
5. a symmetry theorem strong enough to make orbit exclusions honest;
6. an exact decorated \(W_7\) bridge and six-dimensional chart-normal tangent
   quotient showing precisely how the two Strassen models agree while their
   larger complexes remain distinct; and
7. three unimodular pinned-orbit exclusions that leave only the Smirnov
   sandwich orbit as a live cap-2 intersection problem.

Those are the connections to ingest. The old one-pass SNF solver, capacity
replacement, and \(M_2\Rightarrow U_3\) regularity prior should be retired.
