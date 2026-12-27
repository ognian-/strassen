# A single new loan changes the number of order choices

[Prediction](fiftyfive/inventory_plan.md) · [LIV dates, columns and labels](campaign54_signedorder.md) · [Verifier](fiftyfive/loanorder.py) · [Changed schedules](../artifacts/campaign55/loanorder.json)

**Ten choices still suffice after each legal change of attachment date in the specified list. One added join and its immediate inverse can require eleven bits.** These statements assume the dates and the ordered touch lists of each column in the new instance are known. The latter is the smallest positive increase in joins preserving all pair balances.

## Moving a walk

Retain the 21 complete schedules with their 132 whole insertions from [LIV](campaign54_stock.md). Move one insertion, without changing its orientation or instructions, to any slot after the compulsory opening of the same original base path at a *different* fixed date. If other walks already occupy the destination slot, test each position between, before or after them. Require the exact live terms and debts there to return with no fixed call executed. The changed schedules must still obey the greedy guard throughout. This operation keeps headings at base slots. It does not choose a new anchor part way through a different inserted circuit.

Only five of 9,420 proposed changes work. Indices start at zero. For 507 and 508, move insertion two from slot 40 at date 6 to either 39 at date 5 or 44 at date 7. On 574 move insertion five from 73 at date 13 to 40 at date 5. All five are verified on the full schedule. All ten affected date graphs have one connected component. Each of the four dates carrying the original choices is unchanged. The check regenerates 168 original date graphs and their 102,820 accepting prefixes.

## Inserting a loan

Take the common representatives in which all ten [LIV competitions](campaign54_signedorder.md) have contiguous representatives. Choose one of those ten places. There are two loans \(A,B\), each with an opening and a payment. Immediately before one chosen loan, perform a copy of its opening followed by the **exact inverse** payment. The original payment may have another label. Keep occurrence names distinct. These 20 new instances replay with the same signed ledger, terminal stock and peak 31.

| Word | Fixed date | New instances | Old components at that date | New components at that date |
|---:|---:|---:|---:|---:|
| 508 | 11 | 10 | 32 | 48 |
| 509 | 12 | 4 | 4 | 6 |
| 539 | 8 | 2 | 2 | 3 |
| 565 | 12 | 4 | 4 | 6 |

Consider duplicating \(A\). Its new copy \(A'\) precedes \(A\) in the column histories. Neither can be open together with \(B\) on any accepting prefix. This last assertion is checked on the **whole prefix graph**, so even moving other occurrences in between cannot change the comparison. The orders of completed loans are
\[
                        A'AB,\qquad A'BA,\qquad BA'A.
\]
Exchanging the role of the two loans gives the other three-way choice. Old order information identifies the same comparison of \(A\) with \(B\) on two of these schedules.

**The additive test is exact here.** Charge the opening of a marked first loan by one if the other opening has occurred, and all other arcs by zero. No square on accepting paths interchanges those openings, so this is zero on every square boundary. As in LIV the order of the four occurrences of any such competition cannot be changed by one relocation either. For each of the 20 graphs, propagate all attainable vectors of these charges, keeping both comparisons at the enlarged competition. There are \(3\cdot 2^{m-1}\) vectors on the affected date with \(m\) previous choices. The [exact last-swap recurrence](fiftyfour/_legalorders.py) gives precisely that many classes, proving sufficiency. Consequently on the product of the 21 words a single edit here changes the class count from 1,024 to **1,536**. One new binary comparison is sufficient and a fixed-length binary identifier requires eleven bits.

## A family and the price of changing the rule

Fix the exterior on either side of one contiguous competition. Before each of its loans add as many copies of its opening with immediate inverse as desired. Suppose the two families now have lengths \(p,q\) including their final original loans. Each family has a fixed order on its columns. The two sets of supports are disjoint. The output of the next fixed read is free when both loans are open in the four-step square test. While both are open the local state at that cut is identical regardless of the number of previous inverse pairs. Both original loans are last in their respective families. Therefore no two loans from opposite families can overlap under the greedy guard. Every interleaving by whole loans is legal. The inverse pairs have no net effect, and after one final original payment the steps of the other family still have the same inputs and column tests. The two orders of the old loans verify these boundary cases.

This gives exactly \(\binom{p+q}{p}\) classes within that fixed window. Each is determined by the comparisons of the two chains. For an adjacent exchange of whole loans the necessary width is four. The minimum number of width-four exchanges is the number of reversed cross comparisons, by ordinary adjacent sorting of the two chains. Equivalently this counts the unit cells between their paths in the \(p\)-by-\(q\) grid. This argument fixes the exterior. The one-loan experiment additionally checks arbitrary allowed interleavings with that exterior by the full graph calculation.

The altered timing rule that allows one immediate payment before a ready read makes the four adjacent swaps of LIV legal. In the new six-step windows the verifier checks both consecutive exchanges linking the three orders. Each crossing uses a single payment at the simultaneous-open cut of each intermediate route. The block endpoint is unchanged after each exchange, so the common representatives also allow the other old choices to be changed independently. No extra storage is needed. Conversely raising the stock limit leaves every separation intact because stock plus debt is fixed by the date. This supplies a physical instance of the two-chain area calculation and a test for its limits. If a third chain can occupy the output at the simultaneous-open cut, the local argument must be replaced by a full guard test before claiming the comparisons remain invariant.
