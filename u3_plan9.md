# Plan 9 scientific status: the minimum nonlinear margin core

## Result in one sentence

Plan 9 completely classifies its declared fixed-anchor, margin-only
`J.1m6` support family: all 7,633 raw anchored roots admit six-port
transversals, but every one of the 2,569,538,429,152 concrete six-nonlinear
cores is excluded by an exact full-mask permanent-bit bound before the seven
flexible domains can act.  Thus this family contains no GF(2) support word and
no rational 23-term algorithm reachable by Plan 9's support-first lifting
route.  Rational decompositions whose occurrence incidence is not this GF(2)
support family remain outside the theorem.

This is a theorem about the declared family, not about every rank-23
decomposition of `M_3`, every cap-two chart, every junction-bearing word, or
every higher nonlinear-margin layer.  In particular, Plan 9 did not run
`h=7`.

## Frozen scope and provenance

Every root contains:

- the fixed exact seven-term Strassen corner;
- three pairwise-disjoint, unique minimum-curvature margin seeds on a
  matching of six residual goals;
- thirteen unmatched residual-goal domains; and
- exactly six nonlinear and seven flexible margin cover-one completion terms.

The resulting words have weight 23.  Junction columns, repeated completion
goals, and nonlinear-core sizes other than six are outside `J.1m6`.

The frozen manifest is
`b0eeac0c02905945f3f388eb24bf07e8ca2616e65210f4d16ec4b804585d3b5d`.
Its principal bindings are:

| object | SHA-256 |
|---|---|
| canonical dictionary | `668fac92ddfc480a827f6e6cd75e1e435f8f2f4122fbfdedfc9bdaebc9c8ca9f` |
| 729-cell target | `70fa991cafe80c265c9c74318c4bd060d0bf383c5408696e72f00a07d7bed278` |
| fixed anchor | `de369e07832938b0753ac78a65191fd86f2dd406e5aec43bc517fbd34109a623` |
| ordered root manifest | `4cce883023eb75faa0281f9987c7b4a87853f801f07d6163787ab7a082e8f7af` |
| widened-domain catalog | `7fbe0dff1128095598c893f602609a7f7c37a8714f1ce1137f947231227fd408` |
| core ordering | `0daed3e81bb7ae3baa7732e28f8d1210897d703e1ecfcc1a1084aad9e5adc215` |
| `h=6` solver configuration | `857fcc9b3b7d400288bc9f9d48c62adc673e8ee166f326cde028430f44ffdf40` |

Hashes authenticate canonical payloads; the literal columns, masks, factors,
equations, result rows, and witnesses remain the proof objects.

## Phase 0: inherited results and controls

The Plan-8 replay remains complete: all 7,633 strict `J.0` roots are empty
because their six seed-boundary cells are invisible to the flexible fringe.
The Plan-8 manifest is
`4becc355774a520b7834dff16e8ea4208d3d9f5a9ff6b8954fee21bb24c1d5e4`.

The inherited all-flexible dirty positive reconstructs an exact rational
presentation and replays all 729 Brent coordinates.  Its lift digest is
`a19bf13da216002ae998ba4cf821fb13d7e920fcf71a95a13b21a2d88896bbb3`.
The separate nonlinear dirty export remains correctly labelled
`export_only/unknown`; merely containing nonlinear terms does not establish a
rational lift.

The reusable arbitrary-mask solver and specialized singleton-fringe solver
agree on exact small controls, including cancelling pairs with multiple
concrete preimages.  A mask multiplicity is never replaced by one
representative.

## Phase 1: widened domains and the six-port theorem

All nineteen residual-goal domains were rebuilt directly from canonical
columns.  Twelve layer-one goals have width 535 (25 flexible and 510
nonlinear); the remaining seven layer-two/three goals have width 599 (25 and
574).  In total there are 10,613 concrete choices: 475 flexible and 10,138
nonlinear.  The current dictionary happens to give 10,613 distinct full junk
masks, while the representation retains a complete preimage tuple for every
mask.  Junk-mask sizes have histogram

```text
0: 19,  1: 456,  3: 3,366,  7: 6,772.
```

