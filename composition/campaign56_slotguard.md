# Sending the neighboring products to an integer-preserving guard

[Prediction](fiftysix/order_eight.md) · [Compass coefficients](campaign56_compasspairs.md) · [Branch calculation](fiftysix/slotguard.py) · [Moments](../artifacts/campaign56/slotguard.json) · [Checks](../test_composition56_compasspairs.py)

On the matched alternating family the first unequal order of the compass mean is eight. We can make a guarded strip subsystem detect the same sign at the same order while preserving all integer derivatives through seven. On the first 16-step control the two signs disagree. The time scale and the stored products are part of the chosen experiment.

## One installation with a known price

Use real signs $\sigma$, length $n$ even and coprime to seven, and retain the cyclic sequence $\tau_j=\sigma_j\sigma_{j+1}$. These are one mark per neighboring pair. Any starting sign together with the marks recovers the signs, and $\prod\tau_j=1$. Thus on unrestricted cyclic signs $n-1$ independent bits suffice and are necessary for the full marked sequence. We do not need the common sign. The observer has kept the positions of the changes, in addition to the velocity power. To inspect the two products at the first differing lag directly requires four marked addresses.

On the legal [LV common subsystem](campaign55_pressure.md#a-return-test-on-the-integer-preserving-branches) use $A=0110111,B=0111011$, with $BB$ forbidden. Set
\[
  E_i=-\sum_{d=0}^{6}\tau_{7^{-1}(i-3+d)}\quad(\text{indices modulo }n).
\]
The stride inverse exists by the hypothesis. In the two oriented strips take affine inverse ratios in magnitude $r\exp(t^4 E_i)$ on zero and $r$ on one, $r=1/10$. Every exponent is between $-7$ and 7. The actual extra score for choosing $B$ at block $j$ telescopes to
\[
              V_j=E_{7j+4}-E_{7j+3}=\tau_j-\tau_{j+1}.
\]
The all-A score $2\sum E_i=-14\sum\tau_j$ is common by power agreement. The choice of $t^4$ puts the second moment at order eight. A linear change of the parameter would put it at order two.

## Direct counting and the sign

With the common factor removed, the two-state transfer trace counts independent sets on a cycle with exponential weight $\exp(st^4\sum_{j\in I}V_j)$ at trial dimension $s$. Its determinant is one. The first moment vanishes by cyclic symmetry. For the two sign records write $D_h$ as in the [complex formula](campaign56_compasspairs.md). The difference of $V$ correlations is $C_h=2D_h-D_{h-1}-D_{h+1}$. We have $C_0=0$ since $D_1$ is an ordinary lag-two difference. Counting the two intervening paths after marking two distinct vertices gives second moment gap
\[
        \sum_{h=1}^{n-1} F_{h-1}F_{n-h-1}C_h,\qquad F_0=0,\quad F_1=1.
\]
At lengths 16 and 24 this is respectively 4,160 and 34,560. Both are positive. The corresponding complex differences are negative and positive. The [ledger](../artifacts/campaign56/slotguard.json) checks the marked-vertex count against the full integer score distribution at five lengths.

For the alternating examples the sign at every eligible $m$ follows without enumeration. Write $\phi=(1+\sqrt5)/2$, $r_0=-\phi^{-2}$. For $1\le h<n$, Binet's identity gives
\[
   F_{h-1}F_{n-h-1}=\tfrac15(\phi^{n-2}+\phi^{2-n}
                    +\phi^n(r_0^h+r_0^{n-h})).
\]
The constant part cancels since $\sum C_h=C_0=0$. All nonzero $D_h$ stay away from both ends of this interval. Moving the two shifts onto $r_0^h$ multiplies the $D$ sum by $2-r_0-r_0^{-1}>0$. The four relevant lags are even. The remaining sign is the positive one of $x-x^2-x^4+x^5$ at $x=r_0^{4m}$. The determinant being fixed, the larger eigenvalue strictly increases with trace. The pressure derivative in dimension is strictly negative. This gives the first unequal dimension coefficient on the guarded subsystem.

## Entire interpolation and limits on the transfer

Use the common two-strip approximation of [LV](campaign55_pressure.md#a-return-test-on-the-integer-preserving-branches) with one strip parameter $x=t^4E_i$. Subtract the fixed integer interpolant from the desired affine forward branches on the disjoint neighborhoods of the two strips. Divide the difference there by $\sin^8(\pi z)$ and approximate each of the spatial coefficients of $1,e^{-x}$ by a polynomial on their union. The complement is connected and the divisor is nonzero there. Symmetrize for real coefficients, then restore the divisor and interpolant. This gives an entire common family preserving every integer jet through seven. The two inverse branches on smaller neighborhoods still contract strictly by the original margins. The analytic pressure argument of LV on this primitive finite-type subsystem gives continuity of the coefficients. In particular at the common unperturbed map the first variation in independent phase parameters is cyclically invariant by shifting seven phases. It is a multiple of their sum, so it remains identical for the two schedules. The strict second difference survives sufficiently close approximation.

This is an existence argument for each fixed test, or each finite list using a common approximation. No uniform approximation tolerance across all lengths is claimed. Only the common subsystem is compared. The exact quadratic family uses the actual signed velocities, the guarded model a calibrated strip derivative. The reversal at 16 shows why neither comparison can be substituted for the other.
