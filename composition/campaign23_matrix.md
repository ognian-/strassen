# Campaign XXIII · Projecting a fifteen-product window twice

20 December 2026 · [Campaign](campaign23.md) · [XXII populations](campaign22_geometry.md#fifteen-slot-matrix-windows) · [Selection rules](twentythree/protocol.md) · [Combined ledger](../artifacts/campaign23/ledger.json) · [Tests](../test_composition23.py)

A window chooses fifteen of the twenty-three labelled products on one of thirteen hosts. An exclusion rules out a replacement of those products by at most fourteen **over the binary field**. The two populations are separate. A survivor has passed necessary conditions only. A cheap cover of a projection may be incompatible with the terms needed to lift it.

## Why these projections work

[Projection and cover checks](twentythree/branches.h) · [Inner span](twentythree/forced.h) · [Indexed test](eighteen/matrix.cpp) · [Catalogue](eleven/cover.cpp) · [Small slack](nine/windows.cpp)

A cut is the space of matrices obtained by contracting one leg. A tensor of rank at most $b$ has each cut contained in the span of at most $b$ independent rank-one matrices. Conversely such a cover of one cut permits a decomposition by taking the coefficients of each slice.

* **Forced projection.** If the cut itself contains $x\otimes y\ne0$, include it in a basis of a covering span, extending it by products from the cover. Quotienting by $x$ on its leg, or $y$ on its leg, now costs at most $b-1$. Either quotient can disprove the original budget. These arguments can use different covering bases at different steps.
* **Spanning test.** Project any proposed decomposition to the three active spaces first. Its factors must span each active leg. Quotienting by one such factor saves a term. Thus on any chosen side, all directions passing a necessary test at $b-1$ must span. A direction already in the span of passing directions can be skipped. Quotas always leave untested cases open.
* **Direct control.** Remove zero products and repeatedly merge terms equal on two legs by adding the third factors. Verify equality of all nine ordered slices. Reaching the budget ends a branch successfully. For a planted fourteen-product solution remove the last term and split the preceding one along the first leg. This keeps the fifteen input addresses. Every new nested search checks these controls.

The improvement over XXII comes **after two projections**, at budget twelve. Use each remaining rank-eight cut even when it contains products. Quotient by a candidate direction $v$ on a factor leg. If the cut loses dimension, retain $v$ for free. This happens precisely when the original cut contains a product with that factor, by the kernel of the quotient map. Otherwise ask whether the projected eight-dimensional cut can be covered at budget eleven.

In an independent cover of length $l$ from eight to eleven, the covering products have at most $2^{l-8}-1$ nonzero classes modulo the cut. For each such class keep one base and subtract it from every other member. These differences and the products of class zero are independent in the cut. Their ranks are at most two and there are at least
$$
l-(2^{l-8}-1)\ \ge\ 4
$$
of them. If internal products already span four dimensions we can pass this test. Otherwise some rank-two difference outside their span must occur. Enumerate its decompositions into two rank-one matrices and adjoin one representative from the corresponding class. This increases the cut dimension to nine, leaving two slots of slack. Failure of the necessary cover test for every feasible class rejects $v$. The fast implementation indexes rank-three and rank-four matrices by the directions where a rank can drop. A failed span on just one side suffices.

## Rank eight

[Codes](../artifacts/campaign23/representatives.json) · [Bounded run](../artifacts/campaign23/matrix.json) · [Uncapped different legs](../artifacts/campaign23/uncapped.json) · [Forced pairs](../artifacts/campaign23/forced.json) · [Same leg](../artifacts/campaign23/continue_span.json)

Keep the 31 prior exclusions, including all sixteen Laderman windows. Of the 2,526 open windows, 416 were sensitive to the old test for cuts without products and 2,110 automatically survived even its strongest possible version. These flags describe a search on a presentation.

To [compare presentations](twentythree/representatives.py), form the row space of each leg's $9\times15$ matrix. Require equality of all three binary codes after one common slot permutation and a permutation of legs. The corresponding column relations then coincide, giving invertible maps between the respective spans. Extend each to ambient bases. This transfers an exclusion in either direction. Weight profiles only filter comparisons. The earlier exclusions occupy twelve classes. The 416 give 337 representatives and 79 copies, with nineteen further automatic copies. The other automatic windows give 1,599 representatives and 492 copies.

1. The [bounded search](twentythree/matrix.cpp) tried forced choices and spanning directions on all 2,557 inputs. Allow 192 pair visits and up to twelve further forced choices per lower node at each of two depths. No whole window failed this test.
2. [Remove the old cutoff](twentythree/uncapped.py) on the first twelve sensitive representatives by XXII visits to cuts without products, then mask and host. Also take the first four representatives with automatic copies. Twelve plus three fail with the original two different legs. Three of these fifteen also fail at the next step.
3. [Exhaust the forced pairs](twentythree/forced.cpp) until the first failure, identifying identical ordered slice tensors within each window. Use the stronger inner span above. This rules out 55 sensitive and 289 automatic windows.
4. [Project twice on the same leg](twentythree/continue_span.cpp). Among remaining representatives with a forced first choice take the first such leg and direction in sorted order. Demand a spanning set of second directions on that leg. This leaves both other legs available for rank-eight cuts at twelve. Use the full inner span with no visit limit. A pilot of 32 representatives per group rejected 21 and 13. Extend to **all 1,001** eligible representatives, 115 sensitive and 886 automatic. Check the original pilot rows against this larger run. The archive gives mask, exclusion bit, first leg and direction, an outer annihilator, pair visits, indexed directions, extensions, planted visits and the independent passing directions.


The same-leg run visited 77,671 pairs, tested 6,985,145 indexed directions and tried 150,010,363 extensions. The 655 failures split as 89 sensitive and 566 automatic. On the other 346 inputs the retained directions span. Other first projections remain available for future tests.

| Contribution | Sensitive | Automatic | Total |
|---|---:|---:|---:|
| Uncapped different legs | 15 | 0 | 15 |
| Forced pairs | 55 | 289 | 344 |
| Same leg | 89 | 566 | 655 |
| Subtract overlap | −3 | 0 | −3 |
| Additional code transfers | 16 | 174 | 190 |
| **New exclusions** | **172** | **1,029** | **1,201** |
| Still open | 244 | 1,081 | 1,325 |

[Join by host and slot mask](twentythree/ledger.py) before counting. For each additional code transfer the ledger records the class, the actual excluded source and the destination. Across XXII and XXIII the total on the 2,557 inputs is 1,232 exclusions.

The ledger's `representatives8` field directly indexes the code archive. There are 1,010 open representatives. Among them 346 passed the same-leg test on their first forced choice, including 26 sensitive and 320 automatic. Another 664 have no initial forced direction, including 166 sensitive and 498 automatic. Together with 315 copies these exhaust the open population.

## Rank nine

[Sampling](twentythree/nine.py) · [Fresh addresses](../artifacts/campaign23/nine.json) · [Lower pairs](../artifacts/campaign23/lower.json) · [Earlier survivors](../artifacts/campaign23/backfill.json) · [Direct completions](../artifacts/campaign23/ledger.json)

Reproduce the XX shuffle and check both earlier prefixes. Take up to 64 untouched masks after 192 per host and rank triple ending in nine. Among 3,373 fresh windows the original pair screen gives 1,243 failures at [code 2](twenty/projection.h), 27 at 6 and thirteen at 8. This leaves 2,090 fresh survivors. On the 7,425 earlier survivors retain the original addresses and skip the completed primary test.

[Scan every distinct forced pair](twentythree/lower.cpp) until a failure. First take the projected tensors with **no remaining rank-nine cut**. Check direct covers at twelve. If needed, take up to twelve further forced choices at each of the next two depths and test cuts with at most three slots of slack. The counts at these nodes include every distinct pair visited before stopping.

| Population | Lower pairs | Direct covers | Excluded at rank 8, budget 11 | At 7, 10 | At 8, 10 |
|---|---:|---:|---:|---:|---:|
| Fresh | 13,722 | 6,540 | 296 | 189 | 1 |
| Earlier | 48,491 | 22,317 | 873 | 619 | 4 |

For the 4,816 remaining windows with at least one such lower pair lacking an immediate cover, use the new inner span on **all** forced pairs. Even a pair with a rank-nine cut may have a useful rank-eight cut on another leg. The stages are disjoint by construction.

| Population | Primary exclusions | Lower cuts | Forced span | New exclusions | Open in this panel |
|---|---:|---:|---:|---:|---:|
| Fresh | 1,283 | 486 | 798 | 2,567 | 806 |
| Earlier | 0 | 1,496 | 2,620 | 4,116 | 3,309 |

Rebuilding the last stored pair of each fresh primary search independently in Python yields 97 direct covers of length eleven and 631 of length twelve. None contradicts a rejection at that address. The ledger contains literal products for example completions and all 4,115 sampled survivors by host under `sampled_open9`. Across the two samples we exclude **6,683** of the previous 5,934,833, leaving **5,928,150**. No rate from these samples is extrapolated.

## Replay

[Forced and lower paths](twentythree/replay.cpp) · [Results](../artifacts/campaign23/replay.json) · [Outer annihilators](twentythree/span_check.cpp) · [Checks](../artifacts/campaign23/span_check.json)

Reconstruct each host and mask. At every forced step verify that an internal product supplies the selected direction in the current tensor. For the 1,982 lower-cut rejections reproduce the final rank and budget. For the 3,762 forced-span rejections recompute **all directions** on the failed side without the plane index. Retain every rank drop and every projection passing the unindexed cover test. This rejects 410,562 projected directions in total. For each failed span find a functional vanishing on the retained vectors and nonzero on the active space.

A same-leg failure has two levels of spanning conditions. Check the first direction, the independence and membership of the stored survivors and the outer functional. Exactly half the full active space lies outside its kernel. It suffices to refute all of those directions, regardless of how the original search classified the others. Rebuild the projected tensor for each outside direction, seek a rank-eight cut on either remaining leg and test its sides afresh. Stop that branch only on an inner failure. This independent search shares the small-slack cover predicates. The original catalogue and necessary conditions are mathematical dependencies of both implementations.

The [unindexed run](../artifacts/campaign23/span_check-seconds.json) took about 479 seconds. It checked the outer data on all 1,001 inputs. Each of the 655 exclusions required 64 directions outside its hyperplane. All **41,920** such directions failed, using 3,149,268 inner direction tests. The rows give mask, nonzero active directions, outside directions, branches checked and inner tests.
