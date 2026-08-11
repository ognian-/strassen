# Plan 9 — Nonlinear-margin cores around the rigid corner

> **Status:** implemented and complete; see `u3_plan9.md` for the exact
> all-root result, replay commands, scientific limits, and next-scope
> recommendation.  This was the first implementation after the completed
> strict-J.0 exclusion in `plan-8.md` and `u3_plan8.md`.
>
> **Scope:** keep the exact embedded Strassen corner, the three distance-one
> residual seeds, all 7,633 raw roots, weight 23, and margin cover-one
> completion.  Retain every flexible choice and adjoin nonlinear margin
> choices, but search only the universal minimum-core stratum with exactly six
> nonlinear and seven flexible completion terms.  Do not activate $h\ge7$,
> junction terms, leaking anchors, transformed block roots, or a general
> rational-UNSAT program in this plan.
>
> **Purpose:** discover the smallest nonlinear cores that can close the six
> anchored ports, determine whether they extend to full GF(2) support words,
> test their most accessible exact coefficient fibers, and stop with enough
> measured structure to choose the next implementation plan.

---

## 1. Outcome inherited from Plan 8

Plan 8 fixed the base corner

$$
c_0=((0,1),(0,1),(0,1))
$$

and rebuilt the exact seven-term embedded Strassen presentation.  Removing
the eight corner goals leaves nineteen residual goals.  Each strict J.0 root
chooses three pairwise-disjoint distance-one edges, their unique
codimension-one margin seeds, and one cover-one completion term at each of the
thirteen unmatched goals.

Two independent enumerators found exactly 7,633 such roots.  Each root has a
six-cell odd junk boundary.  Its thirteen flexible margin domains reach none
of those cells, so the entire J.0 support locus is empty before coefficient
solving.

The smallest compiled widening is now known.  If nonlinear margin cover-one
columns are adjoined to the flexible choices, then for every one of the 7,633
roots the thirteen unmatched goals can reach all six boundary cells.  The
root-local census sees 142--270 nonlinear port incidences per root.  This is a
necessary opening, not a support solution: every chosen column's complete
junk mask must cancel, including cells outside the six-port projection.

A separate pre-plan six-bit dynamic-program audit gives a sharper acceptance
target: every nonlinear margin option reaches at most one of a root's seed
ports, and every root can assign all six ports to six distinct unmatched-goal
domains.  Hence the projected minimum is six for all 7,633 roots.  Plan 9 must
rederive this from literal columns through both root routes before treating it
as an implemented theorem.

Three consequences determine Plan 9.

1. The rigid corner and residual matching remain the base of the atlas.
2. Flexible terms remain an absorption fringe; they are not replaced.
3. Support parity, finite sign feasibility, and general rational feasibility
   are three different questions and are reported separately.

---

## 2. Objective and stopping point

Plan 9 studies the fixed-corner, margin-only family

```text
7 exact anchor terms
  + 3 unique low seeds on a residual three-matching
  + 13 margin cover-one terms, one at each unmatched goal
  = 23 terms.
```

For each unmatched goal, the thirteen-term completion may use either a
flexible profile `111/112/121/211` or a nonlinear profile
`122/212/221/222`.  The plan will:

1. compile the complete widened domain, exact port spectra, and $h=6$
   full-mask work units;
2. rederive the proposed universal minimum $h_{\min}^{\rm port}=6$;
3. run a bounded, reproducible full-mask completion campaign on the minimum
   $h=6$ stratum, stratified by profile and interaction width;
4. carry representative support hits through finite exact coefficient slices
   and flexible absorption;
5. extract recurring corner-relative deficit components; and
6. select exactly one next direction.

The plan stops after the first trustworthy steering point.  It does not run
$h=7$ as a fallback and is not an open-ended attempt to solve every rational
fiber.  Complete enumeration is
allowed only if the measured preflight makes it a cheap continuation of the
same implementation; otherwise unfinished work remains explicitly bounded.

### 2.1 Sufficient end-of-plan evidence

Plan 9 is complete when all of the following exist.

- The Plan-8 anchor, 7,633 roots, and exact J.0 exclusion replay unchanged.
- Every residual goal's widened margin domain is rebuilt from the canonical
  dictionary, with flexible choices included as a literal subset.
- Every option carries its full junk mask, six-port projection, profile,
  curvature data, and concrete column preimages.
