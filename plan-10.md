# Plan 10 — Seed-boundary-zero buffers and the first near-residual layer

> **Status:** implemented after the completed Plan-9 `J.1m_6` exclusion;
> measured results and the terminal steering decision are in `u3_plan10.md`.
>
> **Scope:** retain the exact seven-term embedded Strassen corner, the three
> unique distance-one residual seeds, the same 7,633 raw roots, weight 23,
> margin cover-one completion, and one choice per unmatched goal.  Activate
> only the next forced nonlinear layer: six one-port nonlinear terms, one
> nonlinear term touching no seed-boundary port, and six flexible terms.
> This family is named `J.1m_7`.  Do not activate full-mask `h=8`, junctions,
> leaking anchors, transformed block roots, or a general rational-UNSAT lane.
>
> **Purpose:** decide whether one seed-boundary-zero nonlinear term can act as
> the cancellation buffer missing from Plan 9; locate failure exactly at the
> low-residual, buffer-alignment, pinned-flexible, or coefficient layer; and
> collect a separated structural preview of the two `h=8` mechanisms so the
> following plan is chosen by evidence rather than by blindly incrementing
> `h`.

---

## 1. Outcome inherited from Plan 9

Plan 9 fixed the pure Strassen corner and one of 7,633 residual three-seed
matchings.  For every root it chose exactly one nonlinear margin term on each
of the six odd seed-boundary ports, with six distinct goal pins, leaving seven
goals flexible.

Projection was universally feasible.  Every root had a six-port transversal,
and the concrete six-core population summed to

```text
2,569,538,429,152.
```

Full-mask parity behaved completely differently.  The exact permanent-bit
bound excluded every concrete core before the residual reached the
seven-flexible-domain gate.  Thus the declared `J.1m_6` family has no GF(2)
support word.  This is not a global rank-23 lower bound and does not exclude a
rational decomposition whose occurrence incidence lies outside the declared
GF(2) support family.

The root-300 unpruned control exposed the mechanism particularly clearly.  Its
31,474,080 six-port cores have exact minimum off-port residual weight 20,
whereas seven flexible terms can repair at most seven odd labels.  Across the
global campaign, the important fact was not the number of words but that a
prefix-stable physical-label obstruction counted enormous subtrees exactly.

Plan 10 therefore preserves five lessons.

1. The rigid anchor and residual matching are still the correct finite base.
2. Port feasibility is only a projection; complete off-port masks govern the
   next decision.
3. Flexible absorption is downstream of support and was not the Plan-9
   bottleneck.
4. Concrete mask multiplicities and goal pins must survive every compression.
5. The next experiment must test a cancellation mechanism, not merely a
   larger word population.

---

## 2. Objective and stopping point

For one Plan-9 root `R`, Plan 10 studies words of the form

```text
7 exact anchor terms
  + 3 fixed low seeds
  + 6 nonlinear terms, one on each seed-boundary port
  + 1 nonlinear term touching no seed-boundary port
  + 6 flexible margin terms
  = 23 terms.
```

The seventh nonlinear term is called a **seed-boundary-zero buffer**.  It is
zero only under projection to the six seed-boundary cells.  It still has
three or seven literal physical junk cells and is not a zero object, a
Plan-7 path-insertion buffer, or a closed hub.

Plan 10 will:

1. replay Plan 9 and freeze its dictionary, anchor, roots, domains, masks,
   preimages, and six-port ordering;
2. compile every root-local seed-boundary-zero nonlinear choice;
3. enumerate only the exact six-core residual bands that one buffer and six
   flexible terms can possibly repair;
4. join those cores to compatible unused-goal buffers and solve the remaining
   six flexible domains exactly;
5. replay every support witness against all 729 target cells and route real
   hits through the existing three-valued coefficient machinery;
6. build a useful near-miss atlas even if the support locus is empty;
7. compute a cheap, separated `h=8` structural inventory without starting an
   `h=8` full-mask search; and
8. emit one next-scope decision.

The plan stops at that steering point.  An exact `h=7` miss does not by itself
authorize `h=8`; a bounded or capped miss does not authorize any widening.

