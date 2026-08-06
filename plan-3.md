# Plan 3 — The Rademacher Program: Coset Enumeration by Duality

Working plan, consolidated from the HR/Rademacher brainstorm (discussion
following plan-2), reshaped by the executed Step 8 (`laderman_link.py`,
plan-2), and **corrected by the pre-execution mathematical review** described
below. House conventions unchanged: **[Comp]** machine-verified in this
directory, **[Lit]** known result, **[Open]** not known / not yet computed.

Status of the inherited pieces:

| piece | source | status |
|---|---|---|
| stationary rarity bound | `mixing_bound.py`: uniform coset weight ≈ 500 empirically; support-counting bound on measure of {wt ≤ 7} has reciprocal log₂ ≈878.558895, hence measure ≤ 2⁻⁸⁷⁸ conservatively | bound **[Comp]**; sampled shape empirical |
| exact (Rademacher) series | coset MacWilliams identity — classical | **[Lit]**, instantiated here §2 |
| Kloosterman/syndrome character sums | goal isotropy (16-element group, de Groote shadow) | **[Comp]** group; collapse **[Open]** |
| coordinate-support-one dual family | 64 coordinate checks all have weight 64 = 4³; completeness as a weight shell is not known | family **[Comp]** `coset_macwilliams.py`; shell completeness **[Open]** (§2.3) |
| certificate tier (LP/SDP) | Delsarte-inspired outer LP; origin-rooted Boolean moment hierarchy | outer LP is underdetermined beyond r=1 **[Comp negative]**; moment formulation/checks **[Comp]**; numerical SDP/rank certificate **[Open]** |
| invented-here extras | linking rate ρ (§5), parity splits (Tier 3) | **[Comp]** seed facts |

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
2. **So the next classification attempt shifts from search to certificates.** The
   Rademacher move — *count without enumerating* — is the correct next tool:
   the coset weight distribution is the object (its first nonzero coefficient
   is the rank; its coefficients count solutions by weight, though they do not
   classify isotropy orbits), and the entire
   exact Fourier/MacWilliams identity for coset weight distributions is
   classical and has the same discrete transform anatomy. The Rademacher
   language in this plan is an organising analogy, not a claim that ordinary
   Delsarte or Schrijver bounds automatically solve a fixed affine-coset
   distance problem.

Secondary inputs from Step 8 baked into this plan:

- The rank-26 block instance shows the linking package is a **semiring
  character of algorithms**: block-diagonal under ⊕ (det multiplies, rank
  adds) and Kronecker-multiplicative under ⊗ (§5 quantifies: ρ = log det / r
  is exactly Kronecker-additive). The corresponding finite product actions are
  the input to the tower census (Step 14); asymptotics require further proof.
- The plan-2 gate (Laderman-23 face graph) stays **[Open]**. Plan-3 tests
  whether certified bounds are possible without transcribing the 23 forms;
  no n=3 bound is promised before an exact certificate passes verification.

---

## 2. The central identity (Rademacher's series, Hamming-scheme edition)

### 2.1 Statement

Let U be a gadget universe of length N, ε the GF(2) expansion, S = ker ε,
and x₀ the nonzero naive incidence vector with goal syndrome Φ = ε(x₀). The
goal coset C = x₀ + S has weight distribution
$a_w=|\{x\in C:\operatorname{wt}(x)=w\}|$. Put
$d=\operatorname{rank}(\operatorname{im}\varepsilon)$. Then the canonical
row-code form of the identity is

$$
a_w \;=\; \frac{1}{2^d}\sum_{y\in S^\perp}
(-1)^{x_0\cdot y}\,K_w\big(\operatorname{wt}(y)\big).
$$

where $K_w(m) = \sum_j (-1)^j \binom{m}{j}\binom{N-m}{w-j}$ is the Krawtchouk
polynomial (the kernel $[z^w](1+z)^{N-m}(1-z)^m$), and
$S^\perp=\operatorname{im}\varepsilon^*$ is a d-dimensional row code in
$\mathbb F_2^N$. After choosing independent syndrome coordinates, one may
write $y=\bar\varepsilon^*u$, $u\in\mathbb F_2^d$, and replace the sign by
$(-1)^{u\cdot\bar\Phi}$. In U₂, d = 64; in the full-span U₃ universes,
d = 729.

