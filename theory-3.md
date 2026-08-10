# The Cancellation Budget on a Word: Sign-Linearity, Co-Sliceability, and the Clean Locus

> **Scope and tags.** Unless noted, the chart is $n{=}2$, cap 2, over the
> 1,000-column universe $U_2$ of `gadget_universe.py`; words are subsets of
> columns. **[Exact]** denotes finite recomputation in `sign_budget.py`
> (leader system, minimizers, seed census) and in `explore_cancel.py` /
> `explore_signsolve.py` (overlap/bookkeeping structure); **[Comp]** denotes
> bounded sampled censuses (the atom-shift hunts, seeds fixed and reported);
> **[T]** denotes elementary proofs in the text; **[Open]** is flagged as
> such. Sampling is deterministic (`random.Random(0)`); sampled hunts are
> exhaustive over the ${+}$one-atom class and bounded elsewhere.

Relationship to prior docs: `theory.md` builds the model; `theory-2.md`
derives its reduction structure and treats signed lifts as a downstream gate
(its §9.4, §8 item 6). This document moves the sign layer *upstream of the
lift*: it shows that on an explicitly definable locus of words the signed
realization problem is a small GF(2)-linear one, measures the resulting
invariants on all four chart leaders, and records what the structure does and
does not buy for search. Plan-6 placement is collected in §6.

---

## 1. Executive summary

The 7 gadgets of a chart leader embed $\sum|\alpha||\beta|=20$ input-side
monomials ("corners"): the 8 goal products plus 12 that must die. At full
tensor level the 32 occurrences split as 8 goal cells (each covered once) and
24 junk occurrences over exactly 12 cells, each covered twice; those 12 cells
are the 12 edges of the wheel $W_7$ of `theory-2.md` §5–6 **[Exact]**. The
*(signed) sign system* of the leader has 36 entry variables, 20 cell
equations, rank 19, kernel dimension 17; its minimal Hamming weight — the
number of negative form entries, the **subtraction budget** — is exactly 6,
attained by exactly 2 of the $2^{17}$ signings **[Exact]**. In both
minimizers the seed carries 0 negative entries and each rim gadget carries
exactly 1, reproducing the $14{+}/6{-}$ corner split of
$\S3$ digit-for-digit.

The mechanism is verified, and it corrects the first-pass explanation in one
place: a rim gadget's junk star is 1-slice-coverable only through a slice
that also carries its goal pin, hence blocked; the realizer instead uses one
**pure-junk 2-cell slice flip** per rim gadget and lets the remaining
obligation of each gadget circulate around the rim 6-cycle (§4). The budget
is 6 rather than 12 because each used flip pays exactly two junk edges and
the rim cycle is even.

For search, the substrate fact is **[T]**: on **clean words** (goal cells
1-fold, junk cells 2-fold) the ±1-signability problem is GF(2)-linear, every
rational lift projects to a sign solution, and the remaining magnitude
conditions are log-linear — so **rational liftability of a clean word is
decidable in polynomial time**, and sign-infeasibility is a full
rational-unliftability certificate for that support (§2). The measured
obstructions to this program at $n{=}2$ are both negative-but-informative:
seed-level co-slice/pin signatures do **not** separate the completing 4-orbit
from a twin non-completing orbit (§5.1), and among 4,561 sampled clean
shifted words **zero** are sign-infeasible (§5.2) — at $n{=}2$ the layer's
observed power is budget-ordering, not feasibility-pruning. Whether
clean-but-unsignable words exist at all is **[Open]** (§5.2) and is the
gating question for $n{=}3$.

---

## 2. The sign system of a word, and when it is linear

Fix a word $W$ in a cap-2 chart $U_n$. Every form has support $\le2$, so a
signed realization has one free sign per form entry: variables
$\{x_{g,L,e}\in\mathbb F_2:\ g\in W,\ L\in\{A,B,C\},\
e\in\operatorname{supp}(\mathrm{leg}_L(g))\}$, $1\equiv$ negative. The sign
of gadget $g$ at cell $(a,b,c)$ factors as
$\operatorname{sgn}_g(a,b,c)=x_{g,A,a}+x_{g,B,b}+x_{g,C,c}\pmod 2$.

