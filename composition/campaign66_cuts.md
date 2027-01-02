# The first obstruction before repurchasing Jones roles

[Prediction](campaign66_rightsets_predictions.md) · [Code](sixtysix/cuts.py) · [Counts](../artifacts/campaign66/cuts.json) · [Fresh 78](campaign66_fresh.md)

## Three releases at 79 and 80

Take the same [four ADVANCED parents of size 80](campaign65_cuts.md). Release three addresses simultaneously, then buy two or three distinct new readings from outside the parent. There is no parity assumption on the new purchases.

**No 79 survives**, for all choices of the three releases and both new readings. The previous one- and two-release exclusions handle reissue of any released setting. To see the new obstruction, use every weight-four binary response of each parent. These are computed by all zero sums of four check columns, taking the increasing split into equal-sum pairs. Their occurrence as responses follows from full rank and annihilation of the relation space. As in LXV, reduction of each stock reading on the parent gives its value on every such response.

A quadruple containing all three released addresses immediately defeats two purchases. A quadruple containing two requires both new readings to respond. Intersect all these tests first. The numbers of release triples leaving at least two candidates, by parent, are 1,125, 1,306, 1,630 and 1,293 out of 82,160 each. In each remaining case choose the lower-numbered new purchase and require the other to hit every quadruple losing just one address and missed by the first. The possible second purchases are always exhausted. A witness of failure modulo two already excludes integer restoration. This argument uses necessary tests only. For example, a weight-six word could become a threat after three withdrawals, so passing the quadruple test would require further verification.

**At 80 all 224 triples drawn from the eight supplements fail**, allowing all three new purchases in the complete remaining physical alphabet. First require a hit by all three purchases for any quadruple losing three. After selecting one new reading, demand that both further readings hit every double loss missed by the first. After choosing two readings in increasing order intersect the surviving options for the third with every double loss hit just once and every single loss missed twice. None survives. Changing original and supplemental addresses together remains open at three releases for 80. The distinction matters because precisely mixed releases produced ten binary successes at two changes. No candidate here needs an integral positive check.

## What must be abandoned at the two-defect list?

Start with the [six additions](campaign64_cuts.md#86-and-87-with-four-losses)
$$
 5416,\ 5723,\ O(0147),\ 1204,\ 6324,\ 3126 .
$$
Rebuild all 2,129 binary, 87 ternary and three quinary signed obligations on the 81 installation. The six miss exactly two. This time freeze **any two** of the six for an 86 attempt or **any three** for an 87 attempt. In every case permit all three remaining purchases to vary. The lower bound is two unmet obligations in every one of these 35 neighborhoods. At 87 it is also attained in each by restoring the original six.

| Final size | Frozen subsets | Pairs visited per subset | Exact completions | Completions missing just one |
|---|---:|---:|---:|---:|
|86|15|411,778|0|0|
|87|20|410,871|0|0|

For each pair of fresh addresses among the 910 excluding only the frozen purchases, process every obligation still missed. Maintain masks $Z,A$ of final choices missing zero and at most one so far. From the whole alphabet update at a hit mask $H$ to $Z\cap H,(A\cap H)\cup Z$ simultaneously. Stop when $A$ empties. Count only eligible third addresses larger than the pair and distinguish $Z$ from $A-Z$. Extra padding bits can only delay rejection and are never counted. The impossibility extends to repeated purchases because any repeated setting can be replaced by a distinct address while retaining its original copy. A skipped obligation would need a separate physical correction. Overlap of two deficits is no certificate that either is repaired.

Consequently any 87 list with at most one defect must change **at least four of the six**. Any five-purchase solution with at most one defect retains at most one. These are restrictions on overlap with the actual near solution. They retain the unrestricted interval 86–88. A next search should put the intersections with the old seven and this six directly into the branching rule and lift every surviving signed solution to the integer test before accepting it.
