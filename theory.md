# A Gadget Calculus for Bilinear Matrix Multiplication

Working notes, consolidated. Everything marked **[Comp]** is machine-verified by
the scripts in this directory (see §10). Everything marked **[Lit]** is a known
result in the tensor-rank literature. Everything marked **[Open]** is not known.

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

**[Lit]** $R(\langle 2,2,2\rangle) = 7$ over any field (Hopcroft–Kerr 1971;
Winograd 1971); the optimal decomposition is unique up to the isotropy group
(de Groote 1978); for 3×3, $19 \le R \le 23$ (Bläser, Laderman).

**[Open / program]** 
- A topological or chain-level *new proof* of the lower bound 7 (relative
  invariants, persistence signature).
- Geometric placement of Laderman's 23 gadgets (n=3 layer tori + wiring).
- A gadget-complex mechanism explaining Shitov-type subadditivity.
- Restricted-class lower bounds via support filtration: $R_r$ as a clean
  computable stratification.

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
| **Strict-local-minimum theorem:** naive is a strict local min of the short-syzygy-toggle neighbourhood (every toggle increases weight); full-width beam W=128, all 34 500 toggles, 12 depths — stuck at wt 8, closest Hamming to Strassen = 7 | **[Comp]** `syzygy_basis.py` |
| rank = syndrome decoding; GENUINE Dumer split-syndrome ISD (random info set + GF(2) RREF + window collision; syndrome-agnostic, no goal-sparsity) recovers a weight-7 leader (~12 s); goal-sparse MITM retained only as a U₂-only baseline | **[Comp]** `isd_decode.py` |
| Symmetry fixing: WLOG = de Groote 1978 uniqueness-up-to-isotropy **[Lit]**; fixing M1, $s'=s\oplus\varepsilon(M1)$ decoded INDEPENDENTLY for a weight-6 completer (not filtered from the already-decoded leaders) | **[Comp]** `isd_decode.py` |
| GF(2)$\to\mathbb{Q}$ lift gate: naive uniform-sign lift is **inconsistent**; a general ±1-form signed SOLVER finds Strassen's signs from the support alone ($\lambda{=}[1,1,1,{-}1,{-}1,{-}1,1]$, identity verified over $\mathbb{Z}$); U₃ SAT/ILP instantiation open | **[Comp]** `lift_check.py` |

**Operational consequences.** (i) The old Step 3.4 "does the basis accelerate
the beam?" is a **[Comp] theorem with a predetermined negative answer**, not
[Open]. (ii) The old Step 5 beam ordering was **contradictory** ("toggle
syzygies" keeps residual $\equiv0$; "residual-weight ordering" needs it to
vary) and is withdrawn in favour of the decoder. (iii) A GF(2) solution is only
**support**; the classical-validity gate is a separate signed solve over
$\mathbb{Q}$, mandatory for any $U_3$ hit. (iv) Geometry must enter as a
*destination* signal (internal cancellation weight, $W_7$-fidelity, tight-cover
profile), not merely as $\omega$-weighted moves.

---

### 9.5 Geometry as a destination signal (`geometry_score.py`, correction #6)

Turning geometry from a move weight into a RANKING over candidates:

| datum | value | status |
|---|---|---|
| internal weight $W(\text{Strassen 7})=\sum_{g<g'}\omega(g,g')$ | 12 | **[Comp]** |
| $W$ of the 4 leaders (isotropy orbit) | all 12 (isotropy-invariant) | **[Comp]** |
| random wt-7 set: mean $W$ / $P(W\ge 12)$ | 5.42 / 5.7% | **[Comp]** |
| $W_7$-fidelity: leaders all wheel $W_7$; random wt-7 sets 0/5000 | sharp signal | **[Comp]** |
| caveat: raw $W$ is size-confounded (wt-8 near-misses $W\approx16>12$) | within-class only | **[Comp]** |

So geometry is a usable *destination* signal: isotropy-invariant on the optima,
top-tail within a weight class, and $W_7$-sharp — but raw $W$ ranks within a
fixed weight only (Hamming weight stays the cross-class objective). Executes the
plan's §3.4 priority; review fix #6.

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
| `syzygy_basis.py` | Step 3 (corrected): GF(2) move-atom basis (all wt-3) + $d^{*}$ anchor + strict-local-min theorem |
| `isd_decode.py` | Step 5: genuine Dumer split-syndrome ISD (syndrome-agnostic) + goal-sparse MITM baseline + de Groote symmetry fixing |
| `lift_check.py` | GF(2)$\to\mathbb{Q}$ classical-validity gate: general ±1-form signed solver (necessity + solver; U₃ SAT/ILP open) |
| `geometry_score.py` | Correction #6: geometry as a destination signal (Σω internal weight, $W_7$-fidelity; isotropy-invariance, dynamic range) |
| `operad_dp.py` | Step 4: Kronecker DP with cached optima + [Lit] seed; builds+verifies composite-$N$ algorithms (bound vs built) |
| `plan-1.md` | refined search-guidance plan (post-review): Tools A/B/C, corrected for the decoding reframing |
