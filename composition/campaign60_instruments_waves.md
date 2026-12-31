# LX · Conditional wave measurements on two new seven-ring bands

[Integer instruments](campaign60_instruments.md) · [Frozen choices](sixty/instruments.md) · [Angular recovery](campaign60_instruments_angles.md) · [Wave calculation](sixty/instruments_waves.py) · [Site and comparison totals](../artifacts/campaign60/instruments_waves.json)

## The earlier failed predictions remain in the comparison

The [LVI reverse tests](campaign56_waveblind.md) had zero corrected passes in 80. The [LVII forecast](campaign57_waveinside.md) lost on both scaled cumulative bands, with negative cross terms at origin one after removing the eight means. At [LVIII](campaign58_horizons.md#centred-integer-data-on-new-bands) the scaled cumulative gains with means taken out were positive on the first new window and negative on the second. At [LIX](campaign59_spiralfield.md#cumulative-signs-with-and-without-a-trend) both were positive before and negative after removing the cellwise linear trend. The earlier [LX angular check](campaign60_measured_angles.md#a-measured-loss-on-the-actual-square-spiral) then had **positive scaled prime gain above both controls on both windows and at both origins** after removing cell means alone. The angular component lost at the first origin opposed the positive total.

Use two additional bands of seven complete rings centred on $180\cdot71=12{,}780$ and $180\cdot73=13{,}140$. The forecast was deliberately stronger. Require positive gain for the scaled list above both its $+.01$ and its next-ordinate comparisons on **detrended reversal-odd prime data**, at both origins on both bands. One failure defeats it. Keep the cumulative, fixed-list, odd-only, triple and angular comparisons separately.

## Data and normalization

Ring $r$ starts at label $(2r-1)^2+c$ for origin $c=1,2$ and has $8r$ consecutive labels. This gives 715,680 and 735,840 labels per origin. The two origins in a window overlap except for the first and last labels of their union. At integer $n$ write $x=n+1/2$. Let $W(n)$ have height $15/4$ on units modulo 30 and zero elsewhere. Write $B(n)=\sum_{j=1}^{n\bmod 30}(W(j)-1)$. Keep the historical cumulative field
\[
 Y(x)=\frac{\psi(n)-x+\log(2\pi)+\tfrac12\log(1-x^{-2})-B(n)}{\sqrt x}.
\]
The starting and ending sums use the [older quotient recurrence](fiftyeight/_horizons_waves.py), and only these new union windows receive sitewise prime and prime-power data. The prime field is $[\text{prime }n]\log n-W(n)$, with the odd-site restriction taken before fitting its means. Beyond the arc means this restriction gives identical gains to the full prime field, since both fields and forecasts vanish on all even cells.

Use the [actual lists](../artifacts/campaign57/wavekey.json) in the order fixed, fixed shifted, fixed next, scaled, scaled shifted, scaled next. Each uses eight ordinates. The fixed lists begin with the first positive ordinates. The scaled lists use the ones originally selected on bands starting 5,632 and 6,400, in order, without any fitting to the new radii.
\[
 P(x)=-\sum_\gamma\frac{\cos(\gamma\log x)+2\gamma\sin(\gamma\log x)}{1/4+\gamma^2},
 \qquad G(x)=\sqrt{x}P(x).
\]
The cumulative prediction is $P(x)$ and the prime prediction is $W(n)(G(x)-G(x-1))$.

**Numerical correction.** Subtracting two cumulative values of much larger magnitude can obscure the prime gain. The step for a single $\gamma$ is the integral of $-2\Re t^\nu$ over $[n-1/2,n+1/2]$, with $\nu=-1/2+i\gamma$. Use
\[
              -2\Re\left[n^\nu\left(1+\frac{\nu(\nu-1)}{24n^2}\right)\right].
\]
The absolute remainder is at most $2|\nu(\nu-1)(\nu-2)(\nu-3)|(n-1/2)^{-9/2}/1920$ by integrating through cubic order. Reduce the long phase once per ring at extended precision and use short logarithmic increments. The isolated pilot overflow in $24n^2$ was corrected before the two full runs and recorded with the forecasts. A [55-decimal check](../test_composition60_instruments.py) compares against direct integrated differences. The archived central radii also compare to the older subtraction. Scores here are floating-point diagnostics.

## What conditioning preserves

Compare target $y$ and forecast $z$ with gain $(2\langle y,z\rangle-\|z\|^2)/\|y\|^2$. Both amplitudes are fixed. Take out eighth-arc means, then in a second comparison arc-by-residue means, then the linear position in each such cell as well. Split the result orthogonally into the even and odd parts under reversing each sorted cell. Conditioning on the full even part leaves these independent sign changes as legal operations on the odd part. Linear detrending commutes with reversal. Even and odd **numerators and denominators** add to those before the split. The normalized gains generally do not.

For $z$ equal to the scaled zero forecast, compare against $v=0$, its shifted forecast, and its successor forecast. For each cell let $b_i=\langle y_i^-, z_i^- - v_i^-\rangle$. Under cell reversals the cross term ranges from $-\sum |b_i|$ to $\sum |b_i|$, with variance $\sum b_i^2$ for fair independent choices. The gain difference on the odd part is twice the cross term less the fixed difference of squared forecast norms, divided by the fixed target energy. On each ring we also reverse all cells together and count all $2^7$ sign patterns, ties included, at or above the observed cross term. These are ranks on a specified orbit of legal permutations. There is no assumption of a uniform law for the arithmetic field. With the predeclared factor 12 covering three directional comparisons at two origins in two windows, even the smallest possible adjusted proportion $12/128$ exceeds 5%. The ranking check cannot certify a 5% discovery on these bands.

For the third-order comparison use the [historical procedure](fiftyseven/waveinside.py) at radii divisible by three. Six sites are spaced by $4r/3$. Each of the four portions of starts preserves its arc pattern. Compare the twenty exact triple masks against the wheel baseline $W(n)/\log n$ and the adjustment multiplying it by $1+G(x)-G(x-1)$. Centre the four portions for each mask, recomputing the target after a seeded within-cell permutation. This is a separate nonlinear control.



## What actually happened

**The scaled prime prediction failed all twelve directional comparisons.** After removing the linear trends and conditioning on the whole even component, the gain is negative, below the translated forecast and below the successor forecast in each of the four cases. The signed cross term itself is negative. Even a free strictly positive amplitude would worsen squared error there.

The following gains are multiplied by $10^{10}$. Counts are the number of the 128 whole-ring reversal choices at least as favourable to the scaled zero list as the observed choice, against zero, translation and successor in that order. Every multiplicity-adjusted proportion equals one.

| Centre | Origin | Scaled | $+.01$ | Next | Counts |
|---:|---:|---:|---:|---:|---|
| 12,780 | 1 | −2.147 | −1.784 | 1.803 | 95, 86, 100 |
| 12,780 | 2 | −2.188 | −1.829 | 1.985 | 96, 86, 101 |
| 13,140 | 1 | −7.620 | −7.334 | −0.145 | 127, 82, 115 |
| 13,140 | 2 | −7.693 | −7.394 | −0.353 | 127, 82, 115 |

At the second centre and origin one the scaled odd cross term is $-0.002320$. Its individual-cell reversal range is approximately $[-0.018542,0.018542]$ with variance $1.65\cdot10^{-6}$. The even cross term is $+0.007000$. That is the reason the detrended aggregate can have the other sign. None of the very small fixed-list odd gains supplies the predicted joint win. These are near $10^{-18}$ on the primes and should not be read as precise relative measurements.

Here the **scaled prime** gains at origin one are multiplied by $10^9$ and each column has its own residual denominator.

| Centre | Eight means | Odd sites, eight means | Cell means | Full detrended | Even part | Odd part |
|---:|---:|---:|---:|---:|---:|---:|
| 12,780 | 107.0 | 70.16 | 5.756 | −3.444 | −6.659 | −0.215 |
| 13,140 | 39.70 | 24.80 | −1.147 | 0.766 | 2.283 | −0.762 |

At cell means alone, translation beats the original on the first new window and the next list beats it on the second. Thus the original two-window success also fails on its **original** comparison. In the two inherited angular cycles on each side of the central radius, the missing numerator divided by the band target energy at cell centring was $+2.72\cdot10^{-11}$ and $-6.36\cdot10^{-11}$ in band order. These signs follow the corresponding totals, unlike the earlier LX comparison. These are projections on the specified inherited cycles alone. At origin two all their endpoints are even composites with zero wheel weight. Their actual signal and predictions vanish.

**Cumulative and higher-order controls.** Values below are scaled-list gains at origin one multiplied by $10^6$.

| Centre | Cumulative after cell means | Detrended | Reversal-odd | Odd translation | Odd next | Triple | Triple translated | Triple next | Triple under seeded shuffle |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 12,780 | 304.6 | −13.69 | −1.394 | −1.005 | 11.10 | 13.13 | 17.43 | −6.13 | −29.4 |
| 13,140 | 329.3 | −61.34 | 8.360 | 8.221 | 7.620 | −5.82 | −1.61 | −1.16 | 25.1 |

The cumulative sign changes on detrending, as expected. At the second centre the cumulative odd part beats both controls. In the three comparisons the whole-ring counts are 2, 63 and 60, also at origin two. Its positive result against zero therefore gives little evidence of a frequency-specific advantage over these displaced lists. A change of measurement from cumulative fields to prime jumps changes the winner on exactly these sites. Triple gains fail to beat the translation in both windows. The shuffle comparison is one legal control, with no error probability attributed to it.

The quotient recurrence counts 35,213 and 36,300 new primes on the unions of the two origins. The endpoint discrepancies are below $1.4\cdot10^{-9}$ in the unscaled sum. At the central radii the stable computation differs from direct subtraction by at most $1.05\cdot10^{-9}$ in an unweighted step and $2.46\cdot10^{-14}$ in a cumulative forecast. This comparison is a diagnostic of cancellation. It gives no certified interval on the gains.

**Reverse transfer.** The [joint angular result](campaign60_instruments_angles.md) separates information retained by an observation from its contribution to a chosen score. In the new test there is a stronger reason to split the field than a change of rank. At the second window the even part alone makes the prime gain positive. An angular ambiguity need not survive the conditioning for the chosen projection to change that answer. A further prospective test should remove the two projected angular cycles from the odd part before scoring on new addresses, retaining the full signed energy of the discarded component. No general frequency law for integers is inferred.
