# Locating the first absent level with a damaged clock

[Law](campaign63_rootlaw.md) · [Pascal](campaign63_pascal.md) · [Polynomial tests](sixtyfour/clock.py) · [Exact differences](../artifacts/campaign64/clock.json)

Write $D_n$ for averaged loop minus tree return at length $2n$, with **one** unknown nonzero vertical gain. Put $s=q^{-j}\in(0,1/2]$. Here $H$ is an advertised upper bound on the actual last retained level $h$, so $D_1,\ldots,D_h=0$. Nonzero readings begin at $h+1$.

* If the first received value is certified to be the onset, **two** readings identify $h,s$ without the step label. Their ratio is $s$ at zero depth and $2h+1+2s$ elsewhere. One cannot work because of gain.
* For blocks beginning at step one, the exact length with one arbitrary error is **$H+4$**, compared with $H+2$ without. A wrong value may also be placed among the initial zeros. With a certified onset but unknown depth, four nonzero positions need a separate comparison between different depths. We do not assume the onset label reveals the depth.
* For an arbitrarily hidden positive starting step, the pair $h,s$ can be recovered despite one wrong value at length $2m_H+2$, $m_h=h+1+\lfloor(h+1)/2\rfloor$. This works at **any fixed known positive stride**. At stride one the preceding $H+4$ lower bound persists. With depth zero the starting step itself cannot be recovered, even using several strides.

## The exact initial price

Write $c_i=D_{h+1+i}/s$ before applying gain. Continue the [old coefficients](campaign63_rootlaw.md) one step. At depths one and two $c_3$ has ascending coefficients $(10,25,18,4)$ and $(56,65,27,4)$. For $h\ge3$ put $n=h-3$. They are
\[
 (132+115n+48\binom n2+8\binom n3,\ 4h^2+18h+14,\ 6h+15,\ 4).
\]

Expand the continuants through degree three using $[t^i]p_h=(-1)^i\binom{h-i}i$. The coefficient of order $k\le3$ after division has degree at most $k$ in each of $h,s$ on $h\ge3$, so the archived rectangular interpolation check also suffices.

Let $R_i=c_i/c_{i-1}$, $1\le i\le3$. All are strictly increasing in $s$. For positive depth, the consecutive coefficient minors between denominator and numerator are positive, so pair the terms in the derivative by their unordered degrees. At zero depth all ratios equal $s$. Also
\[
 R_i(h,1/2)<R_i(h+1,0),\qquad
 R_i(h,1/2)<R_{i-j}(h+j,0)\quad(1\le j<i).
\]
Use continuous extensions to zero for the later positive depths. The program expands each cross difference and the coefficient minors by forward differences at $h=3$ up to degree five, their degree bound. Every constant is strictly positive and the higher differences are nonnegative. It checks $h=1,2$ directly. At $h=0$ the inequalities are immediate.

Thus any two common indices out of the first four post-onset values determine depth and magnitude when onset is synchronized, by multiplying consecutive ratios. This proves **four** with one error even when that onset's time label is missing. For the clock from step one, compare two depths differing by $j>0$ on the earlier four nonzero positions. At $j\ge3$ three differences are automatic. At $j=1,2$ the aligned ratios just compared allow at most one agreement. The minimum distance is at least three. Conversely at depth $H$ one can match one value by scaling, leaving at most two discrepancies in three nonzero positions. Split them between the two errors.

## Completely unlabelled start

The return difference on positive indices is a sum of exactly $m_h$ distinct positive exponentials with nonzero signed coefficients. The loop Jacobi matrix has $h+1$ simple eigenvalues by the endpoint recurrence. None is zero for $s>0$. No opposite pair occurs, since a root of both characteristic polynomials with opposite root potentials would be common to two consecutive continuants. Squaring thus gives $h+1$ different positive bases. The tree has $\lfloor(h+1)/2\rfloor$ positive squared bases after removing a possible zero. Each root weight is positive before subtraction. No cancellation between the two systems is possible, since their common positive pole would require both $v=1/(1+s)$ and $t-v+v^2=0$, contradicting the nonzero continuant correction. Here $p_h$ cannot vanish at the tree pole by the next continuant recurrence. At $h=0$ the difference is a single exponential.

A nonzero real sum of $k$ distinct positive exponentials has at most $k-1$ distinct real zeros, by dividing out one and applying Rolle's theorem inductively. For complex gains take a nonzero real projection. Thus $2m_H$ agreements suffice even at irregular common known offsets. Equivalently without corruption use the Hankel recurrence, whose leading determinant at the true order is a nonzero Vandermonde square times the product of coefficients. From the number of bases read $h$. Undo any known stride by positive roots. The largest base comes from the positive loop. For $h\ge1$ it exceeds the tree's.

Indeed every sufficiently late difference is positive before the gain, by LXIII. The dominant coefficient must therefore be positive. Perron positivity and the Rayleigh quotient on the positive eigenvector give strict increase in $\sqrt s$. After identifying $s$, two distinct modes determine delay by their coefficient ratio relative to that at step one, then recover gain. Even with a second stride, depth zero absorbs any delay into the gain. At a known start but unknown stride that single mode also confounds $s$ with stride. Two labelled strides sharing the origin provide a consistency check but do not recover the sign in the averaged experiment. These bounds are exact-arithmetic statements. They do not control the conditioning of late Hankel matrices or identify the stepped integral lattices, which retain the separate factors in [LXIII](campaign63_rootlaw.md#restricting-both-subject-and-probes).

## Pascal with one corrupted visit

Use the [interior blend and opposing pair](campaign63_pascal.md), with an honest bounded-error record fixed at each height. One visit can instead return an arbitrary value. The optimal clean guarantee now needs **seven visits**, adaptively. Buy each of the three adaptive addresses twice until the first disagreement, resolve that address by a third visit and buy each later address once. A disagreement on the last address costs seven.

To prove necessity follow the common tight record and choose interior overlaps elsewhere. There are three compulsory groups, index 0, index 1 and the high contacts together. If any group receives at most one visit, the earlier perturbation of the larger law missing that group fits the record using one corruption. For the last group take the perturbation small on every other slack index. The perturbed and original smaller laws have disjoint acceptable answers.

At six this forces two visits in each group. On the final visit switch to the perturbed larger law's honest reply for the last group. That law charges its error to the first visit there, the smaller law to the last. The algorithm cannot change the earlier purchases. This also proves a seven-visit lower bound when honest noise can change at each visit. In that wider model three visits per address and the real median give nine, leaving seven through nine.

For the moving pair of horizons $k-1,k$ in the LXIII overlap, the repeated low readings serve either decision. When the menu is disclosed after those are settled, seven still suffice. Charging by maximum physical height rather than visits gives **$2k+1$** on the longer menu, since even unrestricted access to the shorter menu leaves a strictly worse minimax error. This uses the opposing laws for the shorter menu, so nonlinear postprocessing cannot close the gap. If the third distinct address must be bought early, use the shorter terminal, then the longer one when needed. The same confirmation rule gives at most nine visits for four distinct addresses under the fixed-record convention. This is an upper bound on the joint timing price. None of these adversarial perturbations asserts uncertainty about the particular known Pascal law.
