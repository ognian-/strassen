# Campaign XXVIII · Changing two directions

[Register](campaign28.md) · [XXVII projection and lift model](campaign27_matrix.md) · [Frozen choices](twentyeight/protocol.md) · [Ledger](../artifacts/campaign28/ledger.json)

The question concerns a **labelled fifteen-product binary window**. A replacement must have at most fourteen products and match the original tensor in all coordinates. Changing the basis of a necessary projection test rescued nine examples. Changing the expression of a quotient gave no such lift. These results have different implications for the census.

## Forced rank eight

Start from the 121 representatives with a forced direction. XXVII retained 139 tested bases on 103 representatives after the three- and four-direction screens. For each of the remaining 18, project out the forced term, keep five of the seven native basis vectors on the residual leg and replace the other two. Write the mask of the deleted pair as $D$. Try every unordered pair $x,y$ of nonzero nonunit seven-bit vectors. The two restrictions to $D$ must be nonzero and distinct. This is precisely independence modulo the five retained directions. The three nonzero restriction classes have sizes 31, 31 and 32. Hence each host has $21(31^2+2\cdot31\cdot32)=61{,}845$ trials.

[Enumerate bases](twentyeight/replace.cpp) · [Survivors](../artifacts/campaign28/matrix.json) · [Independent replay in physical coordinates](twentyeight/retained.py)

For a subset of size $j$ the vectors must be supplied by distinct terms on that leg. Eliminate their span and test allowance $13-j$. Cache by the entire subspace, updating the other vectors at each projection. A failure at any subset kills that candidate. The last two tests include the inherited rank and cover preconditions.

| Largest subset tested | Remaining bases | Distinct newly tested subspaces at that size | Rejecting subspaces |
|---:|---:|---:|---:|
| 0 | 1,113,210 | | |
| 1 | 2,392 | 2,286 | 2,064 |
| 2 | 810 | 778 | 69 |
| 3 | 578 | 1,365 | 20 |
| 4 | 578 | 1,528 | 0 |

**Nine** representatives supply all 578 survivors. The [replay](../artifacts/campaign28/retained.json) expands both binary combinations, retains five actual directions, and runs the older checker on each complete basis. In particular, failure of all previously tried bases on those nine would have given the wrong conclusion about this new set of candidates. Nine representatives still lack a passing tested basis. Replacing three directions is a natural next test.

## Unforced rank eight

[Generate extensions](twentyeight/outer.py) · [Compatibility](twentyeight/outer.cpp) · [Physical conflict replay](twentyeight/check.py) · [Counts](../artifacts/campaign28/check.json)

Keep the old maximum compatible set on each of 664 representatives. On 446 of them take a second maximizer as well. A direct exchange is tried first, then a constrained enumeration at the same cardinality. For each omitted direction take its sum with every other native direction on that leg. Collapse identical proposed extensions of the same set. The earlier moves are included and their decisions agree.

The new vector must be outside the retained span on its leg. A failed two-leg projection forces the two tested directions to occur in the same product. Take the transitive closure of these requirements, rejecting as soon as one component uses two directions on the same leg. Positive answers here mean that this graph test still allows a supplier assignment.

Across **63,608** extensions, **248** pass on **156** representatives, including the previous 16 passes. The screen makes 105,942 pair queries, 98,549 fresh within their host. The independent replay reconstructs the actual extension, rebuilds the incompatibility components from the recorded edges and retests 93,702 distinct failed projections using the earlier span verifier. The 100,580 recorded occurrences reduce to 93,340 tests of 127 directions and 362 of 63, or 11,876,986 directions in total. Repeated uses of the same physical pair can serve different maximizers.

The [join](twentyeight/ledger.py) checks every copy by a permutation of the fifteen slots and all three row codes. There is no new basis-independent exclusion at rank eight. The 1,514 prior exclusions stand and **1,043** addresses remain open, 821 automatic and 222 sensitive under the existing classification.

## Rank nine

[Sampling](twentyeight/nine.py) · [Lower pairs](../artifacts/campaign28/lower.json) · [Forced directions](../artifacts/campaign28/forced.json) · [Replay](../artifacts/campaign28/replay.json) · [Outside points](../artifacts/campaign28/outside.json)

Extend the original nested shuffle from 512 to 576 per host and rank triple, stopping at exhaustion. Recheck the old prefix. Of the 3,177 fresh addresses, the primary test rejects 1,180 by code 2, 35 by code 6 and 17 by code 8. The lower test rejects 522 of 1,945, and the forced test rejects 707 of its 866 eligible addresses. Replay all 1,229 lower and forced failures.

For eligible survivors use [one further direction](twentyeight/revisit.py) after skipping all previously used directions on the address. Of 436 requests, 183 exhaust the list. Of the remaining 253, 98 span and 155 separate. The independent outside test checks 41,923 directions and accounts for 13,952 outside points across the separating cases. The count on each of these is half the ambient space including zero, as required by a single separating functional.

| Disjoint source | Additional exclusions |
|---|---:|
| Primary | 1,232 |
| Lower | 522 |
| Forced | 707 |
| Further direction on fresh addresses | 106 |
| Further direction on older addresses | 49 |
| **Total** | **2,616** |

Join by host and original mask. The sampled open population is $5{,}211+3{,}177-2{,}616=5{,}772$. **5,913,566** remain open overall. The larger sampled queue is compatible with a smaller overall queue.

## Two successive binary changes of product basis

[First change](twentyeight/resplit.py) · [Shortened expressions](../artifacts/campaign28/shorter.json) · [Second change](twentyeight/double.py) · [Lift outcomes](../artifacts/campaign28/double.json)

Extend the earlier 4,695 saved quotient expressions by 1,527. The first-change bank grows from 32,199 to **42,340** trials. The 3,656 replacements shortened by the deterministic completion rule give **1,828** further trials after deduplication, including the earlier 1,379. None lifts.

Suppress the common factor of two products sharing exactly one factor. In the other two legs use
$$
a b^T+c d^T=(a+c)b^T+c(d+b)^T
$$
over the binary field. Try both orientations. From every first change try every legally oriented second change, including changes reusing one or both slots. Keep both the raw result and its deterministic completion. Deduplicate unordered lists with multiplicity within the same quotient address, removing the original and the previously available single changes and their completions. Preserve a generating sequence, recompute the quotient tensor, and run the [same residual lift test](twentyeight/resplit.cpp). A proposed hit must also pass the original tensor comparison.

| Initial length | New expressions | Of which shorter |
|---:|---:|---:|
| 11 | 3,885 | 0 |
| 12 | 36,447 | 508 |
| 13 | 77,853 | 6,142 |
| 14 | 26,160 | 5,142 |
| **Total** | **144,345** | **11,792** |

Of the new expressions, 61,538 use overlapping slot pairs. None shortens below eleven and **none lifts to fourteen**. This excludes the tested expressions with the specified quotient and reconstruction rule. The global ledger only uses the separate window exclusions above. A next test is to compare residual subspaces across changes, keep distinct residuals even at identical lengths and expand a third change from the shortest examples.