Every declared choice is margin, the 475 flexible choices are exactly the
Plan-8 domains, and no junction choice entered the family.  All 45 low seeds
and all 90 of their physical boundary cells receive domain incidence.  After
removing a seed's two matched endpoint domains, there are 3,834 eligible
nonlinear option/port incidences and no option touches more than one port.

Across all roots the compiler produced 99,229 root/goal rows and 1,517,550
nonzero concrete root/column/port incidences.  The number of projected masks
available to one root-local domain has histogram

```text
4: 3,584,  5: 23,160,  6: 45,768,  7: 26,717.
```

The exact six-bit polynomial `P_R(t,s)` was computed for every raw root.  Two
independent root constructions agree on every boundary, projected count,
minimum witness, and packed polynomial.  The results are:

- `h_min^port(R)=6` for all 7,633 roots;
- minimum `nu_222` histogram `{0: 7,369, 1: 240, 2: 24}`;
- projected-input digest
  `613b3e16905fe81891eb044ef7e666fa2aa5add5b7d3c32b4b61c3cf9b805403`;
- canonical six-domain witness digest
  `a73461eb250ca530a545a39cdcd776aab247e21557ab9a67e247ba4c3cc1a690`;
  and
- 241 distinct exact port-polynomial types, with atlas digest
  `33582fa8ab610546347835b932b51802134f284abc3d5a4adf931b57cad8139e`.

The projected concrete transversal population ranges from 31,474,080 to
2,302,094,912 per root.  The union domain/physical-label incidence graph is
connected and has 646 labels for every root; its summary digest is
`2c9e00aee473b54d708395c9430303fa55dd94f870be8426c1f9a8f64abd276f`.
These are workload descriptors, not support counts.

The Phase-1 conclusion is deliberately only necessary: all six ports can be
repaired in projection.  Cells outside those ports decide the full problem.

## Phase 2: exact `J.1m6` support exclusion

At `h=6`, port arity one forces a bijection between the six ports and six
distinct nonlinear goal domains.  For such a concrete core let `rho` be the
XOR of its six off-port junk masks.  The other seven goals choose flexible
zero- or singleton-junk terms.  Therefore no flexible completion can repair a
residual of weight greater than seven.

The branch solver uses the stronger prefix form of this observation.  If a
partial XOR has more than seven set bits outside the union of every remaining
nonlinear option, those bits are permanent in all descendants.  The complete
number of descendants is then added by an exact suffix counter.  This is a
proof-preserving pruning rule, not a sampled search or heuristic lower bound.
Any surviving leaf would still pass through the literal residual-weight gate,
a matching obstruction, an exact flexible count, and a 729-bit replay.

The disjoint campaigns produced:

| roots | exact result-row digest |
|---|---|
| `[0,2545)` | `85dde81c0511658e9c900d0f3cf639ea2cf5df6cdfe204ac96c070882ac99797` |
| `[2545,5089)` | `3ab2ccbc77eb119c77cc25248979068f69718ff9829b934a08786cbbc8a7fa19` |
| `[5089,7633)` | `ccef3c2e282f1e16ba65e8a9b602a7fb5a5471a6418e40ae248b5ef77b44e502` |

Their shard-manifest digest is
`e79108ade56fafb379141612f3e9cac0d53333cfec334403ae63fe3f37a68d50`.
Together they cover all 7,633 roots and report:

```text
concrete nonlinear cores       2,569,538,429,152
permanent-bit-pruned cores     2,569,538,429,152
evaluated leaf cores                           0
residual-gate cores                            0
support cores                                  0
support words                                  0
branch transitions                   579,518,151
```

`evaluated leaf cores = 0` does not mean those concrete cores were omitted.
Every pruned prefix contributes its exact descendant population, and the
population sum equals the Phase-1 transversal total.  All roots terminated;
there are no unresolved frontiers.  The 5,000,000-transition-per-root
coordinator cap was not reached.  For example, the maximum in the final shard
was 2,256,061 transitions.

### Unpruned root-300 control

Root 300 was also enumerated with permanent pruning disabled and the exact
residual histogram enabled.  All 31,474,080 cores were evaluated:

| residual weight | cores |
|---:|---:|
| 20 | 1,856 |
| 22 | 3,344 |
| 24 | 75,572 |
| 26 | 125,720 |
| 28 | 1,144,344 |
| 30 | 1,449,488 |
| 32 | 7,354,058 |
| 34 | 5,196,668 |
| 36 | 16,123,030 |

