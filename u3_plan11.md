# Plan 11 implementation — exact two-buffer closure, with a measured coverage frontier

## 1. Outcome

Plan 11 implements the strict fixed-anchor, margin-only `J.1m8-2B` component
defined in `plan-11.md`:

```text
7 fixed anchor terms
+ 3 fixed low-seed terms
+ 6 distinct-goal one-port nonlinear terms
+ 2 distinct-goal seed-boundary-zero nonlinear terms
+ 5 flexible terms
= 23 terms.
```

The exact mathematical composition is now executable as

\[
[0]\,C_R(U,\rho,\nu_c)\,
Z_R(V,q_B,\nu_b,\pi)\,
F_R(W,\rho\oplus q_B),
\qquad U\sqcup V\sqcup W=G_R.
\]

The implementation includes the threshold-18 core compiler, lossless
two-buffer factors, the full five-flexible factor, demand-driven convolution,
literal support replay, atomic campaign frontiers, decorated transport,
`8+5` coefficient routing, and the six-level attrition atlas.

The scientific result is deliberately narrower than a family theorem.  Seven
outcome-blind representative roots have been completed exactly.  They contain
33,262 threshold-18 cores and 188,699,429,808 logical core/pair combinations.
Every measured left precursor has weight at least 13, violating the necessary
weight-11 ceiling before any right-mask class is inspected.  Thus no GF(2)
support word and no real coefficient problem has yet
appeared in the measured sample.

Coverage remains incomplete: seven of 653 orbit leaders, representing seven of
7,633 raw roots, have been solved.  Plan 11 therefore emits

```text
continue_two_buffer_coverage
```

and does **not** claim that `J.1m8-2B` is empty.  The repeated-port `h=8`
sibling remains `not_started`.

## 2. Frozen scope and bindings

The current Plan-11 manifest is

```text
e5b254b9b3de4e9367a857844d98d997b45543bf8664424faca454ed5369e2bc
```

Its standard record-cap configuration is

```text
a12eb58503b7cf9a6d26fe67be1f01d3f2a99f02e5a15fa4a8d0ce25b290fc6e
```

and its aggregate-bucket campaign configuration is

```text
edcae66d65a0c6930823cd8efd83fb3b499663a7afca7db70a64f95419e68405.
```

The frozen list of 653 canonical fixed-anchor orbit leaders has digest

```text
b938f4307b428e9eec2df01cb0af308e1f7f11a9459cb7957543209e0dcf0711.
```

The manifest binds, rather than copies, the completed Plan-10 boundary:

| inherited object | SHA-256 |
|---|---|
| Plan-10 manifest | `2bdbb726199f94d77763ca05180c7f866c7089eacd8690c5298141e0b138ea33` |
| Plan-10 campaign | `964a9ff90586cc387dc69aceda82ab051ebd42852616973c9b35b360373a9bd2` |
| Plan-10 inherited configuration | `31c51944b60b2e2c6ec8c209970f3ccb91ac8e3cbd8b006a2f8a08073d0cc8e5` |

The active family remains exactly `J.1m8-2B`.  Junction terms, leakage,
transformed anchors, repeated physical ports, corpus terms, `h>8`, global
rational search, molecule-generation claims, and rank lower bounds are absent
from the active solver.

## 3. Phase 0 replay

Plan 10 still proves the exact all-root `J.1m7` miss.  Its threshold-12
population contains 1,576,056 near cores, with the maximum at root 5,866:

```text
total cores                  2,302,094,912
near cores                           4,808
logical buffer tests             16,600,640
first near-core ordinal                1,183.
```

The separated Plan-10 `h=8` projection is also unchanged:

| projected component | exact augmentation |
|---|---:|
| two distinct zero-port buffers | 14,246,757,470,904,831,744 |
| repeated physical port | 586,040,942,026,368 |

The two-buffer component is the only one activated here.  The ten inherited
profile marginals sum to its exact augmentation.  They remain projected
capacity data, not support counts.

Plan 11 now reproduces this payload through a new independent `C x Z`
contraction, rather than merely rereading Plan 10's table.  A fresh role DP
on 241 literal projected signature types is evaluated on the 653 exact
fixed-anchor orbit leaders; profile names are transported along every one of
the 7,633 concrete root arrows.  It returns all nine `nu_222` coefficients,
all ten exact zero-buffer profile compositions, and the total

```text
14,246,757,470,904,831,744
```

with conservation digest

