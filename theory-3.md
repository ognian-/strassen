# The Cancellation Budget on a Word: Sign-Linearity, Co-Sliceability, and the Clean Locus

> **Scope and tags.** Unless noted, the chart is $n{=}2$, cap 2, over the
> 1,000-column universe $U_2$ of `gadget_universe.py`; words are subsets of
> columns. **[Exact]** denotes finite recomputation in `sign_budget.py`
> (leader system, minimizers, seed census) and in `explore_cancel.py` /
> `explore_signsolve.py` (overlap/bookkeeping structure); **[Comp]** denotes
> bounded sampled censuses (the atom-shift hunts, seeds fixed and reported);
> **[T]** denotes elementary proofs in the text; **[Open]** is flagged as
> such. Sampling is deterministic (`random.Random(0)`); sampled hunts are
> exhaustive over the ${+}$one-atom class and bounded elsewhere. Part II
> (§§8–10) adds `theory3_extend_check.py` (box-meet tables, slice-capacity
> exact covers, Smith data, atom-orbit collapse) under the same tags.
>
> **Layout.** §§1–7 develop the sign system from the multiplicity layer
> alone (cover counts, slice masses, κ). Part I deliberately measures; in
> doing so it leaves three theory-2 layers unused. Part II fuses them: §8
> rebuilds the results of §§3–4 on the *incidence geometry* of theory-2 §3,
> §9 puts the sign layer inside the *automata/cohomology stack* of theory-2
> §4/§7, and §10 connects the sign theory to the *signed-lift /
> inverse-representation program* of theory-2 §7.5/§9.4–9.5. Each Part-II
> section names the Part-I omission it repairs.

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

Part II turns four of Part I's measurements into derivations and sharpens
two statements. The wheel, the budget, and the two-minimizer count follow
from theory-2 §3's box-meet semilattice: all 12 pairwise box meets are
singletons, the seed has zero pin-free slice capacity and each rim gadget
has exactly two capacity-2 pin-free slices, so the budget is the value of an
exact-cover problem on the meet nerve (equality $6 = 12/2$ holds because
pin-blocking, not raw slice size, caps the capacities), and the two
minimizers are exactly the two circulation orientations of the rim cycle,
conjugate under a word stabilizer reflection **[Exact, all four leaders]**
(§8). The magnitude stage L3.5 collapses on the clean locus: its log-linear
system is homogeneous, hence vacuous, so **clean + signable already implies
an exact $\{\pm1\}$ realization** **[T]** (§10.1). Frustration gets an
explicit cohomological home — GF(2) row-dependency classes of odd junk
weight; at the leaders there is a single dependency class (the all-ones
class, evaluating to the even junk parity 12) — and the Smith/Bockstein data
is computed: the leader sign matrix is unimodular (SNF $1^{19}$), while 23
of 143 sampled clean shifted-word classes carry a single 2 and stay
unfrustrated **[Exact/Comp]** (§10.2). The atom-shift census collapses
3.9-fold onto the 776 leader-stabilizer orbits, and the hinge theorem puts
every weight-4 shift inside the two-atom census **[Exact]** (§9.3).
Notation correction applied throughout: the budget is $\beta_\sigma$; the
$\beta$ of theory-2 §7.3 is a different minimax object, renamed
$\beta_{\mathrm{path}}$ when the two meet (§9.4).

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
   exactly decidable by two small linear systems** (signs, then magnitudes)
   — and the second system is in fact free, see item 5.
4. The **budget** $\beta_\sigma(W):=\min$ Hamming weight of a sign solution
   is an invariant of the word (a minimum over its whole signing space; the
   chart group acts by relabelling entries and cells, hence maps sign systems
   isomorphically — §9.3); computing it is a coset-leader problem on the
   solution coset — the microscopic image of the master search problem, so
   the repo's decoding machinery applies (`isd_decode.py` scale is more than
   sufficient at these sizes).
5. **The magnitude system is homogeneous, hence vacuous on the clean
   locus.** On a clean word every magnitude equation is a homogeneous linear
   condition in the $\ell$'s (goal: $\ell_a+\ell_b+\ell_c=0$; junk:
   $\textstyle\sum\ell_{\text{left}}=\textstyle\sum\ell_{\text{right}}$), so
   $\ell=0$ always solves it: **a clean word is rationally liftable iff it
   is signable, and then an exact $\{\pm1\}$ (unit-magnitude) realization
   exists.** The sign system is the whole of the rational problem on the
   clean locus; magnitudes bite only on dirty words, where $k$-fold goal
   cells give inhomogeneous log-sum constraints — the
   $R[\varepsilon]$/Schreyer territory of theory-2 §7.5 (§10.1).

**Scope guards.** Clean-linearity does not trivialize the lift problem:
**dirty** words (any multi-fold cell) keep genuine nonlinear sign/magnitude
coupling and are routed to `u3_lift.py`; dirtiness is a routing decision,
never evidence of unliftability. The budget counts negative *form entries*
of a best signing; it is not the addition count of the realized circuit
(the typed-PROP plumbing filtration of `gadget_prop.md`) and not the T1 wire
hull of `theory-2.md` §8 item 5; their exact relations are **[Open]**.
Notation collision repaired: the $\beta$ of theory-2 §7.3 is the minimax
atom-path barrier $\beta_{\mathrm{path}}$, not the sign budget
$\beta_\sigma$; the two are minimax quantities of *different* complexes
(atom paths in the weight filtration vs. signings in the cell-incidence
system), and their relation is an identified open question, not an
identification (§9.4, E7). The budget is numbered per word; words in one
chart orbit can a priori differ (though the four leaders agree, §3).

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
Hence the budget is $\beta_\sigma=6$, attained by exactly **2 minimizers**.
In both minimizers the seed (incidence-2 gadget) carries **0** negative
entries and each of the six rim gadgets carries exactly **1**, yielding the
corner split
(squares $222,221,221$: $4{+}2{+}2$ plus, $0{+}2{+}2$ minus; triangles:
$6{+}/2{-}$) **[Exact]**. Note: per-gadget split is *not* the weight-6
definition — it is a property the two minimizers happen to share; the
enumerator shows signing diversity grows fast above the floor. Both the
floor value and the minimizer count are derived, not merely measured, in
§8.2–8.3 (exact covers on the meet nerve; the two circulation
orientations).

