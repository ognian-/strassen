# LIX · A renewal that only pays after two hits

[Forecast](fiftynine/acquisition.md) · [Code](fiftynine/replies.py) · [Policy trees and dual priors](../artifacts/campaign59/replies.json) · [Independent replay](../test_composition59_replies.py) · [Three-reply control](lix_pilot/tetrahedral.md#2-feedback-first-helps-at-the-third-query)

With four replies **blind renewal hurts and conditional renewal helps**. The second effect is only $2.377\cdot10^{-7}$ in worst-sign success. It disappears at a renewal fee of $697/262608000$ in units of probability of success. All prices below are exact rational comparisons. A sampling experiment at ordinary precision would be a poor way to identify this difference.

Use the [two five-state laws](campaign58_acquisition.md#what-if-every-fixed-radius-stream-agrees), each initialized uniformly. The hidden sign of the kernel persists through a restart, which draws an independent new uniform state. Each reply is one bit. Conditionally on the state, independent samples give hit probabilities $\min(1,xv)$ at $x=r^4$ with $v=5,4,3,2,1$. Deciding on the basis of the complete bit record is free. Before any batch the receiver sees all past replies and must choose the entire batch of radii. All priors in the record are dual upper certificates on the less favorable sign. They need not be the physical frequencies.

| Batch lengths or renewal rule | Smaller conditional success, optimized | Optimal equal-prior success |
|---|---:|---:|
| 4 or 3,1 | $97924137687/194390000000$ | $2015271/4000000$ |
| 2,2 or 2,1,1 | $198276697769/393580000000$ | $2015351/4000000$ |
| 1,3 or 1,2,1 | $31589386723/62667200000$ | $25213/50000$ |
| 1,1,2 or 1,1,1,1 | $88252150393/175072000000$ | $25213/50000$ |
| Always renew after two, four replies | $97759297/194399000$ | $503/1000$ |
| Option after two, four replies | $144169981/286000000$ | $25213/50000$ |
| Always renew after two, costs one of four ticks | $271/540$ | $251/500$ |

A renewal costing a tick after two leaves an independent single observation with no information on the sign. If optional at that price, abstaining is optimal by ignoring the last two observations wherever renewal was prescribed. With a zero duration and an expected fee the calculation is different.

## The exact renewal tariff

Let $v_0$ be the uninterrupted minimax value. At nonnegative fee $f$ maximize the minimum over signs of success minus $f$ times the probability of renewal **under that sign**. The whole answer is
\[
 V(f)=\max\left(v_0,\ \frac{144169981}{286000000}
                      -\frac{48379}{437580}\frac{81}{100}f\right).
\]
Here is the useful conditional policy. Write $p=1/5,q=1/2$. Try $q$, then $p$ on a miss or $q$ on a hit. Interpret 1 as a hit. On $00$ guess minus. On $01$ use $p,q$ and guess plus on at least one of the last two hits. On $10$ try $p$ and guess its bit, with hit meaning plus. On $11$ choose between two plans.

* A renews and uses $p,q$, guessing plus on at least one hit.
* B continues with $p,q$, guessing plus on unequal bits.

The two complete policies give paired successes $(891931,113529)$ and $(455881,552639)$ in millionths. Both signs yield $11$ with probability $81/100$. Choose A on that branch with probability $48379/437580$. The two net successes agree. At the intersection with $v_0$, the [integer dynamic program](fiftynine/replies.py) verifies the upper bound at prior $175685/350144$ on plus. At fee zero it verifies the other endpoint at prior $287/572$. The minimax value as a function of fee need not be convex in general. Here the **same uninterrupted B** remains an optimal Bayes policy at the two endpoint priors. For the intermediate upper bound one must also account for the product of fee and prior.

### A check between the endpoints

Interpolate the two priors $p_0,p_1$ linearly in $t=f/f_*$, with $f_*=697/262608000$. For every fixed policy write $S(p),R(p)$ for its prior-weighted success and probability of renewal. Its score is quadratic in $t$. In the basis $(1-t)^2,2t(1-t),t^2$, its coefficients are the two endpoint scores and, in the middle,
\[
                S((p_0+p_1)/2)-(f_*/2)R(p_0).
\]
The [tariff check](fiftynine/replies.py) maximizes this third linear functional on policies, using one weight pair for success and another for renewal. The result is exactly the mean of the two endpoint optima. The nonnegative basis gives the asserted upper line for every fee in between. The price beyond the intersection follows by monotonicity.

## The only compulsory random decision

Allow continuous radii and external independent fair bits. Consider an uninterrupted trajectory. At supporting prior $175685/350144$ propagate both the least and greatest plus success among Bayes ties. Only three histories can still vary this success. At the empty word only $q$ can lead to the optimum, after one hit only $q$, and after two hits exactly $p,q$. Each choice there fixes the best plus mass. These knots are nonadjacent. A threshold strictly between knots would be a mixture of its neighbors with the same continuation, so could never create a new exposed decision there. The complete [support record](../artifacts/campaign59/replies.json) also tests terminal ties. Elsewhere all maximizing continuations give identical paired successes.

Consequently any exact minimax strategy must choose the high-plus continuation at $11$ with probability $48379/437680$. It takes $q,p$ and guesses plus on any hit there, continuing without renewal. The alternative is B above. No fixed finite number of fair bits suffices, even with arbitrary real threshold control. For a nondyadic coin, at depth $j$ at least one unresolved binary cell remains. Hence the mean cost is at least $\sum_{j\ge0}2^{-j}=2$ bits. Comparison against successive digits of the desired probability attains this. Buying randomness only at $11$ therefore costs exactly **$81/50$ expected fair bits** per trajectory under either sign. Conditional on $11$ all those first choices were forced, so the first two bits cannot themselves provide the missing randomness.

## Actuation and uncertainty

Require adaptive success strictly above the unrestricted fixed four-reply optimum. With ideal threshold realization and unrestricted randomization the sharp dyadic resolutions are

| Controlled quantity | First fractional bits | Two sufficient settings |
|---|---:|---|
| $r^4$ | 4 | $3/16,\ 8/16$ |
| $r^2$ | 5 | $14/32,\ 23/32$ |
| $r$ | 5 | $21/32,\ 27/32$ |

The previous depths are ruled out using both neighbors of every knot, then the same Bayes proof. The full menus nest. For a different control, if actual $x$ is within $\eta$ of the requested value at each date, couple the two bit processes on the same hidden path and uniforms until the first discrepancy. This loses at most $20\eta$ in success for errors chosen before each new ball sample. Thus the ideal adaptive advantage over the ideal fixed comparator survives for $\eta<(v_0-97924137687/194390000000)/20$. This is a sufficient bound and much larger than the corresponding renewal margin divided by 20. The latter experiment would require an especially careful actuator.

## How to verify the continuous optima

For any deterministic tree each weighted score is affine separately between consecutive knots $0,p,1/4,1/3,q,1$ in each action. An action committed simultaneously across several branches is still used at most once on each path. Fixing tree and decisions, integrate the linear interpolation as randomized adjacent knots. The attainable convex hull for all continuous choices is therefore the hull for knots. Tying a threshold across dates would break this argument.

Propagate the two integer state masses, multiplying the transition by 20 and emission by 60, and resetting to the mean only where permitted. At a verdict the two alternatives put all mass on one axis. Combine the two reply branches by vector addition. At each decision keep the upper convex boundary over legal choices, enumerating commitments before their replies. Convexification corresponds to a real random seed. On the boundary segment crossing the diagonal use its slope for a supporting prior and interpolate the two trees to equalize the two scores. This proves both optimality and attainability. The saved trees use an action numerator, renewal flag, miss subtree and hit subtree. The grid rows use denominator $2^{B m}$ for powers $m=1,2,4$ of the controlled value.

**Return to the clock.** The useful intervention in both this experiment and [the critical search](campaign59_clock.md) is a conditional purchase on a specified earlier event. The direction differs. On the gradient clock the flag can prevent a pointless visit. In this experiment a restart destroys a useful transition except on the branch that benefits from replacing it. The two effects cannot be priced by counting only the available letters.
