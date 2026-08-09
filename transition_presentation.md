# Fixed U2/GF(2) transition presentation

**Scope.** This theorem is only for GF(2), support cap two, `n=2`, the pinned
1,000-gadget dictionary, and the pinned ordered 34,500 weight-three/four move
atoms.  Let `epsilon : F_2^1000 -> F_2^64` be gadget evaluation,
`S = ker(epsilon)`, and `X = naive + S`.  The acting group is **S**, not the
ambient gadget module: translating by a vector outside `S` changes the
syndrome and leaves `X`.

> **[THM P5-TRANSITION-PRESENTATION/U2-GF2]** For this fixed presentation,
> the R1--R3 transition 1-groupoid is the pair groupoid on `X`.  The associated
> relation-cell complex is the inclusion `i : K -> A`, where
> `K = ker(partial)` has its 33,564-element R3 basis.  It has
> `H1 = coker(i) = A/K ~= S` of dimension 936 and `H2 = ker(i) = 0`.
> Path cost is the coboundary `c = delta(wt)`.

The proof below is mathematical assembly from exact finite linear-algebra
certificates.  `transition_presentation.py` independently recomputes those
certificates, but that checker is explicitly **non-proof**: its successful run
does not replace the quotient, action, or faithfulness arguments below.

## Objects, arrows, and the three relations

Put `A = F_2^34500`, with one standard generator for each ordered atom, and
define `partial : A -> F_2^1000` by sending an atom to its three- or four-gadget
toggle support.  An arrow is `(x,a) : x -> x + partial(a)` for `x in X` and an
atom generator `a`.  The certificate checks `epsilon(partial(a)) = 0` for
every atom, so every displayed arrow remains in `X`.

The presentation has these relations.

1. **R1 (involution).** `(x,a)(x+partial(a),a) = id_x`.  Each generator has
   exponent two.
2. **R2 (commutation).** Whenever both orders are path-composable, atom
   toggles commute.  Thus R1 and R2 identify words with their exponent vectors
   in `A`.
3. **R3 (linear relators).** For each of the 33,564 certified kernel vectors,
   the corresponding null-boundary word is a relation.

## Certificate facts used in the proof

The primary atom fixture has exactly 3,000 weight-three atoms followed by
31,500 weight-four atoms.  Independent elimination establishes all of the
following.

- The 1,000 gadget images have rank 64, hence `dim S = 1000 - 64 = 936`.
- Every atom has zero tensor evaluation.
- The weight-three atom boundaries alone have rank 936.  Consequently
  `im(partial) = S`; the weight-four atoms add no boundary rank.
- Column elimination chooses 936 pivot atoms.  Each of the other 33,564 atoms
  is reconstructed from those pivots, producing one R3 vector with that atom
  as its unique nonpivot coordinate.

The last item proves both independence and spanning of R3.  Independence is
immediate from the distinct unique nonpivot coordinate of every displayed
vector.  For spanning, eliminate the nonpivot coordinates of any
zero-boundary word using those vectors.  What remains is a pivot-supported
zero-boundary word, and pivot independence forces it to be zero.  This is the
pivot/independence proof required for faithfulness; it is not an inference
from a fixture count alone.

The same weight-three echelon basis reduces
`d* = naive + Strassen` to zero using 25 basis atoms.  Separately, the safely
decoded pinned witness consists of 11 registered atoms whose XOR is `d*`.
Starting at naive, its state weights are exactly

```text
8, 10, 13, 13, 15, 13, 11, 13, 11, 11, 9, 7.
```

Thus the path is not stepwise monotone.  It is a certified upper bound of 11
on the fixed word distance.

## Tier 1: pair groupoid and faithfulness

R1 and R2 turn atom words into `A`.  Quotienting by the complete R3 basis gives

```text
A / ker(partial)  ~=  im(partial)  =  S.
```

The translation action of `S` on `X = naive + S` is transitive: if `x,y in X`,
then `y-x in S` carries `x` to `y`.  It is free: `x+s=x` implies `s=0`.
Therefore the action groupoid is a pair groupoid.

Faithfulness is the additional presentation clause.  A closed atom word has
zero boundary, hence lies in `ker(partial)`.  The pivot argument above writes
it as a sum of R3 vectors, after R1/R2 have put the word in exponent-vector
form.  It therefore reduces to the identity through R1--R3.  In particular,
one-categorical isotropy at every state is trivial.  The 33,564-dimensional
kernel does not survive as automorphisms of states.

## Tier 2: the injective relation-cell complex

After R1/R2 have turned words into `A`, put
`K = ker(partial) subset A` and let `i : K -> A` be the inclusion.  Equip `K`
with the ordered 33,564-element R3 basis.  Its basis vectors are the generating
2-cells: a cell labeled by `k` goes from the word `a` to `a+i(k)`.  Addition in
`K` and `A` supplies vertical and monoidal composition.  Thus the underlying
strict Picard groupoid has objects `A` and these relation cells as morphisms.

The unique-nonpivot-coordinate argument proves more than a count: projection
of the R3 basis to the ordered nonpivot coordinates is the identity matrix.
Consequently `rank(i)=33,564`, `ker(i)=0`, and

```text
H1 = coker(i) = A / K ~= S  has dimension 936,
H2 = ker(i) = 0.
```

With standard indexing, the strict Picard groupoid therefore has
`pi0 = A/K ~= S` and `pi1 = ker(i) = 0`.  Its classifying 2-type shifts those
indices: `pi1 ~= S` and `pi2 = 0`.  The 33,564-dimensional `K` is the module
and independent count of generating relation 2-cells; it is not a surviving
homotopy group.  Passing to components gives the unique `S`-arrow labels used
by Tier 1, so the pair-groupoid truncation and its trivial isotropy agree with
this construction.