- The six-port nonlinear-core spectrum is computed for every raw root.
- A deterministic $J.1m_6$ campaign samples every declared structural stratum,
  or preserves an exact replay-checked frontier where a cap is reached.
- At least one complete real $J.1m_6$ root slice reaches an exact full-mask
  count.  Preserved frontiers are required for other capped slices but do not
  satisfy this terminal integration gate.  A synthetic control alone is
  insufficient.  A verified rational 23-term hit may waive further counting,
  but not its own complete support and equation replay.
- Every coefficient-positive result reconstructs literal factors and passes
  all 729 Brent equations.  Failure of a finite sign slice is labelled
  `unknown` for the general rational fiber.
- A compact deficit-component atlas and steering report identify the observed
  bottleneck and choose the next plan.

An all-root compiler theorem may again supersede downstream pilots.  A
verified 23-term rational presentation may end the search campaign early,
but its independent replay and the structural census remain mandatory.

---

## 3. Frozen mathematical family

### 3.1 Roots and domains

Let $R$ be one of the 7,633 Plan-8 roots.  Write:

- $A$ for the fixed exact seven-term corner anchor;
- $S_R$ for its three unique low seeds;
- $U_R$ for its thirteen unmatched residual goals; and
- $b_R$ for the XOR of the three seed junk masks.

Plan 8 proved $|b_R|=6$ for every root.

For $u\in U_R$, let

- $F_u$ be the existing 25 flexible margin cover-one columns;
- $N_u$ be all nonlinear margin cover-one columns at $u$; and
- $D_u=F_u\sqcup N_u$.

The union is literal and disjoint by profile.  Junction columns are excluded
even when they hit the same exterior goal.  A Plan-9 word chooses exactly one
$d_u\in D_u$ for every $u\in U_R$.

If $J(d)$ denotes the complete junk-cell mask of a cover-one column, support
completion is exactly

$$
\boxed{\bigoplus_{u\in U_R}J(d_u)=b_R.}
\tag{3.1}
$$

The checker must also rebuild (3.1) as the complete 729-bit target equation
after XORing the anchor, seeds, and chosen cover-one columns.  The reduced
equation is an optimization, not a separate definition of validity.

### 3.2 Nonlinear-core coordinates

For a completed or partial choice define

$$
h(W)=|\{u:d_u\in N_u\}|,
$$

the number of selected nonlinear completion terms.  Do not identify $h$ with
the established interaction count

$$
\iota(W)=\sum_p\max(0,c_p-1),
$$

or with local curvature $\kappa$, core treewidth, junction count, or deficit
$26-|W|=3$.  Plan 9 measures all applicable coordinates and assumes no bound
between them.

Also record $\nu_{222}(W)$, the number of selected nonlinear `222` completion
terms.  For the unknown completion core $K$,

$$
\kappa(K)=h+3\nu_{222},
\qquad
n_{\rm occ}(K)=4h+4\nu_{222}.
\tag{3.2}
$$

The three low seeds are fixed nonlinear sections and contribute curvature
three, but no unknown core variables.  Thus the residual curvature-core term
count is $3+h$ and its total curvature is $3+h+3\nu_{222}$.  The seven anchor
terms are a supplied rigid oracle and are not folded into these workload
coordinates.

The nonlinear-core incidence object retains:

- concrete columns and profiles;
- each physical junk cell as a separate labeled hyperedge;
- its intersections with the three seed boundaries;
- overlaps among nonlinear terms;
- the flexible multiplicity $f_p$ available at every affected cell; and
- connected components and measured elimination/treewidth proxies.

### 3.3 Port projection and exact spectra

Let $\pi_R(J)=J\cap b_R$.  The cheap necessary equation is

$$
\bigoplus_{u\in U_R}\pi_R(J(d_u))=b_R.
\tag{3.3}
$$

For each root, compute the exact multigraded spectra

$$
P_R(t,s)=\sum_{\text{solutions of (3.3)}}
t^{h(W)}s^{\nu_{222}(W)},
\qquad
Q_R(t,s)=\sum_{\text{solutions of (3.1)}}
t^{h(W)}s^{\nu_{222}(W)}.
\tag{3.4}
$$

$P_R$ is always a six-bit calculation and is required for all roots.  $Q_R$
names the formal full-family support spectrum, but Plan 9 computes only its
minimum-core coefficient $[t^6]Q_R(t,s)$ on declared work units.  Both
polynomials count concrete column choices.  Internally the
solver may merge equal masks, but it must retain every concrete preimage,
either directly as a canonical tuple or through a lossless replayable cursor.
A multiplicity plus one representative is insufficient for witness recovery.

