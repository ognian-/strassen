# Plan 10 scientific status: one zero-port buffer is exactly insufficient

## Result in one sentence

Plan 10 completely classifies its declared fixed-anchor, margin-only
`J.1m_7` support family.  Across all 7,633 raw roots, its
2,569,538,429,152 concrete six-port cores contain exactly 1,576,056 cores in
the only potentially buffer-repairable residual band; every one has residual
weight 12.
Those cores induce 5,648,568,960 logical unused-goal buffer tests, but not one
seed-boundary-zero buffer has the required seven-cell overlap.  The first
empty gate is therefore `buffer_aligned`, before flexible absorption,
GF(2) support replay, or coefficient lifting.  Thus `J.1m_7` has no GF(2)
support word.  This is an exact result for the declared family, not a lower
bound for all rank-23 decompositions of `M_3`.

The all-root result was obtained by completing 653 fixed-anchor orbit leaders
and transporting their mathematical counts over verified literal root
arrows to all 7,633 roots.  There are no frontiers.  One canonical literal
leader-to-root dictionary arrow per orbit was replayed deeply, nonidentity
where the orbit has one.  Partial intervals and execution counters were never
transported.

The separated projected `h=8` inventory is also complete.  It selects exactly
one next scope, `prefer_two_buffer_h8`, because two zero-port buffers are the
direct missing cancellation mechanism.  Their much larger projected
population is a workload measurement, not evidence that an algorithm exists.

## 1. Frozen theorem scope

For each fixed root, the active word has

```text
 7 exact Strassen-corner terms
+3 fixed distance-one residual seeds
+6 nonlinear terms, one on each seed-boundary port
+1 nonlinear term touching no seed-boundary port
+6 flexible margin terms
=23 terms.
```

The seven nonlinear terms occupy seven distinct residual-goal domains.  The
zero-port term is zero only after projection to the six seed-boundary cells;
its literal junk mask still has size three or seven.  The remaining six goals
are completed by the exact flexible parity solver.

The grading identity

\[
h=6+z+2\sum_p e_p
\]

forces `z=1` and `e_p=0` at `h=7`.  Consequently the structure above exhausts
the active `J.1m_7` family; it is not merely one search ordering within that
family.

The theorem does not include junction columns, a leaking or transformed
anchor, repeated completion goals, a different corner, a different seed
matching rule, `h>=8`, or rational occurrence patterns that do not first
appear as a word in this GF(2) support family.

## 2. Frozen inputs and hash ledger

The Plan-10 manifest is
`2bdbb726199f94d77763ca05180c7f866c7089eacd8690c5298141e0b138ea33`.
Its family is `J.1m_7`, its residual threshold is 12, its weight is 23, and
its root order is the lexicographic order of the three-subsets of the 45 low
edges.

### 2.1 Inherited Plan-9 bindings

| object | SHA-256 |
|---|---|
| Plan-9 manifest | `b0eeac0c02905945f3f388eb24bf07e8ca2616e65210f4d16ec4b804585d3b5d` |
| canonical dictionary | `668fac92ddfc480a827f6e6cd75e1e435f8f2f4122fbfdedfc9bdaebc9c8ca9f` |
| 729-cell target | `70fa991cafe80c265c9c74318c4bd060d0bf383c5408696e72f00a07d7bed278` |
| fixed anchor | `de369e07832938b0753ac78a65191fd86f2dd406e5aec43bc517fbd34109a623` |
| ordered root manifest | `4cce883023eb75faa0281f9987c7b4a87853f801f07d6163787ab7a082e8f7af` |
| widened-domain catalog | `7fbe0dff1128095598c893f602609a7f7c37a8714f1ce1137f947231227fd408` |
| Plan-9 core ordering | `0daed3e81bb7ae3baa7732e28f8d1210897d703e1ecfcc1a1084aad9e5adc215` |
| Plan-9 solver configuration | `857fcc9b3b7d400288bc9f9d48c62adc673e8ee166f326cde028430f44ffdf40` |
| Plan-9 campaign-shard manifest | `e79108ade56fafb379141612f3e9cac0d53333cfec334403ae63fe3f37a68d50` |
| Plan-9 root-300 exact segment | `5678a6d3b6735e24355fa235eac3edf36d7a6d5b27715a785fe1fa1da68405ea` |

