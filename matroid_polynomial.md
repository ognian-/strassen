GF(2)-represented epsilon matroid and typed code enumerators — Plan-5 Phase 5

# Exact chart claims

The fixed U2 support-cap-two dictionary gives 1,000 distinct nonzero columns
of `epsilon: GF(2)^1000 -> GF(2)^64`.  `GF2ColumnMatroid` treats them as
labeled elements.  Its bit-packed rank oracle and the independent
`exact_linalg` matrix rank both give exactly 64.  This proves only the fixed
chart claim `P5A-EPSILON-MATROID-RANK-U2-GF2`.

For the syzygy code `S=ker(epsilon)`, the represented-matroid support identity
`dim{c in S : supp(c) subset B}=|B|-r_M(B)` and Mobius support extraction are
evaluated coefficientwise through weight four.  Independent column-XOR
circuit enumeration and the pinned primary fixture agree, giving exact shells
`(W0,W1,W2,W3,W4)=(1,0,0,3000,31500)`.  This proves only
`P5A-SYZYGY-CODE-SHELLS-U2-GF2-WLE4`.

The primary fixture `u2_syzygies_w4.json` is fixed by SHA256
`13e39fdf323a4a70b491e63378841f6660f521156450a78e73dd1dc0d14e955d`.
It is opened through a no-follow regular-file descriptor, reconciled against
the pre-open inode and size, read with a 1,000,000-byte cap-plus-one loop, and
parsed as strict bounded ASCII JSON.  Duplicate keys, floats, nonfinite
values, oversized integers, excessive depth, and excessive node counts are
rejected before the shell schema is used.  The digest and bounds are persisted
in the canonical report.

# Typed Greene and enumerator boundaries

Greene inputs are exactly `(S^perp,M(epsilon))` and
`(S,M*(epsilon))`.  The row code independently completes only `W0=1`; the
syzygy code completes `W0` through `W4`.  Both branches stop under the one
combined taxonomy cap, so `RR-P5-GREENE-SLICES` is `EXP_INCONCLUSIVE`.

The existing `coset_macwilliams.py` scan covers all 43,744 tensor inputs of
support at most three.  It is named partial input-character provenance only:
it is not a complete output-weight shell and contributes no Greene
coefficient.  The affine goal coset is forbidden in this matroid calculation
and is routed only to the signed MacWilliams/Krawtchouk layer.

Separate full-enumerator grammars are registered for `S^perp` and `S`.  A real
G16 attempt expands 268 complete orbits containing 4,089 of the `2^64`
characters before the exact cap: admit at most 4,096 characters and only
complete G16 orbits; the first orbit crossing 4,096 is not partially admitted.
Burnside gives the exact total
orbit count, so the complement is completely ledgered, but unexpanded; the
orbit-compression attempt is `EXP_INCONCLUSIVE`.

# Scoped graphic obstruction

The declared Tait convention is graphic `M(epsilon)`.  An exact certificate
contracts 61 members of a 64-column basis, deletes the 932-element complement,
and retains representatives `[0,11,44,101,404,441,444]`.  Their quotient
coordinates are the seven nonzero vectors of `GF(2)^3`, and all 128 subset
ranks agree with standard `F7`.  Thus `RR-P5-TAIT` is `THM-NEG` at exactly the
graphic convention: `M(epsilon)` is not graphic and hence not planar graphic.

The F7 obstruction makes the remaining positive graphic-chain searches
unnecessary; it does not classify them as negative evidence.  It proves no
cographic obstruction, genus-zero embedding, medial/checkerboard/sign chain,
link polynomial, knot class, Reidemeister result, or framework retirement.
No matroid polynomial in this phase is presented as a link polynomial.