Per cell $p$ with cover multiset $\operatorname{cov}(p)$:

- **goal, 1-fold** $\{g\}$: $\operatorname{sgn}_g(p)=0$ (must be $+1$);
- **junk, 2-fold** $\{g,h\}$: $\operatorname{sgn}_g(p)+\operatorname{sgn}_h(p)=1$
  (opposite signs);
- **goal $k$-fold**, $k\ge3$: target sum $1$ — a nonlinear condition in
  log-signs for $k\ge3$ (for $k=3$, forbid the all-negative pattern);
- **junk $k$-fold**, $k\ge3$: sum $0$ — likewise nonlinear.

**Definition (clean word).** $W$ is *clean* if every goal
cell it touches is 1-fold and every junk cell it touches is 2-fold. (Parity
is already forced by the syndrome: clean removes only the multi-fold cells.)

**Theorem (sign-linearity on the clean locus) [T].**

1. On a clean word the ±1-signability condition is exactly the displayed
   GF(2)-linear system: per-word variables $\le 3|W|+\#\{\text{support-2
   legs}\}$, equations one per touched cell.
2. Any rational lift of the fixed word projects entrywise under
   $\operatorname{sgn}:\mathbb Q^\ast\to\{\pm1\}$ to a sign solution, because
   on 1-fold goal cells $q=1$ forces $\operatorname{sgn}q=+1$ and on 2-fold
   junk cells $q+q'=0$ forces opposite signs. Hence **sign-infeasibility
   implies the word has no rational lift at all** — a polytime
   $\mathbb Q$-unliftability certificate for that support.
