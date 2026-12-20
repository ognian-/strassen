# Campaign XXIV · Changing the first projection

20 December 2026 · [Campaign](campaign24.md) · [Earlier projection argument](campaign23_matrix.md#why-these-projections-work) · [Population ledger](../artifacts/campaign24/ledger.json) · [Tests](../test_composition24.py)

**The new tests exclude 217 rank-eight and 3,455 rank-nine windows.** These are labelled selections of fifteen products from the same thirteen hosts. Each exclusion rules out a replacement by at most fourteen products over the binary field. The rank labels describe the largest cut dimension in these populations. A surviving window still needs a compatible lift before any replacement can be claimed.

## Two spanning tests

[Search](twentyfour/matrix.cpp) · [Inner span](twentythree/forced.h) · [Original projection rules](twentythree/branches.h) · [No forced direction](twentyfour/outer.cpp)

A product in a contraction space can be included in a basis of a rank-one cover of that space by exchange. Quotienting by either factor of this product saves at least one summand. This justifies picking a **forced** direction in the current quotient. It does not assert that every decomposition uses that literal product.

In contrast, an arbitrary direction need only admit the saving if it belongs to a proposed decomposition. Project the factors back to the active spaces. On each leg they span. Thus the directions passing a necessary test after quotienting must span that leg. A vector already in the span of passing vectors may be skipped. A failure has a short certificate consisting of a nonzero functional on the active space such that **every** direction where it takes value one fails.

After a forced direction, apply the spanning test on the same leg with budget twelve in each second quotient. Both other legs can still give large cuts. Retain every direct cover. Otherwise, at an eight-dimensional cut try the inner test on its two sides with budget eleven. A rank drop or an inconclusive small-slack predicate keeps the inner direction available. A deficient inner span suffices to discard an outer direction. Stop on a full outer span or exhaust the active space. Replay every original mask with a planted fourteen-product cover.

## Rank eight

[Different leg](../artifacts/campaign24/matrix.json) · [Unforced set](../artifacts/campaign24/outer.json) · [All code permutations](../artifacts/campaign23/representatives.json)

The 1,325 earlier survivors consist of 346 representatives that passed the earlier forced test, 664 without a forced first direction and 315 copies. On the first group pick the first available forced leg different from XXIII's. The code checks the change against the archived address and never imposes a visit limit on this continuation.

On the second group take the smallest active leg and try an arbitrary first direction, preferring original factors. If the projected cover exceeds thirteen try every forced second quotient until an inner span fails. Otherwise retain that first direction. All 664 cases reach a full span. In 8,627 first-direction visits there are 5,586 requiring at least one forced test. The 5,297 stored independent passing vectors allow a subsequent test to start from the surviving choices. They give no proof of simultaneous realization.

| Input | Pair visits | Indexed directions | Extensions | Planted work | Direct exclusions |
|---|---:|---:|---:|---:|---:|
| Different first leg | 19,861 | 1,518,029 | 36,704,896 | 2,335 pairs | 169 |
| Unforced first direction | 10,635 | 321,497 | 7,839,865 | 5,532 first directions | 0 |

For a transfer apply the saved permutation of fifteen products and the leg permutation. Recompute all three complete binary row codes on the destination. Equality gives a basis change on each active space. No transfer uses equality of just a rank or weight distribution. The [join](twentyfour/ledger.py) checks every copy, records source and destination for each transferred exclusion and uses the inherited sensitive and automatic flags.

| Status | Sensitive | Automatic | Total |
|---|---:|---:|---:|
| Direct | 17 | 152 | 169 |
| Transferred | 4 | 44 | 48 |
| Open | 223 | 885 | 1,108 |

The cumulative total is 1,449 exclusions out of 2,557. The remaining queue contains 177 forced representatives, 664 unforced representatives and 267 copies.

## Rank nine

[Sampling](twentyfour/nine.py) · [Primary](../artifacts/campaign24/nine.json) · [Lower pairs](../artifacts/campaign24/lower.json) · [Forced pairs](../artifacts/campaign24/forced.json) · [Continuation](../artifacts/campaign24/revisit.json)

Reproduce the XX shuffle, check the population and the 128, 192 and 256 prefixes in their original order, and take at most 64 new masks per host and rank triple through 320. This supplies 3,272 fresh windows. The old primary test rejects 1,239 at code 2, 26 at 6 and twelve at 8. Among 1,995 survivors scan 13,024 lower pairs with 6,017 direct covers at twelve. Continue the small-slack tests with the old quotas, leaving unexamined branches open. They exclude 300 at rank eight and budget eleven, 223 at seven and ten and one at eight and ten.

On the 929 remaining fresh windows having a nontrivial lower pair, the forced span excludes 776. The [path checker](twentythree/replay.cpp) revalidates the 524 lower and 776 forced rejections, including all directions on the failed inner side. It finds 93,026 rejected directions in the latter checks. [Replay records](../artifacts/campaign24/replay.json)

For each of the 153 fresh and 1,398 older eligible survivors, select the first forced direction which exposes a second forced projection with no rank-nine cut and no immediate cover at twelve. **Keep the first projection** and run the entire same-leg test instead of fixing that particular second projection. This took 133,282 pair visits, 18,790,183 indexed direction tests and 226,468,977 extensions, with another 6,087 pair visits on planted controls.

| Population | Entering | Primary | Lower | Forced | Same leg | Open here |
|---|---:|---:|---:|---:|---:|---:|
| Fresh | 3,272 | 1,277 | 524 | 776 | 96 | 599 |
| Earlier sampled survivors | 4,115 | 0 | 0 | 0 | 782 | 3,333 |

Rebuilding the last stored pair of each fresh primary scan gives 104 covers of length eleven and 588 of length twelve. None contradicts a rejection of that projected tensor. The ledger contains actual completed products on all thirteen hosts. Join each rejection on host and original mask. The stages are disjoint, and the 3,932 surviving sample addresses are stored separately. Subtracting the 3,455 new exclusions from 5,928,150 gives **5,924,695 still open** across the original population. No sample rate is used to classify unvisited windows.

## Unindexed verification

[Driver](twentyfour/check.py) · [Predicate replay](twentythree/span_check.cpp) · [Results](../artifacts/campaign24/check.json) · [Timings](../artifacts/campaign24/check-seconds.json)

Reconstruct the first forced direction from the original tensor. Check independence, membership and annihilation for the stored passing vectors. On a claimed failure verify each outside direction directly. For every candidate find a failing inner span from scratch without using the fast plane index. This second implementation shares the underlying small-slack cover predicates and earlier catalogue. It can choose different inner failures.

| Panel | Masks checked | Failed spans | Outside directions checked | Unindexed inner trials |
|---|---:|---:|---:|---:|
| Rank eight | 346 | 169 | 10,816 | 1,051,536 |
| Rank nine | 1,551 | 878 | 70,304 | 8,274,866 |

All outside branches failed. Rank-eight certificates each have 64 outside directions. For rank nine the histogram is 141 with 32, 446 with 64 and 291 with 128. The rank-nine indexed continuation took about 2,670 wall seconds. Independent verification of both panels took about 1,171 seconds in two runs. Times depend on concurrency and compilation.
