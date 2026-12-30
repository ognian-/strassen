# A compulsory extra history on the physical board

[Prediction](fiftyeight/repairs.md) · [Routes, packings and controllers](../artifacts/campaign58/repairs.json) · [Enumerator](fiftyeight/repairs.py) · [Checks](../test_composition58_repairs.py) · [Loss calculation](campaign57_erased.md)

A displacement of the same installed measurements can turn a compatible decision sequence into an incompatible one. Here the effect multiplies on independent boards. The price ratio for preserving the earliest optimal repair menu can be exactly $(8/7)^n$.

## What the sender knows

Finish the 32-swap rational service on the sixteen-site line with inversion cap thirteen. A reading on this trip was lost. The sender knows which one. The receiver must achieve **that loss's own shortest integral repair**, including the cap after every adjacent swap. Supply the loss identity for decoding after movement has stopped. We count messages needed to select the movements. An early message may anticipate the complete loss. A stopped history differs from one still moving at the first differing action. To keep histories distinct in the archive we pad stopped histories with $-1$.

Use exactly terminal orders 1 and 3 of [the fourteen earlier ends](../artifacts/campaign57/erased.json), with their saved physical words. Each has the same 30 nonzero rows up to signs, in a different order. The common row numbering starts at zero as in LVII. For two blank dates, losing either gives the same problem as no loss. The loss is on the original service only. The cost of the new service is still one swap per reading. The date index below counts **additional actions**, beginning at one.

| End | Separate minima at dates 1 through 5 | Lexicographic minima with refinement | Minimum two-swap menu |
|---|---|---|---|
| 1 | 2, 2, 7, 7, 8 | 2, 2, 7, 7, 8 | $(5,4)$ or $(14,13)$ |
| 3 | 2, 2, 6, 7, 7 | 2, 2, 6, 8, 8 | $(4,5)$ or $(11,12)$ |

The prediction of three first actions failed for both. In each row the two-swap menu is **unique** among two-entry menus, including legal ordering. The second row cannot achieve seven at the end even if dates three and four are unconstrained. By contrast if date two is unconstrained, two first histories and seven at both dates four and five are simultaneously possible.

## Exact lower and upper evidence

Start with $B$ formed by the original nonzero rows and $C=2B^{-1}$. The determinant of $B$ has magnitude two. For a suffix row $v$ take $z=vC$. Modulo two this is either zero or the characteristic vector of a fixed support $J$. Denote the latter case by $p=1$. The [earlier quotient calculation](campaign57_erased.md#two-quotients-of-an-index-two-observation) gives three exact generation tests.

* Blank loss needs at least one $p=1$.
* Loss of $i\in J$ needs gcd one of the $z_i$.
* For other losses set $q=z_i/2$. Require gcd one of the $q$ and rank two of the pairs $(q\bmod 2,p)$ over the binary field.

The search extends every prefix by every adjacent swap legal at that height. It carries each loss until its known shortest depth, checking for earlier success as well. A successful word inserts that address into every prefix's set of possible cases. The last layer tests 221,355 and 216,705 physical extensions respectively, including repeated orders with different histories. All first-action lists coincide with the earlier independent breadth-first calculation.

At each date the archive gives an actual cover of the losses and an equally large list of losses no two of which any one prefix can serve. For example, at end 3 the last date has the private list
\[
                        1,11,9,3,10,15,28.
\]
At date two, losses 1 and 28 require distinct prefixes. Enumerating all pairs among 41 prefixes gives exactly the menu in the table. Restrict its descendants at **either** date four or five. Now the list
\[
                        1,11,2,9,10,15,22,28
\]
is private. In particular losses 9 and 22 can share the five moves $(11,6,10,11,3)$ if only the first action is constrained. Under the forced parents the two losses separate. This supplies a small reason for the extra history without relying on search failure.

A simultaneous optimum subject to those parents is visible directly.

| Parent | Continuations beyond it, including immediate stop |
|---|---|
| 4, 5 | stop · 12 · 12,3,4 · 13 |
| 11, 12 | stop · 4,5 · 5 · 5,3,4 |

The table gives two, two, six, eight and eight distinct histories. Every terminal path is accompanied in the archive by its actual loss addresses. The three-swap lower bound is six already before imposing the two parents. The separate minima and the conditional lower bound thus certify this lexicographic optimum. The analogue at end 1 needs no increase. The [small triangle](campaign58_first.md) required a fourth history because a common intersection was too small. Here there is enough room in the sets of rows, but a **particular ordered path** to those rows is unavailable after the committed swaps.

## The exact law on multiple boards

Synchronize $n$ boards, all at end 3. Allow a separate loss on each, and a single informed sender. Each board has its own moves, local clocks, own shortest price, and an independent physical request. Count histories jointly. There is no free movement of observations between boards.

At any one date the minimum is the corresponding table entry to the $n$th power. Product menus suffice and the Cartesian product of the private lists proves necessity. Suppose the second date must use its minimum $2^n$. Choose the private pair $\{1,28\}$ on each board. Every early history is needed for exactly one of these $2^n$ tuples. Fix all except one coordinate of a tuple to those private cases and vary the remaining loss freely. Only the two histories serving the corresponding private slice can possibly help. Every other history conflicts on a fixed board. Hence those two histories induce a minimum pair on the varying board. Its uniqueness forces **every coordinate of every selected history** into the specified two-swap menu. Apply the conditional private lists in product to conclude that both later dates now need $8^n$. The product of the displayed controller attains this, including $6^n$ at three. The resulting excess information per board is $\log_2(8/7)$ bits in the limit. A single board still fits seven or eight alternatives into three fixed bits.

If instead only one reading can be lost **anywhere**, the unrestricted terminal number is $2+5n$ on end 3 and $2+6n$ on end 1. For a short case requiring exactly two moves, two words are necessary and sufficient on both boards, each also solving the blank case. Use the same one of the two words across every board. Longer cases identify the affected board by their length. On each board they need respectively five and six words by the separate packings in `length_split`. The matching menus are the long leaves of the seven- and eight-word solutions. For the other boards use any blank repair. More generally the same split at any date from three on yields $2+n(m-2)$ where $m$ is the single-board minimum at that date. Each long case has then made a third move. No short case has. This prices a loss of one physical reading. It differs from losing an entire date on a synchronized array, where the losses can be correlated.

**Scope.** These optimum laws are for the frozen tours, with communication allowed to depend on the date before the first repair and with a final revealed address. Redesigning the original trip, learning the fault only later, interleaving boards on a single shared clock and retaining every possible terminal order are distinct experiments. Keep the [32, 33 and 35 public prices](campaign57_crossing.md) and [earlier single-clock law](campaign57_interleave.md) separate.
