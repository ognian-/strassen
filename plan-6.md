# Plan 6 — Signed-incidence-first $U_3$ discovery

## 1. Objective and status

Search the support-at-most-two chart $U_3$ for low-weight presentations of
$\langle3,3,3\rangle$, with weight 23 as the first discovery target. Here
$r=|W|$ is word weight, equivalently the number of distinct nonzero Brent
slots in the chart. A weight-$r$ presentation proves tensor rank at most $r$;
it does not prove that the tensor rank is exactly $r$.

The repository records the characteristic-zero window
$19\le R_{\mathbb Q}(\langle3,3,3\rangle)\le23$. Accordingly, weights
23 down to 19 are the ordinary rational-discovery range. The incidence floor
14 is only a cap-two GF(2) statement; weights 18 down to 14 form a separate
characteristic-two experiment unless the hypotheses of the rational lower
bound are independently reopened. A clean signable word below 19 would
produce a rational $\{\pm1\}$ algorithm and must trigger an immediate
implementation and literature-scope audit.

Every returned object must be one of:

1. a coefficientwise verified GF(2) presentation;
2. a coefficientwise verified exact $\{\pm1\}$ or rational realization;
3. a charged-dependency certificate proving that a clean support has no
   rational realization;
4. an independently replayable exhaustive exclusion of a stated branch; or
5. a plainly bounded experiment whose unvisited frontier is recorded.

This plan supersedes `plan-6-old.md`. That file was never implemented, so no
phase in it is treated as complete. The present source of truth is:

- `theory-2.md` for incidence buckets, seeds and ports, exact chart symmetry,
  atom/code structure, search reductions, and scope guards;
- `theory-3.md` for signed incidence, clean/dirty routing, local flatness and
  energy, symmetry quotienting, realization tori, and corrected obstruction
  theory;
- the executable fixtures named below for regression evidence.

The critical path is

```text
freeze exact fixtures
    -> extract a reusable signed-incidence engine
    -> compile U3 columns, branches, and verified symmetries
    -> search q_goal=0 branches in structural order
    -> independently verify every GF(2) hit
    -> clean: decide signability and construct a ±1 realization
       dirty: export a precisely scoped nonlinear lift problem
    -> compare, exhaust stated branches, and feed results back into theory
```

The first implementation fact to keep visible is that `u3_search.py` currently
provides only the canonical dictionary, summary, and final candidate verifier.
It does not yet contain the branch compiler or a search engine.
`u3_lift.py` provides a bounded fixed-support signed-factor/rational-term-scalar
export and an exact returned-certificate verifier; it has no installed solver
adapter and is not a complete arbitrary-rational-support solver.

---

## 2. Exact starting point

### 2.1 Dictionary and branch arithmetic

For $n=3$, each factor has 45 nonzero coordinate forms of support one or two,
so

$$
|U_3|=45^3=91{,}125.
$$

The expansion map has rank 729 and kernel dimension 90,396. The target
$\Phi_3$ has 27 goal cells. Relative to those cells, the exact incidence
buckets are

$$
(N_0,N_1,N_2)=(72{,}441,17{,}685,999),
$$

and no cap-two column meets more than two goals. If a weight-$r$ word contains
$z,u,s$ zero-, one-, and two-goal columns, and $q_{\rm goal}$ counts extra
pairs on goal cells, then

$$
z+u+s=r,
\qquad
s-z=27-r+2q_{\rm goal}. \tag{1}
$$

The variable is called $q_{\rm goal}$ throughout this plan; it is not a count
of junk cancellations. Solving (1) with $z+u+s=r$ gives

$$
s=z+27-r+2q_{\rm goal},
\qquad
u=2r-27-2z-2q_{\rm goal},
$$

so nonnegativity implies

$$
r\ge14,
\qquad
z\ge0,
\qquad
q_{\rm goal}\ge0,
\qquad
z+q_{\rm goal}\le r-14.
$$

At weight 23, the goal-clean strata have

$$
q_{\rm goal}=0,
\qquad
s=z+4,
\qquad
u=19-2z,
\qquad 0\le z\le9. \tag{2}
$$

The familiar tight stratum $(z,u,s)=(0,19,4)$ is only the first row of (2).
Its 23,023,000 joint incidence/profile histograms are coarse branch
descriptors, not candidates, coverage proofs, or signability proofs.

For a complete exclusion at weight $r$, every feasible value of
$q_{\rm goal}$ and every corresponding $(z,u,s)$ must eventually be covered.
For discovery, $q_{\rm goal}=0$ comes first because it is the only branch on
which goal cleanliness—and hence the complete linear sign theory—is possible.

### 2.2 Clean and dirty words

A $\Phi_3$ word is **clean** when every goal cell has multiplicity one and
every touched junk cell has multiplicity two. Goal cleanliness is equivalent
to $q_{\rm goal}=0$; junk cleanliness is a separate completed-word test.

For a clean word $W$, theory-3 proves

$$
\text{rationally liftable}
\iff
\text{GF(2)-signable}
\iff
\text{has an exact }\{\pm1\}\text{ realization}. \tag{3}
$$

Thus clean candidates do not need a speculative nonlinear lift search. A
linear inconsistency is a complete rational-unliftability certificate for
that fixed support. Dirty words retain higher-multiplicity signed-sum and
magnitude equations; dirtiness routes them to a nonlinear solver and is never
itself a rejection reason.

### 2.3 Calibration fixtures already available