**The two minimizers are not a global gauge.** Their XOR is a specific
weight-12 kernel word supported on exactly the 12 negative-entry slots of the
two minimizers combined; it moves the minus-carrying leg of every rim gadget
to a different leg (per-gadget leg assignment cycles, with entry
transpositions; full support printed by `sign_budget.py`). A genuine "global
tensor negation" is impossible: flipping every gadget sign would violate the
goal pins. The verified statement is a disjoint weight-$(6{,}6)$ pair inside
the 17-dimensional kernel **[Exact]**. In §8.3 this pair is identified with
the two rim-circulation orientations, and a reflection inside the word
stabilizer (order 4, inside $G16$) is exhibited interchanging them — so at
word level the two minimizers form a single symmetry class **[Exact]**. The
deeper group-theoretic reading (factor cycling $\sim$ dihedral factor
symmetry or central-inversion involution of `theory-2.md` §5) remains
**[Open, cheap]**.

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
of transfers (odd would be sign-frustrated; §5.2). This evenness remark is
sharpened — and partially corrected — in §9.2: the circulation/exact-cover
layer itself carries no cycle-parity obstruction (the two orientation covers
exist for a rim cycle of any length), and parity enters one level down, as
the odd-junk-weight evaluation of GF(2) row-dependency classes; at the
leader the single dependency class evaluates to the even junk parity 12.
The six used flip slots per orientation hit each leg $A,B,C$ exactly twice
across the rim; entry table printed by `theory3_extend_check.py` (leader 0:
$\{A_{11},A_{22},B_{12},B_{21},C_{12},C_{21}\}$ per orientation, identical
entry values in both orientations — the 12 $(g,L,e)$ slots of the pair are
disjoint) **[Exact]**; compare the antipodal mirror pairing of
`theory-2.md` §5.

This refines, not replaces, the co-sliceability thesis:
**co-sliceability is the amortization capacity; pin-blocking is the
constraint; the budget is their fixed-point on the overlap graph.** The raw
ratio statistic is $\#$junk-edges $\div$ budget $= 12/6 = 2.00$; §8.2 turns
the metaphor into an explicit exact-cover problem whose optimum value and
solution count are the budget and the minimizer count.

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

No clean word was sign-infeasible; budgets where computable are all 6 —
in fact the 96 budget-computed words decompose exactly as 6 size-4
leader-stabilizer orbits ($=24$ words) per leader $\times$ 4 leaders
($=96$) (**[Exact]**, §9.3).
The clean locus is thin and thins as words move away from leaders
(multi-fold cells accumulate). Sampled, near-leader, one chart — so
**[Open]**, but it motivates: **Conjecture: in $U_2$, every clean
GF(2)-presentation word is ±1-signable.** The Part-I draft named the right
proof engine (cap-2 box-intersection shapes, $\omega\in\{1,2,4\}$) and left
it at one clause; Part II supplies what that engine buys. The conjecture
now splits into two targets with known attacks:

- **Unimodular form:** a clean word whose sign matrix is SNF-unimodular is
  signable iff its demand vector satisfies the *rational* consistency
  conditions (saturated image, §10.2(b)); all 120 sampled unimodular classes
  pass **[Comp]**. Theorem route: show $\mathbb Q$-consistency is automatic
  on the clean locus, e.g. via the meet semilattice controlling how cells
  share entry variables (a dependency class would pair up entry incidences;
  $\omega\le4$ and goal 1-foldness bound where odd junk weights can sit).
- **Full form:** the counterexamples-to-be live among words with torsion or
  extra dependency classes charged with odd junk weight (§9.2, §10.2); the
  23 sampled torsion classes all survive **[Comp]**.

`theory-2.md` §9.4 (all 34,500 atoms lift signfully) remains consistent
evidence; §10.3 turns it into a mechanism (lift-matching propagation) and
§10.4 states the word-level analogue (does any clean word's own sign
matroid hold an odd-charged $F_7/F_7^*$ dependency?), with the
SNF-vs-Tutte and word-vs-$M(\varepsilon)$ disambiguations made explicit. If the conjecture holds, $n{=}2$ signability adds *no*
pruning beyond what budget-ordering gives; the decisive domain is $n{=}3$,
where hub-like odd interface cycles have room to form (§7, E3; §9.2(iii)).

## 6. The corrected constraint ladder and plan-6 placement

(Integrated refinement of the L0–L4 proposal; the correction is the
insertion of L3.5 and the demotion of L2 to scoring.)

| layer | content | information needed | placement (plan-6) |
|---|---|---|---|
| L0 | parity: syndrome $Hx=\Phi$ | — | existing decoder |
| L1 | multiplicities: goal 1-fold, junk 2-fold (clean test) | incidence | Phase 3: incremental coverage bookkeeping during completion |
| L2 | slice structure: $\kappa$, blocked slices, pin-free capacity $a(g)$, amortization estimates | incidence | Phase 2 column/branch annotations; **scoring only** (§5.1) — but on leaders the capacity table *computes* $\beta_\sigma$ by exact cover (§8.2), so the scoring function is an LP-type bound, not a hand heuristic |
| L3 | sign system: GF(2)-linear feasibility + budget $\beta_\sigma$ | log-signs | Phase 4 gate for clean words; infeasible $\Rightarrow$ rational-unliftable certificate (Phase 5 rung-2 material); witness = a minimum-junk-weight odd dependency class $y$ with $y\cdot b=1$ (§9.2) |
| L3.5 | magnitude system: homogeneous on the clean locus, hence vacuous there (§10.1); live on dirty/border words as the $R[\varepsilon]$/Schreyer problem of theory-2 §7.5 | signs given | Phase 4 spends *nothing* between L3 and verification on clean words; allocate to dirty words via `u3_lift.py` |
| L4 | realized linear cost of a fixed presentation (T1 Hankel/Kalman hull; PROP plumbing) | integer/rational | deferred, off critical path (theory-2 §8 item 5); re-enters as the deformation-theoretic anchor for $\beta_\sigma$ vs $T^1$ (§10.5) |

Routing rule: clean $\to$ L3 (polytime; L3.5 automatic, §10.1); dirty $\to$
`u3_lift.py` (general solver) — never rejection by dirtiness. Phase 5 gains
a new certificate species: *support with clean multiplicities and
inconsistent sign system* = support provably without rational lift, witness
= explicit GF(2) dependency with odd right-hand side. The incremental
automaton form of L1+L3 (closed-cell equation activation, monotone
$\beta_\sigma$ lower bound) is specified in §9.1 for Phase-3 instrumentation.

## 7. Program (ordered experiments; mirrors and sharpens the original list)

- **E1 (calibration, done here):** all four leaders: budget 6, 2 minimizers,
  clean pairwise structure — reproduce via `python3 sign_budget.py`; Part-II
  numbers (meet nerve, capacity covers, SNF $1^{19}$, dependency class,
  orbit collapse) via `python3 theory3_extend_check.py`.
