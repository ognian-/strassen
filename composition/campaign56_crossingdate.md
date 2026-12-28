# When an intermediate turn separates two visits

[Contract](fiftysix/return_extension.md) · [First-return geometry](campaign56_returnlayers.md) · [Proof search](fiftysix/crossingdate.py) · [All prices and words](../artifacts/campaign56/crossingdate.json) · [Checks](../test_composition56_crossingdate.py)

**The tied times 35 and 77 separate at the very next observation when 15 follows.** Out of the same 240 marked records, exactly 40 have crossed the cut after either second step. By the third step the populations with zero, one and two completed turns are respectively $(70,160,10)$ and $(66,168,6)$. Thus the minimum further delay is one. The final winding agrees exactly.

## The cost of the instrument

Keep time 6 first. The unknown is one of 24 assignments of $15,35,77,22$ to the remaining slots. Each experiment begins with the entire set of 480 closing tuples on the [prescribed cycle](campaign56_returnlayers.md#direction-orientation-and-time-order), one per choice of nonzero vertex components. Take step $x_i$ as the positive representative of the difference from a vertex to the next, in the convention of that calculation. Exchange **positions** in the last four slots at unit cost and reuse that setting. Read the distribution of $\lfloor\sum_{i\le j}x_i\rfloor$ at a chosen date for one more unit. The marked instrument selects $0<x_1<1/2$ throughout and charges one installation unit. Reversal of the sign of every step exchanges the two populations. On each proper nonempty subset of the cycle the sum is nonintegral by minimality, so the floor at date $j<5$ transforms to $j-1$ minus the old floor. At five it transforms to five minus the old value.

The following are exact nonadaptive minima. Static means settings are freely selectable. Open and closed include all the readings, movement and the possible installation. Each price buys the best possible partition for its own menu. The last two rows price one joint histogram as a **different** instrument.

| Population and available observations | Classes at home | Classes over all orders | Static | Open | Closed |
|---|---:|---:|---:|---:|---:|
| Unmarked, second date only | 1 | 1 | 0 | 0 | 0 |
| Marked, second date only | 3 | 12 | 4 | 7 | 10 |
| Unmarked, chosen dates | 5 | 24 | 4 | 11 | 16 |
| Marked, chosen dates | 10 | 24 | 5 | 8 | 11 |
| Unmarked, joint record | 11 | 24 | 2 | 5 | 8 |
| Marked, joint record | 11 | 24 | 3 | 6 | 9 |

The mark saves three units on an open dated route and five on a closed one. In contrast it buys no improvement in the joint menu. At the second date the unmarked result follows already by reflection. On a longer prescribed cycle the terminal carry never distinguishes reordering. Every proper prefix with an identical set of visited edges also has identical floor pointwise. More generally the unconditioned sum of a union of disjoint runs is the sum of independent run totals, since they use disjoint vertex phases. An internal vertex of a run cancels modulo one. Replacing the sum of positive lifts by its residue would therefore discard the internal turns.

For the lower certificate, index the 276 unordered pairs of possible assignments. A test separates a subset. Take their union as the attainable target, so even an impossible distinction is handled explicitly. Breadth-first search with just a union state prices static selection. With settings retained, the state is (current permutation, covered pairs). Its successors either interchange two adjacent positions or add the appropriate test set. This is exact because a fixed nonadaptive completion distinguishes the assignments precisely when the union contains all target pairs. The first target at any position and the first one at home give the two lower bounds. The archive includes every optimum word. Positive numbers exchange the corresponding one-based pair in the four positions. Negative numbers read the corresponding date with $-6$ reserved for a joint reading. Replaying the word checks all pairs. These prices concern **exact population laws**, with no sampling model.

## Which braid returned?

For the marked closed dated optimum the unsigned exchanges are $121121$. Lifted positively they give $(\sigma_1\sigma_2\sigma_1)^2$, a full twist of the first three moving strands. The full boundary product on four strands is preserved. The first three meridians are conjugated by their product and the fourth is fixed. With negative lifts on the return the same readings come from the identity braid. We replay the free-group substitutions and the [boundary recognition](campaign55_peripheral.md) on both lifts and the all-negative lift. This distinguishes a paid return of the ordering from a return of the frame. The incidence data alone cannot select the physical lift.

## A reverse test using binary digits

Write $r_i$ for the fractional sum, $k_i$ for the carry on adding $x_i$ and $j_i$ for the carry when **each** step and residue is doubled modulo one. Let $b_i=\lfloor2r_i\rfloor$ and $d_i=\lfloor2x_i\rfloor$. Subtracting the two recursions gives exactly
\[
  2k_i=b_{i-1}+d_i+j_i-b_i.
\]
Thus given $j_i$ and the two boundary bits, parity determines $d_i$ even after deleting $k_i$. Here $b_0=b_5=0$. Consider a single tuple from an unknown ordering. For all 11,520 labelled inputs we replay the recovered bits on the unique positive shortcut representative between 1 and 32. The step is $n/2$ on an even value and $(3n+1)/2$ on an odd value. All 32 parity words occur. We independently reconstruct the affine numerator by the reverse recursion $z\gets 2z+a d_i,\ a\gets3^{d_i}a$ from $(a,z)=(1,0)$ and check $32n_5=a n_0+z$.

Test every subset of intermediate $b$'s, charging one per disclosed bit. With only the doubled carries the minimum worst ambiguity at costs 0 through 4 is $16,8,4,2,1$. With both carry streams it is $8,5,3,2,1$. **All four bits remain necessary** for a fixed subset that gives exact recovery on either instrument. This is a geometric source for the bit words used in the shortcut test. It imposes no claim about asymptotic integer orbits.