The three inherited Plan-9 result-row digests are:

| raw-root interval | SHA-256 |
|---|---|
| `[0,2545)` | `85dde81c0511658e9c900d0f3cf639ea2cf5df6cdfe204ac96c070882ac99797` |
| `[2545,5089)` | `3ab2ccbc77eb119c77cc25248979068f69718ff9829b934a08786cbbc8a7fa19` |
| `[5089,7633)` | `ccef3c2e282f1e16ba65e8a9b602a7fb5a5471a6418e40ae248b5ef77b44e502` |

The Plan-10 inherited-configuration digest, which binds those results to
`h=7` while keeping `h=8` full-mask work, junctions, and leakage disabled, is
`31c51944b60b2e2c6ec8c209970f3ccb91ac8e3cbd8b006a2f8a08073d0cc8e5`.

### 2.2 Plan-10 bindings

| object | SHA-256 |
|---|---|
| literal nonlinear buffer dictionary | `1a859490e03710e4da83f42fa52939155985b831f4389eb4e0e92dccfad61089` |
| all-root zero/one-port catalog | `3148644a84c52bc96faebee34b5ac8813ae228e1e898d918f457633084bcbd3a` |
| six-core ordering | `e70744e6f8915ad1fb9d915aea48e49690f26bf0fb019b6f46a500ab5a96676c` |
| frozen campaign configuration | `312c0bb3d6a2fa41240c8538ab505992f453aecfcbb9306249e9f87678f6ecfd` |
| representative result rows | `8ada71e240d07cc749d55fc059c84427fe6bc4d0836804ab0a5764e313e54fb1` |
| campaign ID | `964a9ff90586cc387dc69aceda82ab051ebd42852616973c9b35b360373a9bd2` |
| root-transport atlas | `8d5d900897a19a9569af66e24ef6efee97af04065fad859da4b8da4529b75ee0` |
| deep orbit coverage | `860ba6305d226376c08149f5627e4bd61bea559d22068ea55bda8b8df98be82b` |
| representative pair-oracle rows | `596d71b53ce442a6dc1460b975b0924c8aecb2481fa2763a072d9ec60a43561c` |
| Plan-9 spectrum / Plan-10 near-core bridge | `d7b65e0a4218bb9c38f17da1409576bbf8512c70bab1dba8fcd546b4090f6a1a` |
| Plan-10 root-300 threshold-12 control | `234ef078b8e4639a6f422eae314e90f03c90112d2578020f7a68c73352f96f86` |
| maximum-near-core root segment | `65ee91268fe59160ae108ac23bff1fe9d194335e41e5a581710e4d61ec93c3c3` |
| frozen `h=8` root rows | `064615b0ce9380fb91bf62acb7439a9b2b9c079fcbac8f11e87fc66fe6061cfb` |
| frozen `h=8` special-profile rows | `75795e43d24e8a6ba2a3e620f6034e6e7b570e5366139a3f83e051a54b2922e7` |
| terminal steering report | `5a6fcfa8fa07d0d31aa10e8f742177aa43cb251a2e109ebc65c41e3525e6a557` |

The row digests bind each compact row's canonical problem, buffer catalog,
segment, and first-object addresses.  Hashes authenticate those literal
payloads; they do not replace columns, masks, root arrows, result rows, or
729-cell replays.

## 3. Phase 0: the inherited boundary replayed

Plan 9 remains exactly empty in `J.1m_6`: all
2,569,538,429,152 six-port cores were excluded by the threshold-seven
permanent-bit theorem before a flexible solve.  The inherited root-300
unpruned control still enumerates 31,474,080 cores and has exact minimum
off-port residual weight 20.

Plan 10 parameterizes rather than copies that traversal.  Threshold seven
continues to reproduce Plan 9; threshold 12 is bound into the new work-unit
configuration.  The fixed anchor, target, dictionary, roots, concrete
preimages, port order, and flexible domains were not silently rebuilt under a
new convention.

