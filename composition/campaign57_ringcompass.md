# Sending the compass words through the interlaced clock

[Prediction](fiftyseven/extremes.md) · [Local extremizers](campaign57_armlimits.md) · [Earlier substitution](campaign55_matched.md) · [Integer identities](fiftyseven/ringidentity.py) and [checks](../artifacts/campaign57/ringidentity.json) · [Pressure](fiftyseven/ringcompass.py) and [values](../artifacts/campaign57/ringcompass.json)

The low-order gain agreement of the [compass pairs](campaign57_tenth.md) does not determine the size of their growth-rate discrepancy on the ring. Even identical raw trace **differences** give different asymptotic answers there.

## A necessary price for a second power match

Use the notation of the [four arms](campaign57_armlimits.md). For $\tau_i=x_ix_{i+1}$, the difference of the lag-two correlations is $4\Delta(A+B)=8\Delta A$. This follows by expanding the two factors $1-2I$ and using equality at lag three of $x$. Global alternation of signs simply negates $\tau$. Hence **no positive leading term in the two-width construction is possible if the base signs also match the powers of their neighboring products**.

The obstruction survives stretching. For a common width $m$, the neighboring products within a block are fixed by the dwell convention. On a boundary they are the old neighboring products up to a common sign. At lag $2m$ the boundary terms read exactly the old lag two. For alternating widths $m,m+1$ use lag $2m+1$ instead. All nonboundary positions again contribute equally. Conversely in a uniform substitution, full equality of both powers survives because each sign polynomial is replaced by the original at $X^m$ times a common polynomial. On the products, only the last position in each block varies and the means agree. These assertions are on the variable positions. The inserted 3 participates in the growth calculation.

## Trace and time

Take the actual two-letter products after each prescribed block, writing $x$ for their common trace and $y$ for the trace of their product. Set
\[
 R=-x^2(y-2)(x^2-y-2)^2.
\]
Write $k$ for the last matched outer window at width one and $d$ for the weighted degree of the trace difference, with weights one for $x$, two for $y$. The length 12 row uses the two LV words in their original order. The length 16 row uses the first compass pair and length 32 its direct interlacing. The other three use the binary words of [the joint-power search](fiftyseven/doublepower.py).

| Outer period $n$ | $k$ | Neighboring powers | Trace difference divided by $R$ as a polynomial | $n-d$ | $2(k-1)$ |
|---:|---:|---|---|---:|---:|
|10|4|Equal|0|infinite|6|
|12|3|Different|1|4|4|
|16|2|Different|$x^2-y$|6|2|
|18|3|Equal|1|10|4|
|22|2|Equal|$(y-2)(y-1)(x^4+(y-2)x^2+1)$|6|2|
|32|2|Equal|$(x^2-y)(x^2y-x^2-y+2)$|18|2|

The table is an exact polynomial calculation. In the span $I,C,H,CH$ use $C^2=xC-I$, $H^2=xH-I$ and $HC=x(C+H)+(y-x^2)I-CH$. The four coefficients have weighted degrees at most the length minus $0,1,1,2$ respectively. Taking traces costs at most those same weights. The rectangular integer grid of $(n+1)(\lfloor n/2\rfloor+1)$ checks is therefore sufficient by interpolation.

At width $m$ the last matched ring window is $w=2((k-1)m+1)$. Through $(k-1)m+1$ outer letters each starting offset visits at most $k$ old letters. At the next length only the offset beginning at the last letter of a block can meet $k+1$. Its record is injective on the original letters, for either a constant or alternating block, and all other contributions already agree. Restore both possible starting phases of the compulsory 3.

For alternating blocks of odd width, $x=K(\alpha^m+\alpha^{-m})$, $y=\alpha^{2m}+\alpha^{-2m}$ as in [LV](campaign55_matched.md#matching-lower-bounds-even-under-full-power). Each total trace has order $\alpha^{mn}$ with positive leading coefficient. For repeated-letter blocks the corresponding base is the individual Perron value $\rho>\alpha$ since $1+c>\sqrt{c^2+c+2}$. The normalized limits of the two matrices are positive rank-one operators, so the same estimate holds with $\rho$ and $y=O(\rho^{2m})$. In either case the log gap is at most a constant times the base to the power $-(n-d)m$. The dimension gap divides by a length proportional to $m$. In the address metric use this estimate at one finite zero and the lower bound six on the pressure slope. The zero is at most the alternating zero, so its exponential base is at least the one used to normalize. For constant blocks the strict improvement in that base is uniform on the compact range of zeros.

Thus only length twelve with alternating dwell has a nonzero normalized limit in this table. At eighteen even the **entire raw numerator** is unchanged from twelve, while the six extra outer blocks suppress the normalized result. At ten the traces agree for all substitutions of equal trace. The [exact sign checks](../artifacts/campaign57/ringcompass.json) use integer growth counts at one and disjoint dyadic pressure brackets, with the normalized decimal sizes as a separate check. At 32 and alternating width five, 130 bits of root bracketing did not resolve the sign. At 224 bits it is negative. The measured normalized address difference is about $-1.22\cdot10^{-35}$. The calculation does not give a new universal upper bound with both powers matched.
