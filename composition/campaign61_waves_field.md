# LXI · Positive signed gains still lose the matched comparison

[Study](campaign61_waves.md) · [Frozen tests](sixtyone/waves.md#before-the-two-new-bands) · [Calculation](sixtyone/waves_field.py) · [Scores, charges and orbits](../artifacts/campaign61/waves_field.json) · [Historical errors and normalization](campaign60_instruments_waves.md)

**The scaled eight-ordinate forecast gained over zero at both origins of both new bands. It lost to both matched frequency controls at both origins on the second band.** The joint prediction therefore fails. The original LVI corrected experiment had zero passes in 80. The two LX seven-ring bands had twelve losses on the detrended odd component. All of these remain results on their specified observers. The new comparison first removes the two inherited angular directions on each central side, from the odd part after detrending.

## What was measured

Use every ring $r_0-5,\ldots,r_0+5$ at $r_0=14220,14940$. At $c=1,2$ mark the $8r$ consecutive labels starting at $(2r-1)^2+c$. The windows have respectively 1,251,360 and 1,314,720 labels per origin. The two origins in each window overlap except for one label at each end. Their unions contain 61,175 and 64,052 primes. The endpoint closures of the cumulative sum against separate evaluations are within $1.4\cdot10^{-9}$.

Keep the [LX cumulative and jump fields](campaign60_instruments_waves.md#data-and-normalization), including the exact location of the wheel and prime-power terms. Thus $W(n)$ is $15/4$ on units modulo 30 and zero elsewhere. With $x=n+1/2$ the jump is $[\text{prime }n]\log n-W(n)$ and the forecast $W(n)(G(x)-G(x-1))$, where
\[
 G(x)=-\sqrt{x}\sum_\gamma\frac{\cos(\gamma\log x)+2\gamma\sin(\gamma\log x)}{1/4+\gamma^2}.
\]
The cumulative comparison uses $G(x)/\sqrt{x}$. Use the actual [LVII key](../artifacts/campaign57/wavekey.json), the eight fixed values and the two earlier scaled lists indexed by 5632 and 6400 respectively. Include the $.01$ translations and the immediate successors. Neither the ordinate choice nor any amplitude was estimated from the new bands.

For each ring separately, compare the two ends of each control $G_*$ with $G$ at the outer half-integer endpoints. Add the unique affine function matching both. Use this same correction for the cumulative prediction and its first difference for jumps. Keep a phase-reversed control with the same matching. The largest numerical endpoint discrepancy is below $4.6\cdot10^{-13}$. **On jumps the matching adjustment is constant within a residue cell**, so it disappears after cellwise centring. In particular the opposite control has the opposite signed vector, of exactly the same theoretical energy. Neither fact is true for the raw eight-mean acquisition in general. The adjusted and unadjusted controls both appear in the archive.

Each score for target $Y$ and forecast $F$ uses
\[
             \frac{2\langle Y,F\rangle-\|F\|^2}{\|Y\|^2}.
\]
The archive records all three terms. The seeded shuffle uses LVII seed $570000+10r+c$ and the original denominator. It permutes the target within each sorted cell **before** projecting. Its cross term can use the unprojected shuffled target because the forecast is projected orthogonally. The shuffled field can have different projected energy. We do not interpret this diagnostic as its renormalized explained fraction.

## Two different payments

Each of the eight arcs has 30 label residues. Within each of the 240 cells in each ring, subtract the mean and least-squares linear trend in local index. Retain the even part under reversing that sorted cell as a comparison. The other part is the signed half-difference. On a central ring $r=180k$, apply the [two inherited masks on each side](campaign60_instruments_angles.md). For its two half-cells on the addressed residue, $6k$ sites each, they are
\[
 H_1=L_{3k}-L_{4k}-R_{2k}+R_{3k},
 \qquad H_2=L_{3k}-L_{6k}-R_{2k}+R_{6k}.
\]
Let $Q$ be projection onto the odd space perpendicular to the local trend. Use the rows $P_i=QH_i$, then remove the projection onto their span. The exact Gram is
\[
 PP^\top=
 \begin{pmatrix}2&1\\1&2\end{pmatrix}
 -\frac{k^2}{6k((6k)^2-1)/12}
 \begin{pmatrix}2&7\\7&25\end{pmatrix}.
\]
Both rows are needed on each side. The final residual $Z$ is checked against the *original* masks. Replacing the inverse of this Gram by the raw inverse of $HH^\top$ after fitting the line is wrong. The raw-mask leakage of that substitute on prime jumps reaches 10.5184 and 5.2919 at origin one. Origin two at those sites is even, giving identically zero prime field and zero inherited component. The archive verifies the energy, cross and charge decomposition into even, fitted angular and remaining signed parts.

If the field is arbitrary and the requested output includes **all** fitted coefficients, free external centring saves $240\cdot11$ means, as many slopes and eight projected angular coefficients per band. These 5,288 independent scalars are the exact cost with linear scalar disclosures. For the odd output alone the means are unnecessary. With literal point purchases, two addresses per cell (5,280 per band) give an affine endpoint interpolant. These two values cannot in general supply the fitted line. The endpoint version uses the same unknown field for the two readings, counting them once. It is a different experiment.

For the projected signed output, the linear ranks are 622,912 and 654,592. All 1,251,120 and 1,314,480 nonmidpoint addresses respectively are necessary and sufficient for point queries of **an arbitrary field**. A size-$m$ cell contributes $\lfloor m/2\rfloor-1$ before the eight angular removals. A midpoint contributes nothing. Every other point affects a difference which is not the dense linear trend. On the two touched cells the projected masks restrict independently to either cell. Indeed their signed supports at multiples of $k$ and reflected sites are disjoint from most indices, hence cannot make the linear trend. The original two restrictions in each cell are independent. So no vector on only one cell can be a nonzero combination of the projected masks. Omitting a nonmidpoint thus misses a possible change in output. The known zero jump cells do reduce the physical purchases for that particular target.


## First failure and legal controls

Differences of gains on the final signed prime residual are in units of $10^{-11}$. The final column counts, in the same order, whole-ring reversals at least as favourable to the scaled prediction.

| Centre | Origin | Over zero | Over translated | Over successor | Counts of 2,048 |
|---:|---:|---:|---:|---:|---|
| 14,220 | 1 | 9.5539 | 2.4903 | 5.0765 | 488, 252, 807 |
| 14,220 | 2 | 9.8656 | 2.7479 | 5.7250 | 463, 218, 773 |
| 14,940 | 1 | 19.6263 | −2.2516 | −0.3956 | 338, 1652, 1043 |
| 14,940 | 2 | 19.6708 | −2.1512 | −0.0659 | 348, 1629, 1027 |

The first failure is at 14,940, origin one against the translated list. All twelve tail fractions multiplied by twelve and clipped at one give one. This exact orbit enumeration compares numerical scores. Uniformly choosing a reversal is a specified control, with no assertion of a random law for primes.

Why are these reversals admissible? After the line fit, cellwise reversals act on the signed part by independent signs. Preserving the projected angular **subspace** requires that both cells of each touched side receive the same sign. Otherwise the scalar action on the restriction to one cell would determine an opposite scalar action on the other, impossible by independence of the restrictions. Equal signs suffice. This leaves 2,636 free signs on each band. This model permits refitting the angular coefficients. If those values themselves must be preserved, a pair with a nonzero fitted reading cannot be flipped. The archive merges the two cross terms for each linked pair before taking absolute values or variances. It also lists the larger free extrema and the actual offending one-cell reflection. On the first band at origin one a single such reflection can give a forbidden reading of magnitude 30.99. Reversing all cells of a given ring together gives the legal eleven-bit subgroup used above.

The observer itself determines several signs. At origin one the scaled gains are as follows.

| Reading | 14,220 | 14,940 |
|---|---:|---:|
| Prime, eight means | $-1.176\,10^{-7}$ | $+1.672\,10^{-8}$ |
| Prime, residue means | $+3.903\,10^{-8}$ | $-2.733\,10^{-8}$ |
| Prime, fitted line | $+6.082\,10^{-10}$ | $+1.451\,10^{-9}$ |
| Prime, paid endpoint line | $-7.008\,10^{-9}$ | $+1.133\,10^{-8}$ |
| Prime, odd after endpoint line | $+2.577\,10^{-9}$ | $-1.435\,10^{-9}$ |
| Cumulative, final signed | $+2.006\,10^{-6}$ | $-7.740\,10^{-7}$ |
| Six-site triple | $+1.556\,10^{-5}$ | $-4.530\,10^{-5}$ |

Even the seeded shuffle gives $+2.52\cdot10^{-10}$ on the first signed prime residual at origin one. The triple experiment uses the [same physical six-site masks](fiftyseven/waveinside.py) on the three rings divisible by three in each band. Odd-site restriction retains the entire prime residual beyond the first eight means. All signs and magnitudes here are numerical results from the short symmetric integral calculation of LX. Two identical local passes check reproducibility. They do not prove a rigorous enclosure of every floating-point operation or an asymptotic frequency law. A new prediction would have to survive both the calendar of purchased addresses and the common projection before another band is opened.