Define

$$
h_{\min}^{\rm port}(R)=\min\{h:[t^h]P_R(t,1)>0\}.
$$

This is a necessary lower bound for full completion, not a prediction that a
solution exists at that size.

The active stratum is therefore named $J.1m_6$: exactly six unmatched goals
choose nonlinear margin terms and the other seven remain flexible.  This
naming is activated only after Phase 1 reproduces the universal minimum-six
result.  Higher $h$ values remain visible in the cheap port polynomial but no
full-mask $h\ge7$ work unit belongs to Plan 9.

More generally, let $z$ selected nonlinear terms touch no port and write the
odd number of selected terms touching port $p$ as $1+2e_p$.  Port arity one
then gives the exact grading

$$
h=6+z+2\sum_{p\in b_R}e_p.
\tag{3.5}
$$

This separates zero-port nonlinear buffers from repeated odd port repairs and
is retained alongside $(h,\nu_{222})$ in the cheap port census for possible
future higher-core plans.

---

## 4. Implementation architecture

Plan 9 extends the Plan-8 modules rather than creating a second dictionary or
anchor implementation.

| existing component | Plan-9 role |
|---|---|
| `u3_anchor.py` | canonical anchor, residual roots, spatial class, and root rebuild |
| `u3_anchor_completion.py` | arbitrary 0/1/3/7-cell XOR options, reference DP, and replay-checked frontiers |
| `u3_compiler.py` | literal column masks, profiles, curvature, and local state tables |
| `u3_flexible_lift.py` | exact known-core plus flexible-fringe reconstruction |
| `u3_results.py` | final independent GF(2)/Brent candidate gate |

The expected new surface is small:

- `u3_margin_core.py`: widened-domain compiler, spectra, core descriptors,
  and exact full-mask work units;
- `plan9_records.py`: a minimal typed manifest/work-unit record, support
  result or replay-checked frontier, coefficient-attempt record, and final
  coverage/steering record;
- `u3_plan9.py`: coordinator and steering report;
- `u3_plan9.md`: completed implementation status; and
- focused `test_plan9_*.py` modules.

Because Phase 2 persists resumable work, these four small records are required.
Do not build schemas for objects the campaign does not produce.  Stable
digests bind the dictionary, anchor, root ordering, domain rule, option-mask
preimage table, work interval, and frontier; literal replay remains the source
of mathematical truth.

The manifest/work unit names the root, $h=6$, exact nonlinear-transversal
prefix interval, domain/order/configuration digests, and caps.  A support
result contains either the completed concrete count and witnesses or the
replay-checked first-unvisited frontier.  A coefficient attempt binds the
concrete 23-column word, fixed known point, affine projection/reconstruction
data, route, and three-valued outcome.  The final record aggregates only
completed coverage.  A hash authenticates these payloads; it is never a
substitute for a resume cursor, concrete preimages, or literal replay.

---

## 5. Phase 0 — Replay and controls

Before widening anything:

1. rerun the complete Plan-8 checks;
2. bind the current dictionary, anchor, and raw-root manifest digests;
3. replay the all-flexible dirty positive lift;
4. replay the genuinely nonlinear dirty fixture as `export_only/unknown`;
5. replay arbitrary-mask parity controls, including 0-, 1-, 3-, and 7-cell
   options, duplicate masks, option-order changes, and forged frontiers; and
6. preserve one planted widened-margin support problem with a known concrete
   answer, clearly labelled synthetic.

Phase 0 exits when the inherited theorem and every reusable primitive pass.
It does not run a real widened-root solver.

---

## 6. Phase 1 — Complete widened-domain compiler

For all nineteen residual goals, compile every margin cover-one column and
partition it into $F_u$ and $N_u$.  Derive rather than hard-code:

- domain widths by goal and profile;
- junk-mask size and multiplicity histograms;
- numbers of distinct full masks and concrete preimages;
- intersections with the 45 low-seed boundary cells;
- per-option port arity at every root where its goal is unmatched; and
- the absence of junction columns from the declared family.

Independent pre-plan audits provide the following acceptance targets.  They
become source facts only after the new compiler and checker reproduce them.
Here the layer is the number of coordinates equal to the exterior value `2`.

