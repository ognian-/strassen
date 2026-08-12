# Plan 12 — Exact precursor-distance closure of the fixed-anchor two-buffer fiber

> **Status:** first implementation scope after Plan 11.
>
> **Active family:** the unchanged strict `J.1m8-2B` family: the supplied
> pure seven-term Strassen corner, one of the 7,633 fixed-anchor residual
> three-seed roots, six distinct-goal one-port nonlinear margin terms, two
> distinct-goal zero-port nonlinear margin terms, and five flexible margin
> terms, for 23 terms in total.
>
> **Purpose:** replace Plan 11's repeated one-sided pair scan by a complete
> theorem-backed census of the constrained precursor code
> `p = rho XOR b`.  Either close `J.1m8-2B` exactly at this earlier gate or
> pass only the genuinely viable precursor incidences into the already exact
> pair, flexible, support-replay, and coefficient layers.
>
> **Expected steering boundary:** complete all 653 fixed-anchor orbit leaders
> and transport their mathematical result to all 7,633 roots.  Stop once the
> result selects between a concrete `8+5` coefficient follow-up, the separate
> repeated-port `h=8` sibling, or a narrowly identified unfinished backend.
>
> **Hard stop:** do not activate repeated-port `h=8` inside this plan; do not
> admit junctions, leakage, transformed anchors, corpus terms, molecule
> generation, `h>8`, global rational search, or tensor-rank/border-rank lower
> bounds.

---

## 1. Inherited stopping point

Plans 8--11 progressively exposed the fixed-anchor margin fiber rather than
widening it when an early gate failed.

```text
Plan 8   J.0        thirteen flexible terms cannot repair six seed defects
Plan 9   J.1m6      six nonlinear port terms fail seven-flexible capacity
Plan 10  J.1m7      one zero-port buffer never reaches literal alignment
Plan 11  J.1m8-2B   exact two-buffer factorization; seven complete leaders
                     all fail before the second-buffer lookup
```

Plan 11 implemented the exact decorated convolution

\[
[e_0]\,C_R\,Z_R\,F_R
\tag{1.1}
\]

for six-port cores `C`, unordered distinct-goal zero-port buffer pairs `Z`,
and five-flexible syndromes `F`.  It independently recovered the projected
all-root augmentation

\[
14{,}246{,}757{,}470{,}904{,}831{,}744
\tag{1.2}
\]

and all inherited profile marginals, while preserving the fact that
augmentation is not support.

Seven outcome-blind representative roots were then solved completely:

| root | retained threshold-18 cores | minimum measured `|rho XOR b|` |
|---:|---:|---:|
| 0 | 4,784 | 13 |
| 2 | 1,240 | 13 |
| 17 | 15,101 | 13 |
| 231 | 496 | 17 |
| 300 | 0 | no threshold-18 core |
| 360 | 5,154 concrete cores in 5,145 buckets | 13 |
| 512 | 6,487 | 13 |

Across those roots, 188,699,429,808 logical buffer pairs and
83,467,351,478 size-compatible pairs produced zero second-buffer candidates.
The reason was already visible before a pair was formed: after choosing a
first buffer `b`, every precursor `p = rho XOR b` had weight at least 13.

That observation is not yet a family theorem.  Plan 12 makes it one, or finds
the first counterexample, by compiling the precursor relation directly over
the frozen 653 representatives.

The following Plan-11 assets remain authoritative and are reused rather than
reimplemented:

- the threshold-18 six-port traversal and literal bucket replay;
- the lossless zero-port buffer catalog;
- the exact unordered pair factor and five-flexible factor;
- 729-bit support replay and concrete-preimage `8+5` coefficient routing;
- the fixed-anchor orbit cover of 653 leaders and 7,633 literal roots;
- strict frontier/combine semantics and decorated transport; and
- the independent `C x Z` augmentation conservation check.

---

## 2. The two-sided precursor theorem

