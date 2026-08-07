# A Gadget Calculus for Bilinear Matrix Multiplication

> **Historical sparse-chart document.**  `audit-1.md` and its normative
> `audit-1-errata.md` supersede this document's classification, topology, and
> local-search interpretations; `plan-4.md` is the current implementation plan.
> Support types, `L`, `W_7`, signed variants, `rho`, and the finite censuses are
> chart diagnostics, not algorithm invariants.  Live claim status is recorded
> in `claims_registry.json`; uncorrected prose below is retained as history.

The status tokens in the body are frozen historical annotations, not current
claims. They may predate optimization-safe checks or the errata. Only
`claims_registry.json` is normative for live claims.

---

## 1. Objects

### 1.1 The problem

For $C = AB$ with $A, B \in M_n(R)$, $C_{ik} = \sum_j A_{ij}B_{jk}$, we study
decompositions (bilinear algorithms)

$$
\langle n,n,n\rangle \;=\; \sum_{g=1}^{r} \alpha_g \otimes \beta_g \otimes \gamma_g,
\qquad
\alpha \in A^*,\ \beta \in B^*,\ \gamma \in C^*,
$$

of the matrix-multiplication tensor into rank-1 terms. The minimal $r$ is the
tensor rank $R(\langle n,n,n\rangle)$, equal to the multiplicative complexity of
$n\times n$ matrix multiplication.

### 1.2 Cells and valuation

Place the $2n^2$ entries of $A$ and $B$ as labeled 0-cells (vertices), colored
A (white) / B (black).

| cell | meaning | value carried |
|---|---|---|
| 0-cell | scalar (entry, or auxiliary value) | its scalar |
| 1-cell, bichromatic | **product** of endpoint values | $a\cdot b$ |
| 1-cell, monochromatic | **wire**: oriented sum/difference | $a \pm b$ |
| 2-cell | signed sum of boundary 1-cell values | $\sum \pm\, e$ |
| 3-cell | **gadget** ("distributivity ball") | one multiplication |

Auxiliary 0-cells: **identity/zero cells** (value 0, free cones), **hubs**
(temporary vertices representing collapsed gadgets, §6), **poles** (value
$1/\varepsilon$, border rank, §6.3).

### 1.3 The naive configuration **[Comp]**

Layer $j$ (inner index) consists of the $n$ entries $A_{ij}$ and $B_{jk}$ and
**all $n^2$ product edges between them**: the layer is the complete bipartite
graph $K_{n,n}$. The naive complex is the disjoint union of the $n$ layers,
plus apex cones.

