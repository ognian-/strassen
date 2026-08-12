# Plan 13 implementation — exact closure of the fixed-anchor repeated-port fiber

## 1. Outcome

Plan 13 completes the exact `J.1m8-RP` scope declared in `plan-13.md`.
The active 23-term support shape was

```text
7 fixed pure-corner Strassen terms
+ 3 fixed minimum-seed terms
+ 5 one-port nonlinear terms at five ordinary ports
+ 3 one-port nonlinear terms at one repeated physical port
+ 5 flexible terms.
```

All 653 canonical fixed-anchor leaders were traversed through the complete
radius-10 threshold-16 support gate.  Their results transport to all 7,633
literal roots.  No oriented core has even one eligible same-port precursor
within distance 10, so there is no candidate pair, flexible completion, or
GF(2) support word in this family.  Consequently no rational coefficient
fiber exists inside the declared support family.

The conditional threshold-18 diagnostic also completed all 653 leaders and
found no distance-12 incidence.  The exact constrained minimum is

\[
d_* = 14.
\]

It is attained literally at root 0.  The representative-root minimum
distribution is

| constrained minimum | representatives |
|---:|---:|
| 14 | 630 |
| 18 | 20 |
| no retained threshold-16 core | 3 |

Together with Plan 12's exact two-buffer exclusion, this exhausts both
parity-allowed fixed-anchor, all-margin `h=8` mechanisms.  It does not exclude
junctions, corner leakage, transformed anchors, `h>8`, or rank-23 algorithms
outside this chart.

The single terminal decision is

```text
scope_bounded_junction_teacher
```

The next scope should therefore enlarge the interface grammar in a bounded
way.  Merely increasing `h` would ignore the measured distance wall.

## 2. Exact reduction

The executable parity inventory proves that an all-margin nonlinear
completion at `h=8` has only two shapes:

```text
two zero-port buffers                       closed by Plan 12
one extra pair at one repeated physical port   Plan 13
```

For the repeated-port shape, the least column of the unordered three-column
set is chosen as the six-core base.  The other two same-port off-port masks
are `a` and `b`.  If `rho` is the six-core residual and `f` is the exact
five-flexible XOR, support requires

\[
\rho\mathbin\triangle a\mathbin\triangle b\mathbin\triangle f=0,
\qquad |f|\in\{0,2,4\}.
\]

Every same-port mask has size two or six.  Hence both oriented precursors of
any completion obey

\[
|\rho\mathbin\triangle a|\le |b|+|f|\le10,
\qquad
|\rho\mathbin\triangle b|\le |a|+|f|\le10.
\]

For residual weight `w`, candidate size `s`, and overlap `k`, the compiler
uses the generic bound

\[
k\ge \left\lceil\frac{w+s-10}{2}\right\rceil.
\]

Residual weight at least 18 is at distance at least 12 from a size-six
candidate, so threshold 16 is complete for the radius-10 support question.
After that gate proved empty, threshold 18 was complete for the separate
radius-12 nearest-shell diagnostic.  The diagnostic is not support evidence
and its states are not called molecules.

The mask-forgetting role compiler independently reproduces

```text
repeated-port nonlinear population       586,040,942,026,368
with the uniform five-flexible factor   5,723,056,074,476,250,000,000.
```

It also replays the physical-port, triple-profile, and `nu_222` marginals.
These are conservation identities, not candidate or support counts.

## 3. Lossless orientation and incidence compiler

`u3_plan13_repeated_port.py` keeps the query coordinates

```text
(root, repeated physical port, six used goals,
 full 729-bit rho, residual weight, literal base column).
```

Plan 11 core buckets are expanded to every concrete preimage before the
least-column test.  This matters at root 360, where 2,571 aggregate buckets
expand losslessly to 2,580 concrete cores.  Across the support campaign the
compiler retained 8,485,464 concrete cores and all 50,912,784 possible
distinguished-port orientations.

For each root and port, literal options are indexed by goal, column, size,
and cell using Python-integer bitsets.  Descending overlap layers answer the
radius query.  Three routes agree:

1. the production bitset query;
2. a literal `bit_count(rho XOR option)` scan; and
3. a deduplicated subset-posting query.

The least-column convention was also checked against a base-free unordered
triple enumerator.  The permanent test covers more than 10,000 triples over
roots 0, 17, and 360; the independent review widened that comparison to
40,285 triples over 54 root/port slices.  Thus the convention neither drops
nor triples an unordered same-port set.

Root 0 is the principal nonvacuous control:

```text
retained threshold-16 cores       3,200
oriented concrete cores          19,200
residual weights             12:48, 16:3,152
minimum precursor distance           14
radius-10 incidences                    0.
```

Root 300 is the zero-core control, while root 360 exercises aggregate-bucket
expansion.  Synthetic controls contain a genuine two-sided positive
equation, equal masks on distinct goals, and accepted/rejected boundary
cases, so the empty real campaign is not a vacuous implementation path.

## 4. Complete measured atlas