```text
deabe0fa9e65a25122b236b9f7e158ae6fdff4c5fc2bbde66a94cbe7ed6f12ec.
```

The independent route is then grounded in the actual Plan-11 compiler: on
literal roots 0 and 300 it composes the `J1M6Problem` one-port domains with
all compatible `BufferPairFactor.profile_augmentation` rows.  Root 0 alone
contracts 131,628,224 concrete cores into 8,740 exact C states and 183,540
compatible C-state/pair-factor queries, reproducing its complete projected
row and total 747,794,237,256,512.  This is augmentation conservation only;
it does not inspect full XOR masks or claim support.

## 4. Threshold-18 six-core factor

`u3_plan11_core.py` follows the Plan-9/10 canonical six-port order and uses
the same admissible permanent-bit lower bound.  It accepts residual weights

\[
8,10,12,14,16,18
\]

and aggregates immediately by

```text
(root, used-goal set U, full rho, weight, nu_c, ordered port profiles).
```

Every bucket retains its exact concrete multiplicity, first global core
ordinal, first six columns, first goal assignment, and replay digest.  The
problem digest is cached once per traversal, and Plan-9's suffix counter is
cached per immutable root problem; neither optimization changes ordinal
semantics.

The inherited regressions hold:

- weights 8 and 10 are absent;
- weight 12 is the Plan-10 stratum and has `nu_c=0`;
- threshold 12 reproduces Plan 10;
- threshold 7 reproduces Plan 9;
- root 300 has no core through weight 18; and
- root 0 has exactly
  `{12:48, 16:3152, 18:1584}` and 4,784 retained cores.

The measured representatives expose genuinely new strata: root 360 contains
six residual-weight-14 cores, and root 231 contains eight residual-weight-18
cores with `nu_c=3`.  The compiler therefore did not silently reduce the
search to Plan 10's residual-12 or low-profile lane.

## 5. Exact factors

### 5.1 Unordered distinct-goal buffer pairs

`u3_j1m8_factors.py` compiles one factor for every canonical unused-goal pair
`V={g_1,g_2}`.  A demanded-XOR query groups concrete pairs by

```text
(q_B, nu_b, profile multiset)
```

and retains exact multiplicity plus a literal first pair.  Equal masks,
overlap, and complete cancellation are legal; repeated goal domains are not.
Concrete preimages remain replayable and are never identified merely because
their GF(2) masks coincide.

For root 0, the 78 goal-pair factors contain 21,235,128 concrete pairs:

| size pair | exact population |
|---|---:|
| `3+3` | 2,424,286 |
| mixed `3+7` | 9,501,596 |
| `7+7` | 9,309,246 |

The root-0 compiler digest is

```text
ee4b37fa0eb8b7e6570d9ca38e511204f76f5ea70b2a1144cf6123bdc2577478
```

and the independently replayed first pair factor has digest

```text
c3f6200e1ed28de2033894fbf6b877d950124e6bd74476d965cb85f86b530ff2.
```

### 5.2 Full five-flexible factor

For every five-goal set `W`, the lazy exact factor retains the complete

\[
25^5=9,765,625
\]

augmentation.  It answers any syndrome of weight zero through five.  The
two-buffer solver uses a distinct even-demand view for weights `0,2,4`; that
view does not replace or redefine the underlying factor.  Root 0's canonical
control factor has digest

```text
e610881bbfb61e4796cfcddedfceae273b2b8bf59036e735a57f585451e838a1.
```

## 6. Sparse decorated convolution

`u3_j1m8_two_buffer.py` treats the 21 choices of `V` for one core bucket as
typed units.  For each left buffer it forms

\[
p=\rho\oplus B_1
\]

and asks whether a right-buffer size can lie within Hamming distance four of
`p`.  Only then are right mask classes inspected.  A flexible query is issued
only when

\[
|\rho\oplus B_1\oplus B_2|\in\{0,2,4\}.
\]

The strict ledger separates three populations that an early implementation
conflated:

1. all logical buffer pairs;
2. pairs satisfying the coarse size ceiling
   `|rho| <= |B1|+|B2|+4`; and
3. literal pair-XOR low-band survivors.

For the first root-0 residual-12 bucket these are already different:

```text
logical pairs                         5,839,204
size-compatible pairs                 5,178,243
right candidates                              0
flexible syndrome queries                     0.
```

The 660,961 excluded pairs are exactly the `3+3` population, whose maximum
repair capacity is ten.  This correction is now regression-tested.

