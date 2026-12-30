# LIX · When a fixed ball is already a mixed measurement

[Forecast](fiftynine/acquisition.md) · [Code](fiftynine/charts.py) · [Paid pairs and inequalities](../artifacts/campaign59/charts.json) · [Checks](../test_composition59_charts.py) · [Acquisition](campaign58_acquisition.md) · [Four-reply game](campaign59_replies.md)

In the five-state experiment a change of **shape or placement** can do the work of changing radius. A fixed displaced Euclidean ball distinguishes the chains. So does one fixed Fubini–Study ball about the true centre. A centred Euclidean ball in the same chart fails at every radius and every length. This gives a precise limit on transferring a measurement law between the metric and coordinate descriptions of one point.

## A paid inverse

Let $v_i=5,4,3,2,1$ label the five possible scales by $v_i=T_i^{-4}$. Set $x_i=1/v_i$, $x_0=0$ using indices starting at one. With $Q_{ij}=\min(1,x_i v_j)$, the matrix of paired hit probabilities is $K=Q M Q^t$ where $M$ is the joint law of two successive labels. Conditional draws in the two balls are independent. If the single-time law on each axis is known the last row and column of $K$ cost nothing. The remaining **16 rectangles are necessary and sufficient** for arbitrary couplings of two positive known marginals using exact probabilities. To invert one column of readings $y$ with $y_0=0$, take successive slopes $s_i=(y_i-y_{i-1})/(x_i-x_{i-1})$, append slope zero, and return $x_i(s_i-s_{i+1})$. This is $Q^{-1}$. In both directions it gives $M=Q^{-1}K Q^{-t}$. A smaller list of linear readings has a nonzero kernel on the 16-dimensional zero-marginal subspace. Perturb an interior independent coupling in both directions. Even adaptive choices see these same replies on the path through the interior point.

The inverse row sums in absolute value are $9,16,12,8,4$. A maximum absolute probability error $e$ gives at most $256e$ per reconstructed joint entry. This constant is attained by choosing error signs along the outer product of row two with itself. Its fifth coordinate is zero so the marginals can remain exact. Take errors small at an interior law. If each rectangle gets $N$ independently restarted pairs, the error bound holds simultaneously with probability at least $1-32\exp(-2Ne^2)$ in the ideal sampling model. This costs $32N$ membership calls. Reversibility reduces this dimension to ten and makes the transposed readings redundant. Under just the two named alternatives the only nonzero differences on this entire knot menu are the two transposes $(1/5,1/2)$ and $(1/2,1/5)$. One probability is enough there. A single observed bit pair still has overlapping laws.

## A geometric way to implement a mixture