The reusable implementation must reproduce these fixtures before it touches a
$U_3$ search:

- the exact $U_2$ chart tail $W_{0..6}=0,W_7=4$;
- the four leader words and their goal-cube quotient $Q_3/(v\sim\bar v)=W_7$;
- leader ranks $\operatorname{rank}B=22$, $\dim\ker B=14$,
  $\operatorname{rank}M=19$, and $\dim\ker M=17$;
- the decomposition of the sign kernel into 14 term gauges plus three
  relative diagonal-sandwich directions;
- eight gauge-quotient occurrence classes, with two starting at entry weight
  6 and six at weight 8;
- the full low leader enumerator and the two rim-orientation minimizers;
- the fixed-seed port controls: 288 admissible cover-one gadgets, 42
  port-touching gadgets, nine incidences per port, every recorded footprint
  type, and the unique completion inside that restricted branch;
- the completing seed orbit and its non-completing local-signature twin;
- the clean multigraph counterexample with a two-cell parallel meet;
- the auxiliary-unsigned versus oriented Smith distinction on the 143-class
  control census;
- the order-48 cube action and its central inversion; and
- the grounded-Laplacian identity and leader determinant/Smith data.

There are also two $U_3$ positive fixtures:

1. the naive weight-27 singleton presentation, which is clean, all-positive,
   and has no junk edges;
2. the verified weight-26 Strassen-corner plus 19-singleton fringe
   presentation whose historical construction appears in `laderman_link.py`.
   It is clean; its signed-incidence system is the $U_2$ leader component plus
   19 pinned isolated vertices, so it must inherit an exact unit realization
   and budget six.

The import-safe weight-26 regression must additionally check

$$
|E|=93,
\quad |O|=51,
\quad \operatorname{rank}B=41,
\quad \dim\ker B=52,
$$

$$
\operatorname{rank}M=38,
\quad \dim\ker M=55,
\quad \dim(\ker M/\ker B)=3,
\quad \beta_\sigma=6,
$$

and

$$
L^\pm=L^\pm_{\rm leader}\oplus I_{19},
\qquad
\det L^\pm=13{,}500.
$$

The old unsigned support Gram has determinant 18,900; this fixture must not
conflate it with $L^\pm$ or with either sign-character matrix.

The second fixture is the first end-to-end test that the new engine works at
$n=3$ rather than merely reprinting $U_2$ tables.

---

## 3. Governing scope guards

These are implementation constraints, not optional prose qualifications.

1. **Clean is not partial linear.** Clean junk incidence is a loopless
   weighted multigraph and may contain parallel cells. No simple-graph
   assumption may enter the compiler or DP.
2. **Coverage two is not closure.** A cell becomes closed only when the
   compiler proves that no unchosen candidate can touch it. A later third
   cover makes the final word dirty; it does not retroactively make a
   coverage-two equation safe to prune on.
3. **Search modes determine sound pruning.** A clean-only mode may forbid a
   third junk cover and scope its exclusion to the clean locus. An
   all-GF(2) mode must retain even junk multiplicities $4,6,\ldots$. A
   sign-pruned mode excludes only clean signable/rational completions and
   cannot support a GF(2)-complete claim or a census of clean-unsignable
   words. Every shard records its mode.
4. **Profiles are annotations, not sufficient states.** The profile
   curvature count
   $$h_{122}+h_{212}+h_{221}+4h_{222}$$
   is an unreduced row count. Pins, actual junk cells, row dependencies, and
   local costs remain column-specific.
5. **Ports are annotations, not a completeness filter.** A port-free column
   can participate in an XOR cancellation among several columns. Retain the
   port-free residual pool unless a branch-specific syndrome or exhaustive
   certificate removes it. The $U_2$ 42-column port branch was proved locally
   unique; global classification, not injectivity, excluded other optima.
6. **Use full local state tables.** The single-slice pin-free capacity
   $a(g)$ does not give a sound general budget bound, because blocked flips
   may combine to preserve pins. Every bound must be derived from all flat,
   pin-compatible local states.
7. **Feasibility and budget have different complexity.** Clean signability is
   linear algebra. Exact $\beta_\sigma$ is a coset-leader/local-energy
   optimization and is NP-hard for unrestricted systems. Budget computation
   must not block construction of an already valid clean lift.
8. **Separate the integer matrices.** $M_W^+$ is an auxiliary unsigned lift
   of the binary sign matrix. $\widetilde M_W$ is the oriented character
   matrix of the realization torus. Their Smith data must never share one
   field or interpretation.
9. **Do not use $F_7$ as the affine sign test.** The sign obstruction is a
   charged row dependency $y\in\ker M_W^{\mathsf T}$ with
   $y\cdot b_W=1$. The global $F_7$ minor of $M(\varepsilon)$ lives on a
   different ground set and supplies no word-local sign certificate.
10. **Symmetry has a metric scope.** A GF(2) support action may be useful for
   branch deduplication while failing to preserve signed entry supports or
   $\beta_\sigma$. Only an explicitly constructed permutation of entry-sign
   coordinates may quotient entry Hamming weight; diagonal sign translations
   are not Hamming isometries about zero.
11. **Use the stabilizer of a fixed object.** Atom or completion moves around
   a fixed seed/word are reduced by that object's stabilizer, not by a group
   that moves the base object. Full groups act on pairs.
