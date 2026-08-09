# Reduction Structure of the Gadget Search Space: Seeds, Ports, Buckets

> **Status conventions follow `audit-1.md` / `audit-1-errata.md`.** This document
> is a *chart-level synthesis*; it changes nothing in `claims_registry.json`.
> Unless noted, the chart is $n{=}2$ over $\mathrm{GF}(2)$ in the 1,000-column
> support-$\le2$ universe $U_2$. Tags: **[Comp-Eph]** = exactly recomputed but
> not yet persisted in a dedicated artifact; **[T]** = proved in text
> (elementary); **[Comp]** = backed by a committed checker or frozen Plan-5
> evidence. Before an ephemeral result feeds a plan or registry row, run the
> acceptance protocol of `audit-1.md`. Pointers into `theory.md` use its
> section numbers. §9 (revised 2026-08-09) keeps direct experimental outcomes
> distinct from later classification-derived consequences.

Relationship to prior docs: `theory.md` builds the model; this document derives
the *reduction structure* of the coset-leader search inside it and records which
heavy machinery does and does not buy anything. It is the basis for future
$n{=}3$ plans.

---

## 1. Executive summary

The cap-free GF(2) classification and the committed exact intersection of its
36 rank-seven presentations with the cap-2 chart now close the chart's low
tail:
$$a_0=\cdots=a_6=0,\qquad a_7=4.$$
Thus the four registered tight leaders are *all* chart optima; there are no
non-tight or sporadic weight-seven solutions (§6, §9.1). Every optimum has one
of the **64** double-cover gadgets called **seeds**, but seed completion is a
partial function: exactly four seeds complete, each to one six-gadget wheel.
The four completing seeds form one symmetry orbit and are the four body
diagonals of the goal cube.

The move side is governed by the exact code complex
$$0\longrightarrow R_{33564}\longrightarrow A_{34500}
  \xrightarrow{\partial}V_{1000}\xrightarrow{\varepsilon}T_{64}
  \longrightarrow0,$$
where $S=\ker\varepsilon$ is a binary $[1000,936,3]$ code and the atoms are its
complete weight-three and weight-four shells (§7). The unfiltered transition
action groupoid is contractible, but the weight-filtered atom graphs retain
genuine $H_0$ persistence and minimax-barrier information. Complementation
forces palindromic coset coefficients, but it is a quotient symmetry—not a
license to fix an arbitrary gadget bit in ordinary low-weight enumeration
(§2). Exact raw trellises remain wide; useful structure comes from seed/glue
profiles, symmetry orbits, middle splits, the typed PROP, and signed/code
methods (§§4, 7–9).

---

## 2. Design degeneracies and the complement quotient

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
- **Complement symmetry, with a metric guard.** In $U_2$ every solution $x$
  pairs with $x+\mathbb 1_U$, of weight $1000-\mathrm{wt}(x)$. Hence the coset
  enumerator is palindromic. It is **not** sound to force an arbitrary gadget
  bit to zero while enumerating ordinary low-weight representatives: if that
  bit belongs to a weight-seven solution, its bit-zero complement has weight
  993. A sound quotient either retains both orientations or uses
  $\bar w([x])=\min(\mathrm{wt}(x),1000-\mathrm{wt}(x))$ and reconstructs the
  chosen orientation.
- **$n{=}3$ caveat.** $\Sigma U_3 = J$, so complementation maps between the
  $\Phi$-coset and the $(J\oplus\Phi)$-coset; gauge fixing must be translated.
  In an uncapped GF(2) factor space of dimension $n^2$, a coordinate lies in
  $2^{n^2-1}$ nonzero forms per side, so $\Sigma U=0$ for $n\ge2$.
- **Aggregation guards.** The explicit long syzygies (weights 1000; 280 via
  $\mathrm{quads}\oplus\mathrm{singletons}$) can quotient candidate-equivalence
  without false weight-7 collisions: any kernel subcode whose minimum nonzero
  gadget weight exceeds $2\cdot7=14$ is a sound lossy label, provided the
  low-weight representative is retained.
- **Regularity cuts both ways (principle).** The complement involution and the
  verified group actions give exact quotienting opportunities, while constant
  coordinate coverage removes the signal used by rare-first ordering. The
  latter is design regularity, not transitivity of the 1,000 gadget points:
  $G16$ has 82 gadget orbits (§9.6).

### 2.1 Exploitation guide for the all-ones syzygy $\mathbb 1_U$

**Parity formula [T, Comp-Eph at n=2,3].** In capped designs each entry sits in
$1+(n^2-1)=n^2$ forms per side, so coverage per coordinate is $(n^2)^3=n^6$ and
$$\varepsilon\Bigl(\textstyle\sum U_n^{\mathrm{capped}}\Bigr)=0\ (n\ \mathrm{even}),\qquad J\ (n\ \mathrm{odd}).$$
Uncapped universes have coverage $2^{3(n^2-1)}$, hence $\Sigma U=0$ for
$n\ge2$ (the trivial $n=1$ case is the exception).
Everything below is the even-$n$ reading; odd-$n$ transfer is item 7.

1. **Exact quotient uses.** (i) the coset weight enumerator is palindromic,
   $a_w=a_{1000-w}$, reducing its independent coefficients from 1,001 to 501;
   (ii) complement-aware orbit tables may extend $G16$ by a commuting
   $C_2$, provided paired weights or the quotient metric $\bar w$ are retained;
   (iii) beam/MITM tables may store one representative per complement class
   only when they also retain the orientation needed to recover ordinary
   Hamming weight. Neither bit-fixing nor averaging a non-complement-invariant
   objective is justified by the involution alone.
2. **Dual-side restatement [T].** The chain: even coverage $\Leftrightarrow$
   $\Sigma U=0$ $\Leftrightarrow$ every row of $H$ has even weight (64)
   $\Leftrightarrow$ the row code is an even code $\Leftrightarrow$ all
   MacWilliams inputs $\varepsilon^{*}u$ have even weight $\Leftrightarrow$
   $K_w=K_{1000-w}$ on all inputs $\Rightarrow$ palindromy. So the palindromic
   distribution is *forced by even design coverage*, not a numerical accident.
   Falsification hook: any `delsarte_lp.py` candidate violating palindromy is
   infeasible; conversely, re-run the $r\ge2$ counter-witness with explicit
   palindromy constraints — whether it survives is a cheap testable question
   **[Open, cheap]**. (Plan-5 logged the orbit-compression route to complete
   dual shells as inconclusive under caps — §9.5 — so this hook
   remains the live cheap test.)