Use the [actual projective chart](campaign58_acquisition.md#a-real-chart-change-with-a-hidden-sign), with known correct centre $c\in\mathbb C^2$, $\|c\|^2=3$. The transmitted point is $c+T U/8$, $U$ uniform on the real four-ball. For a test region star-shaped about $c$ with radial reach $\rho(w)$ in direction $w\in S^3$, put $z(w)=(8\rho(w))^4$. Its conditional vector is
\[
 q_i=\mathbb E_w\min(1,v_i z(w)),\qquad
 A=q_1-q_2,\qquad B=q_3-2q_4+q_5 .
\]
For the two [sign kernels](campaign58_acquisition.md#what-if-every-fixed-radius-stream-agrees), the difference in probability of two hits with this **same** region repeated is $AB/25$. This follows by inserting $q$ on both sides of the transition difference with uniform initial law. More generally two regions give $(A_1B_2+B_1A_2)/50$. With a constant reach at least one of $A,B$ vanishes. Angular averaging of different reaches can make both nonzero at once.

Test two concrete regions. Use $e=c/\sqrt3$. Take the Euclidean ball of radius $1/16$ about $c+e/25$. Separately take the Fubini–Study ball about $c$ of radius $\arctan(1/40)$ in the convention of the [chart metric](campaign58_acquisition.md#a-real-chart-change-with-a-hidden-sign). To derive its equation, lift the endpoints to unit homogeneous representatives and take their acute projective angle. Its cosine is $|4+c^*y|/(2\sqrt{1+\|c+y\|^2})$ for displacement $y$. This is the distance for that metric since the great-circle arc to the phase-aligned endpoint is horizontal and every horizontal lift must be at least that long. For $y=r w$, $k=|e^*w|^2$, $a=\Re(e^*w)$, $\tau=1/40$, the condition is
\[
       (4-3(1+\tau^2)k)r^2-8\tau^2\sqrt3\,a r-16\tau^2\le0 .
\]
Both tests contain the true centre and have a single positive exit on each ray. [Rational inequalities](../artifacts/campaign59/charts.json) with $1.73<\sqrt3<1.74$ give the following checks.

* Every reach is at most $21/200$, so $2z<1$. On $a\ge0.99$ both reach at least $1/10$ so $3z>1$. This gives $B=-\mathbb E(3z-1)_+<0$. The cap has mass above $1/5000$ already on $[0.99,0.995]$ by integrating $2\sqrt{1-a^2}/\pi$.
* For the displaced ball $\rho\ge 1/16-1/25$ everywhere and $\rho\le1/16$ on $a\le0$. For the intrinsic ball $\rho\ge1/25$ everywhere and $\rho\le1/16$ when $k\le1/4$. The latter set has mass $1/4$, since the two squared complex Gaussian lengths before normalization are independent exponentials. On these short directions $5z<1$, contributing $z$ to $A$. Elsewhere contributions are nonnegative. Both $A$ are positive.

Two observations thus suffice to distinguish the **laws**, even with the radius fixed. The first cannot do so since both initial distributions are uniform. This gives a return test to the feedback calculation. Imposing a fixed metric radius does not impose its fixed scalar $x$.

**Transport and movement.** Replace $c$ by $-c$ and carry the frame, displacement and query by the chart isometry. The whole response vector agrees, so following this orbit with the receiver transports the same product $AB$. Even turning the displacement from $e/25$ to $-e/25$ between dates about the same centre preserves that vector by isotropy. Moving instead from zero displacement to $e/25$ at fixed chart radius $1/16$ gives first $(A,B)=(1/16,0)$ and then the displaced values. Its probability difference is $B_{\rm displaced}/800$. If the centre switches to the opposite patch and the receiver stays put the second reading is always zero. The displacement tests assume known centres at each date. Without that announcement a missed patch is also a possible cause of a zero.

## Buying the scale twice

For the ordinary Gamma example write $d$ for the shape, $b=m/2$ for the volume exponent on squared lengths. At squared threshold $t$ one hit has probability
\[
 H(d,b;t)=\frac{b t^d-d t^b}{b-d}\quad(b\ne d).
\]
Integrate $\min(1,(t/s)^b)$ against $d s^{d-1}ds$. Two hits with a common $s$ have probability $H(d,2b;t)$. If one instead resamples $s$, the probability is $H(d,b;t)^2$ and the swap $d\leftrightarrow b$ survives every prospective threshold choice.

The paid experiment used 131,072 independent pairs per row, two membership bits from a common scale followed by renewal. It compares only the prescribed alternatives. The last two rows were held out. Each row used a separate seed.

| $d,b$ | $t$ | Single | Shared pair | Hits on both |
|---|---:|---:|---:|---:|
| 2,3 | $1/2$ | $1/2$ | $47/128$ | 48,272 |
| 3,2 | $1/2$ | $1/2$ | $5/16$ | 41,017 |
| 3,5 | $1/4$ | $77/2048$ | $163837/7340032$ | 2,860 |
| 5,3 | $1/4$ | $77/2048$ | $19/4096$ | 579 |

The three independent uniform coordinates per pair are a common $U$ and two fresh $V$'s. Compare $U^b V^d\le t^{bd}$ in integers after scaling to the upper ends of $2^{52}$ equal cells. Monotonicity costs at most $3\cdot2^{-52}$ for the joint probability, by changing one coordinate at a time. Each recorded rate lies within $1/180$ of its model and outside that tolerance for the swapped alternative. The ideal simultaneous failure bound using this radius minus the rounding allowance is below $0.003$ by Hoeffding. The records use a deterministic pseudorandom stream. They do not prove the [population dimension inverse](lix_pilot/tetrahedral.md#3-recovering-two-hidden-dimensions-from-one-threshold), which requires the shared-scale contract.

## Return to the integer jets at fixed geometry

Fix **one** entire realization of [the integer jets and strips](campaign54_dimension.md), hence both its $D_{70},D_{94}$. The words $0110111$ and $0111011$ give two disjoint inverse cylinders that concatenate within guard ten by the backward test. Encode two bits per letter using two such words. Put the uniform product measure on this subset of the actual invariant Cantor set. Each observation uses the same embedding and ordered addresses.

On this $L^2$ space choose the Haar decomposition by prefix in the four-letter code. Let the nonnegative operator be zero on constants and $4^j$ on the differences from length $j$ to $j+1$. Its heat trace is $1+\sum_{j\ge0}3\cdot4^j e^{-t4^j}=\Theta(1/t)$ at zero, by splitting at $4^j\asymp 1/t$. Thus the trace-defined spectral dimension is two in each experiment. This is a declared operator on the symbolic measure. No geometric Laplacian is inferred from jet agreement.

Use a separate Markov update resampling the first bit of the first letter, or resampling the second, keeping the rest. The two projections are conjugate by a swap commuting with every prefix level. Emit a hit at the correct patch with probability $13/16$ or $1/16$ according to the **first** bit, using the [two-scale chart](campaign58_acquisition.md#same-one-time-curve-and-spectrum-different-prices). Keep the unknown sign independent. After one blind attempt, with disclosure before the second, the two optimal successes are $287/512$ and $251/512$. Indeed the all-miss path gives the mean of the one- and two-attempt successes at the correct patch, the latter obtained from $(1-\mathbb E q)^2$ or $\mathbb E(1-q)^2$. Randomizing the first patch equally attains it. Thus the same jets, embedding, dimensions, measure, heat operator and separate update spectra give different deadlines for half success. Swapping the emission bit **along with** the update restores equality. The missing context is the attachment of the measured bit to the renewed coordinate.
