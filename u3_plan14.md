# Plan 14 implementation — exact junction transport and the missing entry layer

## 1. Outcome

Plan 14 completed the finite scope declared in `plan-14.md`: the fixed
corner, its six ordered `221` neighbours, all 531 canonical open residual
molecules, all 21,000 embedded weight-three source atoms in those seven
corners, every exact one-step endpoint join, and every strict pair among the
arrows that can actually be applied to the coordinate block-26 root.

The experiment found a real junction grammar, but not the kind needed for an
immediate three-molecule campaign:

```text
24 exact abstract arrows       E_u + E_v + J_source  ->  J_target
48 distinct junction tensors  (24 sources disjoint from 24 targets)
0 arrows applicable to the coordinate block root
0 sources unlocked by one applicable arrow
0 sources unlocked by any compatible applicable pair.
```

Thus the discovered rules transport an already-present junction state; they
do not enter the junction layer from the known all-margin block root.  The
840 coordinate-applicable arrows and their 283,433 compatible pairs are all
margin-only, and none of their summed open boundaries cancel.  Their dense,
connected graph measures independent placement freedom rather than useful
junction coupling.

The single terminal decision is

```text
plan15_targeted_junction_entry_morphisms
```

Plan 15 should first saturate and invert the finite exact endpoint demand
exposed here.  It should not start with triples from the dense all-margin
pair graph, blind `h>8`, or an unrestricted native-U3 relation search.

## 2. Frozen finite geometry

The live 91,125-column compiler reproduced the complete corner split:

| spatial class | total | N0 | N1 | N2 |
|---|---:|---:|---:|---:|
| pure | 1,000 | 552 | 384 | 64 |
| junction | 26,000 | 18,908 | 6,688 | 404 |
| margin | 64,125 | 52,981 | 10,613 | 531 |

The junction goal refinement also replayed exactly:

```text
N1: 4,856 corner-goal + 1,832 exterior-goal
N2:    60 corner/corner +   344 mixed.
```

The fixed Strassen anchor has seven exact terms, support stabilizer order 12,
and exact signed-point stabilizer order 6.  The declared atom shell is

```text
c0 + six ordered 221 neighbours
times 3,000 weight-three U2 atoms per corner
= 21,000 provenance-bearing signed zero relations.
```

Every factor was put in the positive-leading gauge, with the product of the
three extracted signs stored once as the external presentation coefficient.
This convention was mutation-tested: changing one atom coefficient reaches
and fails the literal integer zero-relation gate.

Plan 13's complete result was replayed as the inherited boundary condition:
the fixed-anchor all-margin `h=8` route is closed and its sharp nearest state
is at distance 14.  Plan 14 changes interface type instead of increasing
that old parameter.

## 3. Exact block and open-boundary controls

### 3.1 Two block-26 roots

Both block controls were reconstructed from the eight sectors of
`[3]=[2]+[1]`.  Each contains 26 distinct cap-two terms and passes all 729
integer Brent equations.

The coordinate construction exactly equals the inherited fixture.  The
second construction applies the specified upper-unipotent internal shear to
each nontrivial non-corner rectangular sector.  Its measured inventory is

```text
111^1 112^6 121^4 122^2 211^8 212^2 221^2 222^1
goal buckets (0,25,1)
cell multiplicities {1:27, 2:21}
spatial split 7 pure + 19 margin.
```

The two support words are in different orbits under the declared order-1,296
target-preserving coordinate group.  The shear supplies a genuine second
block teacher, but it remains block-separated and creates no junction term.
It is therefore a later small-rectangular-fibre control, not a hidden entry
arrow.

### 3.2 The 531 primitive molecules

Every residual goal pair was bound to its canonical seed presentation

\[
E_u+E_v\longrightarrow T_s,
\qquad b_s=T_s-E_u-E_v\ne0.
\]

The complete catalog is

| edge distance | molecules |
|---:|---:|
| 1 | 405 |
| 2 | 78 |
| 3 | 48 |
| total | 531 |

All are margin molecules with cost `2 -> 1`.  Their profiles are
`122^15, 212^15, 221^15, 222^486`.  The catalog contains 1,593 endpoint
references but only 550 distinct exact signed tensors.  Forty-five
boundaries have support size 2 and 486 have support size 6; all lie outside
the pinned corner.  Every stored boundary was independently reconstructed
from literal factors.

## 4. Complete one-step signed shell

The endpoint compiler streamed all 63,000 atom terms through two separate
indices.  Exact signed-tensor equality licensed substitution; support-only
equality was counted and rejected.

| quantity | exact count |
|---|---:|
| source atom records | 21,000 |
| distinct global signed relations | 19,650 |
| atom endpoints replayed | 63,000 |
| exact endpoint-reference incidences | 11,448 |
| support-only, exact-inapplicable incidences | 324 |
| canonical one-step presentations | 8,319 |
| raw retained substitution provenances | 11,448 |
| primitive presentations | 531 |

The exact incidences by endpoint role are especially diagnostic:

| endpoint role | exact | support-only |
|---|---:|---:|
| goal source 0 | 7,632 | 0 |
| goal source 1 | 3,168 | 0 |
| seed target | 648 | 324 |

All support-only ambiguity occurs at the nontrivial seed endpoint, precisely
where a support-level move compiler would be most tempted to invent a gadget.
Literal signing therefore changes the scientific answer; it is not merely a
certificate format.

The source-corner exact-incidence counts are

```text
c0: 0
221 neighbours: 1,897, 1,897, 1,908, 1,908, 1,919, 1,919.
```

The corresponding support-only counts are `0,65,65,54,54,43,43`.
The exact edge/curvature distribution is

```text
distance 1, curvature 1       1,026
distance 1, curvature 4       7,332
distance 2, curvature 4       1,794
distance 3, curvature 4       1,296.
```

The dominant exact atom profiles are the three orientations
`111/111/112`, `111/111/121`, and `111/111/211`, each with 3,600
incidences.  The remaining 648 incidences carry the higher-profile signed
structure.  This separates the large singleton-contact background from the
small interface-bearing signal.

After exact cancellation, the variants split as

| cost | variants |
|---|---:|
| `2 -> 2` | 8,109 |
| `3 -> 1` | 210 |

Only 24 variants contain junction terms.  Each has exactly one source
junction tensor, two `111` margin singleton sources, and one target junction
tensor.  Each is a `3 -> 1` arrow with one source provenance.  Their 24
sources and 24 targets are pairwise disjoint as sets, so this shell contains
no two-step junction chain.

This is the principal positive discovery of Plan 14: a rigidly typed local
junction transport law exists.  Its negative half is equally precise: every
one of those arrows requires a junction source absent from the coordinate
block.

## 5. Symmetry exposes a second missing layer

The 24 junction presentations were acted on literally by all six elements of
the exact signed-anchor stabilizer.  The declared subset is not invariant:

```text
exact action attempts                         144
attempts landing in the declared subset       40
attempts outside the complete one-step atlas 104
distinct declared images                       24
distinct outside images                        72
distinct stabilizer saturation                 96.
```

The internal action graph has eight two-node and eight one-node components,
but these are not called orbits because every source has an escaping image.
The result gives Plan 15 a finite symmetry-completed demand set: 96 exact
presentations, 72 of which are missing from this atlas.  A final exact
diagnostic resolves their cause.  Reconstructing all 324 support-only joins
finds every missing image uniquely after forgetting external orientation;
24 already match with orientation and 48 require its correction.  Every row
is a `seed_target` join using an existing weight-three `222/222/222` support
atom in one of the same six `221` corners.  The open molecules themselves
transport correctly in all 144 action attempts.

The failure is the inherited deterministic one-lift-per-U2-support section.
For all 104 escaping action attempts the transformed support has a unique
catalog atom, but its selected exact lift differs from the transported lift,
even up to global reversal.  The 36 local atoms underlying the missing
complement have sign-system shape `(variables,rank,nullity)=(12,7,5)`, hence
32 exact signings or 16 modulo reversal.  No new support atom is needed.

Transport itself supplies a coherent corner-relative section on all 96
embedded supports: 16 free stabilizer orbits of size six and zero failures in
576 equivariance checks.  The current certificate agrees on 24 embedded
supports and differs on 72.  The full 96 project to 42 local U2 atom indices;
six indices need two different lift classes in different corner embeddings.
Thus coherence exists over embedded corner-relative supports but cannot be
represented by one universal lift per abstract U2 index.  This conclusion is
limited to the 96 relevant supports and the order-six exact-anchor group.

## 6. Coordinate-block applicability and pair atlas

Exactly 840 nodes apply to the coordinate block context:

```text
531 primitive 2 -> 1 replacements
309 one-step 2 -> 2 rewrites
0 junction-bearing arrows.
```

The other 8,010 canonical presentations fail because their oriented source
tensor is not present in the coordinate root.  There are no anchor-source or
untouched-target collisions hidden in the accepted set.

All 352,380 unordered node pairs were visited in lexicographic order.  The
complete streamed graph is

| pair type | compatible pairs | summed cost |
|---|---:|---:|
| primitive / primitive | 112,620 | `4 -> 2` |
| primitive / one-step | 135,792 | `4 -> 3` |
| one-step / one-step | 35,021 | `4 -> 4` |
| total | 283,433 | |

The graph is one connected component on all 840 nodes.  Its degrees range
from 609 to 717.  A stratified sample of 96 exact edge witnesses—32 of each
pair type—was retained and replayed; the full edge list was not serialized.

The apparently large connected grammar is not evidence for a useful triple
campaign:

- every compatible pair contains only margin terms;
- every pair has boundary-cancellation mass zero;
- target/source cross-collisions are excluded by the active-column gate;
- no single accepted node creates any of the 24 missing junction sources;
- no compatible accepted pair creates one either.

Consequently graph connectedness here means that many independent residual
goal pairs can coexist.  It does not mean that boundaries fuse, junctions
propagate, or deficit-three closure is nearby.  This is why Plan 14 stops
before enumerating triangles.