The earlier gate has a particularly simple exact form.  Let `w=|rho|`, let
`s=|B1|` be 3 or 7, and set `p=rho XOR B1`.  A five-flexible completion has
syndrome weight at most four, while `|B2|<=7`; hence every completion must
satisfy

\[
|p|\le |B_2|+|p\oplus B_2|\le 11.
\]

Equivalently, with `k=|rho intersection B1|`, the first buffer must meet

\[
k\ge \left\lceil\frac{w+s-11}{2}\right\rceil.
\]

For the admitted residual weights this leaves exactly six viable index keys:

| residual `w` | buffer size `s` | required overlap `k` |
|---:|---:|---:|
| 12 | 3 | at least 2 |
| 14 | 3 | at least 3 |
| 12 | 7 | at least 4 |
| 14 | 7 | at least 5 |
| 16 | 7 | at least 6 |
| 18 | 7 | exactly 7 |

The `(16,3)` and `(18,3)` lanes would require overlap 4 and 5 with a
three-cell buffer and are impossible before lookup.  This is a necessary
precursor gate, not yet an all-root obstruction theorem.

Every positive contribution retains the product of core-bucket, pair-bucket,
and flexible-syndrome multiplicities.  Its lazy address records the concrete
core ordinal and the pair/flexible preimage indices.  Atlas conversion
reconstructs literal buffer masks and all three exact multiplicities before
replaying the sorted 23-column word against the 729-cell target.

Root-local concrete words are injective in their decorated roles.  Across
roots, the three low-seed columns recover a unique residual root; completion
columns and fixed-anchor columns are disjoint from the 45 low-seed columns.
This gives an exact cross-root canonical-word count without pretending that
representative execution counters transport.

## 7. Atomic campaign and transport

The native campaign unit is one complete aggregate core bucket, including
all 21 goal partitions.  Caps are checked on the proposed completed unit.  If
a cap would be exceeded, its pair/flexible/witness work is rolled back and
the frontier remains at that bucket.  The deterministic committed-ledger caps
cover:

- completed buckets;
- left-buffer checks;
- flexible syndrome queries;
- indexed right-candidate checks; and
- exact support words.

The cap is a committed-prefix bound, not an interruption mechanism inside a
bucket.  A bucket is deliberately indivisible; peak live state is reported as
zero until an independently measured state watermark exists, rather than
relabeling the retained sample count.

Resume requires the same census and the literal completed-prefix record whose
full ledger hashes to the frontier digest; a digest-shaped frontier alone is
not accepted.  Combination requires adjacent bucket intervals, identical
caps, and canonical distinct retained samples.  A public test joiner must
return the requested problem, root, bucket, multiplicity, and full `[0,21)`
unit; a foreign completed result cannot be credited.

A supplied core census is similarly untrusted until it agrees with the live
root/problem digest, full transversal population, threshold-18 bands,
permanent-prune policy, and literal bucket replay.  In particular, an empty
census carrying a forged problem digest cannot become a root-local miss.

`u3_plan11_transport.py` replays the complete decorated action on core roles,
buffers, flexible terms, masks, profiles, and witnesses.  Only complete
mathematical states and counts transport.  Partial bucket intervals and
execution counters do not.

## 8. Measured campaign

The following seven canonical leaders were chosen before their exact joins.
They include the first active root, the threshold-18 empty control, a small
residual-16/18 root, roots with substantially denser retained populations,
roots retaining threshold-12 capacity, and a root exhibiting the rare
residual-14 stratum.

| root | total cores | retained | buckets | logical pairs | size-compatible | left checks |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 131,628,224 | 4,784 | 4,784 | 26,787,138,128 | 11,828,190,252 | 50,693,380 |
| 2 | 118,791,488 | 1,240 | 1,240 | 7,108,117,568 | 3,142,101,728 | 13,254,712 |
| 17 | 319,691,792 | 15,101 | 15,101 | 87,491,526,128 | 38,899,039,776 | 163,505,110 |
| 231 | 62,689,808 | 496 | 496 | 2,739,555,760 | 1,194,740,068 | 5,246,584 |
| 300 | 31,474,080 | 0 | 0 | 0 | 0 | 0 |
| 360 | 183,904,752 | 5,154 | 5,145 | 27,981,208,816 | 12,235,487,882 | 54,559,074 |
| 512 | 196,059,296 | 6,487 | 6,487 | 36,591,883,408 | 16,167,791,772 | 69,353,406 |
| **total** | **1,044,239,440** | **33,262** | **33,253** | **188,699,429,808** | **83,467,351,478** | **356,612,266** |

