# Reduction Structure of the Gadget Search Space: Seeds, Ports, Buckets

> **Status conventions follow `audit-1.md` / `audit-1-errata.md`.** This document
> is a *chart-level synthesis* of a working session; it changes nothing in
> `claims_registry.json`. Everything is computed at $n{=}2$, over $\mathrm{GF}(2)$,
> in the capped universe $U_2$ (all 1000 support-$\le 2$ gadgets), unless noted.
> All numeric facts below were produced by short throwaway scripts: they are
> reproducible but **not yet persisted** as repo modules; treat them as
> **[Comp-Eph]** until re-run inside a committed file with regression checks —
> before any of it feeds a plan, run the acceptance protocol of `audit-1.md`.
> Tags: **[Comp-Eph]** = computed this session, unpersisted; **[T]** = proved in
> text here (elementary); pointers into `theory.md` use §-numbers there.
> §9 (added 2026-08-08) syncs plan-5 outcomes; those entries cite persisted,
> review-passed, frozen-evidence artifacts — audit-grade provenance, unlike
> [Comp-Eph].

Relationship to prior docs: `theory.md` builds the model; this document derives
the *reduction structure* of the coset-leader search inside it and records which
heavy machinery does and does not buy anything. It is the basis for future
$n{=}3$ plans.

---

## 1. One-paragraph summary

In $U_2$ the rank problem decomposes into typed layers with provable sizes:
a gadget set of weight 7 can compute $\langle2,2,2\rangle$ only if it contains
at least one **seed** — one of exactly **64** double-cover gadgets (§5) — and
within the tight class the remaining six **glue** gadgets are then *uniquely
determined* per seed (**exactly 1** completion, verified; §6). All
nondeterminism concentrates in the seed layer (64 states, and 1 up to
isotropy): the coset-leader search behaves like a deterministic automaton once
the seed is fixed. Symmetry cuts both ways (§2): the point-transitivity that
makes the design elegant simultaneously supplies a puncture gauge and defeats
frontier-based decision-diagram compression. Heavy topological/group-theoretic
machinery mostly does not apply to an abelian, contractible, NP-hard core; the
productive openings are algebraic (Gröbner/k[ε], sign lifts) and code-theoretic
(puncture/shortening, trellis theory, trellis-width estimates) (§7).
Since this document was written, plan-5 settled the companion *value* question
cap-free at GF(2) (rank 7 intrinsic; exactly 36 rank-7 presentations, one
orbit — §9.1); the seed/bucket automaton below remains the chart-level
structure census, sitting under that field-complete statement, not in place
of it.

---

## 2. Design degeneracies and the puncture gauge

Coordinate-coverage counts in the capped designs (forms containing a fixed
entry, cubed):

| design | forms/side through a point | coverage of each coordinate | sum of all gadget masks |
|---|---|---|---|
| $U_2$ capped (support ≤2) | $1{+}3=4$ | $4^3=64$ (even) | $\varepsilon(\mathbb 1_U)=0$ |
| $U_2$ full (15 forms/side) | $2^3=8$ | $8^3=512$ (even) | $0$ |
| $U_3$ capped (45 forms/side) | $1{+}8=9$ | $9^3=729$ (odd) | $J$ (all-ones) |

**[Comp-Eph]** In $U_2$: $\varepsilon(\sum_{1000} g)=0$;
$\varepsilon(\sum \mathrm{pairs}^3\ (216\ \mathrm{gadgets})) = J$;
$\varepsilon(\sum \mathrm{singletons}^3\ (64)) = J$; $\mathrm{wt}(J\oplus\Phi)=56$.

Consequences **[T]**:

- **"Start with everything and reduce" is information-free.** The over-complete
  configuration computes the zero tensor (a giant null algorithm), and the
  all-quads start computes $J$; "delete until expansion = goal" is exactly the
  coset-leader problem with syndrome $\Phi$ resp. $J\oplus\Phi$. No complexity
  reduction, matching the coding-side conclusion of `theory.md` §4.
- **Puncture symmetry.** In $U_2$ every solution pairs with its complement
  $(x,\,U\setminus x)$, weights $w\leftrightarrow 1000-w$. Forcing one gadget
  bit to 0 halves the search space and provably loses nothing at weight 7
  (only one of $\{7,993\}$ is small). This is exact shortening/puncturing in
  the coding model.
- **$n{=}3$ caveat.** $\Sigma U_3 = J$, so complementation maps between the
  $\Phi$-coset and the $(J\oplus\Phi)$-coset; gauge fixing must be translated.
  In *uncapped* universes coverage is a power of two, so $\Sigma U=0$
  generically.
