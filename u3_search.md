# Bounded U3 search and result surface

`u3_search.py` now exposes deterministic Plan-6 search plumbing without
claiming that a practical bounded run exhausts the 91,125-column chart.
That legacy `search` command remains the frozen dictionary-order control.  The
Plan-7 orbit-first path is `u3_live_search.bounded_live_search`, whose DFS
stops before every state with at most two remaining columns and transfers the
whole fringe to the typed hash decoder.

The implemented structural backend covers every support in a declared
`q_goal=0` scalar stratum and candidate domain exactly once. It covers the
least uncovered goal first, then chooses zero-goal columns in increasing
dictionary order. The three modes have deliberately different claim scopes:

- `clean-complete` enforces junk multiplicity at most two and never prunes on
  sign inconsistency;
- `clean-signable` currently uses the same structural traversal and performs
  sign solving only on hits (incremental sign-pruning count is explicitly
  zero); and
- `gf2-complete` permits higher even junk multiplicity and makes no signed
  pruning claim.

The current positional compiler is limited to `q_goal=0`. The `inventory`
command lists all feasible `q_goal>0` scalar rows, but labels them as
insufficient until an odd goal-multiplicity vector and seed-pair multigraph
are bound. It does not pretend those five scalars are a branch certificate.

## Commands

```bash
python u3_search.py branches --weight 23 --mode clean-complete
python u3_search.py inventory --weight 23 --mode gf2-complete
python u3_search.py search --weight 23 --z 0 \
  --mode clean-complete --max-nodes 100 --max-hits 1
python u3_search.py decode --candidate-indices 0,46 \
  --residual phi --target-weight 1 --work-bound 2
python u3_search.py gate --indices 0,46,...
python u3_search.py dirty-export --indices 0,9,11,...
```

Every stopped structural run returns a compact DFS cursor consisting of its
selected path and the next-choice ordinal at each active frame. Reusing that
object with `--cursor-json` resumes the exact deterministic frontier. The
residual decoder uses deterministic hash lookup for zero-, one-, and
two-column fringes and a canonical middle split for larger bounded controls.
The one-/two-column path builds only singleton records, so its work is linear
in the two active domains plus returned mask collisions; it does not enumerate
candidate pairs. Table keys use first occurrence in the declared canonical
record order, and each collision list inherits that order, avoiding a hidden
comparison sort. Prefix shards filter buckets during materialization while
sharing a digest of the full canonical record stream. Typed quotas,
distinctness, same-domain `j>i` order, and cell caps are independently replayed
for every hit from one prebuilt replay map. Its cursor binds the typed
candidates, split, canonical table, table-key prefix, probe interval, and exact
build/probe collision offset. A resumed run that reaches the end completes
only the suffix after its start cursor; `completed_atomic_shard` and
`completed_full_pool` are true only when that outcome also began at the real
shard start. Completed prefix/probe shards can be concatenated only when their
intervals have neither gaps, overlaps, nor duplicate hits.
Whole-branch completion or exclusion requires an interval that started at the
root (or a separately verified merge of disjoint intervals).

`--start-ordinal` is retained only so older invocations still parse. It now
means a coarse canonical probe-list start, not the old lexicographic
combination ordinal. Exact continuation passes the emitted
`work_interval.end_cursor` object back through `--cursor-json`; the Python
result keeps the old read-only display aliases (`pool_sha256`,
`total_subsets`, and interval properties) with their documented hash-decoder
meaning.

Every hit is replayed through both the bit-packed dictionary and the typed
729-coordinate Brent expansion before it reaches the realization gate. A
clean hit is solved by `signed_incidence`, reconstructed as an integral
unit-magnitude presentation, checked against all 729 integer equations, and
also packaged through the fixed-support `u3_lift` verifier. A dirty hit is
export-only unless an actual positive-certificate adapter is supplied;
missing adapters and non-successes remain `unknown`, never UNSAT.

## Signed-incidence and exact fixture results

`signed_incidence.py` is the reusable dimension-independent algebra boundary.
It keeps entry, occurrence, and cell coordinates explicit; accepts parallel
junk cells; solves clean words both in entry coordinates and through the
one-bit-per-junk-cell reduction; emits replayable charged dependencies; and
stores the auxiliary unsigned and oriented character matrices under different
types. Budget enumeration is exact on the implemented small gauge-quotient
instances and is never a gate on an already valid realization.

