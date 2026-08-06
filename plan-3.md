# Plan 3 — The Rademacher Program: Coset Enumeration by Duality

Working plan, consolidated from the HR/Rademacher brainstorm (discussion
following plan-2) and **reshaped by the executed Step 8** (`laderman_link.py`,
plan-2). House conventions unchanged: **[Comp]** machine-verified in this
directory, **[Lit]** known result, **[Open]** not known / not yet computed.

Status of the inherited pieces:

| piece | source | status |
|---|---|---|
| leading (Hardy–Ramanujan) term of the coset distribution | `mixing_bound.py`: uniform coset weight ≈ 500, measure of {wt ≤ 7} ≤ 2⁻⁸⁷⁹ | **[Comp]** |
| exact (Rademacher) series | coset MacWilliams identity — classical | **[Lit]**, instantiated here §2 |
| Kloosterman/syndrome character sums | goal isotropy (16-element group, de Groote shadow) | **[Comp]** group; collapse **[Open]** |
| first dual shell | coordinate checks all have weight 64 = 4³ | **[Comp]** (this plan, §2.3) |
| certificate tier (LP/SDP) | Delsarte 1972 LP; Schrijver/Gijswijt SDP | **[Lit]**; **environment: no external solver, see §6.2** |
| invented-here extras | linking rate ρ (§5), parity splits (§6.3) | **[Comp]** seed facts |

---

## 1. Diagnosis — why plan-3, and why now

Step 8 delivered two results that dictate the next engine:

1. **The search era is over at n=3, provably.** The n=2 strict-local-minimum
   theorem (§9.4 of theory.md) **generalises** **[Comp]**: from the verified
   rank-26 block algorithm minus any 3 fringe singletons, coordinate descent
   over *all* 16.5M support-≤4 rank-1 forms is a fixed point at error 3
   (3/3 restarts). ISD over the cap-4 U₃ universe is infeasible (length
   16.5M ≫ 1000). Laderman-23 cannot be *found* by any local or raw-decoding
   method available here.
2. **So classification must shift from search to certificates.** The
   Rademacher move — *count without enumerating* — is the correct next tool:
   the coset weight distribution is the object (its first nonzero coefficient
   is the rank; its coefficients are the classification), and the entire
   Hardy–Ramanujan → Rademacher pattern exists **classically** for coset
   weight distributions, in the discrete (Hamming-scheme) form. This plan
   instantiates it.

Secondary inputs from Step 8 baked into this plan:

- The rank-26 block instance shows the linking package is a **semiring
  character of algorithms**: block-diagonal under ⊕ (det multiplies, rank
  adds) and Kronecker-multiplicative under ⊗ (§5 quantifies: ρ = log det / r
  is exactly Kronecker-additive). Counting questions therefore compose
  predictably across the operad — needed for the tower asymptotics (Step 14).
- The plan-2 gate (Laderman-23 face graph) stays **[Open]**; plan-3 is
  deliberately able to produce n=3 *bounds* without ever transcribing the 23
  forms. (The gate itself remains valuable and open; it is a knot-theory
  question, not a counting one.)

---

## 2. The central identity (Rademacher's series, Hamming-scheme edition)

### 2.1 Statement

Let U be a gadget universe of length N, ε the GF(2) expansion, S = ker ε,
Φ the goal syndrome. The goal coset C = naive + S has weight distribution
(a₀, a₁, …, a_N), and

$$
a_w \;=\; \frac{1}{2^{\dim \varepsilon}} \sum_{u \in \mathbb{F}_2^{\dim \varepsilon}}
(-1)^{u\cdot \Phi}\; K_w\big(m(u)\big),
\qquad
m(u) = \#\{g \in U : \langle u,\varepsilon(g)\rangle = 1\},
$$

where $K_w(m) = \sum_j (-1)^j \binom{m}{j}\binom{N-m}{w-j}$ is the Krawtchouk
polynomial (the kernel $[z^w](1+z)^{N-m}(1-z)^m$) and dim ε = rank(im ε)
(= 64 in U₂, = 729 in U₃; the dual code S⊥ = im ε* lives in F₂^N).

Every element of the anatomy of the Rademacher proof is present:

