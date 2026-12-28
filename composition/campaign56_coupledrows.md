# LVI · When count rows start to reject actual Hasse suffixes

[Planar control and six-way obstruction](campaign56_momentfaces.md) · [LV lower guard](campaign55_fourrow.md) · [Directions](fiftysix/_countplanes.py) · [Checks](fiftysix/coupledrows.py) · [Evidence](../artifacts/campaign56/coupledrows.json) · [Independent integer tests](../test_composition56_coupledrows.py)

**Combining all four moments before consulting the counts changes the answer on 51 actual branches.** At exactly the same cut, adding counts to each of the six planar tests removed none. All comparisons here are necessary tests for completion, evaluated after fourteen further signed positions from the designated high digit. Each cut uses the LV survivors, so the change can be measured on identical candidate sets.

| Highest index | LV | 17 forms | Same forms with two counts | 18 separate determinant tests |
|---:|---:|---:|---:|---:|
| 220 | 491 | 452 | 444 | 466 |
| 221 | 496 | 480 | 471 | 475 |
| 222 | 588 | 528 | 517 | 554 |
| 223 | 609 | 563 | 555 | 586 |
| 224 | 658 | 611 | 596 | 633 |

The last column starts independently from LV. Select five positions as recorded in the code and use the six signed maximal minors as a linear functional annihilating the five corresponding columns. Require the absolute residual reading not to exceed the sum of absolute contributions from the remaining positions. Every such exclusion is valid for real signed coefficients bounded by one. The archive gives the first excluded suffix, selected positions and both sides of that strict inequality.

## Coupling and exact scale control

Order the rows from high to low as $89,26,9,3$. For remaining positions $1,\ldots,i$ write $V_j$ for their moment columns. Choose the integer shift
$$
 s_l=\max(0,\operatorname{bitlength}(\binom{i+1}{l+1})-25).
$$
For each of 17 directions first select contiguous moment rows and form a linear combination vanishing at specified positions $i-h$ by signed minors. Multiply the coefficient of order $l$ by $2^{s_l}$. Normalize this vector by dividing by the maximum absolute entry, or one if zero, multiply by $2^{20}$ and floor each coefficient. Denote the resulting fixed integer vector by $c$.

The exact test uses the real linear functional $f(v)=\sum_l c_l 2^{-s_l}v_l$, computed by multiplying everything by a common power of two. The cheaper form $F(v)=\sum_l c_l\lfloor2^{-s_l}v_l\rfloor$ is nonlinear. For any feasible signed residual $v=\sum_j a_jV_j$ it satisfies
$$
 \left|F(v)-\sum_{j=1}^i a_j F(V_j)\right|
 \le(i+1)\sum_l|c_l|.
$$
Allow this error on **both** sides. With counts free the radius is $\sum_j|F(V_j)|$. To require count $x$ on $d$ positions of one parity, start with all signs negative and add the largest $d+x$ weights of this parity, each weight available twice. This gives the exact maximum. Two independent parity maxima add and replacing $x$ by $-x$ on each gives the negative of the minimum. The same calculation applies with the full linear weights at zero error allowance. Integer count demands and unit increments guarantee that this bound is attained for the one direction under consideration, even with discrete signed coefficients.

At every step of the 17 tests the rounded and unrounded operands give the same survivor count in both conventions. Containment then gives identical survivor sets on these cuts. Direction 13, with all four rows and near-zero offsets $2,12,39$, makes almost the entire difference. On 221 a prior three-row test already removes one branch. The other fifty extra eliminations appear only upon adding direction 13. This is a joint effect at a fixed cut. It does not imply a corresponding gain throughout the full search.

## Arithmetic and limits

Up to index 224 the absolute row sums use at most 215, 116, 57, 27 bits. The initial sum-of-absolute-values guard is exact. Each surviving shifted coordinate has magnitude at most $2^{25}$, each normalized coefficient at most $2^{20}$ and every truncated scalar reading at most $2^{47}$. Even a full sum over doubled positions, a negated baseline and the floor allowance fit signed 64 bits. The checker verifies the shift and coefficient bounds at each remaining width from 89 to 224 inclusive.

No new endpoint is inferred from this experiment. A fourteen-step cut tests the relative strength of necessary conditions. It cannot certify complete exclusion of one leading coefficient. A full replay through every surviving branch is separately required before extending the earlier interval.