Fix a root `R`.  Let `C` be any six-port core whose six nonlinear terms use
the distinct goal set `U_C`, and write its complete off-port XOR as `rho_C`.
Let `b` be a zero-port nonlinear margin literal on a goal outside `U_C`.
Define

\[
p(C,b)=\rho_C\triangle b,
\qquad
d(C,b)=|p(C,b)|.
\tag{2.1}
\]

The constrained precursor code is

\[
\mathcal P_R=
\{p(C,b): C\text{ is a valid six-port core and }
                 b\text{ is an unused-goal zero-port buffer}\}.
\tag{2.2}
\]

This is a literal full-mask relation.  It is not the Plan-11 profile
projection, the 241-signature conservation quotient, a matching graph, or a
coefficient fiber.

### 2.1 Parity and the sharp radius

Every one-port core term has off-port mask size two or six.  Therefore every
six-core residual `rho` has even Hamming weight.  A zero-port nonlinear
buffer has odd mask size three or seven.

In a genuine two-buffer support completion,

\[
\rho\triangle b_1\triangle b_2\triangle f=0,
\tag{2.3}
\]

where `f` is the XOR selected by five flexible zero/singleton domains.  Since
`rho XOR b1 XOR b2` is even, `f` is even.  Five flexible terms can therefore
realize only

\[
|f|\in\{0,2,4\}
\tag{2.4}
\]

in this family; weight five is impossible even though it exists in the full
five-flexible factor.

Equation (2.3) now gives, for both `i=1,2`,

\[
d(C,b_i)
=|\rho\triangle b_i|
=|b_j\triangle f|
\le |b_j|+|f|
\le 7+4=11.
\tag{2.5}
\]

Thus every support pair lies in the unordered distinct-goal self-join of the
single exact radius-11 incidence set

\[
I_R(C)=\{b:\operatorname{goal}(b)\notin U_C, d(C,b)\le11\}.
\tag{2.6}
\]

This is the central Plan-12 reduction.  It is two-sided: merely finding one
good oriented buffer is not enough, and every valid pair must have both
members in the same candidate set.

### 2.2 Why threshold 18 is complete, not heuristic

Every buffer has weight at most seven.  If `|rho| >= 20`, then

\[
|\rho\triangle b|
\ge |\rho|-|b|
\ge13.
\tag{2.7}
\]

Consequently every possible radius-11 precursor arises from a core with
`|rho| <= 18`.  Plan 9 already excludes residual weights at most seven;
Plans 10--11 replay the absence of weights eight and ten and enumerate all
remaining even bands 12, 14, 16, and 18.  The threshold-18 traversal is
therefore a complete decision procedure for the global predicate
`d(C,b) <= 11`, not a resource cutoff.

The implementation still derives the overlap rule generically and tests the
empty 8/10 bands.  It must not silently hard-code only the bands observed in
Plan 11, because that would allow a dictionary regression to fall outside
the proof.

### 2.3 Exact overlap floors

For `w=|rho|`, `s=|b|`, and `k=|rho intersect b|`,

\[
d=w+s-2k.
\tag{2.8}
\]

Hence `d <= 11` is equivalent to

\[
k\ge k_{\min}(w,s)
=\left\lceil\frac{w+s-11}{2}\right\rceil.
\tag{2.9}
\]

The complete threshold table is:

| residual weight `w` | buffer size `s` | overlap floor | status |
|---:|---:|---:|---|
| 8 | 3 | 0 | formula-live, inherited core band empty |
| 8 | 7 | 2 | formula-live, inherited core band empty |
| 10 | 3 | 1 | formula-live, inherited core band empty |
| 10 | 7 | 3 | formula-live, inherited core band empty |
| 12 | 3 | 2 | active |
| 12 | 7 | 4 | active |
| 14 | 3 | 3 | active |
| 14 | 7 | 5 | active |
| 16 | 3 | 4 | impossible for a size-three mask |
| 16 | 7 | 6 | active |
| 18 | 3 | 5 | impossible for a size-three mask |
| 18 | 7 | 7 | active |

