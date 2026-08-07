# Audit 1 — Foundational Gaps: the Missing Quotient and the Intrinsic Skeleton

> **Normative errata (post-review):** read [`audit-1-errata.md`](audit-1-errata.md)
> before using this audit.  It corrects the coefficientwise sandwich test,
> subgroup-completeness wording, two false strict-local claims, finite-field
> normal-form/corpus scope, deformation/degeneration scope, and the labeled
> status of the colored `K_{3,3}`.  `plan-4.md` is the current execution plan.

This document consolidates **two independent audits** of the gadget-calculus
project (`theory.md`, `plan-1.md`, `plan-2.md`, `plan-3.md`, `terry_form.md`,
and all scripts) into a single findings record. It is the substrate for future
plans; nothing here is a plan yet.

**Provenance tags.** **[R1]** = internal gap audit (bridge theorems, field
restrictions, operad, tests, certificates, census). **[R2]** = independent
external review (moduli problem, equivalence quotient, factor matroids,
quiver view, classification hierarchy). Both audits ran without
coordination; where they converge it is marked **convergent**.

**Status convention after errata.** Tags in the body below are part of the
historical audit record and are not live by themselves. Only entries in
`claims_registry.json` have current status. **[Lit-R2]** means the audit cited
a literature result; it does not mean this repository reverified it.

---

## 1. What exists (asset inventory, terse)

| asset | where | layer it actually serves |
|---|---|---|
| rank = coset-leader / syndrome decoding, Dumer ISD, one-toggle and bounded local-search experiments (corrected by errata E5–E6) | `isd_decode.py`, `syzygy_basis.py`, `laderman_link.py` | transition/search theory *within one finite GF(2) chart* |
| syzygy group structure: wt-3 span basis, 34 500 short syzygies, $d^*$ anchor | `gadget_universe.py`, `syzygy_graph.py`, `syzygy_basis.py` | same |
| support-overlap matrix $L$, det 18900 / SNF, $W_7$ face graph, signed variant det 13500, conservation law | `knot_invariants.py`, `linking_signed.py` | chart statistics (see §3: **not** algorithm invariants as-is) |
| Kronecker/direct-sum DP, $\rho=\log\det L/r$ | `operad_dp.py`, `knot_invariants.py` | composition bookkeeping (chart-dependent values) |
| 16-element cube-induced subgroup, Pólya census, product-action tower | `gadget_isotropy.py`, `orbit_census.py`, `tower_meinardus.py` | one verified finite chart action; subgroup completeness is open |
| coset MacWilliams probes, dead Delsarte LP, Boolean-Lasserre formulation | `coset_macwilliams.py`, `delsarte_lp.py`, `terry_form.md` | certificate attempts, mostly negative results |
| GF(2)→ℚ ±1 lift gate (n=2 only) | `lift_check.py` | one narrow bridge out of GF(2) |
| cube/$K_{n,n}$ layer geometry | `strassen_cube.py`, `matrix_complex.py` | the chart itself and its pictures |

The numerical kernels remain useful, but the normative errata identify several
scope and coverage errors in their former reports. `[Comp]` now applies only
where the registered exact gate and its stated domain pass.

---

## 2. Central diagnosis (convergent)

> **The project built a sophisticated laboratory for sparse coordinate
> presentations of algorithms, but it has not yet defined the intrinsic
> moduli problem that a classification theory must solve — nor proved the
> bridges that would let "gadget calculus" statements descend from
> presentations to algorithms.**

Both audits independently arrive here. [R2] supplies the formulation (§3–6):
the classification target is a quotient of a decomposition scheme by term
gauge, summand permutation, and full tensor isotropy, and essentially every
named invariant of the project (support types, $\det L$, $W_7$, census sizes)
is an invariant of a *sparse chart*, not of the chart's equivalence class.
[R1] supplies the complementary observation (§4, §7–§10): even *inside* the
chart, the load-bearing theorems were asserted but never proved (move
completeness, the knot dictionary, descendability), and the machinery is
confined to GF(2) with an axiomatic support cap.

The one genuinely positive outcome of the two audits: an intrinsic
combinatorial object that survives the quotient was identified and verified
— the **triple of factor matroids** on the algorithm's ground set (§7).