12. **Complement is GF(2)-syndrome-only in $U_3$.** It swaps the $\Phi_3$ and
    $J+\Phi_3$ cosets and may support tandem dual bounds. It neither preserves
    the clean locus nor transports $\beta_\sigma$ or rational lifts.
13. **Kronecker products leave the clean domain.** A junk-by-junk cell is
    fourfold. Grounded/support Gram identities may tensor; the clean sign
    budget does not.
14. **Diagnostics never gate a verified hit.** Oriented Smith forms, exact-Q
    tangent calculations, enumerators, and forest invariants are
    resource-preflighted post-hit analyses. A cap or failure there cannot
    discard a coefficientwise Brent-verified presentation; a modular tangent
    result remains scoped to its finite field.
15. **Topology is downstream.** Grounded-forest data are valid. Goeritz,
    Fox, Arf, smoothing, Reidemeister, unknotting, and cabling statements wait
    for an explicit diagram/rotation-system theorem.

---

## 4. Implementation architecture

Keep `u3_search.py` as the public dictionary/search/verification CLI, but put
the mathematics in reusable modules rather than in verifier scripts.

### 4.1 Reusable signed-incidence module

Create a dimension-independent `signed_incidence.py` (the exact name may
change, but the API boundary should not) with:

- canonical box and occurrence records;
- construction of $E_W$, $O_W$, $C_W$, $B_W$, $Q_W$, and $M_W=Q_WB_W$;
- clean/dirty classification from full cell multiplicities;
- the pinned weighted multigraph $\Gamma_W$;
- local rectangle-flatness matrices and curvature codimensions;
- reconstruction of entry signs from a flat occurrence state, with the two
  term gauges made explicit;
- GF(2) feasibility plus an explicit charged left-dependency on failure;
- local cost tables
  $$c_g(t_g)=\min\{\operatorname{wt}(x_g):B_gx_g=t_g\};$$
- exact small-instance budget enumeration after quotienting all $2|W|$ term
  gauges;
- both $M_W^+$ and $\widetilde M_W$, stored under distinct types or field
  names;
- construction of a unit-magnitude exact realization for a clean solution;
  and
- both Gram forms
  $$L^\pm=D_\Gamma-A_\Gamma+P,
  \qquad L=D_\Gamma+A_\Gamma+P,$$
  their mod-two agreement, and the unpinned-component test.

Every feasibility certificate binds a canonical cell-row order, entry or
occurrence-variable order, dictionary/support digest, and digest of
$(M_W,b_W)$. A vector $y$ without those bindings is not a replayable
certificate.

Generic tree-decomposition budget DP, full enumerators, and oriented Smith
computation are analysis extensions, not prerequisites for the first search.
When implemented, budget enumeration works on gauge-quotient occurrence
classes, convolves local cost polynomials, and splits connected components of
$\Gamma_W$. Raw entry-kernel enumeration is retained only for the small
leader regression.

The module must accept parallel junk cells and must not import
`theory3_extend_check.py` as a library. That script remains a regression
oracle until its general routines have been extracted.

### 4.2 $U_3$ column compiler

Compile each of the 91,125 columns once into a compact immutable record:

- canonical index and three factor supports;
- 729-bit expansion mask and box-cell list;
- goal bucket $0,1,2$ and exact goal pins;
- support profile in the fixed order
  $(111,112,121,122,211,212,221,222)$;
- local rectangle matrix/codimension;
- a reference to the memoized gauge-quotiented local occurrence states and
  their complete cost polynomials; and
- lookup keys needed for goal pairs, ports, junk cells, and symmetry action.

The compiler must recompute the known dictionary size, rank, incidence
buckets, profile totals, and joint incidence/profile matrix. A serialized
cache is optional; if used, it is content-addressed by the canonical column
ordering and is always reconstructible from source.

### 4.3 Branch and search layer

Represent a partial branch by mathematical state, not a raw list of selected
columns:

- $(r,z,u,s,q_{\rm goal})$ and remaining counts;
- a declared mode: `clean-complete`, `gf2-complete`, or
  `clean-signable`;
- for $q_{\rm goal}=0$, the selected disjoint goal-pair matching and
  uncovered goals;
- for $q_{\rm goal}>0$, the 27-entry goal-multiplicity vector, seed-pair
  multigraph with parallel edges, and ordered concrete seed list;
- residual 729-bit syndrome;
- per-cell multiplicity counters plus a proof of which cells are closed;
- seed/port compatibility state;
- complete local flatness rows for every selected gadget;
- goal-pin constraints, one-covered junk boundary occurrence bits, and
  closed two-occurrence anti-match equations, under a canonical orientation
  of each junk cell;
- an exact existential projection to the retained frontier variables—never a
  truncation of a rectangle row that crosses the frontier;
- a sound local-energy relaxation from full local state tables; and
- the stabilizer of the committed structure.

The implementation may split this into `u3_branch.py` and
`u3_completion.py`; `u3_search.py` should expose deterministic CLI commands
that build, search, resume, and independently verify these objects.

### 4.4 Exact realization gate

Every completed word passes through one gate:

```text
729-coordinate GF(2) verification
    -> exact multiplicity/branch recomputation
    -> clean or dirty
       -> clean: signed-incidence solve
          -> feasible: construct ±1 coefficients and verify 729 equations
          -> infeasible: verify and emit y·b=1
       -> dirty: export the declared nonlinear coefficient locus
          -> verify any returned exact certificate independently
```

