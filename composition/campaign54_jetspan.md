# How many positions can a few derivative orders recover?

[Positional charts](campaign54_splices.md) · [Upper witnesses](fiftyfour/_collisions.txt) · [Checker](fiftyfour/jetspan.py) · [Width certificates](../artifacts/campaign54/jetspan.json) · [Covariance bound](fiftyfour/jetvolume.py) · [Large integers](../artifacts/campaign54/jetvolume.json)

Let $F(T)=\sum_{i=0}^{n-1}x_i T^i$ for **all** binary words of width $n$, leading zeros allowed. Keep the integer readings $F(0),F(1),F(-1)$. Choose $q$ more fixed, distinct, positive orders at one, reading

$$F^{[j]}(1)=\sum_i x_i\binom ij.$$

Let $N_q$ be the greatest width distinguishing all words. Counting output ranges makes this finite at any fixed panel, and the extension argument below bounds the useful orders. This is a question about whole words. Prefix-book separation on twenty legal messages and streaming updates under a late splice have different prices.

| Added rows | Relevant choices checked | $N_q$ | All optimal choices for exact rows |
| ---: | ---: | ---: | --- |
| 0 | 1 | 3 | empty |
| 1 | 3 | 9 | 3 |
| 2 | 14 | 26 | 3 and 8, or 3 and 9 |
| 3 | 170 | 89 | 3, 9 and 26 |
| 4 | 6,490 | $220\le N_4\le627$ | 3, 9, 26 and 89 reach 220 |

At width 90 the two binary masks written in decimal as
`634895241575342370326742624` and `406589321242561470005594124` tie even on the optimal triple. Their difference also shows why the fourth order cannot start above 89. These are counts of readings. At width 89 the raw sum and alternating sum can instead be stored as two counts in six bits each, plus one bit for the first digit. Separate derivative fields use $\operatorname{bitlen}\binom{89}{j+1}$ bits. The fact of injectivity alone does not price inversion.

## Upper certificates and attaining panels

For a fixed prefix of sorted orders, a collision whose greatest differing index is $M$ survives **every** extension using orders greater than $M$. Discard the common bits. This yields a finite branching upper proof. Starting at the empty prefix, visit precisely the extensions with next order at most the recorded $M$. The 188 rows of the text certificate give the three orders padded with zeros, $M$, and two distinct masks. Direct substitution verifies every tie. A separate test uses Horner expansion around one. For each size all branches end in the indicated upper bound, and the only possible maximizers are listed. Upper certificates need not be shortest collisions on losing panels.

[Lower search](fiftyfour/jetspan.cpp) uses that the first entry pins bit zero and the two evaluations at signs give separate counts on even and odd indices. For each of the five attaining panels force the greatest differing coefficient positive and solve the remaining signed equations with digits $-1,0,1$. Visit highest indices in order. Discard a residual exceeding the sum of remaining coefficients in any row. At eight or fewer unassigned positions use the direct signed search or a sorted dictionary of all $3^8$ possibilities.

A faster necessary test uses each recorded linear combination of rows. For example combine the last two binomial rows to vanish at one near-leading index. With $d$ remaining positions of a given parity and required signed count $a$, start with all signs negative. To maximize a weighted sum, take the largest $d+a$ entries of the list of weights repeated twice and add them to the negative baseline. This is exact for that row since both increments at a position have the same weight. Use the same rule with reversed signs for a minimum. Exclusion is safe even though maxima on different rows may be incompatible. The last attaining search visits 2,033,495,057 recursion nodes. Up to the search limit the last three positive row sums use at most 22, 44 and 79 bits. Thus even the sums of absolute cross products fit signed 128-bit arithmetic.

[Fourth row](fiftyfour/longword.cpp) needs only a guard on leading indices 89 through 219 since the lower prefix is solved. Try every signed difference on this high suffix. Test the four moment residuals and selected differences of neighboring rows scaled by powers of two against the sum of absolute contributions of the remaining indices. At index 88 treat any surviving residual as a possible collision. None survives. The output records a separate count for each possible leading index. At this limit the row sums have widths 27, 56, 115 and 211. The pairwise shifts are bounded by 40, 65 and 116 respectively, so the two lower comparisons fit 128 signed bits and the upper one fits 256. The shift tests and the width computations use integer arithmetic throughout.

## A volume bound that uses dependence

Hold bit zero fixed. With independent fair other bits write the six observations as $Rx$ with rows even count, odd count and the four derivatives. If the observations distinguish all words, adding independent uniform noise of width one on every axis gives a continuous density of entropy $(n-1)\log 2$. Indeed these unit boxes are disjoint up to boundaries. Its covariance is $(I+3RR^\top)/12$. The Gaussian of the same covariance bounds entropy above. This follows by integrating the log density ratio using $\log t\le t-1$ and noting that the cross-entropy against the Gaussian uses only the first two moments. Using $2\pi e<17.1$ gives the necessary test

$$40^6\,4^{n-1}\le57^6\det(I+3RR^\top).$$

At $n=628$ this fails on **every** candidate, including the maximizing determinant for $(3,9,26,89)$. At 627 only this panel still passes the test. The independent range count and the product of the diagonal covariance bounds both still permit 628. The calculation uses integer Gram entries and fraction-free elimination. Positive definiteness gives nonzero leading pivots. Passing this test gives no existence claim at 627.

## Growth

For $j=N_q$, append order $j$. For $j\le i\le2j$, the coefficient $\binom ij$ is greater than the sum of preceding coefficients $\binom i{j+1}$. Thus the high digits are uniquely specified and the old panel recovers the first $j$ positions. At $i=2j+1$ equality could only trade the top digit against all $j+1$ intervening ones. The total count then differs by $j$ and at most $j-1$ low positions can compensate since bit zero is pinned. Hence

$$N_{q+1}\ge 2N_q+2.$$

One coarse reverse bound is $N_q=O(5.3^q)$. For clarity put $R=5.3$ and consider a new record of $(N_q+1)/R^q$, with $n=N_q$. The $l$th order in an attaining panel satisfies $j_l\le N_{l-1}$ by the prefix obstruction. Thus $(j_l+1)/(n+1)\le R^{l-1-q}$. The output count gives
$$n\le 1+2\log_2(n+1)+q+(n+1)\sum_{i\ge1}H_2(R^{-i}),$$
using $\binom{n+1}k\le2^{(n+1)H_2(k/(n+1))}$ for binary entropy $H_2$. The series is at most
$$\frac{1/(R-1)+R\log R/(R-1)^2-1/(2(R^2-1))}{\log 2}<0.999$$
by $-(1-x)\log(1-x)\le x-x^2/2$. Consequently unbounded records, which would have at least exponential width, are impossible. Tight growth and the exact fourth optimum remain open.