The frozen per-root operational caps were:

| resource | cap |
|---|---:|
| committed concrete-core ordinal | 3,000,000,000 |
| core transitions | 2,000,000,000 |
| emitted near cores | 1,000,000 |
| logical buffer tests | 10,000,000,000 |
| indexed candidate checks | 1,000,000,000 |
| flexible transitions | 10,000,000,000 |
| live states | 10,000,000 |
| support words | 1,000,000,000,000,000,000 |
| wall time | 7,200 seconds |

These are execution stops, not mathematical assumptions.  None produced a
frontier in the completed representative campaign.

## 4. Phase 1: the zero/one-port compiler is exact

The literal nonlinear dictionary has 10,138 choices in nineteen residual
goal domains.  Every mask has one concrete preimage in the current
dictionary; 3,366 masks have size three and 6,772 have size seven.  Its
profile inventory is:

```text
122: 1,122    212: 1,122    221: 1,122    222: 6,772.
```

Across 7,633 roots and 99,229 root/goal rows, the two independent catalog
routes conserve every nonlinear incidence exactly:

| incidence class | `122` | `212` | `221` | `222` | total |
|---|---:|---:|---:|---:|---:|
| zero seed-boundary ports | 5,797,148 | 5,797,148 | 5,797,148 | 33,823,684 | 51,215,128 |
| exactly one port | 46,994 | 46,994 | 46,994 | 1,376,568 | 1,517,550 |
| total | 5,844,142 | 5,844,142 | 5,844,142 | 35,200,252 | 52,732,678 |

One root has between 6,424 and 6,904 zero-port incidences over its thirteen
unmatched domains.  Every zero-port mask is literally disjoint from the six
seed-boundary cells, every one-port choice agrees with the Plan-9 compiler,
and the primary and independent all-root catalogs agree.

This inventory already rules out the naive execution strategy: pairing every
six-core with every compatible buffer would be a quadrillion-scale logical
population.  The full-mask residual band must be applied first.

## 5. Phases 2 and 3: exact all-root `J.1m_7` miss

Let `rho_6` be the complete off-port XOR of a six-port core and let `B` be a
zero-port buffer.  Six flexible choices can repair only a residual of size at
most six.  Parity, the inherited Plan-9 exclusion, and the triangle inequality
leave only

\[
|\rho_6|\in\{8,10,12\}.
\]

For overlap `k=|rho_6 intersect B|`, the buffered residual has size

\[
|\rho_6\mathbin\triangle B|=|\rho_6|+|B|-2k.
\]

The complete necessary overlap table is therefore:

| `|rho_6|` | buffer size | required overlap |
|---:|---:|---:|
| 8 | 3 | 3 |
| 8 | 7 | at least 5 |
| 10 | 7 | at least 6 |
| 12 | 7 | 7 |

The campaign ledger, expanded only for mathematical counts, is:

| gate or population | exact count |
|---|---:|
| concrete six-port cores | 2,569,538,429,152 |
| permanent-prefix pruned cores | 2,569,536,853,096 |
| visited leaves | 1,576,056 |
| residual-weight-8 near cores | 0 |
| residual-weight-10 near cores | 0 |
| residual-weight-12 near cores | 1,576,056 |
| logical unused-goal buffer tests on near cores | 5,648,568,960 |
| overlap-qualified core/buffer pairs | 0 |
| buffered residuals of weight 1, 3, or 5 | 0 |
| flexible-capacity survivors | 0 |
| flexible-matching failures | 0 |
| supporting six-cores | 0 |
| successful core/buffer pairs | 0 |
| concrete support words | 0 |
| 729-bit support replays | 0 |

The equality

```text
2,569,536,853,096 + 1,576,056 = 2,569,538,429,152
```

accounts for the complete concrete core population.  All retained leaves
have weight 12, so a usable buffer would have to be a size-seven `222` mask
whose seven cells all lie in `rho_6`.  No such literal unused-goal buffer
exists.  The mechanism fails at alignment, not at residual proximity and not
at pinned flexible matching.

There are near cores in 630 of the 653 representatives and, after exact
transport, in 7,369 of the 7,633 raw roots.  The remaining counts are 23 and
264 respectively.  Root 5,866 is the maximum-near-core root:

```text
total cores                  2,302,094,912
near cores                           4,808
logical buffer tests             16,600,640
first near-core ordinal                1,183
```

### 5.1 The Plan-9 spectrum exactly predicts the Plan-10 near cores

There is a stronger explanation than agreement of the aggregate counts.  For
every raw root, the normalized minimum low-profile coefficient

\[
N_R=\frac{[t^6s^0]P_R(t,s)}{25^7}
\]

is an integer and counts its concrete six-low-profile cores.  The factor
`25^7` removes the seven projected flexible choices that remain after the six
port terms are selected.  Every selected low-profile term has a two-cell
off-port mask, so its six-term XOR has even weight at most 12.  Plan 9 already
excluded weights at most seven; hence each such object lies in Plan 10's
8/10/12 near band.

An independent all-root replay gives:

```text
sum_R N_R                              1,576,056
roots with N_R > 0                         7,369
roots with N_R = 0                           264
N_R > 0 iff Plan-9 min nu_222 = 0           true
maximum N_R (root 5,866)                    4,808
```

The normalized total equals the independently measured campaign total, so
there are no additional near cores outside this low-profile coefficient.
Thus Plan 10 isolated exactly the `nu_222=0` minimum stratum already latent
in Plan 9's port polynomial, then proved that every member of that stratum
fails the one-buffer alignment gate.

### 5.2 What was executed and what was transported

The solver completed all 653 canonical orbit leaders under the frozen caps.
Their representative execution ledger is:

```text
core-traversal transitions    1,015,039,884
flexible transitions                      0
indexed candidate checks                  0
peak parity states                         0
```

The zero indexed-candidate count is consistent with the result: the exact
subset index returned no buffer mask satisfying the residual-12 overlap
condition, so no flexible DP was entered.

Anchor-stabilizer transport covers all 7,633 raw roots and replays one
literal root-local dictionary arrow per orbit.  It transports complete-root
mathematical populations only.  The transition totals above are actual work
on the 653 leaders, not invented all-root execution counts.  No partial
interval was transported, and every representative completed, so the exact
all-root miss has no unresolved cap or frontier qualification.

## 6. The pair-oracle identity and the real workload

Equation (8.1) of the plan was checked by two exact routes on every one of the
653 orbit leaders:

1. a literal distinct-used-goal dynamic program counts each six-core with
   every compatible unused-goal zero-port buffer; and
2. the projected polynomial computes

   \[
   \frac{[t^7]P_R(t,1)}{25^6},
   \]

   removing the six irrelevant projected flexible factors.

The routes agree root by root.  Exact transport expands their common total to

```text
9,242,675,127,896,704
```

logical six-core/unused-buffer pairs before any full-mask residual test.
This identity is a population oracle for distinct goals, concrete
multiplicities, and the zero-buffer compiler.  It is not a claim that 9.24
quadrillion masks were scanned.

The threshold-12 traversal reduces that population to the 1,576,056 possible
near cores and accounts for 5,648,568,960 logical near-core/buffer tests.  The
overlap index then has no qualifying posting, hence zero concrete indexed
candidate checks.  These three numbers describe different layers and must not
be conflated:

```text
all projected core/buffer population       9,242,675,127,896,704
logical tests after the near-band theorem          5,648,568,960
overlap-qualified indexed candidates                           0
```

## 7. Phase 4: coefficient routing was reached zero times

No real coefficient attempt is authorized without a replayed GF(2) support
word.  Since the support locus is empty, the exact scientific attempt count is
zero.  Plan 10 consequently proves no new rational inconsistency statement.

The generalized router nevertheless replays its deliberately unsupported
`7 nonlinear + 6 flexible` control.  Its seven nonlinear terms have 21 ratio
variables.  The compiled occurrence system has 717 rows and 56 columns, rank
45, and an exact charged separator; the independent augmented rank is 46.
This makes that stated affine control branch inconsistent.  It does not make
the general rational fiber empty, and
`general_rational_unsat_claimed` remains false.

The control addresses are:

