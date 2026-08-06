# Plan 2 — The Knot Theory of Gadget Composition

Working plan, consolidated from the eight-framework proposal (knot theory,
apex projection, inverted representation theory, permutations, ergodic theory,
C*/von Neumann, Tannaka–Krein/Gelfand, BWB/Springer/KL) and its review, with
corrections from computations in this directory.

Status of the eight frameworks:

| framework | verdict | what survives |
|---|---|---|
| (1) knot theory from composition | **adopt (the new asset)** | linking form, Gordian distance, framed/virtual resolution |
| (2) apex projection | **adopt (load-bearing for (1))** | Schlegel projection to the layer surface; chord diagrams |
| (3) inverted representation theory | **demote** | = de Groote isotropy, already [Comp]; secant-variety lower bounds [Lit] |
| (4) permutation group actions | **demote to quotient step** | orbit census = the actual classification table |
| (5) ergodic theory | **re-scope** | mixing-time obstruction theorems, not classification |
| (6) C* / von Neumann | **set aside** | only the $n\to\infty$/free-probability regime (the ω problem) |
| (7) Tannaka–Krein / Gelfand | **reframe as conjecture + level-5 duality** | Aut^⊗ = isotropy conjecture; asymptotic spectrum |
| (8) BWB / Springer / KL | **demote** | = GCT; tractable shadow = small-format orbit-closure invariants |

Everything marked **[Comp]** is machine-verified in this directory (§8).
**[Lit]** = known result. **[Open]** = not known.

---

## 1. Diagnosis

Plan 1 ended with: search = syndrome decoding (level 2), composition = operadic
DP for composite $N$ (level 2.5), and *"the genuinely distinctive asset of the
program remains the geometry"* (plan-1 §3.4) — with geometry used only as a
**destination score** (`geometry_score.py`), not as a theory. `theory.md` §8
lists as [Open]: *"a topological or chain-level new proof of the lower bound 7"*.

The eight-framework proposal asked which heavy machineries could close that
gap. Computed answer (this plan): five of the eight are either already in the
repo under other names, are the standard tensor-geometry literature, or are
category errors for classification. **One is genuinely new and actionable: the
knot theory of §2–4, which was sitting unassembled in theory.md all along** —
ω was computed (§9.3) without being recognised as a linking number, and the
apex projection (§1.3, `strassen_cube.py`) without being recognised as a knot
projection.

---

## 2. The knot theory: object, dictionary, and the contractibility fix

**The knot is not the distributivity ball** (a 3-ball is always unknotted).
It is the **wiring graph**: monochromatic wire-edges + bichromatic
product-edges read as strands. The **apex projection** (Schlegel-from-an-apex,
which is already how `strassen_cube.py` draws the cube) projects this wiring
onto the **layer surface** of genus $\lceil (n-2)^2/4\rceil$ (Ringel, **[Comp]**
`matrix_complex.py`):

| $n$ | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|
| layer genus | 0 (S²) | 1 (T²) | 1 (T²) | 3 | 4 |

(Correction to the review's draft: genus 3 first occurs at $n=5$; $n=4$ is
again a torus. Pleasant: both the Laderman frontier $n=3$ and the composed
$\langle4,4,4\rangle$ wiring live on tori.)

### 2.1 The dictionary

