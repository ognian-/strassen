# Correcting a loss without a date

[Individual repair](campaign57_erased.md) · [Test family](fiftyseven/_coverage.py) · [Physical search](fiftyseven/_insure.cpp) · [Replay](fiftyseven/insured.py) · [Prices and words](../artifacts/campaign57/insured.json)

Run any shortest rational trip on the sixteen-site line at cap thirteen. If the date of the fault is supplied now, five further swaps suffice for every original loss and at least one such loss requires five. A **single suffix chosen before learning the date** costs seven or eight.

| Terminal order, in [lexicographic order](../artifacts/campaign57/erased.json) starting at one | Number of original trips | Unknown loss on the prefix | Unknown loss anywhere |
|---|---:|---:|---:|
| 3 and 12 | 384 | 8 | 8 |
| Other twelve | 2,304 | 7 | 7 |

For order 1 the suffix $10,14,11,13,12,11,4$ works. For order 3 use $2,4,3,5,4,13,3,11$. The two exceptional terminal orders are reflections of one another. All these observations can be kept and the erasure location supplied to the decoder afterwards. Prices count elementary swaps. The original signed observations agree as a multiset up to signs, so the different bills come from future physical access.

## A quotient becomes a set of obligations

Use $C,p,J,z$ as in the [index-two calculation](campaign57_erased.md). The gcd conditions there test one integer coordinate per lost row. For each coordinate take its largest available absolute value $M$, measured over **all** half-windows. To force a gcd of one it suffices to hit a nonzero value modulo each prime through $\max(2,M)$. If a nonzero gcd exceeds one, it has a divisor in this range. The prime two test excludes the all-zero list. For each binary plane require nonzero values somewhere on each of $p,q,q+p$ where $q=z_i/2$. Exactly these tests exclude every proper subspace. The parity condition also handles a lost blank.

This yields 103 demands, reduced to 86 by dropping repeated conditions and those whose sets of acceptable rows contain a more restrictive set. The implication is checked on the full supplied alphabet. For a suffix to protect against a loss among its own answers too, at least **two** of the added rows must have parity one. This is necessary and sufficient since in that case the original index-two record survives intact. Both optima in the table are witnessed by the same words. Each of the two eight-step witnesses has exactly two odd answers, and the twelve seven-step witnesses have three apiece.

A swap supplies all the tests passed by its changed row simultaneously. Search the actual line with the current order, missing tests and remaining parity requirement. As in the [return proof](campaign57_closing.md), disjoint edges on distinct gates may commute as long as every intermediate order respects the cap. This preserves even the number of repeated odd readings. The verifier excludes six, and seven when needed, before accepting an upper word. An independent breadth-first search on the first two orders retains states with a superset of paid tests, at least as many odd hits and no greater depth at the same order. At six steps even the best of these still lacks a test. Every winning suffix is checked again by the original quotient formula.

Here a coverage state is exact for integral recovery after one loss on this fixed history. Keeping just the current rank or just the current defect from the undamaged pivot matrix loses the obligations attached to each possible deletion. Keeping the original dates themselves becomes unnecessary once the family of remaining tests is known.