### 2.1 Sufficient completion evidence

Plan 10 is implemented when the following exist.

- The Plan-9 manifest, all-root result, and root-300 residual control replay
  unchanged.
- All 7,633 root-local buffer catalogs are rebuilt from canonical columns and
  conserve every nonlinear choice between zero-port and one-port buckets.
- The residual-band theorem of §3 is independently checked from literal
  masks.
- The threshold-12 six-core traversal agrees with brute force or the unpruned
  path on declared controls and reproduces Plan 9 when reset to threshold 7.
- At least one complete real root reaches an exact `J.1m_7` support count.
- Every declared campaign shard returns an exact result or a replay-checked
  first-unvisited frontier.  Only completed roots contribute to an exclusion.
- Every support witness is a distinct 23-column word with seven distinct
  nonlinear goal pins, the correct six flexible goals, and a 729-bit replay.
- Every rational positive reconstructs literal nonzero rank-one factors and
  passes all 729 Brent equations.  Finite sign or grid misses remain
  `unknown` for the general rational fiber.
- The near-miss atlas identifies the first nonempty and first empty gate.
- The two `h=8` projected modes are counted separately, without starting
  either full-mask family.
- Three substantive reviewers report no remaining correctness or scope
  blocker.

Full all-root `J.1m_7` completion is the preferred outcome and is suggested
by the pre-plan workload measurements in §7.3.  If frozen caps are reached,
Plan 10 may finish with literal frontiers and a backend recommendation, but it
must not report an exact all-root miss.

---

## 3. Exact `h=7` structure

### 3.1 Forced grading

For any margin-only completion, let `z` be the number of selected nonlinear
terms touching no seed-boundary port.  Write the odd number of selected terms
on port `p` as `1+2e_p`.  Plan 9 proved every nonlinear margin option touches
at most one seed port, so

\[
h=6+z+2\sum_{p\in b_R}e_p.
\tag{3.1}
\]

At `h=7`, equation (3.1) forces

\[
z=1,\qquad e_p=0\quad\text{for every port }p.
\tag{3.2}
\]

Hence every candidate has exactly one term on each of the six ports and one
seed-boundary-zero buffer.  All seven nonlinear terms have distinct goal pins
because the family still chooses exactly one term per unmatched goal.  The
other six unmatched goals are flexible.

This is a complete structural theorem for the active family, not a heuristic
search order.

### 3.2 Near-residual theorem

Let `K_6` be the six one-port core.  After its port bits cancel the seed
boundary, write

\[
\rho_6=\bigoplus_{d\in K_6}J_{\rm off}(d).
\tag{3.3}
\]

Every off-port mask has size two or six, so `|rho_6|` is even.  Plan 9's
stronger campaign ledger proved directly that every core has a permanent-bit
lower bound above seven: zero cores reached its residual gate.  Therefore no
six-core residual of weight at most seven exists.  This conclusion uses the
literal residual ledger; it would not follow merely from a flexible-matching
or support miss.

Let `B` be a seed-boundary-zero buffer mask.  A non-`222` nonlinear buffer has
`|B|=3`; a `222` buffer has `|B|=7`.  After inserting it, the six flexible
domains must realize

\[
\sigma=\rho_6\mathbin\triangle B.
\tag{3.4}
\]

Because each flexible choice contributes zero or one junk label, support
requires `|sigma| <= 6`.  The triangle inequality gives

\[
|\rho_6|\le |B|+|\sigma|\le13.
\tag{3.5}
\]

Combining even parity, the Plan-9 exclusion, and (3.5) leaves exactly