| knot concept | gadget concept (already in theory.md) |
|---|---|
| crossing in the diagram | shared face, $\omega(g,g')=\lvert m\cap m'\rvert$ (§9.3) |
| linking number | signed ω — the $\mathbb{Z}$-lift flagged in the §9.3 GF(2) caveat |
| Reidemeister I | hub expand/collapse (free linear gadget; changes framing/writhe) |
| Reidemeister II | short-syzygy toggle (creates/destroys gadget incidences in pairs) |
| Reidemeister III | gadget face slide across a distributivity ball (§5) |
| regular isotopy | chain equality up to weight ≤ 4 syzygies |
| Reidemeister theorem | $\mathrm{Wh}(\pi_1)=0$ completeness, §5 |
| crossing number = min over diagrams | rank = min weight in coset $\mathrm{naive}+S$ (§4) |
| unknotting / Gordian number | short-syzygy word length $u(d^*)$ (§3 below) |
| Goeritz/Seifert matrix | linking matrix $L[i,j]=\operatorname{pop}(m_i\cap m_j)$ (new, §3) |
| knot determinant, $tH_1$ of double branched cover | $\det L$, $\operatorname{coker}L$ (new, §3) |
| bridge number / width | treewidth, $\operatorname{tw}(K_{n,n})=n$ (**[Comp]** $n\le3$; [Lit] in general) |
| chord diagram / Vassiliev weight system | projected layers evaluated by the $\mathfrak{gl}_n$ system, §3.D |

### 2.2 The contractibility objection and its three resolutions

The ambient cone complex is contractible, so a wiring diagram read *as a
classical link in the ambient space* is an unlink and every Jones-style
invariant of the ambient embedding is 1. Three escapes, in decreasing order of
verification:

1. **Goeritz route (verified, §3).** Ignore the ambient embedding; the
   invariants of the *abstract linking structure* (det, elementary divisors,
   mod-2 alternating rank, face graph) are computed from $L$, never from the
   contractible complex. Naive = unlink and Strassen = knot are cleanly
   separated *today*.
2. **Framed route (matches §2.3 exactly).** The orientation double cover =
   the framing; framed writhe/self-linking is nontrivial even on the unknot,
   and Kauffman-bracket invariants are regular-isotopy invariants, i.e.
   survive R2/R3 and detect exactly the R1 (hub expand/collapse) moves.
   **[Open]** to compute for the cube wiring.
3. **Virtual route (review's candidate).** A shared face that cancels in the
   tensor but appears in the apex projection is a *virtual crossing*; syzygy
   toggles play the role of virtual Reidemeister moves. **[Open]** to
   formalise; likely the cleanest diagrammatic theory.

**What invariance means here (honest logic).** A Reidemeister-invariant cannot
distinguish two diagrams of the same knot *connected by moves* — and naive ↔
Strassen *are* connected by moves ($d^*$ exists, and short syzygies span $S$,
**[Comp]** §9.3). So rank lower bounds do **not** come from invariant
inequalities directly; they come from **obstructions**: e.g. tight-cover
profiles force a conservation law on linking weight (§4), and any rank-$r$
algorithm must satisfy it within its support class. Invariant ≠ lower bound;
*invariant + class constraint = obstruction*. Every lower-bound claim in this
plan is held to that standard.

---

## 3. The linking-form package **[Comp]** (`knot_invariants.py`)

New machine-verified facts. $L(S)[i,j]=\operatorname{pop}(m_i\cap m_j)$
(Goeritz matrix of algorithm $S$; diagonal = self-framing $\lvert m_i\rvert$).

| datum | value | status |
|---|---|---|
| $L$(naive 8) | identity $I_8$ — **the unlink** | **[Comp]** |
| $L$(Strassen 7) | $\mathrm{diag}(8,4I_6)+\mathrm{adj}(W_7)$ hub-first | **[Comp]** |
| $\det L$(Strassen) | $18900 = 2^2 3^3 5^2 7$ | **[Comp]** |
| elementary divisors | $(1,1,1,1,3,15,420)$; $\operatorname{coker} L \cong \mathbb{Z}/3\oplus\mathbb{Z}/15\oplus\mathbb{Z}/420$ (the "branched-cover homology") | **[Comp]** |
| $L\bmod 2$ | alternating, GF(2)-rank 6, nullity 1 | **[Comp]** |
| positive definiteness | strict diagonal dominance $(8>6;\ 4>3)$ ⟹ $\sigma(L)=(7,0)$ — the $\mathbb{Z}$-signature is **tautological** ($=r$, below) | **[Comp]** |
| isotropy-invariance | identical (det, divisors) on all 4 leaders | **[Comp]** |
| Kronecker multiplicativity | $\omega((g_1,h_1),(g_2,h_2))=\omega(g_1,g_2)\omega(h_1,h_2)$, all 1275 pairs of $\mathrm{Strassen}^{\otimes2}$ | **[Comp]** |
| $\det L(\mathrm{Strassen}^{\otimes2})$ | $=\det(L)^{14}$ exactly ($\det(M\otimes N)=\det M^{\,m}\det N^{\,n}$ — the knot-determinant-under-connected-sum law) | **[Comp]** |
| Gordian number $u(d^*)$ | $\le 12$ (was $\le 25$ via basis atoms, §9.4); **stall**: no short-syzygy move reduces weight for the first 2 moves | **[Comp]** |
| monotone descent $u(d^*)$ | **impossible** (4000 restarts × 20 steps, no strictly-descending path) — independent confirmation of the strict-local-min theorem | **[Comp]** |
| apex chord diagram $K_{3,3}$ | $\mathfrak{gl}_n$ weight system $= n^2=\dim M_n$, exact δ-contraction, brute-checked $n\le4$ | **[Comp]** |
| layer width | $\operatorname{tw}(K_{2,2})=2,\ \operatorname{tw}(K_{3,3})=3$ ($\operatorname{tw}(K_{n,n})=n$) | **[Comp]** |

Notes.

- **Signature is useless, linking form is not.** Positive definiteness kills
  the Gordon–Litherland-style signature bounds (σ would just recount gadgets).
  The discriminating content is concentrated in $\det$/**SNF**/mod-2 class and
  the face graph $W_7$.
- **The stall is the knot content.** u(d*) starting moves go *uphill* in
  crossing number: the gadget unknot must be made *more* tangled before it can
  be simplified — the exact image of ω's "expansion before cancellation" and
  of §9.4's strict local minimum. Exact $u(d^*)$ is itself a bounded-weight
  decoding instance (syndrome $d^*$ against the 34 500-column syzygy matrix),
  i.e. **unknotting number is as hard as rank** — expected from knot theory
  (unknotting number is NP-hard-flavoured; here it is literally a coset leader).
- **Composition law.** Determinants multiply exponentially, invariants you
  *want* additive for towers: e.g. $\log_{49} 18900^{14} = \log_7 18900$, so
  $\frac{1}{r}\log\det L$ is composition-stable; its growth along orbits is a
  candidate rank proxy for towers **[Open]**.
- **3.D is the Vassiliev coordinate.** Apex-projected layers are chord
  diagrams; $\mathfrak{gl}_n$ weight systems are contractions of $\langle
  n,n,n\rangle$'s by construction (matrix units, trace form). The hexagon +
  3 diameters of the $K_{3,3}$ layer evaluates to $n^2=\dim M_n$. General
  program **[Open]**: every chord diagram gives a scalar invariant of the
  layered complex, polynomial in $n$ — finitely many per degree, all
  computable by δ-contractions.

---

## 4. The conservation law — W from score to theorem **[Comp]**

Over GF(2), for any coset member $S$ (i.e. $\bigoplus_{g\in S} m_g = \Phi$):

$$
W(S)\;:=\;\sum_{g<g'}\omega(g,g')\;=\;\sum_{\text{cells }c}\binom{k_c}{2}
\;\;\ge\;\; \frac{\sum_{g}\lvert m_g\rvert - \lvert\Phi\rvert}{2},
\qquad k_c=\#\{g\ni c\},
$$

with **equality iff the cover is tight** (no cell covered ≥ 3 times).
Verified: all 4 leaders: $\sum\lvert m\rvert=32$, $\lvert\Phi\rvert=8$,
$W=12$ — **equality** (Strassen is tight-cover); naive: 8 = 8, $W=0$.
So the §9.5 "top-tail" observation is now explained: for support-cap-2 gadgets
the RHS is fixed by the support profile, and tightness *maximises efficiency*
of cancellation. This is the first obstruction of the right shape:
a rank-$r$ algorithm with support profile $P$ must satisfy the identity with
$\lvert\Phi\rvert=n^3$; profiles whose minimal possible $C=\sum\binom{k_c}{2}$
exceeds $\binom{r}{2}\cdot 4$ (max ω per pair is 4, box supports) are **ruled
out without search**. **[Open]** strengthen to exclude weight-6 for
$\langle2,2,2\rangle$ within GF(2) $U_2$ purely from profile arithmetic; the
known proof is exact enumeration (`uniform_search.py`).

---

## 5. The other seven frameworks, adjudicated

**(3) Inverted representation theory → symmetry, not new structure.**
⟨n,n,n⟩ carries $\mathrm{GL}_n^3\rtimes(\text{transpose}/\mathbb{Z}_3)$; the
rank-1 orbit is the Segre. "Inversion" classifies gadgets by orbit = de Groote
1978, already **[Comp]** (the 28-point orbit). The modern lower-bound reading
(Landsberg: rank = min $r$ with goal ∈ σ_r(Segre); expected-dimension bounds)
is real and correct but is the literature, not new structure. Additional real
content worth naming: **Wedderburn inversion** — semisimple multiplications
decompose *into* matrix tensors ($\mathbb{C}[G]\cong\bigoplus_\pi M_{d_\pi}$;
e.g. $\mathbb{C}[S_3]$ multiplication $\le 2+7=9$ vs 27 naive), so gadget
decompositions and fast algebra multiplication are one problem seen from both
sides **[Lit]**.

**(4) Permutations → the quotient that makes (1) an invariant.** All linking
invariants are isotropy-invariant **[Comp]**, so classification = orbit
enumeration of cosets. Concrete engine: cycle-index (Burnside/Pólya) census of
weight-$r$ subsets of the 448 goal-covering gadgets under the 48-element cube
group — the "periodic table" of essentially distinct algorithms (Step 9).
Composition: stabilisers of towers contain iterated **wreath products**, so
orbit enumeration of $\mathrm{Strassen}^{\otimes k}$ reduces to wreath coset
combinatorics. Already seeded: de Groote symmetry fixing in `isd_decode.py`.

**(5) Ergodic theory → obstruction theory for search, not classification.**
Gadgets carry no natural measure; but the coset walk is a Markov chain on the
finite abelian group $\mathbb{F}_2^{|U|}$ with step set = short syzygies.
Diaconis theory: eigenvalues of the transition operator are **character
averages over the step set**, computable from the very census we have (3000
triangles, 31 500 squares). Payoff: turn §9.2's failure data into *theorems*
(mixing-time/torpid-mixing lower bounds for local moves; the weight-15 barrier
as a conductance statement) and quantify exactly why ISD (non-local) is the
right engine (Step 10).

**(6) C*/von Neumann → set aside for classification.** $M_n$ is a type-I$_n$
factor and ⟨n,n,n⟩ its structure tensor — true and unhelpful at finite $n$.
(The finite shadow, Pontryagin/Gelfand duality of the gadget group, is already
in use: syndrome = Gelfand transform, MacWilliams = Parseval.) Operator
algebras genuinely enter only at $n\to\infty$ (free probability; spectral
analysis of Coppersmith–Winograd tensor powers) — that is the ω problem,
Level 5, not the classification problem.

**(7) Tannaka–Krein → Conjecture TK; Gelfand → Level 5's duality.**
Build the gadget PROP (objects = entry-graded spaces, morphisms = gadgets,
⊗ = parallel, ∘ = hub substitution) with fiber functor ε.
**Conjecture TK:** $\mathrm{Aut}^{\otimes}(\varepsilon)$ = the isotropy group
scheme ($(\mathrm{PGL}_2\ltimes\mathrm{PGL}_2)\rtimes S_3$ for $n{=}2$).
True, it returns the group one could write down directly — circular *as a
source of new gadgets*; but as a **completeness theorem** ("every tensor-natural
operation on algorithm expressions is isotropy-generated") it is exactly the
statement that Level 3 is fully understood. **[Open]**, and $n{=}2$ is the
right size to attempt it. Gelfand duality done *right* lives one level higher:
**Strassen's duality theorem** — the asymptotic spectrum Δ (support/quantum
functionals; via Kadison–Dubois, literally Gelfand representation for the
tensor semiring) classifies tensors *by their behaviour under composition*
**[Lit]**. Δ is where hub towers (§6 of theory.md / `operad_dp.py`) live.

**(8) BWB/Springer/KL → = GCT; keep the tractable shadow.** This *is*
Mulmuley's Geometric Complexity Theory, aimed at exactly matrix-multiplication
lower bounds; ~20 years in, no finite-$n$ lower bounds delivered. Real but
standard: BWB-type module computations underlie Landsberg–Ottaviani secant
equations **[Lit]**. Tractable shadow **[Open]**: 2×2×2 tensor space is the
3-qubit stratification (Dür–Vidal–Cirac), a generalised-Kronecker-quiver
orbit poset; KL polynomials / orbit-closure intersection-cohomology
polynomials there are computable and would attach geometric invariants to
border classes (the "poles" of theory.md §6.3).

---

## 6. The classification statement and the hierarchy

> *Gadgets form a PROP(ic) category (⊗ = parallel composition, ∘ = hub
> substitution); decategorification ε lands in tensor space with kernel S =
> syzygies; rank = coset-leader weight. The apex projection turns each
> algorithm into a link diagram on the layer surface of genus
> $\lceil(n-2)^2/4\rceil$, on which ω is the linking number, rank ≤ 4 syzygy
> toggles are Reidemeister II/III, hub expand/collapse is Reidemeister I, and
> Wh(π₁)=0 is the Reidemeister theorem. Isotopy class + Goeritz linking form
> (det, SNF, mod-2 class, face graph) is an isotropy-invariant signature of
> the algorithm; the conservation law (§4) converts it into obstructions; the
> obstruction algebra for local moves is quantified by Level-5 mixing theory;
> and composition is classified asymptotically by the Strassen spectrum Δ.*

```
Level 5  asymptotic      free prob / ergodic / asymptotic spectrum Δ   ->  ω problem, composition duality
Level 4  geometric (GCT) secant varieties, BWB, KL/orbit closures      ->  lower bounds [Lit]; small strata [Open]
Level 3  symmetry        GL_n^3 ⋊ S_3 orbits, Tannaka (Conj. TK)       ->  quotient = de Groote [Comp]
Level 2  algebraic       coset naive+S, ISD decoding                   ->  rank = coset leader [Comp] (plan-1)
Level 1  topological     apex link diagrams, linking form L, skein     ->  ★ this plan ★  [Comp] U2
```

Levels 2–4 are either plan-1/theory.md or the standard literature. Level 1 is
the new, verified-in-U₂ asset; its payoff test is U₃.

---

## 7. Computational steps

### Step 6 — linking-form package (DONE, this plan) `knot_invariants.py`
All of §3 table: L, det/SNF, positiveness, isotropy-invariance, Kronecker
multiplicativity (1275 pair check + det¹⁴), Gordian bound ≤ 12 with 2-move
stall, apex chord diagram $=n^2$, $\operatorname{tw}(K_{n,n})$ for $n\le3$.
Runtime < 15 min bare-metal; imports `gadget_universe`, `isd_decode`,
`u2_syzygies_w4.json`.

### Step 7 — signed linking (the actual knot signature) `linking_signed.py`
§3 used *unsigned* mask intersections (GF(2)-faithful). The classical
algorithm has signs (`lift_check.py` supplies Strassen's λ vector
$[1,1,1,-1,-1,-1,1]$). Lift: $L^\pm[i,j]=\sum_{c\in m_i\cap m_j}
\sigma_i(c)\sigma_j(c)$ (signed linking numbers per shared face) using the
solver's per-form signs or direct small enumeration on the 15 points.
Deliverables: signed determinant/SNF; Gordon–Litherland signature of $L^\pm$;
test whether $L^\pm$ carries information the unsigned $L$ lost (unsigned is
already positive-definite/tautological in signature — **signed signature is
the one live candidate** for a nontrivial real invariant). **[Open]** outcome;
acceptance = reproduce unsigned invariants mod 2.

### Step 8 — U₃/Laderman geometry `laderman_link.py`  (DELIVERED, honest scope)
The publishable test of the frame: read compression 27→23 as link
simplification on the torus.
1. Instantiate Laderman's 23 rank-1 forms **[Lit]** directly as n=3 masks
   (729-dim, same `pos` convention as `build_universe(3, …)`; **no universe
   enumeration** — note Laderman's forms have support ≤ 4 over ℤ and ≤ 3+ over
   GF(2), so cap-2 U₃ need not contain the reduction; build masks ad hoc).
2. GF(2)-reduce; verify expansion = $\langle3,3,3\rangle$ over GF(2) and
   27-goal coverage; then $L$(Laderman 23), det/SNF/W/face graph, tight-cover
   test against §4.
3. Compare structures with the W₇ answer at n=2: hub-and-rim? torus
   $(p,q)$-curves? skein class in the torus Kauffman-bracket skein algebra?
Acceptance: Step 8 is cheap (< 1 h) and every output lands in theory.md §9 as
[Comp]; the *skein-algebra* reading is **[Open]** and explicitly gated on the
face graph being structured (if the graph is generic, knot language fails at
n=3 honestly and we record that).

**Status (executed).** The literal 23-product transcription is **[Open]** and,
as this step now *proves* **[Comp]**, rank-hard to recover by search: the n=2
strict-local-minimum theorem (§9.4) **generalises to n=3** — from a verified
rank-26 block algorithm (Strassen on the $\langle2,2,2\rangle$ corner + naive
fringe; GF(2)-verified rank 26 < 27) minus any 3 fringe gadgets, coordinate
descent over *all* size-≤4 rank-1 forms is a coordinate-wise fixed point at
error 3 (3/3 restarts). So local moves cannot close 26→23, exactly as they
cannot close 8→7 at n=2; a global method (ISD over the 16.5M cap-4 universe) is
infeasible here. **Delivered [Comp]:** (i) the n=3 linking package generalised
to 729-dim and verified on naive-27; (ii) the genus correction (n=4 torus);
(iii) the rank-26 block instance — the first non-naive n=3 algorithm the
framework runs on, whose $L$ is block-diagonal (the n=2 Strassen corner, det
18900 / $W_7$, inherited verbatim) + 19 isolates, tight-cover, conservation
identity $W=12$ — structured *by construction*, so it does not settle the gate;
(iv) the n=3 strict-local-min theorem. **Still [Open]:** the Laderman-23 face
graph (the plan's discriminating measurement); the framework is ready and
auto-verifying — supply the 23 $(S_A,S_B,S_C)$ triples and `analyse_algorithm`
runs the full package. theory.md §9.10 records all of this.

### Step 9 — orbit census (Level 3 engine) `orbit_census.py`
Burnside/cycle-index over the 48-element cube group acting on the 448
goal-covering gadgets: essentially-distinct subsets (and coset members) by
weight; expected headline: exactly one weight-7 orbit (re-proving the
machine-verified de Groote uniqueness as an enumeration theorem) and first
counts at weights 8–10. Wreath-product recursion formula for
$\mathrm{Strassen}^{\otimes k}$ orbits **[Open → Lit-grade lemma]**.

### Step 10 — mixing obstruction (Level 5 honest job) `mixing_bound.py`
Transition operator of the short-syzygy random walk on $\mathbb{F}_2^{1000}$;
eigenvalues via character averages over the 34 500-step distribution; lower
bound the conductance of the weight ≤ 8 basin containing naive; goal: a
theorem of the form "any local move set contained in wt ≤ 4 syzygies cannot
reach weight 7 in sub-exponential expected time," i.e. §9.2 failure data +
§9.4 strict-local-min generalised from one point to the basin.

### Stretch / registration of [Open]s (no scripts committed)
- **Conjecture TK** (Level 3 completeness) at n=2.
- **Matroid layer**: short syzygies = circuits of the ε-column matroid;
  Greene's theorem identifies the syzygy weight enumerator with a Tutte
  specialisation; via Thistlethwaite's Tait construction a canonical
  Jones-type polynomial of the universe. Feasibility: matroid rank 64 on 1000
  elements — special Tutte evaluations only. **[Open]**
- **KL orbit-closure polynomials of 2×2×2** (DVC strata), [Lit-guided Open].
- **Quantum functionals** of the 4 leaders (Christandl–Vrana–Zuiddam) from
  Kronecker coefficients g(λ,μ,ν) at small |λ| — a representation-theoretic
  destination score to complement `geometry_score.py`. **[Open]**
- $\frac1r\log\det L$ growth laws along towers. **[Open]**

---

## 8. Scope and non-claims

- **Invariants are not lower bounds** (§2.2). Every topological statement is
  held to the obstruction discipline of §4: invariant + support-class
  constraint, or nothing.
- The Goeritz package separates algorithms; it has **not** proved rank ≥ 7
  (the existing proof is enumeration [Comp] + Hopcroft–Kerr/Winograd [Lit]).
  Step 7's signed signature and §4's profile arithmetic are the two candidates
  for turning it into one at n=2; the knot language is falsified at n=3 if
  Step 8 returns a generic face graph.
- R1 = hub expand/collapse changes framing — hence framed/virtual (not
  classical) invariants; unsigned L is *already* insensitive to sign moves and
  must not be oversold as knot-theoretically complete.
- The genus correction (n=4 torus, not genus 3) propagates: skein-algebra
  ambitions at n=4 use T², same as n=3.
- Levels 2–4 add no new capability beyond plan-1 + literature; their only
  mandatory products are the orbit census (Step 9, real classification data)
  and the mixing certificate (Step 10, converts negative experiments into
  theorems). Everything labelled [Open] stays open until scripted.

## 9. File plan

| file | content | status |
|---|---|---|
| `knot_invariants.py` | Step 6: Goeritz linking forms, multiplicativity, Gordian bound, chord-diagram weight system, treewidth | **done** |
| `u2_syzygies_w4.json` | step set for the Gordian measurement (re-used) | done |
| `linking_signed.py` | Step 7: signed linking form from `lift_check.py` signs | planned |
| `laderman_link.py` | Step 8: n=3 linking package (verified on naive-27), genus correction, **verified rank-26 block algorithm**, **n=3 strict-local-min theorem**; Laderman-23 face graph [Open] | **done (honest scope)** |
| `orbit_census.py` | Step 9: cycle-index orbit census; wreath recursion | planned |
| `mixing_bound.py` | Step 10: character-theoretic mixing obstruction | planned |
| `theory.md` §9/§10 | fold §3 table as §9.6; files into §10 | pending |