The six active `(w,s,k)` keys are derived results, not configuration input.
All buffer sizes remain visible in full distance histograms, including the
two impossible candidate lanes.

### 2.4 Exact negative payoff

If every complete representative has an empty radius-11 incidence set, the
verified fixed-anchor transport proves

\[
d(C,b)\ge13
\tag{2.10}
\]

for every compatible core/buffer pair over all 7,633 roots.  A literal
root-0 pair attaining distance 13 then proves that the global constrained
precursor code has exact minimum

\[
d_* = 13.
\tag{2.11}
\]

Together with (2.5), this is an exact GF(2)-support exclusion for strict
`J.1m8-2B`.

The report must distinguish global sharpness from root-local knowledge.  An
empty radius-11 search proves a root-local lower bound 13.  It reports an
exact root minimum only when it also replays an attaining distance-13
witness.  In particular, Plan 11's threshold-18 minimum 17 at root 231 is a
diagnostic, not a global exact root minimum: an unenumerated weight-20 core
could still attain 13.

This theorem says nothing about repeated-port `h=8`, other anchors,
junctions, leakage, or unrestricted rational rank-23 decompositions.

---

## 3. The correct quotient before search

Plan 11 aggregated exact cores by

```text
(root, U, rho, residual weight, nu_c, ordered port profiles).
```

The precursor predicate depends only on `(root,U,rho)`.  Plan 12 therefore
introduces a lossless **precursor shadow**

```text
(root, used-goal set U, literal rho, residual weight).
```

All Plan-11 buckets with the same shadow are merged for one index query.
Their concrete multiplicities are summed, but the shadow retains ordered
references to every source bucket:

- source bucket digest;
- ordered port profiles and `nu_c`;
- exact concrete multiplicity;
- first core ordinal and literal replay cursor; and
- source problem/root identity.

Profiles and `nu_c` therefore do not multiply the incidence-query state, but
no information required by a downstream profile marginal, support witness,
or coefficient fiber is discarded.  Empty incidence on a shadow is
authoritative for all of its refinements.  A positive shadow must be expanded
through every source bucket and, when needed, every concrete preimage.

Keep the following populations separate:

```text
precursor shadow count
Plan-11 decorated source-bucket count
concrete six-core multiplicity
distinct shadow/buffer incidence count
concrete core/buffer incidence multiplicity
distinct-goal candidate-pair count
pair-XOR/flexible/support populations.
```

An index probe, posting intersection, or transition count is execution work,
not any of these mathematical populations.

### 3.1 Exact truncated distance enumerator

For each root, compute

\[
E_R(t)=
\sum_{\substack{C,b\text{ compatible}\\d(C,b)\le11}}
\operatorname{mult}(C)t^{d(C,b)}.
\tag{3.1}
\]

Only the odd degrees 1, 3, 5, 7, 9, and 11 can occur.  `E_R=0` is logically
sufficient to close the root at the first gate.  The exact coefficients are
retained because they measure downstream workload and make independent
compiler controls possible.

Every positive incidence record contains:

- root and precursor-shadow identity;
- a source-refinement cursor;
- literal buffer goal, column, mask, size, profile, and exact-mask preimages;
- exact overlap with `rho`;
- literal precursor mask and distance;
- the summed shadow multiplicity; and
- a replayable first core/buffer witness.

The campaign also records the full threshold-18 distance/overlap histogram
and a literal minimum witness when present.  That diagnostic is separate
from the radius-11 enumerator and from any inferred all-core minimum.

---

## 4. Root-local bit-parallel incidence compiler

For each root, assign stable dense buffer IDs in canonical `(goal,column)`
order, separately tracking sizes three and seven.  Build immutable Python
integer bitsets:

```text
size_bits[s]       all root-local zero-port buffers of size s
goal_bits[s,g]     size-s buffers pinned to goal g
cell_bits[s,x]     size-s buffers whose literal mask contains cell x.
```

For the distinct cells `x` of one residual mask, compute nested threshold
bitsets `A_j` by the standard descending recurrence

