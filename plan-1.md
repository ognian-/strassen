# Plan 1 — Refined Search Guidance (post-review)

Working plan, consolidated after the proposal → review → evaluation cycle.
Status of the three original facets:

| facet | original | verdict | what survives |
|---|---|---|---|
| (a) short-syzygy graph | syzygy-graded interactions | **adopt** (move generator) | cancellation-weighted syzygy move graph |
| (b) Hodge on relative complex | Laplacian-graded residual | **retract** | sufficiency certificate + LLL-reduced syzygy basis |
| (c) graded Hopf bialgebra | μ = direct sum, Δ = Kronecker | **retract** | operadic DP over composition trees (widened operad) |

Everything marked **[Comp]** is machine-verified in this directory (see §6).
**[Lit]** = known tensor-rank result. **[Open]** = not known.

---

## 1. Diagnosis (unchanged, §9.2)

In U₂ the syzygy group has dimension 936; blind residual pursuit and
single-correct-gadget seeding find *no* weight-7 solution. The XOR-residual
landscape has no usable gradient toward optimal coset leaders. **Guidance must
supply structure, not fitness.** This plan is about *which* structure, with the
review's calibrations baked in.

---

## 2. The refined object

Replace the flat pair (free abelian group $G$, scalar XOR fitness) with **one
operational reframing** and **two tools**:

> **Coset-walk search.** Solutions = affine coset $\mathrm{naive}+S$,
> $S=\ker\varepsilon$ (§4). The search *walks the coset* by toggling syzygies
> $s\in S$: $x\mapsto x\oplus s$ preserves $\varepsilon(x)=\Phi$ and changes only
> the weight. Rank = minimal weight reachable = coset leader.
>
> - **Tool A (move graph):** toggle *short* syzygies, weighted by shared-face
>   (cancellation) count — the geometry-importing move generator.
> - **Tool B (move atoms):** an LLL-reduced basis of $S$ — short, coordinated
>   basis vectors to move along, plus a one-Gaussian sufficiency certificate.
> - **Tool C (composition):** operadic DP (substitution + parallel, widened to
>   restriction/degeneration) for composite sizes, with cached optima.

Explicitly **dropped**: the Hodge-Laplacian residual narrative (circular: knowing
$R_{\mathrm{exact}}\in\mathrm{im}\,\partial$ does not find the cancelling gadget —
that *is* the search problem; and the escalation signal is identically zero in
U₂ since $\mathrm{rank}(\mathrm{im}\,\varepsilon)=64=\dim T\Rightarrow\ker\varepsilon^{*}=0$
**[Comp]**); and the Hopf/bialgebra framing (the Kronecker "coproduct" is a
partial operation, undefined on non-tensor-power algorithms, and μ/Δ
compatibility fails).

---

## 3. Theoretical coverage

### 3.1 Tool A — the cancellation-weighted syzygy move graph

Let $U$ be a gadget universe, $\varepsilon:G\to T$ the expansion, $S=\ker\varepsilon$.
Grade $S$ by Hamming weight. A **short syzygy** is an element of weight $\le k$
(small constant; $k=4$ below).

**Injectivity of $\varepsilon$ on rank-1 gadgets  [Comp].** Each gadget
$(\alpha,\beta,\gamma)$ maps to the box product $\mathrm{supp}(\alpha)\times\mathrm{supp}(\beta)\times\mathrm{supp}(\gamma)$,
which is determined by its three 1-D marginals. Hence distinct gadgets have
distinct masks: **weight-2 syzygies = 0**. Consequence: *no pair of gadgets is
ever a syzygy*; every interaction needs closure terms.

**Shared-face / cancellation weight.** For gadgets $g,g'$ with GF(2) masks
$m,m'$, the number of cancelled (shared) cells under XOR is

