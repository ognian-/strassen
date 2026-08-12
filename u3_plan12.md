# Plan 12 implementation — sharp precursor closure of the fixed-anchor two-buffer fiber

## 1. Outcome

Plan 12 completes the exact fixed-anchor `J.1m8-2B` scope declared in
`plan-12.md`.  The active 23-term support shape remained

```text
7 fixed pure-corner terms
+ 3 fixed residual seeds
+ 6 distinct-goal one-port nonlinear terms
+ 2 distinct-goal seed-boundary-zero nonlinear terms
+ 5 flexible terms.
```

All 653 canonical fixed-anchor orbit leaders were traversed through residual
weight 18.  Their exact root-local precursor enumerators are zero in every
allowed odd distance band `1,3,5,7,9,11`.  The verified fixed-anchor action
transports that conclusion to all 7,633 literal roots.

The constrained precursor minimum is sharp:

\[
d_* = \min_{R,C,b}|\rho_C\mathbin\triangle b|=13.
\]

The representative minimum distribution is

| threshold-18 root minimum | representatives |
|---:|---:|
| 13 | 630 |
| 17 | 20 |
| no retained threshold-18 core | 3 |

Residuals above 18 cannot lower the answer: every zero-port buffer has weight
at most seven, so a residual of weight at least 20 has distance at least 13.
The root-0 literal witness attains 13.  Therefore this is an exact global
minimum in the declared fixed-anchor precursor code, not merely a campaign
lower bound.

Every valid two-buffer completion would make **both** of its buffers have
precursor distance at most 11.  Since no such incidence exists, the strict
`J.1m8-2B` family has no GF(2) support word.  Pair compilation, flexible
convolution, 729-bit word replay, and rational coefficient probes were
correctly skipped by this proved first gate.  This is not a claim about
repeated-port `h=8`, junctions, leakage, transformed anchors, or global tensor
rank.

The single terminal decision is

```text
plan13_repeated_port_h8
```

and that sibling remains `not_started` here.

## 2. Frozen identities

| object | SHA-256 |
|---|---|
| Plan-12 manifest | `3d9d4bc28687e30ba2c98bc719e006364891fb3e2ba27a9f177951f6172cbef6` |
| resource configuration | `5c10a6afcb6e582071aa227dbe7102932fd9848221c988bcdb204aa4aea53c80` |
| canonical 653-leader order | `568b2609eca9a88b3317a5c017c18fee269fe38384da6f832e30c09334163a78` |
| ordered complete campaign rows | `ace2e407ca96de1e93e7f8aeeaefd4028cc924643f1be759899ce5fd35f93ee4` |
| complete 7,633-root coverage | `7a4405f0de2219ac7e8abe935dab862b5001bf4e833a86d84f8030db35acc737` |
| canonical root transports | `8d5d900897a19a9569af66e24ef6efee97af04065fad859da4b8da4529b75ee0` |
| compact documented outcome | `a93665233672e32ea9f0c9d211b4b6371d2e0e6007ad218fd2cd14208baebab9` |

The manifest binds the Plan-11 manifest
`e5b254b9b3de4e9367a857844d98d997b45543bf8664424faca454ed5369e2bc`
and its independent projected `C x Z` augmentation

```text
14,246,757,470,904,831,744
deabe0fa9e65a25122b236b9f7e158ae6fdff4c5fc2bbde66a94cbe7ed6f12ec.
```

That augmentation remains a conservation control, not a support count.

## 3. The reduction that closed the family

For a six-port core `C`, let `rho_C` be its complete off-port XOR.  For an
unused-goal zero-port buffer `b`, define

\[
p(C,b)=\rho_C\triangle b,
\qquad d(C,b)=|p(C,b)|.
\]

In a support completion

\[
\rho\triangle b_1\triangle b_2\triangle f=0,
\]

the five-flexible XOR `f` is even and has weight `0`, `2`, or `4`.  Each
zero-port buffer has weight three or seven.  Consequently

\[
d(C,b_1)=|b_2\triangle f|\le 11,
\qquad
d(C,b_2)=|b_1\triangle f|\le 11.
\]

