# Gray order, an extra bit and the degree of the switch inverse

[Registration](fiftysix/integer_contract.md#periodic-comparison) · [LV definitions](campaign55_returndigits.md) · [Panel](fiftysix/switchdegree.py) · [Certified schedules](../artifacts/campaign56/switchdegree.json) · [Checks](../test_composition56_switchdegree.py) · [Power comparison](campaign56_returnphase.md)

**At twelve switches the consecutive binary report has degree ten in both directions. Gray order has exactly the same degrees. Retaining one bit of the integer part of the calibrated log makes the forward degree eleven and the least inverse degree six.** With no extra bit, changing marks within the complete schedules attains seven, the exact minimum at this length.

Use the Boolean function ring $\mathbb F_2[x_0,\ldots,x_{k-1}]/(x_i^2-x_i)$ and the maximum multilinear degree of the coordinate functions. The low input bit is the final switch. The raw report of the [consecutive marks](campaign55_returndigits.md#fixed-physical-path-and-changing-marks) is
\[
  Y=\sum_{i<k}2^i w_i x_i\pmod{2^k},
 \qquad w_i=2u_{k-i-1}-u_{k-i},\quad
 u_0=2,\quad u_1=1,\quad u_{j+1}=u_j-4u_{j-1}.
\]
All weights are odd. Reflected Gray order $Y\mapsto Y\oplus(Y\gg1)$ is an invertible linear bit transformation. Its inverse is linear too, so both forward and inverse degrees are preserved. This also applies to the least degree on a restricted set of valid reports, by transporting any extension and transporting back.

## An exact test at every even length

For $k\ge5$ both raw degrees equal $k-2$ at odd $k$. At even $k$ both are $k-2$ if **some** $1\le b\le k-2$ satisfies
\[
 G_b=\sum_{x\in\{0,1\}^b}\operatorname{bit}_{b+1}
            \left(\sum_{i<b}2^i w_i x_i\right) =1\pmod2 ,
\]
and $k-3$ otherwise. This gives a finite arithmetic criterion using only residues of the weights at $b+2$ bits. Equivalently over $\mathbb F_2$, $G_b$ is the coefficient of $z^{2^{b+1}}$ in $\prod_{i<b}(1+(1+z)^{2^i w_i})$, taking nonnegative residue representatives. The coefficient formula follows from binary expansion of $(1+z)^s$.

The [LV carry test](campaign55_returndigits.md#why-the-binary-inverse-needs-carries) supplies the lower bounds and kills the sole possible degree $k-1$ term, using $w_0\equiv1\pmod4$. The same full lower monomial on bit $k-2$ vanishes. A triangular coordinate has its own variable only linearly. Thus any degree $k-2$ term must be in the top bit and omit one of $0,\ldots,k-2$. Omitting position zero fails by $w_1\equiv1\pmod4$.

For an omitted position $b>0$, set it and the top variable to zero and vary every other variable. The parity of the answers is precisely the desired coefficient. With the lower sum $s$ fixed, the high inputs at $b+1,\ldots,k-2$ enumerate the multiples of $2^{b+1}$ once modulo $2^{k-1}$, with some choice of lifts. Adding $s$ changes the top parity total by $\operatorname{bit}_{b+1}(s)$, by counting crossings of the top bit. This also holds with no high inputs. The prior sum cancels over the even number of lower assignments.

For the inverse, vary the low output bits instead. They recover the same set of lower inputs bijectively and impose $x_b=\operatorname{bit}_b(s)$. The unconstrained high inputs again run over all assignments, and the top input cancels the top bit of the partial sum. Replace $s$ by $s+2^bw_b\operatorname{bit}_b(s)$. The difference in the test is $((w_b+1)/2)\operatorname{bit}_b(s)$ modulo two. For $b=1$ the bit is zero. For $b\ge2$ its sum vanishes by the full lower monomial test at $w_0\equiv1\pmod4$. Thus the forward and inverse criteria agree.

For a short simultaneous certificate, let $\alpha$ be the unit root of $T^2-T+4$. It is one modulo four. The [gain formula](campaign56_gainlaw.md) replaces $w_i$ by $(2-\alpha)\alpha^{k-i-1}$ in every $G_b$ with $k\ge b+2$, since the error after scaling has valuation at least $i+2(k-i)-1$. Therefore $G_b$ depends only on $k\bmod 2^b$. The checker lifts only even classes surviving each earlier test. Through $b=20$, only **192 of 524,288 even classes** survive. The smallest positive survivor at this depth is 744. The earlier account omitted this class. Together with the direct checks of shorter lengths the depth-twenty certificate covers every even $12\le k<744$. The [next campaign](campaign57_omissions.md) tests 744 independently and goes beyond 14,312. The lengths 6, 8, 10 give $k-3$. Surviving classes require further tests. Survival at twenty alone is no assertion of a smaller degree.

Dividing $Y$ by its last-switch odd coefficient instead gives the [normalized chart](campaign56_calibration.md). Its degree is exactly $\max(1,k-3)$ each way. Bit zero passes unchanged and the remaining $k-1$ places start with weight $\beta/2\equiv5\pmod8$. Use the same full monomial exclusion and the LV second-bit test there.

## Best complete schedules

Allow both marks in each pair to be powers with exponents from zero through $k$. By the [classification](campaign55_returndigits.md#reverse-classification), after arranging the input by valuation every choice is independent, with
\[
 w_i\in\mathcal W_t=\{\pm(2^{t-r}u_r-u_t)\bmod 2^t:0\le r<t\},\qquad t=k-i.
\]
The degree in **each** direction is at least
\[
 \max\left(1,\max_{t\le k}\{t-\max_{w\in\mathcal W_t}v_2(w-1)\}\right)
\]
using $v_2(0)=\infty$. Restrict to that tail and use the first additional one of $w$ in the LV test. If its position exceeds $t-2$, only the linear lower bound is needed. The archive gives legal ordered exponent pairs attaining this bound simultaneously at every length below.

| $k$ | Consecutive | Normalized | Minimum over complete schedules |
|---|---|---|---|
|1 through 4|1 each|1 each|1 each|
|5 through 8|3,3,5,5|2,3,4,5|2,2,3,3|
|9 through 12|7,7,9,10|6,7,8,9|6,6,6,7|
|13 through 17|11,12,13,14,15|10,11,12,13,14|10,10,11,11,14|

For arbitrary $k$ the following finite recurrence decides any proposed degree cap $D<k$ in either direction or jointly. The optional routine `find_schedule` implements this search for small grids. The witnesses above require only replay, without a search. Put $d=k-D$. At precision $h$ the state specifies each shifted weight modulo $2^h$. Initially force the identity through $d$ bits. At $d\le h<k$ compute bit $h$ of the partial sum on lower inputs with these residues. For the inverse reindex the same answers by the lower output permutation. Reject if a required degree exceeds $h+1-d$. Otherwise try each refinement of the weights by one bit consistent with their finite choice sets. Accept if a full branch survives.

To see exactness, any nonconstant monomial of the carry into position $h$ propagates to a monomial of degree one higher at $h+1$, by multiplying by the new variable $x_h$. Toggling it changes the next carry by the current carry plus a constant. For the inverse, toggling $y_h$ toggles $x_h$ and gives this same derivative after reindexing. Thus every earlier bound is necessary. For $h<d$ all carries must be zero, forcing the initial residues. At $h\ge d$ newly revealed bits of lower weights contribute only linear terms of the lower inputs, whose inverse expressions already have degree at most $\max(1,h-d)$ by the preceding tests. They cannot change whether the current cap holds. At the final precision all bits meet the desired cap. This gives an exact minimization rule without a closed formula for the optimum beyond the certified grid.

## One additional bit

With the original marking, report $2^k$ times the **unreduced** calibrated log modulo $2^{k+1}$. Its extra bit reads the parity of the integer part. In a separate experiment replace marks $2^j,2^{j+1}$ by $2^{j+1},2^{j+2}$, use the same calibration convention and report the fractional grid at precision $k+1$. The lower $k$ bits in either experiment are still bijective on inputs. These instruments require either a different physical observable or a changed marking.

Let $y$ denote those lower bits and $g(y)$ the extra one on a legal report. A target inverse bit $f(y)$ has an ambient extension of degree at most $d$ precisely when it can be written $p(y)+g(y)q(y)$ with $\deg p\le d,\deg q\le d-1$. To check, keep only the coefficients above $d$ in the multilinear basis and test membership in the span of $g$ times every monomial of degree below $d$. This is an exact rank test over $\mathbb F_2$. The unobserved half of the ambient cube is unconstrained.

| $k$ | Integer parity, forward | Inverse ignoring / using bit | Changed marks, forward | Inverse ignoring / using bit |
|---|---:|---|---:|---|
|5|4|3 / 3|3|2 / 2|
|6|4|3 / 3|5|4 / 3|
|7|6|5 / 4|5|4 / 4|
|8|6|5 / 4|7|6 / 5|
|9|8|7 / 5|7|6 / 5|
|10|9|7 / 6|9|8 / 6|
|11|10|9 / 6|10|9 / 6|
|12|11|10 / 6|11|10 / 7|

## Transfer cube

The consecutive family first exceeds cubic degree at seven. Set every unlisted switch to zero and vary $(0,2,3,4)$ in that order, first coordinate fastest. The top output string is `0100101110110000`. After unit normalization, varying $(1,2,3,4)$ gives `0110101001101110`. Both have odd parity, and the Gray top bit is unchanged. The transferred claim is an exact fourth difference on these declared Boolean cubes. Any comparison on a different physical system still requires all sixteen legal assignments and its own output verification.