| Rademacher (1937) | this stack |
|---|---|
| Fourier coefficient of 1/η | coefficient a_w of the coset enumerator |
| singularities at roots of unity, organised by Farey denominator k | dual shells, organised by dual weight m(u) |
| modular S-transformation | MacWilliams involution $z \mapsto \frac{1+z}{1-z}$ type |
| Kloosterman sum A_k(n) (η-multiplier phases) | character shell sum $\sum_{u:\,m(u)=m} (-1)^{u\cdot\Phi}$ |
| Bessel/sinh kernel | Krawtchouk polynomial K_w(m) |
| Hardy–Ramanujan leading saddle | u = 0 term: $2^{-\dim\varepsilon}\binom{N}{w}$ — literally the estimate in `mixing_bound.py` |
| truncation to k ≤ k₀ | Delsarte LP (Step 12); Schrijver SDP (Tier 2) |
| modular curve / multiplier system | Hamming scheme H(N, 2) / goal isotropy |
| saddle asymptotics of Bessel kernels | Plancherel–Rotach asymptotics of Krawtchouk polynomials [Lit] |

### 2.2 The worked U₂ example (already in the data)

Leading saddle: 2⁻⁶⁴·C(1000, 7) ≈ **10.5** expected weight-7 coset elements;
true value a₇ = **4** **[Comp]**. The entire difference is carried by nonzero-u
character corrections — the "Kloosterman terms." This is quantitative proof
that corrections dominate at the classification-relevant coefficients.

### 2.3 First dual shell: the coordinate checks (new seed fact) **[Comp]**

For u = e_cell (single tensor coordinate), m(u) counts gadgets whose box
covers that cell = (forms per side containing a given entry)³:
4³(=64) in U₂ **[Comp]** — all 64 coordinate checks have weight exactly 64.
And the sign (−1)^{u·Φ} = −1 exactly on the 8 goal cells: the first shell
contributions collapse as

$$
\sum_{|u|=1} (-1)^{u\cdot\Phi} K_w(64) = \big(56 - 8\big)\, K_w(64) = 48\, K_w(64),
$$

an instance of **Salié-type collapse** (character sums over shells collapsing
to signed counting by goal-membership). Whether this collapse propagates to
higher dual shells under the 16-element isotropy action is **[Open]** and is
the key structural question (§6.4).

### 2.4 Complexity conservation (the honesty clause)

Rademacher's series does not make partition counting cheap: it reorganises the
hardness into exponential sums with symmetry. Identically here: the exact sum
runs over 2⁶⁴ (U₂) / 2⁷²⁹ (U₃) dual words; m(u) itself = #gadgets with odd
box-parity, an evaluation-code weight. Two levers exist and only two:
**(i) truncation + duality** (you don't evaluate the series, you bound the
coefficient — LP/SDP, the practical tier); **(ii) symmetry collapse**
(isotropy orbits on dual words; wreath towers). Any claim of exact evaluation
without one of these is over-claiming; the plan bans it.

---

## 3. What the leading term already proved

`mixing_bound.py`'s numbers are, in this plan's language, the Hardy–Ramanujan
term of the problem: stationarity measure of {wt ≤ 7} ≤ 2⁻⁸⁷⁹, expected
hitting time ≥ 2⁸⁷⁹ from a mixed start, stationary weight ≈ N/2 = 500.
Interpretation fixed by this plan: **that is the u = 0 saddle alone**, and it
is the reason *every* sampling-based method fails. The full series' job is the
lower tail; the search engines' job (ISD, plan-1) was to jump it; the job of
*this* plan is to bound it without searching.

---

## 4. Tier structure

- **Tier 0 — exact identity** (§2): instantiated and probed; its *direct*
  evaluation is hardness-equivalent to the classification (§2.4). Value:
  exact bookkeeping, probe experiments (Step 11).
- **Tier 1 — Delsarte LP** (Step 12): the classical truncation. Variables =
  unknown coset distribution; constraints = positivity, a₀ = 1, a_w = 0
  below the tested threshold, Krawtchouk-transform relations with the known
  dual shells (first shell known exactly, §2.3). A feasible dual solution at
  threshold r **certifies** coset-leader weight ≥ r. Acceptance headline:
  certify 7 in U₂ — a *third, analytic* proof of R ≥ 7 within the U₂ GF(2)
  class (after enumeration [Comp] and Hopcroft–Kerr/Winograd [Lit], which are
  stronger/global).
- **Tier 2 — Schrijver SDP** (§6.5): pairs of columns ⇒ block-structured SDP;
  the literature (Gijswijt/Schrijver/Laurent) sharpens Delsarte precisely the
  way Rademacher sharpens Hardy–Ramanujan. **Environment-gated**: no
  numpy/scipy/SDP solver on this box; formulation deliverable only (block
  reduction under the 16-group specified), numerical tier parked.
- **Tier 3 — refinement cuts from this repo's own data.** (a) *Parity split*
  **[Comp-provided]**: at odd n, any algorithm needs an odd number of
  odd-weight (singleton) gadgets (theory.md sufficiency scan) — feed as a
  column-class split in a *complete weight enumerator* (multivariable
  MacWilliams [Lit]); (b) profile splits by support type (1,1,1)/(2,1,1)/… —
  the "Farey denominators" of this theory, refining the shells the LP sees.