- **E2 ($n{=}3$ statics):** classify $N_2$-columns (17,685) by goal-pair
  geometry; for each type compute star anatomy (κ, blocked/pure slices,
  pin-free capacity $a(g)$ per leg, §8.2). Purely combinatorial, one pass
  over the $U_3$ dictionary. E2's output is the input E4's capacity bounds
  consume.
- **E3 (frustration hunt, the decisive one):** search $n{=}3$ families —
  the rank-26 Strassen-corner/naive-fringe witness, its atom shifts, and
  structured words from the tight-branch compiler — for the first
  clean-but-unsignable word, *in the order the theory prescribes*:
  (i) organize shifts by leader-stabilizer orbits, not raw atoms (measured
  collapse $3{,}000\to776$ at $n{=}2$, §9.3); (ii) priority class = words
  whose sign matrix has a 2 in its SNF *or* a second row-dependency class
  (§10.2: the only places an odd junk-weight dependency can hide) and,
  structurally, substructures of capacity-0 gadgets forming odd junk
  interface cycles (§9.2(iii)); the 23 sampled $n{=}2$ torsion classes are
  the calibration fixtures — all $\beta_\sigma$ and feasibility values
  already known; (iii) weight-4 shifts need no separate enumeration — the
  hinge theorem folds them into the two-atom census (§9.3); (iv) for each
  clean candidate, run the lift-matching test of §10.3 against the §9.4
  lift data: frustration $\Leftrightarrow$ no atom lift anti-matches any
  signing on the toggled intersection. Outcome decides whether
  L3-infeasibility is a real sieve or whether a general "clean
  $\Rightarrow$ signable" theorem should be attempted (start: prove or
  refute the unimodular form in $U_2$, §5.2).
- **E4 (histogram annotation):** for the 23,023,000 tight rank-23
  histograms, the clean subclass needs junk edges $E=(\sum\mathrm{mask}-27)/2$
  realized 2-fold; budget lower bounds now come in the capacity-refined form
  $\beta_\sigma \ge E/\max_g a(g)$ with $a(g)\le4$ universal in cap 2
  (Segre-meet bound $\omega\le4$, theory-2 §3), and, per histogram once its
  columns' pin anatomy is annotated by E2, the exact-cover LP value of
  §8.2. Join with theory-2 §8 item 1's branch arithmetic ($N_0,N_1,N_2$, $s-z
  =27-r+2q$): discard branches whose every feasible column choice has
  capacity sum $< E$ or whose forced dependency classes carry odd junk
  weight — annotate before any search, and record discarded branches as
  Phase-5 rung-2 certificates.
- **E5 (budget landscape):** is $\beta_\sigma$ conserved $\equiv6$ on the
  clean connected neighborhood of leaders (the 96/96 observation, now
  explained as 6 stabilizer orbits, §9.3), or do high-$\beta_\sigma$ pockets
  exist? Sample deeper balls; a varying $\beta_\sigma$ gives the first
  *signed* ordering signal for the decoder, one the incidence structure
  cannot see.