| residual-goal class | goals | flexible | nonlinear | total domain | nonlinear profile inventory |
|---|---:|---:|---:|---:|---|
| layer one | 12 | 25 | 510 | 535 | a coordinate permutation of `(48,62,62,338)` for `122/212/221/222` |
| layer two/three | 7 | 25 | 574 | 599 | `(62,62,62,388)` |

The number of width-599 domains among the thirteen unmatched goals has root
histogram

```text
1: 7,  2: 168,  3: 1,368,  4: 2,768,
5: 2,346,  6: 864,  7: 112.
```

For every root, rebuild its thirteen widened domains and compute:

- the six-bit projected option tables;
- the number of options reaching zero, one, or several boundary ports;
- the exact $P_R(t,s)$ spectrum and $h_{\min}^{\rm port}(R)$;
- a lower bound from port parity, not merely set cover;
- full-mask label/domain incidence components; and
- predicted frontier width and core-interaction summaries.

For a reproducible projected check, sort the six ports and define
$C_R(g,p)$ as the number of nonlinear columns in goal domain $g$ touching
port $p$, and

$$
z_R(g)=|N_g|-\sum_p C_R(g,p).
$$

After asserting port arity at most one, the min-plus recurrence

$$
H_0(0)=0,
\qquad
H_i(x)=\min\left(
H_{i-1}(x),
\min_{p:C_R(g_i,p)>0}\bigl(1+H_{i-1}(x\oplus2^p)\bigr)
\right)
\tag{6.1}
$$

must give $H_{13}(63)=6$ for every root.  Its backpointer retains six distinct
goal/column choices.  The concrete univariate count recurrence is

$$
D_i[x]=25D_{i-1}[x]+z_R(g_i)tD_{i-1}[x]
+\sum_p C_R(g_i,p)tD_{i-1}[x\oplus2^p],
\qquad D_0[0]=1.
\tag{6.2}
$$

Split each nonlinear count into `222` and non-`222` contributions and attach
the corresponding power of $s$ to obtain the complete
$(h,\nu_{222})$ spectrum $P_R(t,s)$.

Current audit targets are:

- 99,229 root/goal rows;
- 1,517,550 nonzero root/column/port incidences;
- zero multiport violations;
- projected per-domain reachability-mask-count histogram
  `{4:3584, 5:23160, 6:45768, 7:26717}`;
- $h_{\min}$ histogram `{6:7633}`;
- canonical projected-input digest
  `613b3e16905fe81891eb044ef7e666fa2aa5add5b7d3c32b4b61c3cf9b805403`;
  and
- canonical six-distinct-domain witness digest
  `a73461eb250ca530a545a39cdcd776aab247e21557ab9a67e247ba4c3cc1a690`.

At minimum port cost, the minimum possible `222` count has root histogram

```text
nu_222_min = 0: 7,369 roots, 1: 240 roots, 2: 24 roots.
```

The corresponding minimum total residual structural curvatures, including
the three fixed seeds, are 9, 12, and 15.

Two routes check the result:

1. enumerate roots through the Plan-8 three-edge producer; and
2. start from the independent six-vertex matching enumeration and rebuild
   seed and domain masks literally.

The producer and checker may share canonical dictionary primitives, but not
root boundary masks or projected option tables.

### Phase-1 exit gate

- All 7,633 raw roots have exact port spectra.
- Every root has $h_{\min}^{\rm port}=6$, every nonlinear option has port
  arity at most one, and a concrete six-distinct-domain projected witness is
  retained for each root; otherwise the pre-plan target is corrected before
  Phase 2.
- Flexible options are present unchanged inside every widened domain.
- Every reduced option equals its literal full expansion minus its pinned
  goal cell.
- Concrete counts survive mask compression.
- Every compressed mask expands to the complete canonical preimage tuple, or
  a cursor whose replay produces exactly that tuple without omission or
  duplication.
- Port-projection buckets are expanded and regrouped by exact full junk mask
  before Phase 2; two columns sharing a port key may have different residual
  masks and coefficient fibers.
- The campaign strata and their exact populations are frozen before any
  real full-mask outcome is inspected.

---

## 7. Phase 2 — Exact $J.1m_6$ support completion

Plan 9 activates only the minimum port-feasible layer.  Every active word has
six nonlinear and seven flexible completion terms.  No outcome in this phase
may start an $h\ge7$ work unit.