For a clean word, the generated $\{\pm1\}$ assignment should be converted to
the typed decomposition used by `brent.py`. First add an import-safe canonical
adapter from sorted `u3_search.py` indices to a GF(2) `Decomposition`, with
the same row-major factor-entry order used by the lift interface. Reject zero
terms, duplicates, coefficient/support drift, or inconsistent chart context.
Where practical, package the unit assignment as a `u3_lift.py` certificate so
the independent fixed-support verifier checks the same result through a
second path.

For a dirty word, the current `u3_lift.py` locus requires $\pm1$ on every
prescribed nonzero support entry, zero exactly off that support, and one
nonzero rational scalar per term. It currently verifies feasible assignments
only; no UNSAT result type exists. A separate proof-format-specific interface
must be implemented before accepting any scoped negative certificate. A
Nullstellensatz certificate can prove absence of a point over an algebraic
closure for a polynomial locus, but general absence of rational points is an
arithmetic claim and is not promised by an unspecified solver. Arbitrary
rational entry magnitudes require a new, separately scoped exporter.

---

## 5. Phase 0 — Freeze the controls

### Work

1. Keep a fast import-safe regression tier for ordinary development and an
   extended deterministic tier for the full censuses. The extended tier runs
   and retains assertions—not copied stdout—from:

   ```bash
   python gf2_exhaustion.py
   python theory2_exact.py
   python theory3_extend_check.py
   python sign_budget.py
   python linking_signed.py
   python u3_search.py summary
   python u3_lift.py
   ```

2. Add a focused assertion for
   `finite_normal_form.strassen_cap2_orbit_intersection()`; the full low-tail
   claim is not certified by `theory2_exact.py` alone.
3. Turn the §2.3 facts into focused regression tests around the reusable
   APIs. Include the corrected 64-seed aggregation, the seed-signature twin,
   all fixed-seed port counts, and the clean parallel-meet witness.
4. Add two clearly labelled negative algebra fixtures, neither claimed to be
   a matrix-multiplication word:
   - toggle a leader demand bit so its all-cell dependency becomes charged;
   - glue two $1\times2\times2$ boxes, pin three corners of each, and share
     their fourth corners as one junk cell, making rectangle flatness force
     $0+0=1$.
   Mutation-test both $b_W$ and the returned $y$.
5. Build the naive-27 and block-26 fixtures import-safely. Do not import
   `laderman_link.py`, which executes historical support-at-most-four descent
   code. Embed `brent.strassen_decomposition` in a $3\times3$ corner, append
   19 singletons, map every term to canonical $U_3$ indices, and verify the
   integer decomposition. All Plan-6 block neighborhoods remain support at
   most two.
6. If pinned corpus files are already cached, reduce each independently
   verified weight-23 scheme modulo two and test direct cap-two membership,
   branch data, and cleanliness. Cache absence is nonblocking and proves
   nothing.
7. Record resource baselines for dictionary compilation, local-state
   compilation, GF(2) elimination, and the block-26 budget computation.

Extended census records bind their deterministic sample parameters and
dictionary digest. They contain 4,555 distinct clean words, arising from
4,561 clean observations across the three bounded censuses. The deduplication
test must reproduce the exact overlaps: one-atom/wide has 20 words, six clean;
double-atom/wide has 40 words, none clean; all other intersections are empty.

### Exit gate

The new tests reproduce every listed exact count, both $U_3$ fixtures yield
independently verified unit realizations, and no test relies on a simple meet
graph, unsigned Smith torsion, or a full-group Hamming invariance assumption.

---

## 6. Phase 1 — Build the signed-incidence engine

### Work

1. Extract the general maps $B_W$ and $Q_W$ from the $U_2$ verifier logic.
2. Implement local flatness directly from rectangle equations, not by
   enumerating entry gauges globally.
3. Implement both solvers:
   - an entry-coordinate Gaussian solver that can emit
     $y\in\ker M_W^{\mathsf T}$ with $y\cdot b_W=1$;
   - a reduced one-bit-per-junk-cell flatness solver that reconstructs entry
     signs locally.
4. Exhaust all eight cap-two profiles and check that:
   - $\operatorname{im}B_g$ is exactly the rectangle-flat state set;
   - $\operatorname{rank}B_g=a+b+c-2$;
   - the curvature codimension is correct;
   - each local cost polynomial accounts for every entry-sign preimage; and
   - a canonical right inverse reconstructs $B_gx=t$.
5. Cross-check the two solvers on all four leaders, the 4,555-word
   deduplicated bounded clean union (4,561 observations), the parallel-meet
   witness, both negative algebra fixtures, naive-27, and block-26.
6. Implement local cost tables and exact gauge-quotient enumeration for the
   leader and direct-sum controls. Defer a generic treewidth backend until
   search measurements justify it.
7. Implement both Gram outputs as post-feasibility diagnostics. Keep
   $M_W^+$ available only under its auxiliary name; defer generalized Smith
   work to post-hit analysis.

### Exit gate

The entry and occurrence solvers agree on feasibility and reconstructed
coefficients; every negative fixture has a replayable charged dependency;
leader gauge fibers and budgets match theory-3; and block-26 verifies as an
exact weight-26 integer algorithm through the generic $n=3$ path.

---

## 7. Phase 2 — Compile $U_3$ structure and symmetry

### 7.1 Column and branch compilation

Build the column records of §4.2 and stream the 23,023,000 tight histograms
only as optional coarse inventory. A histogram has discarded goal positions,
so attach only profile-level data:

- its unreduced curvature-row total;
- profile-capacity totals; and
- bounds valid for every concrete column realization of that histogram.

Do not reject a histogram from profile counts alone. Actual column
compatibility, junk multiplicity, and row dependencies are later gates.
Expose the slot count as `weight` in new result schemas; retain the current
`rank` JSON field only as an explicitly versioned compatibility alias while
existing clients migrate.

For $q_{\rm goal}=0$, seed goal pairs must be disjoint. Compile their
matchings under the verified target action before choosing concrete seed
columns. Then refine by concrete seed boxes, port footprints, and the
remaining one-goal/zero-goal slots. Port-free candidates remain in the
residual pool until a global branch argument removes them.

### 7.2 Verified symmetry

Implement the permutation-monomial target action
$(S_3^3)\rtimes S_3$, expected order 1,296: index permutations in the three
matrix directions together with the order-six factor action, including its
required transpositions. Check every generator on all 91,125 columns for:

- bijectivity of the dictionary;
- preservation of $\Phi_3$;
- expansion equivariance;
- preservation of the goal bucket;
- exact profile preservation in the factor-preserving subgroup and
  equivariance under the induced permutation of the $A,B,C$ profile
  coordinates for the factor group; and
- an explicitly constructed permutation of entry-sign coordinates when the
  action is used to quotient $\beta_\sigma$.

Verify identity, inverses, closure, faithful action on the 27 goal triples,
orbit–stabilizer identities, and the expected group order. Compute its
orbits, but do not call it the full chart stabilizer without a
setwise-stabilizer proof. Keep any wider GF(2) support action and any diagonal
sign translations separate from the permutation signed-metric group.

Canonicalization rules:

- seed matchings use the target group;
- concrete seed tuples use their setwise stabilizer;
- completions of a fixed partial word use that partial word's stabilizer;
- transitions use the full group only on $(W,A)$ pairs.

An ordered eight-profile histogram transforms under the factor action; it is
not compared before applying the induced profile-coordinate permutation.

### 7.3 Closure and ordering data

Build a conservative incremental closure oracle from inverted
cell-to-candidate-family bitsets intersected with the current active domains.
A cell closes only when that intersection is empty, or in `clean-complete`
or `clean-signable` mode after every further touching candidate has been
explicitly forbidden to keep its multiplicity at two. Do not precompute state
for every branch.

The signed frontier retains all occurrence bits used by an open rectangle
row. Exact projection may eliminate internal variables; deleting the open
part of a row is forbidden. Exhaustively compare the oracle and projected
state with brute-force recomputation on $U_2$ and on bounded $U_3$ prefix
sets. Benchmark orderings by actual frontier size and reduced factor-graph
treewidth; do not infer a width theorem from an aborted BDD run.

### 7.4 Verified $U_3$ null moves

Construct the move catalog required by block-neighborhood search:

1. embed the certified $U_2$ atoms and their known signed lifts in every
   explicit $2\times2\times2$ index corner of $U_3$;
2. verify each embedded boundary against all 729 coordinates;
3. map every term to the canonical support-at-most-two dictionary;
4. deduplicate and orbit-reduce the moves under the verified target group;
5. record that this is an incomplete subcatalog of the native $U_3$ kernel;
   and
6. search separately, with an explicit work bound, for native low-shell
   $U_3$ moves.

No $U_2$ shell-completeness or hinge theorem transfers to $U_3$ without this
construction and verification.

### Exit gate

The compiler reproduces all exact $U_3$ counts, every symmetry generator
passes the full-dictionary checks, and
$\operatorname{canon}(gW)=\operatorname{canon}(W)$ for every generator on
the exhaustive $U_2$ control and bounded $U_3$ fixtures. Canonical orbit sizes
sum to unreduced control cardinalities with no overlapping shards. The
closure oracle never closes a cell that an active candidate can touch, and
every stored $U_3$ move is an exact null word.

---

## 8. Phase 3 — Search in explicitly scoped modes

Every branch runs in one of three modes:

- **`clean-complete`:** $q_{\rm goal}=0$, every junk multiplicity is forced
  to $0$ or $2$, and sign inconsistency is recorded but never prunes. This
  mode can find the first clean-unsignable word and can exclude a branch only
  inside the clean locus.
- **`clean-signable`:** the same multiplicity domain, but a persistent
  inconsistency in the exactly projected signed frontier may prune. This is a
  rational-discovery mode and excludes only clean signable/rational
  completions, not GF(2) words.
- **`gf2-complete`:** goal multiplicities have the required parity and junk
  multiplicities may be any even value, including $4,6,\ldots$. Sign state is
  telemetry only and never prunes. This is the mode required for a complete
  GF(2) weight claim.

A partial state that has left the clean locus is transferred to a compatible
`gf2-complete` queue when that queue is in scope; it is not silently discarded
from a purported global search. Branch IDs and pruning counters include the
mode and proof scope.

### 8.1 Branch order

Use the following discovery order:

1. controls and bounded weight-26 block neighborhoods using only the verified
   $U_3$ null-move catalog;
2. weight 23, $q_{\rm goal}=0,z=0$: four disjoint seeds plus 19 one-goal
   columns, first in `clean-complete` mode;
3. weight 23, $q_{\rm goal}=0,z=1,2,\ldots,9$ using (2), again first in
   `clean-complete` mode;