Thus a valid pair must lie in the unordered distinct-goal self-join of the
single radius-11 incidence set.  The reduction is genuinely two-sided: one
close oriented buffer would not be a completion.

For residual weight `w`, buffer size `s`, and overlap `k`,

\[
d=w+s-2k,
\qquad
k\ge\left\lceil\frac{w+s-11}{2}\right\rceil.
\]

The implementation derives this formula generically.  It includes the empty
inherited weight-8/10 bands and the impossible size-three weight-16/18 lanes;
it does not infer the table from observed survivors.

## 4. Lossless quotient and incidence engine

`u3_plan12_precursor.py` merges Plan-11 buckets only by the query coordinates

```text
(root, six used goals U, full 729-bit rho, residual weight).
```

Every ordered port-profile refinement, `nu_222`, concrete multiplicity,
first core ordinal, six literal columns, goal assignment, bucket digest, and
first-core digest remains attached to the resulting shadow.  Across the full
representative campaign this gives

```text
retained concrete threshold-18 cores       11,545,144
lossless source buckets                    11,535,552
geometric precursor shadows                11,535,552.
```

The difference between concrete cores and shadows is retained multiplicity;
it is not discarded by the quotient.

For each root, the production index assigns ephemeral IDs to literal buffers
in `(goal,column)` order and builds Python-integer bitsets by size, goal, and
cell.  A descending overlap recurrence computes exact at-least-`k` layers;
nested differences yield exact shells.  Dense IDs are never serialized or
transported.

Two independent reference routes agree with the production query:

1. a literal full-mask scan using `bit_count(rho XOR b)`;
2. a subset-posting route that deduplicates repeated subset hits and replays
   the full mask.

The all-empty campaign never constructs a buffer-pair or flexible factor.
That is a theorem-directed short circuit, not an unvisited frontier.

## 5. Exact campaign ledger

The completed 653-leader pass recorded:

| population or work ledger | exact count |
|---|---:|
| canonical six-core population | 223,387,817,112 |
| permanently pruned concrete cores | 223,376,271,968 |
| visited leaves | 11,545,144 |
| retained threshold-18 cores | 11,545,144 |
| radius-11 shadow/buffer incidences | 0 |
| radius-11 concrete incidences | 0 |
| candidate pairs | 0 |
| flexible-reachable pairs | 0 |
| GF(2) support words | 0 |
| coefficient attempts | 0 |

The traversal used 14,109,622,642 branch transitions and 23,071,104 indexed
size queries.  These last two numbers report performed work only.  They are
not orbit-expanded populations and are not transported.

The producer streamed one complete leader per commit, released root-local
census/index state, and restored results to frozen leader order before
hashing.  The measured 24-worker largest-first schedule took about 1,051
seconds.  Scheduling order is not part of the campaign digest or theorem.

Rows bind live root, problem, and zero-buffer catalog identities; all
histogram projections, concrete/shadow multiplicities, minimum witnesses,
caps, and frontiers are checked at decode.  Adjacent shards reject gaps,
overlap, changed configurations, and reordered leaders.  A proper prefix
cannot become a family miss.

## 6. Literal sharp witness

The root-0 attaining state has:

```text
core ordinal   2,120,710
core columns   24,551  42,644  59,016  52,977  49,910  12,084
used goals     266  374  462  472  512  708
rho cells      50 107 185 222 229 320 371 461 468 480 506 703
buffer goal    492
buffer column  12,627
buffer cells   488 506 510
precursor      50 107 185 222 229 320 371 461 468 480 488 510 703
distance       13.
```

Its compact witness digest is
`3ad69316f08664b67506f10d23b75677100a3d8a0c2a4fce972932cee2235afa`.
The root-0 precursor report and compact row digests are respectively

```text
9c22f5bbc6600e638d33c41a4b588c4f0a26fa1ccc8ba178aa0e511502472b6c
c5aaf87a84f68a7f595edf7d6b6c42e3b202774eb251c48387dec46610155671.
```

The root-0 full diagnostic distance distribution independently agrees with
the optional packed checker:

| distance | shadow/buffer rows | concrete multiplicity |
|---:|---:|---:|
| 13 | 800 | 800 |
| 15 | 59,840 | 59,840 |
| 17 | 102,944 | 102,944 |
| 19 | 3,966,584 | 3,966,584 |
| 21 | 2,637,632 | 2,637,632 |
| 23 | 7,171,984 | 7,171,984 |
| 25 | 3,353,448 | 3,353,448 |

## 7. Transport and authority boundary

`u3_plan12_transport.py` reuses the exact order-12 fixed-anchor stabilizer and
its 7,633 canonical leader-to-root arrows.  It transports and literally
replays

```text
U, rho, the core columns after target reranking,
buffer goal/column/profile/mask/preimages,
p = rho XOR b, overlap, distance, and a minimum witness.
```

A deterministic battery of 24 nonidentity arrows from distinct orbits passes
inverse roundtrips.  The number 24 is a test-set size, not a group-order
claim.  Complete threshold-18 minima and complete empty radius-11 closures
transport.  Partial core intervals, canonical local core ordinals without
reranking, dense bitset IDs, timings, transitions, and memory use do not.

## 8. Independent environment check

The optional checker was run read-only with the command prescribed by
`/home/ogi/github/poly_complex/SETUP.md`:

```text
/home/ogi/miniforge3/bin/conda run --no-capture-output -n apoly \
  python -B -m unittest -v test_plan12_apoly.py
```

NumPy independently packs each 729-bit mask into twelve `uint64` words and
recomputes root-0 distances.  NetworkX constructs the bounded incidence and
distinct-goal candidate graphs.  SymPy reconstructs exact overlap-generating
coefficients.  A synthetic control has two distance-11 buffers on distinct
goals and a rejected distance-13 buffer, so the independent path tests a
positive two-sided boundary rather than agreeing vacuously.

Both optional tests pass.  The neighboring repository's tracked-diff and
untracked-list hashes were identical immediately before and after these
commands; no file or environment there was changed by Plan 12.

## 9. Atlas and scope of the conclusion

The final atlas is

```text
six_core_capacity            11,545,144
precursor_incidence                   0   <- first empty gate
distinct_goal_candidate_pair         0
pair_xor_aligned                      0
flexible_reachable                    0
GF2_support                           0
rational_positive                     0.
```

The levels intentionally use different mathematical units.  Zero at a child
is justified by the implication from the empty precursor parent, not by a
numerical comparison of heterogeneous counts.

The result proves exactly:

- the constrained precursor code over all fixed-anchor roots has minimum 13;
- the strict distinct-goal two-zero-buffer `J.1m8-2B` support family is empty
  over GF(2); and
- no coefficient problem exists inside that support family.

It does not prove that all rank-23 algorithms are absent, that a rational
presentation outside the declared support family cannot exist, or that the
known corpus lies in this pure-anchor chart.

## 10. Recommended next scope

The next implementation should activate exactly the separated repeated-port
`h=8` sibling already inventoried in Plan 10:

```text
one nonlinear term at each of five ordinary ports
+ an unordered triple at one distinguished physical port
+ five flexible terms.
```

It should preserve the fixed pure corner, fixed residual roots, eight
distinct nonlinear goals, and all current leakage/junction exclusions.  The
unordered triple must be represented once—preferably by requiring the core
term to be the canonical least column of the triple—rather than choosing a
distinguished “base” and counting every word three times.

That least-column convention is root-local, not equivariant under arbitrary
column permutations.  A future positive transport must therefore map all
three same-port terms first, then re-canonicalize the target triple and
recompute its oriented base and residual.  Only the unordered triple is the
transportable mathematical object.

There is a direct analogue of the successful Plan-12 theorem.  Orient one
member of the distinguished triple as the six-core term and call the two
additional same-port off-port masks `a` and `b`.  They have sizes two or six,
and

\[
\rho\triangle a\triangle b\triangle f=0,
\qquad |f|\in\{0,2,4\}.
\]

Therefore both oriented same-port precursors obey

