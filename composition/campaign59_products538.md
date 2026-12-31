# A rate change caused by the incidence of successive actions

[Prediction](fiftynine/participants.md#multiple-simultaneous-stock-requests) · [Measured branches](campaign59_tapes.md#the-six-name-mechanism) · [Other physical boards](campaign59_slack.md) · [Exact prices](fiftynine/products538.py) · [Interval proof](fiftynine/_power538.py) · [Certificate](../artifacts/campaign59/products538.json)

Take $n$ copies of the six-client service on the 130-action tape. Each copy runs the actual fixed calendar on separate inventory. A sender knows the entire request word, chooses a vector of individually shortest scripts and can announce it in stages. Measure the total number of different physical prefixes used at 42, then at 44, across all $6^n$ requests. Call them the early and late widths. Mixing the *choice* of scripts across copies is free. Physical exchanges between tapes are outside this model.

**Exact minimum late width $3^n$ forces early width $2^n$.** If instead the late width may be $3^{n+o(n)}$, the minimum early rate $R_*$ obeys
\[
  0.925968448 < R_* < 0.925968450
  \quad\text{bits per copy.}
\]
The two dates together yield a different rate from both the entropy of one third (about 0.918296) and independent exact choices (one). No hypothesis about an abstract common information object is needed to derive this distinction. It depends on which late actions descend from which earlier ones.

## Removing the history without changing the price

Write the group of each name as $x=A,B,C$, with $d_x=1,2,3$ alternatives. The [measured two-date table](../artifacts/campaign59/tapes.json) gives two undominated early choices.

* At $P$ all three groups are possible, then only individual names.
* At $Q$ only $B,C$ are possible, each with a common late choice of its own.

An extra early option on $C$ only can be replaced by $Q$. Any private early option can be replaced by $P$ because it covers just one name and therefore has no further sharing to lose. In the reverse direction each of the stated choices is an actual prefix, and for every name on it the archive provides a shortest physical continuation. Each late prefix determines its group.

Let $E$ be the set of early words used. Identify a word with the subset $S$ of coordinates where it uses $Q$. It must include the empty set to handle the all-$A$ word. Put $I(x)=\{i:x_i\ne A\}$. With this available menu the exact least late count is
\[
   L_n(E)=\sum_{x\in\{A,B,C\}^n}
          \min_{S\in E,\ S\subseteq I(x)} \prod_{i\notin S}d_{x_i}.
\]
Indeed each late prefix on $x$ covers at most $\prod_{i\in S}d_{x_i}$ names. Divide the number of demands of this type by the largest such volume. Conversely choose a maximizing $S$ for the **whole** group word and use every required assignment of its remaining names. This attains each bound, even though a general controller could use the individual names when selecting $S$.

To attain $3^n$ exactly requires every summand to be one. This forces $S=I(x)$ for every $x$. Every possible subset occurs. By contrast one early word gives $6^n$. For two copies the full late prices at early budgets 1 through 4 are $36,15,12,9$. Three copies give $216,90,57,45,36,33,30,27$. The [tables](../artifacts/campaign59/products538.json) include every budget through four copies, a menu and the number of ties for each exact size.

## A bounded menu and arbitrary block length

For one extra early word of weight $k$, the exact saving from $6^n$ is
\[
 (5^k-2^k)6^{n-k}.
\]
Thus a pair of positions is best for every $n\ge2$. The sequence divided by $6^n$ rises from $1/2$ to $7/12$ then decreases, by subtracting consecutive terms. Additional labels do **not** keep betting on just pairs.

Choose an individual name word uniformly. For a block $S$ let $G_S$ be its volume multiplier, taking value one when it is unavailable. Then $L_n(E)/6^n$ is the expectation of $1/\max_S G_S$. For fixed block lengths, disjoint supports are optimal whenever they fit. In fact for each threshold $u$, the events $G_S\le u$ are decreasing in independent coordinates ordered $A<B<C$. Their intersection has probability at least the product of their probabilities. To prove this for two decreasing functions, condition on one coordinate and apply induction on the rest. The two conditional means are decreasing in the same variable, so their covariance is nonnegative by averaging the product of their differences on two independent draws. Iterating gives the event inequality. Thus the independent maximum is stochastically largest. Disjoint supports realize independence.

This is also a lower bound for overlapping menus when the lengths would exceed the available positions. With $m-1$ nonempty blocks, one independent block of length $k$ can improve normalized cost by at most $(5/6)^k$. Replacing it by a pair improves the baseline of the other blocks by at least $(7/12)6^{-(m-2)}$, since all others can be unavailable. Hence an optimum among independent lengths never needs $k$ as large as the exclusion threshold in this table.

| Total early names $m$ | First excluded length | Optimal lengths | Least late width divided by $6^n$ | Valid from $n$ |
|---:|---:|---|---:|---:|
|2|3|2|$5/12$|2|
|3|13|2,3|$413/1944$|5|
|4|23|2,3,4|$153983/1259712$|9|
|5|33|2,3,4,4|$242536367/3265173504$|13|

These exhaust the independent length multisets in the indicated ranges. For lengths $k$ count $6^k-5^k$ assignments with multiplier one. For each $i$ there are $\binom ki 2^{k-i}3^i$ assignments with multiplier $2^{k-i}3^i$. Multiply cumulative counts before taking differences for the maxima. The proof gives actual attaining menus on all longer tapes. It does not assert uniqueness of their placements.

## Exponential menus

Use base-two information for the operational formula. At early width $2^{nR+o(n)}$ the least late log-width per copy is
\[
 \Phi(R)=\max_{q}\left\{H(q)+
     \min_{W:\ I_q(X;Y)\le R}\ \mathbb E_{qW} d(X,Y)\right\},
\]
where $q$ is any law on $A,B,C$, $W$ chooses $P,Q$ subject to $Q$ forbidden at $A$, and $d(x,P)=\log_2 d_x$, $d(x,Q)=0$ when allowed. In particular $R_*$ is the least rate with $\Phi(R)=\log_2 3$.

Here is a direct proof. Fix the empirical distribution of the group word. There are $2^{nH(q)}$ such words up to polynomial factors by the multinomial bounds. Each single early word serves at most $2^{nH(X\mid Y)}$ of them of a specified joint type. The number of types is polynomial. So with a rate-$R$ menu, all but a vanishing fraction require a joint type with information at most $R+o(1)$, allowing a vanishing slack whose product with $n$ dominates logarithms and the sublinear part of the actual budget. The product formula then charges the corresponding exponential distortion on these words. Approximate any desired $q$ by empirical distributions. Compactness of the joint laws and continuity of entropy give the lower bound.

In reverse, for each type $q$ round a minimizing conditional law to possible joint counts, keeping the forbidden cell empty. The coordinate error of joint probabilities is $O(1/n)$, so entropy errors are uniformly $O((\log n)/n)$. A uniformly drawn early word of the resulting marginal type has the prescribed joint type with a given group word with probability at least $2^{-n I(X;Y)}$ divided by a polynomial. A polynomial multiple of $2^{n I(X;Y)}$ draws therefore covers every group word of that type with positive probability by the union bound. Combine the polynomially many menus. The product formula physically realizes the same exponent. In this argument at $R=0$ a subexponential menu is allowed, distinct from the fixed one-word control.

## Computing the threshold

Switch to natural logarithms for the calculation. For $\tau>0$ define
\[
 S_\tau(p)=p^{-\tau}+
 (1-p+p\,2^{-1/\tau})^{-\tau}+
 (1-p+p\,3^{-1/\tau})^{-\tau}.
\]
Then
\[
 R_*=\sup_{\tau>0}
   \frac{\log\big(\min_{0<p\le1} S_\tau(p)/3\big)}
        {\tau\log 2}.
\]
To see this, impose the information constraint with multiplier $\tau$. The least expected distortion at a fixed input law is a convex decreasing function of the information allowance by mixing channels. At a positive interior allowance its supporting line gives the multiplier formula, with $\tau=0$ on a flat part. Equivalently minimize expected distortion plus $\tau$ times information and subtract $\tau R\log 2$. The two suprema over input law and multiplier commute.

For each fixed input law the information equals the minimum average relative entropy to a common output law $(p,1-p)$. The excess over this minimum is the relative entropy of the output marginal to the chosen law, by expanding the logs. At fixed $p$ each row minimizes separately. Normalizing the two probabilities reweighted by $\exp(-d/\tau)$, with the forbidden entry omitted and $d$ now in nats, leaves the negative $\tau$ times log of the normalizer, say $a_x(p)$. This gives the three summands $\exp a_x(p)$ above. Maximizing $H(q)+\sum q_x a_x(p)$ over $q$ gives $\log S_\tau(p)$ by another expansion of relative entropy. For the other order take $q_x$ proportional to $\exp a_x(p_*)$ at a minimizer $p_*$. Each $a_x$ is convex in $p$, and the derivative of their weighted sum there agrees with that of $\log S_\tau$. This includes the one-sided derivative at 1. Hence $p_*$ also minimizes for that $q$. At $\tau=0$ the value before the rate charge is $\log 3$. This proves the criterion.

The [rational check](fiftynine/_power538.py) bounds the supremum rather than estimating it from a grid.

* Below, use $\tau=0.134326$ and the tangent to the convex $S_\tau$ at $p=0.35279548499747$. Subtracting the absolute derivative from its value there bounds the minimum on the unit interval. The certified excess over $3\exp(\tau\,0.925968448\log 2)$ exceeds $10^{-11}$.
* Above, on each of 32 closed intervals covering $[0,2]$, exhibit rational $p$ and a fixed trial channel. Its three costs are affine in $\tau$ after using the common output law. Subtract the proposed $\tau R\log 2$ from each. The sum of exponentials is convex on the interval, so two endpoint checks against three suffice. On the first interval the deterministic trial gives equality at zero. For $\tau\ge2$ simply take $p=1$, giving $S_\tau=6$. The inequality is strict at every positive $\tau$. At zero the limiting upper bound from the first trial is the entropy of one third, strictly below the proposed rate. At infinity the ratio tends to zero.
* All bounds use rationals. For normalized $1\le z\le2$, take 36 terms in $\log z=2\operatorname{atanh}((z-1)/(z+1))$ with geometric tail and directed rounding. For positive exponent at most ten take terms through degree 99 with a geometric tail from degree 100. Invert for negative arguments. The floating-point search only selects trial distributions. The archived interval choices can all be checked without repeating that search.

This gives a second mechanism for changing the price of an early message with late slack. On the [triangle board](campaign59_slack.md) the distinction came from which covers can be refined at all. Here a product of actual clock histories gives a nontrivial threshold even when the allowed excess has zero exponential rate.