### 7.1 Core-first existence engine

For one root, sort its six boundary ports.  Choose exactly one decorated
nonlinear `(goal, column)` edge for each port while enforcing six distinct
goal pins.  There are only 142--270 port-bearing nonlinear options per root.
Let $K$ be the resulting six-term nonlinear core and let $L$ be the seven
unselected goal domains.  Compute

$$
\rho=b_R\oplus\bigoplus_{d\in K}J(d).
\tag{7.1}
$$

The port bits cancel by construction.  Every option in a flexible domain has
zero or one junk cell, so reject immediately if $|\rho|>7$.  Otherwise build
the bipartite graph whose left vertices are labels in $\operatorname{supp}\rho$
and whose right vertices are the seven domains in $L$; a label is adjacent to
a domain exactly when that domain contains its corresponding singleton
flexible option.

A flexible support completion exists if and only if this graph has a matching
covering $\operatorname{supp}\rho$.  A covered label uses its singleton option
and every unused domain uses its `111` zero-junk option.  Thus the complete
primary existence kernel is

```text
six-port-to-six-domain nonlinear matching
  -> XOR complete off-port junk
  -> reject residual weight above seven
  -> match residual labels into seven flexible domains
  -> replay the 729-bit target.
```

This is a theorem-induced factorization, not a heuristic.  Enumerate port
layers in smallest-domain order and shard work by root plus a lexicographic
interval of concrete nonlinear transversals.

### 7.2 Counting and completeness

The matching test constructs a first support witness or proves that one fixed
nonlinear skeleton has none.  Exact support counts require the existing
seven-domain multiple-choice parity DP because flexible labels not present in
$\rho$ may occur in cancelling pairs.  Mask aggregation retains every
concrete preimage or its lossless cursor.

Different flexible completions of the same nonlinear skeleton generally have
different occurrence multiplicities $f_p$ and therefore different coefficient
fibers.  A canonical matching is sufficient for one support witness only.
Coefficient failure on that completion cannot exclude the skeleton while
other flexible completions remain untested.

The generic thirteen-domain arbitrary-mask solver is retained only as an
independent control.  It must agree with the specialized kernel and counting
path on brute-force-sized induced problems and selected completed real shards.

Apply only exact reductions: unreachable labels, forced domains, disconnected
full-mask incidence components, and verified isomorphism reuse preserving
goal pins, profiles, physical labels, RHS, and complete preimage tables.
Curvature, $\iota$, treewidth, and learned costs order work but never prune it.

### 7.3 Bounded campaign

After Phase 1, freeze one manifest containing a canonical real
root-to-terminal integration slice and deterministic root/core shards covering
an outcome-blind coarsening of:

```text
(nu_222_min, number of width-599 unmatched domains,
 seed-profile multiset, port-spectrum type,
 off-port component count, predicted-width band).
```

If the exact tuple population exceeds the available Plan-8 resource envelope,
coarsen spectrum/component/width bands deterministically before observing
support outcomes.  Freeze one canonical representative per declared coarse
stratum, list omitted exact types explicitly, and bind every cap in the same
manifest.  Execute the integration slice first; if it fails a correctness
gate, stop without running the other already-frozen shards.  Each shard has fixed
transition/state/time caps and returns an exact count and witnesses or a
replay-checked first-unvisited frontier.  Caps stop computation, not the
mathematical family.

Full completion of all 7,633 $J.1m_6$ roots is in scope only if a conservative
post-pilot projection fits the inherited resource envelope.  Otherwise Plan 9
stops with its measured backend or coefficient recommendation.

### Phase-2 exit gate

- Every declared shard has a terminal result or replayable frontier.
- Specialized and independent solvers agree wherever both complete.
- At least one complete real-root $J.1m_6$ slice reaches an exact support
  count; a verified rational hit may supersede only the remaining slices.
- Every witness replays against the literal 729-bit GF(2) target.
- No unfinished shard contributes to an exclusion claim.
- No $h\ge7$ full-mask work was started.

---

## 8. Phase 3 — Coefficient feasibility by increasing strength

Support hits enter coefficient work in increasing order of $\nu_{222}$,
interaction count, component size, and measured core treewidth.  Keep the exact anchor and
three seed all-one sections fixed.  Let $K$ be the chosen nonlinear margin
completion terms and $F$ the chosen flexible completion terms.