For every row:

```text
indexed right candidates        0
flexible syndrome queries       0
pair-XOR low-band survivors     0
flexible-reachable pairs        0
decorated completions           0
root-local support words        0
729-bit support replays         0.
```

An independent direct scan over every retained aggregate bucket and every
unused-goal zero-port first buffer gives:

| root | minimum `|rho XOR B1|` |
|---:|---:|
| 0 | 13 |
| 2 | 13 |
| 17 | 13 |
| 231 | 17 |
| 300 | no retained core |
| 360 | 13 |
| 512 | 13 |

Thus every measured precursor fails `|p|<=11`; the zero candidate counts are
not failures of the flexible lookup or coefficient solver.

The exact residual and `nu_c` histograms are:

| root | residual histogram | `(weight,nu_c)` histogram |
|---:|---|---|
| 0 | `12:48, 16:3152, 18:1584` | `12:0:48, 16:1:3152, 18:2:1584` |
| 2 | `12:8, 16:984, 18:248` | `12:0:8, 16:1:984, 18:2:248` |
| 17 | `12:177, 16:10702, 18:4222` | `12:0:177, 16:1:10702, 18:2:4216, 18:3:6` |
| 231 | `16:160, 18:336` | `16:1:160, 18:2:328, 18:3:8` |
| 300 | empty | empty |
| 360 | `12:27, 14:6, 16:2547, 18:2574` | `12:0:27, 14:1:6, 16:1:2532, 16:2:15, 18:2:2574` |
| 512 | `12:63, 16:4434, 18:1990` | `12:0:63, 16:1:4434, 18:2:1983, 18:3:7` |

The root-0 measured sidecar has digest

```text
0bf8d774d95b3d459c4363a53818c6d0b30cf6e27986f4490e4e3d981788fb09
```

while the native complete campaign segment has the distinct digest

```text
22fc822d0033ccb818847ecde6193dddde3b4197cc59f88126fe48476f8ffbf8.
```

and the five additional representative rows have joint sidecar digest

```text
1d03770e3677d17c9f4eff5bac7b717c7a9bf8ca9570f3c4c3da6323da6e7f9b
```

These are exact root-local misses, not transported exclusions.  The repeated
zero-candidate gate is nevertheless the main implementation lesson: the
current engine repeatedly compiles pair/flexible objects only to prove a
left-precursor Hamming obstruction.  A root-level precursor compatibility
compiler should precede the remaining 646 representative joins.

## 9. Coefficient routing

`u3_plan11_coefficients.py` fixes the completion partition at

\[
(8\ \text{nonlinear},5\ \text{flexible})
\]

with `16 + nu_222` ratio variables (24 only for the all-`222` control).  Real
routes accept only a literal, independently
replayed GF(2) support word and one concrete compressed preimage.  Outcomes
remain `positive`, `negative`, or `unknown`; a finite miss is never promoted
to general rational emptiness.

The production coefficient-to-atlas adapter now reconstructs the exact core
ordinal and bucket, pair and flexible preimage cursors, role partition,
support word, and 729-bit target from the live dictionaries before emitting a
status.  It serializes the full charged affine separator data for an exact
negative and stops later probes immediately after a replayed positive.  A
family-wide rational negative additionally requires an exact status for every
raw-root concrete support-preimage address; representative metadata alone is
deliberately insufficient for that claim.

The implemented non-support control has affine dimensions

```text
719 rows, 64 columns, rank 51, augmented rank 52.
```

It is exactly inconsistent, but is explicitly marked an unsupported control
and contributes no scientific family negative.  Because the measured roots
have no GF(2) word, the real coefficient-attempt count is zero.

## 10. Atlas and steering

The atlas retains the logical levels

```text
six_core_capacity
pair_goal_compatible
pair_xor_aligned
flexible_reachable
GF2_support
rational_positive.
```

Counts come from exact ledgers, never from the number of retained examples.
Detailed entries preserve `U,V,W`, `rho`, both buffer masks, pair XOR,
`(nu_c,nu_b)`, profile multisets, overlap/cancellation, interaction
components and widths, multiplicity, witness provenance, and coefficient
binding.  Each entry also records its canonical fixed-anchor orbit leader,
orbit size, root stabilizer order, and the order-12 anchor stabilizer.