$$
\omega(g,g')\;=\;|m\cap m'|\;=\;\tfrac{1}{2}\bigl(|m|+|m'|-|m\oplus m'|\bigr).
$$

$\omega$ is exactly the count of shared geometric faces (the M3/M5 diagonal is
one shared face). Build the weighted graph $\Gamma$ on $U$ with edge weights
$\omega$; restrict attention to edges that close to a short syzygy with few
extra gadgets.

**GF(2) caveat.** $\omega$ counts shared *support* cells. Over GF(2) "shared"
and "cancelling" coincide; over $\mathbb{Z}$ a shared face is a legal
cancellation only with opposite relative signs. The move graph is faithful
mod 2; before the $\mathbb{Z}$-side (`gadget_group.py`) uses it, each edge must
carry a sign-match bit.

**Calibration (review correction 2, [Comp]).** Short syzygies span $S$:

| datum | value | status |
|---|---|---|
| weight-2 syzygies | 0 | **[Comp]** (injectivity) |
| weight-3 syzygies | 3 000 | **[Comp]** |
| weight-4 syzygies | 31 500 | **[Comp]** |
| $\mathrm{span}(\text{wt}\le 4)=\dim S$ | 936 = 936 | **[Comp]** |
| $d^{*}=\Sigma\mathrm{Strassen}\ominus\Sigma\mathrm{naive}$ | weight 15 | **[Comp]** |

So short syzygies give the **move set**, never the **destination**: $d^{*}$ is in
their span but is not itself short, and no weight-$\le4$ edge points at
Strassen. Tool A is a principled candidate-move generator, not a goal-directed
heuristic. (Correction on record: the minimal syzygy containing the pair
{M3,M5} has **weight 5** — $2$ Strassen $+\,3$ support-2 gadgets (wt-3 and
wt-4 closure are impossible; wt-5 exists, verified) — not weight 4 as one draft
had, and not weight 8. The earlier "weight 8" figure is merely the *singleton*
closure, and its six extra cells are $2$ naive-goal $+\,4$ off-goal singletons,
not "6 naive cells". **[Comp]** `verify_closure.py`)

### 3.2 Tool B — sufficiency certificate + LLL-reduced syzygy basis

**Sufficiency certificate.** For universe $U$ and goal $\Phi\in T$: compute
$r=\mathrm{rank}(\varepsilon(U))$ over GF(2) (one Gaussian elimination on the
$|U|\times\dim T$ matrix). If $r=\dim T$, every target — in particular $\Phi$ —
is reachable: $U$ is *sufficient*. The dual obstruction
$\ker\varepsilon^{*}=(\mathrm{im}\,\varepsilon)^{\perp}$ has dimension $\dim T-r$;
in U₂ this is $64-64=0$ **[Comp]**. This is the cheap precondition that should
gate every capped-universe search before any beam runs. (For U₃ the current
"flatten-rank = 9" is the weak form; the full certificate is the strong form.)

**Note on the geometric boundary (correction, do not skip).** It is *not* true
that $\varepsilon=\pi_{\gamma}\circ\partial_{3}$: the boundary of a distributivity
ball is (expanded hemisphere)$-$(contracted hemisphere), and $\varepsilon$ keeps
only the expansion. The correct statement requires the hub convention —
contracted faces land on hub axes and the **hub-closure** condition
(§3: "a hub must cancel in the final sum") is what makes $\varepsilon$ well
defined as $\varepsilon=(\text{hub-projection})\circ\partial_{3}$. Tool B
sidesteps this entirely by working with $\varepsilon$ as a bare linear map and
its kernel; no geometric boundary is invoked. This is why B survives the
collapse of the Hodge narrative.

**LLL-reduced basis of $S$.** Compute any basis of $S=\ker\varepsilon$ (dim 936
in U₂) and reduce it:
- over $\mathbb{Z}$ (the rational model of `gadget_group.py`): genuine LLL on the
  lattice, yielding short integer syzygy vectors;
- over GF(2): a minimum-weight / information-set basis (greedy weight reduction),
  yielding sparse basis syzygies.

These reduced basis vectors are the **move atoms**: adding a basis syzygy is a
structured, low-weight local move. This is lattice-basis reduction, *not* Hodge
theory — the review's naming is correct. **[Open]** whether an LLL-reduced basis
accelerates the beam in practice; that is the empirical question Step 3 tests.

### 3.3 Tool C — operadic DP over composition trees (widened operad)

**Retraction.** There is no Hopf/bialgebra of gadgets: a coproduct must be
total, but "Kronecker factoring" is defined only on tensor powers; μ/Δ index
structures do not satisfy bialgebra compatibility; "graded-connected ⇒ Hopf" is
circular once compatibility fails. **Discarded.**

**What replaces it.** Composition already lives in an **operad/PROP** (verified
in `hub_composition.py`): substitution of hubs into parents (nesting,
multiplicative cost) and parallel union (direct sum, additive cost). The natural
search use is **dynamic programming over composition trees with cached optima**:
for composite $N=nm$, seed $\mathrm{rank}(N)\le\mathrm{rank}(n)\cdot\mathrm{rank}(m)$
from cached small-$n$ optima. This is exactly how tensor-power algorithms are
assembled and is the operational content of $\omega\le\log_{2}7$ **[Comp]**.

**Refinement (scope of the operad).** "Contributes nothing for prime $n$" is
true only for the *substitution* (Kronecker) operad formalized here. The
tensor-decomposition operad is larger — it also contains tensor **restrictions**
and **degenerations** (border rank; the Coppersmith–Winograd apparatus), and
those are precisely the moves that bite prime and arbitrary sizes **[Lit]**.
Keeping the operad should therefore mean keeping the *full* operad
(restriction + degeneration + substitution). Casting restriction/degeneration in
the project's gadget language is itself an **[Open]** target; until then Tool C
is a composite-$N$ seed/bound tool only.

**Shitov, stated correctly.** Subadditivity failure (Strassen's direct-sum
conjecture, false by Shitov 2019 **[Lit]**) = "$\mu$ is not isometric": gadgets
telescope across disjoint summands via cross-summand mixing. It is *not* a
statement about coproduct indecomposables (there is no coproduct).

### 3.4 Meta — geometry is the differentiating asset

Tools A–C largely recast standard tensor-decomposition practice (syzygy/coset
language, lattice-reduced null-space bases, DP over tensor powers) in this
project's vocabulary. They are worth doing because they give the existing search
principled structure, but they do not by themselves open new capability. The
genuinely distinctive asset of the program remains the **geometry** — the cube
and layer complexes, orientations, tight-cover structure, distributivity balls.

The one place the geometry is *imported into* (not dissolved out of) the
algebra is **Tool A's cancellation weight** $\omega(g,g')=|m\cap m'|$: it is
literally a shared-face count. Tool A is therefore the facet most aligned with
the program's comparative advantage and the natural priority.