The support pass produced the following exact work and population ledger:

| quantity | exact count |
|---|---:|
| canonical six-core population | 223,387,817,112 |
| permanently pruned cores | 223,379,331,648 |
| visited and retained threshold-16 cores | 8,485,464 |
| oriented concrete cores | 50,912,784 |
| radius-10 shadow incidences | 0 |
| radius-10 concrete incidences | 0 |
| canonical distinct-goal pairs | 0 |
| flexible-reachable pairs | 0 |
| GF(2) support words | 0 |
| rational coefficient attempts | 0 |

The complete option-distance distribution is

| distance | shadow rows | concrete multiplicity |
|---:|---:|---:|
| 14 | 636,104 | 636,104 |
| 16 | 3,076,800 | 3,076,800 |
| 18 | 42,781,764 | 42,781,764 |
| 20 | 88,576,324 | 88,576,324 |
| 22 | 388,356,351 | 388,356,351 |

The threshold-16 residual and profile inventory is

| residual weight | total `nu_222` | cores |
|---:|---:|---:|
| 12 | 0 | 141,608 |
| 14 | 1 | 3,136 |
| 16 | 1 | 8,325,840 |
| 16 | 2 | 14,880 |

All 84 exact physical-port marginals are retained in the compact outcome.
Their sum is 50,912,784.  The five distance bands sum over literal eligible
options for those orientations; they are not support populations.

The radius-12 diagnostic traversed the same 223,387,817,112 canonical cores
with the larger threshold:

| quantity | exact count |
|---|---:|
| permanently pruned cores | 223,376,271,968 |
| visited and retained threshold-18 cores | 11,545,144 |
| oriented concrete cores | 69,270,864 |
| distance-12 shadow incidences | 0 |
| distance-12 concrete incidences | 0 |

Since the support pass already excludes all even distances through 10, the
empty exact distance-12 shell proves the lower bound 14.  Root 0 supplies an
attaining literal witness with digest
`bcee3987f6fead9db9d6316e0afd3bd7de6321f472817d12438949b0b1d91d7e`.

The final attrition atlas is

```text
mask-forgetting repeated-port roles  586,040,942,026,368
threshold-16 oriented cores                   50,912,784
radius-10 candidate incidences                         0  <- first empty gate
canonical distinct-goal pairs                          0
pair-size compatible                                   0
pair-XOR low-band                                      0
flexible reachable                                     0
GF(2) support                                          0
rational positive                                      0.
```

The levels use different units.  The arrows encode exact implications; the
numbers must not be divided into one another as probabilities.

## 5. Frozen identities and replay surface

| object | SHA-256 |
|---|---|
| Plan-13 manifest | `e728717e4dd6c490580adad6e53a17a6e4e2e348899524ef0587202a2f8a88ed` |
| resource configuration | `fcde2788d20924a75c291dbbb0a1867f646129eb5748851d18967bc98b4bdbca` |
| canonical 653-leader order | `d96f3a3716c8ddc32010e312cfa1eb8d567e00a1262ca37ce3209bda61391c30` |
| complete support rows | `a725b2eddaa4015b1b583cf02a05f4454d70a8b75b310b36eb38a0d78a5d482a` |
| complete diagnostic rows | `05ebfeacf7edc1255aa5e8475ee7ffea73e8ef1cdd02b874652e45de0434f75b` |
| complete support coverage | `c0357636712311c1fcd684e636dc04c3e5953c5d55724342f67eb2987edc7a90` |
| complete diagnostic coverage | `c7afd4b1f601f479b8b22aa55e0561a29e7c6a6656674b8695118373e03c64de` |
| canonical 7,633-root transport | `8d5d900897a19a9569af66e24ef6efee97af04065fad859da4b8da4529b75ee0` |
| compact documented outcome | `f51583e205e37a6068a9909d130d4c0f9d9f23295f05d6bdf78952b52adcc36b` |
| compact attrition atlas | `a1f3bead06d95dda04542c009c2e23cc0b3ce72006ca63dca05075ed074e478e` |

The support campaign digest was reproduced by a second complete 653-leader
run.  Full rows are deterministic and regenerable; the default `status`,
`campaign-summary`, `coefficients`, `atlas`, and `report` commands read only
the frozen compact outcome and never launch a producer.  Literal row shards
can still be installed for row-level replay.

The support traversal used 6,203,173,201 branch transitions and took about
533 seconds with 24 workers.  The diagnostic used 14,109,622,642 transitions
and took about 1,429 seconds.  Timings and work counters are not transported
to the other roots.

## 6. Decorated transport

`u3_plan13_transport.py` transports the mathematical unordered triple, not a
source-local base label.  Each fixed-anchor arrow maps all eight nonlinear
columns, re-sorts the target triple, selects its new least column, rebuilds
and reranks the target six-core, and recomputes `rho`, both precursor masks,
both distances, and the pair XOR.

