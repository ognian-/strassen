# Two accumulation values in each metric

[Prediction](fiftysix/order_eight.md) · [LV growth theorem](campaign55_matched.md) · [Companion complex experiment](campaign56_compasspairs.md) · [Numerical control](fiftysix/twolimits.py) · [Tables](../artifacts/campaign56/twolimits.json) · [Checks](../test_composition56_compasspairs.py)

For each of the two metrics write $\Delta(w)$ for the supremum of the dimension discrepancy over the LV periodic rings with matched cyclic powers and window distributions through $w$ sites. The normalization $N(w)=w\alpha^w\Delta(w)$ has **at least two distinct positive accumulation values** in each metric. We can prescribe their ratio exactly. The argument does not require the supremum to be attained.

Each outer letter 2 or 4 alternates with the compulsory 3. On $2k-1$ sites the windows beginning on an outer letter give all $k$-letter outer counts. These determine the full $2k$-site counts starting in either phase. Hence exactly the same pairs are admissible and
\[
   \Delta(2k)=\Delta(2k-1),\qquad
   N(2k)=\alpha\frac{2k}{2k-1} N(2k-1).
\]
The LV two-sided bounds keep the normalized sequence bounded above and away from zero. Along any convergent odd subsequence with limit $u$, its successor has limit $\alpha u$. In particular the ratio of upper to lower limit is at least $\alpha$. This rules out a single asymptotic constant even under the full power requirement.

## Explicit values for one family

The [LV alternating substitution](campaign55_matched.md#matching-lower-bounds-even-under-full-power) has a computable pair of limits. Use odd $m$ and the two words `222224242244` and `222242224244`. Substitute alternating strings of length $m$ beginning at the specified value. Reinsert every 3. On this family the last matched window has length $w=4m+2$. Normalize the actual discrepancy of this pair at $w$ and $w-1$. The limits are the following, rounded for display.

| Metric | $\alpha$ | Odd limit | Even limit |
|---|---:|---:|---:|
| Plane | 2.414214 | 0.01225141 | 0.02957751 |
| Binary address | 2.431412 | 0.00211375 | 0.00513941 |

These are lower witnesses for the corresponding subsequence upper limits of the supremum problem. A larger optimal family is possible.

Write $t=\log z$, $c=z+z^{-1}$, $\alpha+\alpha^{-1}=\sqrt{c^2+c+2}$, $\kappa=(1+c)/(\alpha+\alpha^{-1})$ and $B=(1-\kappa^{-2})^2$. For the two normalized substitution matrices the traces are $\kappa(\alpha^m+\alpha^{-m})$ and the trace of their product is $\alpha^{2m}+\alpha^{-2m}$. In the symmetric basis their limits after division by $\alpha^m$ are positive rank-one operators with sole nonzero eigenvalue $\kappa$. This follows also by writing each product as a power of the alternating pair times one extra symmetric matrix. The error is $O(\alpha^{-2m})$ locally uniformly, with derivative error $O(m\alpha^{-2m})$ in $t$, from the two simple eigenvalues. The squared overlap of the two limiting unit lines is $\kappa^{-2}$ by the product trace. Both cyclic words have six changes. Thus each normalized total trace is $\kappa^6\alpha^{12m}(1+O(\alpha^{-2m}))$.

The LV trace difference identity gives leading difference $\kappa^2(\kappa^2-1)^2\alpha^{8m}$. Division by the common leading trace and passage to the larger eigenvalue give log gap $B\alpha^{-4m}(1+o(1))$. At $z=1$ the dimension gap divides this by $24m\log(3/2)$. The even limit is therefore
\[
        L_{\rm plane}=\frac{\alpha^2 B}{6\log(3/2)} .
\]

For addresses let $t_a$ solve $7t_a+\log\alpha(e^{t_a})=0$, let $d=(d/dt)\log\alpha(e^t)|_{t_a}$ and $D=7+d$. The derivative bounds of LV give $D\ge6$. Each pressure zero satisfies
\[
    t_m=t_a-\frac{\log\kappa}{2mD}+O(m^{-2}).
\]
Indeed the normalized growth contributes $(\log\kappa)/(2m)$ beyond the alternating pressure, by the leading trace estimate. Substituting at one zero, dividing the pressure gap by the derivative at an intermediate point and converting to bits yields
\[
        L_{\rm address}=
       \frac{\alpha^2 B\,\kappa^{2d/D}}{3D\log2}.
\]
All factors are evaluated at $t_a$. Freezing the exponential base at its limiting value before evaluating the finite pressure zero would omit a factor about 0.99808424. Both odd limits follow by division by the respective $\alpha$.

The decimal computation checks the actual matrix products independently of the trace identity through $m=39$. Its rows supply $m$, normalized even value, ratio to the limit and scaled first trace divided by $\kappa^6$. These are numerical checks. The limits follow from the argument. Dimensions refer to the closed sets of all allowed sign histories in the indicated metrics. One periodic orbit is finite, and the countable collection of individual periodic histories still has Hausdorff dimension zero.