---

## 4. Computational steps

Ground truth already reproduced in `verify_review.py` (1.2 s); the table in §3.1
is the acceptance reference for Steps 1–3.

### Step 0 — ground truth (DONE) `verify_review.py`
Reproduces: injectivity (wt-2 = 0), wt-3 = 3 000, wt-4 = 31 500, span = 936,
rank = 64, $\ker\varepsilon^{*}=0$. Any later step must agree with these.

### Step 1 — build the cancellation-weighted syzygy move graph `syzygy_graph.py`
1. `from uniform_search import build_universe`; for $n=2$ obtain `gadgets, masks, goal, naive`.
2. Enumerate short syzygies by meet-in-the-middle on
   `pairs_by_xor[mask_a^mask_b]` (as in `verify_review.py`): collect all
   wt-3 and wt-4 syzygy *sets*.
3. Edge weights $\omega(g,g')=\tfrac12(|m_g|+|m_{g'}|-|m_g\oplus m_{g'}|)$;
   keep edges with $\omega\ge1$. For each gadget store its weighted neighbour list.
4. **Validate (geometry):** check $\omega$ correlates with literal shared-face
   counts (it is identical by definition — this is the sanity check that the
   algebra matches the geometry).
5. **Validate (structure):** confirm the graph is connected on the
   goal-covering gadgets; record the degree distribution and the position of
   the 8 naive and 7 Strassen gadgets in it.

### Step 2 — sufficiency certificate `sufficiency.py`
1. Routine `rank_span(masks, dimT)` = GF(2) Gaussian elimination
   (`rows_gf2_rank` from `verify_review.py`).
2. Gate every capped-universe search: assert `rank_span == dimT` before beaming.
3. For U₃: compute the *full* certificate (not just the A-flatten rank 9) and
   record the reachable/unreachable split of $\Phi$.

### Step 3 — LLL-reduced syzygy basis `syzygy_basis.py`
1. Compute a basis of $\ker\varepsilon$ from the reduced coordinate matrix
   (the `kbasis` construction in `gadget_group.py` generalises).
2. **GF(2):** greedily reduce to a minimum-weight basis (information-set style).
   **$\mathbb{Z}$:** run LLL on the rational null-space (use `gadget_group.py`'s
   `rref_q` to get the kernel over $\mathbb{Q}$, then LLL).
3. Record the weight distribution of the reduced basis; the shortest vectors are
   the move atoms.
4. **Validate:** does a beam that toggles reduced-basis syzygies (plus wt-3/4
   syzygies from Step 1) reach weight 7 from naive faster than the bit-adjacency
   beam in `uniform_search.py`? Report best-of-$N$-restarts size and time. A
   negative result is still worth recording (it calibrates Tool A/B's value).

### Step 4 — operadic DP `operad_dp.py`
1. Reuse `compose(outer, inner, base)` from `hub_composition.py` (Kronecker).
2. Memoise best-known rank for small $n$ (start with
   $\{2\mapsto7,3\mapsto23,4\mapsto49,\dots\}$).
3. For composite $N=nm$, enumerate factorings, compose cached optima, keep the
   cheapest. This is a *bound/seed* generator feeding Tools A/B, not a flat search.
4. **Scope note in output:** print, for each $N$, whether the best came from a
   Kronecker factoring (composite only) or required flat search (prime).

### Step 5 — integrated beam `guided_beam.py`
Wire Tools A + B into the `beam_search` of `uniform_search.py`:
- candidate generation = syzygy-neighbour set (Step 1) ∪ reduced-basis toggles (Step 3);
- replace the kick/expand sampler with coset-walk moves (toggle a short syzygy);
- keep the (residual-weight, size) beam ordering — there is no better scalar
  available, by the diagnosis.
Acceptance: matches the exact-enumeration result of `uniform_search.py` part1
(weight-6 = 0, weight-7 = 4, all 4 in the cube-orbit) and, ideally, reaches
weight 7 from naive *without* being shown Strassen.

---

## 5. Scope, caveats, and explicit non-claims

- Tool A is a **move generator**, not a destination heuristic. No short syzygy
  points at Strassen; reaching weight 7 requires *combining* syzygies.
- Tool B's LLL basis may or may not beat blind pursuit — that is the
  **[Open]** empirical question of Step 3.
- Tool C helps **composite** $N$ via Kronecker; for prime $n$ (the actual hard
  case, U₃) only the not-yet-formalised restriction/degeneration operad could
  help.
- The escalation rule "fire a recursive move when the harmonic residual is
  nonzero" is **vacuous in U₂** ($\ker\varepsilon^{*}=0$) and is not used.
- These tools recast known tensor-decomposition practice in the project's
  vocabulary. New capability, if any, must come from the **geometry** — Tool A's
  cancellation weights are the bridge.

---

## 6. File plan

| file | content | status |
|---|---|---|
| `verify_review.py` | ground-truth reproduction of §3.1 table + $\ker\varepsilon^{*}$ | **done** |
| `syzygy_graph.py` | Step 1: cancellation-weighted short-syzygy move graph | todo |
| `sufficiency.py` | Step 2: rank-span sufficiency certificate | todo |
| `syzygy_basis.py` | Step 3: GF(2)/$\mathbb{Z}$ reduced kernel basis | todo |
| `operad_dp.py` | Step 4: Kronecker DP with cached optima | todo |
| `guided_beam.py` | Step 5: coset-walk beam integrating A+B | todo |
| `theory.md` §7/§9 | record Tools A–C, the retractions, and the §3.1 table | todo |

Recommended order: **Step 1 first** (cheapest, highest information return,
geometry-aligned). It alone answers whether the short-syzygy skeleton recovers
Strassen's face-cancellation structure without being told it.