4. a measured fork between:
   - the weight-23 `gf2-complete` residue, including junk-dirty
     $q_{\rm goal}=0$ words and $q_{\rm goal}>0$ branches; and
   - clean weight 22 down to 19 rational-discovery branches;
5. weights 18 down to 14 only as explicitly characteristic-two/GF(2) chart
   experiments; and
6. exhaustive widening only for a declared weight or cumulative chart
   exclusion.

Lower weights require more seeds by (1); they are not pruned merely because
the corresponding branch looks unlike weight 23. A clean signable result
below weight 19 is an audit alarm under the repository's stated rational
lower bound, not a routine expected lift.

### 8.2 Search cascade

Within a branch:

1. choose a canonical seed goal-pair matching when $q_{\rm goal}=0$, or a
   canonical goal-multiplicity/seed-multigraph orbit when
   $q_{\rm goal}>0$;
2. choose concrete seed boxes under its stabilizer;
3. propagate forced goal coverage and port/junk parity;
4. close provably unreachable cells and incrementally eliminate their
   flatness equations;
5. retain port-free columns unless a global residual argument removes them;
6. use exact cover or meet-in-the-middle on reduced pools in clean modes, and
   parity/MITM without a 2-fold cap in `gf2-complete` mode;
7. use a new canonical residual-decoder API on the unresolved syndrome:
   `(candidate indices/masks, residual, target weight, deterministic work
   bound) -> verified subsets plus exact frontier`;
8. calibrate that API against the U2 controls and translate the bespoke
   `q_classification_attempts.py` $U_3$ baselines to canonical
   `u3_search.py` indices. `isd_decode.py` is U2-specific and
   `uniform_search.py` is a wall-clock heuristic, not an exhaustion backend;
9. use split-syndrome/ISD only through the new bounded API;
10. use SAT/ILP only when the reduced instance and its encoding are explicitly
   bounded; and
11. reconstruct every hit through `u3_search.py verify` before any signed or
   rational conclusion.

Scoring may use port closure, residual-syndrome lower bounds, curvature,
treewidth estimates, and full-table local-energy relaxations. Overlapping
priority queues are heuristics, never a partition of the mathematical search
space.

### 8.3 Incremental sign handling

The branch automaton stores the frontier state of §4.3 with term gauges
removed. Local rectangle rows are active in full as soon as a gadget is
selected. Closing a cell adds its demand equation; exact existential
projection retains any boundary bits used elsewhere.

In `clean-complete` and `gf2-complete` modes, signed inconsistency is recorded
but never rejects a GF(2) branch. In `clean-signable` mode, an inconsistent
projected system may prune and must emit a bound certificate for that subtree;
its pruning count is labelled “no clean signable completion,” never “no GF(2)
completion.” A cell reaching multiplicity two remains open whenever active
candidates can still touch it, except when clean mode has explicitly removed
all such candidates.

Budget is secondary during discovery:

- use only a sound full-local-table relaxation for ordering;
- compute exact $\beta_\sigma$ only on completed hits or when the exact DP is
  demonstrably cheap;
- never discard a feasible clean support merely because its budget is high.

### Exit gate

At least one deterministic bounded run completes end to end, reports its
mode, canonical branch/work interval, and pruning counts separated by proof
scope, and independently reconstructs every returned word. The incremental
frontier agrees with full solves on exhaustive U2 and bounded U3 prefix
checks. A run that finds nothing reports its exact unvisited frontier and
makes no exclusion claim beyond completed intervals in that mode.

---

## 9. Phase 4 — Realize, certify, and compare hits

### 9.1 Clean hits

For each clean GF(2) hit:

1. solve the reduced flatness system;
2. on failure, minimize the support of a charged dependency when affordable,
   then verify $M_W^{\mathsf T}y=0$ and $y\cdot b_W=1$ independently;
3. on success, reconstruct form-entry signs, quotient term gauges only for
   classification, and build the exact $\{\pm1\}$ decomposition;
4. verify all 729 Brent equations over $\mathbb Z$ or $\mathbb Q$;
5. optionally compute $\beta_\sigma$, its method/proof of optimality, and the
   number of ground classes after a resource preflight;
6. optionally compute $\widetilde M_W$ rank/Smith data and separate continuous
   gauge, sandwich, and residual support-preserving directions;
7. compute $\Gamma_W$, both $L^\pm$ and $L$, and their mod-two agreement; and
8. if an unpinned component appears, mark the word nonessential, delete that
   null component, and send the smaller word through the entire gate again.
   Deletion changes the support and proves reducibility, not minimality.

A clean sign failure is a complete no-rational-lift theorem for that fixed
support. A high budget is not a failure.

### 9.2 Dirty hits

For each dirty hit:

1. export the current fixed signed-factor/scalar locus through `u3_lift.py`;
2. while no adapter is installed, retain the canonical export and label the
   dirty lane **export-only**; every non-success is unknown;
3. on the first dirty hit selected for lifting, choose and implement a named
   adapter whose positive output is the existing exact `U3LiftCertificate`;
4. verify every returned assignment independently against all 729 Brent
   equations;
5. before making any negative claim, separately implement a typed,
   proof-format-specific negative result and independent verifier, and scope
   it to exactly the polynomial field/locus certified; and
6. expand to arbitrary rational entry magnitudes only as a separate
   implementation with its own completeness statement.

No timeout, missing adapter, or scoped UNSAT result is reported as general
rational unliftability.