3. **Guarded canonicalization.** A key such as
   $\min(x,x+\mathbb 1)$ gives one stored representative per complement pair,
   but an exact low-weight algorithm must store the orientation/weight or score
   the class by $\bar w$. This is a constant-factor representation gain, not a
   fixed-coordinate shortening theorem.
4. **Ubiquity of closures [T, Lit: zero-sum].** The Davenport constant of
   $\mathbb F_2^{64}$ is 65: every 65-gadget subset contains a nonempty null
   subalgorithm. Cancellation partners are never scarce — so the one-toggle
   obstruction (`theory.md` §9.4) is purely *directional* (weight-monotone),
   not existential; with $\mathrm{span}(\mathrm{wt}\le4)=S$ (§7.1), coset
   connectivity is saturated and all remaining difficulty is the weight
   gradient. This is the rigorous form of "short toggles always exist; what is
   missing is a reason to take one".
5. **Sound lossy aggregation [T].** If a kernel subcode $D$ has minimum
   nonzero gadget weight $>2r$, no $D$-coset contains two distinct words of
   weight at most $r$: their difference would contradict that bound. Quotient
   deduplication is therefore collision-safe provided the low-weight
   representative is retained. $\langle\mathbb 1\rangle$ is the extremal
   guard (weight 1000); the weight-280
   $\mathrm{quads}\oplus\mathrm{singletons}$ guard is valid for $r<140$.
6. **Random-walk guard (advisory).** A complement move creates an involutive
   two-step return and a large weight oscillation. That fact alone does **not**
   prove that a larger Markov chain has period two—the period is the gcd of all
   return times, and an odd return or lazy step makes it one. Treat complement
   primarily as a representation symmetry unless the full kernel is analyzed.
7. **Odd-$n$ transfer [T].** At odd $n$, complementation bijects the
   $\Phi$-coset with the $(J\oplus\Phi)$-coset, giving **cross-coset
   palindromy** $b_w=a_{N-w}$: tail evidence about one coset constrains the
   other. $J=\varepsilon(\text{all singleton gadgets})$ is explicit, so both
   cosets' MacWilliams/LP can be run in tandem (add to the U₃ plan). For
   complement quotienting at odd $n$: work in the uncapped universe
   ($\Sigma U=0$ holds for $n\ge2$) or
   quotient by cross-coset pair-swaps.

Integration points when persisting (§8): parity lemma in
`gadget_universe.py`; palindromy assertions in `coset_macwilliams.py` and
`delsarte_lp.py`; complement-paired orbit records in `orbit_census.py`;
orientation-aware quotient keys in beam/MITM code; and tandem complementary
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
- The **sign gauge is a separate mod-2 ambiguity**, not a spectral
  classification: $L^\pm\equiv L\bmod2$ (`theory.md` §9.7) says distinct
  signed integral data can share one binary shadow. `lift_check.py` resolves
  lifts inside that shadow; it does not make the lifts cospectral.

Plan-5 invariant-completeness changes the *solution-locus* reading but not the
candidate-bucketing result. **[Comp]** All 36 essential GF(2) rank-seven
presentations form one declared ambient orbit and share the invariant tuple
(rank seven, generalized-theta triple, distinguished colored $K_{3,3}$,
all-one scalar solution, stabilizer order 36). Thus no invariant is needed to
separate actual rank-seven GF(2) solution classes. The 20,000-set census above
mostly concerns arbitrary nonsolution candidates, where spectra remain useful
and their collisions remain real.

---

## 4. Decision diagrams / trellis: what compresses and what does not

The "partial DFA" for pruning is canonically an ordered BDD over gadget
indicator bits (BDD reduction = DFA minimization), equivalently a **code
trellis** for $\{x: Hx=\Phi,\ \mathrm{wt}(x)\le r\}$, with state-complexity
bounds by Wolf/BCJR-type results. A correct state records a residual syndrome
and the used weight. Therefore, at radius seven, every layer has the absolute
bound
$$8\cdot2^{64}=2^{67}$$
states. Any extrapolation above this bound is invalid. Two structural facts
**[T]** remain useful:

- For an exact linear constraint, distinct residuals have *disjoint* accepting
  suffix languages once remaining weight is included; ordinary
  suffix-Myhill–Nerode merging cannot identify them.
- In $U_2$ every tensor coordinate has coverage 64 (§2), so rare-first ordering
  has no first-order coverage signal. This does not itself bound trellis width:
  the relevant invariant is the pathwidth/section complexity of the represented
  column matroid under the chosen ordering.

**Measured [Comp-Eph].** Forward syndrome-DP on the 1000-variable instance
(geometry-guided rare-first order, weight cap 7) reached 6.28M states by level
120 of 1000, with all 64 syndrome coordinates live, and aborted. After fixing
a completing seed (§§5–6), the residual instance loses coverage regularity
(six target cells of coverage 48 and six ports of coverage 9), yet the raw
syndrome trellis still reached 8.3M states by level 43 of 288, frontier 44,
before abort. These runs show that the tested orderings are poor pruners; they
do not prove a $2^{95}$ middle width or a transitivity theorem. The useful
layers are:

1. complement-paired representation with the metric/orientation guard (§2);
2. profile states: the tight-cover profile counts (`theory.md` §9.2), an
   aggregated automaton that powered the existing 21 s enumeration;
3. orbit quotients under verified chart groups (`orbit_census.py`, §6);
4. spectral bucket hash (§3);
5. middle-split meet-in-the-middle / ISD (`isd_decode.py`).

For the tested instance, a two-level MITM (about $2^{25}$ work) is the useful
exact organization. Establishing an intrinsic lower bound on trellis width
would require a matroid-pathwidth certificate, not the observed abort alone.

---

## 5. The seed theorem and bucket roles