The exact minimum is 20, already far above the flexible capacity seven.
The first minimum is core ordinal 114,582, with port-ordered columns
`(22015,35732,49883,78803,80285,15609)`.  The scan had no residual-gate or
support survivor, used 32,922,705 transitions, and has segment digest
`5678a6d3b6735e24355fa235eac3edf36d7a6d5b27715a785fe1fa1da68405ea`.
This unpruned census is a representative control showing, for root 300, that
the empty result is not an artifact of the permanent-prefix shortcut.  The
all-root conclusion itself rests on the proved prefix bound, exact suffix
populations, and the completed per-root ledgers above; one control root is not
silently promoted to an independent all-root proof.

## Phase 3: coefficient machinery and its actual use

There were no real `J.1m6` coefficient attempts, because Phase 2 produced no
support word.  Consequently Plan 9 makes no new claim about a rational fiber
inside this empty support family.  The coefficient phase delivered checked
machinery and controls for future support hits.

Each nonlinear cover-one term is normalized at its unique goal coefficient
one in literal factor coordinates.  Profiles `122`, `212`, and `221` have two
nonzero ratios; `222` has three.  A six-term core therefore has
`12+nu_222 <= 18` ratio variables.  The compiler builds tagged occurrence
coordinates, imposes the exact equality `r_p=0` wherever the flexible
multiplicity is zero, retains the localization `r_p!=0` wherever that
multiplicity is one, and leaves multiplicity at least two to flexible
absorption.  GF(2) rectangle rows are not reused as rational equations.

Exact elimination returns either a rational particular point with a complete
independent kernel or a checked charged left separator.  The outcome contract
is three-valued:

- `positive` requires literal nonzero factors, flexible reconstruction, and
  replay of all 729 Brent equations;
- `negative` is used here only for a replayed affine separator on the stated
  affine branch; and
- all other misses are `unknown`.  In particular, exhaustion of a sign slice
  or a bounded rational grid is not general rational UNSAT.

The root-0 unsupported control is affine-negative.  Its all-one route is
`unknown/support_not_verified_control_problem`; the sign route encounters a
forced localization failure and is `unknown` after zero assignments; and a
one-point rational-grid probe is capped and `unknown`.  The genuinely
nonlinear dirty positive fixes column 414, reconstructs a weight-30 point,
and verifies 729 equations with lift digest
`f2158a46bda2cdc3752c4882bfcbbffac742a7d7e12ebf7a16dfc803e36644df`.
The complete coefficient-control report digest is
`dc46c1c384239912024805daeca8b7af6f32f4d29d95c77a85ef962fcdc529a3`.

An independent read-only replay used SymPy 1.14.0 in the shared `apoly`
environment.  On the compiled root-0 control it obtained a `715 x 24`
occurrence matrix with `rank(A)=21` and `rank([A|b])=22`; the stored separator
satisfied `lambda A=0` and `lambda b=-1`.  Independently summing the emitted
dirty-positive factors over SymPy rationals produced zero failures on all 729
target entries and the same lift digest.  The cross-check digest is
`7a2f8da8edacd3683d2668df8ca6be0cbea158e5fc237e868e1c2806411dd3ad`.

This external replay consumes the project-compiled matrix and emitted factor
point.  It is an independent exact-arithmetic backend, not an independent
dictionary or equation compiler, and it checks one unsupported affine control
plus one weight-30 positive fixture only.  It is also a read-only ad hoc check,
not yet a checked-in regression artifact.

## Phase 4: deficit-component atlas outcome

Because the support atlas is empty, the scientific atlas contains no support
template, algorithmic template, deficit partition, or verified molecule.
Projected port-feasible cores remain explicitly below support level.

The root-300 minimum supplies one diagnostic projected template.  It has
`h=6`, `nu_222=2`, off-port residual weight 20, core curvature 12, residual
curvature 15 including the seeds, and six singleton core components with zero
recorded pair interaction.  Its digest is
`6b40dba7b85c6cd6a4342f0afec2742abd206c274eabdfccc1089086eb9a52f9`.
This object is not a support word or a move.

