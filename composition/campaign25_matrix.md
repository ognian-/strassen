# Exhausting the remaining first directions

20 December 2026 · [Campaign XXV](campaign25.md) · [Projection argument](campaign23_matrix.md#why-these-projections-work) · [Previous populations](campaign24_matrix.md) · [Current ledger](../artifacts/campaign25/ledger.json)

**65 additional rank-eight windows and 3,056 rank-nine windows are excluded.** These are labelled selections of fifteen products from the same thirteen hosts. Exclusion rules out a replacement with at most fourteen products over the binary field. The rank label is the largest cut dimension. A passing projection alone does not produce a replacement.

## Same-leg continuations

[Selection](twentyfive/matrix.py) · [Kernel](twentyfive/matrix.cpp) · [Forced rank-eight records](../artifacts/campaign25/matrix.json) · [Rank-nine records](../artifacts/campaign25/revisit.json)

Use the [two spanning tests](campaign24_matrix.md#two-spanning-tests). Rank-one cover exchange permits a forced quotient on a factor of a product in a contraction space. An arbitrary candidate for the next projection earns that saving only if it can occur in a decomposition. Surviving candidates on that leg must span the active factor space. After the first quotient test every direction outside the span already accepted, starting with original factors. For each try the inner obstruction in the second quotient, allowing both opposite cuts. Failure to span produces a functional killing the accepted span but nonzero on the active space. The failed half-space must then be independently checked. This argument uses a necessary condition at each level. It allows unrelated covers at different surviving directions.

| Population | First projections | Inner pairs | Indexed visits | Extensions | Planted pair work |
|---|---:|---:|---:|---:|---:|
| Eight | 92 | 6,228 | 551,627 | 9,766,774 | 1,237 |
| Nine | 827 | 77,727 | 10,311,262 | 131,451,089 | 6,276 |

Each representative also receives the inherited positive plant. Where it has a forced direction, the test must let it through. An empty set of unused projections is recorded separately.

## Rank eight

Discard the two forced choices already tried on each of 177 representatives. Of these, 109 have none left. Forty-four fail at the first new projection, twelve at the second, and twelve pass both. For transfers [the join](twentyfive/ledger.py) re-encodes each window, applies the saved permutation of fifteen products and the leg permutation and checks equality of **all three** complete row codes. Nine more addresses follow by transport.

On the other 664 representatives [test both remaining outer legs](twentyfive/outer.py). This uses 15,939 first-direction visits, 9,120 exposing forced tests, 24,008 pairs, 509,994 indexed visits and 12,987,254 extensions. All 1,328 tests return spanning sets. Thus every outer leg has now passed when tested separately. The [outer records](../artifacts/campaign25/outer.json) retain the actual directions for a future simultaneous test.

| Status | Sensitive | Automatic | Total |
|---|---:|---:|---:|
| Direct exclusions | 1 | 55 | 56 |
| Transferred | 0 | 9 | 9 |
| Open | 222 | 821 | 1,043 |

The cumulative total is 1,514 excluded out of 2,557. The remaining queue contains 121 forced representatives with no unused forced directions, 664 unforced representatives and 258 transported copies. A further pass on a single unused first leg would be empty.

## Rank nine

[Sampling](twentyfive/nine.py) · [Primary](../artifacts/campaign25/nine.json) · [Lower pairs](../artifacts/campaign25/lower.json) · [Forced span](../artifacts/campaign25/forced.json) · [Replay](../artifacts/campaign25/replay.json)

Reproduce the fixed shuffle through 384 positions per host and rank triple, checking each earlier prefix through 320, respecting strata already exhausted. Of 3,264 fresh addresses, 1,222 fail primary code 2, 36 code 6 and 18 code 8. On the remaining 1,988, the lower scan visits 12,555 pairs with 5,938 direct covers at twelve. It excludes 526 addresses. As before, limits on the small-slack test leave unevaluated branches open. Among the 913 fresh survivors with nontrivial lower pairs the forced stage excludes 759. Replay all 1,285 failed paths from these two stages.

For the 154 fresh and 673 older eligible survivors choose a forced first projection. For older cases discard the prior direction first. Prefer exposure of a second forced quotient below rank nine without a direct cover at twelve, then a different first leg. Use sorted order on ties. The [continuation](twentyfive/revisit.py) tests the first projection against the full same-leg span. This excludes 103 fresh and 392 older addresses. Among older cases 671 change legs. The two which change direction on the same leg both fail. Across both groups 447 first choices expose a nontrivial lower pair, of which 244 fail the continuation. Another 251 fail outside that class.

The [join](../artifacts/campaign25/ledger.json) deduplicates all stages by original host and mask. On every primary record carrying a concrete path the checker projects again and counts the actual completed rows. It finds 111 paths of size eleven and 570 of size twelve, with none of those addresses eliminated by the primary test. These are compatible quotient covers only. The queue retains 4,140 sampled open addresses and the full population still has **5,921,639** open. No sample fraction has been extrapolated.

## Independent replay

[Driver](twentyfive/check.py) · [Fresh inner search](twentythree/span_check.cpp) · [Outer verifier](twentyfive/independent.cpp) · [All checks](../artifacts/campaign25/check.json) · [Times](../artifacts/campaign25/check-seconds.json)

Reconstruct the projected active spaces and each separating functional, checking every recorded accepted vector. On each direction outside a separating kernel find an inner obstruction from scratch without using the plane index. For a passing record the verifier checks that the listed directions span. It does not certify liftability of these candidates. Match by host, original mask, failure flag and multiplicity, since several projections can share a mask.

| Population | Passing or separating systems | Outside directions rechecked | Fresh trials |
|---|---:|---:|---:|
| Eight | 92 | 3,584 | 334,182 |
| Nine | 827 | 40,608 | 5,311,820 |
| Unforced outer | 1,328 | 0 | 0 |

All 44,192 required directions were independently rejected. The separate path and span verifiers exercise different stages. The latter took about 1,099 seconds here.
