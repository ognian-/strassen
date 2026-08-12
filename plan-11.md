# Plan 11 — Exact two-buffer closure of the fixed-anchor margin fiber

> **Status:** implementation scope following the completed Plan-10
> `J.1m_7` exclusion.
>
> **Active family:** `J.1m8-2B`, the fixed pure Strassen anchor, the same
> 7,633 distance-one residual roots and three fixed seeds, exactly one
> nonlinear margin term on each of the six seed-boundary ports, exactly two
> nonlinear seed-boundary-zero margin terms on distinct unused goals, and
> five flexible margin terms.  Every word has 23 terms and one term on each
> unmatched goal.
>
> **Purpose:** compute the identity coefficient of the exact decorated XOR
> convolution whose augmentation, after dividing out the uniform `25^5`
> flexible factor, reproduces Plan 10's projected two-buffer inventory.
> Locate the first decisive gate among residual capacity,
> literal buffer-pair alignment, pinned five-flexible completion, GF(2)
> support, and rational lifting.
>
> **Hard stop:** do not activate the repeated-port `h=8` sibling, junctions,
> leaking or transformed anchors, corpus teachers, molecule-generation
> claims, `h>8`, global rational search, or a tensor-rank lower-bound claim.

---

## 1. Exact inheritance and the new question

Plans 8--10 classified three nested fixed-anchor margin fibers.

```text
Plan 8, J.0:
  thirteen flexible terms cannot touch the six seed defects.

Plan 9, J.1m6:
  six nonlinear port terms touch every defect, but all
  2,569,538,429,152 concrete cores fail the seven-flexible capacity gate.

Plan 10, J.1m7:
  1,576,056 concrete cores enter the residual-12 near band, but no single
  zero-port buffer has the required literal seven-cell alignment.
```

Plan 10 completely covered the same 7,633 roots through 653 verified
fixed-anchor orbit leaders.  It had no frontiers, transported only complete
mathematical counts, and did not transport execution counters.  Its first
empty atlas level was `buffer_aligned`, before flexible absorption, GF(2)
support, or coefficient geometry.

The exact bridge

\[
N_R=\frac{[t^6s^0]P_R(t,s)}{25^7}
\tag{1.1}
\]

counts all and only the Plan-10 near cores of root `R`.  It is positive
exactly when the Plan-9 minimum satisfies `min_nu222=0`.  Globally,

```text
sum_R N_R                         1,576,056
roots with N_R > 0                    7,369
roots with N_R = 0                      264
maximum N_R, at root 5,866             4,808.
```

Every one of those cores has residual weight 12.  No six-core of residual
weight 8 or 10 exists.  Plan 11 asks the next structurally adjacent question:

> Can two individually inadequate seed-boundary-zero terms jointly align
> with a six-port residual so that the five remaining flexible domains close
> the exact 729-bit support equation?

This is the first implementation in the P8-J architecture that explicitly
composes three boundary-state populations rather than attaching a fiber to a
fully selected word.

---

## 2. Frozen family and theorem scope

Let `R` be one of the 7,633 anchored residual roots and let `G_R` be its
thirteen unmatched goals.  A `J.1m8-2B` object contains

```text
 7 supplied exact Strassen-corner terms
+3 fixed minimum-curvature residual seeds
+6 nonlinear margin terms, one on each physical seed port
+2 nonlinear margin terms touching zero seed ports
+5 flexible margin terms
=23 terms.
```

All thirteen completion terms have distinct goal pins.  The two zero-port
terms therefore lie on two distinct goals unused by the six-port core.  They
may have equal junk masks, overlapping masks, or cancelling cells; distinct
goals do not imply disjoint masks.

The reference-deficit tuple remains

\[
(\delta_{26},q,z)=(3,0,0).
\tag{2.1}
\]

Here `q` and `z` are the spatial/junction gradings of the tight all-margin
branch from `plan-8-seed.md`, not the buffer XOR used below.

### 2.1 Why this is one complete `h=8` component

For margin-only nonlinear terms, let `z_0` be the number touching no seed
port and write the odd multiplicity at port `p` as `1+2e_p`.  Then

\[
h=6+z_0+2\sum_p e_p.
\tag{2.2}
\]

At `h=8`, equation (2.2) has exactly two forms:

```text
two-buffer:   z_0=2 and every e_p=0;
repeated-port: z_0=0 and exactly one e_p=1.
```

