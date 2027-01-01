# The scale need not be known before buying the lock test

[Earlier instruments](campaign61_renewal_band.md) · [Forecast](campaign62_renewal_predictions.md) · [Population example](sixtytwo/renewal_band.py) · [Ratios and stopping bills](../artifacts/campaign62/renewal_band.json) · [Four-reply result](campaign62_renewal.md)

## A scale search with no logarithmic charge in the rate

Keep the public thresholds and the one-private-arm service with the [extra unequal request](campaign61_renewal_band.md#one-new-private-mixed-request-identifies-the-lock-and-restores-the-slope). Write $D=h^{5/2}$ and $P=h^{\min(b,5/2)}(1+\mathbf1_{b=5/2}\log(1/h))$ for $b=2,5/2,3$ and $E=h$ or $h^2$. The acquisition target is the coefficient to error $O(h+E/h)$ at fixed high confidence, with the old uniform constants. Let $s$ be **unknown**, possibly zero, with $s/2\le\rho_t\le2s\le1/2$. Allow any predictable gain and lock changes in those ranges and either fixed kind of lock, full or clock only. The gain can include an unobserved, time-dependent availability factor common to all arms. Assume the effective gains are bounded by one and have mean at least a fixed $g_0>0$ on each scheduled batch, separately at each threshold. This permits zeros. The private choice must follow both hidden settings at each date.

An explicit sequential policy achieves expected price, and price with high probability, of order
\[
  \min(B,N),\qquad
  B=\min\left(\frac1{D^2E^2},\frac{P}{D^2E^2}(1+P/v)\right),\qquad
  N=\begin{cases}
  (sD+P^2)/((sD)^2E^2)&\text{hidden coin},\\
  1/(sDE^2)&\text{coin disclosed}.
  \end{cases}
\]
Here the optional pilot has known pre-gain probability $v$ and its term is infinite when unavailable. Set $N=\infty$ at $s=0$. The policy does not need to estimate $s$ consistently. The earlier constant-frequency lower controls still apply to deterministic caps and to an expected cap on **each** allowed law, by truncating at a constant multiple. The old ordinary positive-gain model is contained in the present class.

Use independent fresh blocks of size $n=4,16,64,\ldots$ before reaching $B$. Here fresh refers to sampling randomness. The actuator need not restart its settings. In each block fix $y=2h$. Choose with equal probability a matched mixed or matched fresh request. With hidden coins sum twice the mixed positives less twice the fresh positives. With disclosure keep just twice the **shared** mixed positives. Put $w=P^2$ in the first case and zero in the second. Stop the search at the first total at least
\[
                         L_n=E^{-2}+\sqrt{nw}/E .
\]
At that point buy a sufficiently large constant multiple of $n$ new observations of the earlier unequal-arm menu. If the next search would reach $B$ switch directly to the cheaper marginal backup, using a fixed large multiple of $B$. The cost of the entire search is charged.

To prove this claim write $x=sD$. The predictable sum in a search block lies between constant multiples of $nx$, using $Q=K-H^2\asymp D$ when hidden and $K\asymp D$ when disclosed. The difference of observations and predictable sum has conditional second moment at most $C n(x+w)$ by martingale orthogonality. These bounds hold conditionally on entry to the block. When $n\le c N$ with sufficiently small $c$, the predictable sum is below $L_n/2$. Indeed $N=E^{-2}(1/x+w/x^2)$ and either $x\ge w$ or $x<w$. The first case uses $nx\le 2cE^{-2}$, the second $nx\le\sqrt{2cnw}/E$. The false trigger probability is $O(E^2)$ since $n(x+w)\lesssim E^2 L_n^2$ in both cases. This also covers zero scale with hidden coins, and with disclosure at zero there is no shared hit. The number of stages is $O(\log(1/h))$ because the backup is at most $1/(D^2E^2)$. Their total premature trigger probability tends to zero.

For $n\ge C_1N$ the predictable sum exceeds $2L_n$. Missing that threshold has conditional probability $O(E^2 N/n)$. Taking $h$ small makes it less than $1/8$ at each subsequent stage. Since the budget multiplies by four, the cost including the possible eventual backup is bounded in expectation by a geometric series. The same proof gives a constant-multiple price outside an event of any fixed small probability. No such adaptive estimate gives a worst-case cap of $N$ at an unknown scale.

**Why acquisition after the test is safe.** Conditional on a nonpremature trigger the next scheduled block still has the same pathwise guarantees. Its size can exceed any fixed multiple of $N$ by choice of the post-trigger factor. At $y=2h,4h$ the equal and half-width mixed contrasts have the same integrated multiplier. In the hidden case subtract the predicted independent product in the second contrast using the ratio of fresh pairs to singles at $y/2$ times the single total at $y$. This ratio transports across gains. The numerator and denominator then give $Q_{1/2}/Q_1$. With disclosed coins the shared positive counts give $K_{1/2}/K_1$ directly. Each ratio has error $O(E)$ by the [earlier variance and inverse bounds](campaign61_renewal_band.md#one-new-private-mixed-request-identifies-the-lock-and-restores-the-slope), since the predictable totals still have the same upper and lower bounds. The known limiting gap detects the lock kind and the slope recovers the coefficient. At the backup, $T/R$ or the same-threshold pilot ratio uses only the mean gain guarantee. This part recovers the coefficient alone. No lock identity guarantee is possible at zero scale. At $E=h$, choose the fixed cost factor for the prescribed constant accuracy.

The population check uses $F(t)=2t^{5/2}-t^{7/2}$ on the unit interval, $b=3$, full reuse and gains $0,1/2,3/4,1$ crossed with frequencies $s,s,2s,s/2$. The exact marginal formula is $H_b(y)=y^b(1+b\int_y^1 F(t)t^{-1-b}dt)$. The half-width lock is $H_b(y/2)+2^{-b}(H_{2b}(y)-H_b(y))$. At $h=2^{-16}$ the ratio gives coefficient 0.500018 against $1/2$. For the four scales $2^{-3},2^{-20},2^{-45},2^{-80}$ the predictable calendar with no external pilot calls the unequal menu twice and the fresh backup twice. This is a calculation with means, without Monte Carlo. The reverse control doubles only the unequal arm's lock frequency, doubling the inferred ratio. Offering the actuator this extra timing information destroys the calibration. The proof also gives no guarantee under an irrevocable jump from positive lock to zero after the trigger.

## A public capacity set by the first reader

[Calendar check](sixtytwo/renewal_live.py) · [Archived controls](../artifacts/campaign62/renewal_live.json) · [Actual order prices](campaign61_renewal_pairs.md)

There is a second, discrete version of variable capacity. Retain the twelve physical files per reader and the fee 78. Give each reader its own active cap $C_i\in\{1,2,3,4\}$. All installations precede the independent order choices, with every original file and first load charged. One named dormant slot can be shared on the middle date **only when the first reader's middle mode is 2**. Otherwise it is unavailable. Initial and final active modes retain their prescribed capacities. The exact bill for any number of readers is
\[
                    A(C_1)+\sum_{i>1}B(C_i).
\]

| Active cap | $A$ | $B$ | First reader plan | Other plan |
|---|---:|---:|---:|---:|
|1|634356|634378|1|2|
|2|633682|633700|4|3|
|3|633484|633514|13|14|
|4|633484|633488|13|22|

Indices address the [LXI order ledger](../artifacts/campaign61/renewal_pairs.json). For the first reader use the listed installation. Its only possible dormant demand is one setting at middle 2. Each follower uses an installation with no possible dormant demand. All six orders of each are checked separately, giving the upper bound. In reverse choose a middle other than 2 for the first reader. Even with no restart it pays at least $A$ by the stock-only minimum. Each follower can simultaneously be forced to its full no-slot worst order costing at least $B$. Both lower bounds come from the earlier **no-slot** pair frontier by minimizing bytes plus 78 times respectively stock and loads, then dividing by two. With independent unrestricted assignments at equal cap the two minima there are exactly twice the single-reader minima. The discarded profiles were dominated in all three quantities. If the first-reader role itself can be assigned, give it to the largest $B-A$. In this example cap three has the highest value at 30.

Both policies need a lower bound on availability where they actually use a reference. A positive aggregate count of open dates can be useless on the continuous arm if all occur at the wrong threshold. On the discrete arm the capacity is triggered by precisely the mode whose installation can use it. Keeping the original installation while changing the trigger to mode 0 makes the mode-2 peak cost an additional load.
