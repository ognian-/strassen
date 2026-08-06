# Plan 1 — Refined Search Guidance (post-review)

Working plan, consolidated after the proposal → review → evaluation cycle.
Status of the three original facets:

| facet | original | verdict | what survives |
|---|---|---|---|
| (a) short-syzygy graph | syzygy-graded interactions | **adopt** (move generator) | cancellation-weighted syzygy move graph |
| (b) Hodge on relative complex | Laplacian-graded residual | **retract** | sufficiency instrument + short-syzygy move-atom basis |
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
> - **Tool B (move atoms):** a short-syzygy move-atom basis of $S$ — sparse,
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

### 3.2 Tool B — sufficiency instrument + short-syzygy move-atom basis

**Sufficiency as an instrument.** For universe $U$ and goal $\Phi\in T$:
$r=\mathrm{rank}(\varepsilon(U))$ over GF(2). As a binary gate this is
nil-value — it always passes for the full $U_n$ because the singleton gadgets
are the standard basis of $GF(2)^{\dim T}$, so $\ker\varepsilon^{*}=0$
($64\!-\!64=0$ in U₂, $729\!-\!729=0$ in U₃) **[Comp]**. Its real use is as an
**instrument**: a restriction scan of $r$ as $U$ is cut by class, which surfaces
structure (e.g. non-singletons span only the even-parity subspace, dim
$\dim T\!-\!1$; the goal is singleton-free reachable iff $n$ is even). See
Step 2 for the curve. (Distinct from the flatten rank: sufficiency is universe
adequacy, flatten is a tensor-rank lower bound.)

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

**Short-syzygy move-atom basis of $S$.** The move atoms are a sparse basis of
$S=\ker\varepsilon$. Conceptually this is lattice-basis reduction (the review's
correction from Hodge), but at dim 936 with ~1000-bit coordinates a full
$\mathbb{Z}$-LLL is infeasible ($O(d^5\log^3 B)$, hours / numerical blowup).
Step 1 supplies the practical realization: the 34 500 short syzygies (wt $\le4$)
span all of $S$, so a **GF(2) greedy minimum-weight independent selection** from
them yields a sparse move-atom basis directly — cheap, and sparse by
construction. (A $\mathbb{Z}$-side basis, if ever wanted, is scoped to a small
slice like $\mathrm{span}\{d^{*}\text{+orbit}\}$, not the full null-space; the
search is GF(2).) **[Open]** whether this basis accelerates the beam in
practice; that is the empirical question Step 3 tests.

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

### Step 2 — sufficiency as an instrument `sufficiency.py`  (DONE, reframed)
Routine `gadget_span_rank` / `sufficiency_certificate` / `gadget_span_basis` /
`reduce_vec` live in the shared `gadget_universe.py` GF(2)-LA module (folded in
per review: the rank routine was triplicated as `coord_rows + gf2_rank`).

**Reframing (per review): as a binary GATE the certificate is nil-value** — it
always passes for the full $U_n$ because the singleton gadgets are the standard
basis of $GF(2)^{\dim T}$. Its real use is as an **INSTRUMENT** measuring how
much of $T$ each restricted subclass reaches. The deliverable is a *restriction
scan*, a curve with content.

Binary check **[Comp]** (stated once, then set aside): U₂ rank 64/64, U₃
729/729; $\ker\varepsilon^{*}=0$ in both (review b3, generalised); A-flatten
rank recomputed inline = 4 (U₂), 9 (U₃) — *not* the sufficiency rank.

Restriction scan **[Comp]** (rank(im ε) as U₂ is cut by class):

| restriction | count | rank | % of $T$ |
|---|---|---|---|
| full U₂ | 1000 | 64 | 100% |
| singletons (1,1,1) | 64 | 64 | 100% |
| non-singleton | 936 | 63 | 98% |
| wires (one side=2) | 288 | 63 | 98% |
| two-sided (two=2) | 432 | 54 | 84% |
| full (2,2,2) | 216 | 27 | 42% |
| goal-covering | 448 | 64 | 100% |
| Strassen orbit (28) | 28 | 25 | 39% |