### 9.3 Comparison

For a verified weight-23 realization, first add an import-safe
`build_n3_candidate_report(verified_decomposition)` API. It must make no
corpus-identity claim and should expose the public bounded analysis components
now used internally for pinned sources. Compare its output against locally
verified corpus reports using:

- factor-matroid and bounded subset-rank profiles;
- quiver/equivalence signatures;
- exact tangent rank and declared action tangent via `n3_sparse_tangent.py`;
- realization fingerprints and normalized chart shadows;
- support profiles, grounded Gram data where clean, and explicit group
  actions.

Different fingerprints establish only the distinction their definitions
prove. They do not establish rational inequivalence without a complete
equivalence test. External corpus files remain optional and must pass their
existing content-addressed import and 729-equation verification.

All optional diagnostics have explicit resource preflights. In particular,
`n3_sparse_tangent.py` accepts exactly 23 slots and may hit its dependency or
arithmetic ceilings. Such a cap is reported without dropping the hit. A
finite-field tangent report never substitutes for an exact-Q result.

### Exit gate

Every retained hit has a self-contained exact certificate bundle and a
second-path verification. Every negative statement names its fixed support,
coefficient locus, branch, and proof type.

---

## 10. Phase 5 — Widening and scoped exclusion

Only after Phase 3 reports measured costs should the search widen.

1. Complete every weight-23 $q_{\rm goal}=0$ stratum in
   `clean-complete` mode.
2. Complete the remaining weight-23 locus in `gf2-complete` mode: first the
   junk-dirty residue at $q_{\rm goal}=0$, then every feasible
   $q_{\rm goal}>0$ branch.
3. For $q_{\rm goal}>0$, generate the scalar inventory from
   $$s=z+27-r+2q_{\rm goal},
   \qquad u=2r-27-2z-2q_{\rm goal},$$
   then enumerate positional orbits of the odd 27-entry goal-multiplicity
   vector and its seed-pair multigraph. The five scalars alone are not a
   replayable branch descriptor.
4. At weights 22 down to 19, run `clean-complete` first. A
   `clean-signable` pass may accelerate rational discovery, but its completed
   shards exclude only clean signable supports. Schedule `gf2-complete` at a
   weight only when an exact-weight or cumulative cap-two chart exclusion is
   the declared objective. Treat weights 18 down to 14 as separately labelled
   GF(2) chart experiments.
5. Run the $\Phi_3$ and $J+\Phi_3$ GF(2)-syndrome constraints in tandem when dual or
   MacWilliams bounds benefit, while retaining target orientation and never
   transferring clean/lift conclusions by complement.
6. For exhaustive claims, shard by canonical branch descriptor and a stable
   work unit: top-level branch ordinal, deterministic DFS/MITM order, node or
   mixed-radix interval, and a serialized first-unvisited stack/key. Merge
   only disjoint, independently replayable shards; wall-clock boundaries are
   not mathematical intervals.

There are four legitimate exclusion statements:

- **branch exclusion:** every candidate in one fully specified canonical
  branch and mode was enumerated and rejected;
- **weight-$r$ exclusion in the cap-two chart:** every feasible GF(2)
  branch descriptor at exactly weight $r$ was exhausted, proving $W_r=0$;
- **weight-at-most-$r$ chart exclusion:** every weight 14 through $r$ was
  exhausted cumulatively; weights 0 through 13 are already excluded by the
  incidence floor;
- **bounded negative experiment:** only the stated work interval completed.

An UNSAT certificate is preferred when independently checkable. Otherwise an
enumeration certificate must reproduce branch cardinalities, symmetry orbit
sizes, shard boundaries, and the final empty hit set. No chart-local GF(2)
exclusion is promoted to an unrestricted rational rank lower bound.

---

## 11. Parallel research workstreams

These use the same engine but do not block the $U_3$ critical path.

### 11.1 Clean-$U_2$ conjecture and obstruction library

Extend the clean census beyond the present atom neighborhoods, reducing by a
fixed word's stabilizer and searching directly for support-minimal charged
flatness dependencies. Classify any obstruction by its glued-box geometry.
Odd capacity-zero interface cycles are a targeted family, not the assumed
universal answer.

The auxiliary unsigned Smith-2 classes are controls, not a priority queue:
all 23 known cases have torsion-free oriented matrices and remain signable.

### 11.2 Signed transition correspondence

`transition_presentation.signed_lift_certificate` supplies one deterministic
signed lift for each of the 34,500 $U_2$ atoms. Replaying those witnesses
against the eight leader occurrence classes measures only a known-lift
subrelation and cannot establish a negative anti-match result. To classify
the full correspondence as total, functional, or bijective, solve each
atom's complete gauge-quotiented lift fiber subject to the overlap boundary
condition. Use the 776 fixed-leader stabilizer orbits and require both
endpoints to lie in the declared clean domain. Keep the hinge guard: a
weight-four atom can factor through two weight-three atoms while the
intermediate word is dirty.

For $U_3$, use only newly verified null moves in the 91,125-column code. Do
not import the $U_2$ atom shell or its hinge theorem by analogy.

### 11.3 Fiber energy versus path barrier

Keep $\beta_\sigma$ on a word's sign fiber separate from
$\beta_{\rm path}$ on the atom graph. Replay known paths with cleanliness and
fiber energy attached. Record atom length, minimax word-weight barrier,
minimum junk-buffer capacity, and $\beta_\sigma$ as four distinct quantities,
and compute exact/minimax claims only where the path domain and transitions
are verified.