- **Aggregation guards.** The explicit long syzygies (weights 1000; 280 via
  $\mathrm{quads}\oplus\mathrm{singletons}$) can quotient candidate-equivalence
  without false weight-7 positives: any subcode of the image whose minimum
  gadget-weight preimage exceeds $2\cdot7=14$ is a sound lossy label.
- **Symmetry exploits itself twice (principle).** Point-transitivity gives the
  puncture gauge and the orbit quotient, and simultaneously makes every
  coordinate equally covered — defeating rare-first frontier ordering (§4).

### 2.1 Exploitation guide for the all-ones syzygy $\mathbb 1_U$

**Parity formula [T, Comp-Eph at n=2,3].** In capped designs each entry sits in
$1+(n^2-1)=n^2$ forms per side, so coverage per coordinate is $(n^2)^3=n^6$ and
$$\varepsilon\Bigl(\textstyle\sum U_n^{\mathrm{capped}}\Bigr)=0\ (n\ \mathrm{even}),\qquad J\ (n\ \mathrm{odd}).$$
Uncapped universes have $2^k$-coverage (even) ⇒ $\Sigma U=0$ for every $n$.
Everything below is the even-$n$ reading; odd-$n$ transfer is item 7.

1. **Exact halving, four independent places.** (i) puncture: force one fixed
   gadget bit to 0 — sound at any weight <500, i.e. throughout coset-leader
   work; (ii) orbit census: extend $G16\to G16\times\mathbb Z_2$ by
   complementation; (iii) the coset weight enumerator is **palindromic**,
   $a_w=a_{1000-w}$ (complement bijection inside the coset): 1001 unknowns →
   501 for `coset_macwilliams.py`; (iv) the carry-lifted moment problem
   (`terry_form.md`) gains a free averaging involution → moment-orbit counts
   shrink again (recompute; level-1 counts 1/118/61386 halve approximately).
2. **Dual-side restatement [T].** The chain: even coverage $\Leftrightarrow$
   $\Sigma U=0$ $\Leftrightarrow$ every row of $H$ has even weight (64)
   $\Leftrightarrow$ the row code is an even code $\Leftrightarrow$ all
   MacWilliams inputs $\varepsilon^{*}u$ have even weight $\Leftrightarrow$
   $K_w=K_{1000-w}$ on all inputs $\Rightarrow$ palindromy. So the palindromic
   distribution is *forced by design transitivity*, not a numerical accident.
   Falsification hook: any `delsarte_lp.py` candidate violating palindromy is
   infeasible; conversely, re-run the $r\ge2$ counter-witness with explicit
   palindromy constraints — whether it survives is a cheap testable question
   **[Open, cheap]**. (Plan-5 Phase 5 logged the orbit-compression route to
   complete dual shells as inconclusive under caps — §9.4 — so this hook
   remains the live cheap test.)
3. **Canonicalization.** Key every beam entry, MITM table, and Burnside table
   by $\min(x,\,x+\mathbb 1)$: one stored representative per complement pair —
   a constant-factor memory/time gain stacked on puncture.
4. **Ubiquity of closures [T, Lit: zero-sum].** The Davenport constant of
   $\mathbb F_2^{64}$ is 65: every 65-gadget subset contains a nonempty null
   subalgorithm. Cancellation partners are never scarce — so the one-toggle
   obstruction (`theory.md` §9.4) is purely *directional* (weight-monotone),
   not existential; with $\mathrm{span}(\mathrm{wt}\le4)=S$ (§9.3), coset
   connectivity is saturated and all remaining difficulty is the weight
   gradient. This is the rigorous form of "short toggles always exist; what is
   missing is a reason to take one".
5. **Sound lossy aggregation [T].** Any domain subcode $D$ whose nonzero words
   have min gadget-preimage weight $>2r$ may safely identify candidates up to
   $\pm D$ when hunting weight-$\le r$ leaders (it cannot merge a true ≤r
   element with a non-solution). $\mathbb 1$ is the extremal guard (preimage
   1000); $\mathrm{quads}\oplus\mathrm{singletons}$ (weight 280) is an
   intermediate guard valid for $r<140$; the 42-gadget port pools of §6 admit
   finer application-specific guards.
6. **Anti-use (advisory).** Do **not** add $\mathbb 1$ as a step of a local
   random walk: it creates 2-cycles $w\leftrightarrow 1000-w$, i.e.
   periodicity that degrades mixing (cf. §9.9 machinery). Exploit at the
   representation/quotient level only.
7. **Odd-$n$ transfer [T].** At odd $n$, complementation bijects the
   $\Phi$-coset with the $(J\oplus\Phi)$-coset, giving **cross-coset
   palindromy** $b_w=a_{N-w}$: tail evidence about one coset constrains the
   other. $J=\varepsilon(\text{all singleton gadgets})$ is explicit, so both
   cosets' MacWilliams/LP can be run in tandem (add to the U₃ plan). For
   halving at odd $n$: work in the uncapped universe ($\Sigma U=0$ holds) or
   quotient by cross-coset pair-swaps.

