# Plan 7 — Orbit-first, decoder-backed $U_3$ discovery

## 1. Objective and status

Search the support-at-most-two chart $U_3$ for a verified presentation of
$\langle3,3,3\rangle$ of weight at most 23, with exact rational discovery as
the primary objective. The first direct-search target is the goal-clean
weight-23 stratum

$$
(q_{\rm goal},z,u,s)=(0,0,19,4).
$$

This plan supersedes the execution order of `plan-6.md`. It does not rebuild
the Plan-6 artifacts that already work: the 91,125-column compiler and local
tables, the order-1,296 target action, the bounded-verified closure-oracle
prototype, the signed-incidence engine and exact realization gate, the
naive-27 and block-26 fixtures, and the verified $U_3$ move catalog. Plan 7
connects those artifacts into live search paths and supplies the reductions
that Plan 6 left out.

The critical change is that an arbitrary DFS node prefix is no longer a unit
of scientific progress. The direct-search unit is

```text
(goal-pair matching orbit,
 concrete seed-tuple orbit,
 deterministic completion-backend interval).
```

Plan 7 has two executable discovery lanes:

```text
Lane A — known-start descent
    naive-27 or block-26
      -> verified U3 null moves
      -> weight/barrier-capped exact-word traversal
      -> independent candidate gate

Lane B — orbit-first direct completion
    branch arithmetic
      -> goal-pair matching orbit
      -> concrete seed tuple under its setwise stabilizer
      -> active domains, ports, closure, and propagation
      -> residual span and projected sign feasibility
      -> deterministic hash/MITM fringe decoder
      -> independent candidate gate
```

A vertical slice of Lane B must work end to end before any large weight-23
run. Building another isolated API, recording another arbitrary bounded
prefix, or merely locating a new bottleneck is an implementation milestone,
not success of this plan.

---

## 2. Fixed mathematics and the Plan-6 baseline

For $U_3$,

$$
|U_3|=45^3=91{,}125,
\qquad
(N_0,N_1,N_2)=(72{,}441,17{,}685,999).
$$

If a weight-$r$ word contains $z,u,s$ zero-, one-, and two-goal columns, then

$$
z+u+s=r,
\qquad
s-z=27-r+2q_{\rm goal}.
$$

At weight 23, the goal-clean strata are

$$
q_{\rm goal}=0,
\qquad
s=z+4,
\qquad
u=19-2z,
\qquad
0\le z\le9.
$$

The $z=0$ row is a discovery priority, not the whole clean weight-23 locus.
Also, $q_{\rm goal}=0$ proves only goal cleanliness. Junk cleanliness still
requires every touched junk cell to have multiplicity two.

The failed Plan-6 run fixes the baseline that every replacement must beat:

- the unquotiented root branching factor is exactly $729=655+74$;
- the tight row contains
  $$
  \binom{27}{8}\frac{8!}{2^4 4!}=233{,}107{,}875
  $$
  unordered four-pair goal matchings before concrete seed choices;
- positional arithmetic gives at least $10^{60}$ goal-incidence-compatible
  leaf sequences before junk-multiplicity and final-syndrome constraints;
- 93,764 of 100,000 replayed nodes were rejected only by
  $\operatorname{pop}(R)>8k$;
- no terminal word was reached, the first-unvisited cursor remained at depth
  21 of 23, and every structural counter except the Hamming floor was zero in
  the replayed prefix; and
- the residual decoder, closure oracle, matching symmetry, sign projection,
  and move catalog existed beside the search rather than inside it.

The transferable $U_2$ mechanism is equally specific. Fixing a completing
seed exposed 288 admissible cover-one columns and a 42-column port-touching
subbranch. MITM found the unique completion inside that subbranch; independent
global classification, not the port restriction, excluded other optima. The
raw post-seed trellis still aborted. Plan 7 therefore transfers the sequence

```text
structural commitment -> measured residual pool -> middle split,
```

not the claim that seeds, ports, trellises, or ISD work by themselves.

Finally, syndrome-only quotienting by the full $U_3$ kernel, and any label
that identifies a certified weight-3/4 null move, fails the available
$d(D)>46$ aggregation guard at radius 23. Any other lossy quotient needs its
own collision theorem or a specified subcode with verified minimum preimage
weight greater than 46. Exact full-state memoization and canonicalization
under a verified group action remain sound.

---

## 3. Claim and mode discipline

### 3.1 Search modes

The three modes retain their distinct meanings:

- **`clean-signable`** is the primary rational-discovery mode. Compiler-proven
  closed subsystems may be pruned by a replayable charged sign dependency.
  A completed interval excludes only clean signable, hence clean rationally
  liftable, completions in that interval.
- **`clean-complete`** enumerates the clean locus and records sign feasibility
  without pruning it. Zero sign-prune counts are expected in this mode. Use it
  for a clean-word census, for discovering clean-unsignable supports, and as a
  bounded audit of `clean-signable`.
- **`gf2-complete`** permits goal multiplicities $1,3,5,\ldots$ and junk
  multiplicities $0,2,4,\ldots$, and never uses sign information to prune. A
  chart-local weight exclusion requires every feasible $q_{\rm goal}$ and
  corresponding $(z,u,s)$ branch, not merely the $q_{\rm goal}=0$ compiler.

A partial path leaving the clean locus is transferred to a scoped
`gf2-complete` queue when one exists; otherwise it is recorded as unsearched,
not silently counted as covered by a clean mode. Dirty words remain
export/positive-verification only until a named solver and typed proof format
cover the declared coefficient locus. Timeout, absent adapter, and solver
non-success all mean unknown.

### 3.2 Structural guards

These are correctness rules, not optional warnings:

1. Clean junk incidence is a weighted multigraph and may have parallel cells.
2. Multiplicity two is not closure. A cell is closed only after the active
   domains prove that no future candidate can touch it.
3. Port contact and seed-local slice data are scores, never filters. Port-free
   columns remain until an exact residual, exact-cover, or exhaustion
   certificate removes them.
4. Matchings use the verified target group; concrete seed tuples use the
   matching's setwise stabilizer; a fixed partial word uses its own
   stabilizer. The full group acts on pairs when both objects move.
5. Complementation in capped $U_3$ swaps the $\Phi_3$ and $J+\Phi_3$ cosets.
   It transports neither cleanliness, $\beta_\sigma$, nor rational liftability.
6. The word-local sign obstruction is a charged dependency
   $y\in\ker M_W^{\mathsf T}$ with $y\cdot b_W=1$, not the global $F_7$ minor.
7. Exact $\beta_\sigma$ is not clean feasibility. A high sign budget never
   rejects an otherwise valid realization.
8. A compiler-proven closed unpinned component may be normalized away only if
   the smaller state remains in the search or a completed-state dominance
   certificate covers it. In an exact-weight census it is telemetry; it cannot
   silently delete reducible words from the census.
9. Optional Smith, tangent, budget, and topology computations are post-hit
   diagnostics and cannot gate a verified presentation.
10. Support feasibility may use the verified target action. Orbit-wide
    $L(S)$ or $\beta_\sigma$ claims additionally require an explicit verified
    permutation of entry-sign coordinates preserving $c_g$ and entry Hamming
    weight; otherwise recompute budget data per support representative.

---

## 4. Phase 0 — Freeze the failed baseline and proof contracts

Replay the exact Plan-6 prefix and bind its counters and cursor to the current
dictionary/compiler digests. Preserve it as the dictionary-order control in
all later ordering comparisons.

Define versioned records for:

- a goal-pair matching orbit and its group/stabilizer evidence;
- a concrete seed-tuple orbit;
- an active typed candidate domain;
- a propagated partial state;
- a projected sign state and charged dependency;
- a deterministic residual-decoder interval;
- a move-descent state and parent edge;
- a completed search work unit; and
- a candidate or exclusion certificate.

Every rejecting rule returns a typed reason, its proof scope, and enough
evidence for an independent replay. Every heuristic can be disabled without
changing the enumerated mathematical domain. Time and memory limits end an
interval; they do not define it.

Before seeing pilot results, freeze a resource envelope for production and a
minimum scientifically significant exclusion domain. A single concrete
seed-tuple branch or matching orbit is an integration unit, not such a domain.
The threshold must name an entire clean stratum or a theorem-relevant invariant
family and record its exact raw matching/tuple coverage.

### Exit gate

- The 100,000-node baseline and its exact first-unvisited cursor reproduce.
- New records bind mode, target, dictionary, action, active-domain, closure,
  ordering, and decoder digests.
- A resumed suffix cannot be reported as completion of a root interval.
- No production search is run in this phase.

As soon as this gate passes, run and retain one bounded, nontrivial block-26
move-descent layer. Lane A then continues alongside Phases 1--4; its detailed
contract is in §9.1. It is not delayed until Lane B is production-ready.

---

## 5. Phase 1 — Quotient the positional layer before completion

### 5.1 Exact matching census