---

## 3. Finding A — the quotient is missing [R2, verified]

For $M=\langle m,n,p\rangle$ the starting object is the ordered
**decomposition variety**

$$\mathcal D_r(M)=\Bigl\{(\alpha_i,\beta_i,\gamma_i)_{i=1}^r:
\sum_i \alpha_i\otimes\beta_i\otimes\gamma_i = M\Bigr\},$$

i.e. the Brent equations as an algebraic scheme. Its points are still only
*presentations*. Unchanged-algorithm transformations are at least:

1. **summand permutation** $S_r$;
2. **termwise rescaling**
   $(\alpha_i,\beta_i,\gamma_i)\mapsto(\lambda_i\alpha_i,\mu_i\beta_i,
   (\lambda_i\mu_i)^{-1}\gamma_i)$ — $(\mathbb G_m)^{2r}$;
3. **sandwiching**: $U_i\mapsto Q^{-1}U_iP$, $V_i\mapsto R^{-1}V_iQ$,
   $W_i\mapsto P^{-1}W_iR$ on coefficient matrices (equivalently
   $A\mapsto PAQ^{-1}$, $B\mapsto QBR^{-1}$, $C\mapsto PCR^{-1}$ on operands):
   the de Groote / isotropy action;
4. for square formats, the discrete **cyclic/transpose** symmetries of the
   three tensor factors.

The classification object is therefore

$$\mathfrak M_r(M)=\Bigl[\mathcal D_r(M)\Big/
\bigl((\mathbb G_m)^{2r}\rtimes S_r\bigr)\rtimes\operatorname{Stab}(M)\Bigr]$$

(central kernels suppressed). Stack (or coarse-space/normal-form) language is
needed because stabilizers and continuous families are part of the answer.

**The project's isomorphism lapse.** It quotients its finite support
dictionary by the 16-element group of `gadget_isotropy.py`. That group is a
verified cube-induced chart subgroup; completeness even among monomial chart
stabilizers remains open (erratum E2). It is tiny against the
positive-dimensional sandwich group. Consequently the historical census and
uniqueness statements (e.g. "4 leaders = 1 orbit") are chart theorems, not
algorithm theorems.

**Concrete failure of the current taxonomy.** Support size is not preserved
by the equivalence: for $U=E_{11}$, $Q=I$,
$P=\bigl(\begin{smallmatrix}1&1\\0&1\end{smallmatrix}\bigr)$ one gets
$U'=Q^{-1}UP$ with $\operatorname{supp}U=1\to\operatorname{supp}U'=2$.
Necessarily then:

**(A.1) The support-type taxonomy of `theory.md` §2.1
$((|\alpha|,|\beta|,|\gamma|))$ is not an invariant of algorithms.**

**(A.2) $\det L$ and $W_7$ are not invariants of algorithms.** With $X$ the
binary support-incidence matrix, $L=X^{T}X$ is a Gram matrix
**[Comp `audit1_factor_matroids.py`, termwise]**. Under a generic integer
sandwich transform — verified to preserve the algorithm exactly over ℚ —
all 7 Strassen terms densify to full 64-cell supports, giving
$L'=64\,J_7$, $\det L'=0$ (was 18900) **[Comp
`audit1_factor_matroids.py` §5]**. The signed determinant 13500, the mod-2
class, the conservation law's profiles, and $\rho$ inherit the same
chart-dependence.

**(A.3) What survives on that same orbit:** the factor-matroid circuit sets
are *byte-identical* before and after the transform **[Comp §7]**.

**Fix obligations (A-fix).** Either (i) a **canonical-sparse-chart theorem**:
every full equivalence class has a sparse representative, plus a description
of all orbit∩chart intersections (making the chart census meaningful by
round-trip), or (ii) classify directly on the quotient. Normal-form
algorithms for matrix-multiplication schemes exist **[Lit-R2:
arXiv:2206.00550]** and are the computational layer currently missing.

---

## 4. Finding B — three "sameness" relations are conflated, and no bridge theorem exists [convergent: R2 + R1]

The theory moves among three relations without separating them:

| relation | meaning | proper role |
|---|---|---|
| **presentation gauge** | $S_r$, termwise scalings | vacuous redundancy of notation |
| **isotropy equivalence** | sandwiching + discrete factor symmetries | the equivalence for classification |
| **syzygy transition** | $A\mapsto A+s$, $s\in\ker\varepsilon$ | a *transition edge*, not an equivalence |

The confusion is fatal in one precise spot [R2]: over the finite GF(2)
universe *every* two valid algorithms differ by a syzygy, and short syzygies
span $\ker\varepsilon$ **[Comp]**. So if short-syzygy toggles are declared
Reidemeister *equivalences*, the entire solution coset is *one* class — while
$L$ simultaneously distinguishes its members. The consistent reading:

* isotropy = **equivalence**,
* syzygy toggles = **edges of a transition graph/groupoid**,
* reductions $=$ directed rank-lowering arrows,
* degenerations/border $=$ orbit-closure **preorder**, not equivalence.

**[R1] The bridge obligations that were never discharged.** `theory.md` §5's
"completeness via $\mathrm{Wh}(\pi_1)=0$" skips, at minimum:

1. equal tensor evaluations ⇒ homotopy-equivalent *labeled* complexes;
2. elementary expansions/collapses respecting $A/B/C$ typing;
3. preservation of coefficients, orientations, hub closure, output labels;
4. correspondence of simple-homotopy moves with legal distributivity
   identities;
5. control of multiplicative cost under moves;
6. generation of the *whole* kernel by bounded local moves over the required
   field.

**(B.1)** A genuine "Reidemeister theorem" requires a colored PROP / 2-category:
defined objects, morphisms, 2-morphisms, an evaluation functor to tensors,
soundness of each generating move, a presentation theorem for the kernel
congruence, and coherence relations. **[Open]**

**(B.2)** The plan-2 dictionary row "R1 ↔ hub expand/collapse, R2/R3 ↔
short syzygies" was never verified — no code checks that those gadget moves
realize Reidemeister moves on an actual diagram, and **the link itself was
never constructed**: every knot invariant is computed from the mask Gram
matrix, nothing embeds a wiring on the genus surface. The "knot" is
currently a matrix, not a link. **[Open]**

**(B.3)** No secondary syzygies: relations among the 34 500 move atoms (the
second term of a resolution) were never computed. A theory named after
syzygies currently has only the first syzygy module. **[Open]**

---

## 5. Finding C — field foundations: GF(2) is a sieve, not the theory [convergent]

* All classification-graded statements are GF(2), support-cap-2 statements.
  `rank = coset-leader weight` is exact only for that finite binary
  dictionary **[Comp, internal]**. Tensor rank proper is over a continuous
  Segre with arbitrary coefficients; characteristic 2 erases orientation;
  fields differ in rank and orbits **[Lit]**.
* The lift gate solves ±1 signings on prescribed supports plus rational term
  scalars **[Comp `lift_check.py`]**; it does not capture general rational or
  algebraic coefficients, and the U₃ instantiation is **[Open]**.
* The support cap is an **axiom, not a theorem** [R1]: no boundedness result
  says optimal algorithms live in cap ≤ k(n) — and per §3, support
  restrictions are not even equivalence-stable, so the cap chases a moving
  target.
* **(C-fix)** Field-aware foundation [R2]: define the Brent scheme over ℤ,
  base-change to each K; separate exact from border decompositions; name
  support-/coefficient-restricted loci as subvarieties; state every
  computational theorem *relative to its locus*. GF(2) then regains a
  respectable role: a residue-field sieve, not the classification space.
  Signed-syzygy machinery over ℤ/ℚ (sign-match move graph, signed kernel,
  ℤ₄ hull) remains **[Open]**.

---

## 6. Finding D — the operad lacks its decisive operations [R1, noted by R2]

Only substitution (Kronecker) and direct sum exist (`operad_dp.py`).
**Restriction and degeneration** — the moves that bite prime n, generate
border rank (the "poles" of `theory.md` §6 are defined and then given no
moves), and power every ω-bound — were flagged as missing in plan-1 §3.3 and
are still unimplemented. Consequences on record: Tool C provably cannot touch
prime n; Shitov's subadditivity counterexample is inexpressible in the
calculus; the asymptotic spectrum has exactly one baby functional (ρ, itself
chart-dependent after §3). In the moduli language [R2]: degeneration arrows
must be typed in an ambient cross-target tensor category, with fixed sources,
targets, restrictions, Laurent families, and coefficientwise limits (erratum
E9). They are not merely an orbit-closure preorder inside one fixed-target
$\mathfrak M_r$; the ambient typed category is the natural habitat. **[Open]**

