# LVI · Two strict pressure gaps and a displaced derivative measurement

[Predictions](fiftysix/history_forecasts.md) · [Computation](fiftysix/seam.py) · [Certificate](../artifacts/campaign56/seam.json) · [Checks](../test_composition56_seam.py)

## Reading one clip from another

On ring 32 move the reading seam forward by two sites and keep the next 85 sites. Raising the centre from one to two moves the window from $3972,\ldots,4056$ to $3973,\ldots,4057$. For each label use the eight shortcut bits and the [backward guard](campaign55_ringtrace.md). Both counts stay fixed at each guard. At 70 each clip excludes 4000, 4008 and 4010. At 94 only 4000 fails.

The old label leaving the window has four one bits, while the new label has three. Their required guard ceilings are 11 and 16. Thus for **any** linear inverse pair with direct slope magnitudes $a,5$ the change in derivative weight, multiplied by $(5a)^8$, is
$$
          5^5a^3-5^4a^4=5^4 a^3(5-a).
$$
It is $-135000$ on the old pair and $-960000$ on the new pair. Both predicted discrepancies occur. For $a=8$ one explicit continuous interpolation changes only $[4,5]$. On $[4.25,4.75]$ use $8(x-4.5)+5$, joining by straight lines to $(4,2)$ and $(5,8)$. The other branch on $[5,6]$ remains $33-5x$. All shortcut values at integers persist.

**The complete-period heat comparison can reverse.** For the passing labels let $z$ count zero bits and $\mu$ be the mean. The scaled average is $\mathbb E[(5/a)^z]$. The fair independent, mean-matched independent and [random cube](retrospective/dimension.md) controls are
$$
 \left(\frac{a+5}{2a}\right)^8,\qquad
 \left(1-(1-5/a)\mu/8\right)^8,\qquad
 (2-5/a)^{-\mu}.
$$
The last uses dimension $2\mu$, unit spacing and time $\log(a/5)$. The code compares integer powers after clearing the denominator of $\mu$. All eight means lie strictly below both matched controls. Only at $a=6$, centre one, guard 70 does the clipped mean exceed the complete fair control. In particular at the new slope, centre one and guard 70 it is between .186566 and .186567 against .189927 to .189928. Conditioning the **complete** alphabet still raises the mean as in LV, by monotonicity under changing zero to one. The moving clips are not product measures.

## Choosing an analytic interpolation

Use the [three real entire interpolations](campaign55_ringtrace.md#holding-integer-jets-fixed) with equal seventh jets. At the endpoint 5 of the inverse composition let
$$
 e_\sigma(B,C)=
 \left|\sum_{n\in B}|L_{w(n),\sigma}'(5)|
      -\sum_{n\in B,\ \mathrm{guard}(w(n))\le C}|L_{w(n),\sigma}'(5)|\right|.
$$
This is the absolute anchored error from dropping rejected sites. Only rejected words require inversion. Use the same outward bisection and derivative enclosure as in LV.

| Guard | $10^9 e_{-1}$ | $10^9 e_0$ | $10^9 e_{+1}$ |
|---:|---:|---:|---:|
| 70 | (38.20,38.21) | (97.10,97.11) | (249.96,249.97) |
| 94 | (12.65,12.66) | (32.24,32.25) | (83.70,83.71) |

The predicted negative sign wins for either centre. The choice of loss matters. If endpoint error means the absolute **change on replacing one boundary label by the other**, the smallest is instead sign zero. For signs $-1,0,+1$ the signed changes at either guard, in the same units, are in $(-5.60,-5.59),(-.96,-.95),(28.10,28.11)$. If one takes the error of this change relative to the unguarded change, all three errors are exactly zero since both boundary labels pass. The archive keeps the boundary terms and rejected sums separately to expose these controls. Integer jets alone cannot select even the direction of the analytic change.

## Weighted pressure on the two infinite calendars

For each guard $C$ keep the [LV calendar metric and pressure](campaign55_ringhistory.md). A complete word of bits has weight $9^{\#1}/4^{|w|}$, and time is shortcut length or that length plus the number of ones. For $P_C=\limsup Z_k^{1/k}$, with $Z_k$ the sum of weights at exact time $k$, the following are rigorous bounds.

| Clock | $C$ | Lower | Upper |
|---|---:|---:|---:|
| Shortcut | 70 | 2.4999901854 | 2.4999909618 |
| Shortcut | 94 | 2.4999956440 | 2.4999960447 |
| Ordinary | 70 | 1.6301147753 | 1.6301197790 |
| Ordinary | 94 | 1.6301523428 | 1.6301553179 |

In particular the guards give **strictly different dimensions on both clocks** by applying $4+\log_2 P_C$ to each pair of bounds. This addresses the exponentially discounted radius metric. The faster discount $2^{-i^2}$ gives the [address dimension plus four](campaign55_ringhistory.md) instead and the analytic strip derivative is a separate observable.

For a proof round heights to the mesh $1/N$ with $N=64$, on $[1,C]$. Start at one and process letters from the end. Letter zero sends integer numerator $h$ to $2h$ and costs one tick with weight $1/4$. Letter one sends it to $(2h+N)/3$ rounded up for an inner approximation and down for an outer approximation. It costs one or two ticks, with weight $9/4$. Drop any transition exceeding the guard. Both maps are increasing in height, so every word in the inner test passes, and every passing word belongs to the outer test.

Let $T$ sum the destination values times the transition weights. For an ordinary odd step take its full weight immediately, arriving in a second copy of the destination with a single unit-weight step back to the ordinary copy. Then $(T^k\mathbf 1)(1)$ counts all paths with complete endpoints at $k$, plus possibly those in the middle of the extra step. Such an unfinished path extends uniquely to a complete path at $k+1$ without changing weight. This does not change the limit superior of the $k$th roots.

For any strictly positive vector $v$, iterating $\ell v\le Tv\le u v$ gives pressure in $[\ell,u]$ for that graph by comparison with the constant vector. No recurrence or spectral simplicity is required. The panel generates a positive test vector by iterating the **integer** operator $4T$ from the constant $10^{10}$, rescaling after each of 280 steps by
$$
   w_i\mapsto \left\lfloor10^5 w_i/\left\lfloor\max w/10^5\right\rfloor\right\rfloor.
$$
The maximum before rescaling stays below $10^{12}$, so all these operations fit in signed 64 bits. Only the final component ratios enter the certificate. Those are bounded outward in arbitrary precision at scale $10^{10}$. Use the minimum from the inner graph and the maximum from the outer one. A small independent version checks the timing and rounding conventions on a different mesh.

Run `python -B -m composition.campaign56 seam` and `python -B -m unittest test_composition56_seam`.
