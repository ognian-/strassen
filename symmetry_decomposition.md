modular setting; orbit and fixed-point data

# Plan 5 Phase 1 — exact GF(2) symmetry report

This report is scoped to the support-cap-2 U2 gadget chart and the residual
paired cube action that passes the epsilon-equivariance gate.  It records
finite permutation orbits, cycle-sum fixed spaces, invariant sections, and
exact ranks of the two certified intertwiners.  It makes no rational or
integral lifting claim and no full-stabilizer claim.

## Gate 1 and actual action

Gate 1 is executed before any downstream construction.  All 16 declared G16
elements pass on each of the 1,000 gadgets under their paired 64-coordinate
tensor permutations, for 16,000 exact equalities.  The actual downstream
group is therefore the full residual order-16 subgroup recorded element by
element in `evidence/p5-phase-1-symmetry.json`.

The gate records exact attempted, satisfied, and failed equality counts for
every element and in total. The implementation does not assume this production
outcome: any failing element is excluded, the passing elements are verified to
form a paired subgroup, and that actual residual alone is passed to every
point-orbit, atom-orbit, fixed-space, invariant-section, and toggle
calculation. Before residual selection, every action element must be an exact
type-safe full-domain permutation and the paired action must have unique
elements, its paired identity, and closure. Transformation monoids and
malformed coordinates are rejected with a typed verification error. The
acceptance suite exercises the complete residual path with the same
gadget action paired to the trivial tensor representation. Of the 16,000
equalities, 1,312 hold and 14,688 fail; exactly the identity survives,
producing a reconciled residual group of order 1.

The 1,000 gadget points have 82 orbits, with size distribution
`4:8, 8:27, 16:47`.  The invariant 448-point goal-covering domain has 36
orbits, with distribution `4:4, 8:10, 16:22`.  The weight-one coefficients
of the independent `orbit_census.py` cycle-index computation are respectively
82 and 36.

## Move atoms and module fixed spaces

The induced action permutes all 34,500 certified atoms and preserves the
3,000/31,500 weight-3/weight-4 strata.  It has 2,334 atom orbits:

| atom weight | orbit size 2 | orbit size 4 | orbit size 8 | orbit size 16 |
|---:|---:|---:|---:|---:|
| 3 | 0 | 8 | 65 | 153 |
| 4 | 2 | 20 | 245 | 1,841 |

Every gadget belongs to exactly 9 weight-3 atoms and 126 weight-4 atoms, hence
135 atoms total.  The machine report refines this regularity by every atom
orbit against every gadget orbit and verifies constancy on each gadget orbit.

For every acting element, fixed spaces are computed as kernels of exact
cycle-sum boundary maps.  In residual element order `g00` through `g15`, the
fixed dimensions are:

- gadget module: `1000, 520, 520, 520, 520, 520, 504, 504, 520, 504, 252, 252, 252, 252, 520, 504`;
- the 936-dimensional syzygy kernel, equivalently the atom-boundary image:
  `936, 488, 484, 484, 484, 484, 472, 472, 488, 472, 236, 236, 236, 236, 488, 472`;
- the 33,564-dimensional relator kernel:
  `33564, 17052, 16873, 16873, 16873, 16873, 16820, 16820, 17052, 16820, 8411, 8411, 8411, 8411, 17052, 16820`.

Full-group invariant-section dimensions are 82 on the gadget module, 76 on
the syzygy kernel, 2,334 on the atom module, and 2,264 on the relator kernel.
The fixed atom-orbit boundary has rank 70, while the fixed syzygy image has
dimension 76.  This six-dimensional defect is recorded explicitly: fixed
sections need not preserve exactness in characteristic 2.  Every distinct
cyclic subgroup and its kernel invariant dimension is also persisted.

## Toggle targets

The 24 weight-4 toggles neutral at the naive source are exactly a union of two
atom orbits of sizes 16 and 8.  This is a source-named arrow property; no
neutrality statement is made at arbitrary sources.

The canonical greedy weight-3 basis expression of `d*` uses 25 atoms.  That
25-element support has group orbit size 8 and setwise stabilizer order 2.  The
report persists the atom indices, supports, reduction order, orbit
intersections, stabilizer labels, and reconstruction equality.  This does not
claim an exact naive-to-Strassen word distance.

## Fresh GF(2) Brent tangent computation

At the pinned GF(2) Strassen fixture, exact differentiation and elimination
give a 64-by-84 Jacobian of rank 61 and kernel nullity 23.  The 26 declared
term-gauge/sandwich action parameters span an orbit-tangent space of rank 23;
their parameter kernel has dimension 3 and the first-order quotient is zero.
The report persists the Jacobian rows, a 23-vector kernel basis, all action
directions, their hashes, and independent exact rank checks.

These values happen to agree with the separately certified characteristic-zero
numbers.  The agreement is comparison data only: every number above is freshly
recomputed in GF(2), and none is inherited across characteristic.  The parent
`RR-P0-DEFORMATION-TO-MODULI` remains OPEN.  The stabilizer consumer
`RR-P5-TANGENT-STABILIZER-DECOMPOSITION` remains OPEN until Phase 6 enumerates
the ambient GF(2) point stabilizer.

## Reproduction and review state

Report input is capped at 67,108,864 bytes. This finite ceiling covers the
supported worst-case proper residual, whose trivial action produces 34,500
singleton atom-orbit records. The verifier accepts only a regular
non-symlink file, performs a bounded binary read, requires strict UTF-8 JSON,
rejects duplicate object keys, integer tokens longer than 20 digits,
floating/nonfinite numbers, and recursively
requires the exact key set, list lengths, leaf types, and values of the freshly
recomputed certificate.

Run:

```text
python symmetry_decomposition.py --verify-report evidence/p5-phase-1-symmetry.json
python -O symmetry_decomposition.py --verify-report evidence/p5-phase-1-symmetry.json
python p5_phase1_checks.py
python -O p5_phase1_checks.py
```

The independently reviewed computational report is preserved byte-for-byte at
SHA-256
`a9546bed976ddd081b0ce133b23bc33b0c4fafa92576ea795fb1dbc8f832b574`.
Its `implemented_pending_independent_review` and `pending` fields are the
creation-time pre-signature snapshot, not the current lifecycle state.

Round-3 mathematics/scope and engineering reviews are both clear. The final
engineering review closes exactly `P5A1-ENG-001` through `P5A1-ENG-004`, and
the aggregate acceptance record is `evidence/p5-phase-1.json`.
`P5A-SYMMETRY` is complete with final review IDs `P5A-P1-MATH-3` and
`P5A-P1-ENG-3`. Phase 2 remains pending and empty.