- **E6 (Bockstein census at $n{=}3$):** every clean word the plan-6 Phase-3
  search emits gets its sign matrix's SNF and its dependency classes
  computed (tiny matrices, `exact_linalg.py`-class tooling); tabulate
  torsion 2's vs. feasibility; a minor-detection pass over the same
  matrices addresses the $F_7$ (Tutte) side of §10.4, which SNF data
  alone cannot (§10.4's disambiguation). This is the data set on which the
  $F_7$-unification question of §10.4 is decided, and it costs one pass.
- **E7 (budget vs. barrier):** replay theory-2 §7.3's 11-atom $d^*$ path
  and class minimax variants; at each intermediate state record cleanliness
  and $\beta_\sigma$. Deliverable: either an inequality tying $\beta_\sigma$
  variation to the barrier profile (e.g. $\beta_\sigma$ spikes exactly where
  the path leaves the clean locus — the junk-buffer peak), or a clean
  counterexample decoupling the two minimaxes (§9.4).

## Part II — the three missed integrations, repaired

Part I worked from the multiplicity layer of theory-2's incidence apparatus
alone (§2 parity formula, §5 goal-incidence histogram, §6 port arithmetic)
and so had to *measure* what theory-2's structural layers can *derive*.
This part fuses the sign/budget theory with (§8) the box-incidence geometry
of theory-2 §3, (§9) the automaton and cohomology stack of theory-2
§4/§7.2–7.3/§9.6, and (§10) the inverse-representation program of theory-2
§7.5/§9.4–9.5/§9.1. Each section opens by naming the omission it repairs.
All new numbers below are recomputed in `theory3_extend_check.py`.

## 8. Incidence geometry: the wheel derived, not measured

**Omission repaired:** Part I kept the counts and dropped the geometry —
the meet-closed box semilattice of theory-2 §3 (box ∩ box is a box, hence
$\omega\in\{1,2,4\}$, each block a sub-Segre grid) never appears in §§1–5,
although it is exactly what the overlap graph, the slice capacities, and
the "clean $\Rightarrow$ signable" attack are made of.

### 8.1 The meet nerve is $W_7$

For the seven boxes
$B_g=\operatorname{supp}\alpha\times\operatorname{supp}\beta\times\operatorname{supp}\gamma$
of a leader **[Exact, identical for all four leaders]**: exactly 12 of the
21 pairwise meets are nonempty; every nonempty meet is a single cell
($\omega=1$, with leg-meet shape $(1,1,1)$ on each rim–rim meet); no meet
contains a goal cell — goal cells are 1-fold, hence cannot be shared, so the
goal side of the nerve is a matching by construction. The *meet nerve*
(vertices = gadgets, edges = nonempty meets) is therefore a simple 12-edge
graph with degree sequence $(6,3^6)$; its degree-6 vertex is the seed, whose
box is the only $2\times2\times2$ box, and its six meets with the rim are
six *distinct* junk cells, one per rim gadget (the spokes). The six rim
vertices are 2-regular inside the rim, so the rim is a disjoint union of
simple cycles; the profile classes $122/212/221$ each occur twice and
alternate around the observed cycle, so the rim is 3-vertex-colored by
profile class. Meet counting alone thus derives: simplicity, the degree
sequence, hub = seed, six distinct spokes, and a rim that is a union of
profile-colored cycles. Rim Hamiltonicity itself is **not** imported: for
the leaders the meet table already pins the rim down to a single 6-cycle —
walking the rim adjacency visits all six vertices and closes (printed by
`theory3_extend_check.py`), so $C_3\sqcup C_3$ is excluded by the leaders'
own meets, identically for all four. What theory-2 §9.1's certified
invariant adds is only the *classification*: that 6-cycle is one of a
canonical three-element family of trichromatic Hamiltonian cycles. The
$C_3\sqcup C_3$ alternative survives only generically — degree and
profile constraints alone permit it on an unseen word; these leaders'
meets do not. The "$W_7$ identical across all four
leaders" observation of §3 becomes a theorem cheaply: the four leaders share
one meet table because they form one chart orbit and the chart action
preserves supports and the goal set **[T]**.

### 8.2 Slice capacities: the budget as exact cover

Define the *usable capacity* $a(g)$ = max junk mass on a pin-free slice (a
slice containing no goal cell). Measured anatomy of a leader **[Exact]**:
the seed has **no** pin-free junk slice ($a=0$; capacity killed by pins, not
by size — its slices are 4-cell); every rim gadget has **exactly two**
pin-free slices, both of junk mass 2, and each consists of the gadget's
hub-edge cell plus exactly one of its two rim-edge cells — the predecessor
cell in one choice, the successor cell in the other. So the hub has no
paying flip at all (capacity 0: no pin-free slice), while each rim gadget
has exactly the two paying flips {spoke + predecessor} and
{spoke + successor}; the spoke (= hub edge) is paid by either one.
Write $x_i\in\{+,-\}$ for the rim gadget's choice. Hub edges are rim-paid
automatically; rim edge $(i,i{+}1)$ is paid by gadget $i$ iff $x_i={+}$ and
by gadget $i{+}1$ iff $x_{i{+}1}={-}$. A minimum signing must cover every
edge exactly once (12 edges, each flip pays $\le2$, 6 flips), which forces
$x_i=x_{i+1}$ for all $i$: **exactly two exact covers, the two orientations
${+}^6$ and ${-}^6$**. Direct enumeration over the pin-free slice sets
confirms: cover value 6, exactly 2 covers, on each of the four leaders; and
the two GF(2) budget-6 signings agree with the two covers slot-for-slot
(flip entry = chosen slice) **[Exact]**. Hence:

- $\beta_\sigma=6$ is the *value* of the pin-free covering problem on the
  meet nerve — derived from the geometry, not extracted from the $2^{17}$
  coset;
- the slack in the raw bound $E/4=3\le\beta_\sigma$ is entirely
  pin-blocking: raw slice sizes reach 4 while usable capacities are 0 and 2;
- $\#$minimizers $=$ $\#$exact covers $=2$ is the number of coherent
  circulation orientations — §4's "transferred obligations" are precisely
  the rim edges each gadget declines to pay.

The §4 slogan is now literal: amortization capacity $=a(g)$ as constrained
by pin-blocking, and the budget is the fixed point — the covering optimum —
on the overlap (meet) graph. For arbitrary clean words the LP-type bound
$\beta_\sigma\ge E/\max_g a(g)$ holds, sharpenable per word to the covering
value once its capacity table is computed; that sharpening is what E4
annotates onto histograms.

### 8.3 The two minimizers as symmetry data

Orientation reversal is realized inside the sign kernel by a weight-12 word:
the two slice choices of each rim gadget differ in exactly 2 entry slots,
$6\times2=12$ — precisely claim 4's XOR word, now explained. The word
stabilizer $\operatorname{Stab}_{G16}(L)$ has order 4 and acts on the rim
6-cycle as $\{1$, rotation by 3, two reflections$\}$ **[Exact]**; a
reflection reverses orientations, and since exact covers are uniquely
determined by their orientation, the reflection swaps the two minimizers:
**the "2" in the low end of the weight enumerator is one stabilizer orbit**
(the full rim symmetry $H_{\rm ch}\cong\operatorname{Dih}(C_6)$ of theory-2
§6 acts compatibly, being the full symmetry group of this meet nerve). This
settles the word-level half of the **[Open, cheap]** item in §3; what
remains open is only its factor-symmetry reading (central inversion /
dihedral factor symmetries of theory-2 §5).

### 8.4 $U_n$ scaling: the budget meets the $(N_0,N_1,N_2)$ formula

Part I's E4 used only the generic slice bound. The scaling theory joins
theory-2 §8 item 1 (goal-incidence buckets
$(N_0,N_1,N_2)=(72{,}441,\,17{,}685,\,999)$ at $n{=}3$ and branch arithmetic
$s-z=27-r+2q$) with the budget's column-computable capacity $a(g)$. On the
tight rank-23 branch ($q=z=0$, $\sum |mask|-27=2E$): every column carries
its pin anatomy (E2), and $a(g)\le4$ holds universally in cap 2 — leg
supports $\le2$ bound every slice to $2\times2$; on the meet side this is
the cap-2 shadow of the Segre meet semilattice: for distinct cap-2 columns
$\omega\in\{1,2,4\}$, since $\omega=8$ would force equal boxes, hence equal
columns. The full 3,375-block geometry is not power-of-two-valued
(support-3 legs already admit meets of size 3, 6, $\ldots$); the
$\{1,2,4\}$ meet sizes are the capped subuniverse's shadow, not a law of
the full geometry. Annotation rule for the 23,023,000 histograms, per
histogram *before* search: (i) parity bits of profile-visible dependency
classes (§9.2); (ii) capacity sums vs. $E$ — first
$\beta_\sigma\ge E/\max a(g)$, then the sharpened covering bound;
(iii) capacity-0 columns arranged in forced odd junk interface cycles ⇒
never-signable branches discarded as Phase-5 rung-2 certificates. The budget
is thereby plugged into the same incidence formula theory-2 already trusts,
instead of floating free of it.

## 9. Automation: signs inside the automata

**Omission repaired:** theory-2 built the automaton/cohomology stack
(§4 layer 2 profile states, "the aggregated automaton that powered the
existing 21 s enumeration"; §7.2 the pair groupoid and the Picard delooping
$K(S,1)$; §7.3 the weight-filtration persistence; §9.6 the $\mathbb F_2^6$
fixed-section defect). Part I invoked only a static per-word predicate plus
an `isd_decode.py` citation. Three integrations, then the notation
reconciliation.

### 9.1 The sign profile is an automaton layer, not a per-word post-test

State added to the completion automaton, on top of the residual syndrome and
theory-2 §4's coverage profile counts: (i) per-touched-cell coverage
counters $\{0,1,2,\text{dirty}\}$; (ii) the row-reduced basis of sign
equations on **closed** cells (cells whose covering gadgets are all
committed), maintained by incremental elimination; (iii) the pin-free
capacity table of committed gadgets, feeding the running covering bound of
§8.2. Transition on committing a gadget: increment counters; a junk counter
reaching 2 activates a sum-to-1 equation; a goal counter reaching 2, or a
junk counter reaching 3, flags dirty — a routing event, never a rejection
(§2 guard). Pruning soundness: an inconsistent closed subsystem stays
inconsistent under every completion, since completion only adds equations
**[T]**. Admissibility: $\beta_\sigma(\text{partial})\le
\beta_\sigma(\text{complete})$ over closed-cell subsystems, because a full
solution restricts to a partial solution of no larger weight **[T]**; the
partial budget is a tiny coset-leader computation ($\le2^{20}$ walks in
practice, `isd_decode.py` family). This is exactly theory-2 §4 layer-2 with
the sign profile adjoined. Guardrail honesty: theory-2 §4's trellis
measurements say raw orderings are poor pruners and that aborts prove no
width bound; we therefore claim soundness and admissibility of the sign
state and leave its width effect to measurement under plan-6 Phase 3
instrumentation — no width theorem is asserted.

### 9.2 Frustration is dependency parity — its cohomological home

For a clean word with sign matrix $M$ (cells $\times$ entry variables over
$\mathbb F_2$) and demand vector $b$ (1 on junk rows):
$$\text{feasible}\iff \forall\,y\in\ker(M^{\mathsf T}):\ y\cdot b=0.$$
The row-dependency space $\ker(M^{\mathsf T})$ evaluated on $b$ is the
frustration group; a Phase-5 certificate is one class $y$ with $y\cdot b=1$,
optimally of minimum junk weight — itself a coset-leader problem on the dual
side, so the same decoding machinery serves both directions. Leader data
**[Exact]**: $\ker(M^{\mathsf T})$ is 1-dimensional, generated by the
all-ones class (the primitive rational left-kernel vector has $\pm1$
entries and two $-3$'s, all odd, so the unique mod-2 dependency involves
every one of the 20 cells once); feasibility at a leader is hence a single
parity bit, evaluating to $\#$junk $= 12 \equiv 0$. (Layer naming, to keep
the two results from merging: §10.2's primitive integral left-kernel
vector $\varphi$ has all-odd entries, hence reduces mod 2 to this all-ones
class — $y = \varphi \bmod 2$; $\varphi\cdot b = 0$ over $\mathbb Z$
implies $y\cdot b \equiv 0 \pmod 2$, not conversely, so the integral
statement of §10.2 is the strictly stronger one.) This corrects the form
of §4's "even rim cycle" sentence while confirming its content at the
leader:

- (i) the circulation layer of §8.2 itself carries **no** cycle-parity
  obstruction — the orientation consistency condition $x_i=x_{i+1}$ has two
  solutions on a rim cycle of *any* length;
- (ii) the leader's consistency is the evenness of the junk count in its
  unique dependency class, of which "six rim edges are even" is one face;
- (iii) the genuine odd-cycle mechanism lives one level down: in a
  substructure of capacity-0 (hub-like) gadgets whose shared junk cells form
  an interface graph $\Gamma$, junk cells there can only be paid by the
  other endpoint, so such a gadget signs its interface cells with
  effectively one bit; the demand 1-cochain on $\Gamma$ is then all-ones,
  and solvability ⇔ that cochain is a coboundary ⇔ $\Gamma$ bipartite.
  An odd cycle of hub-like gadgets is an explicit $y$ with $y\cdot b=1$ — an
  $H^1(\Gamma;\mathbb F_2)$ class, the antiferromagnetic/Ising
  incompatibility — and the $n{=}3$ hunt (E3) is licensed to search for
  exactly that shape.

Position relative to theory-2's cohomological objects **[T, bookkeeping]**:
the word-level pair groupoid of §7.2 has only coboundaries (contractible),
and $H^1(K(S,1);\mathbb Z)=\operatorname{Hom}(S,\mathbb Z)=0$ because $S$ is
2-torsion — so no obstruction class can live in those integral theories.
Frustration classes live in the $\mathbb F_2$ cohomology of the
cell-incidence system of a *fixed* word: a genuinely distinct, third object,
complementary to both. Its orbit-level shadow is theory-2 §9.6's
fixed-section defect $S^{G16}/\partial(A^{G16})\cong\mathbb F_2^6$ with the
weight-28 leader-XOR $z$ as witness ("mod-2 reduction missing a section",
one filtration up). The program's cohomology is $\mathbb F_2$-valued
throughout; that, and not the $K(S,1)$ integer theory, is the correction to
the folklore "frustration" reading.

### 9.3 Atom strata: the exact size of the $n{=}2$ control census

**[Exact]** The 3,000 weight-3 atoms form 226 $G16$-orbits (strata
$\{4{:}8,\,8{:}65,\,16{:}153\}$, recomputed in agreement with theory-2
§9.2). But for a *fixed* leader the classification (clean / infeasible /
kernel dim / $\beta_\sigma$) is **not** constant on $G16$-orbits — 84 of 226
are mixed — because $G16$ moves the leader within its 4-orbit. The correct
per-leader grouping is the stabilizer: with $|G16|=16$ and four leaders,
$\operatorname{Stab}(L)$ has order 4, and its 776 atom orbits (strata
$\{1{:}4,\,2{:}46,\,4{:}726\}$) have constant classification on all 776
**[Exact]**. Rule recorded for the compiler: orbit-reduce by the word's own
stabilizer when the word is fixed, and by the full group on (word, atom)
pairs otherwise. Measured consequences for E3's $n{=}2$ control: the
one-atom census needs $3{,}000\to776$ probes per leader (3.9×); the §5.2
"96/96 budgets are 6" fact decomposes exactly as 6 stabilizer orbits of
size 4 per leader ($=24$ words) $\times$ 4 leaders $=96$ **[Exact]**; and by the hinge theorem (theory-2 §7.1,
spot-verified 400/400 here) every weight-4 atom is an XOR of two weight-3
atoms at an external hinge, so an exhaustive two-orbit census *already
contains* every weight-4 single-atom shift — shell-$\le4$ frustration never
requires leaving the two-atom family.

### 9.4 The two $\beta$'s: budget vs. barrier

| | $\beta_{\mathrm{path}}$ (theory-2 §7.3) | $\beta_\sigma$ (this document) |
|---|---|---|
| object | atom paths in the weight filtration $X_{\le r}$ | signings of one fixed word |
| form | $\min_p \max_t \mathrm{wt}(p_t)$: minimax over paths | $\min$ Hamming weight over solution coset |
| live numbers | $8\le\beta_{\mathrm{path}}\le15$ | $\beta_\sigma=6$ at leaders |
| ambient complex | gadget-word complex $2^{1000}$ with atoms as edges | cell-incidence system $M$ of §9.2 |