Plan 11 solves only the first form.  A complete miss excludes
`J.1m8-2B`, not all `h=8`, all P8-J.1, all corner anchors, all GF(2) support
families, or all rational rank-23 decompositions.

### 2.2 Positive and negative stopping are asymmetric

A single independently reconstructed rational 23-term presentation that
passes all 729 Brent equations is a successful terminal discovery even if
later roots retain honest frontiers.  A negative statement requires complete
coverage of every declared root and every decorated completion in the family.

An operational cap or timeout is `unknown`.  It authorizes resumption or a
backend improvement inside Plan 11, never a scientific widening.

---

## 3. The exact composition law

For every root, partition its unmatched goals as

\[
G_R=U\sqcup V\sqcup W,
\qquad |U|=6,\quad |V|=2,\quad |W|=5.
\tag{3.1}
\]

The three roles are:

- `U`: goal pins used by one nonlinear term on each of the six ports;
- `V`: goal pins used by the two zero-port buffers; and
- `W`: the five flexible goal domains.

Work in the XOR group algebra

\[
\mathbb Z[\mathbb F_2^{729}],
\tag{3.2}
\]

decorated by the root, goal partition, profiles, and concrete multiplicity.
Compile three sparse factors.

### 3.1 Six-port core factor

\[
C_R(U,\rho,\nu_c)
\tag{3.3}
\]

counts concrete six-port cores with used-goal set `U`, literal off-port XOR
`rho`, and `nu_c` profile-`222` core terms.  A bucket retains:

- the port-to-goal assignment;
- all six profiles and `nu_c`;
- the literal 729-bit residual mask and its weight;
- exact concrete multiplicity;
- a deterministic first concrete tuple and a replay cursor; and
- interaction components and width as diagnostics only.

Neither `rho` nor `(U,rho)` may erase concrete preimages needed by a later
coefficient fiber.

### 3.2 Unordered two-buffer factor

For the two goal-labelled zero-port terms `B_1,B_2`, define

\[
q_B=B_1\triangle B_2.
\tag{3.4}
\]

Then

\[
Z_R(V,q_B,\nu_b,\pi)
\tag{3.5}
\]

counts unordered distinct-goal buffer pairs.  Here `nu_b` is the number of
`222` buffers and `pi` is the four-profile multiset.  A bucket retains both
goal-labelled terms, their masks, profiles, sizes, exact-mask preimages,
mutual overlap, pair XOR, multiplicity, and a replay cursor.

Unordered means that swapping the two goal-labelled terms is not counted a
second time.  It does not mean the masks are disjoint or distinct.

### 3.3 Five-flexible factor

\[
F_R(W,s)
\tag{3.6}
\]

counts exact selections of one flexible column in each goal domain of `W`
whose junk XOR is `s`.  The solver retains exact multiplicity, a compact
predecessor DAG or equivalent replay cursor, and a first witness.  It includes
cancelling singleton choices; it is not replaced by an injective matching
count.

Because flexible masks are zero or singleton at this stage, the full factor
realizes syndromes of weights 0 through 5 and satisfies

\[
\sum_s F_R(W,s)=25^5.
\tag{3.7}
\]

Only the syndromes demanded by this two-buffer join are even: `rho` is even
and the XOR of two odd buffer masks is even.  Hence demanded syndromes have
weights 0, 2, or 4.  Matching/Hall feasibility may be used as an existence
precheck, but the exact full DP owns multiplicity and the augmentation check.

### 3.4 Identity coefficient

Writing `e_m` for the XOR basis element indexed by mask `m`, define

\[
X_R=\sum_{\substack{U\sqcup V\sqcup W=G_R\\|U|=6,\ |V|=2}}
\left(\sum_\rho C_R(U,\rho)e_\rho\right)
\left(\sum_{q_B}Z_R(V,q_B)e_{q_B}\right)
\left(\sum_sF_R(W,s)e_s\right).
\tag{3.8}
\]

Its identity coefficient is the exact decorated completion count:

\[
S_R=[e_0]X_R=
\sum_{\substack{U\sqcup V\sqcup W=G_R\\|U|=6,\ |V|=2}}
\ \sum_{\rho,q_B}
C_R(U,\rho)\,Z_R(V,q_B)\,F_R(W,\rho\triangle q_B).
\tag{3.9}
\]

Equivalently, every accepted tuple satisfies

