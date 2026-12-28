# Campaign LVI · Which cut may carry a calibration?

[Prediction](fiftysix/mark_predictions.md) · [Pentagon](campaign56_pentagon.md) · [Connection](campaign56_transport.md) · [Theory 319](https://raw.githubusercontent.com/ognian-/poly_complex/poly_complex/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory319-fold.md) · [Checker](fiftysix/carryframe.py) · [Paths](../artifacts/campaign56/carryframe.json)

On the paired return $U=\mathrm{AAABBABB},V=\mathrm{AABAABBB}$ exactly five of eight aligned cut readings allow an unaddressed reassociation. A wrong sign anywhere on the closed pentagon service therefore costs three addressed periods, even if the frame is already known. On the **second lap** a wrong sign can be corrected while also recovering the unknown lift of a public grade permutation, with **no** periods. Asking for an unknown grade permutation too costs three periods with the very same fourteen non-idle reads.

## Contract

Carry the four homogeneous marked factors $(x,1,2,4)$ of the [pilot](campaign56_pentagon.md), using the nonzero corner coefficient. The displayed anchor indices are octonion grades. Apply the same unknown initial signed basis automorphism to each. In the public-permutation examples the initial permutation is the identity. Follow both physical routes, applying the cut maps in actual order. Pair the crossed-edge slots by their ordinal within a lap. The displayed fibre charts identify the two copies at that ordinal. A slot permits waiting, one adjacent pentagon move with its comparison, or one calibration of the oriented image of a prescribed basis element. The last choice reads its image under the initial frame, using the known transports to interpret it. The physical travel itself is prescribed. All schedules are fixed before readings.

Take the mean of the two **law outputs** at a slot, or the mean of the two calibration vectors. A comparison reports just the sign relating the two mean vectors. A slot must serve every hidden input, so it cannot use a zero denominator or rely on observing which grades cancel. A calibration must give a decodable oriented image in that slot. One paid addressed difference in addition recovers the first raw arm using the [parallel-edge formula](https://raw.githubusercontent.com/ognian-/poly_complex/poly_complex/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory319-fold.md). This is one period access for the current cochain. A comparison accesses both linear laws of its marked tensor. Averaging the four inputs individually would change the experiment. No absolute sign or image leaks to the observer from a comparison.

Minimize paid periods, then non-idle slots. Demand exact recovery, one erased reading at a known position, or one false sign in any single slot. The frame readers below also handle arbitrary alteration of one calibration symbol, with the same lower bounds from sign changes alone.

| Routes, closed from tree 0 | Fault | Grade only | Grade and lift | Lift via anchors only | Grade and full frame |
|---|---|---:|---:|---:|---:|
| Original, 8 crossings | None | 0 / 5 | 1 / 8 | 2 / 8 | 3 / 8 |
| Original, 8 crossings | One erasure | 0 / 5 | impossible | impossible | impossible |
| Original, 8 crossings | One false sign | 3 / 8 | impossible | impossible | impossible |
| Original, 16 crossings | One false sign | 0 / 8 | 0 / 14 | impossible | 3 / 14 |
| Append AB or BA, 10 crossings | One erasure | 0 / 5 | 2 / 9 | impossible | 4 / 9 |
| Append AB or BA, 20 crossings | One false sign | 0 / 8 | 0 / 14 | 1 / 17 | 1 / 14 |

Each entry gives periods / reads over the full available physical route. Both fresh extensions have identical opening data and common appended displacements. The [archive](../artifacts/campaign56/carryframe.json) also tests all eight common rotations of the pilot blocks before appending, the two open-walk starts and the corresponding second laps. Each case lists slot masks then programs by required distance 1, 2, 3, start constraint and observer. Zero waits, a positive token calibrates that grade and $-1-i$ moves to tree $i$. Paid indices begin at zero.

## Proof of feasibility and minimality

At each slot the transports $H,K$ are signed basis automorphisms. All five outputs on either arm are the same vector up to the same five signs by covariance. Equal weighting allows every comparison exactly when $(H+K)e_g\ne0$ for every grade. The output grade ranges over all eight. A known calibration direction needs only its own sum nonzero. An unknown permutation requires the fourteen signed nonreal images to be distinct for a standalone reading. The 1,344 initial frames act transitively on the fourteen possibilities. The checker reconstructs both actions from the physical cuts and evaluates the signs directly in every grade. An arbitrary orthogonal change of the imaginary space need not preserve the lines or these products, even though [real squaring](campaign56_transport.md) commutes with it.

On the original first lap the final three sums annihilate grades $2,3,4,5$. The seam alone predicts total failure without a period. The earlier five slots still carry a full closed exact or erasure-safe grade service, and the same is true with either fresh two-letter suffix, beating the seam prediction. With weights one and two, $H+2K$ is invertible by the norm identity, so all reads become universally available without periods. This shows why even the loss of all explicit periods need not lose a restricted observation. Arbitrary independent edge cochains still require their periods for exact recovery.

The grade and frame costs can be separated because each type of reading is independent of the other secret. Take Hamming distance $d=1,2,3$. Varying the hidden factor alone forces the [pilot rotation lengths](campaign56_pentagon.md#pricing-movement-and-a-damaged-answer), respectively 5, 5 and 8 for closed walks. Varying only the frame while fixing its permutation gives the seven nonzero linear characters on the grade group as lift differences. Thus for a multiset $S$ of calibration indices require
\[
  \min_{0\ne v\in\mathbb F_2^3}
  \#\{i\in S:v\cdot i=1\}\ \ge d .
\]
This test suffices for all frames. Two different linear permutations can agree only on a proper subspace, itself contained in a hyperplane. Each character code of the displayed distance therefore detects those two at least as well. If the permutation is unknown the complete image alone identifies its signs and its grading. The shortest calibration lengths are 3, 4 and 6. With only the three independent anchor indices each must occur $d$ times.

Every inclusion-minimal multiset has length at most $3d$. Each occurrence needs a witnessing character with exactly $d$ hits including that occurrence, else the occurrence could be dropped. A basis of the span of those witnesses still covers every occurrence. Enumerating all these multisets gives 28 bases for exact reading. For one erasure the counts at lengths 4 through 6 are $7,28,28$. For one false sign the counts at lengths 6 through 9 are $7,112,84,28$.

Let $F$ be the number of unaddressed comparison slots, $L$ the shortest rotation length. In the public permutation problem, match calibration occurrences against the other slots where their individual directions survive. A maximum matching of size $k$ gives exactly $\max(0,L+|S|-F-k)$ paid periods if enough slots exist in total. Indeed every uncharged read outside the $F$ needs such a match. Place the matched calibrations, use the $F$ slots, then pay the shortfall. Any $L$ selected comparison slots take the shortest walk in chronological order. With unknown permutation the $J$ fully decodable calibration slots lie inside the $F$. The optimum becomes $\max(0,|S|-J,L+|S|-F)$. Both formulas include the anchor control by restricting $S$.

For example with AB and two laps, a zero-period wrong-sign schedule calibrates $2,3,4,5$ in the first four slots, moves to tree 1, calibrates $6,1$ in the next two and waits through slot 12 counting from one. The next seven moves visit $2,1,0,4,3,4,0$. The two surviving calibration directions on compromised slots free the comparison positions. This gives a direct reverse use of the frame calculation to place the rotations. No braid representation or general orthogonal transport is asserted.
