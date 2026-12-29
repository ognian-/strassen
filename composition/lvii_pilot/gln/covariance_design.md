# Reusing the LV observations after one integration

This is an outgrowth of the [assessment design](design.md). The [original comparison](../../campaign55_waves.md) is already known, including its extra even contrast. The log-scale observable below and its predicted frequency weights were chosen from the explicit formula, before running the new comparison. The first 33 ordinates are frozen in [the LV result](../../../artifacts/campaign55_pilot/waves.json). There is no refit.

Take $t=\log x$ and the earlier prime-power residual $Y(x)$. Compare the arithmetic solution $B$ of
\[
    B'(t)-B(t)/2=Y(e^t),\qquad B(0)=2+\gamma_E-\log(4\pi)
\]
to the partial sum of $2\cos(t\gamma)/(1/4+\gamma^2)$ over positive frequencies. Retain the same 8- and 32-pair windows, adjacent midpoints, half-integer samples, both centres, radii 32–127, 128–511 and 512–2047, equal site weights, no fitting, ring contrasts, half-side shifts and radius-only controls. Higher precision at several marked sites should check cancellation in the arithmetic formula. An independent one-sided difference check should recover the original prime-power weights. Applying the differential operator to the finite wave must reproduce the archived prediction.

I expect a large gain on whole rings and their means relative to the original residual. Multiplication by the additional reciprocal frequency should make a few low frequencies unusually effective. The harder test is the oscillation within each ring. At large radius the first spatial contrast should behave more like the **unsmoothed level** after cancellation of the constant term. I expect better agreement there than for LV's original within-ring score, with a much smaller improvement on the contrast orthogonal to constants and linear functions. Check for decay of resolution by examining individual integer second differences, after removing the known smooth terms, over the same three bands. Use the same energy score against a zero predictor, now for $\Lambda(n)$, with no nonlinear decision or threshold fit.

Also test the backward primitive-return filter at integral scales $2\le q\le128$ and lengths $1\le m\le240$. The arithmetic prediction is exactly two cancellations of the coefficient at late powers of the base prime, $(m,q)=(12,2),(6,4)$. The global spectral test predicts no loss at any zero strictly to the right of the line. The proof must use the direction of the delay. Check the reverse operator on an explicit damped or growing test mode, keeping that control distinct from the actual zeta zeros.

An agreement over a finite band cannot establish a zero-free region. The [Lean assessment](../../campaign57_gln.md), the conditional Hilbert space interpretation and the classical analytic implications each have their own hypotheses.