```text
A_0 = size_bits[s]
A_j = 0 for j > 0
for x in cells(rho):
    for j descending:
        A_j = A_j OR (A_(j-1) AND cell_bits[s,x]).
```

After all cells, `A_j` is exactly the set of size-`s` buffers intersecting
`rho` in at least `j` cells.  Intersect `A_kmin` with the union of goal
bitsets outside `U`, then literally replay `d <= 11` for every emitted row.
Exact-overlap layers are obtained from nested differences and provide the
distance histogram without duplicate subset hits.

This generalizes the Plan-10 subset-index idea while avoiding production
enumeration of up to `C(18,7)` residual subsets.  Internal dense IDs and
bitsets are cache-local implementation details.  They are never serialized,
transported, or treated as witness identities.

### 4.1 Independent exact routes

The production bitset route must agree on exact literal buffer columns with:

1. a direct scan using `(rho XOR b).bit_count()`; and
2. a Plan-10-style subset-posting route that enumerates the required
   `k`-subsets of `rho`, deduplicates columns, filters root/goal membership,
   and rechecks the full mask.

The subset oracle extends the inherited tables with the missing `(3,2)` and
`(7,4)` floors.  It is a bounded/reference route, not the production
campaign backend.

Required controls include:

- every generic overlap floor, including synthetic 8/10 bands;
- an accepted distance-11 boundary and rejected distance-13 boundary;
- above-floor candidates appearing through many subsets but emitted once;
- used-goal rejection and zero-port/one-port separation;
- exact minimum and distance histogram agreement;
- mutation of a floor, residual band, goal, mask, catalog digest, or dense
  ordering; and
- direct/indexed equality on all seven Plan-11 roots and randomized
  deterministic 729-bit fixtures.

### 4.2 Measured implementation rationale

A preliminary root-0 design measurement found:

```text
threshold-18 census                 about 16.6 seconds
direct unique precursor scan         about 8.5 seconds
bit-parallel precursor scan          about 0.16 seconds
incremental bitset payload            about 0.6 MB.
```

The current six-port full-mask DP is nearly injective and already reaches
about 6.7 million states after five ports on root 0.  Plan 12 therefore keeps
the proven permanent-bit DFS and streams one root at a time.  It does not
replace the census with a state-exploding DP merely because the new join is
fast.

---

## 5. Conditional downstream completion

The all-empty case stops before constructing pair or flexible factors.  If a
precursor incidence exists, Plan 12 continues within the same declared
family rather than declaring the gate solved.

For each precursor shadow:

1. form the candidate set `I_R(C)`;
2. self-join candidates on distinct unused goals;
3. count an unordered pair once, using local canonical ordering only for
   enumeration;
4. allow equal masks, overlap, and complete cancellation;
5. require both members to lie in the candidate set; and
6. query the existing exact five-flexible factor at
   `f = rho XOR b1 XOR b2`.

The second-buffer search may use an exact Hamming-shell query.  For fixed
`p=rho XOR b1`, buffer size `s`, and flexible distance `q in {0,2,4}`, the
required overlap is

\[
|p\cap b_2|=(|p|+s-q)/2.
\tag{5.1}
\]

Only literal buffers on a different goal and inside the same candidate set
survive.  The existing `BufferPairFactor` and direct Cartesian join remain
independent oracles.

The five-flexible factor remains the complete `25^5` object.  Hall or
matching feasibility may reject a demand, but it never replaces exact XOR
multiplicity, cancelling singleton choices, or predecessor replay.

Every survivor is refined through all source Plan-11 profile buckets and
concrete cursors.  A retained support address reconstructs:

```text
7 fixed anchor columns
3 fixed residual seeds
6 concrete one-port nonlinear columns
2 concrete zero-port buffer columns
5 concrete flexible columns
```

The 23 columns must be distinct and their literal compiled XOR must equal the
729-bit target exactly.  Root/role annotations are retained after canonical
word deduplication.

### 5.1 Coefficient boundary