The block-26 self-comparison gives nineteen one-cell relative components,
each with deficit zero and both support and rational difference zero.  The
atlas keeps the anchor support stabilizer (order 12) separate from the exact
signed-anchor stabilizer (order 6).  It also rejects finite-field data at the
rational layer, cancels literal gauge-equivalent rational terms, recomputes
support counts from witnesses, and refuses to attach a rational-positive
status to an unverified support object.

## Replay and persistence status

The mathematical solver uses half-open concrete-core intervals.  A stopped
run's cursor means the first unvisited core and binds the exact completed
segment, solver modes, partial support count, and first witness.  The frontier
schema also has fields for an active nonlinear transversal, the ordered seven
flexible domains, the next dynamic-programming layer, and the exact parity
states when a stop occurs inside that layer.  For the current solver, persisted
stops are canonical transversal boundaries, so those active-state fields are
empty rather than invented.

The coordinator now enforces the intended semantics end to end.  Before a
solver result can be recorded, it rebuilds the root selected by the work-unit
ordinal and checks the campaign manifest, root digest, domain and ordering
digests, configuration, problem digest, full interval, and total population.
Thus a result from one root cannot be attached to another root's work unit.
For an unfinished result, replay reconstructs the canonical problem, verifies
the first-unvisited frontier, reruns the entire completed prefix in the stored
solver modes, and compares its segment digest, completed support count, and
first witness.

Campaign shards use a strict literal codec: extra or missing fields are
rejected, typed work units and support results are decoded, every row is rebound
to its canonical root, aggregate counters are recomputed from the literal rows,
the root/work/result coverage entries are compared, and both the row digest and
whole-shard digest are verified.  The combiner accepts only adjacent decoded
half-open intervals in order, rejecting gaps, overlaps, and reorderings.  A
replay entry point can rerun any decoded interval and compare every root row and
coverage association.

Terminal steering is therefore not inferred from aggregate zeroes.  It
requires a canonical one-to-one ledger of 7,633 distinct
`(root, work unit, support result)` entries, exactly the completed roots
`0,...,7632`, no frontier, zero support words, and no verified positive
coefficient attempt.  The full report path regenerates and strictly decodes the
three campaign shards, checks their intervals and recorded row digests, checks
the shard-manifest digest, combines them, and compares all seven aggregate
counters with the documented terminal ledger before it emits the bounded
`advance_to_h7_after_complete_j1m6_miss` decision.  The inexpensive status path
remains a documented constant summary; the report path is the literal replay
and verification path.

## What the campaign learned

1. The rigid anchor and six ports give the right base space.  They reduce an
   enormous word search to exact root-local transversal fibers without losing
   concrete column multiplicities.
2. Port feasibility is too weak to predict support.  Every root has a
   six-term port transversal, yet every full-mask core is impossible.
3. The useful obstruction is a prefix-stable permanent-residual bound, not a
   pairwise-disjointness story.  Off-port masks can overlap; the solver safely
   accounts for those overlaps and still excludes the complete family.
4. The seven flexible domains never become an expensive backend here.  The
   nonlinear core already leaves too many irrevocable physical labels, so the
   matching and coefficient layers receive no real candidate.
5. The atlas discipline prevented a projected near miss from being promoted
   to a support molecule or rational algorithm.  This negative result is a
   classification of one declared fiber, not an existence prior elsewhere.

## Bounded recommendation after Plan 9

Plan 10 may examine the separate margin-only `h=7` layer.  Port arity one and

```text
h = 6 + z + 2 * sum(e_p)
```

force every `h=7` candidate to consist of exactly one nonlinear zero-port
buffer plus one nonlinear term on each of the six ports, with seven distinct
goal domains.  The remaining six goals are flexible, so their repair capacity
is at most six.  This gives a finite next experiment: reuse the frozen anchor,
domains, concrete-mask preimages, port transversals, suffix counters, exact
replay, and certificate contracts; add one typed zero-port nonlinear choice;
and apply the permanent-bit bound with budget six.

That recommendation does not activate `h=7`, authorize junctions, or enlarge
Plan 9 retroactively.  Plan 9 ends with `active_h=6`, `higher_h_started=false`,
and the exact empty result stated at the top of this report.