Integration points when persisting (§8 item 3): parity lemma in
`gadget_universe.py`; palindromy assertions in `coset_macwilliams.py` and
`delsarte_lp.py`; $G16\times\mathbb Z_2$ in `orbit_census.py`;
$\min(x,x+\mathbb 1)$ state keys in any beam/MITM code; complementary tandem
coset runs on the U₃ plan.

---

## 3. Incidence geometry and cospectrality

Points = the 64 tensor monomials; blocks = gadget boxes
$\operatorname{supp}\alpha\times\operatorname{supp}\beta\times\operatorname{supp}\gamma$.
Two box facts: (i) box ∩ box is a box (meet-closed semilattice), hence
$\omega\in\{1,2,4\}$ — this *explains* the observed $\omega$ values of
`theory.md` §9.3; (ii) each block is a sub-Segre grid. It is an incidence
structure, **not** a partial linear space (point pairs share several blocks);
dropping the support cap yields the full GF(2) Segre geometry (3375 blocks),
where finite-geometry classification applies.

**Cospectrality is real and measured [Comp-Eph].** 20,000 random weight-7 block
sets; exact characteristic polynomials (Faddeev–LeVerrier, integer-exact):

- 472 distinct spectra;
- 31 spectra shared by ≥2 *provably non-isomorphic* sets (different degree
  sequences), up to 3 non-isomorphic mates per spectrum;
- zero random hits of the wheel spectrum ($\chi_{W_7}=(1,0,-12,-12,21,24,-10,-12)$);
- so spectrum is a sound bucket hash (~40:1 compression, ≤3 impostors) but can
  never be the fingerprint — matching the repo's existing choice to test
  $W_7$-fidelity by isomorphism and to use det/SNF (post-spectral invariants).
- The **sign gauge is the intrinsic cospectrality**: $L^\pm\equiv L\bmod 2$
  (`theory.md` §9.7) says signed realizations form switching-like classes over
  GF(2); `lift_check.py` is precisely resolution inside a mod-2 shadow.

---

## 4. Decision diagrams / trellis: what compresses and what does not

The "partial DFA" for pruning is canonically an ordered BDD over gadget
indicator bits (BDD reduction = DFA minimization), equivalently a **code
trellis** for $\{x: Hx=\Phi,\ \mathrm{wt}(x)\le r\}$, with state-complexity
bounds by Wolf/BCJR-type results. Two proven structural limits **[T]**:

- For an exact linear constraint, distinct residuals have *disjoint* accepting
  suffix languages ⇒ suffix-Myhill–Nerode merging is vacuous; the minimal
  trellis is the only canonical automaton.
- Trellis/BDD width is bounded by the design's transitivity: in $U_2$ every
  coordinate has coverage exactly 64 (§2), so no rare coordinates exist and
  rare-first variable ordering has nothing to bite on.

**Measured [Comp-Eph].** Forward syndrome-DP on the 1000-variable instance
(geometry-guided rare-first order, weight cap 7) reached 6.28M states by level
120 of 1000 ($\approx 2^{0.19}$/level ⇒ middle $\sim 2^{95}$), max frontier
64/64; abort. After seed fixing (§5–6) the residual instance breaks
transitivity (targets: 6 cells × coverage 48, 6 ports × coverage 9) but the
raw syndrome trellis stays fat (8.3M states by level 43 of 288, frontier 44,
no closure before abort). **Conclusion:** exact forward automata/trellises are
not the pruner here, even post-bucketing; the working layers are:

1. gauge (puncture, §2): exact 2×;
2. profile states: the tight-cover profile counts (`theory.md` §9.2) — an
   aggregated automaton that powered the existing 21 s enumeration;
3. orbit quotient under G16 (`orbit_census.py`);
4. spectral bucket hash (§3);
5. middle-split meet-in-the-middle / ISD (`isd_decode.py`).

The optimal exact "automaton" degenerates to a two-level MITM ($\sim 2^{25}$
work) because the trellis middle is intrinsically fat.

---

## 5. The seed theorem and bucket roles

**Goal-incidence histogram over $U_2$ [Comp-Eph]:** 552 gadgets cover 0 goal
cells; 384 cover exactly 1; **64 cover exactly 2; none cover ≥3.**

**Seed necessity [T].** Every goal cell needs odd incidence ⇒ total goal
incidence $\ge 8$; since each gadget contributes ≤2, a weight-7 solution
contains a double-cover gadget (**seed**); with exactly one seed the remaining
six are forced to incidence exactly 1 (the tight profile $(2,1^6)$ of §9.2).