Because Φ is nonzero, zero is not in C. Thus
$a_0=0$ and $\sum_w a_w=|C|=2^{N-d}$; $a_0=1$ is the normalization of a
linear-code weight/distance distribution and must not be imported here.

Every element of the anatomy of the Rademacher proof is present:

| Rademacher (1937) | this stack |
|---|---|
| Fourier coefficient of 1/η | coefficient a_w of the coset enumerator |
| singularities at roots of unity, organised by Farey denominator k | dual shells, organised by dual weight m(u) |
| modular S-transformation | MacWilliams involution $z \mapsto \frac{1+z}{1-z}$ type |
| Kloosterman sum A_k(n) (η-multiplier phases) | character shell sum $\sum_{u:\,m(u)=m} (-1)^{u\cdot\Phi}$ |
| Bessel/sinh kernel | Krawtchouk polynomial K_w(m) |
| Hardy–Ramanujan leading saddle | u = 0 term: $2^{-d}\binom{N}{w}$ — related to, but distinct from, the support-counting bound in `mixing_bound.py` (§3) |
| truncation to k ≤ k₀ | a proposed outer LP (Step 12); origin-rooted moment SDP (Step 13) |
| modular curve / multiplier system | Hamming scheme H(N, 2) / goal isotropy |
| saddle asymptotics of Bessel kernels | Plancherel–Rotach asymptotics of Krawtchouk polynomials [Lit] |

### 2.2 The U₂ calibration already in the data

The u=0 contribution at w=7 is 2⁻⁶⁴·C(1000, 7) ≈ **0.010532**. Existing code
enumerates **4 tight-cover** weight-7 solutions **[Comp]**, not the full
coefficient a₇: `uniform_search.py` explicitly leaves non-tight multiple-cover
solutions outside its enumeration. Thus the comparison is a useful scale
calibration, but it is not yet an exact measurement of the nonzero-character
correction to a₇.

### 2.3 Coordinate-support-one dual family **[Comp]**

For u = e_cell (single tensor coordinate), m(u) counts gadgets whose box
covers that cell = (forms per side containing a given entry)³: 4³=64 in U₂.
`coset_macwilliams.py` machine-checks all 64 words. The sign
(−1)^{u·Φ} = −1 exactly on the 8 goal cells, so the contribution from this
explicitly restricted family is

$$
\sum_{|u|=1} (-1)^{u\cdot\Phi} K_w(64) = \big(56 - 8\big)\, K_w(64) = 48\, K_w(64),
$$

This is a restricted-family cancellation, not the complete dual-weight-64
shell: dense u may have the same output weight m(u), and completeness or
minimality has not been proved. The sign itself is tautologically determined
by u·Φ. The nontrivial **[Open]** question is instead whether m(u) and the
signed aggregate over complete goal-isotropy orbits admit a closed form.

### 2.4 Complexity conservation (the honesty clause)

Rademacher's series does not make partition counting cheap: it reorganises the
hardness into exponential sums with symmetry. Identically here: the exact sum
runs over 2⁶⁴ (U₂) / 2⁷²⁹ (U₃) dual words; m(u) itself = #gadgets with odd
box-parity, an evaluation-code weight. The two levers pursued here are
**(i) a rigorously outer relaxation**, whose exact optimum can bound a
coefficient, and **(ii) proved symmetry reduction**. Partial Fourier samples
alone are neither lever: they become lower bounds on positive/negative
character counts, not exact shell sums.

---

## 3. What the leading term and stationary bound say

Two related estimates must not be conflated. The normalized u=0 contribution
to cumulative weight ≤r is $2^{-N}\sum_{w\le r}\binom Nw$. In contrast,
`mixing_bound.py` proves the support-counting upper bound

$$
\Pr_{x\sim\mathrm{Unif}(C)}[\operatorname{wt}(x)\le r]
\le 2^{d-N}\sum_{w\le r}\binom Nw,
$$

which is $2^d$ times the normalized u=0 term. At r=7 its reciprocal has
log₂ ≈878.558895, so the probability is at most 2⁻⁸⁷⁸ conservatively. Kac's
recurrence formula therefore gives a mean return interval of at least 2⁸⁷⁸
between visits when conditioned on a stationary visit to the set;
it does not by itself lower-bound first-hitting time from an arbitrary or even
unconditioned stationary start. Samples have weight near N/2=500. Together
these facts explain why uniform coset sampling misses the lower tail, but they
are not a theorem about every sampler or about hitting time from the specific
naive start. This plan tests whether a sound relaxation can bound that lower
tail without enumerating it.