---

## 7. Finding E — the intrinsic skeleton was found: factor matroids [R2, now Comp]

For $D=\{\alpha_i\otimes\beta_i\otimes\gamma_i\}_{i=1}^r$ define on the
ground set $\{1,\dots,r\}$

$$\rho_A(I)=\dim\operatorname{span}\{\alpha_i:i\in I\},\quad
\rho_B,\rho_C\ \text{likewise}.$$

These **factor matroids** are preserved by factor basis changes, termwise
nonzero rescaling, and simultaneous permutation — so the unordered triple
$(M_A,M_B,M_C)$ genuinely descends to algorithm equivalence (modulo the
format's factor permutations). One-line soundness: an invertible change of
ambient basis preserves every linear dependency in the family.

> This corrects plan-2's "matroid layer": the column matroid of the fixed
> expansion dictionary ε is a property of the *presentation*, whereas the
> factor matroids are projective geometry of the *algorithm*.

**Verified on Strassen (`audit1_factor_matroids.py`, exact rational)**:

| factor | matroid rank | 3-circuits through M1 | induced matching on $\{M_2..M_7\}$ |
|---|---|---|---|
| A | 4 | {1,2,6}, {1,3,4}, {1,5,7} | (26, 34, 57) |
| B | 4 | {1,2,5}, {1,3,6}, {1,4,7} | (25, 36, 47) |
| C | 4 | {1,2,4}, {1,3,5}, {1,6,7} | (24, 35, 67) |

(the only other circuits are three 4-circuits = path-pair unions; no loops,
no parallels) **[Comp]**.

* Each single factor matroid **is** the cycle matroid of
  $K_{2,3}+\{\text{edge joining the two degree-3 vertices}\}$, with M1 = the
  direct edge and the three length-2 paths = the matching pairs — certified
  by rank-function agreement on **all 128 subsets**, per factor **[Comp]**.
* In this labeled Strassen fixture, the three colored matchings' union is $K_{3,3}$ with bipartition
  $\{M_2,M_3,M_7\}\sqcup\{M_4,M_5,M_6\}$, and the project's rim
  $M_2\!-\!M_4\!-\!M_7\!-\!M_5\!-\!M_3\!-\!M_6\!-\!M_2$ is a Hamiltonian
  6-cycle in it **[Comp]**.

> **Labeled-fixture scope (erratum E11).** The displayed colored $K_{3,3}$ is
> computed after choosing the named Strassen ground-set labels. Canonical
> reconstruction from an unlabeled simultaneous matroid triple is open; the
> graph is not yet an intrinsic classifier.

* **Quiver view of one gadget** [R2, verified data]: the sandwich action on
  $(U,V,W)$ is simultaneous base change on the cyclic quiver
  $P\!\to^U\! Q\!\to^V\! R\!\to^W\! P$. First invariant data: matrix-rank
  profile, path-composition ranks, similarity data of cyclic products,
  stabilizer dimension. For the supplied Strassen representative:
  M1 has profile (2,2,2), M2..M7 all (1,1,1) **[Comp]** — invariant under
  sandwiching, unlike the §2.1 support types.
* **Limitations, stated now to prevent overclaim:** matroids are not complete
  invariants (projective-realization strata and cross-ratio-type parameters
  live one layer up — §11 Layer 4); matroids do not see the ± signs needed
  over ℚ → **oriented matroid refinement** for ℝ/ℚ; for degenerations →
  **valuated matroids**; and the three families must satisfy joint Brent
  compatibility (Layer 5) — independence data alone never sums to M.

---

## 8. Finding F — the n=3 test as executed is circular [convergent, R2 stronger]

* [R1] block-26 = Strassen corner + naive fringe: its $W_7$/det-18900 block
  is *built in by construction* **[Comp `laderman_link.py`]**, so it cannot
  settle whether knot language generalizes. The Laderman-23 transcription is
  still **[Open]**.
* [R2] One transcription is anyway too weak: **>13 000 pairwise inequivalent
  rank-23 schemes over `GF(2)` are reported [Lit-R2: arXiv:1905.10192]**.
  This does not imply rational inequivalence, and lift status is per scheme
  (erratum E7), so no support-type
  census can represent the landscape. A meaningful n=3 experiment imports a
  *collection* of rank-23 schemes and computes per scheme: canonical
  full-equivalence normal form; factor-matroid triple + oriented circuits;
  stabilizer/automorphisms; $\dim\ker J-\dim(\text{orbit tangent})$ (§11
  Layer 6); realization parameters; degeneration neighborhood; support
  shadows only after normalization. Gate question: which matroid strata
  occur, and do any share the Strassen-type (rank-4 generalized-theta)
  discrete layer?

---

## 9. Finding G — no new theorem yet; the certificate route and the correct target theorem [convergent]

Status of lower-bound machinery [R1]: Delsarte LP provably dead beyond r=1
**[Comp negative `delsarte_lp.py`]**; Boolean Lasserre formulated but no
solver/blocks (61 505 level-1 orbit variables) **[Comp formulation
`terry_form.md`]**; conservation law has not yet excluded weight 6
analytically **[Open]**; dual distance $d^\perp$ and dual shell structure
unknown **[Open]**; the classical **substitution method** (the engine behind
Bläser's lower bounds) was never cast in gadget language **[Open]**; the
support-filtration persistence curve $R_r$ of `theory.md` §7 was never
executed **[Open]**.

**The first theorem the combined audits point to** [R2, accepted by R1]:

> **Strassen classification theorem (target).** Every rank-7 decomposition
> of $\langle 2,2,2\rangle$, after full term gauge and tensor isotropy, has
> three factor matroids equal to the rank-4 generalized-theta matroids of
> §7; the induced matchings form the colored $K_{3,3}$; and the projective
> realizations plus Brent-compatible scalars are unique up to the residual
> equivalence group.

This would rederive de Groote uniqueness **[Lit 1978]** as (i) discrete
matroid classification + (ii) realization rigidity + (iii) scalar
compatibility — i.e., it explains *why* in the vocabulary the project is
building. The companion lower-bound route [R2]:

> Show that no ≤6-term family admits a triple of factor configurations
> simultaneously satisfying the flattening constraints, circuit
> compatibility, and the Brent equations.

That is an intrinsic route to $R(\langle2,2,2\rangle)\ge7$, unlike
enumeration inside a capped GF(2) dictionary.

---

## 10. Finding H — census limits, re-read through the quotient [R1, deepened by §3]

* Valid-algorithm orbit census at w≥8 needs the uncomputed coset-Burnside terms
  **[Open]**; after §3 this becomes: census *of the moduli* requires the
  positive-dimensional group, and finite chart censuses measure chart size,
  not moduli size.
* Tower census lacks the syndrome constraint; valid composed algorithms
  unclassified **[Open]**.
* Invariant completeness was never posed. Correct form after §7: is
  (factor-matroid triple, oriented data, realization parameters, stabilizer)
  complete up to equivalence? Known false at the matroid layer alone
  (realization strata); the open question is the *stratified* completeness
  across Layers 3–5.
* Conjecture TK (Aut^⊗(ε) = isotropy group scheme) remains **[Open]** and is
  exactly the completeness statement of Layer 2.

---

## 11. The classification hierarchy (synthesis, adopted from R2)

| layer | content | current project status |
|---|---|---|
| **0. Base field / rank notion** | K; exact vs border; coefficient restrictions | unnamed; GF(2) implicit everywhere |
| **1. Decomposition scheme** | $\mathcal D_r(M)$ = Brent scheme over ℤ | absent |
| **2. Genuine quotient** | $(\mathbb G_m)^{2r}\rtimes S_r$, full isotropy, factor symmetries; TK completeness | only 16-element monomial shadow **[Comp]** |
| **3. Combinatorial strata** | factor-matroid triples, oriented matroids, automorphisms, quiver rank profiles | **now seeded [Comp §7]** |
| **4. Realization data** | projective configurations within a stratum; moduli parameters | absent |
| **5. Brent compatibility** | which configurations + scalars sum to M | present only as raw expansion ε (chart-level) |
| **6. Deformation theory** | $T_{[x]}\mathfrak M_r=\ker J_x/(\mathfrak h\cdot x)$ | absent [Lit-R2: used in modern Brent-solution work, arXiv:2607.15069] |
| **7. Transitions & composition** | syzygy edges, rank reductions, degeneration preorder, Kronecker/⊕/restriction; support & knot shadows *in canonical charts* | richest current assets live here — but chart-bound (syzygy/ISD **[Comp]**; knot package chart-dependent per §3) |

Layering the *existing* assets is the audit's constructive content: syzygy
theory, decoders and census become **Layer-7 transition tools and chart
statistics**; the knot package becomes **Layer-7 visualization**, pending
(B.1)–(B.2); layers 0–2, 4–6 are the construction site.

---

## 12. What changes for every future plan (obligations registry)

Any future plan must satisfy these before claiming classification content:

1. **Quotient discipline (R2):** state the field, the rank notion, the locus,
   and the equivalence group; every proposed statistic ships with a descent
   proof or is labeled chart data. (Template: §7's descent was one line —
   dependencies are basis-invariant.)
2. **Same-ness hygiene (R2):** equivalence (Layer 2), transition (Layer 7),
   and reduction/preorder arrows are distinct morphisms; no invariant may be
   asserted across transitions.
3. **Bridge first (R1):** no knot/topology language without (B.1) the
   PROP/2-category presentation or (B.2) at least a constructed diagram +
   verified move correspondence.
4. **Field honesty (both):** GF(2) results are sieve results: always paired
   with the lift question; support caps need boundedness justification or
   explicit "chart" labeling.
5. **Intrinsic first statistic (both):** factor-matroid triple (+ quiver
   profile) computed and reported for *every* algorithm analyzed, before any
   support statistic.
6. **n=3 gate (both):** no generalization claim from block-26-style
   constructed instances; only imported, independent schemes count.
7. **Verification standard (house):** `[Comp]` claims need scripts that
   verify non-vacuously under `python -O` (as `audit1_factor_matroids.py`
   now does; older scripts to be retrofitted when touched).
8. **Degenerations (R1):** any composition/tower statement must say where
   restriction/degeneration arrows live (currently nowhere).

---

## 13. Bottom line (merged)

The project did not primarily miss another knot invariant, a stronger
decoder, or a larger census. Both audits agree it missed four foundational
steps — with a fifth added by R1:

1. **the full equivalence quotient** (Layer 2) — absent; a 16-element
   monomial subgroup stood in for a positive-dimensional group;
2. **descent proofs** — $\det L$, $W_7$, support types, census sizes are
   chart numbers; demonstrated non-descent (18900 → 0) is now **[Comp]**;
3. **a field-aware algebraic-geometric space of decompositions** (Layers
   0–1, 4–6) — absent; GF(2) is a sieve;
4. **an intrinsic discrete skeleton** — the factor-matroid triple is the first
   candidate with a direct descent proof; the colored $K_{3,3}$ remains a
   labeled Strassen-fixture fact pending unlabeled reconstruction (E11); and
5. **the transition-category rigor** (syzygy groupoid, degeneration
   preorder, and the missing restriction/degeneration operad) — asserted
   analogies must become presented categories or be demoted to heuristics.

**Historical priority retracted (erratum E10).** The ordering originally
printed here placed classification before its field/equivalence foundations.
The normative order is `plan-4.md`: field-aware types and declared actions,
intrinsic extractors, finite/infinitesimal quotient machinery, typed
operations, then theorem encoders and the independent n=3 corpus.

---

## 14. Files

| file | content | status |
|---|---|---|
| `audit1_factor_matroids.py` | verifies §7 circuits (exact tables per factor), $K_{2,3}$+edge graphic-model certificate on all 128 subsets ×3, the labeled-fixture colored $K_{3,3}$ + rim, quiver rank profiles, $L=X^TX$, coefficientwise sandwich soundness, $L'=64J_7$ / det 0 densification, and matroid survival for the stored witness | current status is split by ID in `claims_registry.json` |

Verification: `python audit1_factor_matroids.py` (and `python -O ...`).