Terminal coverage is derived rather than supplied by a caller.  It requires
either all 7,633 literal full-root intervals, or exactly the frozen 653
leaders together with the verified decorated transport digest and orbit-size
sum.  One completed root cannot be relabeled as a family exclusion.

Root 300 supplies the cheap complete empty atlas control.  Its atlas digest is

```text
0ac2aa37e7d23caa89057b74f8d83134f87944207299b693eed5bd4db0c647ae.
```

The current report contains exactly one decision:

```text
continue_two_buffer_coverage
```

No recurring signature is called a molecule, and no partial result is called
a miss.

## 11. Independent `apoly` check

The neighboring environment was used read-only exactly as specified by
`/home/ogi/github/poly_complex/SETUP.md`:

```text
/home/ogi/miniforge3/bin/conda run --no-capture-output -n apoly \
  python plan11_apoly_check.py
```

NetworkX 3.6.1 independently verifies a selected pair graph and a positive
five-domain matching control.  SymPy 1.14.0 independently reproduces the
`8+5` affine control ranks `51/52`.  The checker writes neither to the
neighboring repository nor to the shared environment, and Plan 11 adds no
third-party core dependency.

## 12. What was learned

1. Raising the residual threshold from 12 to 18 is mathematically necessary:
   it exposes residual-14, residual-16, and higher-`nu_c` strata that Plan 10
   could not see.
2. Projected augmentation, logical pair population, size compatibility,
   literal pair-XOR alignment, and flexible reachability are five different
   quantities.  Treating any two as synonyms produces billion-scale errors.
3. In all seven measured roots, the obstruction is earlier than expected.  It
   is not flexible matching and not coefficient geometry: every measured
   first precursor has weight at least 13, so the necessary weight-11 ceiling
   fails before any right-mask class is inspected.
4. The factorized architecture is still the right one.  It made this early
   gate visible, allowed exact rollback/frontiers, and leaves the coefficient
   and atlas layers ready for the first genuine support.
5. The enormous projected augmentation is nevertheless cheap to certify after
   quotienting by 241 role signatures and transporting profile labels, while
   literal full-mask support is not.  This cleanly separates a useful global
   conservation check from the genuinely difficult search coordinate.
6. The remaining Plan-11 expense is backend repetition, not an invitation to
   widen the scientific family.  Repeated-port `h=8`, junctions, and leakage
   should remain closed until the two-buffer precursor gate is compiled or
   exhausted over all representatives.

## 13. Recommended next implementation scope

The next scope should stay inside `J.1m8-2B` and replace the per-bucket nested
join by an exact root-level precursor compatibility engine.  It should
generalize Plan 10's existing subset index rather than invent a second
unrelated backend:

```text
core bucket (U,rho)
-> left buffer B1
-> precursor p = rho XOR B1
-> query the six viable (residual weight, buffer size, overlap floor) keys
   through an at-least-k subset/incidence index
-> filter by unused goal and root-local zero-port status
-> only surviving demands reach the existing F factor.
```

It should first test whether the seven-root zero-candidate observation follows
from a finite profile/incidence theorem.  If it does, compile that theorem
into an exact all-representative count with literal bounded controls.  If it
does not, implement root-local per-goal/per-size incidence bitsets and run the
frozen 653-leader campaign with the existing atomic frontiers and decorated
transport.  Exact bounded direct scans must agree with the index.  Profiles
and multiplicities remain downstream decorations: they must not multiply the
necessary precursor query state.

Only the completed all-representative result may choose between:

- real `8+5` coefficient fibers, if support appears;
- the separate repeated-port `h=8` sibling, if the two-buffer family is
  exactly empty; or
- another backend step, if an honest frontier remains.

That is the current discovery boundary.  Plan 11 has supplied enough insight
to steer the next work without pretending that seven exact roots settle the
family.

## 14. Validation and independent review

The focused standard-library tier passes 77 tests.  The read-only `apoly`
test passes independently, and the inherited Plan-9/10 compatibility tier
passes 128 tests with six declared extended-run skips.  Python compilation,
the coordinator `check` and `status` paths, and whitespace checks pass.

Three reviewers independently returned `ACCEPT` after adversarial repair:

- compiler/coverage: canonical census replay, frontier integrity, conservation,
  and decorated transport;
- solver/combinatorics: direct raw-option contractions, unordered-pair semantics,
  sparse joining, multiplicity, and all-root marginals;
- algebra/scope: concrete-preimage coefficient replay, independent Brent checks,
  orbit completeness, three-valued outcomes, and scope boundaries.