---

## 4. Tier structure

- **Tier 0 — exact identity** (§2): instantiated and probed **[Comp]**; its *direct*
  evaluation requires all $2^d$ row-code characters (2⁶⁴ in U₂ and 2⁷²⁹ in
  U₃), so it is infeasible here without a proved reduction. Value: exact
  bookkeeping and the completed toy/sparse-input probes (Step 11).
- **Tier 1 — Delsarte-inspired outer LP** (Step 12): introduce complete but
  unknown positive/negative character counts $P_m,N_m$ at each dual output
  weight. Observed sparse-u characters give only lower bounds on these counts.
  Exact normalization, the Krawtchouk transform, and $a_w\ge0$ define an outer
  relaxation containing the true distribution. Maximizing
  $\sum_{w<r}a_w$ can certify a lower bound only if an exact rational dual
  witness proves an optimum below 1 (the true sum is integral). Equivalently,
  an exact Farkas witness may refute the added constraint
  $\sum_{w<r}a_w\ge1$. The executed relaxation is underdetermined for every
  r≥2, including r=7, by an exact primal counter-witness **[Comp negative]**.
- **Tier 2 — origin-rooted moment SDP** (Step 13): ordinary Schrijver SDP
  controls pairwise distances internal to a code, whereas this problem asks
  for distance from a distinguished external origin to a fixed affine coset.
  The deliverable must therefore derive a two-code/origin-rooted or Lasserre
  formulation of $\varepsilon x=\Phi$ before applying the 16-element
  stabilizer. **Environment-gated**: no numerical solver is available;
  formulation only, and block sizes only when derived without huge orbit
  enumeration.
- **Tier 3 — refinement cuts from this repo's own data.** (a) *Parity split*
  **[Comp-provided]**: at odd n, any algorithm needs an odd number of
  odd-weight (singleton) gadgets (theory.md sufficiency scan) — feed as a
  column-class split in a *complete weight enumerator* (multivariable
  MacWilliams [Lit]); (b) profile splits by support type (1,1,1)/(2,1,1)/… —
  the "Farey denominators" of this theory, refining the shells the LP sees.
- **Tier 4 — finite tower census** (Step 14): tensor gadgets live in a product
  action on $U^k$, not the ordinary imprimitive action on k disjoint copies of
  U. Exact k=1,2,3 cycle data and bounded-weight subset-orbit counts are the
  first deliverable. Meinardus/Hayman asymptotics are conditional on first
  deriving an infinite-level generating function and proving the theorem's
  analytic hypotheses; three finite levels cannot establish them.
- **Tier 5 — speculative registrations** (Step 15): ℤ₄ signed-lift hull /
  Gleason-type ring constraints; orbit-sum collapse conjecture (§2.3).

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

**Mandatory review gate.** Execute one step at a time. After its tests pass,
obtain an independent mathematical/certificate review and an independent
code/test/performance/integration review. Address blocking findings and
re-review material corrections before beginning the next step. A step may
close with a rigorously documented negative result when both reviewers agree
that the proposed positive deliverable is unsound or underdetermined. The same
gate applies to this corrected plan before Step 11 and to final integration.

### Step 11 — identity probes on restricted universes `coset_macwilliams.py` **DONE [Comp]**

The 2⁶⁴ dual sum is infeasible in U₂-proper; make it feasible by *design*:

1. **Universes with small dual dimension.** Choose at least three deterministic
   sub-universes U′ ⊂ U₂ with a reachable nonzero target $\Phi'=\varepsilon x_0$
   and nontrivial kernel. Enumerate the $2^{|U'|-d}$ primal coset elements and
   the $2^d$ *distinct row-code characters* (not redundant ambient tensor
   coordinates). Acceptance: exact equality of every enumerator coefficient
   on all three cases, including $a_0=0$ and the normalization in §2.1.
2. **Partial sparse-character scan of U₂.** Scan every tensor-coordinate u of
   input support 1, 2, or 3: $\binom{64}{1}+\binom{64}{2}+\binom{64}{3}=43,744$
   characters. Record m(u), sign, and observed positive/negative counts by m.
   These are samples selected by input support, not complete output-weight
   shells. Their only unconditional LP use is as lower bounds
   $P_m\ge P_m^{obs}$, $N_m\ge N_m^{obs}$. Probe whether m and signed sums are
   constant or structured on explicitly computed goal-isotropy orbits; do not
   present the tautological sign $(-1)^{u\cdot\Phi}$ as a conjecture.
3. **d⊥ estimation** **[Open-facing]**: minimum dual weight in U₂ (≤ 64 by the
   coordinate checks). The partial sparse-input scan gives upper bounds; a true minimum is
   bounded-weight decoding on the dual (complexity conservation §2.4) — report
   what is found, no over-claim.

### Step 12 — fixed-coset outer LP audit `delsarte_lp.py` **DONE [Comp negative]**

Derivation is a gate before solver implementation. Let $P_m$ and $N_m$ be the
numbers of y in $S^\perp$ of weight m with sign +1 and -1; the LP may relax
these integral counts to nonnegative rationals. The true data obey

$$
a_w=2^{-d}\sum_m(P_m-N_m)K_w(m),\quad
P_m,N_m\ge0,\quad P_0=1,\ N_0=0,\quad
\sum_m(P_m+N_m)=2^d,\quad \sum_m(P_m-N_m)=0,
$$

where the last equality is $a_0=0$, equivalently the balance of the nontrivial
sign character. Also $a_w\ge0$ and $\sum_w a_w=2^{N-d}$. Step 11 supplies
lower bounds on selected $P_m,N_m$, never equality unless completeness is
proved. Any additional linear constraint must be proved to hold for the true
row code.

1. Validate the proposed outer relaxation against every exactly enumerated
   Step 11 toy. Tests must show that each true toy distribution is feasible
   and that every certified r is sound (r is no greater than the directly
   enumerated toy minimum); the relaxation need not be tight.
2. For trial r, maximize $L_r=\sum_{w<r}a_w$. Since the true $L_r$ is a
   nonnegative integer, an **exact rational upper bound below 1** certifies
   $L_r=0$. The equivalent route adds $L_r\ge1$ and supplies an exact Farkas
   infeasibility witness. Simply imposing $a_w=0$ and finding feasibility says
   nothing about the actual coset minimum.
3. Numerical navigation, if implemented, must use scaled Krawtchouk
   coordinates and small-instance primal/dual regressions. A standalone exact
   `Fraction` verifier—not rationalisation by proximity alone—must accept
   primal feasible points, dual upper-bound witnesses, and Farkas witnesses.
   Regression tests must also perturb each accepted witness type and confirm
   rejection of the invalid result.
4. Gates: G1 attempts r=7 in U₂. A threshold is proved underdetermined by this
   relaxation only when the exact verifier accepts a primal feasible point
   with $L_r\ge1$. Record the strongest *found* certified r by default; call it
   the strongest certified by the relaxation only when an exact primal witness
   also proves $L_{r+1}\ge1$. If neither witness is found, report only
   "unresolved by this implementation." U₃ is deferred unless a separate
   reviewed aggregation makes its 91,125 (cap 2) or 16,581,375 (cap 4)
   columns realistic. No LP–SDP gap is claimed without two valid bounds.

**Executed outcome.** The standalone exact verifier accepts the true spectra
of all three Step-11 toys and valid primal/dual/Farkas fixtures, while rejecting
perturbed fixtures even under `python -O`. For U₂, an exact feasible relaxed
spectrum uses balanced observed padding H=30,912 and paired signed mass
M=2⁶³−30,913 at output weights 150/850. It has all 501 even coefficients zero,
all 500 odd coefficients positive, and $a_1>1$. Hence the relaxation certifies
only the tautological r=1 bound and is underdetermined for every r≥2, including
G1's r=7. G1 fails **[Comp]** by primal counter-witness; U₃ remains deferred.

### Step 13 — origin-rooted moment formulation `terry_form.md` **DONE [Comp formulation]**

Derive a distinguished-origin moment relaxation for Boolean incidence vectors
$x\in\{0,1\}^N$ satisfying the syndrome equations $\varepsilon x=\Phi$ (for
example, a two-code or Lasserre polynomial formulation with parity constraints).
State the moment matrices and prove why they are PSD for every feasible x
before averaging under the 16-element goal stabilizer. Ordinary code
pairwise-distance data are insufficient because translating a coset preserves
its internal distances but changes its distance from zero.

Deliverable: a rigorous formulation and its symmetry action. Block/orbit sizes
are included only where Burnside or representation calculations avoid naive
enumeration of $1000^3$ ordered triples; a small hand-solvable corner is
optional. If the PSD or reduction derivation does not close, `terry_form.md`
must instead identify the exact research blocker. No numerics claimed. **[Open]**

**Executed outcome.** A six-bit carry lift per tensor check converts the parity
system into 64 linear equations on 1,384 Boolean variables. The Boolean
Lasserre hierarchy, PSD/lower-bound proof, and stabilizer averaging are
derived in `terry_form.md`. `terry_form_check.py` verifies the lift, row action,
and level-1 Burnside data: $M_1$ is 1,385×1,385 and the degree-0/1/2 moment
orbits number 1/118/61,386. Irreducible PSD blocks, numerics, and rank bounds
remain **[Open]** exactly as scoped.

### Step 14 — exact finite product-action tower census `tower_meinardus.py` **DONE [Comp]**

1. Extract the 16-element U₂ goal-isotropy builder from the import-time script
   path into an import-safe, side-effect-free `gadget_isotropy.py`; importing
   it must emit no output and run no census. Self-tests require $|G|=16$,
   closure, identity, bijectivity on all 1000 columns, preservation of the goal
   syndrome, and invariance of the 448 goal-covering columns.
2. Use both fixed G-invariant base domains from `orbit_census.py`: all 1000 U₂
   columns and the 448 goal-covering columns. For k=1,2,3, define the product
   action explicitly by
   $$
   ((g_1,\ldots,g_k),\sigma)\cdot(u_1,\ldots,u_k)_i
     = g_i\bigl(u_{\sigma^{-1}(i)}\bigr).
   $$
   This is not the usual imprimitive action on k disjoint copies. Compute its
   cycle data symbolically from base-permutation cycle data; never materialize
   $|U|^k$ points.
3. For each domain and k, compute exact arbitrary-subset orbit generating
   functions truncated at the nontrivial fixed cutoff $w_0=14$. Verify both
   k=1 tables exactly against `orbit_census.py`, and verify the product-action
   cycle formula on small synthetic groups/domains by explicit brute force.
   These counts are not valid-algorithm counts unless a syndrome constraint is
   added.
4. A tower asymptotic is attempted only after deriving an infinite-level
   generating function or Dirichlet series and proving all hypotheses of a
   cited theorem. Numerical agreement at k≤3 is not such a proof. Otherwise
   deliver only the exact finite census and clearly labelled exploratory growth.

**Executed outcome.** `gadget_isotropy.py` is the shared import-safe group
interface; `orbit_census.py` now consumes it. `tower_meinardus.py` computes the
full exact cycle-index multiplicity data and arbitrary-subset orbit GFs through
$w_0=14$ for k=1,2,3 on both fixed domains. The point-orbit counts (w=1) are
82/3,403/95,284 for the 1000-column tower and 36/666/8,436 for the
448-column tower. Both k=1 tables match `orbit_census.py`; C₂ and nonabelian S₃
fixtures independently verify the product-action cycle formula. These finite
tables are **[Comp]**. Syndrome-valid tower counts, an infinite-level GF, and
Meinardus/Hayman asymptotics remain **[Open]** and were not claimed.

### Step 15 — registrations (no code committed)

- **Orbit-sum collapse conjecture** (§2.3): m(u) and complete signed sums over
  specified goal-isotropy orbits factor/evaluate in closed form in U₂. Step 11
  can test the sparse-input part but cannot settle unscanned complete shells.
- **ℤ₄ hull**: signed masks have entries {0, ±1}; whether a ℤ₄-linear hull of
  the signed gadget code supports symmetrized-enumerator duality with modular
  (Gleason-type) constraints. **[Open]**, one paragraph of theory.md if
  anything survives contact.
- **Laderman-23 face graph**: unchanged from plan-2 — **[Open]**, independent
  of this plan; plan-3 does not need it.

---

## 7. Mandatory closeout and integration gate

After Steps 11–14 have individually passed both reviews:

1. Reconcile their measured outcomes in `theory.md` and in this plan's status
   and file tables. Preserve **[Comp]**, **[Lit]**, and **[Open]** literally:
   partial scans, relaxed optima, exploratory growth, and unclosed formulations
   do not become **[Comp]** claims.
2. From a clean Python 3.14 standard-library environment run, at minimum,
   `python -m py_compile *.py`, `python coset_macwilliams.py`, every delivered
   Step 12 self-test/verifier command, `python terry_form_check.py`,
   `python tower_meinardus.py`, and the
   level-1 comparison with `python orbit_census.py`. Record any intentionally
   unavailable Step 12/13 numerical command as such rather than skipping an
   implemented checker.
3. Obtain one final independent mathematical/certificate review and one final
   code/test/performance/integration review. Address and re-review all material
   findings. The program is complete only when both approve with no unresolved
   correctness blocker.

**Executed closeout.** Python 3.14.6 standard-library integration passed for
all delivered executables in both normal and `-O` modes; `py_compile`, import
safety, frozen level-1 comparisons, exact certificate rejection tests, and
`git diff --check` also passed. The final independent mathematical/certificate
and code/test/performance/integration reviews both approve with no unresolved
blocker **[Comp]**. Their audit corrected two inherited numerical displays:
$2^{-64}\binom{1000}{7}\approx0.010532$, and direction-safe one-sided bounds
$t_{\mathrm{relax}}\ge1150/9$ and recurrence exponents 878/826/781.

---

## 8. Scope and non-claims

- **All statements are inside the GF(2), support-capped universe** unless
  tagged [Lit]. Step 12 did not certify r≥7: its U₂ outer relaxation is
  underdetermined beyond the tautological r=1 bound **[Comp negative]**. No U₃
  result follows; extension is deferred until a stronger aggregation is proved.
- The outer LP is vacuous beyond r=1 because sparse-character observations
  leave most $P_m,N_m$ unknown. This negative result concerns only the
  relaxation; it is not evidence that the actual lower bound fails.
- Complexity conservation (§2.4) is a design constraint, not rhetoric: any
  direct full-dual evaluation needs $2^d$ characters and is infeasible at
  d=64 or 729 in this environment. No stronger complexity equivalence is
  claimed without a reduction.
- Tier 2 numerics are environment-gated (no solver stack). Even a formulation
  counts as delivered only after the distinguished-origin PSD derivation closes;
  otherwise the honest deliverable is a precise blocker note.
- The knot program (plan-2) and this program touch through the composition law
  for ρ (§5) and the finite tower action. An asymptotic census or a count of
  valid algorithms remains **[Open]**; the arbitrary-subset census alone does
  not supply either.

## 9. File plan

| file | content | status |
|---|---|---|
| `coset_macwilliams.py` | Step 11: three exact toy identities; all 43,744 partial sparse characters; 2,834 isotropy orbits; d⊥≤64 only | **done [Comp]; math + engineering reviews approved** |
| `gadget_isotropy.py` | import-safe, verified 16-element U₂ gadget/tensor action; shared by Steps 11/14 and `orbit_census.py` | **done and integrated [Comp]** |
| `delsarte_lp.py` | Step 12: exact primal/dual/Farkas verifier; toys pass; U₂ counter-witness proves relaxation underdetermined for every r≥2 | **done [Comp negative]; math + engineering reviews approved** |
| `terry_form.md` | Step 13: carry-lifted origin-rooted Boolean moment hierarchy; PSD and stabilizer proofs; exact scope boundary | **done [Comp formulation]; math + engineering reviews approved** |
| `terry_form_check.py` | exact carry equivalence, row-action, cycle-profile, and level-1 orbit checks | **done [Comp]** |
| `tower_meinardus.py` | Step 14: exact product-action cycle indices and arbitrary-subset GFs, both domains, k=1..3, w≤14; small brute fixtures | **done [Comp]; math + engineering reviews approved** |
| `orbit_census.py` | level-1 census, now using the shared import-safe isotropy interface | **refactored; outputs preserved [Comp]** |
| `plan-3.md` | this review-corrected plan | **done; Phase-0 math + engineering reviews approved** |
| `theory.md` §9.11/§10 | fold §2.3 seed fact + §5 ρ-facts + Steps 11–14 outcomes | **done; final math + engineering reviews approved** |