- **Tier 4 — towers** (Step 14): the one place the literal circle method is
  native. Cycle-index plethysm Z(G≀S_k) gives product-type generating
  functions for tower-level orbit counts; Meinardus-type asymptotics
  (theorems derived *from* the HR circle method) then apply honestly.
- **Tier 5 — speculative registrations** (§6.5): ℤ₄ signed-lift hull /
  Gleason-type ring constraints; Salié-collapse conjecture (§2.3, §6.4).

---

## 5. The linking rate: ρ, a Level-5-flavored byproduct **[Comp seed]**

Define, for an algorithm A of length r with nonsingular linking matrix,
$$
\rho(A) = \frac{\log \det L(A)}{r}.
$$
Then **[Comp]** (from the verified composition laws of `knot_invariants.py`):
- under Kronecker composition: det L(A⊗B) = det L(A)^{r_B} det L(B)^{r_A},
  and r(A⊗B) = r_A r_B, hence **ρ(A⊗B) = ρ(A) + ρ(B)** exactly;
- under direct sum: det multiplies, ranks add, hence ρ(A⊕B) is the
  rank-weighted mean of ρ(A), ρ(B).

Values: ρ(naive) = 0; ρ(Strassen) = log 18900/7 ≈ 1.4067;
ρ(block-26) = log 18900/26 ≈ 0.3787 (averaged with the unlink fringe);
ρ(Strassen^⊗2) = 2·ρ(Strassen) ≈ 2.8134.

So ρ plays the formal role of a (crude, unsigned-support-only) **spectral
functional on the semiring of algorithms**: Kronecker-additive,
direct-sum-averaging. This is a baby instance of the Level-5 object (Strassen
asymptotic spectrum [Lit]) built from purely combinatorial data.
**[Open]** questions registered for later: does ρ(Strassen^⊗k) growth ever
separate composed classes; signed variant ρ± = log 13500/7; behaviour when
det L = 0 (singular L; ρ undefined — pick log of pseudo-determinant).

---

## 6. Computational steps

*(Continuing the plan-1/2 numbering: Tools/Steps 11–15. Environment
constraints: no numpy/scipy/sympy/solvers; pure Python, exact arithmetic
wherever a claim is [Comp].)*

### Step 11 — identity probes on restricted universes `coset_macwilliams.py`

The 2⁶⁴ dual sum is infeasible in U₂-proper; make it feasible by *design*:

1. **Universes with small dual dimension.** Take sub-universes U′ ⊂ U₂
   (e.g. 20 gadgets) with d = rank(im ε|>_U′) ≤ 20. Then the coset can be
   enumerated by brute force (2^{|U′|−d} elements) and the identity (§2) sums
   over 2^d dual words. Acceptance: identity holds to the last coefficient, on
   ≥ 3 varied sub-universes — a genuine end-to-end [Comp] of §2.1 in toy size.