For a fixed rational point on $K$, compute at every cell

$$
r_p=\Phi_p-\sum_{g\in A\cup S_R\cup K}t_{g,p}
$$

and the number $f_p$ of selected flexible occurrences.  Flexible absorption
is possible exactly when

| $f_p$ | condition over $\mathbb Q$ |
|---:|---|
| 0 | $r_p=0$ |
| 1 | $r_p\ne0$ |
| at least 2 | no condition |

### 8.1 Exact projected core equations

For every nonlinear term $g\in K$, introduce factor-entry variables on its
literal supports and define each occurrence by the actual rank-one monomial

$$
t_{g,p}=x_{g,a(p)}y_{g,b(p)}z_{g,c(p)}.
$$

The selected term is the unique term at its pinned unmatched goal, so its goal
occurrence is forced to coefficient $1$.  Normalize there and parameterize
only nonzero factor ratios.  A `122/212/221` term needs two ratio variables and
a `222` term needs three.  Thus a $J.1m_6$ core has

$$
12+\nu_{222}\le18
$$

torus variables before component splitting.

After substituting the fixed anchor and seed point, the projected rational
core problem consists exactly of:

- the affine coefficient equation $r_p=0$ at every cell with $f_p=0$;
- the open condition $r_p\ne0$ at every cell with $f_p=1$; and
- no retained equation at cells with $f_p\ge2$.

All factor entries on declared supports are nonzero.  A constructive solver
may work directly in factor coordinates or an equivalent torus chart, but it
must preserve the affine right-hand side and every open condition.

Compile the $f_p=0$ equations first as an exact affine system in tagged core
occurrence coordinates.  Rational row reduction retains the affine RHS, a
kernel basis, and a reconstruction map.  A checked charged left separator may
prove that this affine occurrence system is inconsistent.  Consistency only
passes the problem onward: the reconstructed occurrences must still lie on
the literal nonzero rank-one tori.  Every $f_p=1$ condition is retained as an
inequation/localization.  Split the system by the physical overlap-component
graph before invoking any general solver.

The compiler's GF(2) rectangle RREF rows are parity/sign infrastructure, not
rational Segre equations.  In particular the familiar `222` row `0x96` must
never be interpreted as a rational linear or binomial identity.  General
rational work uses the literal factor monomials above; finite sign work uses
actual reconstructed factor-sign assignments.  Likewise $\kappa(222)=4$ is a
codimension count, not permission to choose four convenient polynomial
generators without proving they define the required localized rank-one locus.

Plan 9 explores three nested positive routes.

### 8.2 Canonical all-one section

Put value $+1$ on every occurrence of each nonlinear term.  Test the
absorption table literally.  A pass gives an immediate exact integral or
rational reconstruction through `u3_flexible_lift.py`.

### 8.3 Finite rank-one sign states

Enumerate the gauge-quotiented $\{\pm1\}$ occurrence states already compiled
for profiles `122/212/221/222`.  Factor over connected nonlinear-core
components and test the same residual table.  Retain every concrete state
needed to reconstruct a first realization.

This is a complete finite sign slice, but not the complete rational torus.
Its failure is `sign_slice_empty_general_rational_unknown`.

### 8.4 Bounded rational core probes

For a small, predeclared set of minimum-core types surviving §8.3, build the
literal factor-variable equations after projecting away flexible
occurrences.  Seek constructive rational points with exact substitution and
factor reconstruction.  Unsupported, timed-out, or inconclusive probes are
`unknown`.

Plan 9 does not need general algebraic UNSAT certificates.  It may report a
rational exclusion only when an exact method actually completes on the
declared fixed core and all nonzero conditions are represented.  An affine
separator proves only the inconsistent affine branch; a general nonlinear
negative requires a literal checked polynomial/localization certificate.
Pivot failure, an uncovered denominator branch, timeout, or unsupported
solver status is `unknown`.  Otherwise
the steering report identifies rational core solving as future work.

For every positive core point, construct the complete known-term map from the
seven anchor terms, three fixed seed sections, and six nonlinear terms, then
call

```text
flexible_lift(full_23_indices, known_terms=anchor + seeds + K)
```

with the concrete seven flexible columns from that support completion.  The
independent gate verifies the requested support, supplied known point, full
GF(2) word, reconstructed nonzero factors, and all 729 rational Brent
coordinates.

### Phase-3 exit gate