**Bucket roles [Comp-Eph]:**

| bucket | size | role |
|---|---|---|
| zero-cover | 552 | excludable from tight search (⇒ the 448 goal-covering universe) |
| cover-1 (**glue pool**) | 384 | cancellation bookkeeping, one goal cell each |
| cover-2 (**seeds**) | 64 (52 of type $(2,2,2)$, 12 of type $(1,2,2)$) | carry all multiplication-count savings |

**Savings accounting (per-gadget, verified on the repo's own Strassen supports
**[Comp-Eph]**).** Net saving of gadget $g$ := (goal cells covered) − 1.

| gadget | mask wt | goal | junk | net | $W_7$ degree |
|---|---|---|---|---|---|
| M1 (trace slice, $(2,2,2)$) | 8 | 2 | 6 | **+1** | 6 (hub) |
| M2…M7 | 4 | 1 | 3 | 0 | 3 |

The whole $8\to7$ reduction is carried by **one gadget**: M1's two goal cells
are the cube-antipodal diagonal products $A_{11}B_{11}C_{11}$ and
$A_{22}B_{22}C_{22}$ — the seed is a space-diagonal bridge *harvesting a
central-inversion pair of rim cells*. The rim 6-cycle has the exact antipodal
$\mathbb Z_2$ involution with mirror pairs $(M2,M5)$, $(M4,M3)$, $(M7,M6)$ —
glue comes in three mirrored pairs. 24 junk incidences = the 12 canceled pairs
= the conservation-law $W=12$ of `theory.md` §9.6.