- $n^3$ product edges total; edge $\{A_{ij}, B_{jk}\}$ is labeled $C_{ik}$.
- Each output $C_{ik}$ is the **$n$-fan**: one edge from each layer ("one
  triangle from each loop"), and the $n^2$ fans partition the edges exactly
  once.
- The coincidence $K_{2,2} = C_4$ (i.e. $2n^2 = n^3 \iff n=2$) makes the
  two 2×2 layers squares — the rims of opposite cube faces. For $n \ge 3$ the
  layers are strictly denser: $K_{3,3}$ = hexagon + its 3 diameters.
- Topological growth: $K_{n,n}$ is planar only for... only $K_{2,2}$ is planar;
  $K_{3,3}$ is Kuratowski's nonplanar graph, embedding on the torus with
  $V-E+F = 6-9+3 = 0$ and **three hexagonal faces**. In general
  $\mathrm{genus}(K_{n,n}) = \lceil (n-2)^2/4 \rceil$ (Ringel).

---

## 2. Gadgets as 3-cells

A gadget $(\alpha,\beta,\gamma)$ with supports $S_A, S_B, S_C$ is realized
geometrically as a **distributivity ball**: a 3-ball whose boundary sphere has

- an **expanded hemisphere**: the $K_{|S_A|,|S_B|}$ product 1-cells (with
  $\gamma$-labels), i.e. the naive-style triangles through identity apexes;
- a **contracted hemisphere**: the single super-edge between the sum-vertices —
  one multiplication.

The ball asserts: *expanded view* and *contracted view* bound the same cell —
that is precisely the distributive law.

### 2.1 Type taxonomy

Gadgets are classified by support sizes $(|\alpha|,|\beta|,|\gamma|)$ up to
permutation:

- type $(1,1,1)$: a naive product edge;
- type $(2,1,1)$: $a(b{+}c)$ — closes to a triangle (the wire edge is free);
- type $(2,2,\cdot)$: $(a{+}b)(c{+}d)$ — the square loop $K_{2,2}$, whose
  two wire diagonals complete it to $K_4 = \partial\Delta^3$, a tetrahedron
  boundary;
- $\gamma$-support $>1$: one multiplication reused by several outputs.

**[Comp]** Strassen's seven gadgets are: one $(2,2,2)$, two $(2,2,1)$, two
$(2,1,2)$, two $(1,2,2)$.

### 2.2 The 2×2 geometry **[Comp]**

With top rim $A_{11} - B_{11} - A_{21} - B_{12}$ and bottom rim $A_{12} - B_{21}
- A_{22} - B_{22}$ opposite faces of the unit cube:

- naive = the 8 rim edges; 12 cube edges = 8 rims + 4 verticals
  (monochromatic, unused by naive);
- Strassen uses **all 12 edges**: the 4 V-gadgets are triangles whose third
  sides are exactly the 4 verticals:
  - M3, M5 triangulate the side face $x = 0$ along diagonal $A_{11}B_{22}$;
  - M2, M4 triangulate the side face $x = 1$ along diagonal $B_{11}A_{22}$;
- M6 = signed top rim, M7 = signed bottom rim (wires: the two face-diagonal
  pairs);
- **M1 is the interior rectangular slice $y{+}z = 1$ through the cube center**;
  its wires are two *space* diagonals crossing at the center — hence
  $\mathrm{M1} = \operatorname{tr} A \cdot \operatorname{tr} B$. Its diagonal
  edges are exactly the two shared triangulation diagonals;
- the 10 wire-edges of Strassen = 4 verticals + 4 face diagonals + 2 space
  diagonals = the 10 pre-additions of the classical count.

**Face-sharing graph of the seven gadgets [Comp] (`syzygy_graph.py`).**
Call two gadgets adjacent when their expanded masks share a product cell (a
cancelled monomial under XOR). The resulting graph is the **wheel $W_7$**: M1 —
the interior trace slice — is the hub, adjacent to each of M2–M7, which form
the rim 6-cycle $M2\!-\!M4\!-\!M7\!-\!M5\!-\!M3\!-\!M6\!-\!M2$. The spokes are
M1's shared triangulation diagonals; the rim is the two triangulated side
faces ($x=0,1$) glued along the top/bottom rims. This is the cube's
combinatorial shadow on the gadget set (§9.3).

### 2.3 Signs are orientations

Signed chains lift to unsigned chains on the **orientation double cover**
(duplicate vertices, mirror-crossed edges); the twisted (local-coefficient)
homology of the base = ordinary equivariant homology of the cover. Signs never
obstruct homological machinery — they dictate *which* coefficients to use.

---

## 3. The uniform model (refined form) 

**Fiat:** adjoin a distinguished constant coordinate $1$ to each side
(homogenization; the "identity/repair" cells of the geometric model). A
**universal gadget** is a triple of linear forms over the augmented spaces.
Everything is a 3-cell:

| old layered language | uniform gadget | multiplicative cost |
|---|---|---|
| naive product edge | $(\text{singleton},\text{singleton},\text{singleton})$ | 1 |
| sum wire producing hub $h$ | **linear gadget** $(\alpha, 1, h)$ | 0 |
| reusable edge in $u$ outputs | type $(1,1,u)$ | 1 |
| full gadget | $(\alpha,\beta,\gamma)$, all nonconstant on $A,B$ | 1 |

- **Hubs** are typed: an A-side hub is produced by a linear gadget out of
  A-entries and may only feed A-side forms. A hub must cancel in the final
  sum (**hub-closure**).
- **Correctness:** $\varepsilon(x) = \langle n,n,n\rangle$ **and** zero
  residual hub/constant components, where $\varepsilon$ is termwise expansion
  of rank-1 gadgets into tensors.
- **Two filtrations on one group:** rank = minimal number of multiplicative
  gadgets; arithmetic cost additionally counts linear gadgets and output-feed
  incidences $-1$ per output entry. Strassen reads off as 7 multiplicative +
  10 wire-adds + 8 output-adds = the classical 7/18 **[Comp]**.
- Naive = $n^3$ gadgets of type $(1,1,1)$.
- 0-cells (raw values) remain ground data: they are faces, not 3-cells.

---

## 4. The abelian group of gadgets, syzygies, cosets

Let $U$ be a universe of admissible gadgets (e.g. support-capped forms).

- $G = \mathbb{Z}\langle U\rangle$, free abelian group on gadgets;
- $\varepsilon : G \to R^{n^2 \times n^2 \times n^2}$ the expansion
  homomorphism (over $\mathrm{GF}(2)$: gadget = 64/729-bit mask; $\varepsilon$
  = XOR);
- $S = \ker\varepsilon$: **syzygies = null algorithms**;
- solutions $= \varepsilon^{-1}(\text{goal}) = \text{naive} + S$: an **affine
  coset** (not a subgroup; the identity of $G$ computes the zero map);
- rank = minimal Hamming weight in the coset: a **coset-leader** problem —
  this is why tensor rank is hard, made visible;
- relations among gadget points: the cone/stellar moves generate them; over
  the base ring, tensor space = $G$ modulo the distributivity relations
  (universal property of $\otimes$) — so group completion kills cost; cost
  must be carried as a norm.

**Coset-leader = bounded-weight decoding (correction, [Comp] `isd_decode.py`).**
Make the line above literal: with parity-check $H$ ($64\times|U|$, columns
$\varepsilon(g)$) and syndrome $s=\Phi$, rank $=\min\{\mathrm{wt}(e):He=s\}$ —
decoding the $[|U|,|U|{-}64]$ code $S=\ker\varepsilon$. The right engines are
information-set / split-syndrome decoders (Lee–Brickell, Stern, Dumer): they flip
many coordinates at once and thereby jump the weight-15 barrier ($d^{*}$) that
defeats every local/beam move (§9.4). Local search is the wrong tool for a
coset-leader problem; decoding is the right framework. **[Comp]** `isd_decode.py`
implements genuine syndrome-agnostic ISD (Dumer split-syndrome: random info set
→ GF(2) RREF → birthday collision on an l-bit window → weight check; `goal`
enters only as an opaque 64-bit syndrome, no goal-sparsity), recovering a
weight-7 coset leader of $U_2$ (~12 s) — the older goal-sparse MITM is retained
only as a U₂-only baseline. Honest frontier: raw ISD's work factor for $U_3$ is
astronomical (Prange $P\sim10^{-49}$), so $U_3$ needs ISD over a
structure-restricted column set + the lift gate, not plain decoding.

**[Comp, §9]** For $\langle 2,2,2\rangle$ over $\mathbb{Q}$: the 15 points
(8 naive + 7 Strassen) are each internally independent, and
$\mathrm{rank}(15\text{ pts}) = 14$: there is exactly **one** relation,

$$
d^* \;=\; \textstyle\sum \mathrm{Strassen} - \sum \mathrm{naive} \;\in\; S,
$$

and span(naive) $\cap$ span(Strassen) = the 1-dimensional line through the
goal tensor. So "Strassen = naive + one closed syzygy" is a literal theorem.

---

## 5. Moves, completeness, and the role of topology

- **Moves:** expand (add identity/hub cells), collapse (undo them), slide a
  gadget face across a distributivity ball.
- **Completeness:** cone complexes are contractible, hence simply connected,
  hence $\mathrm{Wh}(\pi_1) = 0$: every homotopy equivalence between
  configurations is *simple* — realizable by elementary expansions/collapses.
  The move set is exhaustive in principle.
- **Validity is chain equality, not homeomorphism.** Same complex + different
  signs/labels = different tensor. Homeomorphism is the shadow of the legal
  moves.
- **Mayer–Vietoris = the gluing rule:** gadgets glue along shared labeled
  faces; interface monomials cancel with opposite orientations (the canonical
  example: M3/M5 share diagonal $A_{11}B_{22}$ and $C_{12} = \mathrm{M3+M5}$
  cancels it) **[Comp]**.
- **Discrete Morse theory = the collapse engine**, but meaningful only in
  *relative* form (pairs against the naive core) or under restricted legal
  moves: all absolute complexes are contractible, so unrestricted Morse
  inequalities are vacuous.

---

## 6. Composition and recursion: hubs as higher hubs

- Composition = plug a hub into a parent gadget = **Kronecker product** of
  forms; cost multiplies; parallel union = direct sum, cost adds.
  **[Comp]** $\mathrm{Strassen}^{\otimes 2}$ = 49 gadgets $=\langle4,4,4\rangle$;
  $\mathrm{Strassen}^{\otimes 3}$ = 343 gadgets $=\langle8,8,8\rangle$;
  expansion term counts $32^k$ collapse to $8^k$ goal terms (factor 4 of
  cancellation per level). This recursion *is* the bound
  $\omega \le \log_2 7$: hub towers are the geometric content of the matrix
  multiplication exponent. **[Comp]** `operad_dp.py` turns this into a memoised
  DP: `bound(N)` folds in [Lit] optima (Laderman 23 for n=3) so it never reports
  worse than known — $6\to161,12\to1127,24\to7889$; `built_rank(N)` is the
  machine-verified constructible algorithm ($4\to49,8\to343,16\to2401$; a lit-only
  factor n=3 falls back to naive 27). $\log_N(\mathrm{bound})\le\log_2 7$ recurs at
  powers of 2; primes ($3,5,7,\dots$) are naive-only beyond the cached [Lit]
  optimum — which is exactly why restriction / degeneration **[Open]** is needed
  for prime sizes.
- A Kronecker product of linear forms is a linear form: composed gadgets are
  still rank-1, so hubs **compress the language, not the algebra**.
- Hubs inside product slots (values into multiplications) raise degrees and
  leave the bilinear world; the **Alder–Strassen theorem** guarantees no
  exact-division-free circuit beats bilinear rank anyway **[Lit]**.
- **Poles**: a hub of value $1/\varepsilon$ degenerates closures → **border
  rank**. The homogenized/projective model is precisely the home of border
  rank **[Lit]**.
- **Direct sums are subtle**: Strassen's direct-sum conjecture (additivity of
  rank under parallel composition) is false (Shitov 2019 **[Lit]**): gadgets
  can telescope across disjoint problems. A geometric account of this is a
  concrete open target.

