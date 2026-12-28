# LVI pilot · Which direction survives the arithmetic measurement?

[LV pressure calculation](campaign55_pressure.md#a-return-test-on-the-integer-preserving-branches) · [Cyclic powers](campaign55_ulamsigns.md) · [Exact calculation](lvi_pilot/guardlength.py) · [Checks](../test_lvi_guardlength.py) · [LVI plan](campaign56_plan.md)

The two closed schedules **AAABBABB** and **AABAABBB** agree on cyclic velocity and speed-squared powers. The guarded transfer from LV gives them equal two-variable Mahler measures. Fixing an orientation by substituting **any odd integer greater than one** separates the resulting one-variable lengths, even with zero realized cokernels at every place. The sign of the comparison reverses when we charge the same denominator to both words. At even arguments the second word has a whole tower of possible 2-primary lengths.

The polynomial statements below use ordinary arithmetic. For their interpretation as counting lengths we use [Synthetic arithmetic cohomology II, Theorem 9.20, pp. 60–61](https://raw.githubusercontent.com/openai/math/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/Synthetic-arithmetic-cohomology-II-Comparison-to-Galois-cohomology-December-25-2026/paper.pdf#page=60). On the paper's rank-one reference lattice with its specified shifts, a nonzero integral Laurent polynomial gives length equal to its logarithmic Mahler measure. At $p$ the primary part has length $v_p(\text{content})\log p$. For primitive polynomials the realized cokernels vanish and all finite reductions of the map are invertible. This interpretation depends on the paper's theorem.

## Why averaging loses the distinction

For a word of $k$ switches concatenate the squared speeds $(1,4,8,1)$ for A and $(1,8,4,1)$ for B, then append $16k^2$ for the chord. Index the resulting list $E$ from zero modulo $n=4k+1$, with $7$ coprime to $n$. After the common scalar has been removed in the LV two-branch guard, set

\[
 V_j=E_{7j+4}-E_{7j+3},\qquad
 M_w(x)=\prod_{j=0}^{n-1}
 \begin{pmatrix}1&x^{V_j}\\1&0\end{pmatrix},
 \qquad T_w(x)=\operatorname{tr}M_w(x).
\]

A cyclic trace selects an independent set of positions on the cycle, with weight $x^{\sum_{j\in I}V_j}$. Both index lists permute all positions, so $\sum V_j=0$ and $\det M_w=-1$. Thus
\[
 P_w(z,x)=\det(I-zM_w(x))=1-zT_w(x)-z^2.
\]

For **every** reverse-and-interchange partner $w^*$, $E^*_i=E_{-2-i}$. Thus $V^*_j=-V_{-j-9\cdot7^{-1}}$, using the inverse of seven modulo $n$. Reflection preserves the independent sets. Consequently $T_{w^*}(x)=T_w(x^{-1})$. Inverting the second coordinate preserves Haar measure on the two-torus, so the two primitive polynomials have identical logarithmic Mahler measure. A second torus average with the opposite orientation gives no new observation.

## One oriented integer test

Use subscripts 1 and 2 in the order of the opening pair. The lowest trace exponents are $-1060,-1057$. Put
\[
 A=x^{1060}T_1,\qquad B=x^{1057}T_2.
\]
Both have degree 2117, 230 nonzero coefficients and coefficient sum 7,881,196. They are reciprocal. For any integer $q>1$ take the two integral polynomials
\[
 Q_i(z)=q^{a_i}(1-z^2)-z C_i(q),
 \quad (a_1,C_1)=(1060,A),\quad (a_2,C_2)=(1057,B).
\]
These are new one-axis maps. We specialize the symbol and clear its denominator before taking a length. This operation requires a marked coordinate.

Since $A(0)=2$ and $B(0)=4$, both $Q_i$ are primitive for odd $q$. The roots have product $-1$ and one has modulus greater than one. The circle mean of $\log|z-r|$ is $\log\max(1,|r|)$, by expanding the logarithm about the larger term. The logarithmic Mahler measure is therefore
\[
 L_i=\log\frac{C_i(q)+\sqrt{C_i(q)^2+4q^{2a_i}}}{2}
     =a_i\log q+\operatorname{arsinh}(T_i(q)/2).
\]

Here is a finite sign certificate valid for every real $x>1$.

| Exact quotient | Degree | Positive coefficients | Minimum | Maximum | Sum |
|---|---:|---:|---:|---:|---:|
| $(A-B)/(x-1)$ | 2116 | 241 | 0 | 653004 | 23643588 |
| $(x^3 B-A)/(x-1)^3$ | 2117 | 2118 | 2 | 274820042 | 285790720864 |

To reproduce, start from the identity. Update each row $(a,b)$ to $(a+b,x^{V_j}a)$ and sum the diagonal after all 33 steps. Divide by $x-1$ by summing coefficients from highest degree down, dropping the last sum after checking it vanishes. Repeat three times for the second quotient. The [tests](../test_lvi_guardlength.py) also use the independent-set recurrence and multiply the quotients back. Six times the second sum recovers the difference of the LV third moments, second minus first.

Thus $A(q)>B(q)$ and $T_1(q)<T_2(q)$. Monotonicity in the first formula gives $L_1>L_2$. Monotonicity in the second gives
\[
       L_1-1060\log q < L_2-1057\log q.
\]
At three the respective gaps are approximately $+0.756793$ and $-2.539044$. Integer square roots bound $\exp(L_1-L_2)$ between 2.131430084320 and 2.131430084321. The adjusted comparison divides that ratio by 27.

For equal denominator charge we can compare $Q_1$ to $(q-z)^3 Q_2$ directly. Multiplication adds $3\log q$ by the circle mean and preserves primitivity for odd $q$. Simply multiplying $Q_2$ by $q^3$ instead gives the same total length but introduces finite primary terms. This supplies a control with a known change in local information. The adjusted sign is that of the guarded trace difference on the full positive ray $x>1$. The argument does not extend a local Taylor comparison of the Julia dimensions to all parameters.

## The exceptional even arguments

The same row updates give
\[
   A(x)=2+26x^3+\cdots,\qquad B(x)=4+2x+40x^3+\cdots .
\]
For even $q$, no odd prime divides either content. The first content is exactly two. For $4\mid q$ the second is four. For $q=2t$ with $t$ odd put $H(t)=B(2t)/4$. This integer polynomial reduces to $1+t$ modulo two and its derivative is odd. The second content has valuation
\[
              \min(1057,\ 2+v_2(H(t))).
\]
Indeed the other coefficients of $Q_2$ are $\pm q^{1057}$. There is exactly one $t$ modulo $2^h$ with $2^h\mid H(t)$ for every $h\ge1$. Start with 1 modulo two. Adding $2^h$ to a root toggles the next bit of $H$ by the odd derivative, so one of the two lifts always succeeds. Choosing the failing lift realizes each exact valuation up to the cap. The [checker](lvi_pilot/guardlength.py) tests both candidates at all 1,055 relevant levels. At $q=2$ the two primary lengths are $\log 2$ and $3\log 2$, and at $q=14$ they are $\log 2$ and $7\log 2$.

## What this adds to LVI

Keep the marked variable, the denominator convention and the resulting local primary data together. On fresh closed switch pairs, predict a difference from the first unequal odd moment of the independent-set weights. Test whether that sign survives on the whole ray, then ask which prime changes the primary length at the lowest precision. In reverse, use a residue class with a known vanishing threshold to choose a new guard measurement on the same physical pair. Check whether a continuous legal journey can acquire both the orientation and the required precision. This is a measurement on supplied integer schedules. No distribution law for prime positions or Selmer interpretation of these guard matrices follows.
