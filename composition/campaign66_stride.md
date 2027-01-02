# The denominator of a trace recovers the missing stride

[Standing spectral calculation](campaign64_clock.md#completely-unlabelled-start) · [Local valuations](campaign65_clock.md) · [Independent integer walks](sixtysix/stride.py)

**Hide the prime, power, positive integer stride, starting step and nonzero common gain simultaneously.** Let $D_n$ be the [averaged loop minus tree return](campaign63_rootlaw.md) at physical length $2n$, $s=1/m$ with any integer $m\ge2$. The samples are $gD_{n+id}$, $n,d\ge1$. At positive depth $h\le H$, at most one wrong value, the following many samples suffice to identify **all five** parameters $h,m,d,n,g$:
\[
         2\left(H+1+\lfloor(H+1)/2\rfloor\right)+2 .
\]
This is an upper bound. The sharper [unit-stride result](campaign65_clock.md) remains available under its assumptions.

Recover the minimal positive-base exponential representation in the sample index. As in LXIV the mode count $h+1+\lfloor(h+1)/2\rfloor$ identifies $h$. A second putative answer agrees at all but two positions. Rolle's zero bound on distinct positive bases forces identity even for irregular common positions, taking a real projection in case of complex coefficients. The representation can be obtained by finite real polynomial feasibility for each order and each possible deletion of a reading, with ordered positive distinct bases and nonzero coefficients. No infinite search on damaged ratios is involved. The dominant coefficient gives the phase including any sign of the gain. All coefficients with that phase are the loop modes. The tree modes have the opposite phase.

Now sum **only the loop bases**, without their amplitudes. They are exactly the $d$th powers of the squared eigenvalues of the real symmetric path matrix $B_h(\sqrt{s})$ with unit edges and first diagonal entry $\sqrt{s}$. Thus the sum is $\operatorname{Tr}B_h(\sqrt{s})^{2d}$. A returning walk crosses each edge an even number of times, so this is a polynomial over the integers in $s$. It is monic of degree $d$ since the only all-wait walk stays at the first vertex. Consequently the reduced denominator is exactly $M=m^d$. This arithmetic step is insensitive to the delay and gain. Recovery here and throughout assumes exact inputs. The denominator of a rational known as an exact real can also be found by terminating rational enumeration under the promise.

For fixed $M$, enumerate positive $d$ with $2^d\le M$ and integer $M^{1/d}$. The largest sampled base is
\[
  \rho\big(B_h(M^{-1/(2d)})\big)^{2d}.
\]
It strictly increases with $d$ since the Perron root strictly increases with the potential and is already greater than one on the first two vertices. One candidate remains. At fixed $m,h,d$ two distinct mode amplitudes recover the start by their quotient and then the gain. If $m$ was specified to be a prime power, its prime and exponent are unique. No prime restriction on $d$ enters this proof.

At zero depth only $M$ and $gm^{-n}$ survive. Even two different positive strides can give the same entire record, for example $(m,d,n)=(2,2,2)$ and $(4,1,1)$ at unit gain. At fixed $m$ the stride is still recoverable.

## Precision and an integral control

Bound $m\le B$ and the largest sampled index by $Z$, with $|g|\ge a>0$. Omit the unidentifiable variables at zero depth. Two distinct noiseless profiles before gain have a nonzero two-column minor on the common positions outside the two possible faults, by the preceding identification. Within each profile the entries are integers divided by $m^Z$, by counting closed walks on the loop and the tree (the first tree edge has squared weight $1+s$). A nonzero minor therefore has magnitude at least $B^{-2Z}$. Each entry is bounded by $U=2\cdot9^Z$ from the row sums of the two symmetric matrices. If the two gained profiles fit one record with absolute tolerance $\epsilon$ off their faults, eliminate the second gain by taking the determinant against its unscaled profile. Thus $aB^{-2Z}\le4U\epsilon$. Strict inequality in the opposite direction certifies the discrete parameters. A shared clean nonzero reading then bounds the discrepancy of two possible gains by $2\epsilon B^Z$. The gain floor alone gives no uniform precision as $m$ grows. Every fixed finite record converges to zero at fixed gain and start for $s\to0$.

For an integral instance take $m=4$, root loop $1/2$ and the two-vertex tree with directed steps $1,5/4$ on the first bond. Conjugating the latter to the symmetric tree preserves the rooted walks. Multiplying both matrices by four gives integer entries, and at sample $n$ dividing the difference by $16^n$ recovers $D_n$. [Code](sixtysix/stride.py) checks this control and the repeated characteristic case $p\mid d$. Hiding $n$ while supplying **only** the cleared integer record changes the gain at every step. The theorem assumes the normalized measurements and does not recover the whole marked lattice from a return scalar.

## Keep only second differences

At depths one and two, and in fact at every positive depth, **the same reconstruction works directly from second differences** in the sample index. A nuisance affine trend in that index is harmless. To see the possible failure first, a squared eigenvalue one would remove a mode entirely. Let $P_k(x)$ be the monic path continuants on $k$ vertices. At $x=1$ the sequence starting at $k=0$ repeats $1,1,0,-1,-1,0$. At $-1$ multiply by $(-1)^k$. The loop and tree characteristic polynomials are
\[
  P_{h+1}-\sqrt{s}\,P_h,\qquad P_{h+1}-sP_{h-1}
\]
by expansion at the root. Neither pair of terms can both vanish there, and the two multipliers lie strictly between zero and one. For example at $+1$ the pairs of values at depths one and two are $(-\sqrt{s},-s)$ and $(-1,-1-s)$.

Consequently differencing twice multiplies each nonzero-base amplitude by the **positive** number $(\beta-1)^2$, where $\beta$ already includes stride. It preserves the phase split, the mode count and the denominator test. Divide by the known multipliers after recovering the bases to recover the original time. The same length in *reported differences* suffices if one difference is corrupt. If the fault is in the raw stream before differencing, three differences can be affected, so $2m_H+6$ reported differences suffice, where $m_H=H+1+\lfloor(H+1)/2\rfloor$. This bound uses only the number of affected positions and leaves the sharp cost with their common cause open. At depth zero the ambiguity survives this test too.