**Goal-incidence histogram over $U_2$ [Comp-Eph]:** 552 gadgets cover 0 goal
cells; 384 cover exactly 1; **64 cover exactly 2; none cover ≥3.**

**Seed necessity [T].** Every goal cell needs odd incidence ⇒ total goal
incidence $\ge 8$; since each gadget contributes ≤2, a weight-7 solution
contains a double-cover gadget (**seed**); with exactly one seed the remaining
six are forced to incidence exactly 1 (the tight profile $(2,1^6)$ of
`theory.md` §9.2).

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

For a *completing* seed, fixing a representative reduces the residual problem
to decoding $s'=s\oplus\varepsilon(M1)$ at weight six. Seed necessity alone
does not make all 64 seeds equivalent: they split into ten $G16$-orbits, and
only four complete (§6). The valid fix-WLOG statement uses the verified orbit
of those four completing seeds.

---

## 6. Exact chart optimum: partial seed completion and chart symmetry

Fix a completing seed M1 (mask $\{0,3\}^3$); its six off-goal cells are the
**ports** opened by the seed. The local port computation gives **[Comp-Eph]**:

- 288 cover-one gadgets avoid the seed's two goal cells;
- 42 of them touch a port, and every port lies in exactly 9 of these gadgets;
  all six popcount-one and six popcount-two port footprints occur;
- MITM over this 42-gadget branch finds exactly one weight-six completion,
  whose overlap graph has degree sequence $(6,3,3,3,3,3,3)$ and 12
  $\omega=1$ edges: the wheel $W_7$.

The old local justification for excluding port-free glue was insufficient:
injectivity of $\varepsilon$ excludes equal individual gadget masks, not an
XOR cancellation among three or more distinct gadgets. Global completeness
comes instead from two exact results **[Comp]**. The cap-free classification
excludes every essential presentation of rank at most six, and
`finite_normal_form.py` intersects its complete 36-presentation rank-seven
orbit with the support-$\le2$ predicate. The intersection is exactly the four
registered leaders. Consequently
$$a_0=\cdots=a_6=0,\qquad a_7=4,$$
and there are no port-free, non-tight, or sporadic weight-seven chart
solutions. The earlier capped direct census remains historically
EXP-INCONCLUSIVE; this is a separate classification-plus-restriction proof.

The corrected seed theorem is therefore:

- the 64 seeds split under $G16$ into ten orbits, six of size 8 and four of
  size 4 **[Comp-Eph]**;
- exactly four seeds admit a rank-seven completion; they form one $G16$ orbit;
- each of those four has exactly one completion, so seed-to-completion is a
  **partial function with a four-element domain**;
- completable seeds and leaders are in bijection, and the seeds are the four
  body diagonals of the $2\times2\times2$ goal cube.

There is a sharper chart symmetry **[Comp-Eph]**. Inside the declared faithful
1,296-element target action, the full setwise stabilizer $K$ of the cap-2 chart
has order 48, contains $G16$, and has 36 orbits on all 1,000 gadgets. The four
optima form the homogeneous $K$-set $K/H_{\rm ch}$, where
$H_{\rm ch}\cong\operatorname{Dih}(C_6)$ has order 12 and acts as the full
symmetry group of the six-gadget rim. This is a homogeneous set, not a quotient
group assertion.

The intrinsic and chart pictures agree **[Comp + Comp-Eph]**: in each of the
four chart optima, the distinguished element of the certified colored
$K_{3,3}$ reconstruction is exactly the seed. The other six terms carry the
colored $K_{3,3}$; the wheel rim selects one of a canonical three-element
family of trichromatic Hamiltonian cycles, rather than a canonical single
cycle. Equivalently, its three omitted $K_{3,3}$ edges are the antipodal
mirror pairs of §5, one from each color matching. Factorwise, the distinguished
value and each of three pairs among the other six values form a projective
line **[Comp-Eph]**. The canonical apex-joined $K_{3,3}$ graph is nonplanar
and has orientable genus exactly one: $K_{3,3}$ embeds on a torus with three
hexagonal faces, and placing the apex in one face supplies the upper bound.

Finally, complementation gives the opposite tail
$$a_{993}=4,\qquad a_{994}=\cdots=a_{1000}=0.$$

---

## 7. Exact code complex, transition topology, and typed calculus

### 7.1 The low-shell code complex

Let
$$V=\mathbb F_2^{1000},\quad T=\mathbb F_2^{64},\quad
  A=\mathbb F_2^{34500},\quad S=\ker\varepsilon,
  \quad R=\ker\partial.$$
Plan 5 certifies the exact $G16$-equivariant complex **[Comp]**
$$0\longrightarrow R_{33564}\longrightarrow A_{34500}
  \xrightarrow{\partial}V_{1000}\xrightarrow{\varepsilon}T_{64}
  \longrightarrow0.$$
It is also equivariant for the chart group $K$ of §6 once that ephemeral
48-element computation is admitted, but not for the full 1,296-element field
action, which does not preserve the cap-2 dictionary. This is an **exact code
complex**, not a claimed universal/minimal free resolution.

The coding interpretation is now precise **[Comp]**:

- $S$ is a binary $[1000,936,3]$ code;
- its 3,000 weight-three words are exactly its minimum-weight words;
- its 31,500 weight-four words are the complete next shell;
- these two shells are exactly the 34,500 atom generators, and the
  weight-three shell alone spans $S$;
- every gadget coordinate lies in 9 weight-three and 126 weight-four atoms.

Thus the transition generator is a regular low-shell incidence hypergraph,
not a Tanner graph. Every weight-four word is a four-element matroid circuit:
if it contained a three-circuit, their XOR would be a forbidden weight-one
word. A fresh exact census further finds that every such circuit is the XOR of
two weight-three circuits meeting in an external hinge **[Comp-Eph]**. There
are $1000\binom92=36{,}000$ hinge representations for 31,500 circuits: 27,000
circuits have one representation and 4,500 have two, for mean multiplicity
$8/7$.

