# Fresh ordinates on the same addresses in a square and a line

[Registration](fiftysix/integer_contract.md#waves-and-reverse-test) · [Frequency key](campaign56_wavekeys.md) · [Definition of the fields](campaign55_ulamfields.md#fields-and-controls) · [Panel](fiftysix/waveblind.py) · [Scores](../artifacts/campaign56/waveblind.json) · [Checks](../test_composition56_waveblind.py)

**The 80 registered reverse tests give zero passes.** The true eight-frequency panel reduced error and beat all five alternative panels in 26 comparisons, including none of the twenty scaled comparisons on the second band. The best individual result was six strict wins among eight masked quartets. The gain on a cumulative field can exceed 80% in the same experiment. [Changing the centring scale](campaign56_wavearcs.md) accounts for much of the difference.

## What was measured

Both bands use all $8r$ addresses in every ring, first at $4096\le r\le4351$, then at $5120\le r\le5375$. With centres $c=1,2$ concatenating the four sides gives the line beginning at $(2r-1)^2+c$. The equality includes the sample assignment. Each half of a side is one arc of length $r$. Samples A and B collect all first and all second halves respectively. Compare also moving the boundaries by $\lfloor r/2\rfloor$, and shuffling the baseline residual independently within radius, sample and residue modulo 30. The PCG64 seeds are $550000+10r+c$ for individual addresses and $650000+10r+c$ for the triple control. These are single deterministic controls.

Write $Z(x)=-2\Re\sum x^{i\gamma}/(1/2+i\gamma)$ at $x=n+1/2$, and $b(n)=30/8$ on the eight invertible residues modulo 30 and zero otherwise. The five tests follow [LV](campaign55_ulamfields.md#fields-and-controls).

* Cumulative compares the normalized prime-power discrepancy, including the residue correction, with $Z$. Within removes the separate means of prediction and target in each radius and sample.
* Prime compares $1_{n\text{ prime}}\log n-b(n)$ with $b(n)$ times the first difference of $\sqrt x Z(x)$ across $n$. Odd keeps only the odd addresses and centres within each radius and sample.
* Triple uses all rings divisible by three, split by half of the start list, and every six-slot exact weight-three cell. Use the specified product model with the same increment in the probability correction and record its change from the baseline. The alternate ordering reverses the final slot within each half, moving the observed marks **and** their predictors.

The archive also gives the smooth-only baselines, every control and the individual masked scores. For baseline error $y$ and predicted change $z$, store $\|y\|^2$, $\langle y,z\rangle$, $\|z\|^2$ and $G=(2\langle y,z\rangle-\|z\|^2)/\|y\|^2$. No coefficients are fitted.

## Gain on the true panel

Entries are fractional improvements, A then B, at centre one. Negative entries mean the predictor increases squared error. The second centre shares most labels and supplies a control.

| Band start and scale | Cumulative | Within | Prime, $10^{-7}$ | Odd, $10^{-7}$ | Triple, $10^{-5}$ |
|---|---|---|---|---|---|
|4096 fixed|0.5340 / 0.5338|−0.000557 / −0.000208|−1.13 / 0.75|−0.52 / 0.34|−19.76 / −2.32|
|4096 scaled|0.0000874 / 0.0000845|0.002404 / 0.002078|4.43 / 5.19|3.21 / 5.19|1.94 / −4.84|
|5120 fixed|0.8266 / 0.8263|0.001976 / −0.000009|4.43 / −1.59|2.06 / −0.74|5.24 / 18.08|
|5120 scaled|−0.0000140 / −0.0000114|−0.001003 / −0.001243|2.42 / −5.83|2.36 / −5.48|2.72 / −1.32|

At fixed scale the first band's A cumulative gain is 0.53398 before and after the shuffle to five decimals. At scaled frequencies in that same sample the within gain drops from 0.002404 to −0.000188 on shuffling. On the second band the unshuffled scaled within gains are already negative. A change of actual marks can also reverse the triple result. In sample A at 5120 the fixed panel gives $5.24\,10^{-5}$ and the last-slot reversal gives $-5.54\,10^{-5}$. The square-to-line relabelling preserving address and order changes none of these quantities.

## The reverse test

In each quartet score the true ordinate and three interior gap points individually under the masked order. Only strict first place counts. At $w$ victories the registered reference tail is
\[
 \min\left(1,\frac{80}{4^8}\sum_{i=w}^8\binom8i3^{8-i}\right).
\]
A pass also requires positive whole-panel improvement and strict victory against all five whole-panel alternatives, including the translated and linear lists. Six individual wins give 0.3381 after correction, above 0.05. This is a uniform-label reference, with substantial dependence between comparisons. It does not assert random true ordinates or produce a probability of a zeta hypothesis. Neither replication nor identification follows. A sharper next prediction should first specify which component of the cumulative field is expected to survive removal of all eight arc means.