### 11.4 Secondary geometry

Use $L^\pm=\Delta(\Gamma_W)+P$ for clean candidates and grounded-forest
essentiality. The concrete first diagram experiment exports rotation systems
for all eight leader occurrence classes, quotients their data by diagonal
sandwich signs, and tests whether the two budget-minimal classes remain
distinguished. Attempt Goeritz or virtual-knot comparisons only after those
rotations match the quotient-cube construction. Equal dimensions, equal
counts, or a graph-genus-one overlay do not define missing chain maps or
topological invariants.

### 11.5 Realized linear cost and the typed PROP

After an exact realization exists, optionally compute the polynomial
Hankel/Kalman T1 wire hull and the typed-PROP plumbing cost. Keep both separate
from multiplicative slot count and from $\beta_\sigma$. Canonical hub
expansion/collapse has zero multiplicative effect and changes only the
certified linear plumbing layer; no atom-to-S/G/E functor is assumed.

### 11.6 Border and other noncritical algebra

$R[\varepsilon]$/Schreyer work for border degenerations has a separate input
and result type and stays off the exact-word critical path. Also defer full
signed-coset MacWilliams transforms, conductance of the $2^{936}$ walk,
$\mathbb Z_4$/Lee constructions, global module lifts, full
$\operatorname{Aut}(\varepsilon)$ enumeration, raw BDDs without an ordering
certificate, and spectrum-only classification until a concrete candidate or
measured bottleneck supplies a trigger. Unsigned spectra remain bucket hashes,
not fingerprints.

---

## 12. Result records and reproducibility

Keep one compact versioned mathematical record per completed candidate or
exhaustive shard. It should contain:

- schema version; canonical sorted column indices; dictionary, compiler, and
  candidate-domain/closure-oracle digests; target; and word weight/slot count;
- exact $(z,u,s,q_{\rm goal})$, profile histogram, cell multiplicities,
  search mode, and the canonical goal-multiplicity/multigraph orbit where
  applicable;
- GF(2) syndrome verification over all 729 coordinates;
- clean/dirty classification;
- if clean, sign ranks, a sign solution or charged dependency, and exact
  $\beta_\sigma$ only when computed, all bound to canonical row/variable
  orders and $(M_W,b_W)$ digests;
- if realized, exact coefficients and the independent Brent-verification
  result;
- symmetry-generator/group digest, orbit key, orbit size, and canonicalization
  evidence actually used;
- branch/shard identifier, deterministic enumeration order and seed if any,
  stable work interval, elapsed resources, serialized first-unvisited
  stack/key, and pruning counts by proof rule and scope;
- statuses and resource preflights for optional diagnostics; and
- hashes of every external input, export, solver result, or certificate.

Raw debug logs, duplicated prose reports, and a second lifecycle/status
database are not results. The compact record is justified because it is the
mathematical witness or the replay key for an exhaustion claim.

---

## 13. Immediate implementation order

1. Add the canonical index-to-`Decomposition` adapter and import-safe
   naive-27/block-26 fixtures.
2. Extract and test `signed_incidence.py`, including all eight local profiles
   and both negative algebra fixtures.
3. Add complete $U_3$ column annotations and local state tables behind
   `u3_search.py summary` or a dedicated compile command.
4. Implement and exhaustively verify the permutation-monomial $U_3$ symmetry
   action and profile-coordinate equivariance.
5. Build the verified embedded-corner $U_3$ null-move catalog.
6. Implement $q_{\rm goal}=0$ seed-pair matching orbits and the tight
   $(0,19,4)$ branch compiler.
7. Add guarded port propagation, the incremental bitset closure oracle,
   exact frontier projection, and the canonical bounded residual-decoder API.
8. Benchmark controlled weight-26 neighborhoods, then exact-cover, MITM, and
   residual decoding on tight branches.
9. Run the first deterministic tight weight-23 `clean-complete` shards and
   route every hit through the realization gate.
10. Extend through clean $z>0$, then take the measured fork between the
    weight-23 `gf2-complete` residue and clean weights 22 down to 19. Keep
    weights 18 down to 14 separately GF(2)-scoped.
11. On the first dirty hit selected for lifting, either implement a named
    positive adapter or keep the lane export-only; add a typed negative proof
    path before accepting any UNSAT claim.
12. Add `build_n3_candidate_report`, compare verified weight-23 realizations
    with the pinned corpus, and compute resource-preflighted post-lift
    tangent/intrinsic data.
13. Update `theory-2.md` or `theory-3.md` only with proved identities,
    reproducible measurements, corrected scope, or genuinely sharpened open
    questions.

## 14. Success criteria

Plan 6 succeeds when it produces at least one of:

- a new verified cap-two GF(2) word of weight at most 23;
- an exact new rational realization of weight 19 through 23;
- a weight-at-most-18 rational realization only together with the required
  independent audit of the repository's stated lower-bound scope;
- the first clean-but-unsignable word, with its charged dependency and hence
  a fixed-support rational-unliftability theorem;
- a complete, independently replayable exclusion of a meaningful $U_3$
  branch, exact weight, or cumulative weight range; or
- a measured compiler frontier that identifies the actual bottleneck and
  changes the next experiment.

Merely constructing infrastructure, collecting unverified candidates, or
relabeling a bounded failure is not a mathematical result.
