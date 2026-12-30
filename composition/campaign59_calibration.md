# LIX · Paying for calibration in a fractional shift

[Acquisition forecast](fiftynine/acquisition.md) · [Earlier exact-calibration result](lix_pilot/tetrahedral.md#6-the-price-of-a-fractional-dimension-shift) · [Finite stencils](fiftynine/calibration.py) · [Record](../artifacts/campaign59/calibration.json) · [Checks](../test_composition59_charts.py)

Keeping the total can improve the power of recovery. Buying it too coarsely loses that advantage. Buying individual **samples** instead of guaranteed absolute accuracies changes the boundary again. The same shift that is unstable as a deterministic inverse can admit ordinary square-root accuracy under the sampling law.

## What is purchased?

Take a finite positive measure on $[0,1]$ with $\mu([1-t,1])\le K t^\alpha$, fixed $K,\alpha>0$. Put $y=1-x$, $s>0$,
\[
 f(j)=\int x^j\,d\mu,\qquad g(j)=\int x^j y^s\,d\mu .
\]
This is a continuous movement in the dimension parameter of the Pascal **mass** law. Positive shifts kill an endpoint atom, which the tail condition excludes. The observer wants $f(k)$, with $k$ a fixed nonnegative integer. The calibration addresses are $0,\ldots,k-1$ on the unshifted law. The pilot treated exact calibration.

### Noisy readings, including a common offset

Give all $g(j)$ with worst-case error $\delta$. For $k>0$ buy the earlier $f$ heights at absolute precision $\eta$. Whether they have separate errors or share a single unknown additive bias, the minimax absolute error has order
\[
 \boxed{\min\{\delta^{\alpha/(\alpha+s)},\
          \eta+\delta^{\min(1,(\alpha+k)/(\alpha+s))}\}}.             \tag{1}
\]
For $k=0$ only the first term applies. The constants may depend on $k,\alpha,s,K$. The first term is available by ignoring calibration and applying the [positive series inverse](lix_pilot/tetrahedral.md#6-the-price-of-a-fractional-dimension-shift) to $x^k\,d\mu$. The second uses that inverse for the $k$th difference at zero, paying at most $(2^k-1)\eta$ on the calibration values and only $\eta$ for a common offset.

For necessity keep first the pilot's exact-calibration lower bound by setting all calibration errors to zero. A second pair can be hidden even by **one shared error**. At the $k$ sites with $y=i t$, $1\le i\le k$, take signed weights $(-1)^{i-1}\binom{k}{i}$. They evaluate every polynomial in $y$ of degree below $k$ at zero. Thus all earlier $x^j$ change by exactly the same amount, and $x^k$ changes by $1+O(t^k)$. Take the positive and negative parts, multiplied by $c\min(\eta,t^\alpha)$ with a small fixed $c$, and $t=\delta^{1/(\alpha+s)}$. They satisfy the tail constraint. The shifted discrepancy at every height is $O(c\,t^{\alpha+s})$. The calibration difference is constant across the list, so the two experiments can give identical data. This proves the other lower bound $\min(\eta,\delta^{\alpha/(\alpha+s)})$. The larger of the two lower bounds matches (1) up to constants.

For the first height, buying $f(2)$ **instead of the total** has exactly the same order. Use $f(1)-f(2)=\int xy\,d\mu$ for the upper bound. For the lower bound a single near-endpoint mass still hides the noise term. To hide the exact reading use masses in ratio $(1-2t)^2:(1-t)^2$ at $y=t,2t$ on the two sides. Their second heights agree while their first differ by order $t$ before multiplying by $ct^\alpha$. When $s\le1$ use fixed distinct interior sites scaled by $c\delta$ to get the linear bound. Thus an unavailable zero can be replaced at the first recovery date. This is a fixed additional unshifted height. Adding another already noisy **shifted** height cannot overcome the obstruction for the complete shifted sequence.

If each digit costs one and $\delta=2^{-B}$, (1) gives explicit budgets. To within constant factors, calibration matters only beyond $\alpha B/(\alpha+s)$ bits and stops helping at $\min(1,(\alpha+k)/(\alpha+s))B$ bits per calibrated reading. These are calibration charges, separate from however many shifted readings are bought.

## Binary samples instead of prescribed errors

Now let $\mu$ be a subprobability. At every call choose an integer height $j\ge0$. Receive a fresh Bernoulli bit of mean $g(j)$, independently conditional on that address and past. This is an explicit thinning law. Sample $x$ from the measure, with a cemetery outcome for missing mass, and accept with probability $x^j y^s$. No value of $x$ is supplied. Allow arbitrary adaptive heights and a cap of $n$ calls. With exact earlier calibration, the minimax **mean absolute error** has order
\[
 R_n(k)=
 \begin{cases}
 n^{-1/2}, & s<\alpha+2k,\\
 n^{-1/2}\log n, & s=\alpha+2k,\\
 n^{-(\alpha+k)/(\alpha+s)}, & s>\alpha+2k .
 \end{cases}                                                     \tag{2}
\]
The same result holds if the calibrations themselves cost one independent bit apiece per sample with means $f(j)$ and all calls share the budget. The height names, precision of the sampler and price of generating a draw are outside this unit fee.

**Upper bound.** Put $\beta=\alpha+s$. The tail condition gives $g(j)\le C(j+1)^{-\beta}$, by $x^j\le e^{-jy}$ and summing dyadic bands in $y$. Recover the $k$th difference $\int y^k\,d\mu$ by coefficients $a_j$ of $(1-x)^{k-s}$ applied to $g(j)$. At $s\le k$ they are absolutely summable, so selecting one index with probabilities proportional to $|a_j|$ gives bounded variance after reweighting, with any zero coefficients omitted. For $s>k$ they are positive with $a_j\asymp(j+1)^{s-k-1}$. Truncate at $J=\lceil n^{1/\beta}\rceil$. The bias is bounded by the omitted sum, $O(J^{-\alpha-k})$. Draw heights with probabilities proportional to
\[
       a_j(j+1)^{-\beta/2},\qquad 0\le j\le J.
\]
Multiply each response at $j$ by $a_j$ divided by its probability. Its second moment is at most a constant times the square of the normalizing sum, by the bound on $g(j)$. This sum is bounded, logarithmic, or of order $J^{(s-\alpha-2k)/2}$ in the three cases. Averaging proves (2). Buying the earlier heights with a fixed positive fraction of the budget adds only $O_k(n^{-1/2})$. The upper algorithm needs no feedback.

**Lower bound for all adaptive policies.** A useful two-law test has previous heights exactly equal and a one-call chi-square divergence bounded by $c/n$ at **every** $j$. For any common policy including its seed, multiply the one-step likelihood ratios. The conditional expectation of the square of each new factor is at most $1+c/n$ under the reference law. Iterating gives total variation at most $\tfrac12\sqrt{e^c-1}$ by Cauchy–Schwarz. This remains true with adaptive stopping by padding ignored calls. Choose $c$ small. The larger of the two mean errors is then at least a constant times the difference of the targets, by integration against the overlap of their laws.

At a scale $t$ use $k+1$ points $y=i t/(k+2)$, $i=1,\ldots,k+1$, and signed weights $w_i=(-1)^{i-1}\binom{k}{i-1}$. All earlier moments vanish on this signed difference. The $k$th moment is $k!(t/(k+2))^k$. Use a common base proportional to $t^\alpha |w_i|$ and perturb it in both directions by a small multiple of $n^{-1/2} t^{-k} w_i$. All constants can be fixed uniformly at the scales used below, keeping the total below $1/2$ and the tail constant below $K$. This follows by summing a geometric tail from $t\le(k+2)y$ for the base and keeping the perturbation below half of it.

* At fixed $t=1/2$ the signal is uniformly $O(n^{-1/2})$ relative to the base contribution at every height. This gives the parametric lower bound.
* For $s>\alpha+2k$ take just $t=n^{-1/\beta}$ and use a small **fixed fraction of $t^\alpha$** for the perturbation coefficient in place of $n^{-1/2}t^{-k}$. Every shifted mean is $O(t^\beta)=O(1/n)$ with bounded likelihood ratios on a hit. The target gap is of order $t^{\alpha+k}$.
* For $s=\alpha+2k$ combine all dyadic scales from $1/2$ down to $n^{-1/\beta}$, using $n^{-1/2}t^{-k}$ as stated. Every scale contributes a constant times $n^{-1/2}$ with the same sign to the target. For a queried height $j$, let $P_t$ be its base contribution. The squared discrepancy divided by the total base is bounded by
\[
 \frac{C}{n}
 \frac{\big(\sum_t t^{-\beta/2} P_t\big)^2}{\sum_t P_t}.
\]
This ratio after $C/n$ is bounded independently of the number of levels. Indeed $P_t\le C t^\beta e^{-jt/(k+2)}$. Up to $j=1/t_{\min}$ the denominator is at least $c'(1+j)^{-\beta}$ from one comparable or adjacent scale, and the numerator at most $C'(1+j)^{-\beta}$ by geometric summation. Above that height use $\sum t^{-\beta/2}P_t\le t_{\min}^{-\beta/2}\sum P_t$ and $\sum P_t\le C't_{\min}^\beta$. Since the two means stay comparable to the base and below a fixed constant less than one, this proves the required chi-square bound. The factor $\log n$ in the target is unavoidable.

The [finite checks](../artifacts/campaign59/calibration.json) construct the two critical laws at 4, 8 and 12 levels for $k=0,1,2$ and $\alpha=1$. At $k=0$ the target gap times $\sqrt n$ goes from $1/4$ to $1/2$ to $3/4$. The check samples nine possible quoted heights. The proof covers all heights.

**Return to the acquisition question.** A first extra calibrated height changes the critical boundary by two units. In the example $\alpha=1,s=3$, uncalibrated recovery of a mass or a fixed first height has order $n^{-1/4}$. Buying the total with the same bit budget makes first-height recovery cost $\log n/\sqrt n$. The second-height substitute works too, applying the calculation with $x\,d\mu$ for the difference and dividing both lower constructions by $x^2$ on their support. The second heights then agree and the first heights differ by the signed difference of $1/x$ of order $t$ per unit coefficient on each scale. The uncalibrated lower constructions at $k=0$ have positive mass difference at sites bounded away from $x=0$, so apply also to $f(1)$. None of these Bernoulli rates transfers directly to membership of an uncalibrated Euclidean ball. [The actual joint experiment](campaign59_charts.md) must first say what is held fixed across replies.