The dual code is $S^\perp=\operatorname{im}\varepsilon^*$ with parameters
$[1000,64,d^\perp]$, where $d^\perp$ is not asserted here. Ordinary
MacWilliams duality relates the *complete* enumerators of $S$ and $S^\perp$;
the affine goal-coset enumerator instead needs the syndrome-signed
character/Krawtchouk formula over all $2^{64}$ characters. The known low shell
of $S$ alone does not determine the goal coset.

### 7.2 Three categorical objects must remain separate

1. The transition action of $S$ on $X=\mathrm{naive}+S$ is free and
   transitive. Hence $X\rtimes S$ is a pair groupoid, its isotropy is trivial,
   and its nerve is contractible.
2. The strict Picard groupoid associated with the inclusion $R\hookrightarrow
   A$ has $\pi_0\cong A/R\cong S$ and $\pi_1=0$. Its **monoidal delooping** is
   the separate classifying 2-type with $\pi_1\cong S$ and $\pi_2=0$, hence a
   $K(S,1)$.
3. The field-classification action groupoid on the 36-point orbit is
   transitive but not free; it is equivalent to $BH_{\rm fld}$ for the
   order-36 presentation stabilizer (§9.1).

The 33,564 relators are generating relation 2-cells; they do not survive as
$\pi_2$. On the pair groupoid,
$$c(x\to y)=\mathrm{wt}(y)-\mathrm{wt}(x)=\delta(\mathrm{wt})(x\to y)$$
is an endpoint coboundary, as is every integer-valued 1-cocycle on a pair
groupoid. Separately,
$H^1(K(S,1);\mathbb Z)=\operatorname{Hom}(S,\mathbb Z)=0$ because $S$ is
2-torsion. These are compatible statements about different objects; neither
computes a filtered barrier.

### 7.3 Weight filtration, the $d^*$ word, and persistence

The naive and fixed Strassen chart words are disjoint, so
$$d^*=x_{\rm naive}+x_{\rm Strassen},\qquad \mathrm{wt}(d^*)=8+7=15.$$
Do not conflate three quantities:

- Hamming weight: $\mathrm{wt}(d^*)=15$;
- atom length: the persisted witness gives $\ell_A(d^*)\le11$, with the exact
  minimum open (a greedy weight-three basis expression has length 25);
- minimax barrier
  $$\beta=\min_p\max_t\mathrm{wt}(p_t),$$
  for atom paths from the naive state to a weight-seven optimum. The recorded
  profile `[8,10,13,13,15,13,11,13,11,11,9,7]` proves only
  $8\le\beta\le15$.

Replay of that witness finds ten weight-four atoms and one weight-three atom;
naive-only content decreases and Strassen-only content increases along the
path, while a temporary junk buffer peaks at seven gadgets at the state
$(\text{naive-only},\text{Strassen-only},\text{junk})=(6,2,7)$
**[Comp-Eph]**.
This suggests a new metric—the least junk-buffer capacity among atom
geodesics—but does not type the atoms as PROP moves.

Let $X_{\le r}$ be the induced graph on weight-$\le r$ states using the 34,500
atom edges. Then $\beta$ is the first level at which the naive and optimum
components merge. Thus $H_0$ persistence is genuine search information even
though the unfiltered pair groupoid is contractible. The 24 weight-four moves
neutral at the naive source form two complete $G16$ atom orbits of sizes 16
and 8; neutrality is source-relative. The greedy 25-atom weight-three support
of $d^*$ has orbit size 8 and setwise stabilizer 2 **[Comp]**.

### 7.4 Formal PROP versus descriptive S/G/E roles

The seed/glue vocabulary supports useful **descriptive** search roles:

| label | search interpretation | certified content |
|---|---|---|
| S | introduce a double-cover seed carrying net saving | every optimum has exactly one of four completing seeds |
| G | reorganize neutral junk cancellation | the 24 naive-neutral toggles are source-relative |
| E | use a temporary junk/port buffer | the 11-atom witness has nonmonotone intermediate weight |

There is currently no functor from transition atoms to these labels, so the
11-step path is not certified as “one S plus ten G/E moves.” In particular,
the formal Phase-2 PROP hub is different: canonical hub expansion/collapse is
evaluation-sound, has **zero multiplicative effect**, and changes only the
recorded linear plumbing cost. Phase 2 also certifies typed closure as
well-formedness, left/right distribution and collect as inverse rewrites,
signed cost effects, and an R1-analog expressibility fixture; it does not prove
diagram topology, kernel completeness, or coherence.

The PROP does make the Kronecker saving uniform. In
$\operatorname{Strassen}^{\otimes k}$, terms with $j$ seed factors occur
$\binom{k}{j}6^{k-j}$ times and cover $2^j$ goal cells, hence
$$\sum_{j=0}^k\binom{k}{j}6^{k-j}(2^j-1)=8^k-7^k.$$
At $k=2$ this is $1\cdot3+12\cdot1+36\cdot0=15=64-49$. Independently,
Plan-5's $k=2$ tower certificate excludes weights at most three in the
1,000,000-column product dictionary: the target flattening has rank 16 while
three rank-one columns span rank at most 3, and the acting wreath group has
order 512 **[Comp]**.

### 7.5 Machinery assessment

| proposed | verdict |
|---|---|
| Whitehead / discrete Morse / SvK | little absolute content on the contractible unfiltered transition groupoid; filtered subgraphs are a different object |
| persistence | substantive at $H_0$: it records component mergers and minimax barriers |
| Tietze / Mikhailova / Novikov–Boone | overshoot: the fixed groups are finite-dimensional abelian; hard weight minimization is already decoding/coset leader |
| mapping class group | wrong primary symmetry; use the chart and presentation stabilizers, while keeping the genus-one interaction skeleton scoped |
| **Gröbner / $k[\varepsilon]$ syzygies** | real headroom for signed lifts and border degenerations; poles lead to $R[\varepsilon]$ modules and Schreyer-type syzygies |
| BDD / trellis | exact but wide for tested orders (§4); profile and seed automata remain useful |
| minimalization | T1 linear wire hull: Hankel/Kalman, polynomial and not yet implemented; T2 tree/chain: flattening ranks; T3 bilinear core: decoding plus orbit/dual certificates |

The Andrews–Curtis caveat remains: contractibility does not imply
collapsibility without preliminary expansions (the dunce-hat phenomenon).