2. **Dual low-shell scan of U₂.** All single u (64 checks: weight 64 exactly,
   done above), all pairs/triples of coordinates (C(64,≤3) ≈ 44k words): shell
   map up to |u| ≤ 3, computing m(u) and the signed shell sums
   $\sum_{m(u)=m}(-1)^{u\cdot\Phi}$. Deliverable: empirical low-shell data for
   the LP (Step 12 wants dual shells below LP's threshold) and first evidence
   for/against the Salié-collapse conjecture (does goal-membership alone
   determine the sign pattern beyond |u| = 1?).
3. **d⊥ estimation** **[Open-facing]**: minimum dual weight in U₂ (≤ 64 by the
   coordinate checks). Low-shell scan gives upper bounds; a true minimum is
   bounded-weight decoding on the dual (complexity conservation §2.4) — report
   what is found, no over-claim.

### Step 12 — the Delsarte LP (Tier 1, headline) `delsarte_lp.py`

1. Variables: coset distribution candidates a_w ≥ 0; normalization; a_w = 0
   under trial threshold r; Krawtchouk-transform constraints against the
   *known* dual shells from Step 11 (signed, via (−1)^{u·Φ}).
2. Engine: **pure-Python LP**. No external solver exists on this box
   ([Comp] : none of glpsol/cbc/scipy/pulp/cvxpy present). Design:
   double-precision revised simplex on the scheme-aggregated system
   (~N-shells), then **a-posteriori rational certification**: extract the
   near-optimal dual solution, rationalise to Q, re-verify all constraints
   exactly with Fractions. Only the rational-verified certificate earns
   [Comp]; the float run is navigation.
3. **Acceptance gates, honestly ordered:**
   - G1 (headline): certify r = 7 in U₂ ⇒ third independent proof of the
     lower bound, first *analytic* one (certificate = machine-checkable LP
     dual witness).
   - G2 (fallback): if LP gives only r′ < 7, record r′ **[Comp]** and quantify
     the LP–SDP gap; that number is itself new data (how sharp is the
     truncation at this code size?).
   - G3 (stretch): U₃ cap-restricted universe with parity split (Tier 3a):
     any certificate ≥ 19 reproduces Bläser's bound [Lit] in coset language;
     ≥ 20 would be **new**. Expectation honestly low at LP tier; SDP is the
     serious tier for U₃.
4. Deliverable framing: the LP dual witness is to this program what the
   verbesserte series is to Rademacher — **truncation with a remainder you
   can sign.** Failure of G1 is informative, not fatal.

### Step 13 — Terwilliger/SDP formulation (Tier 2, formulation-only) `terry_form.md`

Write the Schrijver-tier SDP for the U₂ coset problem, block-reduced by the
16-element isotropy: orbits on ordered pairs/triples of columns (the
Bose–Mesner/Terwilliger data of the Hamming scheme intersected with the
gadget universe). Deliverable = formulation + block sizes + a hand-solvable
corner if one exists. No numerics claimed (environment §6.5). **[Open]**

### Step 14 — tower census asymptotics (HR-native) `tower_meinardus.py`

1. Cycle-index plethysm Z(G≀S_k) for k = 1, 2, 3 (|G| = 16; exact Fraction
   polynomial dicts — small enough in-house).
2. Orbit-count GFs for weight ≤ w₀ subsets per level k via substituted cycle
   indices; verify level-1 counts equal `orbit_census.py` table (**acceptance =
   exact match**).
3. If the GF acquires product/Δ-singularity structure, apply Meinardus/Hayman
   (honest [Lit] conditions checked numerically); otherwise record the growth
   rate empirically. Deliverable: asymptotic table of essentially-distinct
   tower algorithms — the HR-shaped statement of this program.

### Step 15 — registrations (no code committed)

- **Salié-collapse conjecture** (§2.3/§6.4): goal-isotropy orbit sums
  factor/evaluate in closed form in U₂; falsifiable by Step 11 scans.
- **ℤ₄ hull**: signed masks have entries {0, ±1}; whether a ℤ₄-linear hull of
  the signed gadget code supports symmetrized-enumerator duality with modular
  (Gleason-type) constraints. **[Open]**, one paragraph of theory.md if
  anything survives contact.
- **Laderman-23 face graph**: unchanged from plan-2 — **[Open]**, independent
  of this plan; plan-3 does not need it.

---

## 7. Scope and non-claims

- **All statements are inside the GF(2), support-capped universe** unless
  tagged [Lit]. A certified "r ≥ 7" from Step 12 is the *U₂ GF(2) coset*
  statement — already proven stronger ways ([Lit]/[Comp]) — and its value is
  the *method* (analytic, certificate-shaped), not a new truth at n = 2. The
  U₃ LP/SDP tier is where new truth could appear (19 ≤ R ≤ 23 window).
- LP weakness is a real possibility: large-length codes with concentrated dual
  spectra can have blunt LP bounds; G2's fallback number is legitimate output.
- Complexity conservation (§2.4) is a design constraint, not rhetoric: any
  step needing exact evaluation of the full dual enumerator is equivalent to
  the original classification and is disallowed as a "solution."
- Tier 2 numerics are environment-gated (no solver stack); delivering a
  formulation is honest scope.
- The knot program (plan-2) and this program touch where they should: ρ (§5)
  composes correctly across the operad, and the tower census (Step 14) feeds
  orbit asymptotics back to classification. Neither replaces the other:
  plan-2 discriminates algorithms; plan-3 bounds how many there are.

## 8. File plan

| file | content | status |
|---|---|---|
| `coset_macwilliams.py` | Step 11: identity verified on restricted universes; dual low-shell scans; d⊥ probes; Salié-collapse evidence | planned |
| `delsarte_lp.py` | Step 12: pure-python LP + rational a-posteriori certification; G1/G2/G3 gates | planned |
| `terry_form.md` | Step 13: Schrijver-tier SDP formulation, 16-group block reduction | planned (formulation-only) |
| `tower_meinardus.py` | Step 14: plethysm cycle indices, orbit GFs, Meinardus asymptotics | planned |
| `plan-3.md` | this plan | **done** |
| `theory.md` §9.11/§10 | fold §2.3 seed fact + §5 ρ-facts + Step-G outcomes | pending execution |