Plan 12 reuses Plan 11's concrete-preimage coefficient adapter and performs
only deterministic bounded triage on real GF(2) words.  The nonlinear/
flexible role partition is `8+5`; the normalized ratio dimension remains

\[
16+\nu_{222},
\tag{5.2}
\]

not a blanket 24 variables.

A replayed rational positive is an immediate discovery.  A finite miss,
timeout, one compressed preimage, or representative-only negative remains
`unknown`.  If GF(2) support exists but bounded triage does not resolve all
concrete fibers, Plan 12 stops and recommends a focused `8+5` coefficient
scope.  It does not become an unbounded rational campaign.

---

## 6. Phase 0 — Freeze the inherited contract

Before adding new search code:

1. replay the focused Plan-9, Plan-10, and Plan-11 suites;
2. bind their manifests, frozen family name, root/core order, and field;
3. replay the 653-leader/7,633-root fixed-anchor transport cover;
4. replay Plan 9's absence through weight seven and Plan 10's empty 8/10
   bands;
5. replay Plan 11's threshold-18 roots 0 and 300, all seven measured rows,
   and their threshold-band minima;
6. replay the independent all-root `C x Z` augmentation and profile
   marginals;
7. replay exact pair/flexible/support/coefficient positive and mutation
   controls; and
8. freeze a Plan-12 manifest naming radius 11, the generic overlap formula,
   shadow key, root-local bitset semantics, streamed campaign order, and
   excluded scopes.

Hashes authenticate stable records, but live equations, masks, witnesses,
and independent routes decide correctness.  No new authority or witness
bureaucracy is introduced.

---

## 7. Phase 1 — Shadows, incidence index, and literal controls

Implement:

- `PrecursorSourceRef` and lossless `PrecursorShadow` construction;
- `RootBufferIncidenceIndex` with stable literal rows and bit postings;
- generic overlap-floor and exact Hamming-shell queries;
- direct and subset-posting reference routes;
- `PrecursorIncidence` with live replay;
- the truncated enumerator and full diagnostic distance histogram; and
- exact mathematical versus execution ledgers.

The seven Plan-11 roots are mandatory complete controls.  Reproduce:

```text
root 0,2,17,360,512   threshold-18 minimum 13
root 231              threshold-18 minimum 17
root 300              no threshold-18 shadow
all seven             radius-11 enumerator zero.
```

Root 0 must additionally emit and replay a literal distance-13 attaining
witness.  This witness is the sharpness half of the possible global theorem;
its digest alone is not a substitute.

The first implementation should expose one bounded direct/index comparison
per real root and exhaustive direct checks on synthetic fixtures.  Large
production rows use the bitset route after those checks agree.

---

## 8. Phase 2 — Streamed representative campaign

The scheduling base is the frozen ordered tuple of 653 fixed-anchor orbit
leaders.  Stream one root at a time:

```text
compile canonical root problem
-> run uncached threshold-18 aggregate DFS
-> merge exact precursor shadows
-> build root-local buffer bitsets
-> evaluate radius-11 incidences and diagnostics
-> run conditional downstream work if needed
-> emit one complete root row
-> release root-local census/index state.
```

Do not build a tuple of 653 full censuses and do not fill a long-lived
128-root census cache.  The index is cheap; the inherited core traversal is
the campaign cost.

### 8.1 Rows, shards, and frontiers

One complete representative root is the durable campaign commit unit.  Use
small adjacent half-open ranges in leader-index order so workers can run
independently and results combine deterministically.  Inside a root, a
complete precursor shadow is the smallest downstream atomic unit.  If the
root is interrupted, it returns the first unvisited core/shadow frontier and
is not credited toward a family exclusion.

Each complete root row records at least:

- root/problem/catalog identities;
- total/visited/pruned/retained concrete core counts;
- threshold weight and `nu_c` histograms inherited from the census;
- shadow, source-bucket, and concrete multiplicity totals;
- exact radius-11 coefficients and incidence counts;
- diagnostic distance/overlap histograms and threshold-18 minimum witness;
- candidate pair, flexible, GF(2), word, replay, and coefficient counts;
- exactly one root-local outcome; and
- actual transitions/timing separately from mathematical counts.