---

## 8. Program directions this supports (input to future plans)

1. **Use the exact $U_n$ incidence theorem.** With support cap two, the number
   of forms per side is $M=n^2(n^2+1)/2$, and the goal-incidence buckets are
   **[T + Comp-Eph check]**
   $$N_2=\binom{n^3}{2}+3n^2(n^2-1)\binom n2,\qquad
     N_1=n^9-2N_2,\qquad N_0=M^3-N_1-N_2.$$
   For $n=3$ this gives
   $$(N_0,N_1,N_2)=(72{,}441,17{,}685,999).$$
   If an $r$-term solution contains $z$ zero-cover gadgets and $s$ seeds,
   total odd goal incidence gives
   $$s-z=27-r+2q,\qquad q\ge0.$$
   Thus ranks 23, 22, and 21 require at least 4, 5, and 6 seeds. Only the tight
   rank-23 branch $q=z=0$ may be restricted to the 18,684 goal-covering
   columns with composition four seeds plus nineteen cover-one gadgets. This
   is not a complete rank-23 pruning rule. The rank-26 Strassen-corner plus
   naive-fringe witness saturates its bound with one seed; whether a licensed
   cap-2 Laderman payload has exactly four is an open check.
2. **Run the typed U₃ pipeline:** incidence branch $(r,s,z,q)$ → seed orbits →
   port closure/exact cover → structure-restricted ISD → sign lift. Run the
   $\Phi$ and $J\oplus\Phi$ cosets' MacWilliams/LP constraints in tandem by
   cross-coset palindromy (§2.1). Plan 5's deterministic $p=0$ U₃ trials all
   returned words heavier than 23 and never reached the lift gate, so this
   incidence restriction is the still-untried discriminator.
3. **Persist the ephemeral exact layer** in one regression module: seed
   orbits, the order-48 chart group, the four-seed partial completion map,
   port MITM, wheel/$K_{3,3}$ overlay, leader orbit-sum class, hinge
   multiplicities, and the $U_n$ incidence formula. Then promote the matching
   [Comp-Eph] statements and add typed registry children for the derived chart
   census rather than changing the historical direct-run dispositions.
4. **Measure filtered geometry.** Compute exact or symmetry-reduced $H_0$
   persistence of $X_{\le r}$, the exact atom distance of $d^*$, its minimax
   barrier, and minimum junk-buffer capacity as four separate invariants.
5. **Implement the T1 wire hull.** A Hankel/Kalman minimal linear realization
   is polynomial and canonical up to similarity; use it before search scoring.
   Phase 2's typed hub syntax supplies a formal home for this plumbing layer.
6. **Advance signed/module lifts without overclaiming.** Extend `lift_check.py`
   by Gröbner/SAT solving over $\{\pm1\}$ for U₃ instances; use
   $R[\varepsilon]$ syzygies for border degenerations. The all-atom signed
   lifts give plausible input to the registered $\mathbb Z_4$ hull, but no
   hull is yet computed; a full module lift additionally needs equivariant
   integral/rational actions and stable lattices.
7. **Use the Phase-7 contracts as contracts, not results.** Relevant
   registered schemas are: signed coset MacWilliams (1,001 coefficients and
   all $2^{64}$ signed characters); the uniform 34,500-move conductance kernel
   on $2^{936}$ states at radii 7, 15, and 23; the deterministic 34,500-atoms
   versus 936-basis beam comparison (width 128, depth 12); $\mathbb Z_4$ hull
   and module lifts; universal topological-rank-seven and analytic
   weight-six proof grammars; and finite $\operatorname{Aut}(\varepsilon)$
   enumeration. None supplies the corresponding output yet.
8. **Keep the cheap identifications honest.** Open checks include a duality
   explanation for the two six-dimensional fixed-section quantities; an
   explicit intertwiner between the order-36 field stabilizer and the colored
   $K_{3,3}$ action; the identity of its one-dimensional tangent invariant;
   and whether the two distinct nine-incidence regularities (lines through a
   gadget, glue choices at a port) correspond. The canonical $F_7$ minor is a
   contraction/deletion minor on representatives
   $\{0,11,44,101,404,441,444\}$, disjoint from the registered Strassen gadget
   indices $\{88,355,434,543,666,890,909\}$; no Fano-plane interpretation of
   the seven Strassen terms is established.
9. **Deprioritize** pure unfiltered SvK/Whitehead refinements, MCG structures,
   undecidability encodings, raw forward BDDs without an ordering certificate,
   spectrum-only fingerprints, planar graphic/Tait readings of
   $M(\varepsilon)$, and ambient target-group actions on one fixed tangent
   fiber. Retain filtered topology, signed/Bockstein/SNF analysis, chart
   stabilizers, and transported tangent bundles.

---

## 9. Plan-5 sync and cross-phase consequences (2026-08-09)

`plan-5.md` completed with P5A-INTEGRATION pass. The verified 114-row taxonomy
is **46 OPEN maximal parents, 22 THM, 3 ENG_COMPLETE, 21 EXP_INCONCLUSIVE,
5 THM-NEG, 16 REGISTERED, and 1 DEFERRED**. Frozen experimental dispositions
below are not retroactively rewritten when a later theorem settles the same
mathematical coefficient by another route.

### 9.1 Cap-free classification, exact chart restriction, and rigidity

- **[Comp, cap-free]** Over GF(2), each essential factor is one of the 15
  nonzero vectors of $\mathbb F_2^4$. The exhaustion proves no essential
  presentation of rank at most six and exactly 36 unordered rank-seven
  presentations, all in one faithful target-action orbit. Together with the
  verified Strassen witness,
  $R_{\mathbb F_2}\langle2,2,2\rangle=7$.
- The chart permits the 10 factor values of support one or two. Every chart
  presentation is therefore an essential presentation in the cap-free locus.
  Exact filtering of all 36 rank-seven presentations by this predicate gives
  exactly the four registered chart leaders **[Comp]**. Hence
  $$W_0=\cdots=W_6=0,\quad W_7=4$$
  in the 1,000-column chart. In the full 3,375-column dictionary,
  $W_0=\cdots=W_6=0$ and $W_7=36$. Complementation adds
  $W_{993}=4$, $W_{994}=\cdots=W_{1000}=0$, and
  $W_{3368}^{\rm full}=36$, $W_{3369}^{\rm full}=\cdots=
  W_{3375}^{\rm full}=0$. No enumeration count or stabilizer transports to
  $\mathbb Q$.