- Every attempted core records which of §§8.2--8.4 ran and its exact scope.
- Every positive point reconstructs every rank-one factor and passes all 729
  rational Brent equations independently.
- A failed sign slice never becomes a failed rational fiber.
- At least one real support hit, if any exist in completed Phase-2 units,
  reaches the all-one and finite-sign gates.

---

## 9. Phase 4 — Deficit-component atlas

The aim is to learn reusable solution-gadget combinations, not merely collect
large support tuples.  For every full support hit and every near-minimal
port-feasible core, build a corner-relative repair template containing:

- root edges and low seeds;
- selected nonlinear goals, columns, profiles, and full junk masks;
- the six-port signature and all off-port residual labels;
- $h$, $\kappa$, $\iota$, connected components, and measured core width;
- which flexible domains close each residual component;
- support count and coefficient status; and
- orbit/canonical data under the actual fixed-anchor stabilizer.

Canonicalization occurs only after literal validation.  Templates with only
port feasibility are labelled `projected`; full GF(2) completions are
`support`; exact rational realizations are `algorithmic`.  Only an exact
relative equality between reconstructed endpoints may be called a molecule
or move.  Plan 9 does not claim that the collected templates generate,
connect, or optimize the whole fiber.

### 9.1 Exact relative decomposition

Use the existing block-26 presentation as the reference endpoint:

```text
reference: fixed anchor + 19 residual singletons           cost 26
candidate: fixed anchor + 3 seeds + 6 nonlinear + 7 flexible  cost 23
```

Cancel the common anchor and any literally common residual terms, then build
the signed physical-occurrence intersection graph of the two residual
presentations.  For a GF(2) support hit its connected components are
support-molecule candidates.  For an exact rational presentation, independently
expand each signed component.  Distinct components have disjoint physical-cell
support, so the global equality forces every component sum to zero; literal
replay checks that implication before the component is called a molecule.

At $J.1m_6$, a connected component containing $e$ low seeds contains exactly
$2e$ nonlinear port terms and has cost deficit
`reference terms - candidate terms = e`.  Derive and mutation-test this
from the port bijection and literal component incidence.  The complete
minimal-core gadget-combination type is consequently one of the three
partitions of total deficit three:

$$
1+1+1,
\qquad
2+1,
\qquad
3.
\tag{9.1}
$$

Flexible chains can merge seed groups through off-port cells, so this
partition is an outcome of the physical component graph rather than an
assumed block separation.  Disconnected zero-deficit flexible buffers may
coexist; record them separately and do not include them in the positive-deficit
partition.

### 9.2 Atlas comparisons

Compare the atlas for:

- the six distinct one-port nonlinear terms forced in $J.1m_6$ and how their
  off-port junk couples or separates;
- chains or trees that export and reabsorb off-port junk;
- disconnected cores independently absorbed by the fringe;
- the smallest coupled cores defeating the finite sign slice; and
- root types whose difficulty is controlled by full-mask width rather than
  nonlinear-core size.

This is the concrete discovery product of Plan 9.  Corpus algorithms,
corner-normal flows, embedded-U2 atoms, hub composition, and transformed
block roots may annotate a verified component after the fact.  They neither
seed active work nor determine Plan 9's next branch: corner-normal directions
leave the margin-only stratum, corpus examples use leaking anchors, and
hub/Kronecker constructions require an exact arrow before context lifting.

---

## 10. Phase 5 — Steering decision

Emit one compact report binding:

1. the inherited Plan-8 replay;
2. complete widened-domain and all-root port spectra;
3. exact $J.1m_6$ shard coverage and unvisited frontiers;
4. full-mask counts and support witnesses by $\nu_{222}$ and root type;
5. coefficient outcomes separated into all-one, sign-slice, rational-positive,
   rational-negative, and unknown;
6. the deficit-component atlas and its `1+1+1`, `2+1`, or `3` types;
7. observed state width, component structure, and cost projection; and
8. exactly one recommended next plan.

Use this decision order.

1. **Verified rational 23-term hit:** recommend immediate hit audit,
   equivalence/orbit classification, tangent rigidity, and neighboring
   anchored-solution study.  Do not widen first.
2. **Complete exact $J.1m_6$ support miss:** preserve the minimum-core scoped
   exclusion and recommend a separate $h=7$ margin-only plan.  Plan 9 does
   not skip the remaining within-family core sizes to reach junctions.