Rows must decode against canonical leader membership and live source
digests.  Combination rejects gaps, overlaps, reordering, changed caps,
forged empty rows, or mixed configurations.

Caps protect resources and yield an honest frontier.  They never create a
mathematical zero.  Benchmark an outcome-blind initial leader shard, then
freeze practical adjacent shard sizes and generous caps.  Parallel workers
may reduce elapsed time, but no runtime promise is part of the theorem.

### 8.2 Complete coverage and transport

Only a complete 653-row run can be transported to all 7,633 roots.  Reuse the
existing literal anchor-stabilizer arrows and verify the action on

```text
U, rho, source bucket, buffer goal/column/mask/profile,
precursor p, overlap, distance, multiplicity, and any witness.
```

If actual radius-11 incidences are empty, use lowered-radius synthetic or
distance-13 real controls to exercise nonidentity decorated arrows rather
than declaring transport verified vacuously.

Transport complete mathematical counts and witnesses only.  Never transport
partial intervals, core ordinals, dense bitset IDs, numeric local goal order,
transition counts, timing, or memory use.  Do not quotient cores and buffers
separately and multiply orbit counts.

---

## 9. Phase 3 — Conditional pair, flexible, and support closure

If the precursor campaign is empty, this phase records that it was skipped by
the proven first-gate theorem.  If candidates occur, complete every candidate
self-join before making a family statement.

Required downstream controls are:

- unordered distinct-goal semantics without a factor of two;
- same-goal rejection and equal-mask acceptance;
- exact-shell/index agreement with direct pair enumeration;
- both-sided candidate membership;
- flexible weights 0/2/4 only at this interface;
- the full `25^5` flexible augmentation and cancellation multiplicities;
- lossless expansion from shadows to every profile/source bucket;
- concrete core, pair, and flexible cursor replay;
- root-local and cross-root canonical word deduplication; and
- literal 729-bit target replay.

A positive route stops later work only after its full witness is replayed.
An empty downstream route is exact only when every precursor incidence and
candidate pair in every complete representative row has been processed.

---

## 10. Phase 4 — Distance atlas and one steering decision

Refine the Plan-11 atlas to the implication chain

```text
six_core_capacity
precursor_incidence
distinct_goal_candidate_pair
pair_xor_aligned
flexible_reachable
GF2_support
rational_positive.
```

Each level uses exact ledger counts rather than retained sample counts.  The
distance layer records radius, truncated enumerator, proved lower bound,
attaining-witness status, threshold-18 diagnostic minimum, overlap shells,
root orbit/stabilizer, and source-refinement multiplicities.

Emit exactly one terminal decision from the earliest applicable row:

| completed observation | exact conclusion | next scope |
|---|---|---|
| independently replayed rational 23-term hit | strict two-buffer mechanism closes over `Q` | classify orbit/equivalence/rigidity and extract only verified relative arrows |
| one or more GF(2) words, unresolved rational fibers | coefficient geometry is now first unknown | concrete-preimage `8+5` coefficient campaign |
| complete GF(2) miss after any exact downstream gate | `J.1m8-2B` alone is empty | implement the separate repeated-port `h=8` sibling |
| all precursor enumerators zero on 653 leaders | global precursor minimum is 13 and `J.1m8-2B` has no GF(2) support | implement repeated-port `h=8` |
| honest campaign frontier | no family conclusion | continue/optimize this exact backend |
| ledger or independent-route disagreement | implementation inconsistency | repair before steering |

The decision names its evidence boundary.  It never promotes a recurring
incidence pattern to a molecule or a fixed-anchor miss to a global rank
claim.

---

## 11. Reuse and expected implementation surface

Prefer a compact extension of the Plan-11 stack:

| existing component | Plan-12 use |
|---|---|
| `u3_plan11_core.py` | unchanged threshold-18 DFS and exact buckets |
| `u3_j1m7_buffers.py` | literal zero-port catalogs and direct rows |
| `u3_j1m7.py` | subset-index pattern and overlap controls |
| `u3_j1m8_factors.py` | exact pair and five-flexible factors |
| `u3_j1m8_two_buffer.py` | support witnesses and bounded direct join |
| `u3_plan11_coefficients.py` | concrete `8+5` rational triage |
| `u3_plan11_transport.py` | decorated fixed-anchor action |
| `u3_plan11_conservation.py` | independent projected augmentation regression |

Expected new files are:

- `plan12_records.py` — manifest, root rows, shards/frontiers, incidence
  addresses, and steering record;
- `u3_plan12_precursor.py` — shadows, bitset index, direct/subset oracles,
  enumerator, and replay;
- `u3_plan12_campaign.py` — streamed leader shards, conditional downstream
  work, combination, and frozen outcome;
- `u3_plan12_transport.py` — precursor-state transport and literal controls;
- `u3_plan12_atlas.py` — refined attrition atlas and steering;
- `u3_plan12.py` — coordinator and reports;
- `plan12_apoly_check.py` — optional independent read-only checks;
- focused `test_plan12_*.py` modules; and
- `u3_plan12.md` — measured outcome and next recommendation.

Names may be consolidated if a smaller surface stays clearer.  The core
solver remains standard-library Python.

---

## 12. Read-only use of `poly_complex`'s environment

Use Environment A exactly as documented in
`/home/ogi/github/poly_complex/SETUP.md`:

```text
/home/ogi/miniforge3/bin/conda run --no-capture-output -n apoly \
  python -B plan12_apoly_check.py
```

The neighboring repository may already contain unrelated work.  Snapshot its
status before and after and require it to be unchanged; do not require it to
be clean.  Do not write under `/home/ogi/github/poly_complex`, install or
upgrade packages, alter the environment, or add a core dependency.

The independent path should use only what is already present:

- NumPy packed `uint64` masks for a vectorized direct distance/overlap check
  on selected complete literal roots;
- NetworkX for bounded shadow--buffer incidence and candidate-pair graphs;
  and
- SymPy for exact overlap-generating polynomials and coefficient comparison.

Sage, Julia/Oscar/Catlab, and Lean are unnecessary for this bounded scope.
The independent checker rebuilds from literal columns and masks rather than
importing the production bitset answer as expected data.

---

## 13. Commands, tests, and acceptance review

The intended coordinator surface is:

```text
python u3_plan12.py check
python u3_plan12.py manifest
python u3_plan12.py index --root 0
python u3_plan12.py direct-control --root 0
python u3_plan12.py pilot --leader-start 0 --leader-stop 8
python u3_plan12.py campaign --leader-start 0 --leader-stop 653 --workers N
python u3_plan12.py campaign-summary
python u3_plan12.py distance
python u3_plan12.py downstream
python u3_plan12.py atlas
python u3_plan12.py report
python u3_plan12.py status
```

The exact CLI may use compact aliases, but it must keep read-only report
commands separate from producer commands.

Focused tests cover:

- Plan-9/10/11 compatibility and manifest replay;
- the parity proof, two-sided radius-11 necessity, and threshold-18
  completeness;
- generic overlap floors, including empty 8/10 and impossible size-three
  lanes;
- lossless shadow merging and source refinement;
- bitset nesting, exact shells, direct/subset/index equality, and mutations;
- used-goal filters, canonical IDs, duplicate subset hits, and literal replay;
- all seven Plan-11 root minima and root-0 distance-13 attainment;
- exact enumerator coefficients versus concrete multiplicity;
- streamed root execution, cap/frontier/resume, adjacent combine, and strict
  decoding;
- 653-leader membership and 7,633-root decorated transport;
- conditional candidate self-join, flexible multiplicity, and 729-bit replay;
- concrete-preimage coefficient routing and three-valued outcomes;
- atlas implication/count separation and one-decision steering; and
- read-only NumPy/NetworkX/SymPy agreement.