---

## 7. Search guidance (the pipeline this document sanctions)

Given goal mask $\Phi$ and universe $U$ with $\varepsilon$-masks:

1. **Residual fitness:** $R(x) = \varepsilon(x)\,\triangle\,\Phi$
   (GF(2): XOR; over $\mathbb{Z}$: coefficientwise difference). Exact, linear,
   cheap.
2. **M-V locality:** candidate moves = gadgets whose masks share monomials
   with the current residual (bit-adjacency lists). *Refinement:* weight each
   pair by the cancellation count $\omega(g,g')=\tfrac12(|m_g|+|m_{g'}|-|m_g\triangle m_{g'}|)=|m_g\cap m_{g'}|$
   (shared faces) and restrict to pairs that close to a short syzygy (§9.3).
   This **cancellation-weighted syzygy move graph** is a principled candidate
   generator — but it supplies *moves, not a destination*: in U₂ no short
   syzygy points at Strassen ($d^*$ has weight 15), so it must be combined
   with the residual fitness above, not replace it **[Comp]**.
3. **Expand/collapse moves:** allow uphill steps (adding temporary structure)
   within a capped beam; this is the discrete-Morse expansion phase.
4. **Support filtration / persistence signature:** define $R_r(T)$ =
   minimal filling cost using forms of support $\le r$. Compute the curve
   $r \mapsto R_r$: for $\langle2,2,2\rangle$, $R_1 = 8$, $R_2 = 7$.

---

## 8. Known vs. open

**[Lit, hypotheses to be recorded precisely in Phase 5]** Classical lower-bound
and uniqueness results for $\langle2,2,2\rangle$ are due to Hopcroft–Kerr,
Winograd, and de Groote. They are not rederived here, and no field-uniform
version is inferred without checking the cited hypotheses. Classical 3×3
bounds are likewise literature inputs, not results of this repository.

**[Open / program]** 
- A topological or chain-level *new proof* of the lower bound 7 (relative
  invariants, persistence signature).
- Geometric placement of Laderman's 23 gadgets (n=3 layer tori + wiring);
  the explicit 23-product decomposition is not transcribed — `laderman_link.py`
  ships an auto-verifying GF(2) gate + the rank-26 block instance. Its three
  coordinate-descent runs are bounded experiments, not a search-hardness or
  path-unreachability theorem (errata E6).
- A gadget-complex mechanism explaining Shitov-type subadditivity.
- Restricted-class lower bounds via support filtration: $R_r$ as a clean
  computable stratification.
- **Signed signature escape (§9.7).** The plan's "live candidate" — a
  nontrivial real signature of the signed linking form — is *not* realised at
  $n{=}2$: every shared face cancels so $L^{\pm}=\operatorname{diag}-\operatorname{adj}$
  stays positive-definite ($\sigma{=}7$). Escaping the tautological signature
  needs the framed/virtual route (sec.2.2) or $n\ge3$.
- **Valid-algo orbit census (§9.8).** Coset-Burnside with the 64-bit syndrome
  constraint is not computed here. The four enumerated *tight-cover* weight-7 leaders
  form one orbit; this is not a complete enumeration of all weight-7 coset
  elements. Complete valid-algorithm orbits remain open.
- **Conductance of structured basins (§9.9).** The short-syzygy walk's
  support-counting bound gives stationary mass at most $2^{-878}$ for weight
  at most 7 (raw reciprocal log₂ bound ≈878.558895), hence by Kac a mean
  recurrence interval at least $2^{878}$ when
  conditioned on a stationary visit. It does not bound first hitting from an
  arbitrary or unconditioned stationary start. A full TV/conductance profile
  of the low-weight basin remains open.

---

## 9. Computed facts

### 9.1 Structure (earlier scripts)

| fact | status |
|---|---|
| naive 2×2 = two rims; fans pair at apex | **[Comp]** `strassen_cube.py` |
| Strassen = 3 square loops + 4 triangles; M1 = tr A·tr B slice; faces x=0,1 triangulated | **[Comp]** `strassen_cube.py` |
| tensor identity (all 64 coefficients) | **[Comp]** `strassen_cube.py` |
| unique relation $d^*$ = ΣStrassen − Σnaive; intersection line = goal | **[Comp]** `gadget_group.py` |
| 16/48 cube symmetries preserve labeled naive set; Strassen orbit = 4 (28 points) | **[Comp]** `gadget_group.py` |
| GF(2) coset in 36-gadget universe: min weight 7, all 4 minimal = orbit | **[Comp]** `gadget_group.py` |
| K_{n,n} layers, chord/diameter structure, fan partition, genus table | **[Comp]** `matrix_complex.py` |
| composition = Kronecker: 7², 7³ verified; 7/18 cost accounting | **[Comp]** `hub_composition.py`, `hub_uniform.py` |
| $\varepsilon$ injective on U₂ (rank-1 box products ↔ 1-D marginals); wt-2 syzygies = 0 | **[Comp]** `syzygy_graph.py` |
| wt-3 / wt-4 syzygies = 3 000 / 31 500; span(wt≤4) = full 936-dim kernel | **[Comp]** `syzygy_graph.py` |
| cancellation weight $\omega$ = shared-face count; values ∈ {1,2,4} | **[Comp]** `syzygy_graph.py` |
| Strassen face-sharing graph = wheel $W_7$ (M1 hub + rim 6-cycle) | **[Comp]** `syzygy_graph.py` |