The import-safe controls reproduce the four U2 leaders and both U3 fixtures.
For block-26 they give 93 entry variables, 51 occurrences, ranks 41 and 38,
kernel dimensions 52 and 55, three non-gauge sign directions, budget 6, and
signed/unsigned grounded determinants 13,500 and 18,900. Naive-27 is clean,
all-positive, and has no junk edges. Both reconstruct exact integral
presentations and pass all 729 Brent equations; the search gate also replays
them through the independent fixed-support lift verifier.

On the current development container, a cold representative baseline was
about 0.001 seconds for all eight local tables, 1.42 seconds for the 91,125
column compilation, 0.001 seconds for the block-26 reduced GF(2) solve, and
0.008 seconds for its exact budget after fixture construction. Peak process
RSS reached roughly 150 MiB after building both dictionary-backed fixture
systems. These are resource baselines, not complexity claims.

`n3_experiment.build_n3_candidate_report` now accepts any independently
Brent-verified characteristic-zero 23-slot presentation without assigning it
a corpus identity. Bounded fingerprints are always downstream of that gate;
the exact-Q tangent calculation is opt-in, and unavailable/capped diagnostics
retain the verified candidate.

## Phase-2 structure controls

The reusable structural layer is available independently of a search run:

```bash
python u3_search.py compile
python u3_search.py symmetry-check
python u3_search.py closure-check
python u3_search.py moves-check
```

The compiler attaches concrete goal pins, junk cells, profile-local rectangle
rows, and complete gauge-quotiented local cost tables to all 91,125 columns.
The verified permutation-monomial target group has order 1,296 and 134 column
orbits; it includes explicit actions on target triples, tensor cells, profile
coordinates, and the 27 entry-sign coordinates. This is the implemented
target action, not a claim that the full chart stabilizer has been classified.
Disjoint `q_goal=0` seed matchings canonicalize under this group before a
concrete seed box is selected.

The closure oracle uses cell-to-active-candidate intersections. Reaching junk
multiplicity two does not close a cell; clean-mode saturation closes it only
after every further touching candidate has actually been forbidden. Direct
U2 and bounded-U3 recomputation controls exercise that invariant.

The null-move catalog streams 34,500 certified U2 atoms through each of 27
declared corners. Those 931,500 source embeddings contain 858,600 distinct U3
moves because atoms using a singleton index direction occur in more than one
declared corner. Exact deduplication and the order-1,296 action leave 810
representatives, each with a replayed integral signed lift. This is complete
for the embedded source family only. The separate native-U3 shell search is
work-bounded and does not claim native kernel or shell completeness.

## Deterministic calibration outcome

`python u3_search_check.py` (also run under `python -O`) currently records:

- all ten weight-23 `q_goal=0` scalar strata and 55 feasible weight-23 scalar
  inventory rows;
- exact hash-decoder interval/resume behavior and recovery of the unique
  completion in the 42-column U2 port control;
- completion of the explicitly restricted naive-27 domain in 27 DFS nodes,
  followed by an exact all-positive unit realization and second-path lift
  verification;
- a coefficientwise valid weight-30, `q_goal=1` dirty fixture routed to a
  canonical export with rational liftability left unknown; and
- a 100,000-node full-domain prefix of the weight-23, `q_goal=0`, `z=0`,
  `clean-complete` branch: 93,764 nodes were soundly removed by the residual
  Hamming bound, no terminal word or hit was reached, and the first-unvisited
  cursor was retained at depth 21 of 23.

That last item is a bounded negative experiment only. It excludes neither the
branch nor weight 23, and it supplies no unrestricted rational-rank lower
bound. The measurement identified late goal-cover branching before the final
two parity choices as the immediate bottleneck and motivated the now-live
closure/propagation path plus mandatory hash takeover. It remains the frozen
dictionary-order baseline, not a reason to enlarge an unstructured DFS prefix.
Exhaustive widening and positional `q_goal>0` enumeration remain open work and
are not asserted from this run.

## Review findings incorporated

Independent cross-review caught and fixed four concrete integration hazards:

- tangent certificates initially used the candidate report's different
  serialization digest instead of the sparse tangent engine's source digest;
- completing a resumed DFS suffix could initially be mistaken for completing
  the whole branch;
- cached structural lookup maps and closure snapshots needed stronger
  immutability/domain bindings; and
- bounded native-shell output needed an exact first-unvisited pair ordinal.

The reviewed fast suite passes under ordinary and optimized Python. The
extended tier replays the 4,555 distinct clean-word union, the assertion-based
legacy controls, and the cached GF(2) exhaustion certificate without creating
derived logs or lifecycle records.