| object | SHA-256 |
|---|---|
| coefficient attempt ID | `1efe8a4ed55d4b8bc71fa8db36f0364c25a3f6fd0b6d580e052b1f5af058b6ac` |
| control root | `b45779630df563022ba4d104855f60311c998ba123d72e576c8f1d67ba0a12f0` |
| unsupported control word | `bd033f6dfaf7fcea5100da78d16375e110a170473b420b344694013c6ca5cf95` |

There is no positive lift digest because no real support object entered the
router.

## 8. Phase 5: the atlas locates the first empty gate

The global atlas gate counts are:

| level | count |
|---|---:|
| `six_core_low_band` | 1,576,056 |
| `buffer_aligned` | 0 |
| `flex_capacity` | 0 |
| `support` | 0 |
| `algorithmic` | 0 |

Thus the first nonempty level is `six_core_low_band` and the first subsequent
empty level is `buffer_aligned`.  This is more informative than an undivided
support miss: the six-core traversal found genuine near residuals, while the
one-buffer geometry supplied no correctly placed cancellation mask.

The verified singleton block-26 presentation remains a nonblocking teacher
control.  It has weight 26, nineteen singleton relative components, residual
weight 19, and full 729-cell replay.  It is not an active search term, a
`J.1m_7` witness, a pruning premise, a sheared block-product claim, or a
molecule.  No exact equal-target relative arrow was inferred from a recurring
near-mask pattern.

## 9. Phase 6: exact, separated projected `h=8` inventory

The `h=8` grading has exactly two modes:

| mode | eight nonlinear terms | remaining flexible terms |
|---|---|---:|
| two-buffer | one term on each of six ports plus two zero-port terms | 5 |
| repeated-port | three terms on one port plus one on every other port | 5 |

The counts below are exact projected nonlinear populations over all roots.
The irrelevant `25^5` projected flexible factor has been divided out.
Distinct goals are enforced, and the three terms at a repeated port are an
unordered selection; no term is distinguished as a base.

### 9.1 Mode and total-`nu_222` populations

| total `nu_222` | two-buffer | repeated-port | sum |
|---:|---:|---:|---:|
| 0 | 1,004,857,480,896 | 2,545,536 | 1,004,860,026,432 |
| 1 | 63,586,283,414,640 | 207,708,432 | 63,586,491,123,072 |
| 2 | 1,709,931,109,190,976 | 7,392,475,872 | 1,709,938,501,666,848 |
| 3 | 25,337,654,557,055,472 | 149,872,316,496 | 25,337,804,429,371,968 |
| 4 | 223,969,290,963,085,248 | 1,892,971,897,728 | 223,971,183,934,982,976 |
| 5 | 1,191,384,891,850,933,968 | 15,253,100,337,264 | 1,191,400,144,951,271,232 |
| 6 | 3,643,614,128,626,876,032 | 76,573,889,772,288 | 3,643,690,702,516,648,320 |
| 7 | 5,692,524,813,067,343,184 | 218,989,540,518,000 | 5,692,743,802,607,861,184 |
| 8 | 3,468,152,169,589,451,328 | 273,173,964,454,752 | 3,468,425,343,553,906,080 |
| **total** | **14,246,757,470,904,831,744** | **586,040,942,026,368** | **14,247,343,511,846,858,112** |

The two-buffer population is approximately `24,310.17434` times the
repeated-port population.  This forecasts
the scale and structure of the next solver; it is not an existence prior.

### 9.2 Profiles of the two zero-port buffers

The composition tuple is ordered as `(122,212,221,222)`.  The complete
two-buffer marginal is:

| zero-buffer profile multiset | exact population |
|---|---:|
| `222 + 222` | 6,206,604,356,513,631,168 |
| `221 + 222` | 2,131,209,261,028,315,008 |
| `221 + 221` | 182,906,524,582,479,872 |
| `212 + 222` | 2,131,209,261,028,315,008 |
| `212 + 221` | 365,935,252,519,605,312 |
| `212 + 212` | 182,906,524,582,479,872 |
| `122 + 222` | 2,131,209,261,028,315,008 |
| `122 + 221` | 365,935,252,519,605,312 |
| `122 + 212` | 365,935,252,519,605,312 |
| `122 + 122` | 182,906,524,582,479,872 |