- The faithful field action is the implemented semidirect action
  $$G_{\rm fld}=GL(2,2)^3\rtimes D_6^{\rm factor}
     \cong(S_3)^3\rtimes S_3,\qquad |G_{\rm fld}|=1296,$$
  where the factor-symmetry group has order 6. Its presentation stabilizer
  $H_{\rm fld}$ has order 36. The persisted diagonal-sandwich descriptor
  condition, together with the fact that every automorphism of $S_3$ is
  inner, identifies it abstractly as $S_3\times S_3$ **[Comp + T]**.
  Consistently, its element-order histogram is
  $\{1:1,2:15,3:8,6:12\}$, its derived subgroup has order 9, and its
  abelianization has order 4 **[Comp-Eph]**.
  Orbit–stabilizer is the numerical equality
  $1296=36\cdot36$; it does not identify the 36-point homogeneous set
  $G_{\rm fld}/H_{\rm fld}$ with the group $H_{\rm fld}$. The ordered count is
  $36\cdot7!=181{,}440$.
- **Rigidity has three scoped layers.** The chart has four completable seeds,
  one completion each (§6). At the fixed GF(2) presentation the Brent
  Jacobian has rank 61 and nullity 23, while the declared orbit tangent also
  has rank 23, so the first-order quotient $T^1$ is zero **[Comp]**. Globally,
  the 36 presentations form one orbit. Their tangent kernels are transported
  as the associated bundle
  $G_{\rm fld}\times_{H_{\rm fld}}K_X\to G_{\rm fld}/H_{\rm fld}$.
  The $H_{\rm fld}$ action fixes a one-dimensional tangent subspace; its
  geometric identity is not certified.
- Every field presentation has the distinguished element and colored
  $K_{3,3}$ reconstruction. On chart representatives the distinguished term
  is the seed; field-wide it must not be called a support-defined seed. A
  representative Hamiltonian rim is preserved by 2 and moved by 4 of the six
  simultaneous automorphisms, so its orbit has three members. The certified
  invariant is the colored $K_{3,3}$ and unordered bipartition, not one rim.
  Fresh comparison finds that $H_{\rm fld}$ is the order-36 automorphism group
  of the colored 1-factorization when colors may permute; 18 elements preserve
  the two sides and 18 exchange them **[Comp-Eph]**.
- The exhaustion quotient is not a $7\cdot4-16$ moduli count. It is
  $$(B\otimes C)/\operatorname{im}(\operatorname{Flat}_A\Phi),$$
  of dimension $16-4=12$. Its $2^{12}-1=4{,}095$ nonzero vectors have Segre
  bucket histogram $\{0:3897,1:171,2:27\}$; the 225 Segre points occupy
  $171+27=198$ nonempty residues because $225=171+2\cdot27$. The complete
  plane frontier has 2,794,155 records and rank histogram
  $\{0:2{,}407{,}230,1:319{,}068,2:63{,}402,3:4{,}167,4:288\}$.

Several occurrences of 36 must not be merged:

| object | count | relation |
|---|---:|---|
| cap-free rank-seven presentations | 36 | orbit size under $G_{\rm fld}$ |
| field-presentation stabilizer | 36 | linked to the preceding row by orbit–stabilizer |
| $G16$ orbits on 448 goal-covering gadgets | 36 | orbit-size multiplicities $4{:}4$, $8{:}10$, $16{:}22$; different group and set |
| $K_{48}$ orbits on all 1,000 chart gadgets | 36 | fresh chart computation; unrelated numerically |

### 9.2 Transition theorem, code shells, and the filtered metric

- **[Comp, THM `P5-TRANSITION-PRESENTATION/U2-GF2`]** The exact complex and
  $[1000,936,3]$ code are stated in §7.1. The transition action groupoid is a
  contractible pair groupoid. The separate relation-cell complex
  $R\hookrightarrow A$ has $H_1\cong S$ and $H_2=0$; its strict Picard
  groupoid has $\pi_0\cong S$, $\pi_1=0$, and its monoidal classifying 2-type
  has $\pi_1\cong S$, $\pi_2=0$. No general PROP/kernel coherence conclusion
  follows from this fixed two-term calculation.
- The Greene slice is the code shell
  $W_{0..4}(S)=(1,0,0,3000,31500)$. The atoms are precisely the complete
  weight-three/four shells, with per-coordinate incidence $9+126=135$.
  Atom-orbit strata under $G16$ are
  $$\text{wt 3}:\ \{4:8,8:65,16:153\},\qquad
    \text{wt 4}:\ \{2:2,4:20,8:245,16:1841\}.$$
  Only size-16 orbits are free; the two size-2 weight-four orbits are merely
  the most highly stabilized.
- Cost is $\delta(\mathrm{wt})$, but $\mathrm{wt}(d^*)=15$,
  $\ell_A(d^*)\le11$, and $8\le\beta\le15$ are distinct facts (§7.3).
  The pinned profile reaches weight 15 but does not prove a barrier of 15 or
  an atom distance of 11. No S/G/E typing of its atoms is registered.
- Bounded local generation is closed at this fixed binary scope: every one of
  the $2^{936}$ syzygies is a sum of the 3,000 weight-three atoms. The
  general-field parent remains OPEN.

### 9.3 Phase-2 PROP and the tensor-square slice

Phase 2 certifies canonical closed hubs, coefficientwise closure as
well-typedness, inverse distribution/collect rewrites, signed multiplicative
and linear cost effects, and PROP soundness v2 **[Comp]**. Hub expansion and
collapse preserve multiplicative slot count and change only linear plumbing
cost. The R1 analog is expressible but is explicitly not a diagram move.
Kernel completeness and coherence remain OPEN. The $k=2$ tower result and the
all-$k$ saving identity are recorded in §7.4; the lower slice and the
49-term witness are distinct claims.