\[
\boxed{|\rho_6|\in\{8,10,12\}.}
\tag{3.6}

If `k=|rho_6 intersect B|`, then

\[
|\sigma|=|\rho_6|+|B|-2k.
\tag{3.7}

Thus the complete overlap gate is:

| six-core residual | buffer type | required overlap |
|---:|---|---:|
| 8 | non-`222`, size 3 | 3 |
| 8 | `222`, size 7 | at least 5 |
| 10 | `222`, size 7 | at least 6 |
| 12 | `222`, size 7 | 7 |

A size-three buffer cannot repair residual weight 10 or 12.  Since an even
six-core residual is XORed with an odd buffer, every buffered residual has odd
weight.  Any capacity survivor therefore has weight 1, 3, or 5; weight zero,
two, four, or six is impossible.

The **cancellation gain**

\[
g(\rho_6,B)=|\rho_6|-|\rho_6\triangle B|
           =2|\rho_6\cap B|-|B|
\tag{3.8}
\]

is recorded as an observable, not used as a substitute for literal masks.

### 3.3 Exact flexible criterion

After fixing `K_6` and `B`, let `L` be the six remaining goal domains.  Build
the bipartite graph between the odd labels in `sigma` and domains in `L`; a
label is adjacent to a domain exactly when that domain contains its singleton
flexible choice.

A support completion exists exactly when the graph has a matching covering
`supp(sigma)`.  A first witness uses those singleton choices and the zero-junk
choice in every unused domain.  Exact support counts still use the
multiple-choice parity DP, because additional singleton labels may occur in
cancelling pairs.  Counts retain all concrete column preimages.

Every accepted word is then replayed as the full anchor, seeds, seven
nonlinear choices, and six flexible choices against the canonical 729-bit
target.

### 3.4 Root-300 transfer control

Root 300 has exact minimum six-core residual weight 20.  A buffer toggles at
most seven cells, so its buffered residual has weight at least 13, above the
six-flexible capacity.  Root 300 is therefore an exact negative `J.1m_7`
control without enumerating buffer pairs.

---

## 4. Reuse, new surface, and environment

Plan 10 extends the implemented Plan-9 stack rather than rebuilding its
dictionary, anchor, domains, roots, parity DP, coefficient gate, atlas, or
campaign codec.

| existing component | Plan-10 role |
|---|---|
| `u3_margin_core.py` | literal widened domains, profiles, masks, preimages, and root projections |
| `u3_j1m6.py` | canonical six-port traversal, suffix counting, permanent-bit bound, flexible solver, replay, and resumable shards |
| `u3_core_coefficients.py` | normalized nonlinear tori, affine projection, all-one/sign/grid routes, and positive lifting |
| `u3_deficit_atlas.py` | typed projected/support/algorithmic levels and exact relative controls |
| `plan9_records.py`, `u3_plan9.py` | model for minimal work/result/frontier records, literal shard decoding, adjacent combination, and steering |

The expected new surface is deliberately small.

- `u3_j1m7.py`: typed seed-boundary-zero catalogs, threshold-12 near-core
  traversal, exact buffer joins, six-flexible completion, and witnesses.
- `plan10_records.py`: only the manifest, work/result/frontier, and steering
  fields actually emitted by the campaign.  Frozen Plan-9 records are not
  mutated.
- `u3_plan10.py`: checks, campaign coordination, atlas report, `h=8` preview,
  and steering.
- `plan10_apoly_check.py`: optional independent exact checks using the shared
  environment described below.
- `u3_plan10.md`: measured implementation status.
- focused `test_plan10_*.py` modules.

The six-port engine should be parameterized by residual threshold and a leaf
consumer rather than copied.  Threshold 7 must continue to reproduce Plan 9;
threshold 12 supplies Plan 10's near cores.

Persistence remains proportional to computation.  A work unit binds a root,
half-open six-core ordinal interval, threshold, buffer catalog, order, and
caps.  A result contains literal gate counts plus either terminal support
counts/witnesses or the first-unvisited replayable frontier.  No authority
ledger, signature ceremony, review database, or witness-free certificate is
part of the implementation.

### 4.1 Read-only use of `apoly`

Plan 10 reuses Environment A from
`/home/ogi/github/poly_complex/SETUP.md` without modifying that repository or
environment.  The verified invocation is

```text
/home/ogi/miniforge3/bin/conda run --no-capture-output -n apoly ...
```

The current relevant versions are SymPy 1.14.0, NetworkX 3.6.1, NumPy 2.4.6,
and SciPy 1.17.1.  Core project execution and tests remain standard-library
Python.  No package installation, persistent activation, environment update,
or write under `/home/ogi/github/poly_complex` is allowed.

The checked optional path uses:

- NetworkX as an independent matching implementation on selected real and
  synthetic six-flexible problems;
- SymPy exact arithmetic to rebuild selected affine and augmented ranks,
  charged separators, and any rational positive; and
- coefficientwise replay of any positive against all 729 Brent equations.

The independent path consumes literal serialized problems or factors, not
only project hashes.  It is a second arithmetic/matching backend, not an
independent dictionary compiler.  Julia/Oscar/Catlab and Lean are unnecessary
for this bounded plan.

---

## 5. Phase 0 — Replay and freeze

Before changing the solver:

1. run the complete focused Plan-9 suite;
2. replay `python u3_plan9.py check` and `status`;
3. bind the Plan-9 manifest and its three all-root shard digests;
4. replay root 300's exact minimum residual 20;
5. replay duplicate-mask, cancelling-pair, generic-parity, cap, resume, and
   mutation controls; and
6. run the existing nonlinear rational positive through 729 equations.

Freeze a Plan-10 manifest containing the inherited manifest ID, active family
`J.1m_7`, residual threshold 12, root order, buffer rule, six-core order,
flexible-domain rule, and exact solver configuration.

Phase 0 exits without constructing an `h=7` result.

---

## 6. Phase 1 — Complete seed-boundary-zero compiler

For every root and every unmatched goal, partition the domain's nonlinear
margin choices by intersection with the six seed-boundary cells:

```text
zero: touches no seed-boundary cell;
one:  touches exactly one seed-boundary cell.
```

The Plan-9 arity theorem forbids a larger intersection.  A typed buffer record
retains:

- root and goal;
- concrete column and profile;
- complete junk mask and sorted physical cells;
- mask size 3 or 7;
- exact mask-preimage tuple;
- curvature and `222` flag; and
- expansion replay showing `column = pinned goal XOR junk mask` at GF(2)
  support level.

For each root report:

- zero/one-port counts by goal, layer, and profile;
- exact mask multiplicities;
- distinct-goal compatibility with each six-port domain;
- number of available buffer choices after each six-core goal set; and
- digests for the literal catalog and its independent rebuild.

### Phase-1 gate

- All 7,633 roots compile.
- Every nonlinear choice is conserved exactly once in the zero/one partition.
- Every zero choice is disjoint from the boundary and has size 3 or 7.
- Every one choice agrees with the Plan-9 port-domain compiler.
- Concrete preimages remain lossless.
- The primary and independent root routes agree on every buffer catalog.

### Pre-plan workload targets

A read-only exploratory audit observed 51,215,128 root/goal/column incidences
over all roots, with 6,424--6,904 seed-boundary-zero choices across the
thirteen unmatched domains of one root.  Its profile totals were

```text
122:  5,797,148
212:  5,797,148
221:  5,797,148
222: 33,823,684.
```

These values are acceptance targets only after the compiler rederives them.
Multiplying the Plan-9 six-core populations by the buffer widths would create
roughly `10^16` pairs and is explicitly forbidden as an execution strategy.

---

## 7. Phase 2 — Threshold-12 near-core engine

### 7.1 Generalize the existing traversal

Reuse the six-port-to-six-distinct-goal traversal.  At a prefix with partial
XOR `x` of selected off-port masks and union `U` of all remaining off-port
option masks, the bits

\[
x\setminus U
\]

are permanent in every descendant.  If more than 12 such bits remain, every
final six-core residual is outside (3.6), so the complete subtree is excluded
and its concrete descendant population is added by the exact suffix counter.

The threshold is a parameter bound into the work-unit configuration.  It is
not silently changed from Plan 9.  At a leaf retain only residual weights 8,
10, and 12, together with:

- root and concrete core ordinal;
- six goal pins, columns, profiles, and off-port masks;
- exact residual mask and weight;
- `nu_222`, curvature, interaction/components, and width descriptors; and
- complete concrete multiplicity.

The core traversal does not enumerate buffers.  It emits a compact join input
keyed at least by `(root, core ordinal, used-goal mask, residual mask)`.

### 7.2 Independent controls

- Threshold 7 reproduces the documented Plan-9 root rows and exact miss.
- Threshold 12 agrees with an unpruned scan on brute-force-sized intervals.
- A second meet-in-the-middle or explicit six-layer route agrees on selected
  real intervals.
- Mutating a residual mask, goal pin, preimage multiplicity, ordering, or
  threshold changes the record or fails replay.
- Root 300 emits no near core.

### 7.3 Outcome-blind workload preflight

An exploratory threshold-12 scan, not yet an implemented Plan-10 result,
found only 0--90 near cores per sampled root, all at weight 12.  Roots 0--9
had counts

```text
48, 48, 8, 90, 40, 90, 40, 8, 90, 40.
```

Direct unused-goal buffer joins on those roots tested 29,152--325,872 choices
per root and found no overlap-qualified pair.  These values are benchmark and
regression targets, not a scientific sample, an all-root inference, or a basis
for selecting favorable roots.

Use deterministic outcome-blind representative pilots to measure transitions,
near-core counts, buffer tests, and memory, then freeze root/core shards.  If
an all-root near-core pass is used instead, persist its literal rows and count
it as Phase-2 campaign evidence; do not perform a throwaway all-root preflight
and repeat the same work.  Do not inherit Plan 9's equal-root shard boundaries
without checking their new workloads.

### Phase-2 gate

- Every declared six-core interval is accounted for by visited leaves plus
  exact pruned-subtree populations.
- Every emitted core has weight 8, 10, or 12 and replays literally.
- At least one real root completes.
- Capped work retains the exact first-unvisited core and completed-segment
  digest.

---

## 8. Phase 3 — Exact buffer join and support campaign

### 8.1 Join order

For every retained six-core, inspect only seed-boundary-zero choices whose
goal is not among the six port goals.  Apply the exact overlap table before
any flexible computation.  A direct mask join is the baseline.  Introduce an
inverted subset/near-subset index only if preflight shows it is needed; the
index must preserve goal pins, profiles, complete masks, and concrete
preimages.

For each joined pair record the attrition ledger:

```text
six-core near-band count
-> unused-goal buffer tests
-> overlap-qualified pairs
-> buffered residuals of weight 1/3/5
-> flexible-capacity survivors
-> exact six-domain flexible support cores
-> concrete support words
-> 729-bit support replays.
```

The distinction between `overlap-qualified` and `flexible-capacity` is
intentional: the overlap formula establishes the residual weight, while the
pinned flexible domains decide whether those labels are reachable.

### 8.2 Exact counts and witnesses

Use the matching theorem for a first completion and the six-domain
multiple-choice parity DP for exact counts, including cancelling pairs and
all concrete preimages.  Construct a canonical first word for every retained
structural signature and replay:

- the fixed anchor;
- the three seed columns;
- six one-port nonlinear columns;
- one seed-boundary-zero nonlinear column; and
- six flexible columns.

The word must have weight 23 and reproduce the complete target mask.

As an independent projected population oracle, if `P_R(t,s)` is the Plan-9
concrete port polynomial, then

\[
\frac{[t^7]P_R(t,1)}{25^6}
\tag{8.1}
\]

equals the number of concrete six-port-core/unused-goal-buffer pairs before
the full-mask overlap gate.  The factor `25^6` removes the six irrelevant
projected flexible choices.  The direct pair compiler and polynomial route
must agree root by root; this catches goal-collision and multiplicity errors.

### 8.3 Shards, caps, and combination

Shard by root and half-open six-core ordinal interval.  A frontier binds the
threshold, root problem, buffer catalog, completed segment digest, exact gate
counters, first witness if one occurred, and first unvisited ordinal.

The literal shard codec must:

- rebuild root/work/result associations;
- reject gaps, overlaps, and reordered combination;
- recompute row and aggregate counters;
- retain every unresolved frontier; and
- permit exact completed-prefix replay.

Caps terminate computation, never a mathematical family.  A global miss
requires terminal coverage of all 7,633 roots.

One six-core ordinal is the atomic commit unit.  Buffer joins, flexible DP,
and all counters for that core are provisional until its complete processing
finishes.  If a cap fires inside that work, discard the provisional state and
resume from the same six-core ordinal; never persist a partly joined core as
completed coverage.

### Phase-3 gate

- Specialized and independent solvers agree on all declared controls.
- Every completed root has exact counts at every attrition gate.
- Every support witness passes the 729-bit target replay.
- No unfinished root contributes to an exclusion or to `h=8` authorization.

---

## 9. Phase 4 — Coefficient routing

Generalize the coefficient compiler from a hard-coded `6 nonlinear + 7
flexible` split to a canonical partition of the thirteen completion goals.
Keep the Plan-9 wrapper and tests unchanged.  In `J.1m_7`, seven nonlinear
terms contribute

\[
14+\nu_{222}\le21
\tag{9.1}
\]

normalized nonzero ratio variables.

For every selected flexible support, retain the exact conditions

| flexible multiplicity `f_p` | rational residual condition |
|---:|---|
| 0 | `r_p = 0` |
| 1 | `r_p != 0` |
| at least 2 | no condition |

Run, in order:

1. the exact affine occurrence projection with RHS, kernel, reconstruction,
   and all localizations retained;
2. the canonical all-one nonlinear section;
3. the complete gauge-quotiented finite sign slice; and
4. a bounded exact rational grid or constructive probe on predeclared
   recurring core types.

Only a checked charged separator makes its stated affine branch negative.
Sign/grid exhaustion, timeout, unsupported charts, or localization failure
remain `unknown` for the general rational fiber.  Every positive passes the
known-core/flexible lift and all 729 rational Brent equations.

If Phase 3 produces no support hit, the real coefficient-attempt count is
zero; controls still replay, but no synthetic object is promoted into the
scientific atlas.

The read-only `apoly` checker independently replays matching and exact linear
algebra on selected real candidates, or on the declared controls if the real
support family is empty.

---

## 10. Phase 5 — Near-miss and buffer-motif atlas

Plan 9's atlas was empty below one projected root because no core reached its
residual gate.  Plan 10 deliberately records the new nonempty intermediate
levels:

```text
six_core_low_band
buffer_aligned
flex_capacity
support
algorithmic.
```

An entry retains:

- root, seed matching, and actual fixed-anchor stabilizer context;
- six-core residual mask and weight 8/10/12;
- buffer goal, profile, size, mask, overlap, and cancellation gain;
- pre- and post-buffer components and interaction width;
- the six remaining flexible domains and any matching obstruction;
- concrete counts and first literal witnesses;
- support and coefficient status; and
- canonicalization only after literal validation.

No `six_core_low_band`, `buffer_aligned`, or `flex_capacity` object is called
a molecule.  A molecule requires two exact equal-target endpoints and their
literal relative difference.  Recurrence of a mask pattern is a diagnostic,
not a generation theorem.

### 10.1 Non-blocking teacher comparison

Use the verified singleton block-26 presentation as a reference fingerprint.
A claimed genuine or sheared block-product root enters only after literal
729-equation replay.  External corpus material enters only if its complete
checksum-pinned payload is already available and verifies; acquiring missing
payloads is not Plan-10 setup work.

Teacher objects may be compared by residual weight, overlap, component, and
buffer signature.  They are never active search terms, pruning premises,
witnesses for `J.1m_7`, or evidence that the fixed-anchor family contains a
known algorithm.  `unavailable` is an acceptable non-blocking teacher result.

---

## 11. Phase 6 — Separated `h=8` preview

Plan 10 does not solve `h=8`.  It computes enough projection and capacity data
to prevent the next plan from conflating two different mechanisms.

Equation (3.1) gives exactly:

| mode | nonlinear structure | flexible terms |
|---|---|---:|
| two-buffer | one term on every port plus two seed-boundary-zero terms | 5 |
| repeated-port | three terms on one port and one term on every other port | 5 |

For every root, refine the cheap port polynomial or equivalent DP by:

- mode;
- zero-port count;
- repeated port, when present;
- distinct-goal feasibility;
- profile inventory and `nu_222`; and
- projected concrete population.

Do not aggregate both rows into “eight nonlinear terms.”

### 11.1 Capacity sidecar

The `h=8` nonlinear correction has even mask parity in both modes.  Five
flexible terms can therefore leave only final residual weight 0, 2, or 4, not
an arbitrary weight at most five.

For the two-buffer mode, the two buffer sizes sharpen the necessary six-core
precursor ceilings to:

| buffer sizes | maximum precursor residual |
|---|---:|
| `3+3` | 10 |
| `3+7` | 14 |
| `7+7` | 18 |

For the repeated-port mode, the two additional same-port terms cancel their
two port bits.  Their off-port masks have sizes two or six, giving:

| extra off-port sizes | maximum precursor residual |
|---|---:|
| `2+2` | 8 |
| `2+6` | 12 |
| `6+6` | 16 |

The repeated-port inventory must enumerate the unordered three-term choice at
its distinguished port canonically.  Choosing one of those terms as a
six-port “base” would count every word three times and is forbidden.

These are necessary capacity bounds, not support predictions.  A bounded
six-core residual census through weight 18 may be collected as a sidecar.  It
must not delay exact `h=7` work, and a partial sidecar cannot exclude either
`h=8` mode.  An exact all-root absence through weight 18 would exclude both
modes without launching an `h=8` solver.

No `h=8` full-mask word, flexible solve, coefficient attempt, or campaign work
unit belongs to Plan 10.

---

## 12. Steering decision

Emit one report binding Plan-9 reuse, buffer compilation, near-core coverage,
join attrition, support counts/frontiers, coefficient outcomes, atlas levels,
teacher availability, and the separated `h=8` preview.

Use the earliest applicable row.

| observed outcome | diagnosis | next scope |
|---|---|---|
| Verified rational `h=7` hit | One-buffer mechanism works completely | Audit, orbit/equivalence, rigidity, and neighboring buffered fibers |
| GF(2) support hits but rational status remains unknown | Coefficients are the first unresolved layer | Rational geometry of the smallest recurring buffered cores |
| Buffered residuals reach weight 1/3/5 but flexible matching always fails | Pinned absorption geometry is decisive | Study that obstruction and use the `h=8` preview to choose a mode |
| Low-band six-cores exist but no compatible buffer exists | One-buffer alignment is insufficient | Prefer two-buffer `h=8` only if its preview supports it; otherwise inspect repeated-port mode |
| No `h=7` precursor exists, but weight 14--18 six-cores occur | The first capacity-compatible mechanism may be `h=8` | Select the better of the two inventoried modes |
| Exact all-root absence through weight 18 | Both `h=7` and `h=8` are capacity-excluded | Seek a multi-layer residual theorem/DP, not a blind `h=9` run |
| Exact coverage is blocked by width or time | No scientific miss was established | Improve the residual/MITM/sharding backend without widening |
| Teacher motifs require leakage or junctions | Strict-anchor mismatch is informative only | Preserve it for a later independent leakage/junction lane |

An empty `h=7` support locus alone does not select `h=8`; the attrition ledger
and mode preview select the mechanism.  A teacher comparison never overrides
the active-family evidence.

---

## 13. Commands, tests, and review

The intended coordinator surface is:

```text
python u3_plan10.py check
python u3_plan10.py buffers
python u3_plan10.py near-cores --start 0 --stop 1
python u3_plan10.py pilot --start 0 --stop 1
python u3_plan10.py coefficients
python u3_plan10.py atlas
python u3_plan10.py h8-inventory
python u3_plan10.py report
python u3_plan10.py status
```

The optional independent path is:

```text
/home/ogi/miniforge3/bin/conda run --no-capture-output -n apoly \
  python plan10_apoly_check.py
```

Focused tests cover:

- Plan-9 replay and frozen-manifest binding;
- exact zero/one-port partition and all-root buffer catalogs;
- size-3/7 and goal-expansion guards;
- the forced `h=7` grading and 8/10/12 residual-band theorem;
- every row and mutation of the overlap table;
- threshold-7 Plan-9 reproduction and threshold-12/unpruned agreement;
- the all-root identity between `[t^6s^0]P_R/25^7`, `min_nu222=0`,
  and the complete Plan-10 near-core census;
- distinct nonlinear goal pins and unused-goal buffer joins;
- specialized versus brute-force/generic support counts;
- cancelling-pair and concrete-preimage multiplicity;
- complete-mask versus 729-bit replay;
- cap, frontier, resume, mutation, shard decode, and adjacent combination;
- variable-size coefficient partitions, localizations, three-valued outcomes,
  and 729-equation positive replay;
- strict atlas-level separation;
- the two exact `h=8` projected modes and their capacity bounds; and
- read-only NetworkX/SymPy agreement on selected controls or hits.

Review is divided by substantive concern.

1. A compiler/coverage reviewer attacks the all-root buffer partition,
   preimages, work intervals, and terminal/frontier claims.
2. A combinatorics/solver reviewer attacks the residual theorem, pruning,
   concrete counting, joins, matching, and `h=8` preview.
3. An algebra/steering reviewer attacks GF(2)/sign/rational separation,
   positive replay, atlas interpretation, and the selected next scope.

Acceptance means no remaining correctness or scope blocker.  Review artifacts
are not scientific deliverables and do not replace literal tests or replay.

---

## 14. Straightforward implementation order

1. Replay Plan 9 and freeze Plan-10 inputs.
2. Compile and independently check all root-local seed-boundary-zero choices.
3. Parameterize the six-port traversal and reproduce Plan 9 at threshold 7.
4. Implement threshold 12 and validate the 8/10/12 near-core output.
5. Run outcome-blind preflight and freeze resource-aware shards.
6. Implement the exact unused-goal buffer join and overlap ledger.
7. Attach the six-flexible matcher/count and 729-bit support replay.
8. Complete one real integration root, then run the frozen campaign.
9. Generalize coefficient routing and process every retained real support
   signature.
10. Build the near-miss/buffer atlas and bounded teacher comparison.
11. Compute the separated all-root `h=8` projected inventory and bounded
    capacity sidecar.
12. Obtain the three independent reviews, repair substantive findings, emit
    `u3_plan10.md` and one steering decision, and stop.

---

## 15. Successes and non-goals

Scientifically useful Plan-10 outcomes include:

- a verified rational `h=7` presentation;
- a complete exact `J.1m_7` support exclusion;
- a measured proof that low residuals do or do not occur;
- a classification of buffer alignment or pinned-flexible obstruction;
- a reusable exact near-core/buffer motif atlas; or
- a precise choice between the two `h=8` modes and a multi-layer residual
  theorem/backend plan.

Plan 10 will not:

- solve either `h=8` full-mask family or any `h>8` family;
- admit junction columns, leaking anchors, transformed roots, or corpus terms
  into the active search;
- change the fixed corner, three seeds, weight 23, margin-only rule, or
  one-choice-per-goal rule;
- infer a global tensor-rank lower bound from this GF(2) family;
- infer general rational impossibility from support, sign, grid, timeout, or
  unsupported-chart failure;
- call a low residual, aligned buffer, recurring component, or teacher motif
  a molecule without an exact equal-target relative arrow;
- assume a second block-26 root or incomplete corpus payload is valid;
- claim completion of the union of margin layers `h=6,...,13`;
- treat `h`, interaction count, treewidth, junction count, or deficit as
  interchangeable; or
- advance merely because `h=7` is empty.

The complete Plan-10 product is a mechanism diagnosis:

```text
six-port residual proximity
  -> seed-boundary-zero buffer alignment
  -> pinned six-flexible absorption
  -> exact GF(2) support
  -> rational lifting
  -> structurally selected next mechanism.
```