### 9.2 Uniform-model search (`uniform_search.py`, GF(2), support cap 2)

**Universe U₂ (n=2):** all gadgets with form supports ≤ 2 (10 forms/side →
1000 multiplicative gadgets, naive 8 included; 448 goal-covering).

- rank(gadget span) = 64, **kernel (syzygy) dimension 936**: the full coset
  has 2^936 elements — exhaustive coset enumeration is hopeless, quantifying
  why "rank = coset leader" is a genuinely hard problem.
- **Failure data (heuristic guidance):** blind residual-pursuit (~850 beam/
  anneal restarts) and single-correct-gadget-seeded runs (70) found *no*
  weight-7 solution: the XOR-residual landscape has no usable gradient
  toward optimal coset leaders. Guidance must supply structure, not fitness.
- **Exact enumeration of tight-cover solutions** (coverage-parity argument:
  8 goal monomials each need odd incidence; tight weight-6 → profiles
  (3,1⁵),(2,2,1⁴), weight-7 → (2,1⁶); off-goal junk XOR = 0 solved by
  meet-in-the-middle; ~21 s):
  - weight 6: **0 solutions**;
  - weight 7: **exactly 4 solutions**;
  - **all 4 are precisely the cube-symmetry orbit of Strassen**, 0 sporadic.

  ⇒ Computational theorem in U₂: *every minimal tight-cover GF(2)
  bilinear algorithm for ⟨2,2,2⟩ is a cube transform of Strassen* — a
  machine-verified de Groote-type uniqueness, and simultaneously rank ≥ 7
  within this class. Caveats: tight-cover only (no double-cover
  cancellations); weight ≤ 5 profiles not exhausted; support cap 2;
  classical: R = 7 over arbitrary fields [Hopcroft–Kerr/Winograd].

**Universe U₃ (n=3):** 45 forms/side → 91 125 multiplicative gadgets; naive 27.

- coarse GF(2) flatten-rank check = 9 (weak); true window 19 ≤ R ≤ 23.
- **sufficiency as an instrument [Comp]** (`sufficiency.py`): as a binary gate
  the certificate is nil-value (it always passes — the singleton gadgets are
  the standard basis of $GF(2)^{\dim T}$, so $\ker\varepsilon^{*}=0$: U₂ rank
  64/64, U₃ 729/729, syzygy dim = 91 125 − 729 = **90 396** exact). Its real use
  is a *restriction scan* of $\mathrm{rank}(\mathrm{im}\,\varepsilon)$ as $U$ is
  cut by class. Structural finding it surfaces: every non-singleton gadget has
  even weight (2/4/8), so non-singletons span exactly the **even-parity
  subspace** (dim $\dim T\!-\!1$: U₂ 63, U₃ 728); the goal (weight $n^3$) is
  singleton-free reachable **iff $n$ is even** (U₂ wt 8 → yes; **U₃ wt 27 → no**,
  residual wt 1), so for odd $n$ any GF(2) algorithm needs an odd number of
  odd-weight (singleton) gadgets. Distinction held: sufficiency (span rank) is
  *not* the flatten rank (tensor-rank lower bound; A-flatten recomputed = 4/9).
- guided beam (41 rounds, ~4 min): **no improvement over naive (27) found**.
  Interpretation: the coset at this scale (kernel dim = 90 396) dwarfs naive
  heuristics; compressions toward Laderman's 23 need structural priors
  (geometry/type guidance), as Part I's failure data already suggests.
  Not a statement about the true rank.

### 9.3 Syzygy-interaction structure (`syzygy_graph.py`, GF(2), support cap 2)