Three fresh independent reviews are required after the campaign result is
integrated.

1. **Incidence/combinatorics reviewer:** attack parity, the generic overlap
   formula, threshold completeness, shadow quotient, bitsets, deduplication,
   goal filtering, distance witnesses, and all independent routes.
2. **Campaign/transport reviewer:** attack leader coverage, streamed shards,
   frontiers, forged empty rows, orbit-size closure, decorated arrows, and the
   separation of mathematical counts from execution work.
3. **Solver/algebra/scope reviewer:** attack two-sided unordered pairs,
   source refinement, flexible multiplicity, 729-bit replay, coefficient
   preimage scope, atlas implications, and every terminal claim.

Reviewers return substantive `ACCEPT` or concrete blockers.  Repair real
blockers and rerun affected checks.  Review prose, digests, or schema ceremony
never replaces a literal mathematical replay.

---

## 14. Straightforward implementation order

1. Freeze Plan-9/10/11 inputs and create the Plan-12 manifest and records.
2. Prove and test the two-sided precursor theorem and generic overlap table.
3. Implement lossless precursor shadows and live source-bucket replay.
4. Implement the root-local bitset index plus direct and subset oracles.
5. Reproduce the seven Plan-11 roots and the literal root-0 distance-13
   witness.
6. Benchmark an outcome-blind leader prefix and freeze streamed shards/caps.
7. Run all 653 representatives, combine their complete rows, and verify
   decorated transport to 7,633 roots.
8. If incidences occur, run the exact candidate self-join, flexible factor,
   support replay, and bounded coefficient triage; otherwise stop those
   producers at the proved empty gate.
9. Build the distance atlas and emit exactly one evidence-bound decision.
10. Run the read-only `apoly` checks, compatibility suites, and three reviews.
11. Repair substantive findings, write `u3_plan12.md`, and stop at the
    selected next-scope boundary.

---

## 15. Successes and non-goals

Any of the following is a successful Plan-12 outcome:

- a replayed rational 23-term presentation in `J.1m8-2B`;
- one or more literal GF(2) support words with concrete `8+5` fibers ready
  for the next plan;
- the exact sharp global precursor-distance theorem `d_*=13` and consequent
  `J.1m8-2B` support exclusion;
- another exact downstream GF(2) exclusion after nonempty precursor
  incidence; or
- a fully localized campaign frontier showing the one remaining backend
  bottleneck without changing the family.

Plan 12 will not:

- infer support from the projected augmentation or profile marginals;
- treat the seven Plan-11 roots as complete family evidence;
- hard-code only observed residual bands without replaying inherited empty
  bands;
- erase profile/preimage refinements merely because the precursor predicate
  ignores them;
- call one good precursor a pair, one pair a flexible completion, or a GF(2)
  word a rational point;
- use flexible weight five in the two-buffer parity equation;
- count ordered buffer roles twice or forbid equal masks on distinct goals;
- replace exact flexible multiplicity by Hall feasibility;
- transport bitset positions, local numeric goal orientation, partial rows,
  core ordinals, or execution counters;
- claim a miss from a cap, timeout, missing leader, forged empty row, or
  unfinished downstream candidate set;
- infer rational-family emptiness from representative metadata, one concrete
  preimage, a finite probe, or GF(2) absence outside the declared family;
- activate repeated-port `h=8` before the terminal decision;
- admit junction, leakage, transformed-anchor, or corpus terms;
- promote precursor incidences to molecules, a Markov basis, or a relative
  groupoid; or
- infer a global rank-23 or border-rank lower bound.

The complete Plan-12 mechanism is:

```text
fixed rigid anchor and residual root
-> exact threshold-18 six-port shadows
-> radius-11 constrained precursor code
-> [if nonempty] two-sided distinct-goal candidate self-join
-> exact five-flexible identity coefficient
-> literal 729-bit support words
-> bounded concrete 8+5 coefficient triage
-> one complete-coverage steering decision.
```
