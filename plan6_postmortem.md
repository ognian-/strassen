# Plan-6 postmortem — why the weight-23 $U_3$ search stalled

Combines the review findings on the plan-6 implementation (results and
limitations in `u3_search.md` and `README.md`) with a code-verified pass over
`theory-2.md`, `theory-3.md`, `plan-6.md`, and the search modules. Claims
marked *(replay)* were re-derived by execution, e.g.

```bash
python u3_search.py search --weight 23 --z 0 --mode clean-complete \
  --max-nodes 20000 --max-hits 1
```

---

## 1. The concrete mechanism of the stall

The only frontier prunes in `u3_completion.bounded_q_goal_zero_search` are:

1. `clean_multiplicity_overflow` (a cell already at multiplicity >2),
2. `residual_hamming_lower_bound`: `pop(residual) > 8 * remaining_weight`,
3. `empty_active_domain`,
4. `terminal_syndrome_mismatch`, and
5. `sign_inconsistency` — always zero (incremental sign pruning is not wired
   in).

93,764 of the 100,000 nodes were killed by #2. That bound is a pure volume
floor: every cap-2 column touches ≤8 cells, so a residual with $w$ set bits
cannot be cleared by fewer than $w/8$ columns. It uses none of the
linear/code structure — no rank test, no syndrome split, no LP/Delsarte
bound, no sign certificate.

Verified sharpenings:

- **The root branching factor is exactly 729, not ≈733** *(replay)*.
  Per goal: exactly $17685/27 = 655$ one-goal columns plus exactly
  $1998/27 = 74$ two-goal columns (both uniform over goals). The canonical
  ordering resolves interaction among columns (shared junk) only at the
  leaves, which is why the first-unvisited cursor sits at depth 21 of 23
  after 100k nodes.
- **The ordering suppresses the one structural prune that was implemented.**
  *(replay: 20,000-node prefix)* All five counters except the Hamming floor
  are zero through the entire prefix: no multiplicity overflow, no empty
  domain, no terminal, no sign prune. `QGoalZeroCompiler.choices()` merges
  candidates by dictionary index, and support-1 forms precede support-2
  forms, so junk-free 111 singletons are tried first at every goal. The
  ordering is *junk-last*: junk never accumulates early enough for the
  multiplicity cap to fire, so the Hamming floor shoulders 93.8% of all
  pruning at the last two levels.
- **Zero terminals were reached.** The 100k-node prefix never assembled even
  one complete 23-column word, so the 729-coordinate gate, the GF(2) replay,
  and the hit-level sign solve were never exercised in the search phase. The
  clean-signable lane is not merely inert; nothing ever reached the wire.
- **A back-of-envelope size estimate was available and never done.** For
  $(z,u,s)=(0,19,4)$: $233{,}107{,}875$ unordered seed goal-pair matchings
  $\times \approx 2.85^4$ two-goal columns per pair $\times 655^{19}$
  one-goal injections give $\ge 10^{60}$ legal leaf sequences against a
  $10^5$-node budget. `plan-6.md` §2.1 performs the *scalar* branch
  arithmetic ($s=z+4$, $u=19-2z$) and stops exactly one level above the
  *positional* arithmetic that predicts the stall. No ordering, prune, or
  decoder changes that conclusion while the seed-matching layer is
  unquotiented.

---

## 2. What `theory-2.md` missed