3. Given signs, magnitudes decouple: writing
   $|\mathrm{coef}|=\exp(\ell)$, goal cells impose $\ell_a+\ell_b+\ell_c=0$
   and junk cells
   $\ell_a+\ell_b+\ell_c=\ell_{a'}+\ell_{b'}+\ell_{c'}$ — a second, rational,
   linear system, feasible iff consistent over $\mathbb R$ (rational
   solutions then exist). **Corollary: rational liftability of clean words is
   exactly decidable by two small linear systems** (signs, then magnitudes).
4. The **budget** $\beta(W):=\min$ Hamming weight of a sign solution is an
   invariant of the word (a minimum over its whole signing space); computing
   it is a coset-leader problem on the solution coset — the microscopic
   image of the master search problem, so the repo's decoding machinery
   applies (`isd_decode.py` scale is more than sufficient at these sizes).

**Scope guards.** Clean-linearity does not trivialize the lift problem:
**dirty** words (any multi-fold cell) keep genuine nonlinear sign/magnitude
coupling and are routed to `u3_lift.py`; dirtiness is a routing decision,
never evidence of unliftability. The budget counts negative *form entries*
of a best signing; it is not the addition count of the realized circuit
(the typed-PROP plumbing filtration of `gadget_prop.md`) and not the T1 wire
hull of `theory-2.md` §8 item 5; their exact relations are **[Open]**. The
budget is numbered per word; words in one chart orbit can a priori differ
(though the four leaders agree, §3).

---

## 3. The wheel, recomputed: six numbers and the two minimizers

All measurements below hold **identically for all four chart leaders**
(cell census, system size, rank, kernel dim, full sign-coset weight
enumerator) **[Exact]**. Cell census: 8 goal cells 1-fold, 12 junk cells
2-fold, no other coverage — the 12 junk cells are exactly the wheel edges of
`theory-2.md` §6 (hub degree 6, rim degree $3^6$), and no triple overlap
exists. The corner picture: 20 input-side corner incidences = 8 goal-aligned
+ 12 junk **[Exact]** (`explore_cancel.py`).

**Sign system** **[Exact]**: 36 entry variables ($=$ total form entries of
the word), 20 equations, rank 19, kernel 17 — of which the $2^{17}=131{,}072$
valid signings give the weight enumerator (low end)
$$\{6{:}2,\ 7{:}12,\ 8{:}90,\ 9{:}304,\ 10{:}678,\ 11{:}1428,\ 12{:}2718\}.$$
Hence the budget is $\beta=6$, attained by exactly **2 minimizers**. In both
minimizers the seed (incidence-2 gadget) carries **0** negative entries and
each of the six rim gadgets carries exactly **1**, yielding the corner split
(squares $222,221,221$: $4{+}2{+}2$ plus, $0{+}2{+}2$ minus; triangles:
$6{+}/2{-}$) **[Exact]**. Note: per-gadget split is *not* the weight-6
definition — it is a property the two minimizers happen to share; the
enumerator shows signing diversity grows fast above the floor.

**The two minimizers are not a global gauge.** Their XOR is a specific
weight-12 kernel word supported on exactly the 12 negative-entry slots of the
two minimizers combined; it moves the minus-carrying leg of every rim gadget
to a different leg (per-gadget leg assignment cycles, with entry
transpositions; full support printed by `sign_budget.py`). A genuine "global
tensor negation" is impossible: flipping every gadget sign would violate the
goal pins. The verified statement is a disjoint weight-$(6{,}6)$ pair inside
the 17-dimensional kernel **[Exact]**; its group-theoretic reading (factor
cycling $\sim$ dihedral factor symmetry or central-inversion involution of
`theory-2.md` §5) is **[Open, cheap]**.

## 4. Mechanism: pin-blocking, pure slices, and rim circulation

The one structural correction to the first-pass story ("each rim gadget's
three overlaps are co-sliceable, so one subtraction kills all three")
emerges from the per-slice census **[Exact]**. For a gadget $g$ and leg $L$,
split $L$'s slices into $(j{:}\#\text{junk cells},\, g{:}\#\text{goal cells})$.
For every leader:

- **Seed** (profile 222): all six slices are $(3j{+}1g)$ — its star covering
  number is $\kappa=2$, *and* every junk-bearing slice is **pin-blocked**
  (contains a goal cell). No entry flip of the seed pays junk without
  breaking a pin; the seed contributes 0 flips and exports all six
  obligations.
- **Rim gadget** (profiles 122/212/221): per the two longer legs, slices are
  $(2j{+}0g)$ and $(1j{+}1g)$; per the singleton-prime leg, one slice
  $(3j{+}1g)$. The star *is* 1-slice-coverable ($\kappa=1$) — but only via
  the blocked $(3j{+}1g)$ slice, which the goal pin forbids. The realizer
  uses one **pure $(2j{+}0g)$ slice flip** ($=$ the gadget's unique negative
  entry), paying exactly 2 of its 3 junk edges; the third edge is paid by
  the rim neighbor's flip.

So: $6=12/2$ because each used flip kills exactly two junk edges, the
single-flip triple-kill exists topologically but is pin-forbidden on every
gadget, and the six transferred single obligations form precisely the rim
6-cycle — even length being the consistency condition for the closed chain
of transfers (odd would be sign-frustrated; §5.2). The six used flip slots
are one distinguished diagonal entry per leg side, each of
$\{A_{11},A_{22},B_{11},B_{22},C_{11},C_{22}\}$ hit exactly once across the
rim **[Exact]**, matching the antipodal mirror pairs of `theory-2.md` §5.

This refines, not replaces, the co-sliceability thesis:
**co-sliceability is the amortization capacity; pin-blocking is the
constraint; the budget is their fixed-point on the overlap graph.** The raw
ratio statistic is $\#$junk-edges $\div$ budget $= 12/6 = 2.00$.

## 5. Two measured negatives that delimit the approach

### 5.1 Seed-level L2 does not separate completing seeds **[Exact]**

Census of the 64 seeds by star profile (per $G16$-orbit; signature =
(profile, per-leg (distinct junk slices, blocked slices), $\kappa$,
pure-junk-flip-exists)) gives:

| orbit size | profile | signature summary | completing? |
|---|---|---|---|
| 4 | 222 | $(2{,}2{,}2)$ distinct, all blocked, $\kappa{=}2$, no pure flip | **yes** |
| 4 | 222 | *identical signature* | no |
| 8 | 222 | $(2{,}2{,}2)$, all blocked | no |
| 4+8+8 | 222 | one leg $(2{,}1)$: pure flip exists | no |
| 8 | 122 | $\kappa{=}1$, blocked | no |
| 4 | 221 | $\kappa{=}1$, blocked | no |

The completing orbit's signature coincides with another four-element orbit:
**the star/co-slice data of a seed alone cannot identify completability**;
the other 60 seeds die upstream (no GF(2) completion exists at all) before
any sign question arises. Consequence: L2-type predicates are word-level
tools (roles within an assembled overlap graph), not per-column filters —
consistent with the plan-6 rule that heuristics must not pretend to
partition the space.

### 5.2 Frustration census: zero infeasible clean words found **[Comp]**

Atoms (`theory-2.md` §7.1: 3,000 weight-3) shift a leader to another
GF(2)-valid word; shifted words were classified clean/dirty and clean ones
sign-solved:

| sample | distinct words | clean | sign-infeasible | budget $(k{\le}20)$ |
|---|---|---|---|---|
| leader $\oplus$ one atom (exhaustive) | 12,000 | 2,184 (18.2%) | 0 | $6: 96/96$ |
| leader $\oplus$ two atoms (20k sampled pairs) | 79,784 | 2,060 (2.6%) | 0 | — |
| leader0 $\oplus$ 2–5 atoms (40k samples) | 39,990 | 317 (0.8%) | 0 | — |

No clean word was sign-infeasible; budgets where computable are all 6. The
clean locus is thin and thins as words move away from leaders (multi-fold
cells accumulate). Sampled, near-leader, one chart — so **[Open]**, but it
motivates: **Conjecture: in $U_2$, every clean GF(2)-presentation word is
±1-signable.** A proof should exploit cap-2 box-intersection shapes
($\omega\in\{1,2,4\}$) never forming an odd sign-dependency; note `theory-2.md`
§9.4 (all 34,500 atoms lift signfully) is consistent evidence, not a proof.
If the conjecture holds, $n{=}2$ signability adds *no* pruning beyond what
budget-ordering gives; the decisive domain is $n{=}3$, where frustrated
cycles have room to form (§7, E3).

## 6. The corrected constraint ladder and plan-6 placement

(Integrated refinement of the L0–L4 proposal; the correction is the
insertion of L3.5 and the demotion of L2 to scoring.)

| layer | content | information needed | placement (plan-6) |
|---|---|---|---|
| L0 | parity: syndrome $Hx=\Phi$ | — | existing decoder |
| L1 | multiplicities: goal 1-fold, junk 2-fold (clean test) | incidence | Phase 3: incremental coverage bookkeeping during completion |
| L2 | slice structure: $\kappa$, blocked slices, pure slices, amortization estimates | incidence | Phase 2 column/branch annotations; **scoring only** (§5.1) |
| L3 | sign system: GF(2)-linear feasibility + budget $\beta$ | log-signs | Phase 4 gate for clean words; infeasible $\Rightarrow$ rational-unliftable certificate (Phase 5 rung-2 material) |
| L3.5 | magnitude system: log-linear over $\mathbb Q$ | signs given | Phase 4 completion for clean words (decides rational liftability exactly) |
| L4 | realized linear cost of a fixed presentation (T1 Hankel/Kalman hull; PROP plumbing) | integer/rational | deferred, off critical path (theory-2 §8 item 5) |

Routing rule: clean $\to$ L3/L3.5 (polytime); dirty $\to$ `u3_lift.py`
(general solver) — never rejection by dirtiness. Phase 5 gains a new
certificate species: *support with clean multiplicities and inconsistent
sign system* = support provably without rational lift, witness = explicit
GF(2) dependency with odd right-hand side.

## 7. Program (ordered experiments; mirrors and sharpens the original list)

- **E1 (calibration, done here):** all four leaders: budget 6, 2 minimizers,
  clean pairwise structure — reproduce via `python3 sign_budget.py`.
- **E2 ($n{=}3$ statics):** classify $N_2$-columns (17,685) by goal-pair
  geometry; for each type compute star anatomy (κ, blocked/pure slices,
  flip-capacity per leg). Purely combinatorial, one pass over the $U_3$
  dictionary.
- **E3 (frustration hunt, the decisive one):** search $n{=}3$ families —
  the rank-26 Strassen-corner/naive-fringe witness, its atom shifts, and
  structured words from the tight-branch compiler — for the first
  clean-but-unsignable word. Outcome decides whether L3-infeasibility is a
  real sieve or whether a general "clean $\Rightarrow$ signable" theorem
  should be attempted (start: prove or refute in $U_2$), §5.2.
- **E4 (histogram annotation):** for the 23,023,000 tight rank-23
  histograms, the clean subclass needs junk edges $E=(\sum\mathrm{mask}-27)/2$
  realized 2-fold; budget lower bounds $E/4\le\beta$ (cap-2 slices kill
  $\le4$ cells) and pin-avoidance variants are analytic — annotate before
  any search, discard never-cleanable branches.
- **E5 (budget landscape):** is $\beta$ conserved $\equiv6$ on the clean
  connected neighborhood of leaders (the 96/96 observation), or do
  high-$\beta$ pockets exist? Sample deeper balls; a varying $\beta$ gives
  the first *signed* ordering signal for the decoder, one the incidence
  structure cannot see.

## 8. Claim table

| # | statement | status |
|---|---|---|
| 1 | leader cell census: 8 goal 1-fold, 12 junk 2-fold, no triple overlaps; 12 junk cells $=$ $W_7$ edges; 20 corners $=8+12$ | [Exact] |
| 2 | sign system: 36 vars, 20 rows, rank 19, kernel 17; identical across all four leaders, including the full sign-coset weight enumerator | [Exact] |
| 3 | budget $\beta=6$; exactly 2 minimizers; both: seed 0 negatives, rim 1 each; corner split $14{+}/6{-}$; enumerator low end $\{6{:}2,7{:}12,8{:}90,9{:}304,10{:}678,11{:}1428,12{:}2718\}$ | [Exact] |
| 4 | the 2 minimizers differ by a listed weight-12 kernel word cycling the minus-carrying leg per rim gadget; no global tensor negation exists (goal pins) | [Exact] |
| 5 | star anatomy: seed $\kappa{=}2$, all slices $(3j{+}1g)$ fully pin-blocked; rim $\kappa{=}1$ only via its blocked slice, realized via one pure $(2j{+}0g)$ flip each; six flip slots cover $\{A_{11},A_{22},B_{11},B_{22},C_{11},C_{22}\}$ once each; transferred obligations form the rim 6-cycle | [Exact] |
| 6 | on clean words signability is GF(2)-linear; sign-infeasibility $\Rightarrow$ no rational lift of the support; magnitudes are a second (rational, log-linear) system; hence rational liftability of clean words is polytime-decidable; $\beta$ is a word invariant and a micro coset-leader weight | [T] |
| 7 | seed-only star/pin signature of the completing 4-orbit equals that of a non-completing one: L2 does not separate seeds per column | [Exact] (negative) |
| 8 | shifted-word census (131,774 distinct, $\le{}$2–5 atoms): clean fractions 18.2%/2.6%/0.8%; sign-infeasible clean words found: 0/4,561; computable budgets all 6 (96/96) | [Comp, bounded] |
| 9 | conjecture: clean $\Rightarrow$ signable in $U_2$; decisive test domain is $n{=}3$ | [Open] |
| 10 | L0/L1/L2/L3/L3.5/L4 ladder with routing rule dirty$\to$u3_lift; L2 demoted to scoring; L3-inconsistency = new Phase-5 certificate species | [T + placement] |

Cross-file anchors: `sign_budget.py` (all §3/§4/§5 numbers),
`explore_cancel.py`, `explore_signsolve.py` (bookkeeping and overlap
structure), `gadget_universe.py`, `theory2_exact.py`, `gadget_isotropy.py`
(chart, leaders, atoms, orbits), `u3_lift.py` (dirty-word route),
`isd_decode.py` (micro coset-leader tooling), `theory-2.md` §§5–7, 9.4,
`plan-6.md` Phases 2–5.