Both are coset-leader-flavored minimax invariants of GF(2) search spaces,
but of different spaces; Part I recycled the symbol with no cross-reference,
which this table repairs. No identity is asserted. The plausible bridge runs
through realizations: an atom path from naive to a leader that stays on
clean words would carry, at every intermediate state, an explicit
$\{\pm1\}$ realization of that state (§10.1) — a signed refinement of the
path. Two testable correlates (E7): do minimax barriers drop when paths are
restricted to clean words, and is $\beta_\sigma$ constant along minimax
paths? The §7.3 junk-buffer peak $(6,2,7)$ is the first place where the two
invariants can visibly interact.

## 10. Inverse representation: lifts, syzygies, Smith data, rigidity

**Omission repaired:** this is the layer the sign theory most belongs to
(theory-2 §9.4 signed atom lifts, §9.5 the $F_7$ obstruction, §7.5 the
$R[\varepsilon]$/Bockstein/SNF machinery), and the one Part I used least.
Four bridges, then the rigidity question.

### 10.1 L3.5 is vacuous on the clean locus: clean + signable ⇒ $\{\pm1\}$ lift

The magnitude system of §2 item 3 is homogeneous: every clean-locus equation
is $\sum\ell=0$ (goal) or $\sum\ell_{\rm left}=\sum\ell_{\rm right}$ (junk),
so $\ell=0$ always solves it. Hence **[T]**: on the clean locus the
two-stage decision collapses to its first stage, and the witness is stronger
than promised — a clean signable word has an exact realization with all
magnitudes 1, i.e. an addition/subtraction algorithm on that support whose
gadget entries are the sign solution. Consequently *all* clean-locus
rational obstruction concentrates in the GF(2) sign system (the §6
certificate species is complete there), and the 17-dimensional kernel
parametrizes the leader's $\{\pm1\}$ realizations. The magnitude problem
resumes exactly where theory-2 §7.5 located the headroom: on dirty words
multi-fold goal cells impose inhomogeneous log-sum conditions (even-$k$ goal
cells cannot be summed to 1 with unit magnitudes, so genuine degrees of
freedom return), and on border degenerations poles turn the magnitude
conditions into Schreyer-type syzygies over the monomial map
($R[\varepsilon]$-modules). Routing (§6) is unchanged; what changes is that
Phase 4 spends nothing on clean words between L3 and verification — L3.5 was
always a dirty/border artefact.

### 10.2 Smith/Bockstein data: the 17-kernel's integral structure