- **It identified the governing parameter for $U_2$ but never carried it to
  $U_3$.** §4 is explicit: "the relevant invariant is the pathwidth/section
  complexity of the represented column matroid under the chosen ordering,"
  and it measured 6.28M / 8.3M trellis states aborting for $U_2$. But the
  $U_3$ recipe (§8 item 2: "incidence branch → seed orbits → port
  closure/exact cover → structure-restricted ISD → sign lift") is a pipeline,
  not an analysis — it never estimates the width of the $q_{\rm goal}=0$
  goal-cover factor graph. The lesson of §4 was left at $n=2$.
- **The one $U_2$ mechanism that made the search tractable does not scale,
  and no $U_3$ replacement was derived.** §5–6: the seed opens 6 ports, only
  42 of 288 cover-one gadgets touch a port, MITM over that 42-pool finds the
  unique completion. For $U_3$ the analogous pools are 999 two-goal + 17,685
  one-goal columns, and §8 item 1 itself concedes "this is not a complete
  rank-23 pruning rule." The port theorem is the engine of $U_2$ success; its
  $U_3$ generalization was never constructed — nor even *measured*: the
  touching fraction of each per-goal 655-pool against a seed's ≤6 junk cells
  is an afternoon computation over the compiled records, and without it there
  was not even a legitimate heuristic port-touching-first ordering.
- **The $U_2$ transfer unit was mis-identified.** The post-seed-fix $U_2$
  trellis *also* aborted (8.3M states by level 43 of 288). What closed $U_2$
  was neither the DP nor raw ISD but: port theorem shrinks 288 → 42, then
  MITM over 42. theory-2 measured every small $U_2$ number (64/10/4/288/42/9)
  and produced no positional $U_3$ number beyond bucket totals: no seed-orbit
  census, no matching count, no port fraction.
- **§4's trellis lesson was read as "avoid trellises" instead of "order so
  the trellis collapses."** The invariant is ordering-*dependent*, yet the
  $U_3$ compiler freezes one ordering into `branch_compiler_digest()`
  (`goal_order: least_uncovered_goal_first`, `goal_choice_order:
  canonical_dictionary_index`), so an unbenchmarked heuristic became part of
  every result's replay identity. plan-6 §7.3 says to benchmark orderings by
  frontier size/treewidth; one ordering was ever run.
- **It built coding machinery and parked all of it.** §7 and §2.1 describe
  the $[1000,936,3]$ code complex and tandem MacWilliams/LP as the useful
  exact organization; none of it was adapted to the $U_3$ residual decoder,
  which fell back to lexicographic combination enumeration plus a Hamming
  floor.
- **Its aggregation theorem predicts $U_3$ incompressibility, and nobody ran
  the implication.** §2.1 item 5: quotient/dedup labels need a kernel
  subcode of minimum gadget weight $>2r$. The `u3_moves` catalog certifies
  858,600 distinct $U_3$ kernel words of weight 3–4, so the $U_3$ kernel
  distance is ≤3 against a required >46. Frontier compression by
  syndrome/orbit labels has no possible license at $U_3$; the search tree
  cannot be memoized. Neither doc states this obstruction, nor its correct
  response: quotient the one layer where the verified order-1,296 action is
  certified — the seed goal-pair matchings (≈233M, collapsing to roughly
  $10^5$–$10^6$ orbits) — which plan-6 §7.1 specified and the implementation
  dropped.
- **The LP citation ignores the LP's own knockout.** `delsarte_lp.py`
  documents that the corrected outer relaxation is underdetermined for every
  $r\ge2$ already at $U_2$ (explicit $a_1>1$ primal counter-witness; "No
  numerical LP or U3 claim is warranted"), and both `delsarte_lp.py` and
  `coset_macwilliams.py` are hard-wired to `build_universe(2, cap=2)`. There
  was no $U_3$ LP to run — only a $U_3$ LP to *write*, gated on the single
  [Open, cheap] test theory-2 §2.1 item 2 leaves alive (palindromy-augmented
  re-run of the counter-witness). plan-6 §10.5 cites "tandem Φ / J⊕Φ
  MacWilliams bounds when they benefit" while dropping both the caveat and
  the cheap test.
- **§7.3's barrier/buffer metrics were defined as search-relevant, then
  classified as telemetry.** The atom length, minimax barrier, and minimum
  junk-buffer capacity are exactly the constraints that organize a
  buffer-capped descent from the known clean words through the certified
  move catalog; plan-6 §11.3 parks them as parallel-workstream measurements.
  That descent was the only route with known-start leverage — both $U_3$
  fixtures are clean and sit in the certified move graph — and it was built,
  verified, and never traversed (see §4 below).

---

## 3. What `theory-3.md` missed

- **It proved the one cheap pruning that could have rescued the frontier,
  then the plan deferred it.** §2.1 / claim 1: on clean words, signability is
  GF(2)-linear and infeasibility is a polynomial-time certificate (a charged
  dependency $y\cdot b_W=1$). This is exactly the kind of structural,
  polynomial-time cut that eats late-stage branching. E5 ("measure
  factor-graph width") and E4 list it as future experiments. It never reached
  the frontier — clean-signable mode reports zero sign prunes. The
  prerequisite chain is closure oracle → closed cells → demand equations →
  exact existential projection → charged dependency. Both *ends* exist
  (`u3_closure.py`; `signed_incidence.py` with replayable certificates); the
  middle two stages exist nowhere, and "no incremental sign pruning"
  understates the gap: 3 of 4 links upstream of the prune were never built.
- **It contains zero worked partial-word examples.** All 4,555 census words
  are complete; what "one-covered boundary orientation bit" or "a rectangle
  row crossing the frontier" mean concretely existed only as plan-6 §4.3
  prose precisely when the search budget shrank. The implemented
  `PartialBranchState` carries 6 of the ~13 fields §4.3 specifies and drops
  every signed/port/closure/projection one.
- **Claim 24 + §8.3's monotonicity theorem license a second incremental
  prune nobody derived.** An unpinned junk component is a removable null
  subalgorithm; a compiler-proven *closed* component can never gain a pin.
  Hence closed-unpinned-component ⇒ every completion is nonessential and
  redundant for minimal discovery — a graph-connectivity prune (union-find +
  closure, no linear algebra), distinct from the sign certificate. theory-3
  and plan-6 use claim 24 only post-hit.
- **A free parity cut on the histogram inventory was never derived.** Clean
  ⇒ total junk incidences even ⇒ $\sum abc$ odd ⇒ the word contains an *odd*
  number of profile-111 columns (only 111 has odd $abc$; at $(0,19,4)$, an
  odd number — at least one — of the 27 singleton gadgets; both fixtures
  check out: 27 and 19). This is computable from the `JOINT_CAPACITY` table
  already in `u3_search.summary()`, valid both per stratum and as a running
  XOR on partial states. plan-6 §7.1's "do not reject histograms from profile
  counts alone" guard — aimed at *insufficient* conditions — inadvertently
  forecloses the one *valid* histogram-level rejection rule.
- **No admissible $\beta_\sigma$ bound was ever actually written down.**
  §6.1 eq. (21), §8.3, and plan-6 §4.3/§8.3 all promise "a sound
  local-energy relaxation from full local state tables"; no formula appears
  in any document. `u3_compiler` builds the complete gauge-quotiented local
  cost tables; the search consumes none of them. Even the trivial admissible
  version — sum over committed gadgets of min pin-compatible local cost —
  would have given the ordering a real signal.
- **It gave incidence arithmetic but no existence prior for the target
  branch.** §2.2 / claim 25 derive $s=z+4$, $u=19-2z$ at weight 23, but
  neither theorem settles whether any weight-23 $q_{\rm goal}=0$ clean word
  exists. So the search is genuinely open-ended: the branch could be empty
  (cheaply testable only by bounds that were never run) or densely populated
  (findable only by a decoder that was never built). Theory supplied no prior
  either way.
- **The clean route is the only end-to-end-live route, and theory-3 knew the
  dirty route was incomplete.** §2 routes dirty words to "the general lift
  solver," but the plan (§4.4) and `u3_lift.py` confirm that solver verifies
  feasible assignments only — no UNSAT type, no arbitrary-rational magnitude.
  So $q_{\rm goal}>0$ and the entire dirty locus are unreachable end-to-end.
  That made the clean $q_{\rm goal}=0$ search load-bearing, and theory-3's
  main contribution to that search (the sign certificate) was the very thing
  left unwired.

---

## 4. What `plan-6.md` itself missed

- **It deferred every cheap intervention to "Phase 3" and front-loaded
  infrastructure.** §13's implementation order builds fixtures →
  signed-incidence → compiler → symmetry → null-move catalog → branch
  compiler → then closure/residual-decoder → then MITM/exact-cover → then the
  first real search. By the time the search ran, only the trivial Hamming
  bound was in place. §8.2 items 8–9 ("translate
  `q_classification_attempts.py` baselines," "use split-syndrome/ISD only
  through the new bounded API") were never executed — `decode_residual` does
  lexicographic combination enumeration, not ISD.
- **The DFS and the residual decoder never call each other.** The plan's own
  sequence (§13 items 7–8) put the residual-decoder handoff *before* the
  first DFS. In the code, `bounded_q_goal_zero_search` and `decode_residual`
  are disjoint paths; at the $z=0$ fringe the completion question with
  $(u',s')\in\{(2,0),(1,1),(0,2)\}$ is "is the residual the sum of a ≤2-subset
  of the active pool" — an $O(\text{pool})$ hash query — yet the entire
  measured stall region (depth 21 of 23) is traversed as raw ~654-way DFS
  steps.
- **Replayability silently chose the algorithm.** §12's frontier discipline
  (compact DFS stack; lexicographic combination ordinals; "node or
  mixed-radix interval") is in unflagged tension with §8.2 item 6 (MITM /
  exact cover): a birthday/MITM table has no canonical lexicographic
  frontier. The ordinal contract won and MITM disappeared without discussion.
  Concrete symptom: `decode_residual`'s $10^6$ work bound cannot exhaust even
  one 2-subset decode over a single goal's one-goal pool
  ($\binom{17685}{2}\approx1.57\times10^8$) without ~157 shards, and its
  deterministic-unrank loop is $O(\text{subsets})$ where a hash makes it
  $O(\text{pool})$. The plan needed a deterministic MITM-interval ordinal
  scheme and never specified one.
- **Even the one firing bound is its family's weakest member.**
  `pop(residual) > 8k` charges 8 fresh cells per remaining column, but in the
  $z=0$, $q=0$ branch every remaining column carries ≥1 goal pin: junk
  capacity is ≤7 for a one-goal column and ≤6 for a two-goal column, and the
  residual's goal bits are forced anyway. The junk-bit bound
  $\operatorname{pop}(\text{residual}\land\lnot\text{goal}) > 7u' + 6s'$ is
  strictly stronger, monotone, and computable from fields
  `PartialBranchState` already maintains. No theory doc proposed the $8k$
  bound (it is an implementation invention); none sharpened it; the plan's
  "residual-syndrome lower bounds" scoring option materialized as the floor
  of its family.
- **No unit propagation anywhere.** A dangling junk cell with exactly one
  active touching candidate *forces* that candidate; goal cells get exactly
  this treatment ("cover least uncovered goal") and junk cells never do,
  despite §8.2 item 3 ("propagate forced goal coverage and port/junk
  parity"). The closure oracle's inverted touching bitsets support it
  natively — and the oracle is verified on $U_2$ plus a 514-column $U_3$
  window and then not connected: `domain_data()` reports
  `closure_oracle_used: False`, and `u3_search_check.py` *asserts* it,
  pinning the disconnection as expected behavior.
- **§8.1 item 1 never ran as a search.** The discovery order begins with
  "controls and bounded weight-26 block neighborhoods using only the verified
  $U_3$ null-move catalog." What exists is `moves-check` — verification only.
  `u3_moves.py` contains no search function. The descent route (block-26 or
  naive-27 support, certified moves, weight-capped BFS, signed transport per
  theory-3 §10.1) is the one fully-implemented-yet-unexecuted *search* in the
  repository.
- **The verified symmetry is inert in the search.** Phase 2 verified the
  order-1,296 target action (134 column orbits, canonicalization exit gate),
  and the plan specifies matching-level canonicalization ("compile their
  matchings under the verified target action before choosing concrete seed
  columns") plus setwise-stabilizer discipline. `QGoalZeroCompiler` has no
  matching layer at all: no orbit quotient at the root, no seed-first tree,
  no stabilizer-limited completions. This is the difference between one
  729-rooted tree and ~$10^5$–$10^6$ seed-committed trees whose ports
  immediately constrain their residual pools.
- **Its scope guards correctly named every hazard but did not construct the
  missing reduction.** Guards 5 (ports are annotations), 7 (budget ≠
  feasibility), 11 (use stabilizers), 12 (complement is syndrome-only) are
  all sound — but a guard that says "do not assume X" is not a theorem that
  supplies X. The discipline prevented false claims; it did not produce the
  $U_3$ port-closure or width theorem that would have made the branch
  traversable.

---

## 5. Synthesis

Both theory documents correctly identified the two things that matter for
this search — factor-graph/trellis width as the complexity parameter
(theory-2 §4, theory-3 §6.3), and the charged-dependency certificate as the
cheap polynomial-time cut (theory-3 §2) — and neither performed the width
analysis for the actual $U_3$ $q_{\rm goal}=0$ branch, while the plan
deferred both the width-driven decoder (MITM/ISD/LP) and the incremental
sign-pruning to a phase that effectively didn't complete before the budget
ran out.

So the search entered its first real run with: a high-width goal-cover
ordering whose width had never been estimated, a residual decoder carrying
only a trivial Hamming floor instead of the coding-theoretic machinery
theory-2 had built for $U_2$, and a clean-signable mode whose one cheap
pruning was inert.

The honest reading of the run is stronger than `u3_search.md` reports. The
measured prefix demonstrates, with counts, that the canonical junk-last
ordering disables every structural prune the plan built (overflow = 0 across
the replayed prefix); that no terminal word exists anywhere in the prefix
(terminals = 0), so the realization lane was never reached; and that
positional counting rules out discovery by any bounded prefix of the
unquotiented tree regardless of pruning. The diagnosis in `u3_search.md` —
"residual MITM/closure propagation at that frontier" — names two of the
missing links.

**Meta-pattern.** Every artifact sits exactly one level away from where it
would fire: coding/LP machinery at $U_2$ while the search is at $U_3$; a
closure oracle verified on a 514-column window but absent from the
91,125-column search; a sign engine on complete words but not frontier
states; a move catalog verified but never traversed; symmetry
canonicalization gated on controls but not in the compiler's ordering; 23M
histograms computed while their one valid rejection rule is underived; a
seed-matching layer specified in §7.1 and absent from `QGoalZeroCompiler`.
The failures are omission, not commission — the guard discipline did prevent
false claims — which is why the run is honestly reportable but
mathematically empty. The plan's own escape hatch — "a measured compiler
frontier that identifies the actual bottleneck" — is the criterion it hit.

---

## 6. What plan-7 should invert

The three cheap interventions, all either implemented for $U_2$ or directly
implied by theory-3:

- (a) a Delsarte/LP lower bound on the weight-23 $q_{\rm goal}=0$ clean
  coset — but note this requires *writing* the $U_3$ relaxation, and first
  re-running theory-2 §2.1's open palindromy-augmented counter-witness test,
  since the naive outer LP is already provably underdetermined at $U_2$;
- (b) a GF(2) rank/residual-span feasibility test at each goal-cover depth —
  whose bite depth was never measured (the rank-cliff depth, i.e. where
  active pools stop spanning $\mathbb F_2^{729}$, is itself an unrecorded
  number);
- (c) the incremental charged-dependency sign prune from theory-3 §2, via
  the closure → demand → projection chain.

These are necessary but should be *preceded* by the two zero-machinery
steps, because otherwise (c) prunes subtrees the DFS never reaches and (b)
is uninformative at the depths the DFS actually visits:

1. **Positional counting and orbit-quotiented seed matchings.** Compute the
   branch sizes; enumerate the ≈233M goal-pair matchings under the verified
   order-1,296 action; open one seed-committed tree per matching orbit, with
   first-choice seed tuples under their setwise stabilizers. This is the only
   step that converts $10^{60}$-leaf arithmetic into something a bounded run
   can touch.
2. **Fringe takeover by hash/MITM decode.** Define a deterministic
   MITM-interval ordinal scheme (resolving the §12-vs-§8.2 tension), and hand
   $(u'+s')\le2$ residuals to an $O(\text{pool})$ lookup instead of DFS
   levels.

Then the further free cuts, in increasing cost: the junk-bit refinement of
the Hamming floor ($7u'+6s'$ on dangling junk bits); the odd-111 parity cut
on strata and partial states; junk-cell unit propagation through the closure
oracle's touching bitsets; the closed-unpinned-component prune (theory-3
claim 24 + §8.3); a benchmarked ordering choice rather than a frozen one;
and the move-catalog descent from the two known clean fixtures, which is the
only route with known-start leverage.

Any one of (a)–(c) could have turned the depth-21 stall into either a hit or
a real branch exclusion; steps 1–2 are what make (a)–(c) reachable.
