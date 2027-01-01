# Moving a tied chart before or after taking the product

[Three orders](campaign63_frame.md#a-gain-after-the-first-command) · [Fixed gain experiment](campaign64_faces.md#removing-both-gain-labels-on-the-tied-jones-chart) · [Forecast](campaign65_forecasts.md)

Keep the commanded Jones values $P=2^{10}u,Q=2^{10}v$ with odd $u,v$, and the reversed assignment as the alternative. Keep a single unknown odd gain $g$, and order sign $\sigma$. Let $\delta=v_2(u^2-v^2)$, at least three, with infinity allowed. Change coordinates by the triangular integral chart
\[
                        (a,b)\longmapsto(a+tb,b),\qquad t\in2^k\mathbb Z .
\]
This is a calibrated model of **reading** transported coordinates. A shear need not be a multiplicative automorphism of any of the orders. The test concerns the coefficients in the marked integral basis. It assumes commanded values without asserting existence of solutions to the Jones equations.

| Available at precision $2^e$ | $k>\delta$ assignment date | $k\le\delta$ assignment date |
|---|---:|---:|
| $A=g(P+tQ), B=gQ$ | $11+\delta$ | never |
| Also the product $\sigma AB$ computed in the new chart | $11+\delta$ | never |
| Instead the transported old mixed coefficient $\sigma g^2PQ$ | $11+\delta$ | $21+\delta$ |

Indeed for $d=e-10>0$ the two coordinates fix their normalized ratio $u/v+t$ modulo $2^d$. The opposite assignment agrees exactly when the chart difference can absorb $u/v-v/u$, namely when $\min(d,k)\le\delta$. Equality of the second readings then forces $g'/g=v/u\bmod 2^d$ and permits that ratio. A new product adds nothing about assignment. The old product at $e>20$ requires $(v/u)^2=1$ modulo $2^{e-20}$, giving the last row. Even allowing the other sign cannot delay this threshold since an odd square is one modulo eight. At $e\le10$ the first two readings vanish, so no earlier distinction was overlooked.

For the old product the sign is visible at 22 as before, because its reduced unit modulo four is $\sigma uv$. For the new product a known pair $A,B$ reveals sign precisely at $2+v_2(A)+v_2(B)$. With $k\ge1$ this is again 22. With unrestricted shear the first reading can vanish at any fixed finite precision. Thus an unchanged parity restriction and a moved measurement date can change the assignment price while preserving the order price.

Conversely, repeated presentations of the same commands and gain under unrelated shears cannot restore the missing assignment from post-chart products when each $k\le\delta$. Measuring the difference between two chart parameters still allows a common shift. Pinning one parameter modulo $2^{\delta+1}$ restores the fixed-chart date. For $r$ independent installations with $\delta$ finite and the hidden regime, choose the indistinguishable pairs independently. Exact early advice costs $r$ bits for all assignments, even if the late request names just one. In the pre-chart product model all $r$ bits become unnecessary at the indicated later date. A hidden arbitrary change of both coordinates or of the multiplication table itself would require separate hypotheses.