Inverse roundtrips cover port-changing and base-changing arrows.  Complete
root-local mathematical rows and their exact empty gates transport through
the inherited 653-orbit atlas.  Local dense index IDs, source core ordinals
without target reranking, partial intervals, timings, memory use, and branch
transition counts do not.

## 7. Independent environment check

The optional checker uses Environment A from
`/home/ogi/github/poly_complex/SETUP.md` without modifying that project or
environment:

```text
/home/ogi/miniforge3/bin/conda run --no-capture-output -n apoly \
  python -B -m unittest -v test_plan13_apoly.py
```

NumPy independently packs literal 729-bit masks into twelve `uint64` words
and rebuilds complete threshold-16 roots 0 and 300.  NetworkX reconstructs
the bounded incidence and distinct-goal pair graphs.  SymPy checks the exact
distance/overlap polynomial and pair-capacity identities.  A synthetic
positive route tests the two-sided equation and flexible closure.

All four optional tests pass.  The neighboring repository's status,
tracked-diff, untracked-list, and explicit `apoly` package digests were
identical immediately before and after the run; Plan 13 wrote nothing there
and installed or upgraded nothing.

| read-only boundary | before and after SHA-256 |
|---|---|
| neighboring repository status | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| neighboring tracked diff | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| neighboring untracked list | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| explicit `apoly` package inventory | `ce7754a67db60168507483d042e3ec0d36aca0316ab3fd609bd432ecf6a00dd4` |

## 8. What the result teaches the classification program

The failure is an alignment obstruction, not a shortage of raw role
assignments.  More than fifty million legal oriented cores survive the
residual threshold, but the nearest same-port option is still four Hamming
units beyond the necessary support radius.  Increasing from the Plan-12
two-buffer lane to the full repeated-port sibling therefore does not soften
the rigid-margin obstruction; it moves the sharp wall from odd distance 13
to even distance 14.

The empty radius-12 diagnostic is especially informative.  There is no
one-shell-near repeated-port state to promote directly into a junction
molecule.  A useful new local mechanism must change the pinned corner
interface enough to recover at least four distance units, rather than merely
adding another unconstrained margin term.

The next implementation scope should keep the rigid `M2` corner and the
deficit-three viewpoint, but replace the all-margin base by a bounded
corner-relative junction grammar:

1. type every dictionary box as corner-pure, junction, or margin relative to
   one fixed corner and quotient only by its explicit stabilizer;
2. bind both block-26 roots—the singleton-margin root and the genuine
   junction-rich block product—as distinct controls;
3. mine corner-relative replacement rules and the known corpus
   presentations for replayable junction patterns;
4. integrate the six chart-normal directions as generators of missing
   junction support types;
5. enumerate deficit-one molecules and their compatible compositions only
   through the target deficit budget `delta=3`;
6. use the distance-14 Plan-13 witnesses as negative-boundary teachers and
   the rigid corner fiber as a pre-search oracle;
7. absorb the remaining flexible margin by the existing exact residual
   table, sending only the bounded coupled junction core to algebra.

That scope asks whether a finite collection of corner flows and typed
defect molecules generates the relevant anchored fiber.  It is the smallest
measured enlargement suggested by Plans 8--13.  `h>8` should remain a later
branch unless the bounded junction grammar fails to produce or classify any
interface-saving mechanism.

## 9. Validation and independent acceptance

The focused standard-library suite covers parity and conservation,
least-column/base-free equivalence, lossless bucket expansion, three
incidence routes, strict row and shard codecs, cap/frontier resume behavior,
conditional coefficient routing, transport and inverse roundtrips, atlas
implications, compact-outcome replay, mutations, coordinator read-only
behavior, and CLI failures.  Plan-9 through Plan-12 compatibility commands
are also replayed.

The consolidated replay passes 45 focused standard-library tests and four
independent `apoly` tests.  It also passes the read-only `check` commands for
Plans 9, 10, 11, and 12.  The complete support digest was independently
regenerated once in addition to the original measured run.

Three independent final reviews returned `ACCEPT` with no blockers:

- the combinatorics/compiler review checked the least-column quotient against
  the permanent base-free enumerator, the root-360 `2,571 -> 2,580` lossless
  expansion, radius and threshold proofs, three incidence routes, compressed
  diagnostics, frozen marginals, and the nonempty-support control path;
- the campaign/transport review closed every support and diagnostic ledger,
  checked 653 leaders against all 7,633 roots and orbit sizes
  `{1:1, 4:3, 6:28, 12:621}`, attacked forged/frontier/cap paths, and verified
  target-local triple reorientation, core reranking, recomputation, and the
  exclusion of execution telemetry from transport; and
- the support/algebra/scope review checked the literal GF(2)-before-rational
  gate, separation of projected roles from support, the sharp distance-14
  inference, exact fixed-anchor all-margin boundary, read-only independent
  environment use, and the bounded junction-teacher recommendation.

The reviewers independently replayed the 45 focused tests; the scope review
also replayed all four `apoly` tests.  None reran a full campaign or modified
the implementation.