### 9.4 Signed integral lifts — full atom coverage, kernel open

Every one of the 34,500 atoms has an exact signed/oriented integer lift with
$\varepsilon_{\mathbb Z}(\mathrm{lift})=0$ **[Comp + EXP ledger]**. The
per-atom solver used at most 16 equations per atom and 364,656 row xors in
aggregate; mod-two projection recovers every pinned boundary. The saturated
integer kernel, torsion, and Smith data were not computed because the 8,192
column admission cap is below 34,500. Thus
`RR-P7-SIGNED-INTEGRAL-KERNELS/FIXED-PRESENTATION` remains OPEN with an
EXP-INCONCLUSIVE attempt. The obstruction is now budgeted global algebra, not
failure to sign an atom.

### 9.5 Certified negatives and direct-experiment provenance

- $M(\varepsilon)$ is a simple rank-64 binary matroid with an exact $F_7$
  minor. Hence it is non-graphic and nonregular; because $F_7$ is not
  representable in characteristic zero, the same dependency matroid has no
  representation over $\mathbb Q$. The Tait/planar-graphic route is THM-NEG.
  Signed variants and Bockstein/SNF analysis remain different, viable objects.
- Diagram constructor V1 is EXP-INCONCLUSIVE on its audited rational domain;
  move correspondence remains behind a signed prerequisite. The genus-one
  apex+$K_{3,3}$ interaction graph (§6) is independent of this negative and
  does not supply a topological rank proof.
- A target-fixing ambient mover transports the independently recomputed GF(2)
  tangent fiber $K_X$ isomorphically to $K_{gX}$ but not back into $K_X$
  (one transported basis vector fails rows 32/35/44/47). The dimensions
  rank 61/nullity 23 happen to match characteristic-zero values but were not
  imported. The honest $H_{\rm fld}$ action has the persisted fixed-dimension
  histogram $\{4:6,5:10,7:2,9:2,12:12,13:3,23:1\}$, a one-dimensional common
  invariant, and 235,112 vector orbits.
- The direct syndrome census proved $W_{0..4}=0$ and then capped on
  $W_5,W_6$ (166,167,000 triples versus a 5,000,000 cap); its $W_7$ branch was
  OPEN. Those experimental records remain EXP-INCONCLUSIVE. Independently,
  §9.1's classification-plus-restriction theorem settles the mathematical
  coefficients $W_{0..6}=0$, $W_7=4$. Complete-dual-shell orbit compression
  remains capped at 268 complete orbits out of 4,089 nonzero characters.
- Structured U₃ ISD+lift remains EXP-INCONCLUSIVE: every deterministic
  syndrome-valid $p=0$ recovery exceeded weight 23, so none reached the lift
  gate. The exact incidence discriminator in §8 is new and untried.

### 9.6 Fixed sections and the six-dimensional cohomology obstruction

For the verified $G16$ action, the invariant dimensions are
$$\dim V^{G16}=82,\quad\dim S^{G16}=76,\quad
  \dim A^{G16}=2334,\quad\dim R^{G16}=2264.$$
The restricted atom boundary has rank 70. The tensor-cell action has four
orbits of size 8 and two of size 16, so $\dim T^{G16}=6$; the eight goal cells
form one orbit, and invariant evaluation $V^{G16}\to T^{G16}$ is surjective.
Hence the invariant complex is exact at both flanks and has only the middle
homology
$$\mathcal H_{G16}=S^{G16}/\partial(A^{G16})\cong\mathbb F_2^6.$$
From the exact sequence $0\to R\to A\to S\to0$, the connecting map identifies
$\mathcal H_{G16}$ with a six-dimensional subspace of
$H^1(G16,R)$. This is the precise home of the modular fixed-section defect;
it is not $H^1(G16,S)$ and not one scalar class.

Numerically
$$82=70+6+6,$$
where the first six is middle homology and the second is invariant evaluation
rank. No self-duality theorem explaining their equality is certified. The
four chart leaders are pairwise disjoint and form one $G16$ orbit; their XOR
$z$ has weight 28, is invariant, and is not in $\partial(A^{G16})$
**[Comp-Eph]**. Thus $z$ supplies one explicit nonzero vector of
$\mathcal H_{G16}$, not a basis of it. Orbit-averaged search must use these
fixed maps rather than infer exactness from orbit counts; Maschke-style
semisimple language is invalid in characteristic two.

### 9.7 Phase-7 formulation registry

Phase 7 registered 16 exact schemas. Those directly feeding this document are
the signed affine-coset MacWilliams transform, full-state basin conductance,
the deterministic atom/basis beam comparison, module lifts, $\mathbb Z_4$
hulls, universal topological-rank-seven and analytic weight-six proof
grammars, and finite $\operatorname{Aut}(\varepsilon)$ enumeration (§8 item 7).
They are typed completion contracts, not executed theorems. In particular,
classification settling weight six does not execute the analytic proof
grammar, and independently signed atoms do not yet constitute an equivariant
module lift or a $\mathbb Z_4$ hull.

### 9.8 Applied deltas and scope guards

- The cap-free lower bound transports **forward** to the chart because chart
  presentations are a subset of essential presentations; counts and
  stabilizers do not transport, and no GF(2) claim transports to $\mathbb Q$.
- Seed completion is partial on four of 64 seeds, not deterministic on all 64.
  The chart optimum is exact, not open beyond the tight branch.
- Complementation proves palindromy but not ordinary fixed-bit shortening.
- Raw trellis aborts do not prove a $2^{95}$ width; radius seven has at most
  $2^{67}$ syndrome-plus-weight states per layer.
- The transition pair groupoid is contractible; the Picard delooping is the
  distinct $K(S,1)$; the classification groupoid is $BH_{\rm fld}$.
- Filtered $H_0$ persistence is substantive. The recorded path supplies upper
  bounds, not exact atom distance, exact barrier, or S/G/E semantics.

## 10. Claim table