\[
\rho\triangle B_1\triangle B_2\triangle s=0.
\tag{3.10}
\]

Equation (3.9) counts each **role-decorated rooted completion** once.  A
canonical 23-column word may admit several root or role explanations.  Plan
11 therefore reports separately:

1. decorated completion multiplicity;
2. root-local canonical word count; and
3. globally deduplicated canonical word count before orbit or coefficient
   claims.

### 3.5 Normalized augmentation versus identity coefficient

Let `epsilon` send every XOR basis element to one.  Equation (3.7) gives
`epsilon(F_R(W,*))=25^5`.  Therefore

\[
\frac{\epsilon(X_R)}{25^5}
=\sum_{\substack{U\sqcup V\sqcup W=G_R\\|U|=6,\ |V|=2}}
\epsilon(C_R(U,*))\epsilon(Z_R(V,*)),
\tag{3.11}
\]

and the all-root sum of (3.11) is Plan 10's projected two-buffer population.
Thus Plan 10 computed the normalized augmentation of the same decorated
group-algebra product whose identity coefficient Plan 11 now computes.

This supplies an exact compiler regression while preserving the distinction:

```text
augmentation              projected workload identity
Hamming filtration        necessary capacity layers
identity coefficient      exact GF(2) support multiplicity.
```

Projected population is never an existence prior or an execution schedule.

---

## 4. Capacity theorem and inherited attrition

If the two buffer sizes are `a,b`, five flexible terms can repair only a
post-pair residual of weight at most four.  Hence

\[
|\rho|\le a+b+4.
\tag{4.1}
\]

The exact necessary bands are:

| buffer profiles by size | precursor ceiling | still-open precursor weights |
|---|---:|---|
| `3+3` | 10 | none |
| `3+7` | 14 | 12, 14 |
| `7+7` | 18 | 12, 14, 16, 18 |

Plan 10 proved that residual weights 8 and 10 do not occur.  The complete
`3+3` lane is therefore already capacity-empty and receives compiler
regressions but no full-mask pair-join work.

Plan 10's exact projected profile marginals split as:

```text
3+3 augmentation       1,646,525,331,306,255,552  already capacity-empty
3+7 augmentation       6,393,627,783,084,945,024  open at weights 12/14
7+7 augmentation       6,206,604,356,513,631,168  open through weight 18
total                  14,246,757,470,904,831,744.
```

These are workload and compiler identities only.

### 4.1 Sharper inherited profile strata

Plan 10 also proves:

- every six-core of residual weight at most 12 has `nu_c=0` and weight
  exactly 12;
- their total is exactly 1,576,056, given by (1.1); and
- every new weight-14, 16, or 18 precursor necessarily has `nu_c>=1`.

Plan 11 records the two-dimensional grading

\[
(\nu_c,\nu_b),
\qquad \nu_{\rm total}=\nu_c+\nu_b,
\tag{4.2}
\]

because capacity depends on the buffer profile while Plan 10's total
`nu222` projection intentionally merged the roles.

The implementation must not search only the 1,576,056 Plan-10 near cores and
must not restrict the open family to `222+222`.  Mixed `3+7` pairs can repair
weight-12 and weight-14 cores.

---

## 5. Reuse, new surface, and environment

Plan 11 extends the Plan-10 stack rather than rebuilding it.

| existing component | Plan-11 role |
|---|---|
| `u3_margin_core.py` | canonical widened domains, profiles, masks, and preimages |
| `u3_j1m6.py` | six-port ordering, suffix counts, permanent-bit pruning, shards, flexible DP |
| `u3_j1m7_buffers.py` | lossless zero/one-port literal catalogs and independent compiler route |
| `u3_j1m7.py` | one-buffer join controls, support witnesses, 729-bit replay, atomic core commits |
| `u3_h8_projection.py` | exact two-buffer augmentation, profile marginals, capacity bounds |
| `u3_core_coefficients.py` | normalized nonlinear tori and three-valued coefficient routes |
| `u3_plan10_campaign.py` | representative campaign, complete-root transport, exact/frontier semantics |
| `u3_plan10_atlas.py` | first-empty-gate vocabulary and witness-bound coefficient status |

The expected new surface is compact and may be consolidated when a smaller
implementation is clearer:

- `plan11_records.py`: manifest, work/result/frontier, witness, coefficient,
  and one steering record;