## 7. Calibrations and unavailable teachers

The six internal chart-normal families—`P,Q,R` times `E01,E10`—were expanded
coefficientwise over `Z[t]`.  All remain corner-pure.  Their exact rational
support walls are `t=-1,0`; the generic points leave the cap-two dictionary.
They therefore calibrate internal support changes but cannot generate a
corner-to-junction entry.

The literal Plan-13 root-0 control replayed residual weight 12, candidate
weight 2, overlap 0, and distance 14.  No coordinate map from the new
junction interface to that residual metric was supplied, so its status is
`metric_inapplicable`, not “near molecule.”

The repository still has only the four-entry checksum manifest for the
external n=3 corpus.  With no caller-supplied complete cache, Plan 14 reports

```text
corpus_status = prerequisite_missing
scientific_teacher_count = 0
```

No payload was fetched and no partial teacher was promoted.

## 8. What this changes about gadget classification

Plan 14 separates three mechanisms that looked deceptively similar at the
support-word level:

1. **Placement:** primitive margin molecules can be placed together very
   freely.  This creates the dense 840-node pair graph.
2. **Transport:** the 24 exact `J_source -> J_target` rules move a junction
   state while saving two terms.
3. **Entry:** no declared exact rule creates a required `J_source` from the
   live margin root.  This layer is absent.

Only entry followed by transport can form a solution gadget.  Compatibility
among placement arrows cannot substitute for it.  The right classification
base is therefore no longer “all words” or even “all compatible molecules,”
but

```text
exact interface state
    -> entry relation into that state
    -> transport component under signed local rules
    -> absorbable margin fringe.
```

The symmetry calculation adds a further refinement: exact signed lifts are
part of the state.  The support atom catalog is complete on this demand, but
its chosen signing section is not equivariant under the anchor stabilizer.
The observed non-closure is therefore a signing-section defect, not evidence
for heavier support relations.

## 9. Recommended next scope

The next implementation scope should be finite and endpoint-driven:

1. materialize and classify the already enumerated 96-signature saturation
   as a corner-relative signed-lift section, retaining the current section
   and adding the 36 required alternative local lift classes in 72 embedded
   records;
2. regenerate the exact endpoint join and verify that the 24 transports
   close to all 96 symmetry images;
3. invert the relation index at the symmetry-completed junction-source demand
   and search only for zero relations whose other oriented terms are live
   coordinate-root margin terms;
4. once a genuine entry arrow exists, compose its small junction transport
   component and apply the existing flexible-absorption formulas;
5. only after a complete signed weight-three entry miss, widen one named
   support axis—first a target-restricted weight-four `221` lane, then a
   target-restricted `211` lane if the measured missing supports demand it.

The stopping point should again be insight rather than rank 23: determine
whether the entry wall is a signing-section defect, a weight defect, or a
corner-overlap defect, and produce the smallest exact entry grammar for the
following plan.

## 10. Replay identities

| artifact | SHA-256 |
|---|---|
| coordinate block control | `7b2f188babe5628df267cf6c859a135713cfe9e6d8c06f1248649c1704a73ed2` |
| sheared block control | `3f6d495dfcc83a45533ac4a7b52483180262f57ef809aab255b9439fb995386f` |
| open molecule catalog | `fa40cae86c9271124b66944e33882e5fcce4552ca145af46720ce8b4e86c1e18` |
| atom shell core summary | `63f067f87163d9450c405171ebfb487540396f59cacfbc02dadc604a2650b562` |
| compatibility atlas | `2269d9a376d632a709a175a7449ca4eac17350e9794c3c1f3644632ea74efa93` |
| signing-closure diagnostic | `9d83aaecd110ee6815e5de5f1cedbcc7837b4e825f019d0b95b1ee34435ad479` |
| Plan-13 distance-14 witness | `bcee3987f6fead9db9d6316e0afd3bd7de6321f472817d12438949b0b1d91d7e` |

The atom report digest includes the stabilizer-action layer and is regenerated
after any schema extension; the core summary above binds the finite atom and
incidence populations independently of that reporting wrapper.

The final implementation replay passed `python -B u3_plan14.py check`, 42
focused Plan-14 tests (the original 39, two signing-closure tests, and the
coordinator's signing-aware steering check), and
four independent `apoly` tests.  The latter independently reconstructed the
blocks and flows with SymPy and the complete pair graph with NetworkX.  The
neighboring `/home/ogi/github/poly_complex` status was identical before and
after the final checker run; its concurrently owned Lean changes were left
untouched.  The `apoly` explicit-package digest remained
`ce7754a67db60168507483d042e3ec0d36aca0316ab3fd609bd432ecf6a00dd4`.
Independent reviews accepted the exact algebra/block and finite
catalog/endpoint layers.  The scope review independently reproduced the
42-index/48-class signing quotient, requested the symmetry-completed target
correction, and accepted the corrected coordinator and report.

Plan 14 makes no claim about compatible triples, rank-23 existence,
weight-four or native-U3 completeness, `211`/`111` shells, generation,
confluence, or the unavailable external corpus.