| # | statement | status |
|---|---|---|
| 1 | capped-universe parity is $n^6$: complement preserves the coset for even $n$ and swaps the $\Phi$/$J+\Phi$ cosets for odd $n$; uncapped coverage is even for $n\ge2$ | [T + Comp-Eph checks] |
| 2 | in $U_2$, $a_w=a_{1000-w}$; complement quotienting requires $\min(w,1000-w)$ or retained orientation and does not justify fixed-bit low-weight search | [T] |
| 3 | constant U₂ coordinate coverage is 64; the tested trellises reached 6.28M/8.3M states, but radius-seven width is at most $2^{67}$ and needs a pathwidth analysis | [Comp-Eph + T] |
| 4 | U₂ goal-incidence histogram is 552/384/64 with maximum two; every weight-seven solution has a seed | [Comp-Eph + T] |
| 5 | M1 carries net saving +1; the six glue terms carry 0; its goal cells are antipodal and its glue terms form three mirror pairs | [Comp-Eph] |
| 6 | fixed completing-seed branch: 288 candidate glue gadgets, 42 port-touching, each port 9-covered, one wheel completion in that branch | [Comp-Eph] |
| 7 | exact chart tail is $W_{0..6}=0,W_7=4$; no non-tight/sporadic optima; seed completion is a partial function on exactly four of 64 seeds | [Comp, classification + exact orbit intersection] |
| 8 | 64 seeds have ten G16 orbits $(6\times8)+(4\times4)$; completable seeds form one four-orbit and correspond to the four goal-cube body diagonals | [Comp-Eph] |
| 9 | chart stabilizer inside the declared 1,296-action has order 48 and 36 gadget orbits; optima form $K/H_{\rm ch}$ with $H_{\rm ch}\cong\operatorname{Dih}(C_6)$, order 12 | [Comp-Eph] |
| 10 | chart seed = intrinsic distinguished term; the colored $K_{3,3}$ supplies a three-rim family, and the apex+$K_{3,3}$ overlay has genus one | [Comp + Comp-Eph + T] |
| 11 | candidate cospectrality census: 472 spectra/20,000 sets, 31 spectra with nonisomorphic mates, at most three mates, no wheel hit | [Comp-Eph] |
| 12 | exact code complex $0\to R_{33564}\to A_{34500}\to V_{1000}\to T_{64}\to0$; $S=\ker\varepsilon$ is $[1000,936,3]$ | [Comp, transition THM] |
| 13 | atom set is the complete $S$ shells $A_3=3000,A_4=31500$; incidence is $9+126=135$ per gadget; weight-three atoms span $S$ | [Comp] |
| 14 | every weight-four atom is a four-circuit and is the XOR of two weight-three circuits at a hinge; 27,000 have one representation and 4,500 have two | [T + Comp-Eph] |
| 15 | transition action groupoid is a contractible pair groupoid; separate Picard delooping is $K(S,1)$; field-classification groupoid is $BH_{\rm fld}$ | [Comp + T] |
| 16 | $\mathrm{wt}(d^*)=15$, atom length $\le11$, and minimax barrier $8\le\beta\le15$ are distinct; filtered $H_0$ records the merge level | [Comp + T] |
| 17 | 24 naive-neutral toggles are G16 orbits 16+8; greedy 25-weight-three support has orbit 8/stabilizer 2; both are source/representation scoped | [Comp] |
| 18 | Phase-2 closed hubs have zero multiplicative effect and signed linear cost; no atom-to-S/G/E functor exists | [Comp + scope guard] |
| 19 | Strassen-power saving is $8^k-7^k$; at $k=2$, $15=3+12\cdot1$; the separate million-column K2 certificate has $W_{0..3}=0$ | [T + Comp] |
| 20 | cap-free GF(2): rank exactly seven; 36 unordered presentations, one 1,296-orbit, stabilizer 36, ordered count 181,440 | [Comp, registry] |
| 21 | first-order GF(2) quotient tangent is zero (Jacobian nullity 23 = orbit-tangent rank 23); tangent fibers form an associated bundle over the 36-point orbit | [Comp + T] |
| 22 | exhaustion quotient is $(B\otimes C)/\operatorname{im}(\operatorname{Flat}_A\Phi)$ of dimension 12; 225 Segre points occupy 198 nonempty residues | [Comp] |
| 23 | all 34,500 atoms sign integrally; saturated integer kernel/Smith data remain capped and OPEN | [Comp + EXP ledger] |
| 24 | exact $F_7$ minor makes $M(\varepsilon)$ non-graphic, nonregular, and not dependency-representable over $\mathbb Q$; Tait route THM-NEG | [Comp-negative + T] |
| 25 | direct syndrome run remains capped at weights 5–7, while the independent classification restriction settles $W_{0..6}=0,W_7=4$ | [EXP provenance + Comp theorem] |
| 26 | fixed-section dimensions 82/76/2334/2264 and boundary rank 70 give $S^{G16}/\partial(A^{G16})\cong\mathbb F_2^6\hookrightarrow H^1(G16,R)$ | [Comp + T] |
| 27 | XOR of the four disjoint leaders is an invariant weight-28 nonzero representative of the fixed-section obstruction | [Comp-Eph] |
| 28 | general cap-2 incidence counts are $N_2=\binom{n^3}{2}+3n^2(n^2-1)\binom n2$, $N_1=n^9-2N_2$; U₃ gives 72,441/17,685/999 and $s-z=27-r+2q$ | [T + Comp-Eph] |
| 29 | any 65 gadgets contain a null subalgorithm; aggregation by a subcode of minimum preimage weight $>2r$ is collision-safe for radius $r$ | [T, Lit] |
| 30 | Phase-7 engine rows are registered exact schemas, not computed MacWilliams, conductance, beam, module-lift, hull, topological, analytic, or automorphism outputs | [REGISTERED] |

Cross-file anchors: `finite_normal_form.py`, `gf2_exhaustion.py`,
`transition_presentation.py`, `symmetry_decomposition.py`,
`gf2_tangent_stabilizer.py`, `k33_reconstruction.py`, `gadget_prop.md`,
`syndrome_census.py`, `syzygy_graph.py`, `syzygy_basis.py`, `isd_decode.py`,
`lift_check.py`, `orbit_census.py`, `delsarte_lp.py`, `terry_form.md`, and
`operad_dp.py`; §8 item 4 specifies the remaining persistence computation.