## Cost coboundary and source-relative neutral arrows

For any path `p : x -> y`, define

```text
c(p) = wt(y) - wt(x) = delta(wt)(p).
```

This is additive under composition and depends only on the endpoints.  It is
zero on every closed path.  The pinned 11-arrow path has total `7-8 = -1`,
despite the nonmonotone intermediate profile displayed above.  The 24
weight-four toggles with zero one-step change are neutral only for arrows with
source `naive`; no neutrality assertion is made for those atoms at another
source.

The child `RR-P5-EXACT-WORD-DISTANCE-DSTAR/UPPER-11` is proved by the pinned
path.  The parent `RR-P5-EXACT-WORD-DISTANCE-DSTAR` and child
`/EXACT-MINIMUM` remain **OPEN**: no lower bound matching 11 is asserted.

## Bounded local generation child

Because the 3,000 weight-three boundaries span the full 936-dimensional `S`,
every element of this fixed GF(2) kernel is an XOR of support-three atoms.
This proves `RR-P4-BOUNDED-LOCAL-GENERATION/U2-GF2` with local support bound
three.  The general-field parent remains **OPEN**; this binary finite result
does not descend or base-change automatically.

## Typed relation bridges

`relation_bridges.py` reconstructs all seven concrete `relations.py` witness
classes in the six semantic branches.  In GF(2), the slot-gauge pair maps to
the empty reversible word because the field has no nonidentity unit.  A
nontrivial sandwich isotropy with `P=Q` the two-basis swap and `R=I` carries
the Strassen chart state to a state at symmetric-difference weight 14; the
certified weight-three basis gives an explicit 50-atom reversible word between
them.  The primary weight-three atom gives a
one-slot/two-slot reversible transition; it cannot be an isotropy action
because the ambient actions preserve slot count.  Reversing that split gives
a directed two-slot-to-one-slot reduction with endpoint coboundary `-1`.
This is an endpoint/net statement, not a claim that every arrow of an
arbitrary sequence is nonincreasing.

The degeneration counterexample is the coefficientwise formal family
`F(t)=t*T`, taking a nonzero rank-one tensor to zero at `t=0`.  Degeneration
holds, while equivalence fails because an invertible action preserves the
zero/nonzero distinction.  Restriction and border-decomposition records stay
separately typed and carry no extra implication.  Exact type-to-kind dispatch
is rechecked by the corresponding witness constructor; orbit degeneration and
border decomposition together fill the registry's DEGENERATION branch.

These dispositions prove `RR-FOUNDATION-RELATION-BRIDGES/U2-GF2`.  The
general-field parent remains **OPEN**.

## Signed integral-lift attempt

The integer attempt does not reinterpret unsigned GF(2) boxes as integer
cycles.  Its common target is the free abelian module on all 4,096 canonical
signed-variant rows `(gadget, factor-sign pattern)`.  On each row one global
map `epsilon_Z` evaluates the gauge-fixed signed rank-one tensor.  Each atom
gets one overall coefficient sign for every occurrence plus factor signs on
non-first support coordinates.  Every tensor cell of every pinned atom has
multiplicity two, so integer cancellation is the exact affine sign equation
that the two occurrence signs differ.

Deterministic elimination, under the declared per-atom and aggregate
bit-operation caps, constructs lifts for all 34,500 atoms.  Coefficientwise
evaluation verifies `epsilon_Z(partial_Z(a))=0` for every lifted atom.  Modulo
two, forgetting sign patterns and coefficient signs recovers the original
gadget boundary for every column.  The resulting boundary uses 3,291 of the
4,096 ambient rows and has shape `4096 x 34500` with 135,000 nonzero entries.

The declared exact integer-algebra admission cap permits at most 8,192
columns.  Therefore the saturated-kernel and cokernel/Smith stages are not
run; their branches are capped inconclusive.  The attempt terminal is
`EXP_INCONCLUSIVE`, and
`RR-P7-SIGNED-INTEGRAL-KERNELS/FIXED-PRESENTATION` remains **OPEN**.  Full
liftability is exact here, so this is a signed lift result; no unsigned partial
coverage result is being promoted to an integer-kernel theorem.

## Evidence dependencies

| Component | Primary path or API | Independently checked fact |
|---|---|---|
| Atom table | `u2_syzygies_w4.json` | order, hash, 3,000/31,500 strata |
| Gadget evaluation | `gadget_universe.build_universe(2, cap=2)` | rank 64 and every atom evaluates to zero |
| Relation-cell certificate | `secondary_syzygies.higher_relation_certificate()` | 33,564 R3 cells with identity nonpivot projection, injective `i`, quotient dimension 936 |
| Endpoint reduction | primary atom table plus fixed naive/Strassen indices | weight-three span and 25-atom `d*` basis reduction |
| Short path | `u_dstar_witness.pkl` | inert safe decode, 11 registered atoms, XOR `d*` |
| Typed bridges | `relations.py`, `relation_bridges.py` | seven concrete classes, six semantic branches |
| Integral attempt | `transition_presentation.py` | global signed-variant complex, all lifts, exact cap ledger |

**[NON-CLAIM]** The identifiers `RR-P4-MINIMAL-HIGHER-RESOLUTION` and
`RR-P4-PROP-KERNEL-COMPLETENESS` may cite this finite theorem as their
discharged fixed instance, but no **minimal** or **universal** construction,
no **free resolution**, and no **Reidemeister** correspondence is asserted.