3. **Support hits but finite coefficient slices are the bottleneck:** recommend
   a rational nonlinear-core fiber plan on the smallest recurring core types.
4. **Support completion is viable but width blocks adequate coverage:**
   recommend a backend plan targeted at the measured components/elimination
   obstruction, without widening the family.

A bounded absence of hits is not an exact miss and does not authorize option
2.  Junctions become eligible only after a future exact union over all
$h=6,\ldots,13$ margin strata, not from this plan's result.  The report selects
the earliest decision whose premises were actually established.

---

## 11. Checks and command surface

The intended coordinator surface is:

```text
python u3_plan9.py check
python u3_plan9.py domains
python u3_plan9.py port-census
python u3_plan9.py pilot
python u3_plan9.py coefficients
python u3_plan9.py atlas
python u3_plan9.py report
python u3_plan9.py status
```

Commands may be combined internally when cached prerequisites exist, but
each report is reproducible from canonical inputs.  The focused tests cover:

- flexible-subset and no-junction domain guards;
- complete-mask versus 729-bit residual equivalence;
- all-root port spectra through two root enumerations;
- duplicate-mask multiplicity and concrete preimage retention;
- the six-port/six-distinct-goal transversal theorem;
- residual-weight and seven-domain flexible-matching equivalence;
- 0/1/3/7-cell parity, order, resume, and mutation controls;
- primary/reference agreement on brute-force-sized problems;
- all-one and finite-sign absorption controls;
- normalized core-ratio variables, affine RHS/kernel reconstruction, and
  $f_p=1$ localization mutations;
- exact factor reconstruction and 729-equation replay;
- deficit-component identities and the three partitions of deficit three;
- exact support/count status for a completed real shard; and
- honest status under caps, empty sign slices, and unsupported rational probes.

Review is substantive and divided by concern: one reviewer replays domain and
root coverage, one attacks parity/coefficient correctness, and one challenges
the deficit-component interpretation and stopping decision.  Acceptance means
no remaining correctness or scope blocker; it is not a ceremonial signature.

---

## 12. Immediate implementation order

1. Replay Plan 8 and freeze the Plan-9 domain rule.
2. Implement the widened margin compiler with complete masks and preimages.
3. Reproduce the all-root port-arity-one and universal minimum-six theorem.
4. Freeze the $J.1m_6$ root/core shards from those results.
5. Implement port transversals, the residual matching test, and exact
   seven-flexible-domain counting.
6. Use the generic multi-mask engine only as an independent path and add
   brute-force/mutation controls.
7. Complete one real integration shard, then run the bounded campaign.
8. Route support hits through full GF(2) replay.
9. Implement normalized core projection, all-one, and finite-sign absorption.
10. Run bounded exact rational probes only on declared recurring core types.
11. Build the deficit-component atlas and verify any exact molecules.
12. Obtain the three independent reviews, repair substantive findings, emit
    the steering report, and stop before beginning the selected next plan.

---

## 13. Successes and non-goals

Scientifically useful Plan-9 outcomes include:

- a verified rational 23-term presentation;
- a complete exact exclusion of the fixed-anchor $J.1m_6$ family;
- exact support spectra for meaningful minimum-core strata;
- a finite sign-feasibility classification of recurring core types;
- a reusable collection of exact or sharply typed repair templates; or
- a measured proof that full-mask width, rather than word-space size, is the
  next implementation bottleneck.

Plan 9 will not:

- run an $h\ge7$ full-mask completion work unit;
- admit junction cover-one columns;
- change or leak the seven-term corner anchor;
- use transformed block roots or external corpus payloads;
- claim $h$, $\iota$, treewidth, or junction count is bounded by deficit;
- interpret a support hit as a rational algorithm;
- interpret an empty sign slice as rational impossibility;
- claim a template library is a complete Markov basis or groupoid;
- use corner-normal flows, embedded-U2 atoms, corpus examples, or hubs as
  active generators or steering shortcuts;
- launch hub/Kronecker towers, knot/carrier invariants, or global lower-bound
  machinery; or
- erase incomplete intervals by canonicalization, symmetry, or timeout.

The intended lesson is narrow and decisive: determine whether a small
nonlinear margin core can repair the rigid corner's six ports without creating
an unabsorbable full junk boundary, and learn the exact local combinations
that succeed or explain whether the next work belongs to rational core
geometry, a better support backend, or the separate $h=7$ margin layer.