$\mathrm{rank}(\text{singletons}+\text{class})=64$ for every class, so
non-singletons are **span-redundant**: their value is cost/syzygy, not
representational coverage.

**Structural finding the scan surfaces [Comp].** Every non-singleton gadget has
even weight (2/4/8), so non-singletons span exactly the **even-parity subspace**
of $GF(2)^{\dim T}$ (dim $\dim T-1$): U₂ dim 63, U₃ dim 728. The goal is
singleton-free reachable **iff $n$ is even** (goal weight $=n^3$): U₂ (wt 8,
even) yes; **U₃ (wt 27, odd) no**, residual weight 1. Hence for odd $n$ any
GF(2) algorithm must include an odd number of odd-weight (singleton) gadgets to
match the goal's parity — a concrete constraint. The binary gate bites only on
restricted subspaces (demo: drop all gadgets covering one goal cell → U₂ rank
$64\to63$, goal residual nonzero → fires).

### Step 3 — short-syzygy move-atom basis `syzygy_basis.py`  (DONE, corrected)

*Design rectified per review:* the original "$\mathbb{Z}$: run LLL on the
rational null-space" is **infeasible** — $\ker\varepsilon$ is 936-dimensional
with ~1000-bit coordinates; pure-Python LLL (Fraction-based Gram–Schmidt) is
$O(d^5\log^3 B)$ and would run for hours or blow up numerically. Step 1 already
proved the replacement: short syzygies (wt $\le4$) span the full 936-dim
kernel, and the 34 500 of them are persisted in `u2_syzygies_w4.json`.

1. **GF(2) move-atom basis (primary):** greedy minimum-weight independent
   selection from the persisted short syzygies — sort by weight, add a syzygy
   to the basis iff it is independent of those chosen, until rank 936. **[Comp]**
   `syzygy_basis.py`: rank = 936, and the basis is **entirely weight-3** (the
   3 000 wt-3 syzygies already over-span $S$; no wt-4 vector is needed) — the
   sparsest possible move-atom basis.
2. **$\mathbb{Z}/\mathbb{Q}$ branch: DROPPED** for the full kernel (infeasible
   as above). If a rational-side basis is ever wanted, scope LLL to a *small
   faithful slice* — e.g. $\mathrm{span}\{d^{*},\ \text{cube-orbit of }d^{*}\}$
   (a few dozen vectors) via `gadget_group.py`'s `rref_q` — not the 936-dim
   null-space.
