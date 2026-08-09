syndrome-valid coset — Plan-5 Phase-4 theorem and bounded census report

# Exact U2/GF(2) solved slices

> **[THM P5-SYNDROME-CENSUS/U2-GF2-WLE4-K1-K2]** In the ordered
> 1,000-column dictionary returned by `gadget_universe.build_universe(2,
> cap=2)`, the number of distinct subsets whose XOR is the 64-bit
> matrix-multiplication target is zero at each weight W0, W1, W2, W3, and W4.
> Every one of the 16 verified goal-isotropy terms has zero fixed subsets on
> those slices, so every Burnside orbit count, orbit partition, and stabilizer
> sum is zero.  The same statement is the complete K1 W0--W4 tower slice.  At
> K2, the tensor-square target has factor-flattening rank 16, while each of the
> 1,000,000 product-dictionary columns has factor-flattening rank one; hence no
> sum of at most three columns reaches the target.  All 512 elements of
> `G16^2 semidirect S2` preserve the target and have exact registered cycle
> structures, fixed counts, and zero Burnside orbit counts at W0--W3.

This is an affine target-syndrome statement.  It is neither an ordinary
subset enumerator nor a row-code or syzygy-code weight shell, and no number in
this report is exported to a matroid or code module.

## Base identity coefficient

The dictionary masks are injective.  A declared preflight cap of 500,000
admits the complete unordered-pair frontier

`binom(1000,2) = 499,500`.

The computation independently audits every pair's endpoints, syndrome, and
bucket order, plus the total endpoint-incidence and squared-incidence sums.
It then obtains the identity coefficients as follows.

| weight | exact construction | coefficient |
|---:|---|---:|
| 0 | test whether the nonzero target is zero | 0 |
| 1 | exact target-mask lookup | 0 |
| 2 | target-XOR pair bucket | 0 |
| 3 | singleton/pair target matches, reject endpoint collisions, divide by 3 | 0 |
| 4 | ordered target-matching pair pairs, reject all shared endpoints, divide by 6 | 0 |

Both corrected numerators are checked nonnegative and divisible by their
symmetry factors.  They are recomputed, not trusted as frozen constants.
Three reduced regression universes carry nonidentity C2, C2, and C3 actions.
Exhaustive subset enumeration agrees with every identity coefficient, every
fixed term, every orbit partition, every stabilizer sum, and every Burnside
average.  One fixture has a genuine weight-three solution and another a
genuine weight-four solution, so the distinctness divisors 3 and 6 are both
exercised on nonzero corrected numerators.

## Goal-isotropy Burnside calculation

Only `gadget_isotropy.get_u2_isotropy()` supplies the base action.  Its
independent validator establishes the 16 distinct group terms, closure,
bijectivity, target preservation, and equivariance with evaluation.  The
identity term uses the complete pair convolution above.  Each of the 15
nonidentity terms is evaluated by cycle-orbit XOR/weight convolution: a fixed
subset is a union of permutation cycles, and selection is bounded to total
weight four.  Every supplied cycle structure is recomputed from the actual
permutation and its degree is checked.

For every solved weight, the sum of fixed terms is divisible by 16 and equals
the sum of stabilizer orders over the independently counted identity slice.
Because that identity slice is empty, each orbit partition is explicitly the
empty list; this is not an omitted branch.

## Exact-attempt boundary at W5 and W6

The next meet-in-the-middle stage requires the complete distinct triple
frontier

`binom(1000,3) = 166,167,000`.

That frontier exceeds the committed deterministic cap of 5,000,000.  The
preflight occurs before triple enumeration.  Consequently W5 and W6 terminate
`EXP_INCONCLUSIVE` / `capped-inconclusive`, with all 166,167,000 unordered
triples recorded as the unexplored identity frontier.  They are not zero.

W7 remains **OPEN**.  The four known weight-seven leaders, when mentioned,
are upper witnesses only and are not used as the W7 coefficient.  Therefore
none of the following closes:

- `RR-P7-WEIGHT6-CERTIFIED-EXCLUSION/U2-GF2-CHART`;
- `P5-SUPPORT-CAP2-EXACT-VALUE/U2-GF2-CHART`;
- either parent, and `RR-P7-ANALYTICAL-WEIGHT6-EXCLUSION` in particular.

## Tower slices

K1 is exactly the base action and records `THM` only for the operational
solved-weight child `RR-P7-SYNDROME-TOWER-CENSUS/K1-SOLVED-WEIGHTS`.  Its
parent stays OPEN.

For K2, the target is constructed as the tensor square of the 64-coordinate
goal.  Its A-versus-BC flattening has shape 16 by 256 and exact GF(2) rank 16.
A product of two base gadgets has a nonempty Cartesian A support and a
nonempty Cartesian BC support, so its flattening is one nonzero outer product
and has rank one.  The implementation checks this structural certificate for
all 1,000,000 ordered product columns.  Subadditivity excludes target sums of
weights zero through three.

The import-safe wreath primitives in `tower_meinardus.py` enumerate the exact
512 terms.  For each term, the implementation recomputes its cycle histogram
on the million-point product domain, checks the histogram degree, and verifies
target preservation on all 64 target-support pairs.  This closes only
`RR-P7-SYNDROME-TOWER-CENSUS/K2-WLE3`.  K2 W4 and above, all K3 and higher
slices, the syndrome-tower parent, and tower asymptotics remain **OPEN**.

## Machine evidence and non-claims

`evidence/p5-phase-4-syndrome-census.json` freezes the recomputed arithmetic,
toy regressions, all 16 base terms, and all 512 K2 terms.
`census_coverage.json` declares every solved, capped, and open slice, including
its exact group-term domain, command, cap, and unexplored frontier.  The
Phase-4 checker reads both as bounded strict JSON, rejects duplicate keys,
floats, oversized integers, symlinks, stale hashes, malformed schemas, and
corrupt syndrome/action/cycle/flattening data in normal and optimized modes.

The Phase-3 gate needed one lifecycle-only forward-compatibility edit so the
full manifest can continue checking signed Phase 3 after Phase 4 starts.  Its
reviewed pre-edit SHA-256 was
`97963ae33bccab8585309c0abe4185a625004fe36d130cdc5c0170b0a86a997e`;
the Phase-4 candidate SHA-256 is
`4177880c1950f82d09f211bed281d671a08dbf59548b1d39c4c2d7a77fbeaf9a`.
The edit leaves both frozen Phase-3 theorem reports and their hashes unchanged,
keeps the exact signed Phase-3 status row, and replaces the obsolete demand
that every future phase remain pending with a durable monotone state-machine
gate.  That gate rejects premature evidence/review IDs, unsigned completion,
and skipped prerequisites; its hostile lifecycle mutation is exercised in
normal and optimized modes.  This integration edit is in the Phase-4 review
domain.  It also binds Phase-3 finding events 47--50 by their immutable
sequence indices, rather than incorrectly requiring those events to remain
the global ledger tail after later review phases append their own events.

No conclusion is transported to another field, another support cap, an
intrinsic field-complete GF(2) rank statement, an analytic exclusion, a
matroid polynomial, or a code weight enumerator.  Every normative taxonomy
row remains OPEN; the terminal states above belong only to these finite live
execution children.
