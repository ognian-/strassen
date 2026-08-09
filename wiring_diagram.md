presentation-relative virtual wiring constructor — Plan-5 Phase 5, constructor V1

# Exact-Q V1 object

`RR-P5-DIAGRAM-CONSTRUCTION/V1` is restricted to the exact rational `Q`
chart for `<2,2,2>`.  Its bounded executable admission accepts an ordered
nonzero Brent-slot presentation with at most 64 slots.  Each input factor
coefficient has a numerator and denominator of at most 256 bits; an expanded
three-factor cell witness has the derived 768-bit bound.  Larger exact-Q
regions remain named constructor frontiers rather than disappearing behind an
implementation exception.

There is exactly one closed strand component and exactly one fatgraph vertex
for each Brent slot.  Thus the vertex IDs biject the complete strand/slot
domain; factor sides are not split into extra vertices.

For each slot, V1 expands the rank-one term into exact tensor coordinates
`(i,j,k)` with rational coefficients.  A shared face is admitted only when two
different slots contain the same full expanded coordinate and their two
coefficients add to zero in `Q`.  Sharing one factor coordinate is
insufficient.  Equal positive and negative magnitudes at a coordinate are
sorted by slot ID and paired one-to-one without reuse.  Reinforcing
incidences, unmatched incidences, and collective cancellations requiring
unequal magnitudes create no V1 crossing; the latter are explicitly outside
V1 pairwise-crossing semantics.

Every admitted face stores the full tensor coordinate and both normalized
rational coefficient witnesses.  Its two cover sheets and incidence signs
are derived from the coefficient signs: the positive endpoint lies on `+1`
and the negative endpoint on `-1`.  This is the
orientation-double-cover convention, not an index-parity convention.

Each cancelling shared face yields one four-valent virtual crossing.  Its
meaning is the apex-projected cancelled face in the orientation double cover;
there is no classical over/under choice.  Incident faces ordered by
`(tensor coordinate, neighboring slot, edge ID)` give the rotation system.
The PD export uses a canonical contiguous arc-label domain, and every closed
arc occurs exactly twice.

The standalone shape verifier checks bounded primitive types and tuple
lengths before indexing, the lowercase SHA256 grammar, the exact vertex/strand
bijection, coordinate bounds, normalized opposite coefficients,
coefficient-derived sheets/signs, canonical rotations and arc labels, and
four-valent PD incidence.  The source-bound verifier then reconstructs the
whole object.  Every admitted production-prefix object passes that semantic
verification before contributing to the experiment.

# Named cancellation regressions

The naive `Q` presentation has eight slots and disjoint expanded supports, so
it has exactly eight vertices/strands and zero shared faces or crossings.  The
Strassen `Q` presentation has seven slots and exactly twelve pairwise
cancelling shared cells, hence seven vertices/strands and twelve virtual
crossings.  Negative fixtures cover one-factor overlap with disjoint expanded
supports, identical positive terms with a noncancelling shared cell, a changed
expanded coordinate, a changed coefficient/sign witness, and a split or
duplicated slot vertex.

# Constructor attempt and terminal

The exact cap contract is:

> Phase-5 preregistered constructor execution cap: admit at most 128
> presentations; preflight witness 129 is not admitted; every unresolved
> branch and frontier is ledgered exactly.

The deterministic production enumeration selects `1+i mod 7` consecutive
ordered Strassen terms, rotation `floor(i/7) mod 7`, and positive rational
first-factor scale `1+floor(i/49)`.  Preflight exposes presentation 129 before
construction.  The admitted 128 presentations are constructed and
source-reverified.  `diagram_coverage.json` uses the exact same cap string for
all five branches: `STRANDS`, `FOUR-VALENT-CROSSINGS`, `ROTATION-SYSTEM`,
`SIGN-DATA`, and `PD-EXPORT`.  It also names later ordinals, all other exact-Q
presentations, over-bound scalars, more-than-64-slot presentations, and the
outside-nonzero-locus region.

Therefore the constructor terminal is `EXP_INCONCLUSIVE`.  This production
ledger is neither a totality proof nor a construction obstruction.

# Conditional move table and boundaries

The expected table still inventories every exact post-Phase-2 PROP generator,
including both hub directions.  These are conditional expectations only.
Constructor THM is the sole activation event for
`RR-P5-MOVE-CORRESPONDENCE/V1`.  Because the constructor is instead
`EXP_INCONCLUSIVE`, the correspondence attempt is not instantiated, no
generator is executed as research evidence, and the target receives no
attempt terminal.  While Phase 5 is unsigned its deferral remains null; a
strict prerequisite deferral is legal only together with Phase-5 completion,
the SHA256-bound constructor terminal/certificate, and two independent clear
mathematics/scope and engineering reviews.

The construction gives no presentation-independent knot or link class; in
particular, it gives no knot or link class.  It gives no Reidemeister
correspondence or completeness, no class invariant, and no framework
retirement.  All wider constructor, knot, and quarantine parents remain OPEN.