- `u3_j1m8_two_buffer.py`: sparse core/buffer/flexible factors, query join,
  exact witnesses, and literal replay;
- `u3_plan11_campaign.py`: pilots, frozen shards, representative coverage,
  combination, and honest frontiers;
- `u3_plan11_transport.py`: decorated-state transport and literal controls;
- `u3_plan11_atlas.py`: strict attrition levels and diagnostics;
- `u3_plan11.py`: coordinator and reports;
- `plan11_apoly_check.py`: optional read-only NetworkX/SymPy checks;
- `u3_plan11.md`: measured outcome; and
- focused `test_plan11_*.py` modules.

Core execution remains standard-library Python.  Records store the literal
addresses, counts, cursors, and frontiers needed to reproduce results; they
do not introduce an authority bureaucracy or replace witnesses with hashes.

### 5.1 Read-only `apoly` use

Reuse Environment A from
`/home/ogi/github/poly_complex/SETUP.md` through

```text
/home/ogi/miniforge3/bin/conda run --no-capture-output -n apoly ...
```

without writing under `/home/ogi/github/poly_complex`, changing that
environment, or adding a core dependency.  The optional independent path
uses:

- NetworkX for selected five-domain Hall/matching controls and independent
  pair compatibility graphs;
- SymPy exact arithmetic for `8 nonlinear + 5 flexible` affine ranks,
  charged separators, and selected coefficient systems; and
- an independent reconstruction of every claimed rational positive against
  all 729 Brent equations.

No Sage, Julia/Oscar/Catlab, or Lean stage is required for this bounded plan.

---

## 6. Phase 0 — Freeze Plan 10 and the family contract

Before new solver work:

1. replay the focused Plan-9 and Plan-10 tests;
2. bind both manifests and exact campaign results;
3. replay the all-root buffer-catalog and root-transport controls;
4. bind the threshold-12 census, the port-spectrum bridge, and root 5,866;
5. replay the separated `h=8` augmentation and ten profile marginals;
6. replay flexible cancelling-pair, duplicate-mask, frontier/resume, mutation,
   and 729-equation positive controls; and
7. freeze a Plan-11 manifest naming `J.1m8-2B`, weight 23, threshold 18,
   root/core orders, distinct-goal pair rule, convolution semantics, and caps.

The manifest explicitly binds the excluded repeated-port sibling as
`not_started`, rather than silently treating two-buffer as all `h=8`.

---

## 7. Phase 1 — Exact threshold-18 six-core census

Generalize the six-port traversal without changing its canonical ordinal
order.  Retain only exact residual weights

\[
8,10,12,14,16,18,
\tag{7.1}
\]

and aggregate by

```text
(root, U, rho, residual_weight, nu_c, port profiles).
```

The implementation may use sparse dynamic programming, meet-in-the-middle,
prefix pruning, or a hybrid, but each bucket must retain exact multiplicity
and a concrete replay cursor.  It must not materialize every concrete core
when aggregated continuation is sufficient.

### 7.1 Required exact regressions

- All concrete cores remain accounted for:
  `2,569,538,429,152` globally.
- Weight 8 and weight 10 counts remain zero.
- Weight 12 remains exactly 1,576,056, entirely at `nu_c=0`.
- Equation (1.1) agrees root by root.
- No `nu_c>0` bucket appears at weights at most 12.
- Root 300 has no core through weight 18.
- Root 0 is the first complete positive census control:
  `{12:48, 16:3152, 18:1584}`, for 4,784 retained cores.
- Threshold 12 reproduces Plan 10, and threshold 7 reproduces Plan 9.
- Literal enumeration, ordinal unranking, and the aggregated route agree on
  small complete roots or bounded prefixes.

An all-root threshold-18 census is valuable even if later pair joins hit a
frontier, because it completes the digest-bound capacity sidecar that Plan 10
left deliberately unresolved.

---

## 8. Phase 2 — Lossless buffer-pair and flexible compilers

### 8.1 Buffer-pair compiler

Build a queryable view over the frozen single-buffer catalogs.  It groups
each root/goal domain by full junk mask, profile, size, and concrete columns.
For a goal pair `V={g_1,g_2}`, it supports exact queries for

```text
B1 XOR B2 = demanded_q
```

without globally materializing every pair.

The compiler must:

- enforce distinct goals and canonical unordered ordering;
- allow equal masks, overlap, and complete cancellation;
- retain exact pair multiplicity and concrete preimages;
- reproduce direct pair enumeration on bounded controls;
- reject repeated goals, foreign roots, reordered identities, forged XORs,
  and lost preimages; and
- conserve its own root/goal/profile pair catalog and emit a new pair-only
  digest.

The joint `C x Z` augmentation, not the pair catalog alone, must reproduce
Plan 10's exact two-buffer total and ten zero-buffer profile marginals.  The
old frozen special-profile digest also binds the excluded repeated-port
`6 x 20` rows; it is replayed only as an inherited Plan-10 regression in
Phase 0 and is never claimed as a pair-compiler digest.

The `3+3` population is replayed as a compiler identity and then removed by
the inherited capacity theorem, not by an empirical absence in pair data.

### 8.2 Five-flexible compiler

For every five-goal subset `W`, compile the sparse exact map

```text
s -> (solution_count, first_witness, replay_cursor).
```

The primary DP and an independent recursive or meet-in-the-middle route must
agree on bounded and synthetic cases.  Tests include:

- positive syndromes of weights 0 through 5 and the exact `25^5` total;
- the separate proof that only weights 0, 2, and 4 are demanded by this join;
- cancelling equal-cell choices;
- duplicate concrete masks;
- Hall-feasible and Hall-infeasible examples;
- a matching-positive case with multiplicity greater than one; and
- literal witness replay against the five pinned goal domains.

---

## 9. Phase 3 — Demand-driven sparse convolution

The projected population is too large to enumerate.  For each core bucket and
goal partition, form demands only where the exact equation can close.

Two equivalent query orientations are allowed:

```text
for s in support(F_R(W,*)):
    demand q_B = rho XOR s and query Z_R(V,q_B);

or

for q_B in a bounded/query-generated pair view:
    demand s = rho XOR q_B and query F_R(W,s).
```

Choose the smaller sparse side per partition.  Root/goal/mask postings,
symmetric-difference indices, and subset filters may accelerate queries, but
the final decision always uses literal XOR masks.

### 9.1 Strict attrition ledger

Keep these populations separate:

```text
six_core_band
-> pair_size_compatible
-> pair_xor_low_band          |rho XOR q_B| in {0,2,4}
-> pinned_flexible_reachable
-> decorated_GF2_completion
-> canonical_support_word
-> rational_status.
```

Record separately:

- projected augmentation population;
- logical compatible core/goal/pair population;
- demand queries issued;
- indexed candidate checks;
- pair-XOR low-band survivors;
- flexible feasibility survivors and exact failures;
- decorated completion multiplicity;
- canonical root-local and global word counts;
- 729-bit witness replays; and
- actual transitions, peak states, and elapsed-resource frontiers.

Counts transported across root orbits are mathematical counts only; executed
work remains attached to the leaders actually processed.

### 9.2 Witnesses and deduplication

Every emitted witness contains:

- root, anchor, and three seeds;
- six port columns and their port/goal roles;
- two canonical goal-labelled buffer columns and both literal masks;
- five flexible columns;
- `rho`, `q_B`, and `s` with equation (3.10);
- all mask/preimage multiplicities; and
- a successful 729-bit target replay.

Deduplicate by the sorted 23-column word only after replay.  Preserve all
root/role provenance as annotations on that canonical word.

Compression may group concrete tuples with the same binary masks, but their
rational fibers are not assumed equivalent.

---

## 10. Phase 4 — Pilots, frozen campaign, and transport

Before freezing the campaign:

1. run complete direct-versus-indexed controls on synthetic fixtures and
   selected small roots/prefixes;
2. measure threshold-18 bucket counts, pair queries, flexible states, and
   memory without changing the declared family;
3. verify atomic stop/resume at a complete core bucket or another explicitly
   declared convolution unit;
4. choose deterministic half-open shards from measured work rather than raw
   root count; and
5. freeze generous but finite caps.

The preferred campaign solves 653 fixed-anchor orbit leaders and transports
them to all 7,633 roots only after checking the complete decorated action on

```text
(U,V,W, port columns, buffer columns, rho, q_B, s,
 profiles, multiplicities, and witnesses).
```

Orbit-size multiplication alone is not enough.  At least one literal
leader-to-root decorated arrow per orbit is replayed deeply, nonidentity
where available.

Every shard returns either:

- a terminal exact result;
- a successful rational witness plus an honest remaining frontier; or
- the first wholly unvisited convolution unit and a replayable prefix.

No unfinished unit contributes to an exclusion.  A complete GF(2) count with
unfinished rational fibers reports those fibers as `unknown` rather than
calling the family empty.

---

## 11. Phase 5 — `8 nonlinear + 5 flexible` coefficient routing

Generalize `CoreCoefficientProblem` to the completion partition

\[
(8,5).
\tag{11.1}
\]

For each deduplicated real support word, rebuild its literal nonlinear and
flexible partition.  Run the ordered routes:

1. exact affine occurrence projection, including every localization;
2. all-one absorption;
3. complete normalized finite-sign slice when within the frozen bound; and
4. a bounded exact rational grid or constructive probe.

The three outcomes remain:

- `positive`: explicit nonzero rational rank-one factors and all 729 Brent
  equations independently replayed;
- `negative`: an exact algebraic obstruction whose stated localization and
  concrete preimage scope are fully covered; or
- `unknown`: every finite miss, cap, timeout, incomplete chart cover, or
  unresolved rational fiber.

A negative probe on one concrete preimage does not classify every tuple in a
mask-compressed bucket.  A family-wide rational negative requires coverage
of every concrete preimage/chart in the declared claim.  Plan 11 need not
materialize enormous positive support families: exact GF(2) counts, lazy
canonical witnesses, and bounded coefficient triage are sufficient to locate
the next gate, while every unprocessed rational fiber remains `unknown`.

Zero GF(2) support words imply zero real coefficient attempts.

---

## 12. Phase 6 — Attrition atlas

Build an atlas whose levels are logical implications, not informal motifs:

```text
six_core_capacity
pair_goal_compatible
pair_xor_aligned
flexible_reachable
GF2_support
rational_positive.
```

For retained strata record:

- root orbit and stabilizer;
- `(nu_c,nu_b)` and buffer profile multiset;
- `|rho|`, `|q_B|`, `|rho XOR q_B|`, overlaps, and cancellation gain;
- goal partition `(U,V,W)`;
- interaction components and widths before and after the pair;
- exact multiplicity and canonical-word provenance;
- flexible state count and first witness; and
- coefficient outcome bound to the exact word and concrete preimage.

The singleton block-26 and known corpus remain nonblocking teachers only.
Plan 11 does not ingest them into the active family or infer a molecule from
a recurring pair-XOR signature.

---

## 13. Terminal decision table

Emit exactly one decision using the earliest applicable row.

| observed outcome | exact diagnosis | next scope |
|---|---|---|
| independently replayed rational 23-term hit | the two-buffer mechanism closes completely | stop early; classify orbit, equivalence, and rigidity, then test exact relative-molecule extraction |
| GF(2) support words, with any rational fiber unknown or incompletely covered | coefficient geometry is the first unresolved layer | smallest recurring `8+5` rational fibers and concrete-preimage coverage |
| GF(2) support words, every concrete-preimage rational fiber completely covered and algebraically negative | exact rational miss for `J.1m8-2B` only | solve the separate repeated-port `h=8` sibling next |
| pair-XOR alignment and flexible reachability, but no GF(2) word after exact counting | a bookkeeping or multiplicity boundary remains only if ledgers disagree; otherwise impossible by construction | repair inconsistency, never widen from it |
| aligned pairs exist but five-flexible reachability is empty | pinned absorption/interface geometry is decisive in this family | study transfer of that obstruction; keep repeated-port `h=8` live |
| no literal two-buffer pair aligns on complete coverage | two zero-port terms are insufficient | solve the separate repeated-port `h=8` sibling next |
| complete threshold-18 census but campaign blocked later | capacity is known; pair backend remains unresolved | resume/replace the sparse join without widening |
| any incomplete no-hit campaign | no scientific miss | finish Plan 11 with better sharding/indexing |

The repeated-port sibling remains the default comparator after a complete
two-buffer miss unless a separately proved obstruction transfers to it.  A
two-buffer failure does not by itself authorize junctions or leakage.

---

## 14. Commands, tests, and review

The intended coordinator surface is:

```text
python u3_plan11.py check
python u3_plan11.py manifest
python u3_plan11.py core-census --start 0 --stop 1
python u3_plan11.py pair-compiler --root 0
python u3_plan11.py flexible-compiler
python u3_plan11.py pilot --start 0 --stop 1
python u3_plan11.py campaign-summary
python u3_plan11.py coefficients
python u3_plan11.py atlas --start 0 --stop 1
python u3_plan11.py report
python u3_plan11.py status
```

