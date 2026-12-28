# Crossing the reserve-three draw in four serial changes

[Forecast](fiftysix/strips_plan.md) · [Earlier batch result](campaign54_compiler.md) · [Verifier](fiftysix/crosscuts.py) · [Starts, scripts and bounds](../artifacts/campaign56/crosscuts.json) · [Tests](../test_composition56_crosscuts.py)

On program 7, capacity 12, draw 0, the entire population of **523,560,960** starts first requiring reserve three admits a repair in at most fourteen changes. Exactly **1,895,040** have minimum four at that reserve. No shorter repair works for this population. Every four-edit success can be attained entirely by changing the second schedule. The [six-edit batch threshold](campaign54_compiler.md) uses a stricter disjointness rule.

## Exact first threshold

Take the original [masks and charges](campaign55_cutdist.md), with both destinations optimal and nested. At reserve two the optimal schedules of each side have two reachable groups. Use the [LIV group labels](../artifacts/campaign54/serialcuts.json) and rebuild the optimal schedules in each. Label the first three capacity-12 components together 0, the other two 1. On capacity 13 keep the original two classes. Synchronizing the two optimal languages confirms every nested endpoint has equal labels. The opposite-label starts are exactly the population in question.

Each schedule on a path must remain within its own reserve-three language. These have 2,223,027,536 and 185,670,580 members. Starting with either optimal group grow its individual balls of radius one and two. The radius-one and opposite radius-two balls are disjoint, while the two radius-two balls have a common part. Thus crossing a group needs four edits. In a minimum four-step repair only one side can move. Every shortest crossing visits the common part at step two. Intersect its one-step neighbors with each of the two first balls, then their neighbors with the starting groups. From group 0 to group 1 the possible layers have sizes

| Side | Start | 1 | 2 | 3 | End |
|---|---:|---:|---:|---:|---:|
| 12 | 60,800 | 121,600 | 121,600 | 121,600 | 121,600 |
| 13 | 1,248 | 2,496 | 2,496 | 2,496 | 2,496 |

A count of individual schedules would miss the nesting condition. Traverse all five layers and the unmoved side synchronously. Between each two successive layers track whether the interval replacement has yet to start, its two labels while active, or whether it has finished. Disallow further differences after finishing. Require all four changes and impose nesting at the destination. Project onto pairs of **starting** schedules by taking unions of suffixes with the same pair of current masks. The resulting deterministic languages count each start once. Reverse the layers for the opposite direction. Intersect the two choices of moving side on the same pair symbols.

| Initial group pair | Population | Four on side 12 | Four on side 13 | Both alternatives |
|---|---:|---:|---:|---:|
| (0,1) | 295,925,760 | 866,304 | 1,028,736 | 866,304 |
| (1,0) | 227,635,200 | 866,304 | 866,304 | 866,304 |

One (1,0) start uses the following replacements on side 13. Replace 46 by 61 over 27–36, then 46 by 33 over 8–26, then 33 by 6 over 8–9 and 33 by 39 over 10–26. The excess is successively 3, 2, 3 and 0. The repeated changes through label 33 explain the difference from a batch. Both directions have executable witnesses in the archive.

## Bounds beyond the first threshold

First allow arbitrary preparation at zero excess, then one four-step crossing. Starting from the exact four-step language, prepend one legal optimal edit on either side at a time, retaining all earlier starts. Each step is another synchronized interval test with the other schedule held fixed. This is exact for that rule. A zero-excess edit preserves the corresponding group, so all starts counted still belong to that population. At ten preparation steps the counts reach both population sizes. At nine, 10,752 and 6,144 starts respectively are still missing.

Even without the preparation rule some starts take more than six. For each of the two archived last examples, take first differences of the mask **membership vectors**, with empty initial and terminal masks. One interval substitution changes four signed entries by one. Minimize the sum of absolute differences from the initial pair over every pair of nested optimal schedules. A synchronized scan needs only the two preceding destination masks, the two suffix nodes and the date. The minima for the two possible final groups are 32 and 34 on the first example, 32 and 32 on the second. Hence both require at least eight edits. Computing a complete distribution without the preparation rule requires further information beyond the four-step languages.