This *is* the symmetry-fixed decoding of `theory.md` §9.4 (fix M1
$\to$ decode $s'=s\oplus\varepsilon(M1)$ for a weight-6 completer), now with
the counting justification: the fix-WLOG step rests on (i) seed necessity,
(ii) uniqueness of the per-seed completion (§6), (iii) de Groote isotropy.

---

## 6. Uniqueness of tight glue per seed

Fix seed M1 (mask $\{0,3\}^3$); its 6 off-goal cells are the **ports** (open
cancellations the seed creates). Tightness ⇒ every glue gadget touches ≥1 port
— a port-free gadget's junk can never pair, since $\varepsilon$ is injective
(no two equal masks). **[Comp-Eph]**:

- cover-1 glue pool avoiding the seed's goal cells: **288** gadgets;
- port-touching (tight-admissible): **42** gadgets; each port covered by
  exactly 9 of them; port footprints: the 6 popcount-1 patterns and 6
  popcount-2 patterns are all present;
- MITM over the 42: **exactly one** tight weight-6 completion;
  it has degree sequence $(6,3,3,3,3,3,3)$ with 12 edges, all $\omega=1$
  — i.e., it is the wheel $W_7$.

**Corollaries [T]**:

- *Seed ↦ completion is a function* within the tight weight-6 class: per seed
  the automaton is **deterministic**.
- Distinct leaders have distinct seeds (same seed ⇒ same unique glue), so the
  4 leaders ↔ 4 of the 64 seeds: the seed↔leader bijection
  (tight class).
- The search automaton: control states = seeds (64, or 1 up to G16 isotropy);
  transition = the deterministic port-closure problem over a 9-regular
  6-port incidence (or its small MITM). Cost: trivial per seed.

**Caveats.** Uniqueness is established only for *tight* weight-6 completions of
*this* seed in $U_2$. Non-tight completions (E-detours, junk-canceled pairs)
were not enumerated; the full weight-7 census beyond tight cover remains
**[Open]** as per `theory.md` §9.2 (weight ≤5 profiles not exhausted). The
field-complete GF(2) companion is settled cap-free in §9.1 — different locus,
no transport either way.

---

## 7. Typed stellar calculus; what heavy machinery buys

Stellar moves become *typed* once the bucket roles exist **[T, packaging]**:

| type | geometric content | Δrank | catalog |
|---|---|---|---|
| **S** (seed weld) | weld 2 naive product 3-cells through wire hubs into one distributivity ball | −1 net | 64 sites; forced ≥1 per solution (§5) |
| **G** (glue Pachner flip) | re-pair junk 1-cells across adjacent gadget balls | 0 | the 24 neutral weight-4 toggles of §9.4 |
| **E** (hub expand/collapse) | birth/death of temporary 0-cell ports | +k | d*-barrier excursions (§9.4/§9.6 witness) |

The one-toggle non-descent theorem (§9.4) is thereby *explained*: descending
requires an S-move, and an S-move has minimal closure weight ≥5 — the doc's
measured minimal closure weight for the {M3,M5} pair ($\ge 5$) is the same
datum seen from the toggle side. Types are Kronecker-stable: Strassen$^{⊗2}$
splits as $1\times$ seed⊗seed (4 cover, save 3) $+\ 12\times$ seed⊗glue
(save 1) $+\ 36\times$ glue⊗glue (save 0) $=15=64-49$ **[Comp-Eph]**, i.e. the
typed buckets are the recursion-compatible objects of `operad_dp.py`.

**Machinery assessment (this session's review of `theory.md` §5 directions)
[T/argument-level].**

| proposed | verdict |
|---|---|
| Whitehead group / discrete Morse | already present, correctly limited (contractibility ⇒ vacuous absolute content) |
| persistence barcode | cosmetic repackaging of the support-filtration curve $r\mapsto R_r$ |
| Seifert–van Kampen | vacuous (all complexes simply connected) |
| Tietze / Mikhailova / Novikov–Boone | overshoot: gadget groups are abelian, membership decidable; only *weight* minimization is hard (NP-hardness already captured by coset leader = hashing-out/decoding) |
| mapping class group | wrong group; stabilizer/isotropy (G16) is the right one |
| **Gröbner bases / k[ε] syzygies** | **real headroom**: (i) sign-lift gate `lift_check.py` (U₃ instantiation open), (ii) border rank / degeneration (poles ⇒ modules over $R[\varepsilon]$, Schreyer-type syzygies replace SNF) |
| BDD/trellis decision diagrams | exact but fat (§4); useful as *typed* automata (seed states), not raw syndrome ones |
| minimalization (automata theory) | 3 tiers: T1 linear wire-hull (Kalman/Hankel realization: poly, canonical up to similarity — **not yet in repo**); T2 tree/chain compositions (flattening ranks: poly via SVD); T3 general bilinear core (= coset leader: NP-hard; minimality = orbit representative + dual certificate, cf. `delsarte_lp.py` [Comp-negative at r≥2], `terry_form.md` Lasserre [Open]) |

Housekeeping for `theory.md` §5: add the **Andrews–Curtis caveat** —
contractibility licenses simple-homotopy moves, but collapsibility can require
preliminary expansions (dunce-hat phenomenon); the cited completeness claim is
already compatible since expand/collapse are both in the move set.

---

## 8. Program directions this supports (input to future plans)

1. **$n{=}3$ incidence histogram first** **[new Comp task]**. Compute the U₃
   goal-incidence profile; a rank ≤22 solution forces a *multi-seed* skeleton
   (each gadget can cover at most some small number of goal cells; the forced
   count follows by the §5 argument). This is the precise meaning of "why n=3
   is harder": n=2 reduction is a single seed; Laderman-23 must coordinate
   several seeds' junk budgets. Quantify before any search. Corroborating:
   plan-5's structured U₃ ISD+lift attempt ran and every deterministic p=0
   trial recovered words above weight 23 — never reaching the lift gate
   (EXP-INCONCLUSIVE with per-profile recoveries, §9.4). Histogram-first is
   the untried discriminator.
2. **Typed seed→glue pipeline for U₃**: histogram → forced bucket composition →
   enumerate seeds → per-seed port closure (parity/exact-cover on port
   patterns) → structure-restricted ISD for the residual — concretizes the
   stated `theory.md` §9.2 route ("ISD over a structure-restricted column set
   + lift gate"). Run the $\Phi$ and $J\oplus\Phi$ cosets' MacWilliams/LP in
   tandem (cross-coset palindromy, §2.1 item 7).
3. **Persist this session's scripts** as one module (histogram, seed
   necessity, per-seed MITM uniqueness, wheel acceptance, puncture parity by
   design) with regression checks; then promote [Comp-Eph] rows to [Comp] and
   register the seed-necessity and per-seed-uniqueness statements in
   `claims_registry.json`.
4. **T1 tier**: implement the minimal linear wire-hull (Hankel/Kalman) as a
   canonicalization step inside search-eval; cheap, and it removes redundant
   encodings before scoring.
5. **Sign-gravity**: extend `lift_check.py` by Gröbner/SAT solving over ±1
   forms for U₃-sized instances; theory-side, border-rank syzygies over
   $R[\varepsilon]$ are the correct generalization of the kernel.
6. **Do not spend effort**: pure-SvK/Whitehead refinements, MCG structures,
   undecidability encodings, raw forward BDDs on unbucketed universes,
   spectrum-only fingerprints; graphic/Tait readings of $M(\varepsilon)$ — now
   *certified* THM-NEG (exact $F_7$ minor, §9.4); ambient target-group actions
   on a single tangent kernel (THM-NEG — use the order-36 presentation
   stabilizer $H$, §9.4).

---

## 9. Plan-5 sync: what changed (2026-08-08)

`plan-5.md` completed (P5A-INTEGRATION pass; final taxonomy: 114 rows = 47
OPEN maximal parents, 22 THM, 4 ENG_COMPLETE, 22 EXP_INCONCLUSIVE with full
ledgers, 5 THM-NEG, 17 REGISTERED, 1 DEFERRED). This section syncs what is
relevant here; claim-table rows are 16–22. Unless noted, scope is the fixed
U2/GF(2) support-cap-2 dictionary of `theory.md` §9; scope labels are part of
every claim.

### 9.1 Field-complete GF(2) classification — the chart caveat moved

- **[Comp, proof-descent, cap-free]** `P5A-GF2-RANK7-CLASSIFICATION`
  (+ `P5-RLE6-EXHAUSTIVE-INFEASIBILITY/GF2` THM, `P5-INTRINSIC-RANK-EXACT-VALUE/GF2`
  ENG-assembled): over GF(2) the essential factor space $\mathrm{GF}(2)^4\setminus\{0\}$
  has 15 points, so essentials enumerate with **no support cap**: *no
  essential presentation has rank ≤ 6*; exactly **36** unordered rank-seven
  presentations survive; they form **one orbit** under the faithful typed
  target action. The intrinsic value $\mathrm{R}_{\mathrm{GF}(2)}\langle2,2,2\rangle=7$
  is thus certified cap-free (lower bound + verified Strassen GF(2) witness).
- **[Comp]** `P5A-GF2-FAITHFUL-ACTION`: the faithful typed action has exactly
  **1,296** distinct maps (the original 2,592 premise double-counted the
  square factor symmetry — typed square group is $D_6$ of order 6);
  transitive on the 36; presentation stabilizer order **36**.
- Scope discipline: our 4 tight-cover leaders (cap-2 chart, $G16$, stabilizer
  4) and the 36 presentations (uncapped, 1,296-action, stabilizer 36) are
  different loci — never merge the counts; no GF(2) statement transports to
  $\mathbb Q$ (Track-B $\mathbb Q$ gates all logged inconclusive/deferred).
- Field-scoped structure: *generalized-theta-only* survived (THM at GF(2))
  and the **equivariant colored $K_{3,3}$ reconstruction** passed on all 36
  cases (distinguished element + three colored matchings + unordered
  bipartition, transported over all simultaneous isomorphisms and factor
  permutations) — the seed-skeleton shape persists field-wide. But "no
  canonical Hamiltonian rim" is certified (the representative rim is moved by
  4 of 6 automorphisms): wheel/rim language stays presentation-relative; do
  not promote it to canonical classification language.
- Exhaustion shape, for costing future plans: 4,095 lines / 2,794,155 planes;
  plane Segre-span-rank histogram $\{0\colon 2{,}407{,}230,\ 1\colon 319{,}068,\
  \ 2\colon 63{,}402,\ 3\colon 4{,}167,\ 4\colon 288\}$; quotient dimension 12;
  198 nonempty residues; 33 MB SHA-pinned certificate, independently
  re-verified and reconciled against `finite_normal_form.py`.

### 9.2 The transition calculus is now a registered theorem; the barrier is persisted

- **[Comp, THM `P5-TRANSITION-PRESENTATION/U2-GF2`]**:
  $\mathbb F_2^{34500}/\ker\partial \cong S$ (dim 936); the action groupoid on
  $X=\text{naive}+S$ is a **pair groupoid**, with the faithfulness clause
  certified (closed zero-boundary words reduce to identity ⇒ trivial
  isotropy). Tier 2: relation-cell inclusion $i:K\to A$ of rank 33,564;
  $H_1\cong\mathbb F_2^{936}$, $H_2=0$; strict Picard groupoid $\pi_0\cong S$,
  $\pi_1=0$; classifying 2-type $\pi_1$ dim 936, $\pi_2=0$. The 33,564
  relators are *generating 2-cells*, not a surviving homotopy group.
- **Cost is the coboundary $\delta(\mathrm{wt})$.** Persisted bundle datum: the
  certified 11-move naive→Strassen path has weight profile
  `[8,10,13,13,15,13,11,13,11,11,9,7]` — it literally *attains* the $d^*$
  shell (15) mid-path, total cost −1. The §7 typed calculus is hereby
  anchored at registered status: S-moves carry the net −1; the profile's
  excursions are G/E moves.
- **[Comp]** bounded local generation: every one of the $2^{936}$ syzygies is
  a sum of the 3,000 weight-3 atoms (`RR-P4-BOUNDED-LOCAL-GENERATION/U2-GF2`
  closed; general-field parent OPEN).

### 9.3 The sign gauge resolves integrally on all 34,500 atoms — kernel still open

- **[Comp + EXP ledger]**, Phase-3 integral attempt: *every* atom admits an
  exact signed/oriented integer lift with $\varepsilon_{\mathbb Z}(\text{lift})=0$
  (per-atom exact signing, ≤16 equations/atom, 364,656 row-xors total; mod-2
  projection recovers every pinned boundary). The saturated integer kernel and
  torsion were **not** computed (algebra cap 8,192 columns < 34,500) ⇒
  `RR-P7-SIGNED-INTEGRAL-KERNELS/FIXED-PRESENTATION` = EXP-INCONCLUSIVE, row
  OPEN.
- Consequence: the §3 sign-gauge/switching-class ambiguity is certifiably
  resolvable over $\mathbb Z$ on the *entire move set* at $n=2$ (positive
  full-domain instance); the blocker is linear-algebra budget, not an
  obstruction. Upgrades the §7 Gröbner/integral lane from "headroom" to
  "pending budgeted kernel computation".

### 9.4 Certified negatives that prune the route map

- **Tait = THM-NEG.** $M(\varepsilon)$ (1,000 elements, rank 64, simple) has
  an exact $F_7$ minor ⇒ non-graphic ⇒ no planar-graphic Tait/link-polynomial
  chain at the declared dictionary. (The typed Greene-pair slice checks for
  $(S, M^*(\varepsilon))$ did pass: $W_{0..4}=(1,0,0,3000,31500)$ via three
  independent routes: column-XOR circuits, matroid Möbius, pinned fixture.)
- **Diagram constructor V1 = EXP-INCONCLUSIVE** (audited 128 $\mathbb Q$
  presentations, ≤256-bit scalars, complete ledger); move correspondence V1
  sits under a signed prerequisite deferral. Knot language stays quarantined:
  $W_7$/det-13500 remain chart statistics pending the retirement decision.
- **Ambient-action-on-kernel = THM-NEG**: an exact target-fixing mover
  transports the 23-dim kernel $K_X$ to the fiber $K_{gX}$ isomorphically but
  does not act on $K_X$ (first transported basis fails Jacobian rows
  32/35/44/47). Corrected child **[Comp]**: the order-36 presentation
  stabilizer $H$ genuinely acts on the recomputed GF(2) kernel (rank 61,
  nullity 23 — numerically matching, never imported from, characteristic 0),
  fixed-space histogram persisted, 1-dim common invariant, 235,112 vector
  orbits by Burnside.
- **Syndrome census [Comp-chart/EXP]**: coset coefficients $W_{0..4}=0$ exact,
  with full Burnside/orbit accounting (identity frontier 499,500 audited
  pairs; XOR buckets 452,500, max bucket 9). $W_5,W_6$ capped (required
  triple frontier 166,167,000 > 5,000,000 cap) ⇒ EXP-INCONCLUSIVE; $W_7$
  coefficient remains OPEN (leaders are upper witnesses only in its
  accounting). Orbit compression of complete dual shells capped at 268
  complete orbits / 4,089 of $2^{64}$ characters ⇒ EXP-INCONCLUSIVE.
- **Structured U₃ ISD+lift = EXP-INCONCLUSIVE**: per priority block profile,
  deterministic syndrome-agnostic $p{=}0$ ISD trials recovered words with exact
  XOR to the typed target, but every recovery exceeded weight 23, so no word
  ever reached the lift gate. The §8.1 histogram-first discriminator is still
  the untried step.

### 9.5 Modular-symmetry caveat for §2.1's orbit suggestions

Measured exact char-2 invariant data under the verified $G16$ (ε-equivariance
verified per element, all 16 passed): fixed-section dimensions — gadget
module **82**, syzygy kernel **76**, atom module **2,334**, relator kernel
**2,264**; invariant evaluation rank 6; and a certified **non-exactness
defect 6**: taking fixed sections does *not* commute with the atom boundary
in characteristic 2 (Maschke-free regime — semisimple/irreducible language is
forbidden there). Consequence: $G16$-averaged search sees a 76-dimensional
shadow of the 936-dimensional $S$; orbit-compression claims on syzygy/move
data must always be recomputed as fixed-point data, never inferred from orbit
counts.

### 9.6 Deltas applied to earlier sections

- §1/§5/§6: chart-bounded readings now sit under the field-complete GF(2)
  classification (§9.1); per-seed uniqueness stays a tight-class chart
  statement.
- §7 machinery table: graphic/Tait on $M(\varepsilon)$ moves from advisory to
  certified THM-NEG; integral signing on the full atom set gains a positive
  full-domain instance (kernel open).
- §8: knot-bridge items unchanged in status (parked with ledgers); the
  orbit-compression lane for full dual shells is now logged inconclusive.
- §2.1: no plan-5 fact contradicts puncture/palindromy; when persisting,
  reconcile against `syndrome_census.py`, now the audited chart-enumeration
  entry point.

## 10. Claim table

| # | statement | status |
|---|---|---|
| 1 | $\varepsilon(\mathbb 1_{U_2})=0$; $\varepsilon(\mathrm{pairs}^3)=J$; $\varepsilon(\mathrm{singletons}^3)=J$; puncture halves low-weight search | [Comp-Eph] + [T] |
| 2 | capped $U_2$ coordinate coverage is constantly 64 ⇒ frontier ordering vacuous; forward DP/trellis explodes (~$2^{95}$ middle) | [Comp-Eph] + [T] |
| 3 | incidence histogram 552/384/64, max cover 2; seed necessity for weight-7 | [Comp-Eph] + [T] |
| 4 | net saving accounting: M1 +1, all others 0; antipodal diagonal pair; mirror $\mathbb Z_2$ of $W_7$ | [Comp-Eph] |
| 5 | tight glue per fixed seed: pool 288→42 (port-touching); ports 9-covered | [Comp-Eph] |
| 6 | exactly one tight weight-6 completion per seed; it is $W_7$; seed↔leader bijection (tight class) | [Comp-Eph] + [T, cor] |
| 7 | typed stellar calculus (S/G/E) + Kronecker-stability $15=3+12\cdot1+0$ | [T] + [Comp-Eph] |
| 8 | cospectrality census on weight-7 sets (472/20000, ≤3 mates, wheel not hit) | [Comp-Eph] |
| 9 | coset-leader framing unchanged; ISD/MITM remain the engines; typed automata are destination-structuring, not a shortcut | [T] (consequence of §4 + `theory.md` §4) |
| 10 | full weight-7 coset census beyond tight cover | [Open] (cf. §9.2/§9.8 there) |
| 11 | $\varepsilon(\Sigma U_n^{\mathrm{capped}})=0\,(n$ even$)/\,J\,(n$ odd$)$ via coverage $n^6$; uncapped always 0 | [T] + [Comp-Eph n=2,3] |
| 12 | palindromic coset enumerator $a_w=a_{1000-w}$, forced by even row code | [T] |
| 13 | any 65 gadgets contain a null subalgorithm (Davenport $D(\mathbb F_2^{64})=65$) ⇒ obstruction is directional only | [T, Lit] |
| 14 | sound aggregation guards: $\mathbb 1$ (preimage 1000), quads⊕singles (280; $r<140$) | [T] |
| 15 | complement-as-walk-step creates 2-periodicity; representation-level use only | [T, advisory] |
| 16 | GF(2), cap-free: no essential rank ≤6 presentation (THM); exactly 36 rank-7 presentations = one orbit under the faithful 1,296-action; stabilizer 36; intrinsic value 7 assembled | [Comp, registry `P5A-GF2-RANK7-CLASSIFICATION`, `P5A-GF2-FAITHFUL-ACTION`] |
| 17 | every classified GF(2) rank-7 presentation carries the generalized-theta / colored $K_{3,3}$ skeleton; no canonical Hamiltonian rim | [Comp, registry] |
| 18 | transition presentation THM: pair groupoid on the coset, $H_1$ dim 936, $H_2=0$, cost = $\delta(\mathrm{wt})$; persisted 11-move profile `[8,10,13,13,15,…,7]` attains the $d^*$ shell; weight-3 atoms generate all of $S$ | [Comp, registry THM tag] |
| 19 | every one of the 34,500 atoms admits an exact signed integer lift with $\varepsilon_{\mathbb Z}=0$; saturated kernel capped untried ⇒ EXP-INCONCLUSIVE, row OPEN | [Comp + EXP ledger] |
| 20 | $M(\varepsilon)$ simple rank-64 binary matroid with exact $F_7$ minor ⇒ non-graphic; Tait THM-NEG (declared convention); Greene slice $(1,0,0,3000,31500)$ triple-verified | [Comp-negative + Comp] |
| 21 | chart coset $W_{0..4}=0$ exact with full Burnside; $W_{5,6}$ capped (166.2M-triple frontier); $W_7$ coefficient OPEN; dual-shell orbit compression capped | [Comp-chart / EXP ledgers] |
| 22 | char-2 $G16$ modular data: invariant dims 82/76/2,334/2,264, eval rank 6, boundary-fixing defect 6; orbit-averaged $S$ is a 76-dim shadow | [Comp] |

Cross-file anchors: `syzygy_graph.py`, `syzygy_basis.py`, `isd_decode.py`,
`lift_check.py`, `uniform_search.py`, `orbit_census.py`, `delsarte_lp.py`,
`terry_form.md`, `operad_dp.py`; new module suggested in §8 item 3.