\[
|\rho\triangle a|\le |b|+|f|\le10,
\qquad
|\rho\triangle b|\le10.
\]

This recovers Plan 10's pair-specific capacity ceilings

| extra off-port sizes | maximum six-core residual |
|---|---:|
| `2+2` | 8 |
| `2+6` | 12 |
| `6+6` | 16 |

as one two-sided radius-10 incidence theorem.  A threshold-16 six-core census
is complete because residual weight at least 18 is at distance at least 12
from every size-six extra term.

The next solver should consequently:

1. compile per-root, per-physical-port incidence bitsets for literal
   one-port nonlinear options, retaining goals, columns, profiles, and exact
   preimages;
2. enumerate canonical six-port cores only through residual weight 16;
3. query the radius-10 same-port precursor code outside the six used goals;
4. self-join two candidates on distinct goals and columns at the same port;
5. quotient the three possible orientations of the unordered port triple
   exactly once;
6. query the unchanged exact five-flexible factor at weights `0,2,4`;
7. replay every surviving 23-column word against all 729 equations; and
8. route only literal GF(2) support words to concrete `8+5` rational
   coefficient fibers.

The frozen repeated-port projection

```text
586,040,942,026,368
```

and its physical-port/profile marginals are mandatory conservation controls,
not existence priors.  The first bounded artifacts should be the generic
radius-10 overlap table, a root-local triple canonicalization regression, a
synthetic positive two-sided same-port example, and direct/indexed equality
on the existing root controls.

Steering after that exact sibling should remain simple:

- rational hit: replay and classify its orbit and rigidity;
- GF(2) hit only: focus the concrete repeated-port coefficient geometry;
- complete miss: the pure fixed-corner all-margin `h=8` chart is exhausted,
  so the following plan should finally move to leaking/junction anchor
  templates and use verified corpus corner restrictions as grammar teachers;
- frontier or route disagreement: repair this bounded solver before widening.

That endpoint should provide enough evidence to choose between coefficient
geometry and the first genuinely junction/leakage-aware anchored scope.  It
should not jump directly to `h>8`.

## 11. Validation

The focused Plan-12 standard-library suites cover theorem boundaries,
lossless shadows, three incidence routes, strict records, frontiers/resume,
conditional joins, transport, atlas implications, read-only coordinator
behavior, mutations, and CLI failures.  The optional `apoly` suite adds the
independent packed/graph/polynomial routes.  Plan-9/10 compatibility and the
complete Plan-11 focused tier were replayed before the campaign.

The documented `status`, `campaign-summary`, `atlas`, and `report` commands
read only the strict compact terminal sidecar.  They do not launch a producer.
The full ordered rows remain deterministically regenerable from the frozen
manifest and are bound by their campaign digest.

The final consolidated replay passed 41 focused standard-library tests and
two independent read-only `apoly` tests.  The latter used the shared
`/home/ogi/miniforge3` environment exactly as described by
`/home/ogi/github/poly_complex/SETUP.md`; immediate before/after status and
content digests of that neighboring repository were identical.

## 12. Independent acceptance

Three independent final reviews returned `ACCEPT`:

- incidence/combinatorics independently checked the two-sided radius-11
  theorem, 4,464 abstract overlap cases, 171 indexed-versus-literal queries,
  the seven real controls, the root-0 witness, and the `apoly` route;
- campaign/transport checked the 653-to-7,633 closure, 24 nonidentity literal
  roundtrips, strict frontiers, and the terminal evidence boundary; and
- solver/algebra/scope checked the exact conditional join, inherited
  pair/flexible/support/coefficient contracts, atlas implications, and the
  repeated-port radius-10 successor theorem.

Review found and closed two important false-terminal paths.  A structurally
valid but invented 653-row shard can no longer authorize complete coverage:
terminal steering requires the measured full-run rows digest.  Likewise, a
partial documented hook now reports a pending campaign rather than the family
exclusion.  The compact sidecar also rebuilds its coverage digest from live
transport, and operational cap exhaustion returns the first uncommitted
leader frontier instead of discarding the campaign prefix or claiming a zero.