Grade the syzygy group $S=\ker\varepsilon$ (dim 936) by Hamming weight and
enumerate short syzygies by meet-in-the-middle on $\varepsilon(g)\triangle\varepsilon(g')$:

| datum | value | status |
|---|---|---|
| weight-2 syzygies | 0 | **[Comp]** |
| weight-3 syzygies | 3 000 | **[Comp]** |
| weight-4 syzygies | 31 500 | **[Comp]** |
| $\mathrm{span}(\text{wt}\le 4)$ | $936 = \dim S$ | **[Comp]** |
| $\mathrm{span}(\text{wt-3 alone})$ | $936$ (wt-4 syzygies redundant) | **[Comp]** `syzygy_basis.py` |
| $\mathrm{rank}(\mathrm{im}\,\varepsilon)$, $\dim\ker\varepsilon^{*}$ | $64$, $0$ | **[Comp]** |

**Injectivity.** $\varepsilon$ is injective on rank-1 gadgets: each maps to a
box product $\mathrm{supp}(\alpha)\times\mathrm{supp}(\beta)\times\mathrm{supp}(\gamma)$,
determined by its three 1-D marginals. Hence *no pair of gadgets is ever a
syzygy*; every interaction needs closure terms. (The minimal syzygy containing
the M3/M5 pair of §5 has **weight 5** — $2$ Strassen $+\,3$ support-2 gadgets;
wt-3/wt-4 closure are impossible, wt-5 exists. The earlier-cited "weight 8" is
only the *singleton* closure: $2$ naive-goal $+\,4$ off-goal singletons, not
"6 naive cells".) $\mathrm{rank}(\mathrm{im}\,\varepsilon)=64=\dim T$
moreover gives $\ker\varepsilon^{*}=0$: U₂ is *sufficient* — every target,
in particular the goal, is reachable — so there is no harmonic obstruction to
reachability in this universe.

**Cancellation weight.** For gadgets $g,g'$ with masks $m,m'$,
$$\omega(g,g') = \tfrac12\bigl(|m|+|m'|-|m\triangle m'|\bigr) = |m\cap m'|,$$
the number of shared geometric faces. Because both supports are box products,
$\omega\in\{1,2,4\}$. *GF(2) caveat:* $\omega$ counts shared *support* cells;
over GF(2) "shared" and "cancelling" coincide, but over $\mathbb{Z}$ a shared
face is a legal cancellation only with opposite relative signs — the move graph
is faithful mod 2, and the $\mathbb{Z}$-side must add a sign-match bit per edge.
The graph $\Gamma_{\mathrm{canc}}$ on all pairs with $\omega\ge1$ has 97 056
edges (mean degree 194); the short-syzygy skeleton $\Gamma_{\mathrm{syz}}$
(pairs co-occurring in a wt-3/4 syzygy) is connected on all 1000 gadgets, each
belonging to exactly 135 short syzygies. The 34 500 short syzygies are
persisted as toggle vectors (`u2_syzygies_w4.json`) for the guided beam.

**Structure recovery (acceptance test).** Restricted to the 15 known points,
$\Gamma_{\mathrm{canc}}$ recovers Strassen's face-cancellation structure
unprompted:

- the Strassen face-sharing graph is the **wheel $W_7$** — M1 (the trace slice)
  hub, M2–M7 the rim 6-cycle $M2\!-\!M4\!-\!M7\!-\!M5\!-\!M3\!-\!M6\!-\!M2$;
- the M3/M5 edge is exactly the shared cell $A_{11}B_{22}C_{12}$, the diagonal
  named in §5;
- naive↔Strassen are 2 BFS hops apart in $\Gamma_{\mathrm{syz}}$.

But Strassen is only **top-tail** cancellation-rich vs random 7-gadget sets
(internal weight 12 vs random mean 5.4; $P(\text{random}\ge\text{Strassen})=5.9\%$):
the skeleton *faithfully records* the structure but does not *singularly point*
at it. This is the operational content of $d^*$ (weight 15, in the span of
short syzygies but not itself short): **the short-syzygy graph is a move
generator, not a destination heuristic.** It upgrades §7 step 2
(bit-adjacency) but must be combined with the residual fitness, not replace it.
The post-review pipeline this motivates is corrected in `plan-1.md` (Step 5):
the beam was internally inconsistent and is replaced by syndrome decoding.

### 9.4 Corrected search facts (`syzygy_basis.py`, `isd_decode.py`, `lift_check.py`)

| fact | status |
|---|---|
| GF(2) move-atom basis: greedy from persisted short syzygies; rank 936, **entirely weight-3** (no wt-4 needed) | **[Comp]** `syzygy_basis.py` |
| $d^{*}$ (wt 15) reduces to 0 on the basis; needs **25** of 936 basis vectors; reconstruction matches | **[Comp]** `syzygy_basis.py` |
| **One-toggle theorem:** among all 34,500 short toggles, none decreases naïve weight and exactly 24 weight-4 toggles are neutral; the W=128/depth-12 beam result is empirical and proves no global path claim | theorem **[Comp-chart]**; beam **[Empirical]** `syzygy_basis.py` |
| rank = syndrome decoding; GENUINE Dumer split-syndrome ISD (random info set + GF(2) RREF + window collision; syndrome-agnostic, no goal-sparsity) recovers a weight-7 leader (~12 s); goal-sparse MITM retained only as a U₂-only baseline | **[Comp]** `isd_decode.py` |
| Symmetry fixing: WLOG = de Groote 1978 uniqueness-up-to-isotropy **[Lit]**; fixing M1, $s'=s\oplus\varepsilon(M1)$ decoded INDEPENDENTLY for a weight-6 completer (not filtered from the already-decoded leaders) | **[Comp]** `isd_decode.py` |
| GF(2)$\to\mathbb{Q}$ lift gate: naive uniform-sign lift is **inconsistent**; a general ±1-form signed SOLVER finds Strassen's signs from the support alone ($\lambda{=}[1,1,1,{-}1,{-}1,{-}1,1]$, identity verified over $\mathbb{Z}$); U₃ SAT/ILP instantiation open | **[Comp]** `lift_check.py` |

**Operational consequences.** (i) The old Step 3.4 "does the basis accelerate
the beam?" remains algorithm-dependent and empirical; the exact result is only
that no single short toggle decreases naïve weight. (ii) The old Step 5 beam ordering was **contradictory** ("toggle
syzygies" keeps residual $\equiv0$; "residual-weight ordering" needs it to
vary) and is withdrawn in favour of the decoder. (iii) A GF(2) solution is only
**support**; the classical-validity gate is a separate signed solve over
$\mathbb{Q}$, mandatory for any $U_3$ hit. (iv) Geometry must enter as a
*destination* signal (internal cancellation weight, $W_7$-fidelity, tight-cover
profile), not merely as $\omega$-weighted moves.

---

### 9.5 Sparse-chart geometry as a destination signal (`geometry_score.py`)

Turning geometry from a move weight into a RANKING over candidates:

| datum | value | status |
|---|---|---|
| internal weight $W(\text{Strassen 7})=\sum_{g<g'}\omega(g,g')$ | 12 | **[Comp]** |
| $W$ of the 4 enumerated leaders (G16 chart orbit) | all 12 (G16-consistent; no full descent claim) | **[Comp-chart]** |
| random wt-7 set: mean $W$ / $P(W\ge 12)$ | 5.42 / 5.7% | **[Comp]** |
| $W_7$-fidelity: leaders all wheel $W_7$; random wt-7 sets 0/5000 | sharp signal | **[Comp]** |
| caveat: raw $W$ is size-confounded (wt-8 near-misses $W\approx16>12$) | within-class only | **[Comp]** |

So geometry is a usable *chart destination* signal: invariant under the
verified `G16` chart subgroup on the enumerated leaders,
top-tail within a weight class, and $W_7$-sharp — but raw $W$ ranks within a
fixed weight only (Hamming weight stays the cross-class objective). Executes the
plan's §3.4 priority; review fix #6.

### 9.6 Support-Gram visualization (`knot_invariants.py`, historical plan-2)

No embedded link was constructed.  In the chosen coordinate chart,
$\omega(g,g')=|m_g\cap m_{g'}|$ is support overlap and
$L(S)[i,j]=\operatorname{pop}(m_i\cap m_j)$ is its support Gram matrix
(diagonal $|m_i|$).  Every item in this section is chart data:

| datum | value | status |
|---|---|---|
| $L$(naive 8) | identity $I_8$ — disjoint-support singleton baseline | **[Comp]** historical tag |
| $L$(Strassen 7) | $\operatorname{diag}(8,4I_6)+\operatorname{adj}(W_7)$ (hub-first) | **[Comp]** |
| $\det L$(Strassen) | $18900=2^2 3^3 5^2 7$ | **[Comp]** |
| elementary divisors | $(1,1,1,1,3,15,420)$; $\operatorname{coker}L\cong\mathbb{Z}/3\oplus\mathbb{Z}/15\oplus\mathbb{Z}/420$ | **[Comp]** |
| $L\bmod 2$ | alternating, GF(2)-rank 6, nullity 1 | **[Comp]** |
| positive definiteness | strict diagonal dominance ($8>6;\ 4>3$) $\Rightarrow\sigma(L)=(7,0)$ — tautological | **[Comp]** |
| G16 consistency | identical $(\det,\mathrm{SNF})$ on four enumerated leaders; no full descent claim | **[Comp]** historical tag |
| Kronecker multiplicativity | $\omega((g_1,h_1),(g_2,h_2))=\omega(g_1,g_2)\omega(h_1,h_2)$, all 1275 pairs of $\mathrm{Strassen}^{\otimes2}$ | **[Comp]** |
| $\det L(\mathrm{Strassen}^{\otimes2})$ | $=\det(L)^{14}$ exactly (connected-sum law) | **[Comp]** |
| apex chord diagram $K_{3,3}$ | $\mathfrak{gl}_n$ weight system $=n^2=\dim M_n$, brute $n\le4$ | **[Comp]** |
| layer width | $\operatorname{tw}(K_{2,2})=2,\ \operatorname{tw}(K_{3,3})=3$ ($\operatorname{tw}(K_{n,n})=n$) | **[Comp]** |
| 11-move expression for $d^*$ | $\le 11$ for this fixed move presentation **[Comp, certificate `u_dstar_witness.pkl`]**; no first strictly decreasing move exists by §9.4, while bounded restart failures are empirical; exact minimum is **[Open]** | **[Comp-chart/Empirical]** |
| conservation law (sec.4) | $W(S)=\sum_{c}\binom{k_c}{2}\ge\frac{\sum|m|-|\Phi|}{2}$, **equality iff tight**; Strassen: $\sum|m|=32,|\Phi|=8,W=12$ — equality, coverage $[1^8,2^{12}]$; naive: $8,8,0$ — equality | **[Comp]** |

**Re-correction on $u(d^*)$ (review).** The draft's beam bound was challenged
("not reproduced by local search, withdrawn to $\le 25$"); a beam run **with
back-pointers** certifies $u(d^*)\le 11$ (witness persisted and re-verified
in `knot_invariants.py` §C): the restart searches' failure to *find* the path
is evidence about restart search, not about the bound — the $d^*$ barrier is
crossed by wide exploration, not by restarts, mirroring the §9.4 ISD lesson
yet again. A strictly decreasing path cannot start because §9.4 proves there is
no decreasing first toggle; neutral moves prevent the former strict-minimum
wording. Signature
is useless (positive-definiteness kills Gordon–Litherland for $L$); the
discriminating content is $\det$/SNF/mod-2-class + the face graph $W_7$. The
conservation law (sec.4) is the first obstruction of the right shape: a rank-$r$
algorithm with support profile $P$ must satisfy the identity with
$|\Phi|=n^3$; profiles whose minimal $\sum\binom{k_c}{2}$ exceeds
$\binom{r}{2}\cdot4$ are ruled out without search.

### 9.7 Signed support-Gram form (`linking_signed.py`, historical plan-2 Step 7)

Unsigned $L$ is GF(2)-faithful; the classical diagram carries signs. With the
$\pm1$-form signed decomposition of `lift_check.py` (scalar $\lambda_g$ and
per-form signs), $\operatorname{coeff}_g(p)=\lambda_g\,a\,b\,c\in\{\pm1\}$ and
$L^{\pm}[i,j]=\sum_{p\in m_i\cap m_j}\operatorname{coeff}_i(p)\operatorname{coeff}_j(p)$:

| datum | value | status |
|---|---|---|
| shared-face sign profile | **every** shared face cancels ($\operatorname{coeff}_i\operatorname{coeff}_j=-1$, all 12) | **[Comp]** |
| $L^{\pm}$(Strassen) | $=\operatorname{diag}(|m_i|)-\operatorname{adj}(W_7)=2\operatorname{diag}-L$ | **[Comp]** |
| $\det L^{\pm}$ | $13500=2^2 3^3 5^3$ (vs $18900$) — a sharper chart diagnostic | **[Comp-chart]** |
| elementary divisors | $(1,1,1,1,5,15,180)$ | **[Comp]** |
| mod-2 acceptance | $L^{\pm}\equiv L$ entrywise; $\det$ agrees mod 2 | **[Comp-chart]** |
| G16 consistency | $(\det 13500,\mathrm{SNF},\sigma)$ identical on four enumerated leaders | **[Comp-chart]** |
| signature $\sigma(L^{\pm})$ | $(7,0)$ — **still tautological** ($\operatorname{diag}-\operatorname{adj}$ is also strictly diagonally dominant $\Rightarrow$ positive-definite) | **[Comp]** |

**Outcome (measured, not claimed).** The plan's "live candidate" — a
nontrivial real signature — is **not realised at $n=2$**: because every shared
face cancels (the signed decomposition sums to the goal, so off-diagonal
contributions are cancellations), $L^{\pm}=\operatorname{diag}-\operatorname{adj}$ stays
strictly diagonally dominant and positive-definite, so $\sigma=r=7$ for **both**
signs. Signing *does* sharpen the determinant/SNF ($18900\to13500$, dropping the
factor 7), but it does not escape the tautological signature. Escaping it needs
the framed/virtual route (sec.2.2) or $n\ge3$ **[Open]**.

### 9.8 Chart-subset orbit census (`orbit_census.py`, historical plan-2 Step 9)

This is orbit enumeration under the verified cube-induced subgroup G16, not
classification under the full tensor stabilizer.

| datum | value | status |
|---|---|---|
| $G16$ (acts on the typed $(A,B,C)$ chart universe) | $|G|=16$ — all cube-induced maps compatible with this construction; completeness among monomial stabilizers is not claimed | **[Comp-chart]** |
| Pólya subset census | exact Burnside orbit counts of weight-$w$ subsets of $1000$ / $448$-goal-covering gadgets, $w=1..14$ | **[Comp]** |
| tight-cover weight-7 leaders | the 4 leaders enumerated by `uniform_search.py` are **one orbit** under $G$ ($|\mathrm{Stab}|=4$, $|\mathrm{orbit}|\cdot|\mathrm{Stab}|=16=|G|$); this does not establish the full coset coefficient $a_7$ | **[Comp]** |
| valid-algo orbits, $w\ge 8$ | coset-Burnside with the 64-bit syndrome constraint (identity term = # valid weight-$w$ algos, not computed) | **[Open]** |
| product-action tower | exact $G^k\rtimes S_k$ cycle data and arbitrary-subset orbit counts for $k=1,2,3$, through weight 14, on the 1000- and 448-point domains; no syndrome constraint | **[Comp]** finite census |
| syndrome-valid tower / asymptotics | valid-algorithm counts, an infinite-level generating function, and Meinardus/Hayman hypotheses | **[Open]** |

Among the 48 cube symmetries tested by this construction, exactly 16 induce the
typed chart action. This does not enumerate every monomial or linear tensor
stabilizer.

### 9.9 Mixing obstruction (`mixing_bound.py`, plan-2 Step 10)

The short-syzygy random walk on $\mathbb{F}_2^{1000}$ (step set = 34 500
wt-3/4 syzygies, spanning $S=\ker\varepsilon$, dim 936) has eigenvalues
$\lambda_a=\frac1M\sum_{s}(\!-\!1)^{\operatorname{pop}(a\&s)}$ (Diaconis character
averages):

| datum | value | status |
|---|---|---|
| regularity | every gadget lies in **exactly 135** syzygies (regular Cayley graph) | **[Comp]** |
| weight-1 eigenvalues | $\lambda_{e_g}=1-2\cdot135/34500=0.99217$ for all $g$ | **[Comp]** |
| spectral gap | $1-\lambda_2\le9/1150\approx0.00782609$; relaxation $\ge1150/9\approx127.778$ steps; no matching gap lower bound or mixing upper bound | **[Comp]** one-sided bound |
| random-char eigenvalues | mean $|\lambda|\approx0.0041\approx1/\sqrt M$ in 400 deterministic-seed samples | empirical |
| stationary weight | sampled uniform-coset weights center near $N/2=500$ (2000 deterministic-seed samples: mean 500.2, range $[440,552]$) | empirical |
| stationary rarity / recurrence | weight-$\le r$ coset elements $\le\sum_{k\le r}\binom{N}{k}$, so stationary mass is at most that$/2^{936}$; Kac then gives conservative mean recurrence intervals (conditioned on a stationary visit) of at least $2^{878},2^{826},2^{781}$ for $r=7,15,23$ (raw log₂ bounds ≈878.558895/826.893504/781.573130) | **[Comp]** |

**Correct reframe of the plan's "torpid mixing".** Weight-1 characters prove
only $1-\lambda_2\le9/1150$, hence relaxation time at least
$1150/9\approx127.778$ steps. They do not prove a matching lower bound on the
gap or mixing in about 128 steps; the
remaining-character computation is a sample. Independently, support counting
proves that the uniform coset measure of weight at most 7 is at most
$2^{-878}$ conservatively (raw reciprocal log₂ bound ≈878.558895). Kac's
formula converts this into a mean *return* interval at least $2^{878}$ when
the chain is conditioned on a stationary visit to that set. It
does not lower-bound the first hit from the naive state, an arbitrary state, or
an unconditioned stationary start. Thus stationary rarity is a rigorous
obstruction to uniform sampling of the lower tail, while claims about every
local sampler or a particular starting state remain **[Open]**.

### 9.10 $n{=}3$ framework (`laderman_link.py`, plan-2 Step 8, gated)

| datum | value | status |
|---|---|---|
| $n{=}3$ linking machinery | $L$/det/SNF/$W$/face-graph/tight-cover/conservation-law generalised to 729-dim; verified on naive-27 ($L=I_{27}$, $W=0$, tight, conservation identity) | **[Comp]** |
| genus correction | $\operatorname{genus}(K_{n,n})=\lceil(n-2)^2/4\rceil$: $n{=}2{:}0(S^2),\ n{=}3{:}1,\ n{=}4{:}1$ (TORUS, not genus 3), $n{=}5{:}3,\ n{=}6{:}4$ — genus 3 first at $n{=}5$; skein ambitions at $n{=}3,4$ both on $T^2$ | **[Comp]** |
| rank-26 block algorithm | $\langle3,3,3\rangle$ split $i,j,k\in\{0,1\}$ (the $\langle2,2,2\rangle$ corner, done by Strassen-7 transplanted verbatim) $+$ $19$ naive fringe singletons: GF(2)-verified rank $26<27$; the first non-naive $n{=}3$ instance | **[Comp]** |
| $L$(block-26) | block-diagonal: the $7\times7$ Strassen corner (det $18900$, SNF $(1,1,1,1,3,15,420)$, $W_7$ wheel — inherited *verbatim* from $n{=}2$) $\oplus\,I_{19}$; tight-cover; conservation identity $W=12=(\sum|m|-|\Phi|)/2$ | **[Comp]** |
| bounded `n=3` coordinate experiment | three named block-26-minus-3 starts (3 of 969 deletion triples) stall at coordinate-wise fixed points at error 3 under the implemented refit rule; no multi-step-path conclusion | **[Empirical chart]** |
| Laderman-23 support-overlap graph | needs an independently published 23-product decomposition; block-26 is circular evidence and the three local runs prove no impossibility | **[Open]** |

Step 8 is executed as an honest **framework plus obstruction**: the linking
package generalises to $n{=}3$ (verified on naive-27) and now also runs on a
*verified rank-26* algorithm (Strassen corner $+$ fringe), whose linking form is
block-diagonal — the $n{=}2$ Strassen corner ($W_7$, det $18900$) inherited
verbatim $+$ $19$ isolates. That structure is built in (the corner *is*
Strassen), so it does not settle the plan's gate. The three recorded starts
stall under one coordinate rule; this is neither exhaustive over the 969
deletion triples nor a path-unreachability theorem. The Laderman-23
support-overlap graph stays **[Open]**: the framework
is ready and auto-verifying (`analyse_algorithm` $+$ the GF(2) gate) — supply
the $23$ $(S_A,S_B,S_C)$ triples and the full package runs. Per the plan's own
gate (sec.8), if a transcribed Laderman-23 returns a **generic** face graph,
knot language fails at $n{=}3$ honestly.

### 9.11 Fixed-coset duality, certificates, and finite tower (`plan-3.md`)

For a nonzero coset $C=x_0+\ker\varepsilon$ of length $N$, with independent
syndrome dimension $d$, the exact row-code MacWilliams identity is

$$
a_w=2^{-d}\sum_{u\in\mathbb F_2^d}
(-1)^{u\cdot\bar\Phi}K_w(\operatorname{wt}(\bar\varepsilon^*u)),
\qquad a_0=0,\quad \sum_w a_w=2^{N-d}.
$$

The plan-3 implementation separates exact identities, partial observations,
outer relaxations, and syndrome-free subset counts:

| component | executed result | status |
|---|---|---|
| exact identity | all coefficients agree with direct coset enumeration on three nontrivial toy universes; the fixed-coset normalizations $a_0=0$ and $\sum a_w=2^{N-d}$ are checked | **[Comp]** |
| U₂ sparse-input scan | all 43,744 dual inputs of support 1–3 are scanned with exact positive/negative shell counts and 2,834 goal-isotropy orbits; coordinate inputs give dual words of weight 64 | **[Comp]** partial scan |
| dual distance | the scan proves only $d^\perp\le64$; dense inputs can repeat or improve observed output weights, so shell completeness and the true minimum remain unknown | **[Open]** |
| fixed-coset outer LP | exact primal/dual/Farkas verifiers pass toy regressions; an exact U₂ primal counter-witness has $a_1>1$ and $L_r=\sum_{w<r}a_w\ge1$ for every $r\ge2$ | **[Comp negative]**: only r=1 certified |
| origin-rooted moments | a six-bit carry lift gives 1,384 Boolean variables and 64 exact linear equations; the Boolean Lasserre PSD/lower-bound and $G$-averaging proofs close; at level 1, $M_1$ is $1385\times1385$ and degree-0/1/2 moment-orbit counts are 1/118/61,386 | **[Comp]** formulation/checks; numerical blocks/rank bound **[Open]** |
| finite product-action tower | for $G^k\rtimes S_k$, $k=1,2,3$, exact cycle indices and arbitrary-subset orbit GFs through weight 14 are computed without materializing $U^k$; point-orbit counts are 82/3,403/95,284 on 1000 points and 36/666/8,436 on 448 points | **[Comp]** finite census |
| tower non-claims | those subset counts omit the syndrome constraint; no infinite-level GF or verified Meinardus/Hayman hypotheses were derived | **[Open]** |

The coordinate-support-one family has output weight 64 for all 64 inputs and
sign split 56 positive/8 negative, contributing $48K_w(64)$ to the transform.
This is a restricted input family, not the complete output-weight-64 shell.
Likewise, the four tight-cover weight-7 solutions already enumerated are not
known to equal the full coefficient $a_7$.

The chart rate $\rho(A)=\log\det L(A)/r(A)$ is Kronecker-additive for the
recorded representatives and a rank-weighted mean under direct sum
**[Comp-chart]**. Numerically,
$\rho(\mathrm{naive})=0$, $\rho(\mathrm{Strassen})\approx1.4067$,
$\rho(\mathrm{block\text{-}26})\approx0.3787$, and
$\rho(\mathrm{Strassen}^{\otimes2})\approx2.8134$. It is an
unsigned-support statistic, not an algorithm invariant or an established
asymptotic-spectrum separation.

## 10. Files

| file | content |
|---|---|
| `strassen_cube.py` | geometry of the 2×2 cube; gadget classification; cancellation demo |
| `gadget_group.py` | the gadget group over ℚ and GF(2); relation uniqueness; orbit; coset enumeration |
| `matrix_complex.py` | general-n naive complexes ($K_{n,n}$ layers, fans, genus) |
| `hub_composition.py` | gadgets-as-hubs; Strassen^2, Strassen^3 verification |
| `hub_uniform.py` | the uniform 3-cell model; hub-collapse; 7/18 accounting |
| `uniform_search.py` | guided residual search in support-capped universes (n=2, n=3) |
| `syzygy_graph.py` | cancellation-weighted short-syzygy move graph; wheel $W_7$; structure-recovery test |
| `verify_review.py` | ground-truth reproduction of the §9.3 table + $\ker\varepsilon^{*}$ |
| `gadget_universe.py` | shared universe construction + GF(2) LA + dedup'd short-syzygy enumeration + persistence |
| `sufficiency.py` | Step 2: sufficiency as an instrument (restriction scan; even-parity finding) |
| `verify_closure.py` | minimal-closure search settling the {M3,M5} weight-5 fact |
| `u2_syzygies_w4.json` | persisted 34 500 short-syzygy toggle vectors (wt-3/4) for Step 5 |
| `syzygy_basis.py` | GF(2) move-atom basis + $d^{*}$ anchor + exact nondecreasing/24-neutral one-toggle profile; bounded beam empirical |
| `isd_decode.py` | Step 5: genuine Dumer split-syndrome ISD (syndrome-agnostic) + goal-sparse MITM baseline + de Groote symmetry fixing |
| `lift_check.py` | GF(2)$\to\mathbb{Q}$ classical-validity gate: general ±1-form signed solver (necessity + solver; U₃ SAT/ILP open) |
| `geometry_score.py` | historical sparse-chart destination diagnostics (Σω, $W_7$-fidelity; G16 consistency and sampled dynamic range) |
| `operad_dp.py` | Step 4: Kronecker DP with cached optima + [Lit] seed; builds+verifies composite-$N$ algorithms (bound vs built) |
| `knot_invariants.py` | historical sparse-chart support Gram $L$/det/SNF, Kronecker identity, short-move length $\le11$ **[Comp, certificate `u_dstar_witness.pkl`]**, bounded restart experiment, sec.4 conservation law |
| `linking_signed.py` | plan-2 Step 7: signed linking form $L^{\pm}=\operatorname{diag}-\operatorname{adj}(W_7)$; $\det 13500$, SNF $(1,1,1,1,5,15,180)$; mod-2-acceptance; signature $(7,0)$ stays tautological |
| `laderman_link.py` | n=3 support-overlap machinery; rank-26 block control; three explicitly scoped coordinate-descent starts; independent rank-23 corpus gate remains **[Open]** here |
| `gadget_isotropy.py` | shared import-safe, verified 16-element U₂ gadget/tensor action used by the sparse-character and tower censuses |
| `orbit_census.py` | plan-2 Step 9: exact level-1 Pólya subset census under the shared $|G|=16$ action; four tight-cover weight-7 leaders form one orbit; complete valid-algorithm census **[Open]** |
| `mixing_bound.py` | plan-2 Step 10: character averages prove gap $\le9/1150$ and relaxation $\ge1150/9$; support counting plus Kac proves a conservative stationary conditioned recurrence interval $\ge2^{878}$ for weight $\le7$, not an arbitrary-start hitting bound |
| `coset_macwilliams.py` | plan-3 Step 11: exact fixed-coset MacWilliams checks on three toys; complete support-1–3 U₂ input scan and isotropy orbits; $d^\perp\le64$ only |
| `delsarte_lp.py` | plan-3 Step 12: exact rational primal/dual/Farkas verifiers; U₂ primal counter-witness proves the outer relaxation underdetermined for every r≥2 |
| `terry_form.md` | plan-3 Step 13: carry-lifted origin-rooted Boolean Lasserre formulation, PSD/lower-bound proof, and symmetry averaging; numerical certificate **[Open]** |
| `terry_form_check.py` | exact carry equivalence, row action, cycle profiles, and level-1 moment-orbit counts |
| `tower_meinardus.py` | plan-3 Step 14: exact finite product-action cycle indices and arbitrary-subset orbit GFs for both base domains, k=1..3 and weight≤14; syndrome-valid/asymptotic counts **[Open]** |
| `plan-3.md` | reviewed fixed-coset duality/certificate/tower program and executed outcomes (Steps 11–14) |
| `plan-2.md` | the knot-theory-of-composition plan this section executes (Steps 7–10) |
| `plan-1.md` | refined search-guidance plan (post-review): Tools A/B/C, corrected for the decoding reframing |
