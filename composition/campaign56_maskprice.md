# Why cut 33 prices the two sides

[Original law](campaign55_cutdist.md) · [Predictions](fiftysix/strips_plan.md) · [Verifier](fiftysix/maskprice.py) · [Counts and routes](../artifacts/campaign56/maskprice.json) · [Direct joint search](../test_composition56_maskprice.py)

At reserve one, **six immovable cuts** separate the initial disagreement from the paid obstruction on program 1874, capacity 12, draw 8. This gives a local proof on 18 and 7 suffixes. Raising the fee of label 5 by one preserves the law on a new set of 9,265,320 starts. Raising either fee named at the marker instead removes the need to pay. If payment on one prescribed side is still required, even knowing both whole masks at cut 33 can fail to predict strict preference or the size of the difference.

## A separation rule

Use the [original interval edits and fees](campaign54_compiler.md), with cuts indexed from zero. Work within schedules reachable from some minimum-bill schedule on their own side under the stated reserve. Suppose cut \(k\) has an invariable mask on each such graph and these two masks are nested. No legal replacement on a path from any optimum crosses \(k\), since that would change its mask. Include \(k\) in the prefix bill, and charge the first suffix transition from the fixed mask.

For one side, all initial optimal schedules project to optimal pieces. A cheaper prefix or suffix could be spliced in with the same boundary. Thus each piece's excess is nonnegative. Every path projects to paths in the pieces with no increase of the reserve, and lengths add. Conversely, when every piece but one finishes at its optimum, first complete the zero-excess destinations one at a time. Then complete the paying piece. Unchanged pieces at their optima consume no reserve. This proves equality between minimum edits and the sum of the independent minimum lengths for each fixed distribution of destination excess, with the nested condition checked on each piece. In particular if optimal suffixes cannot nest, a unit of final excess must go to a suffix.

## A small terminal graph

Use suffix languages at budget one above optimum to compute the closure of each optimal language under one interval substitution at a time. This uses [the LIV recurrence](fiftyfour/_excess.py) with the actual remaining budget. The full side graphs have 948,353 and 328,610 schedules. The closures have 899,985 and 280,052. Only the latter matter. At each of cuts 27–32 every reachable schedule has absent mask
\[
  \{4,10,23,25,46\}\quad\text{or}\quad\{4,23,25,46\}
\]
respectively. We use \(k=32\). The prefix minima are 27 and 20 and the suffix minima are two and one. In the small graph we retain every reachable suffix and recompute prices from the fixed left mask. The verifier checks that every optimal prefix admits the same suffix language and all suffixes connect to each corresponding optimal suffix within the unit reserve.

* The first side has one optimal suffix among 18. The second has two among seven, differing only by 4 versus 14 at cut 33. At 34–35 label 14 is absent on the second side and present on the first, which prevents nesting.
* To pay on 12, from a second mask containing 4 replace 10 by 14 on the first side over 34–35. From the other second mask use 33–35. One edit is necessary and sufficient.
* To pay on 13, every viable second suffix has 4 at 33 and 45 at 34–35. Replacing 14 by 45 over 34–35 suffices if 4 is already at 33. Otherwise change 14 to 4 there first. Both different replacement labels are necessary. There are eight admissible suffix endpoint pairs paying on 12 and four paying on 13.

Let \(d\) minimize the number of prefix changes at reserve one to achieve nesting there at optimal bills. Then
\[
  d_{12}=d+1,\qquad d_{13}=d+1+\mathbf{1}_{14\text{ absent on 13 at cut }33}.
\]
This proof computes no table of paired starting schedules. The verifier also counts 82,728 pairs of nested optimal prefixes. Multiplying by the endpoint counts gives 661,824 and 330,912, agreeing with the [independent closure](campaign54_compiler.md). A direct product search on just the tails gives the same two prices.

## Varying one erasure fee

Raise label 5 by one. The new optimum counts are 2,070 and 4,476, and nested prefix pairs fall to 42,336. The six cut masks, suffixes, distances and formula remain exactly the same, confirming the forecast. Two full replays with the same first schedule give prices \((1,2)\) and \((1,1)\). Ranks start at zero in the mask-ordered optimal languages.

For each of the other fee changes the following two tests keep the second schedule fixed **and** use identical first masks at cut 33. Require one extra unit at the destination on the named side even though independent optima can now nest.

| Increased label | Nested optimal pairs | Second rank | First ranks | Price pairs in order |
|---|---:|---:|---|---|
| 4 | 45,084 | 3,635 | 928 and 622 | (4,5) and (4,4) |
| 14 | 9,072 | 2,273 | 21 and 266 | (5,4) and (5,3) |

These are obstructions to predicting the **numerical difference** from this local reading. For each fixed starting pair grow the two individual edit balls, testing every split of the proposed length. Intersect the unpaid side with its optimal language and remove that language on the paying side. Synchronize by mask inclusion. First success certifies the length by the same zero-excess-first argument. Each recovered path is replayed with every bill. The change on label 4 also affects the comparison between a tie and a strict preference, a distinction that must be retained for later queries about ordering.
