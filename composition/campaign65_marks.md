# Alternating calibration makes an anonymous list align itself

[Earlier pilot bound](campaign64_marks.md) · [Prediction](campaign65_forecasts.md) · [Panels](sixtyfive/pilots.py) · [Checks](../artifacts/campaign65/pilots.json) · [Lean](sixtyfive/Marks.lean)

Measure $g(p_i+a_i X+b_iY+c_iZ)$ with a common nonzero gain. The three unknown readings are restricted for now to $|X|,|Y|,|Z|\le 1/100$. This keeps an open neighbourhood of the origin. Coefficients are nonnegative integers. $p_i$ counts unit pilots. Require the gain and the data, with one anonymous deletion and one wrong value. Length **seven** suffices. The exact pilot mass at length seven is **four**, or **ten if each row must carry a positive pilot**.

Use respectively the following lists in order $p,a,b,c$.

~~~text
1 0 1 1       1 0 1 1
0 0 1 1       2 0 1 1
1 0 2 0       1 0 2 0
0 1 1 0       2 1 0 0
1 1 0 0       1 1 0 1
0 2 0 1       2 1 1 0
1 1 0 1       1 2 0 1
~~~

Each has all 35 four-row minors nonzero. The total dimensions at costs $(1,1,2,3)$ are 31 and 37. To use the lists on a larger **known bounded** subject multiply the pilot column by any positive integer at least 100 times the bound. The length bound persists. This rescaling changes the pilot mass.

## Why the tags work

Two explanations leave at least four joint clean positions. Their underlying indices agree except possibly for a shift of one in one fixed direction over part of the list. Consider any four such positions. In the first design a clean four-vector has maximum modulus between $.97|g|$ and $1.03|g|$ since at least one pilot is present. Entries with a pilot exceed half that maximum in modulus and entries without one do not. Tags must agree, forcing equal indices throughout. For the positive design the successive ratios between corresponding pilot entries of two explanations can only be $1,2,1/2$. Distinct ratios cannot be absorbed by a common scale, since each factor is perturbed relatively by at most $.03$ and $(1.03/.97)^2<2$. The nonidentity ratios occur at most three times each in a shift with fixed direction. Thus the four indices agree here too. The full minors force equality of $(g,gX,gY,gZ)$.

The lower bound follows even on the open neighbourhood. With fewer than seven, one common deletion and two split errors leave at most three linear constraints. Perturb an interior input in the kernel. At seven **any four** must be independent by that same argument. In particular at least four pilots are needed. Also two adjacent pilot coefficients cannot coincide. Compare deleting one or the other of these neighbours. Keep their mismatched position and three common ones, reserving the other two for the split. These two invertible four-row maps coincide on the gain axis. Apply their inverse maps to a small perturbation of that output. Since the neighbour rows are distinct, some perturbation gives different interior inputs, a contradiction. Adjacent unequal positive integers cost at least ten in seven positions. The [ten-reading result](campaign64_marks.md#one-installation-with-two-uses) required an identical unit contribution in every row. The length of an unrestricted unequal-pilot solution on **unbounded** data remains separate.

Stability near small gains can be quantified. If $|g|\ge a>0$ and each unexcused error has magnitude at most $\eta\le a/100$, the same argument works with $.04$ instead of $.03$. On four aligned rows cofactors are at most $3!2^3=48$, yielding maximum discrepancy $384\eta$ before division and at most $384(1.01)\eta/a$ after it. Conversely changing $X$ alone by $\min(.01,\eta/a)$ at gain $a$ permits the midpoint record since the largest coefficient is two. Thus the inverse-gain dependence is necessary up to the subject bound.

## Four coordinates and finite recovery

For the unscaled four-coordinate problem with two anonymous deletions, retain nine addresses. Use the rows of `four.panel` from the [archive](../artifacts/campaign65/pilots.json), assigning columns 1,3,2,0 in order to the coordinates of costs 1,2,3,4 (indices start at zero). The charges are $14,6,28,26,10,20,27,11,30$. This lowers the upper bound from 325 to **172**, with peak 30. The same [augmented rank test](campaign64_marks.md#one-installation-with-two-uses) verifies all 666 pairs of alignments. Even with arbitrary higher marks on the last coordinate, the total must be at least 30 by counting at least three purchases of each coordinate to survive known losses. This leaves the dimension optimum open.

[Lean](sixtyfive/Marks.lean) treats a different price. On arbitrary finite support in $0,\ldots,B$ buy marks 0 through $B+1$ three times each. One address may be wrong **at each mark**, independently. Two explanations agree on at least one of the three receipts at each index. Two finite differences on the recovered marked string give identical subjects on the support. The proof uses the actual kernel over any commutative ring. `LXV.protectedPanel` was checked with Lean 4.34.1. The anonymous alignments above remain separate exact matrix arguments.

## Near-coincident phases

Sharpen the [continuous waiting bound](campaign64_marks.md#time-to-approximate-a-compatible-phase-tuple) for $k$ distinct rational primes passing the [within-prime test](campaign63_marks.md#one-global-clock). With allowed base-angle error $0<\delta<\pi$ take $m=\lceil 2\pi/\delta\rceil$, $R=\lceil 4k\log_2(4mk)\rceil$ and $N=R(m-1)$. Use
\[
  \prod_p \left|m^{-1}\sum_{a=0}^{m-1}
         \exp(ia(s\log p-\theta_p))\right|^{2R}.
\]
Each factor is at most $4^{-R}$ outside its arc by $\sin(\delta/2)\ge\delta/\pi$. Its constant coefficient is at least $1/(N+1)$ by Cauchy–Schwarz on the $R$-fold convolution of the uniform law. The product has constant term at least $c=(N+1)^{-k}$ by independence of the prime logarithms. We have $4^{-R}<c/2$ since $R\le (4mk)^2$, hence $N+1\le(4mk)^3$. The same Fourier integration gives a hit on every interval longer than $4(\prod p)^N/c$. The frequency cutoff grows as $O_k(\delta^{-1}\log(1/\delta))$.

For a reverse control take frequencies $\log p,\log q$ with target separation $\rho\le\pi$. Their relative phase can move only $|\log(q/p)|$ per time unit. From zero, simultaneous entry costs at least $(\rho-2\delta)_+/|\log(q/p)|$. Thus close targets and close frequencies have different effects. Neither estimate applies unchanged to a discrete waiting clock.
