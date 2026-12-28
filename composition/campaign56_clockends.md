# Campaign LVI · Only one of the enlarged clocks can kill the entire positive interval

[Two active scales](campaign56_twoscales.md) · [Calculation](fiftysix/clockends.py) · [Thresholds](../artifacts/campaign56/clockends.json) · [Tests](../test_composition56_clockends.py)

Retain the same jobs, the relative error $0.264$ on named position 20 and the original $\epsilon=10^{-11}$ elsewhere. Beyond the near-tie analysis, the onset of a **zero** guarantee has an exact answer at all three caps. Enlarging 8 kills the guarantee at $0.886949197652256494435\ldots$. Enlarging 12 gives strictly positive service at every finite radius. In the latter experiment a single quote eventually attains the full-information bound again, and the leading decay constant comes from two new jobs.

## Which signs can destroy every quote?

At zero height sort by $(|x_i|,\operatorname{sign}(x_i)y_i)$ in decreasing order. Let the top be $t$, the fifth $f$. In all 134 jobs the top is unique and the fourth is strictly above the fifth in the first component. For sufficiently small positive heights $|B_t|,|B_f|$ therefore supply the reference. If any row ties the fifth at zero it must be tested separately.

In job 114 use
\[
 \rho=1-\frac{x_8 z_9}{x_9 z_8}(1+\epsilon).
\]
Test pair 8,9 with $\delta_8=-\rho,\delta_9=\epsilon$. Here $t=9,f=8$ and $z_8/x_8<z_9/x_9<0$. These endpoints make the two relative changes equal to first order. They do **not** make the strict comparison safe. Since $y_8/x_8>y_9/x_9$, the denominator $1+h y_8/x_8$ in the relative change of row 8 grows faster. Row 8 is reduced less proportionally than 9 for every sufficiently small positive height. Every $q>0$ fails, including strict rational neighbors. Zero already fails the strict test. This holds with the pair and signs known.

For sufficiency below the threshold buy $q=1/473859$ in all three caps. At the top subtract the maximum error in the slope of its signed magnitude. On each row $k$ tied with the fifth add the maximum possible error. Writing these two slopes $v_t^-,v_k^+$, the checker proves
\[
 |x_t|(v_k^+-\operatorname{sign}(x_f)y_f)
 \le |x_f|(v_t^--\operatorname{sign}(x_t)y_t).
\]
Even **simultaneous** errors on all rows satisfy this at $\rho$. The only ties occur in jobs 114,116,118,130,132 with $t=9,f=k=8$, so every comparison is strict below $\rho$. By continuity of the finitely many affine and quadratic comparisons a common positive interval exists. For the other experiment position 12 never ties either the top or the fifth at zero. Thus every finite enlargement of 12 still permits positive service.

## The far side at row 12

Write $s$ for the allowance on 12 and $q_*=1/N$ for the cheapest positive slope. The following **sufficient** thresholds on $s$ guarantee that $q_*$ achieves the full-information radius $R_N(s)$ with no signal. The limit is sharp.
\[
 \lim_{s\to\infty}sR_N(s)=
 N\min_{j:\,|x_{12}|<|x_f|}\frac{|x_f|-|x_{12}|}{|z_{12}|}.
\]

| $N$ | Sufficient $s$ | Limit |
| ---: | ---: | ---: |
| 473859 | 65063514 | .6482173648… |
| 532468 | 73110860 | .7283917870… |
| 532469 | 73110997 | .7283931550… |

Here are the exact interval checks. Set $H=10^{-8}$. On $[0,H]$ the reference top and fifth identities follow by checking the signed comparisons at both ends. At $q_*$ every competitor outside the leading four other than 12 falls strictly below
\[
 |B_f|\,|A_t|/|B_t|
\]
for $0<h\le H$. Use independent upper bounds on both signs for the competitor, the lower signed top, and test the cross product by its three quadratic Bernstein controls. The control at zero may be zero. If 12 was among the four leaders there are at most four possible exceptions at every height, whatever becomes of its value.

There are 54 jobs where 12 starts lower than the fifth. For these the extra checks keep $t$ top among the other rows and keep the original three further leaders strictly above the threshold, now for **all** $q\in[0,1]$. It suffices to add endpoint checks at $q=1$ since signed affine comparisons, including both signs in the possible denominator, extend by convexity. For the three-leader comparison the middle quadratic control is checked too. Thus an adverse 12 first becomes relevant precisely at the first contact with that threshold.

At $h=H$ in job 122 with other errors zero solve the equality on the original sign of 12, taking its adverse allowance. Rounding this number to the next integer gives the sufficient thresholds above. For larger allowances the first failure at $q_*$ therefore occurs by $H$. Increasing the quote cannot restore it. At a contact height, keep the same adverse sign on 12 and the same error on $t$. The signed value of 12 minus the threshold is affine in $q$, negative at zero and zero at $q_*$. At larger $q$ it must have reached equality at that height or earlier by continuity from height zero. The active pair remains legal. The four leading rows then force failure, so this is a full-information upper bound.

Finally at fixed $q_*$ the gap to a signed contact starts at $|x_f|\mp x_{12}$ and drops by $q_*hs|z_{12}|+O(h)$ with a uniform remainder from the unscaled terms. Taking the first crossing of either sign across the finite family gives the displayed limit. Jobs 122 and 128 minimize the coefficient, which before multiplication by $N$ is $0.000001367954106296309\ldots$. This uses the physical fifth, before any choice of information. The intermediate signal counts between these outer tests and the [nearby price changes](campaign56_twoscales.md) are open.