The optional independent path is:

```text
/home/ogi/miniforge3/bin/conda run --no-capture-output -n apoly \
  python plan11_apoly_check.py
```

Focused tests cover:

- Plan-9/10 manifest and campaign regressions;
- exact grading into two-buffer versus repeated-port `h=8`;
- threshold-18 traversal and the complete `(weight,nu_c)` regressions;
- equation (1.1) root by root;
- pair ordering, distinct goals, equal masks, overlap, cancellation, XOR,
  multiplicity, and mutation rejection;
- projected augmentation/profile conservation;
- five-flexible DP, cancelling choices, predecessor replay, and independent
  recursion;
- direct versus sparse convolution on bounded real and synthetic controls;
- atomic cap, frontier, resume, strict decode, and adjacent combination;
- decorated transport rather than orbit-size-only transport;
- root/role multiplicity versus canonical-word deduplication;
- 729-bit GF(2) witness replay;
- `8+5` coefficient partitions, localization, three-valued outcomes, foreign
  probe rejection, and 729-equation rational positives;
- atlas level separation and one-decision steering; and
- read-only NetworkX/SymPy agreement on selected literal problems.

Three independent reviews are required.

1. A compiler/coverage reviewer attacks the threshold-18 census, pair and
   flexible compilers, multiplicities, transport, and frontiers.
2. A solver/combinatorics reviewer attacks the group-algebra identity,
   capacity pruning, sparse join, support counts, and deduplication.
3. An algebra/scope reviewer attacks coefficient binding, rational claims,
   atlas interpretation, family boundaries, and terminal steering.

Reviewers return substantive `ACCEPT` or concrete blockers.  Review prose is
not a substitute for literal replay, and no ceremonial authority ledger is
introduced.

---

## 15. Straightforward implementation order

1. Freeze Plan-10 inputs and create strict Plan-11 records and manifest.
2. Implement the exact threshold-18 aggregated six-core census and controls.
3. Implement lossless buffer-pair lookup and replay the augmentation/profile
   identities.
4. Implement the five-flexible sparse factor and independent controls.
5. Implement the direct bounded convolution, then the demand-driven sparse
   join and compare them.
6. Add literal support witnesses, canonical-word deduplication, and 729-bit
   replay.
7. Run outcome-blind pilots, select convolution units, and freeze caps/shards.
8. Run the representative campaign with honest transport and frontiers.
9. Generalize coefficient routing to `8+5` and process real canonical hits.
10. Build the attrition atlas and one terminal decision.
11. Run the read-only `apoly` checks, compatibility suites, and three reviews.
12. Repair substantive findings, emit `u3_plan11.md`, and stop.

---

## 16. Successes and non-goals

Scientifically useful outcomes include:

- a verified rational 23-term presentation;
- a complete exact `J.1m8-2B` GF(2) exclusion;
- a complete threshold-18 residual census and profile stratification;
- an exact classification of pair-XOR versus flexible obstruction;
- a reusable decorated XOR-convolution engine; or
- a measured backend frontier that sharply identifies the remaining
  computational bottleneck without changing the family.

Plan 11 will not:

- solve the repeated-port `h=8` component;
- admit junction columns, leakage, transformed anchors, or corpus terms;
- claim to solve all P8-J.1 or all corner-anchored algorithms;
- search only the Plan-10 residual-12 stratum or only `222+222` pairs;
- execute the already capacity-empty `3+3` full-mask lane;
- infer support from augmentation, `nu222`, profile, width, or treewidth;
- assume separately quotiented core and buffer orbits compose;
- call a pair, signature, or recurring component a molecule without an exact
  relative arrow;
- infer general rational emptiness from GF(2), a finite grid, one preimage,
  or an unfinished chart cover;
- treat an operational frontier as a miss;
- advance to junctions merely because this family is empty; or
- infer a global rank-23 lower bound.

The Plan-11 mechanism is:

```text
fixed rigid anchor and residual root
-> exact six-port boundary factor C
-> exact unordered two-buffer factor Z
-> exact five-flexible factor F
-> identity coefficient of the decorated XOR product
-> canonical support words
-> rational fibers
-> one evidence-bound next decision.
```
