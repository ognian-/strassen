# The last two-axis obstruction on word 506

[Prediction](fiftyfive/inventory_plan.md) · [LIV definitions and first 18 obstructions](campaign54_stock.md) · [Signed replay](fiftyfive/operandcharge.py) · [Projected components](fiftyfive/_operandcharge.cpp) · [Certificate](../artifacts/campaign55/operandcharge.json)

**Exactly 19 of the 21 specified nominal paths require some insertion using all three axes.** Word 506 is the nineteenth. The two paths allowing separate two-axis insertions are 540 and 541. The distinction survives without a peak bound. A change of base path on 506 can reverse the answer.

## A charge that sees possible partners

Use zero-based factor axes and one-based coordinates within each factor. Fix the signed tensor
\[
  U=(-e_5-e_7)\otimes(-e_1-e_2)\otimes(-e_7-e_8).
\]
In the [physical alphabet](fiftyfour/_signed.py) its number is 1179705. For addition on axis \(j\) let \(N_j\) consist of all operands that occur in a splitting of \(U\) **on that axis**, with \(N_0\) declared empty. Each of \(N_1,N_2\) has 30 signed terms. A signed double in one vector splits into its singletons or through one of seven other coordinates with either sign, giving 15 unordered pairs.

Charge a join of \(x,y\) on axis \(j\) by
\[
                 1_{N_j}(x)+1_{N_j}(y)
\]
and reverse the sign for a payment. Ignore the fixed instructions. This uses the actual axis and a possible partner. The actual midpoint need never equal \(U\).

On the original 31-join path, the only entries of the reduced ledger contributing to this sum are as follows. All three are on axis one.

| Operands | Midpoint | Contribution |
|---|---:|---:|
| 1181625, 3276857 | 3279033 | −1 |
| 1181625, 1183801 | 1179961 | +1 |
| 1179961, 3276857 | 3280697 | +1 |

The sum is **one**. A full pair return has sum zero. LIV's three walks still clear every partner of their particular operand at cost 24, leaving 58 entries. Their sum changes the new charge by zero.

To find the charge I first restricted the letters to coordinates occurring in the residual, collected closed paths from the projected stalls and solved for sparse operand weights annihilating the paths. The 28 nonzero weights in one solution came in two groups of 14. They were exactly the two sets of eligible operands in the restricted coordinates. Extending the same recipe to every signed letter was a prediction to check on the whole graph. The proof below uses no restricted alphabet or approximate linear programming criterion.

## Why the charge cannot be paid off at the given attachments

A walk varying at most two axes freezes some axis \(r\). A term's value there means its vector up to overall sign, retaining the sign of the whole tensor separately. Every charged edge belongs to the slice through \(U\) on axis \(r\), since a charged operand agrees with \(U\) away from its addition axis. Keeping only this one slice therefore preserves the charge even on walks visiting many slices.

For each of 61 slots after the compulsory opening and each frozen axis, retain the signed live terms and full debt multiset of that slice at the same slot. A step off the slice does nothing there. Drop the missing-input, exterior and peak tests. Keep the protected terms, the current forbidden fixed operands, debts, signs and support-column collisions. We may forbid payments returning an indebted or fixed operand. Indeed the live indicator minus the debt on a term is unchanged by a midpoint operation and can decrease as an operand only from one to zero. Returning an indebted operand increases a negative value that cannot be revisited from above. Returning a fixed operand also cannot be undone. This proves the restriction for *closed* walks, even if attachments have outstanding debts.

Propagate integer potentials from zero by adding the signed charge at each edge. Every previously seen state must give the same answer, including tree returns. Reuse a whole explored component for a new root only with the same axis and fixed date. The [exhaustion](fiftyfive/_operandcharge.cpp) compares full keys, including both array lengths. There are at most five slice entries. It checks all 183 starts in **43 components**, 9,915,920 states and 40,325,570 directed arcs. Only four components encounter a charge.

| Auxiliary slot | Frozen axis | Fixed date | States | Sum of absolute edge charges | Potential range |
|---:|---:|---:|---:|---:|---:|
| 1 | 0 | 2 | 8,483 | 302 | −1 to 1 |
| 52 | 0 | 9 | 9,824,687 | 349,480 | −2 to 1 |
| 5 | 2 | 2 | 2,649 | 192 | −1 to 0 |
| 14 | 2 | 2 | 31 | 2 | 0 to 1 |

Every loop telescopes to zero, including its whole approach and return. This works simultaneously for every mixture of the three choices of frozen axis across different insertions. It also explains why intersecting slices at different dates cannot be treated as one interchangeable supply of terms.

## Three controls

* **Relax the peak.** The proof already drops it. Independently, the live size plus outstanding debt starts at 25, is unchanged by every auxiliary instruction and changes by the fixed size increments. Its maximum on these 21 words is 31.
* **Allow a third axis.** All 21 complete [repairs](fiftyfour/_returns.json) replay at 31, including the 394-join one on 506. On 540 and 541 the separate planar lists replay, each individual walk using at most two axes.
* **Change the base.** Keep all 62 original instructions of 506 and some of the intervening instructions of that same 394-join witness. Within each of its seven inserted blocks, a removable interval has identical start and end slots and uses at most two axes. Minimize the instructions retained by taking either a single instruction at unit cost or a whole such interval at zero. These two alternatives exhaust all disjoint interval deletions in the specified blocks. The least numbers of retained joins per block are \(0,0,63,17,29,18,23\). The new base has **181 joins**, the same nominal endpoint, charge zero and 64 remaining ledger entries of total absolute weight 66. Eleven actual planar walks reinsert the 213 removed joins. The changed base is still unbalanced. The minimality statement is for extracting a base from this fixed witness by those deletions. The minimum over arbitrary changes of base is open.

The useful bridge to signed path comparisons is the difference between tracking each used pair and pricing the possible partners of an operand. The operational order supplies roots for the potential. Conversely a nonzero price lets us reject a proposed schedule before constructing its full order graph. A prospective test is to apply the charge to fresh base paths on the same word and compute their closures separately. A conflicting potential would defeat that particular obstruction. A positive conclusion requires an executable sum of insertions.