Implement a lazy canonical generator for the four-pair matchings of the tight
row under the verified order-1,296 target action. Use canonical augmentation
or a stabilizer chain; materializing all 233,107,875 raw objects is not
required. An independent Burnside calculation fixes the total orbit count.
A deterministic representative sample may feed decoder and vertical-slice
integration while the generator is being exhausted, but the exact global
census must finish before production.

For every representative, record its canonical key, orbit size, setwise
stabilizer, explicit goal pairs, and action digest. Verify

$$
\sum_M |\operatorname{Orb}(M)|=233{,}107{,}875,
\qquad
|\operatorname{Orb}(M)|\,|\operatorname{Stab}(M)|=1296.
$$

Cross-check the exhausted generator by the independent Burnside count or an
independent streaming enumerator. The postmortem's rough $10^5$--$10^6$ orbit
range is not an acceptance value; replace it with the exact census.

### 5.2 Concrete seed tuples

For each matching representative, choose one two-goal column for each pair
and quotient the tuple only by the matching's setwise stabilizer. Apply only
exact contradictions at this layer, including duplicate columns, already
impossible clean multiplicities, and empty typed domains.

Each tuple record contains:

- its four canonical seed indices and tuple stabilizer;
- residual syndrome and exact cell multiplicities;
- seed junk cells and their multiplicities;
- one-goal domain for every uncovered goal;
- active-domain digest and residual-span rank;
- number of open and compiler-proven closed cells; and
- exact or proved upper/lower positional work estimates.

### 5.3 Port and width census

For every tuple-orbit type, or for a deterministic stratified pilot when an
exact all-tuple census is too costly, measure:

- the fraction of each 655-column per-goal pool touching at least one seed
  junk cell and the full footprint distribution;
- domain reduction caused by clean saturation;
- odd junk cells and forced-candidate counts;
- active-pool rank and the first depth at which residual span loses rank;
- open sign variables, projected rows, and reduced factor-graph width; and
- expected decoder table sizes;
- the orbit-weighted fraction killed at the root by propagation, capacity, or
  span; and
- bounded decoder hit/empty rates, explicitly labelled as an existence-density
  prior rather than a proof.

This is the missing $U_3$ analogue of the measured $U_2$ port layer. It may
justify an ordering or an exact reduction; it does not assume a port theorem.

### Exit gate

No unquotiented goal-first DFS remains on the production path. Integration may
use the fixed deterministic sample, but production requires the exhausted
matching manifest, exact orbit sums, and replayed stabilizers. Every Lane-B
work unit begins with a canonical matching and seed tuple. If sampled cost
strata do not support a bounded completion projection against the Phase-0
resource envelope, strengthen the backend before starting a larger prefix.

---

## 6. Phase 2 — Build and connect the fringe decoder

The completion search must hand off every state with
$z'+u'+s'\le2$; raw DFS is forbidden below this threshold.

For one remaining column, use an exact mask lookup. For two remaining columns,
build a mask-to-candidate table for one typed active domain and probe the other
with `residual XOR mask`. Enforce distinctness, remaining bucket counts,
canonical order, and pairwise cell-cap compatibility. For a same-domain pair,
retain only $j>i$. This costs

$$
O(|A|+|B|+\text{hits})
$$

for a complete table/probe interval, rather than enumerating
$\binom{|A|}{2}$ pairs.

Larger handoffs may use split MITM, exact cover, or structure-restricted ISD
only through the same bounded interface. Replayability is algorithm-neutral:

- candidate lists and left/right split have canonical digests;
- table keys and collision lists have a canonical sort order;
- a shard is an atomic `(completed table-key prefix, probe interval)`
  partition;
- the cursor names build/probe phase, completed table-key prefix, probe
  interval, and collision-list offset;
- the first-unvisited key/ordinal is explicit; and
- disjoint intervals concatenate without gaps or duplicates.

If a table exceeds memory, split by a stable syndrome-key prefix or use a
deterministic external sort. Do not fall back to lexicographic combination
unranking merely because it has a simpler cursor.

### Exit gate

- Hash/MITM reproduces the unique completion of the 42-column $U_2$ port
  control.
- It agrees with brute force on bounded $U_3$ domains for remaining weights
  zero, one, and two.
- Split and resumed intervals reproduce the unsplit hit set exactly.
- Every returned subset is independently re-XORed and rechecked against the
  typed domains and multiplicity cap.
- A search integration test proves the decoder, not DFS, owns the fringe.

---

## 7. Phase 3 — Connect the live completion kernel

### 7.1 Required partial state

A Lane-B partial state contains at least:

- selected columns, $(z',u',s')$, uncovered goals, and residual syndrome;
- canonical matching, seed tuple, current stabilizer, and work-unit key;
- typed active domains and inverted cell-to-domain touching bitsets;
- cell multiplicities, saturated cells, odd junk cells, and a forced queue;
- proof of which cells are closed;
- a partial bipartite incidence object containing gadget vertices and touched
  cell nodes labelled by current multiplicity, together with goal pins and
  open boundary occurrences; in clean mode, a compiler-proven closed twofold
  junk-cell node may be suppressed to a weighted multigraph edge, while higher
  even multiplicities remain explicit cell nodes; $\Gamma_W$ is formed only
  for a completed clean word or a proved closed twofold subcomponent;
- complete local rectangle rows, open boundary occurrence bits, closed-cell
  demands, and an exact projected sign system;
- selected profile-$111$ parity and reachable remaining parities;
- active-pool residual-span data;
- the explicit local-energy score; and
- an exact cursor or decoder interval.

Dropping a field requires proving that it is reconstructible from the stored
state and bound digests. The six-field Plan-6 state is not sufficient.

### 7.2 Fixed-point domain propagation

After every committed or forced column:

1. update quotas, residual, multiplicities, and active typed domains;
2. in clean mode, remove every candidate touching a multiplicity-two cell;
3. for each multiplicity-one junk cell, count active touching candidates;
4. reject if that count is zero and force the candidate if it is one;
5. apply all forces to a fixed point, detecting conflicting quotas or columns;
6. close a cell only when its active touching intersection is empty; and
7. pass newly closed cells to the sign projection and component tests.

The closure oracle is the shared service for domains, junk propagation, sign
demands, and essentiality. Tests that assert `closure_oracle_used: False` must
be replaced by full recomputation comparisons.

### 7.3 Sound cuts, in increasing measured cost

1. **Exact quota/domain failure and clean overflow.** These remain the first
   checks.
2. **Odd-$111$ feasibility.** A completed clean word has
   $$
   \sum_g|B_g|=27+2|E_{\rm junk}|\equiv1\pmod2.
   $$
   Only profile 111 has odd box size, so its final count is odd. A partial
   state prunes only when no assignment from its remaining typed domains can
   repair the selected parity; the running XOR alone is not a rejection. Use
   this cut in clean modes. Enabling it elsewhere requires a separate proved
   and tested extension of the invariant.
3. **Typed junk capacity.** With $R_{\rm junk}$ the residual off the goal
   cells, require
   $$
   \operatorname{pop}(R_{\rm junk})\le8z'+7u'+6s'.
   $$
   On the tight row this becomes $7u'+6s'$. Sharpen it with actual
   profile/domain capacities when those maxima are proved.
4. **Closed unpinned component.** In clean discovery, a selected component
   $C$ is support-null only when it has no goal occurrence, every cell it
   touches is compiler-proven closed, every junk cell is twofold entirely
   inside $C$, and no open boundary occurrence exits $C$. In
   minimal/at-most-weight discovery continue from the normalized state
   $S\setminus C$, updating weight, $z$, quotas, residual incidence/sign state,
   and exact-state deduplication keys; remove the old state only with a
   dominance certificate naming that continued or already completed normalized
   state. Otherwise record telemetry. Exact-weight and `gf2-complete` censuses
   retain the unreduced state unless a separate reduction theorem applies.
5. **Residual span.** Reject when the residual is outside the GF(2) span of
   the active candidate masks. Return an orthogonal left witness bound to the
   active-domain digest. Measure the rank-cliff depth and enable per-node
   elimination only where saved work exceeds its cost.
6. **Incremental sign feasibility.** In `clean-signable`, reject only through
   the closure/projection chain below. In other modes it is telemetry.
7. **Fringe takeover.** Invoke the hash/MITM backend before making another
   DFS child when the configured threshold is reached.

The old $\operatorname{pop}(R)>8k$ bound may remain as a cheap general
fallback, but it is no longer the only residual structure.

### 7.4 Closure-to-sign chain

Use the theory-3 factorization $M_W=Q_WB_W$ with term gauges removed locally:

```text
active domains
  -> conservative closure proof
  -> closed goal pins and junk anti-match demands
  -> complete rectangle-flatness rows
  -> exact existential projection onto retained boundary variables
  -> feasibility or charged dependency
```

A rectangle row crossing the frontier is retained in full or exactly
projected; it is never truncated. A junk anti-match demand is permanent only
when that cell is closed at multiplicity two. An inconsistent projected
system prunes a `clean-signable` subtree only after an independent verifier
rebuilds the closed subsystem and checks

$$
M^{\mathsf T}y=0,
\qquad
y\cdot b=1.
$$

The certificate binds the partial branch, active domains, closure evidence,
row order, retained-variable order, and matrix/demand digest.

Required partial-word controls include a satisfiable leader path, a genuinely
open crossing rectangle, a later candidate that disproves multiplicity-based
false closure, a cascading junk force, the toggled-demand negative, and the
glued-box charged-dependency negative. Each incremental state must agree with
a full rebuild on exhaustive $U_2$ and bounded $U_3$ suffixes.

### 7.5 Explicit local-energy score

Let $A_St=b_S$ be the exact projected partial sign system. For each selected
gadget $g$, compute a local set satisfying

$$
\mathcal F_g(S)\supseteq
\pi_g\{t:A_St=b_S\},
$$

with equality when the local existential projection is computed exactly. An
over-approximation is allowed; every globally extendable local state must be
retained. Never derive $\mathcal F_g(S)$ from arbitrary pivot assignments or
one chosen projected solution. Define

$$
L(S)=\sum_{g\in S}\min_{t\in\mathcal F_g(S)}c_g(t),
$$

relaxing every still-open cross-gadget coupling not present in the projection.
Every full signing restricts to an allowed local state, so $L(S)$ is a lower
bound on the contribution of the committed gadgets. Validate
$L(S)\le\beta_\sigma(W)$ on all completed controls. Use it to order states;
use it to prune only in a separately declared sign-budget-cap experiment and
only under a signed-Hamming-preserving symmetry scope. A high value never
blocks construction of an exact clean lift.

### Exit gate

Every rule has an exhaustive small-domain oracle comparison, a replayable
proof scope, a separate call/prune/time counter, and a feature flag. The
positive naive-27/block-26 fixtures and the negative partial fixtures traverse
the same live interfaces used by production search. Rank, sign, and energy
may be disabled if measured cost outweighs benefit; active-domain propagation
and decoder integration may not be bypassed.

---

## 8. Phase 4 — Benchmark ordering and decide whether DFS is viable

Compare deterministic policies on the same stratified set of canonical seed
tuples:

- the Plan-6 dictionary-index control;
- port-touching/junk-conflict first;
- smallest active goal or junk domain first;
- maximum immediate closure or unit propagation;
- maximum residual-rank drop;
- maximum sign-row activation; and
- a fixed hybrid with declared tie-breaks.

Stratify pilots by matching stabilizer, concrete seed footprint, active-pool
size, residual rank, and projected sign width. Do not select only favorable
tuples. Record by depth:

- active branching factor and nodes before decoder handoff;
- decoder calls, table/probe work, and completed intervals;
- closures, forced columns, overflows, parity/capacity failures, span failures,
  component reductions, and sign failures;
- maximum open-cell and projected-variable counts;
- reduced factor-graph/treewidth estimates;
- peak memory and time per completed canonical work unit; and
- terminals and independently verified hits.

Select the production policy by a predeclared throughput metric—exact raw
matching/tuple coverage per unit work, weighted by orbit sizes and subject to
the declared memory limit—not by canonical-branch count or the first lucky
hit. Freeze only the selected policy and its tie-breaks into the compiler
digest.

### Production-search viability gate

No large tight-row shard begins until:

1. the matching-orbit census and concrete-tuple stabilizer checks pass;
2. active-domain propagation and closure agree with brute force;
3. the live search calls and exhausts hash/MITM intervals at the fringe;
4. every structural rule fires on a targeted fixture and has correct
   mode-specific behavior;
5. a block-26 restricted control containing deterministic distractors exercises
   nontrivial branching, active-domain mutation, at least one force or closure,
   decoder takeover, terminal replay, and the exact sign/realization gate;
6. at least two orderings have comparable width/cost measurements;
7. nontrivial real work units from every predeclared active-pool/width cost
   stratum, including the upper tail, survive root checks and complete through
   the fringe backend; and
8. orbit-size-weighted pilot measurements give a bounded resource projection
   for the smallest scientifically significant domain allowed by §16, against
   the resource envelope frozen in Phase 0.

If items 7--8 fail, replace the backend with a larger MITM, exact-cover, SAT,
or structure-restricted ISD split. Do not answer a high-width result by
increasing an arbitrary node cap. A SAT/ILP backend must give a bijective
encoding of its canonical work interval, reconstruct every model
independently, and emit an independently checked proof object for rejection
(for example LRAT for SAT or a named exact rational ILP certificate). Timeout
or bare solver `UNSAT` is unknown.

---

## 9. Phase 5 — Production form of the two discovery lanes

### 9.1 Lane A: move-catalog descent

The initial block-26 layer starts immediately after Phase 0 and continues
alongside Phases 1--4. Phase 5 widens that traversal and adds naive-27, using
only verified $U_3$ null moves. Search exact word supports; do not memoize a
syndrome or lossy kernel label.

For a fixed start use its stabilizer. If starts and current words both move,
canonicalize the pair under the full verified group. Generate parent
certificates and keep deterministic queues under successively widened:

- atom-depth cap;
- maximum word weight along the path;
- start-relative insertion-buffer cap, defined explicitly as
  $|W\setminus W_0|$; and
- optional zero-goal and dirty-cell caps, recorded as different quantities.

Each descent record binds the start/current pair canonicalization scope, exact
cap vector and widening ordinal, queue priority and tie-breaks, canonical
full-support visited keys, any dominance rule, every admitted state's parent
certificate, and an exact unvisited queue snapshot or deterministic queue
partition.

These controls are not conflated with $\beta_\sigma$. Signed atom transport is
used only when a verified lift anti-matches the current signing. Failure to
anti-match does not remove the support transition: solve every clean endpoint
independently. A claimed rational path requires every signed transition to be
verified; a rational endpoint requires only its independent clean solve.
A weight-four move may be replaced by two weight-three moves only when the
intermediate support remains in the declared clean/signed path domain.

Because the verified $U_3$ move catalog is an incomplete kernel subcatalog,
this lane is for discovery and catalog/start/barrier-scoped measurements. Its
exhaustion cannot exclude a chart branch. `moves-check` alone does not satisfy
this phase; at least one bounded descent layer must actually be traversed and
its exact frontier retained.

### 9.2 Lane B: orbit-first completion

For each canonical work unit:

1. select a matching orbit;
2. select a concrete seed-tuple orbit under its setwise stabilizer;
3. commit every seed before the one-goal completion;
4. build the active typed domains and run propagation to a fixed point;
5. apply the arithmetic, component, span, and scoped sign rules;
6. choose the next domain using the measured production ordering;
7. orbit-reduce candidate choices by the current partial-state stabilizer using
   canonical augmentation, verify orbit sums on bounded domains, and update
   the stabilizer after commitment; if this quotient is omitted, enumerate all
   choices and include the duplication factor in work estimates;
8. transfer the fringe to hash/MITM at the mandatory threshold; and
9. send every returned support through the independent candidate gate.

The primary run uses `clean-signable`. Matched bounded `clean-complete` audits
are regression evidence and retain the possibility of finding a
clean-unsignable support; only exhaustive completion of the identical subtree
interval provides an enumerative cross-check. The independently replayed
charged dependency is the proof for each sign-pruned subtree. An exclusion
statement always names its mode.

A seed-tuple branch is exhausted only when all of its deterministic completion
intervals are complete. A matching orbit is exhausted only when all concrete
tuple orbits and completion intervals are complete. Resource exhaustion emits
the exact first-unvisited key and makes no broader claim.

---

## 10. Independent candidate gate

Every completed support follows one path:

```text
independent 729-coordinate GF(2) replay
  -> recompute (r,z,u,s,q_goal), profile, and all multiplicities
  -> clean or dirty
     -> clean: solve M_W x = b_W
        -> feasible: construct unit +/-1 coefficients
                     and verify all 729 integer Brent equations
        -> infeasible: independently verify a charged dependency
     -> dirty: canonical export, or a named positive solver adapter
```

On a clean support, sign feasibility is equivalent to rational liftability,
and a solution is already an exact $\{\pm1\}$ realization. A charged
dependency proves rational unliftability only for that fixed clean support.
Dirty non-success remains unknown.

Budget, oriented Smith data, grounded Gram data, tangent calculations, corpus
comparison, and topology are optional after this gate. Their caps or failures
cannot discard the support or its exact realization.

---

## 11. Conditional LP lane

The current Delsarte/MacWilliams code is $U_2$-specific, and its corrected
outer relaxation has a known underdetermined primal counter-witness. There is
no installed $U_3$ LP and no LP for the nonlinear clean locus.

Use the following kill-switch:

1. reproduce the existing $U_2$ counter-witness;
2. add the proved palindromy constraints and test it again;
3. if the witness remains feasible, record that the relaxation is still
   underdetermined and stop the LP lane;
4. if the witness is eliminated, recompute the $U_2$ relaxation with exact
   rational primal/dual certificates and require a genuinely useful bound;
5. only then consider a tandem $\Phi_3$/$J+\Phi_3$ $U_3$ relaxation; and
6. prove that every word in its declared GF(2) scope maps to a feasible LP
   point, validate the fixtures, and accept a bound only with an independently
   checked exact rational dual certificate.

Cross-coset palindromy is an L0 coding constraint. It does not encode
$q_{\rm goal}=0$, junk cleanliness, signability, or $\beta_\sigma$. Unless
those nonlinear restrictions are explicitly and soundly added, do not call
the result a bound on the clean locus.

This lane follows the quotient and decoder work and never blocks them.

---

## 12. Widening order

Widen only after Lane B passes the orbit-weighted production viability gate:

1. finish the tight $(z,u,s)=(0,19,4)$ goal-clean stratum in the declared
   mode;
2. generalize the matching/tuple layer to clean $z=1,\ldots,9$, retaining
   $8z'+7u'+6s'$ in the junk-capacity bound;
3. search clean weights 22 down to 19 if rational discovery remains the
   objective;
4. introduce `gf2-complete` only for an explicitly declared chart-exclusion
   objective;
5. treat $q_{\rm goal}>0$ and junk-dirty loci as separate GF(2)/export-only
   work until the dirty realization lane is complete; and
6. treat weights 18 down to 14 as separately labelled characteristic-two
   chart experiments.

Any clean signable result below weight 19 constructs a rational
$\{\pm1\}$ realization and immediately pauses the run for an implementation
and rational-lower-bound scope audit.

No weight-23 clean exclusion follows from $z=0$ alone. No global GF(2)
exclusion follows from a clean mode. No cap-two GF(2) result is promoted to an
unrestricted rational-rank lower bound.

---

## 13. Reproducibility and rollback

Every work record contains:

- dictionary, compiler, target-action, move-catalog, and closure digests;
- mode, target, branch scalars, objective, and proof scope;
- matching and concrete seed-tuple keys, orbit sizes, and stabilizers;
- active-domain, ordering-policy, projected-sign, and rank-basis digests;
- deterministic DFS/table/probe interval and exact first-unvisited key;
- for Lane A, start/current pair scope, cap vector and widening ordinal, queue
  policy, full-support visited-key scheme, parent evidence, and remaining
  deterministic queue frontier;
- calls, rejections, time, and certificate digest for every rule;
- decoder build/probe counts and peak memory;
- terminals, hits, and independent verification status; and
- the root intervals whose union is claimed complete.

Rollback is explicit:

| failure | response |
|---|---|
| orbit sums, canonicalization, or stabilizers disagree | stop Lane B; debug on unreduced controls; no production quotient |
| decoder disagrees with brute force | invalidate affected intervals and stop Lane B |
| closure, propagation, rank, or sign certificate fails replay | disable the rule, invalidate its shards, and replay from their recorded starts |
| sign projection is too costly but remains sound | fall back to `clean-complete` plus terminal sign solves; make no sign-pruned claim |
| rank tests cost more than they save | activate only after the measured rank cliff or disable them |
| LP lacks an exact useful dual certificate | telemetry only; do not port it to $U_3$ |
| a deterministic table exceeds memory | split or externally sort exact key intervals |
| ordering/compiler digest changes | do not resume old frontiers under the new digest |
| pilots across the cost strata or the weighted resource projection fail | replace the backend; do not enlarge an arbitrary DFS prefix |
| a dirty hit has no solver adapter | retain its export and report liftability unknown |
| move descent exhausts a cap | report only its catalog/start/barrier-scoped result |

The enabled-rule set and every feature flag belong to the search-configuration
digest. Disabling or enabling a rule requires a fresh ordering tournament and
production viability check before new shards; old cursors are not resumed
under the new digest.

---

## 14. Plan-6 failure coverage

| Plan-6 failure | Plan-7 prevention |
|---|---|
| Scalar arithmetic stopped before positional scale | Exact matching, concrete-tuple, pool, and orbit counts precede search |
| The 233M matching layer remained inside one tree | Matching orbits are mandatory roots; tuples use setwise stabilizers |
| Dictionary order was junk-last and unbenchmarked | A stratified ordering tournament precedes the production digest |
| The $U_2$ port engine was misidentified as a trellis | Measure seed-conditioned $U_3$ ports/pools, then use a middle split |
| Full-kernel/short-move labels fail the available distance guard | Require a separate collision theorem for any other lossy quotient; retain exact-state and symmetry paths |
| The only live bound was $\operatorname{pop}(R)>8k$ | Add odd-111 feasibility, typed junk capacity, span, closure, and sign cuts |
| DFS stalled with two columns remaining | Mandatory one-/two-column hash takeover, with larger deterministic MITM allowed |
| Lexicographic replay semantics displaced MITM | Canonical table buckets and probe intervals make replay algorithm-neutral |
| Residual decoder and DFS were disjoint | The live completion interface calls the decoder at its threshold |
| Closure was verified but disconnected | One active-domain service drives saturation, units, closure, signs, and components |
| Junk parity had no unit propagation | Multiplicity-one cells force their unique active touching candidate |
| Incremental sign pruning was absent | Implement closure $\to$ demands $\to$ exact projection $\to$ charged dependency |
| Theory had no partial-word examples | Required positive, crossing-row, false-closure, force, and negative fixtures |
| The valid odd-111 cut was hidden by a blanket profile guard | Use the proved parity only when remaining domains cannot repair it |
| Closed unpinned components were post-hit telemetry | Use them with explicit minimal-discovery scope and exact closure proof |
| Local energy was promised without a formula | Use the full-table relaxed sum $L(S)$ as an explicit ordering lower bound |
| Coding machinery remained at $U_2$ | Measure and certify active-pool residual-span failures in $U_3$ |
| LP was cited despite its own counter-witness | Palindromy test is a kill-switch before any $U_3$ LP work |
| The move catalog was checked but never traversed | Known-start move descent is a first-class executable lane |
| Barrier and buffer data were parked as telemetry | They are separate declared caps and queue coordinates in Lane A |
| Dirty lifting was not end to end | Keep dirty work export/positive-only and off the rational critical path |
| Components passed tests without composing | A vertical slice and real completed seed-tuple unit gate every scaled run |
| A new bottleneck counted as success | Overall success requires a verified object or complete canonical exclusion |
| SAT/ILP fallback had no proof contract | Require bijective interval encoding, model replay, and a named independently checked rejection proof |

---

## 15. Immediate implementation order

1. Replay and freeze the Plan-6 baseline, proof records, resource envelope,
   and scientific-significance threshold.
2. Immediately traverse one nontrivial bounded block-26 move-descent layer;
   continue Lane A alongside the direct-search work.
3. Build the lazy canonical matching/tuple generator and independent Burnside
   count, then freeze a deterministic stratified integration sample.
4. Replace the two-column residual enumeration with deterministic hash lookup
   and connect the handoff using that sample.
5. Connect active-domain closure and junk-cell unit propagation to every state
   mutation.
6. Add odd-111 feasibility, the typed junk-capacity bound, normalized
   closed-unpinned handling, and residual-span certificates.
7. Implement the closed-demand projection chain and its partial-word fixtures;
   run rational discovery in `clean-signable`, not `clean-complete`.
8. Define and validate the existentially relaxed $L(S)$ from the existing
   complete local tables.
9. Pass a distractor-bearing matching-to-terminal vertical slice through the
   independent decoder and candidate gates.
10. Exhaust the global matching generator, enumerate concrete tuple orbits,
    and finish the exact orbit/stabilizer manifest required for production.
11. Measure seed-conditioned ports, active pools, residual ranks, root-cut
    fractions, decoder rates, and frontier widths across all cost strata.
12. Run the orbit-weighted ordering tournament and enforce the production
    viability projection before scheduling tight work units.
13. Run the LP kill-switch independently; widen strata or modes only in the
    order of §12.

## 16. Scientific success criteria

Plan 7 succeeds scientifically when it produces at least one of:

- a new coefficientwise verified cap-two GF(2) word of weight at most 23,
  canonically shown distinct from known fixtures/results under the verified
  support action;
- an exact new $\{\pm1\}$ or rational realization of weight 19 through 23,
  with the same canonical novelty comparison where support symmetry applies;
- the first clean-but-unsignable support with a replayable charged dependency;
- an independently replayable exclusion of a predeclared scientifically
  significant domain: an entire clean $z$-stratum, the complete tight
  stratum, or a theorem-relevant invariant family whose exact raw
  matching/seed-tuple coverage and minimum significance threshold were frozen
  in Phase 0; or
- an exact rank, sign, proof-producing SAT/ILP, or validated LP certificate
  excluding the same class of predeclared significant domain.

A completed move-descent cap is a useful catalog-scoped result but not a chart
exclusion. Excluding one concrete seed-tuple branch or one matching orbit is a
viability milestone, not scientific success. Infrastructure, a faster
arbitrary prefix, nonzero prune counters, or another measured bottleneck do
not by themselves satisfy these criteria.
