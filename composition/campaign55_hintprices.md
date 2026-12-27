# Campaign LV · The third hint, a blind replacement and a quantized answer

[Analytic endpoints](campaign54_traceprice.md) · [Critical Haar model](campaign54_haar.md) · [Forecast](fiftyfive/integral_protocol.md) · [Calculation](fiftyfive/hintprices.py) · [Archive](../artifacts/campaign55/hintprices.json) · [Checks](../test_composition55_hintprices.py)

**On sixteen cells one linear reading has optimal gains $2,\ 43/21,\ 3$ with two, three and four advance symbols.** The extra symbol still matters with just one bit per reading. A single parity row protects exact linear measurements against one erasure at every alphabet size. For individual Haar coefficients an inaccessible source and a known failed copy have different prices. On continuous derivative means, rank grows logarithmically in the number of dyadic scales precisely at the critical regularity in the three domains compared here.

## Information and timing

Use the [LIV cell model](campaign54_haar.md#the-measurement) on $2^m$ cells, each with a mean row $a_i$ on a Euclidean unit ball. Its entries are one on the constant and a sign at every tree ancestor. Thus the Gram matrix has diagonal $m+1$ and off-diagonal the common prefix length. Squared worst error at most $m+1-g$ means gain at least $g$. Send one of $L$ letters depending only on the address. All measurements, including a replacement, must finish before the remaining address is known. Price the largest installation over letters. A reading failure is flagged.

At any strictly positive gain let $r$ be the optimal number of arbitrary exact linear measurements without failure. With one erased reading the optimum is $r+1$. The sum of the $r$ rows supplies a precommitted last reading and every deletion leaves at most $r$ for the lower bound. If a replacement is chosen after loss but before disclosure it can instead repeat the lost reading when that source is accessible. These assertions concern exact arithmetic. Recovery from quantized sums needs its own error analysis.

### Rank one at any alphabet

On a class $C$ of cells the best rank-one gain is
$$
      G(C)=\min_{\mu_i\ge0,\ \sum_{i\in C}\mu_i=1}
                \left\|\sum_{i\in C}\mu_i a_i\right\|^2 .
$$
For the upper bound orient each $a_i$ to have nonnegative correlation with a proposed unit row. The squared norm of the oriented average cannot increase because the Gram entries are nonnegative. For attainment use the normalized closest point of the convex hull. Every correlation reaches at least its norm by the one-sided derivative along each segment.

There is an exact recurrence. A probability flow down the binary address tree has energy equal to the sum of squared flows on edges plus the sum of squared terminal masses. This is precisely the displayed quadratic form by the Gram formula. A single terminal has cost one. A nonempty node with nonempty children of costs $G_j$ has cost
$$
             G=\left(\sum_j(1+G_j)^{-1}\right)^{-1}.
$$
Minimize the sum of $(1+G_j)$ times squared child masses. All masses are positive, so all correlations are equal at the optimum.

To optimize over letters, for a class cost $P$ minimize the maximum cost using at most $k$ classes. At $k=1$ use $P(C)$. Otherwise split off a nonempty proper subset $U$, taking the minimum over splits of $\max(P(U),P_{k-1}(C\setminus U))$. Singletons stop immediately. Restriction cannot worsen the relevant costs. Use $P=-G$ for linear rows. Canonicalizing each subtree under exchange of its two children preserves all prices and all possible subsequent partitions.

For $m=4$, one letter gives 1, two give 2, three give $43/21$, four through seven give 3, eight through fifteen give 4, and sixteen give 5. For three letters one optimum groups 0 through 6, 8 through 14 and the pair 7,15. The first two costs are $43/21$, the last $5/2$. This improves on ignoring one letter.

### An exact result near full rank

Put $q=\lceil 2^m/L\rceil$. Exact recovery needs rank $q$ because the mean rows are independent, and balanced assignment attains it. **If $q$ is even, every rank $q/2\le r\le q$ has optimum**
$$
             g=m+1-\frac{2(q-r)}q .
$$
Indeed on $s\ge q$ cells the Gram matrix is at least $2I$ from its terminal identity and the final address level. Any rank-$r$ span leaves total squared residual at least $2(s-r)$. Conversely group complete sibling pairs into classes of at most $q/2$ pairs, padding the smaller ones to that size with other complete pairs for measurement only. The normalized sibling contrasts are orthonormal eigenvectors of eigenvalue two. Discard a dimension $q-r$ subspace of these contrasts with constant projection diagonal in their basis. A real Fourier basis on $q/2$ positions works by taking cosine and sine pairs together, with the constant and, at even size, the alternating sign available as singletons. This leaves residual $2(q-r)/q$ at every cell. At three letters on sixteen cells, ranks 3,4,5,6 therefore give gains $4,13/3,14/3,5$. The argument uses real rows. Exact integer readback and smaller ranks at arbitrary alphabets are additional questions.

## Coefficients and three replacement contracts

Charge one per actual coefficient. Target $t=\lceil g\rceil>0$ requires $t$ distinct path hits. The all-zero transcript and opposite unit vectors in the omitted directions give necessity. Use the same class recursion for $P$ with these node costs, adding the constant as a node above the root.

* For plain service either skip a node or pay one to decrease the remaining hit count by one on both children.
* For a precommitted spare protect against any one erasure. Skip the node, pay two and continue protected with demand $t-1$, or pay one and continue **unprotected** with demand $t$. In the last case every path now has a reading which occurs only once, so it needs $t+1$ distinct hits altogether. Conversely those hits survive one loss. More than two copies of a node cannot help.
* If the failed coefficient can simply be reread after the failure, add one to the plain price. If instead the coefficient itself becomes unavailable, use distinct initial nodes and charge one fresh replacement, common to the class and chosen after learning the failure. The total optimum is the plain price for $t+1$, infinite at $t=m+1$.

For the last assertion, all paths with exactly $t$ hits must have a common unused coefficient. If the constant is missing, it suffices. If installed, consider loss of that constant. A successful replacement must then serve every tight path. Thus adding that coefficient in advance suffices for $t+1$ hits. With no tight paths there are already enough. Conversely hold back one coefficient of any $t+1$ design as the reserve. This proves equality without prematurely disclosing the address.

At $m=4$ the table gives plain / protected by a precommitted spare. Every entry comes from the full partition recursion.

| Required hits | One letter | Two | Three | Four through seven | Eight through sixteen |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1 / 2 | 1 / 2 | 1 / 2 | 1 / 2 | 1 / 2 |
| 2 | 2 / 4 | 2 / 3 | 2 / 3 | 2 / 3 | 2 / 3 |
| 3 | 4 / 8 | 3 / 5 | 3 / 5 | 3 / 4 | 3 / 4 |
| 4 | 8 / 16 | 5 / 9 | 5 / 8 | 4 / 6 | 4 / 5 |
| 5 | 16 / 32 | 9 / 18 | 8 / 16 | 6 / 12 | 5 / 10 |

For example at three letters and three hits the third model with rereading costs four, while a precommitted spare or a lost source costs five. At full gain the three-letter linear optimum with erasure is seven, compared with sixteen protected actual readings.

## Bounded precision before the address

Consider one scalar measurement, with one of $M$ reported symbols. The installer observes the exact projection $u$ on a unit row, then quantizes only that scalar. A protected pair must still work when either reading alone survives. Duplicating the optimum attains this. Normalize error by $\sqrt{m+1}$ and put $a=G/(m+1)$ for the optimal guaranteed one-row gain. On the equalized class the possible normalized answers at $u$ form the interval
$$
   \sqrt a\,u \ \pm\ \sqrt{1-a}\sqrt{1-u^2}.
$$
Both ends are attainable by using the residual norm. For tolerance $e$ the acceptable estimates form the interval with the same centre and radius $e-\sqrt{1-a}\sqrt{1-u^2}$. Thus a finite quantizer amounts to hitting all these latter intervals by $M$ points. The very same choice works on every cell of this class.

It suffices to hit $|u|\le\sqrt a$. Beyond either endpoint the intervals contain the endpoint interval, by differentiating both sides. Moreover a larger squared correlation $a$ only helps. Divide outputs by $\sqrt a$ so the centre is $u$. On the smaller central range the derivative in $a$ of the new radius has sign that of $\sqrt{1-u^2}/\sqrt{1-a}-e$, nonnegative. To extend a design to the *larger* central range one can compare at fixed **lower or upper endpoint value** instead, as in the recursion below.

Starting with the leftmost interval choose its right endpoint $b=e-1$. Until $b\ge1-e$, take
$$
 s=b+e,\quad t=a s-\sqrt{a(1-a)(1-s^2)},\qquad b\gets 2t-b.
$$
Here $t=\sqrt a\,u$ at the next contact of the left endpoint with $b$. Both endpoints are increasing on the central range. Any bigger next point would leave a gap, proving greedy optimality. For monotonicity at fixed $b$, the expression $s=t+\sqrt{1-a}\sqrt{1-t^2/a}$ has increasing branch at $t$. At fixed $t$ its square-root term decreases with $a$ when $|t|\le a$, since its square is $1-a-t^2/a+t^2$. Therefore $t$ and the new $b$ increase with $a$. The update is also increasing in old $b$ by the endpoint ordering. This proves the claimed monotonicity including the newly covered ends. It gives a lower bound using the worst-correlated cell of any proposed row and attainment by the equalized construction. At $a=1$ one has exactly $e=1/M$. Otherwise no finite number attains $e=\sqrt{1-a}$, since intervals approaching $u=0$ from above then have width of order $u^2$.

| Letters | One bit | Two bits | Four bits | Seven bits |
| ---: | ---: | ---: | ---: | ---: |
| 2 | 0.887298 | 0.824749 | 0.781193 | 0.774743 |
| 3 | 0.884212 | 0.819977 | 0.775218 | 0.768576 |
| 4 | 0.816228 | 0.715313 | 0.643903 | 0.632722 |

These are rounded optimal normalized errors. The archive gives dyadic brackets of width $2^{-36}$, using outward rounded integer square roots and monotonicity for each feasibility test. At one bit the optimum is $(1+\sqrt{1-a})/2$ by symmetry, independently checked. This is a communication precision model. Measurement coefficients and thresholds may be real. It does not price finite precision in the arithmetic generating $u$.

## Continuous endpoint control

Use the [same derivative means and domains](campaign54_traceprice.md#a-matched-cost) $|f(0)|^2+\|f'\|_\alpha^2$, at addresses $t_j=2^{-j}$ for $1\le j\le m$. Normalize each functional to unit norm and require any fixed squared error fraction $\eta\in(0,1)$ on the unit ball. For a fixed finite $L$ the exact linear rank orders are

| Derivative target | Arbitrary linear rows | Individual cosine coefficients |
| --- | --- | --- |
| Ordinary $\alpha=0$ | $\Theta(m)$ | $\Theta(2^m)$ |
| Critical $\alpha=1/2$ | $\Theta(\log(m+1))$ | $\Theta(2^{(1-\eta)m})$ |
| Strengthened $\alpha=1$ | $\Theta(1)$ | $\Theta(1)$ |

For the ordinary case normalized correlations are $2^{-|j-k|/2}$. For the critical case retain only $j=1,2,4,8,\ldots$ through $m$. The [uniform covariance estimate](campaign54_traceprice.md#half-a-derivative) gives an absolute bound $C2^{-|u-v|/2}$ at $j=2^u,k=2^v$. Both subfamilies have bounded Gram operator norm by summing rows. Each label class of size $s$ within this subfamily needs rank at least $s(1-\eta)/C'$ by summing captured squared norms. The largest class contains at least a $1/L$ fraction. For the upper bound read every ordinary mean. At criticality choose a geometric progression of **indices** with ratio sufficiently close to one, rounding indices and reading the finitely many early ones separately. Normalized squared correlation with the preceding representative is $\min(j,k)/\max(j,k)+O(1/\min(j,k))$. This gives the required accuracy by one projection per group. The strengthened endpoint permits a single limiting representative for the tail by norm convergence.

For individual cosine readings the final address gives the [single-address lower bounds](campaign54_traceprice.md#how-many-coefficients-must-be-read). A common initial segment at the stated orders suffices uniformly. At criticality the first $N$ readings capture at least $(2/\pi)\log\min(N,2^j)-O(1)$ by the sinc estimate. Increase the multiplicative constant for the final scales and handle the bounded early indices by convergence. At the ordinary endpoint the tail divided by total variance is $O(2^j/N)$. At the strong endpoint use summability of the inverse weights. One erased reading with a blind replacement preserves these orders by parity for exact linear rows and duplication for individual coefficients. For linear rows even a fixed finite output alphabet large enough in terms of $\eta$ preserves the orders. Use a stricter tolerance first, uniformly quantize each unit representative on $[-1,1]$ within the remaining margin and duplicate the representatives.

These estimates concern initial segments of the real interval. The finite Haar prices concern cell addresses and their own coefficient norm. Reproduce the finite panel with `python -B -m composition.campaign55 hintprices` and `python -B -m unittest test_composition55_hintprices`.