**[Exact]** The leader's $20\times36$ sign matrix has rank 19 at
$p=2,3,5,7$ and over $\mathbb Q$; Smith normal form $1^{19}$ (unimodular);
left nullity 1 with primitive class $\varphi$ (entries $\pm1$ and two
$-3$'s, all odd), whose mod-2 support is all 20 cells — i.e. §9.2's
all-ones dependency class $y$ is exactly $\varphi \bmod 2$ — and
$\varphi\cdot b=0$ over $\mathbb Z$. Computed on leader 0; the statement
extends to all four leaders **[T]**: they form one chart orbit, and the
chart action relabels cells and entry variables while preserving the
goal/junk partition, i.e. acts by row and column permutations on the
$\{0,1\}$ sign matrix, and SNF, prime ranks, and left-kernel data are
permutation invariants. Consequences:

- (a) The "exactly 2 minimizers" multiplicity is **not** torsion: the sign
  kernel is an unremarkable unimodular lattice of rank 17 over $\mathbb Z$;
  the multiplicity is covering-combinatorial (§8.3). The §9.4-style integer
  question for this system is thereby settled at the leaders — trivially,
  but definitively.
- (b) On any clean word with unimodular sign matrix, GF(2)-consistency of
  $Mx=b$ equals its $\mathbb Q$-consistency (the image is saturated):
  signability is checkable by rational elimination alone, and frustration
  *requires* torsion or a dependency class outside the rational left kernel.
- (c) Sampled census over the 143 clean stabilizer-orbit classes of §9.3
  **[Comp]**: 120/143 unimodular (all signable); 23/143 carry a single 2 in
  the SNF — their $\mathbb F_2$ kernel exceeds the $\mathbb Q$ kernel by
  one, a *mod-2-only sign-gauge direction* — and all 23 remain signable:
  the demand vector is even at every torsion slot. These 23 classes are the
  "almost-frustrated" words, one parity bit away; they are E3's priority
  sample, and their $n{=}3$ analogues are the predicted habitat — torsion
  exists at $n{=}2$ but has never been observed loaded with odd RHS.

This is the Bockstein–SNF thread of theory-2 §7.5 (and the "different,
viable objects" of its §9.5) executed one complex down, on the
cell-incidence system instead of the atom complex; E6 repeats the census on
$n{=}3$ output.

### 10.3 Atom lifts propagate signings (the §9.4 mechanism)

theory-2 §9.4: every one of the 34,500 atoms has an exact signed integer
lift with $\varepsilon_{\mathbb Z}(\mathrm{lift})=0$. Atom shifts are
therefore a *realization transport mechanism*, not just a GF(2) mutation.
**Matching lemma [T]:** let $W$ be a clean word with $\{\pm1\}$ realization
$x$ (exists by §10.1 given signability) and let $A$ be an atom with signed
lift $\hat a$. If the lift's induced rank-1 terms on $A\cap W$ equal the
negatives of $x$'s terms there, then removing the $A\cap W$ gadgets'
contributions and adding the $A\setminus W$ terms with their lifted signs
yields an exact signed integer realization of the shifted word
$W\,\Delta\,A$. Frustration of a clean shift is thus the statement: *no*
lift of $A$ anti-matches *any* signing of $W$ on $A\cap W$ — an
incompatibility inside the atom-lift spaces, organized by §9.3's strata
(hinge-paired at weight 4). This replaces E3's blind sampling with
constraint propagation, and it packages the §5.2 zero as a checkable
explanation hypothesis: at one-atom distance the overlap $|A\cap W|\le3$
never pins a lift into conflict. Verification is cheap: replay
`lift_check.py`'s per-atom solutions against the leader signings across the
776 stabilizer classes **[Open, cheap]** — any class where no lift
anti-matches is exactly where E3 should aim first.

### 10.4 The word-level analogue: is the clean locus $F_7$-free in its sign matroid?

theory-2 §9.5: the dependency matroid $M(\varepsilon)$ has an exact $F_7$
minor, hence is nonregular and not dependency-representable over
$\mathbb Q$ — the certified obstruction to lifting the *matroid*. Word
sign-infeasibility is the obstruction to lifting a *word* to $\{\pm1\}$.
Both are "does this GF(2) object lift to $\mathbb Q$?" questions, and
Tutte's theorem supplies the dictionary: a binary matroid is regular iff it
has no $F_7/F_7^{*}$ minor. Two disambiguations are required before the
unifying question is even well-posed.

**Unimodularity is two things.** Regularity is total unimodularity: every
minor of a $\{0,\pm1\}$ presentation lies in $\{0,\pm1\}$. What §10.2
computes (and what backs claim 15(b), mod-2 feasibility $\iff$
$\mathbb Q$-feasibility) is the other notion: SNF $1^{19}$, i.e. a *saturated* lattice
image (gcd of maximal minors $=1$). Neither implies the other: the
$\{0,1\}$ incidence matrix of $F_7$ itself has SNF $1^3$ — a saturated
lattice whose binary matroid is the definition of nonregularity — while
the triangle incidence matrix has SNF $(1,1,2)$ yet represents the regular
$U_{2,3}$. The script computes SNF, not minors: it backs the saturation
claims and says nothing about the presence or absence of $F_7$ minors in
clean sign matrices.

**There are two matroids.** theory-2's $F_7$ minor lives in
$M(\varepsilon)$, the rank-64 dependency matroid on the 1,000 gadget
columns of the evaluation map; the sign system here is the word-local
$20\times36$ cell-incidence matrix $M$ (cells $\times$ entry variables of
one fixed word). No submatrix/minor/contraction relation between the two
has been established, so nothing below identifies the word-level question
with theory-2's certified $M(\varepsilon)$ obstruction locus.

With both named, the sharp question stands at word level: **does some
clean word's sign matrix carry, in its binary matroid, an
$F_7/F_7^{*}$-shaped dependency charged with odd right-hand side?** A yes
exhibits frustration — the sieve lives, and the word is its witness; a no
settles the $U_2$ conjecture through the unifying obstruction. The $n{=}2$
data delimits the routes: leaders are SNF-unimodular **[Exact, leader 0;
all four by §10.2's permutation invariance]**, while 23/143 sampled clean
classes carry a single SNF 2 yet sign **[Comp]** — so the
*saturation/torsion* side cannot be the whole story (claim 16's content,
about claim 15's direction only); whether those same words' sign matroids
are $F_7$-free is uncomputed and is the live form of the matroid route.
Provenance correction: theory-2 §8 item 8 records the certified
$M(\varepsilon)$ minor on representatives $\{0,11,44,101,404,441,444\}$,
stated there — and truly — as disjoint from the recorded Strassen word
$\{88,355,434,543,666,890,909\}$. Disjointness does **not** hold
orbit-wide: of the four leaders, three avoid those indices, but leader
$\{155,288,404,541,767,892,939\}$ contains representative 404 — so
locus-avoidance is a three-of-four property, not a structural one, and
supports nothing beyond itself.

### 10.5 $\beta_\sigma$ against the rigidity story ($T^1$)

theory-2 §9.1: at the leaders the first-order quotient is tangent-isolated
($T^1=0$). Here: the word's $\{\pm1\}$ realizations are discrete sign-coset
classes, exactly 2 of minimal budget. These cohere: a first-order
deformation cannot move a $\{\pm1\}$ entry, so $T^1=0$ is the tangent-level
face of "only finitely many signings matter". The open question a $U_3$
candidate would answer: does low $\beta_\sigma$ mark smooth, $T^1$-vanishing
points of the rational realization space, or is $\beta_\sigma$ a purely
combinatorial invariant blind to the tangent strata? That is where L4
re-enters — not as a cost model but as the deformation-theoretic anchor for
E5's budget landscape.

## 11. Claim table

| # | statement | status |
|---|---|---|
| 1 | leader cell census: 8 goal 1-fold, 12 junk 2-fold, no triple overlaps; 12 junk cells $=$ $W_7$ edges; 20 corners $=8+12$ | [Exact] |
| 2 | sign system: 36 vars, 20 rows, rank 19, kernel 17; identical across all four leaders, including the full sign-coset weight enumerator | [Exact] |
| 3 | budget $\beta_\sigma=6$; exactly 2 minimizers; both: seed 0 negatives, rim 1 each; corner split $14{+}/6{-}$; enumerator low end $\{6{:}2,7{:}12,8{:}90,9{:}304,10{:}678,11{:}1428,12{:}2718\}$; budget and count derived as covering data in claim 12 | [Exact] |
| 4 | the 2 minimizers differ by a listed weight-12 kernel word cycling the minus-carrying leg per rim gadget; no global tensor negation exists (goal pins) | [Exact] |
| 5 | star anatomy: seed $\kappa{=}2$, all slices $(3j{+}1g)$ fully pin-blocked; rim $\kappa{=}1$ only via its blocked slice, realized via one pure $(2j{+}0g)$ flip each; flip slots corrected: each minimizer hits each leg twice across the rim, entry set $\{A_{11},A_{22},B_{12},B_{21},C_{12},C_{21}\}$ on leader 0, identical for both orientations; transferred obligations form the rim 6-cycle (claims 12–13 supersede the structural reading) | [Exact] |
| 6 | on clean words signability is GF(2)-linear; sign-infeasibility $\Rightarrow$ no rational lift of the support; the magnitude system is homogeneous, hence vacuous on the clean locus: **clean + signable $\Rightarrow$ exact $\{\pm1\}$ lift** (§10.1); hence rational liftability of clean words is polytime-decidable by one linear system; $\beta_\sigma$ is a word invariant and a micro coset-leader weight | [T] |
| 7 | seed-only star/pin signature of the completing 4-orbit equals that of a non-completing one: L2 does not separate seeds per column | [Exact] (negative) |
| 8 | shifted-word census (131,774 distinct, $\le{}$2–5 atoms): clean fractions 18.2%/2.6%/0.8%; sign-infeasible clean words found: 0/4,561; computable budgets all 6 (96/96) | [Comp, bounded] |
| 9 | conjecture: clean $\Rightarrow$ signable in $U_2$; decisive test domain is $n{=}3$ | [Open] |
| 10 | L0/L1/L2/L3/L3.5/L4 ladder with routing rule dirty$\to$u3_lift; L2 demoted to scoring; L3-inconsistency = new Phase-5 certificate species; L3.5 automatic on clean words (claim 6) | [T + placement] |
| 11 | meet nerve = $W_7$: 12 nonempty box meets, all $\omega=1$, goal-free, identical for all four leaders; hub = seed with 6 distinct spoke cells; rim 2-regular, profile-3-colored, and already a single 6-cycle under the meet walk on all four leaders ($C_3\sqcup C_3$ excluded by the leaders' meets, not by import); theory-2 §9.1's certified three-rim family supplies only its classification — the overlap graph is derived from the meet semilattice, not measured (§8.1) | [Exact + cited T] |
| 12 | usable capacities: seed $a=0$ (no pin-free slice), each rim gadget exactly two capacity-2 pin-free slices = {spoke, predecessor} / {spoke, successor}; the exact-cover problem on the meet nerve has value 6 and exactly 2 covers (all four leaders), computing $\beta_\sigma=6$ and $\#$minimizers $=2$ without the $2^{17}$ coset; raw $E/4$ slack is fully explained by pin-blocking (§8.2) | [Exact] |
| 13 | the two minimizers are the two rim orientations ${+}^6/{-}^6$; their weight-12 XOR = orientation reversal (2 entry slots per rim gadget); $\operatorname{Stab}_{G16}(L)$ (order 4) acts on the rim with reflections, so the 2 minimizers form one stabilizer orbit; word-level half of §3's open item settled (§8.3) | [Exact] |
| 14 | frustration criterion: sign system feasible $\iff$ every GF(2) row dependency has even junk weight; $\ker(M^{\mathsf T})$ is the frustration group, minimum-junk-weight odd class = optimal certificate; leader has exactly one dependency class (all-ones, value 12 $\equiv 0$); capacity-0 substructures with odd junk interface cycles are the generic frustration shape ($H^1(\Gamma;\mathbb F_2)$, Ising) (§9.2) | [Exact + T] |
| 15 | leader sign matrix: rank 19 at $p=2,3,5,7$ and $\mathbb Q$; SNF $=1^{19}$ (unimodular); left nullity 1; primitive class all-odd entries with $\varphi\cdot b=0$ over $\mathbb Z$; on unimodular clean words signability = rational consistency of $Mx=b$ | [Exact + T] |
| 16 | sampled SNF census over 143 clean stabilizer-orbit classes: 120 unimodular, 23 with a single 2 (one mod-2-only sign-gauge direction); all signable — torsion exists at $n{=}2$ but has never carried odd RHS; the 23 classes are E3's priority sample (§10.2) | [Comp, bounded] |
| 17 | orbit-collapse of the census: 226 $G16$-orbits but classification mixed in 84 (the group moves the leader); per-leader grouping = $\operatorname{Stab}(L)$'s 776 orbits with classification constant on all; collapse $3{,}000\to776$; 96/96 budget words = 6 size-4 orbits per leader ($24$ words) $\times$ 4 leaders; hinge theorem folds weight-4 shifts into the two-atom census (400/400 spot-check) (§9.3) | [Exact] |
| 18 | matching lemma: a theory-2-§9.4 atom lift anti-matching a word signing on $A\cap W$ transports the $\{\pm1\}$ realization across the shift $W\,\Delta\,A$; hence frustration of a clean shift = atom-lift incompatibility; the §5.2 zero hypothesis (one-atom overlaps never pin) is checkable by replaying `lift_check.py` per class (§10.3) | [T; checkable Open] |
| 19 | notation repaired: $\beta_\sigma$ (budget, this document) vs $\beta_{\mathrm{path}}$ (minimax atom-path barrier, theory-2 §7.3) are minimaxes of different complexes; no identity asserted; candidate bridge = clean-restricted paths carrying $\{\pm1\}$ realizations (E7) (§9.4) | [T + Open] |
| 20 | unifying inverse-representation question, scoped (§10.4): does any clean word's *own* sign matroid carry an $F_7/F_7^*$-shaped dependency charged with odd RHS — a Tutte-regularity (minor-side) question, distinct from SNF-saturation (claim 15 backs only the saturation sufficiency; claim 16 delimits it without touching the minor side); the word-local $M$'s relation to theory-2's $M(\varepsilon)$ is unestablished; provenance corrected: the certified minor reps are disjoint from the recorded Strassen word and from 3 of 4 leaders — leader $\{155,288,404,541,767,892,939\}$ contains rep 404; $\beta_\sigma$ vs $T^1$ smoothness relation open (§10.5) | [Open] |
| 21 | sign-profile automaton layer (§9.1): per-cell coverage counters $\{0,1,2,\text{dirty}\}$, incremental elimination on closed cells, running capacity/covering table; dirty events route, never reject; closed-cell pruning is sound (closed-cell inconsistency persists under completion) and partial budgets are admissible ($\beta_\sigma(\text{partial})\le\beta_\sigma(\text{complete})$) — soundness/admissibility only, no width theorem asserted (§9.1) | [T + placement] |
| 22 | scaling join (§8.4): $a(g)\le4$ universal in cap 2 (slices $\le 2\times2$; distinct-column meets $\omega\in\{1,2,4\}$; the full Segre geometry is not power-of-two-valued), hence $\beta_\sigma\ge E/\max_g a(g)$ per word, joined with theory-2 §8 item 1's $(N_0,N_1,N_2)=(72{,}441,\,17{,}685,\,999)$ and $s-z=27-r+2q$; histogram annotation rule — dependency parity bits, capacity sums vs. $E$, forced odd junk interface cycles $\Rightarrow$ never-signable branches discarded as rung-2 certificates before search (E4) | [T + placement] |

Cross-file anchors: `sign_budget.py` (all §3/§4/§5 numbers),
`theory3_extend_check.py` (all §8/§9/§10 numbers: meet nerve, capacity
covers, orientations, SNF/Bockstein incl. full torsion multisets and
GF(2)-vs-$\mathbb Q$ kernel gaps, dependency class, stabilizer orbits,
rim walk),
`explore_cancel.py`, `explore_signsolve.py` (bookkeeping and overlap
structure), `gadget_universe.py`, `u2_syzygies_w4.json` (atom shells),
`exact_linalg.py` (rational nullspace / integral lattices),
`theory2_exact.py`, `gadget_isotropy.py` (chart, leaders, atoms, orbits),
`lift_check.py` (atom-lift sign patterns, §10.3), `u3_lift.py` (dirty-word
route), `isd_decode.py` (micro coset-leader tooling), `theory-2.md` §§2–9
(passim; specifically §3 meet semilattice, §4 automata, §7.1 hinges,
§7.2–7.3 cohomology/β_path, §8 items 1/5/6/8, §9.1–9.6), `plan-6.md`
Phases 2–5.