The `222+222` lane alone contains 6,206,604,356,513,631,168 projected
structures, approximately 43.565% of the two-buffer mode.  That is directly
relevant to the residual-12 Plan-10 failure, where a single usable buffer
would already have had to be `222`; it still does not predict full-mask
success for a pair.

### 9.3 Profiles of the repeated-port triple

Summing the exact physical-port-by-profile table over its six distinguished
ports gives the following complete triple-profile marginal:

| repeated-port triple multiset | exact population |
|---|---:|
| `222^3` | 443,915,371,659,936 |
| `221 222^2` | 43,126,017,985,504 |
| `221^2 222` | 1,085,016,493,888 |
| `221^3` | 0 |
| `212 222^2` | 43,126,017,985,504 |
| `212 221 222` | 3,035,491,901,376 |
| `212 221^2` | 46,348,392,544 |
| `212^2 222` | 1,085,016,493,888 |
| `212^2 221` | 46,348,392,544 |
| `212^3` | 0 |
| `122 222^2` | 43,126,017,985,504 |
| `122 221 222` | 3,035,491,901,376 |
| `122 221^2` | 46,348,392,544 |
| `122 212 222` | 3,035,491,901,376 |
| `122 212 221` | 107,900,868,864 |
| `122 212^2` | 46,348,392,544 |
| `122^2 222` | 1,085,016,493,888 |
| `122^2 221` | 46,348,392,544 |
| `122^2 212` | 46,348,392,544 |
| `122^3` | 0 |

The exact physical distinguished-port totals are:

| boundary ordinal | exact population |
|---:|---:|
| 0 | 89,114,933,641,024 |
| 1 | 97,332,933,918,976 |
| 2 | 94,433,249,652,160 |
| 3 | 102,584,881,505,776 |
| 4 | 105,469,548,087,840 |
| 5 | 97,105,395,220,592 |

The frozen special-profile digest binds the full joint `6 x 20` table, not
only these two marginals.  The full literal table is emitted by
`python u3_plan10.py h8-inventory`.

### 9.4 Capacity sidecar and its non-result

Five flexible terms leave only final residual weights 0, 2, or 4.  The exact
triangle-inequality ceilings are:

| mode | two special off-port sizes | maximum six-core precursor weight |
|---|---|---:|
| two-buffer | `3+3` | 10 |
| two-buffer | `3+7` | 14 |
| two-buffer | `7+7` | 18 |
| repeated-port | `2+2` | 8 |
| repeated-port | `2+6` | 12 |
| repeated-port | `6+6` | 16 |

No complete residual census through weight 18 was attached to the sidecar:
`coverage_complete=false`, `census_sha256=null`, and
`capacity_exclusion_authorized=false`.  Its empty observed histogram and zero
initialized survivor fields are not an `h=8` exclusion.  Plan 10 launched no
`h=8` full-mask solver and constructed zero `h=8` words.

## 10. Independent read-only `apoly` controls

The existing environment from
`/home/ogi/github/poly_complex/SETUP.md` was used without modifying that
repository or its environment:

```text
/home/ogi/miniforge3/bin/conda run --no-capture-output -n apoly \
  python plan10_apoly_check.py
```

The checked report used NetworkX 3.6.1 and SymPy 1.14.0.  NetworkX found the
same three completions of the matching control on RHS cells
`(261,369,459)`; the project control used 200 transitions.  SymPy
independently obtained
`rank(A)=45` and `rank([A|b])=46` for the 717-by-56 coefficient control with
completion partition `7+6` and 21 ratio variables.

The report also confirms:

```text
neighbor repository writes       false
core-solver dependency added      false
h=8 full-mask work started        false
```

This is an independent matching and exact-arithmetic backend over literal
project-compiled controls, not an independent dictionary compiler and not a
real `J.1m_7` coefficient attempt.

## 11. Replay surface and theorem boundaries

The inexpensive frozen reports are available through:

```text
python u3_plan10.py status
python u3_plan10.py manifest
python u3_plan10.py buffers
python u3_plan10.py coefficients
python u3_plan10.py h8-inventory
python u3_plan10.py report
```

The bounded coordinator check passed, and the focused Plan-10 suite passed
with only its declared extended-producer skips.  The separate read-only
`apoly` command above also passed.  Neither check reran or claimed to rerun the
completed all-root campaign or the frozen `h=8` producer.

`status` and the frozen inventory commands do not pretend to rerun an
all-root producer.  The literal campaign machinery retains half-open
six-core intervals, atomic commit at one complete core ordinal, exact
completed-segment digests, and first-unvisited frontiers.  Strict decoders
reject malformed root associations, gaps, overlaps, and reordered
combinations.  In this completed campaign every representative row is
terminal.

The exact conclusions are only:

1. the frozen fixed-anchor `J.1m_7` GF(2) support family is empty;
2. its first empty structural gate is one-buffer alignment;
3. zero real coefficient attempts followed from that empty support locus;
4. the two projected `h=8` modes and their profile populations are counted
   exactly; and
5. the stated `h=8` capacity ceilings are necessary inequalities only.

They do not establish a rank-23 lower bound, general rational UNSAT, an
`h=8` support result, an `h=8` capacity exclusion, a junction or leakage
result, a transformed-root result, or a molecule-generation theorem.  A
projected population is neither a support count nor an existence probability.

## 12. What Plan 10 learned

1. **Residual proximity is real but insufficient.**  Unlike Plan 9, the
   threshold-12 layer is nonempty on most roots.  The obstruction moved one
   precise level downstream.
2. **The missing mechanism is geometric alignment.**  Every possible near
   core has weight 12 and therefore demands full containment of a seven-cell
   `222` buffer.  The zero result occurs before flexible-domain geometry.
3. **Plan 9's minimum spectrum is Plan 10's exact near-band coordinate.**
   The normalized coefficient `[t^6s^0]P_R/25^7` counts all and only the near
   cores, and is positive exactly when `min_nu222=0`.  Future full-mask joins
   should preserve this spectrum grading.
4. **The full population polynomial is a compiler oracle, not a search
   schedule.**  The exact 9.24-quadrillion pair identity validates goal and
   multiplicity accounting, while residual pruning and subset indexing avoid
   scanning it.
5. **Transport can shrink execution without weakening coverage.**  Complete
   leader rows and literal root arrows justify expanded mathematical counts;
   keeping execution counters untransported preserves honest cost data.
6. **Coefficient machinery should remain downstream of support.**  The
   correct number of real attempts was zero.  An unsupported affine control
   stayed a control rather than becoming a scientific negative.
7. **The two `h=8` mechanisms are quantitatively and structurally different.**
   Their projected populations, special roles, and capacity ceilings must
   remain separate.

## 13. The one next scope: `prefer_two_buffer_h8`

The next implementation scope should solve only the fixed-anchor two-buffer
`h=8` lane:

```text
7 anchor + 3 seeds + 6 one-port nonlinear
         + 2 distinct-goal zero-port buffers + 5 flexible = 23.
```

It should first complete the six-core residual census through weight 18,
then join unordered unused-goal buffer pairs to literal residuals by complete
mask XOR and the `3+3`, `3+7`, and `7+7` capacity bands, and only then run the
five-domain parity solver, 729-bit replay, and support-gated coefficient
router.  The join must exploit profile/size/goal/mask indices; the
14,246,757,470,904,831,744 projected population is a workload oracle and
cannot be the enumeration schedule.

This recommendation is based on structural adjacency: every Plan-10 near core
missed one correctly aligned buffer, so a second zero-port buffer is the
minimal new cancellation resource, and its exact profile-refined projection
is nonempty.  The 24,310-fold population ratio is solely a warning that the
next scope needs a tailored join backend; it is not selection evidence and
does not make the two-buffer family more likely to contain an algorithm.  The
repeated-port mode, junctions, leakage, and `h>8` remain outside this single
next scope.  That scope should stop once
the exact two-buffer attrition ledger reveals whether the next decisive layer
is residual capacity, pair alignment, flexible absorption, GF(2) support, or
rational lifting.