3. **d\* ground-truth anchor (correction #3).** $d^{*}=\Sigma\mathrm{Strassen}\,\ominus\,\Sigma\mathrm{naive}$
   (weight 15) reduces to 0 on the basis and needs **25** of the 936 basis
   vectors to represent; reconstruction matches. This ties Step 3 to the one
   known deep syzygy and is the nontrivial acceptance test the original plan
   lacked. **[Comp]** `syzygy_basis.py`.
4. **"Does the basis accelerate the beam?" — NO LONGER [Open]; it is a
   [Comp] theorem with a predetermined negative answer (correction #1).**
   Naive is a **strict local minimum** of the short-syzygy-toggle
   neighbourhood: naive = 8 singletons, the 7 Strassen gadgets are all
   non-singleton, they share 0 gadgets (so $d^{*}$ has weight 15), and no
   wt-3/4 syzygy contains $\ge2$ naive members (injectivity + singleton
   independence). Hence every short-syzygy toggle from naive strictly
   *increases* weight; the only route to weight 7 climbs toward wt $\approx15$
   before descending — the barrier local/beam search cannot cross. A
   deterministic full-width beam (W = 128, all 34 500 toggles, 12 depths)
   confirms it: stuck at weight 8, closest Hamming distance to Strassen = 7
   (shares $\le4$ gadgets). **[Comp]** `syzygy_basis.py`. Item 4 is therefore a
   *calibration only*; it does **not** gate Step 5.

**Reframed role of the basis (correction #2).** For *toggling*, any spanning
set of short syzygies works; independence is a property a beam never exploits.
The basis's marginal value over the raw syzygy list is nil as a beam
accelerant. Its justified use is as **structure fed to decoding-style search**
(Step 5 revised): a sparse coordinate system in which information-set /
split-syndrome decoders operate. Without that reframing Step 3 is 936 rows of
bookkeeping.

### Step 4 — operadic DP `operad_dp.py`
1. Reuse `compose(outer, inner, base)` from `hub_composition.py` (Kronecker).
2. Memoise best-known rank for small $n$ (start with
   $\{2\mapsto7,3\mapsto23,4\mapsto49,\dots\}$).
3. For composite $N=nm$, enumerate factorings, compose cached optima, keep the
   cheapest. This is a *bound/seed* generator feeding Tools A/B, not a flat search.
4. **Scope note in output:** print, for each $N$, whether the best came from a
   Kronecker factoring (composite only) or required flat search (prime).

**DONE [Comp]** `operad_dp.py` (review fix #5: folds in [Lit] optima). Two
ranks: `bound(N)` = best known upper bound (naive / [Lit] Laderman-23 /
Kronecker of bounds); `built_rank(N)` = cheapest BUILDABLE+verified algorithm
(STRASSEN+naive; a lit-only factor n=3 falls back to naive 27). Every built
algorithm is *asserted to expand to the goal tensor* (`tensor_of == goal`). The
[Lit] seed cascades: $\mathrm{bound}(3){=}23\Rightarrow 6\to161$ (built 189),
$9\to529$, $12\to1127$ (built 1323), $24\to7889$ — Tool C now seeds at least as
well as the literature for every composite $N$ (was strictly worse for
6/12/24/...). Built+verified $N\le16$: $2\to7,4\to49,8\to343,16\to2401$; primes
naive-only. $\log_N(\mathrm{bound})$ stays $\le\log_2 7{=}2.8074$ (recurs at powers
of 2; Laderman lifts multiples of 3 toward it: $6\to2.836,12\to2.828,24\to2.823$).
Confirms the scope: Tool C is a composite-$N$ bound/seed only; prime $n$ needs
the larger restriction/degeneration operad **[Open]** or Step-5 ISD.

### Step 5 — corrected search: syndrome decoding, not a contradictory beam

**The old Step 5 was internally inconsistent (correction #5) and is withdrawn.**
It specified "toggle syzygies" (a coset walk, on which the residual is
identically 0) *and* "keep the (residual-weight, size) beam ordering" (which
requires the residual to vary). Those are two different searches — coset walk
vs residual pursuit — and `uniform_search.py` already showed residual pursuit
fails (§9.2). Step 3.4 above now shows the coset-walk beam fails too (naive is a
strict local min). Neither reading of the old Step 5 reaches weight 7.

**Replacement (corrections #4, #6, #7): rank search = bounded-weight syndrome
decoding.** §4 of theory.md states rank = coset-leader problem; make it literal.
With parity-check $H$ (64×$|U|$, columns $\varepsilon(g)$) and syndrome
$s=\Phi$, rank $=\min\{\mathrm{wt}(e):He=s\}$ — decoding the
$[|U|,|U|{-}64]$ code $S=\ker\varepsilon$. The canonical engines are
information-set / split-syndrome decoders (Lee–Brickell, Stern, Dumer): they
flip many coordinates at once and thereby *jump* the weight-15 barrier ($d^{*}$)
that defeats every local move. **[Comp]** `isd_decode.py` implements GENUINE
syndrome-agnostic ISD — Dumer split-syndrome (random info set → GF(2) RREF →
birthday collision on an l-bit window → weight check; `goal` enters only as an
opaque 64-bit syndrome, no coverage-profile enumeration). It recovers a
weight-7 coset leader (~12 s), crossing the weight-15 barrier local search
cannot. The older goal-sparse MITM — identical to `uniform_search.py`, exploiting
goal wt=8 — is retained only as a U₂-only acceptance baseline (review fix #1).
Honest U₃ frontier: raw ISD's work factor there is astronomical (Prange
$P\sim10^{-49}$), so U₃ needs ISD over a structure-restricted column set + the
lift gate, not plain decoding.

Three refinements to fold into the decoder:

- **Symmetry fixing (#7).** The 4 leaders each carry a distinct (2,2,2) gadget
  in one isotropy orbit; fixing a canonical M1 WLOG selects a unique
  representative and reduces the target to a weight-6 coset leader for
  $s' = s\oplus\varepsilon(\mathrm{M1})$. Free, standard in the decoding
  literature, compounds with further isotropy fixing.
- **Geometry as a destination signal, not just moves (#6).** Bare Hamming weight
  is the one signal §9.3 proved non-predictive (Strassen is only top-tail
  cancellation-rich, $P=5.9\%$). If geometry is the program's bet (§3.4), score
  decoded candidates by internal cancellation weight $\sum\omega(g,g')$,
  fidelity of the induced face-sharing graph to a $W_7$-type signature
  (hub + rim cycle), and tight-cover profile — i.e. a *ranking* over the
  decoded leaders, not a move generator. **[Comp]** `geometry_score.py` now
  DELIVERS this (review fix #6): scores candidates by $\sum\omega(g,g')$ and
  $W_7$-fidelity; the 4 leaders are isotropy-invariant (all $W{=}12$), top-tail
  vs random wt-7 sets (mean 5.42), and $W_7$-sharp (0/5000 random wt-7 sets are
  $W_7$); caveat — raw $W$ is size-confounded across weights (wt-8 near-misses
  $W{\approx}16$), so it ranks within a class only.
- **Wire in Step 2's parity finding (#8).** For odd $n$ any GF(2) algorithm
  needs an odd number of singleton gadgets (goal weight $n^3$ odd); this halves
  the seeding space of any U₃ decoder.

**Acceptance (redefined, correction #9).** U₂ is *calibration-only*:
`uniform_search.py` part1 already returns the exact answer (wt-6 = 0, wt-7 = 4,
all orbit) in seconds, so rediscovering 7 in U₂ proves nothing about guidance
unless measured blindfolded (hide Strassen; metric = time-to-first-7 and
scaling) — and even then it calibrates, it does not discover. The decoder's job
in U₂ is to *validate the method* (it crosses the barrier local search cannot);
the scientifically valuable target is U₃ (see §5).

---

## 5. Scope, caveats, and explicit non-claims

- Tool A is a **move generator**, not a destination heuristic. No short syzygy
  points at Strassen; reaching weight 7 requires *combining* syzygies. Step 3.4
  now makes the stronger statement that naive is a **strict local minimum** of
  the short-syzygy neighbourhood, so no local/beam search with these moves
  reaches weight 7 at all — the [Open] of the old Step 3 is a **[Comp] theorem
  with a predetermined negative answer** (correction #1).
- **Step 5's old beam ordering was contradictory (correction #5) and is
  withdrawn.** "Toggle syzygies" keeps the residual $\equiv0$; "residual-weight
  ordering" needs it to vary. The replacement is **syndrome decoding**
  (Step 5 revised), which crosses the weight-15 barrier by construction.
- **U₂ is calibration-only (correction #9).** `uniform_search.py` part1 returns
  the exact answer (wt-6 = 0, wt-7 = 4, all orbit) in seconds. A guided method
  that rediscovers 7 in U₂ proves nothing about guidance unless measured
  blindfolded, and even then it calibrates rather than discovers. Success in U₂
  is redefined to *method validation* (does the decoder cross the barrier),
  not to rediscovery.
- **The valuable case is U₃, and the corrected plan finally reaches toward it
  (correction #10).** Kernel dim 90 396; beam search is hopeless there. ISD with
  on-the-fly syzygy sampling is the only plausible heuristic (success = beat 23
  or reproduce 23 with structure). Tool C (operadic DP) covers only composite $N$;
  the not-yet-formalised restriction/degeneration operad is what could bite prime
  $n$.
- **GF(2) results need a lift check before they mean anything over $\mathbb{Q}$
  (correction #11).** All search is mod 2; a GF(2) solution gives only the
  *support*, and the naive uniform-sign lift is **inconsistent** (Strassen's M5
  is $-1$ at C11, $+1$ at C12 — irreducible to one scalar). **[Comp]**
  `lift_check.py`: the mandatory classical-validity gate is a separate signed
  solve over $\mathbb{Q}$ (per-form signs); Strassen passes it, a generic U₃ GF(2)
  hit at weight 22 certifies nothing classically without it.
- **Step 2's parity finding is NAMED as the plug-in point for the U₃ decoder
  (correction #8, wording fixed).** Odd $n$ $\Rightarrow$ odd number of singleton
  gadgets required (U₃ goal weight 27); this halves the seeding space of any
  future U₃ search. (The U₃ decoder does not yet exist — see §6 — so the old
  wording "wired into the U₃ decoder" was inaccurate; it is a ready constraint,
  not a live integration.)
- The escalation rule "fire a recursive move when the harmonic residual is
  nonzero" is **vacuous in U₂** ($\ker\varepsilon^{*}=0$) and is not used.
- These tools recast known tensor-decomposition practice in the project's
  vocabulary. New capability, if any, must come from the **geometry** — and
  geometry must enter as a *destination* signal (internal cancellation weight,
  $W_7$-fidelity, tight-cover profile), not merely as $\omega$-weighted moves
  (correction #6).

---

## 6. File plan

| file | content | status |
|---|---|---|
| `verify_review.py` | ground-truth reproduction of §3.1 table + $\ker\varepsilon^{*}$ | **done** |
| `syzygy_graph.py` | Step 1: cancellation-weighted short-syzygy move graph; wheel W₇ | **done** |
| `sufficiency.py` | Step 2: rank-span sufficiency certificate (U₂ 64, U₃ 729) | **done** |
| `gadget_universe.py` | shared universe construction + GF(2) LA + syzygy enumeration/persistence | **done** |
| `verify_closure.py` | minimal-closure search settling the {M3,M5} weight-5 fact | **done** |
| `u2_syzygies_w4.json` | persisted 34 500 short-syzygy toggle vectors | **done** |
| `syzygy_basis.py` | Step 3 (corrected): GF(2) move-atom basis (all wt-3) + d\* anchor + strict-local-min theorem | **done** |
| `isd_decode.py` | Step 5: genuine Dumer split-syndrome ISD (syndrome-agnostic) + goal-sparse MITM baseline + de Groote symmetry fixing | **done** |
| `lift_check.py` | GF(2)$\to\mathbb{Q}$ classical-validity gate: general ±1-form signed solver (necessity + solver; U₃ SAT/ILP open) | **done** |
| `geometry_score.py` | Correction #6: geometry as a destination signal (Σω, $W_7$-fidelity; isotropy-invariance + dynamic range) | **done** |
| `operad_dp.py` | Step 4: Kronecker DP with cached optima + [Lit] Laderman-23 seed (composite $N$; bound vs built) | **done** |
| `guided_beam.py` | **withdrawn** — old Step 5 was internally inconsistent; superseded by `isd_decode.py` | n/a |
| `theory.md` §4/§9/§10 | ISD reframing; strict-local-min entry; operad DP; new files in §10 table | **done** |

**Status: Steps 0–5 + the GF(2)$\to\mathbb{Q}$ lift gate are all implemented and
machine-verified (run end-to-end; every `[Comp]` claim reproduces).** The plan as
written is *complete*. The remaining open front is **U₃** (ISD with on-the-fly
syzygy sampling + the lift gate; kernel dim 90 396) and **the
restriction/degeneration operad** for prime sizes (casting those moves in gadget
language is `[Open]`); Tool C as built covers composite $N$ only.
