# Reading shortcut order from four circles

[Source review](campaign56_cohomology.md) · [LV populations](campaign55_ulamodd.md) · [Dyadic comparison](campaign56_calibration.md) · [Proof checker](lvi_pilot/circles.py) · [Second calculation](../test_lvi_circles.py) · [Evidence](../artifacts/campaign56_pilot/circles.json)

**The same two prime populations agree on the first three moments of the shortcut offset but have different sums of logarithmic Mahler measures. Four radial slopes recover all four integral differences left over at ten slots.** They also reproduce a measurement obtained independently from the first shared digits of two shifted products. At twelve slots the identification fails in a useful way.

These are results on the actual LV masks and on a specified lattice of signed differences. The radii and tests were selected during exploration. They need no assumption on a distribution of primes. The polynomial observations are additional measurements, with an explicit convention for the order. Inferring the mask from one ordinary shortcut offset sum is a different task.

## Put the departure time back into the offset

Write $S=\{j_0<\cdots<j_{w-1}\}$ for the occupied positions, and $d=j_{w-1}-j_0$. Under the shortcut clock the additive term injected at $j_i$ is subsequently multiplied by three once per later odd step. Clear the denominators at the end of the word. Keep the time of each contribution by setting
\[
 P_S(z)=\sum_{i=0}^{w-1}3^{w-1-i}(2z)^{j_i-j_0}.
\]
Thus $2^{j_0}P_S(1)$ is exactly the affine offset. We removed the monomial and its content. The constant and top coefficients of $P_S$ are $3^{w-1}$ and $2^d$, so it is primitive. This uses the mask as a **whole parity itinerary**. Every such word occurs among the first $2^n$ positive representatives of the $n$-step clock. The [LV enumeration](fiftyfive/ulamodd.py) and the [independent tests](../test_lvi_circles.py) check each offset for these 252 words. A mark placed by primality and a mark assigned by iterating the spatial address itself are different experiments.

Use all ten cyclic starts of each of the [six prime masks](campaign55_ulamodd.md#a-physical-witness), thirty records on each side. Re-evaluating the addresses gives the following differences, first population minus second.

| Sum over records | Difference |
|---|---:|
| Each four-site containment count | 0 |
| First, second and third raw powers of $2^{j_0}P_S(1)$ | 0 each |
| Fourth power | $-91{,}729{,}428{,}480$ |
| $m(P_S)$ in nats | strictly between $1.29320137$ and $1.29320138$ |
| Number of roots of $P_S$ in the unit disc | $-8$ |

Here $m(P)$ is the circle mean of $\log |P|$. Reversing the plain polynomial $\sum_i z^{j_i-j_0}$ would just invert the circle and preserve this mean. Order enters twice in the present experiment, through the physical time and the number of later multipliers. The fourth moment shows that another nonlinear measurement also distinguishes the pair. The two populations agree on every first-order clock sum before motion. There is no contradiction with the [four-swap lower bound](campaign55_oddmotion.md) for that instrument.

## From lengths to integers

For $P(z)=c\prod_\alpha(z-\alpha)$,
\[
 m(P(rz))=\log|c|+\sum_\alpha\log\max(r,|\alpha|).
\]
This follows by averaging the logarithm of each factor. Its slope against $\log r$ on a root-free interval is the number of interior roots with multiplicity. We use **two primitive integral polynomials** to obtain each slope. Set $B=639$ and $Q_{S,a}=B^d P_S(az/B)$. Each numerator $a$ below is coprime to $3B$ and $B$ is odd. The endpoint coefficients $3^{w-1}B^d$ and $(2a)^d$ are coprime. Thus for an annulus free of root moduli
\[
 N_S=\frac{m(Q_{S,b})-m(Q_{S,a})}{\log(b/a)}
\]
counts interior roots. The denominator-clearing term $d\log B$ cancels on each record. Under [Paper II, Theorem 9.20](https://raw.githubusercontent.com/openai/math/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/Synthetic-arithmetic-cohomology-II-Comparison-to-Galois-cohomology-December-25-2026/paper.pdf#page=60) each measure is a synthetic counting length on the rank-one reference lattice. Both realized cokernels vanish at every place. The root count argument stands independently of this interpretation.

For ten slots take cyclically invariant, reflection-odd signed populations of weight five with zero four-site marginals. Use the four columns $HK$ of [the LV basis](campaign55_ulamodd.md#classifying-the-odd-lattice). Sum the indicated readings against each column.

| Interior radius | Endpoints times 639 | Four coordinates of the reading |
|---:|---|---|
| $1$ | $638,640$ | $(-8,5,19,3)$ |
| $3/5$ | $380,386$ | $(-1,1,0,2)$ |
| $9/5$ | $1150,1159$ | $(0,0,1,-2)$ |
| $11/6$ | $1171,1172$ | $(1,0,-3,-4)$ |

The matrix $R$ has determinant $-1$. Four integer slopes give every integral coordinate by integer linear combinations, in contrast to the planar products whose Smith factors are $6,6,12,60$. Four scalar rows are necessary for linear recovery over the rationals. This counts slopes, requiring eight endpoint lengths in this implementation. It says nothing about the minimum number of arbitrary real readings or the precision needed for an unknown unbounded population.

## A shared observation and its first failure on the next board

Let $J$ be the four joint bin counts of [the 2-adic chart](campaign56_calibration.md#sharing-the-start-on-actual-prime-records) at eleven bits, in the order $(4,8),(5,8),(6,9),(10,7)$ with lags one and three. Direct multiplication gives
\[
 R=\begin{pmatrix}
 -5&-49&19&8\\
 -1&-3&0&1\\
 0&0&1&0\\
 0&11&-3&-1
 \end{pmatrix}J.
\]
Thus the $9/5$ root count and the $(6,9)$ bin agree **on this lattice**. They differ already as functions of a single record. For instance the five initial slots have no pair of first overlap lengths $(6,9)$, while the polynomial is a geometric sum with all four roots at radius $3/2$. This equality is a discovery on a quotient.

Now take six marked sites among twelve with fixed five-site marginals. Use the two [oriented diagram columns](campaign55_oddmotion.md#integral-coordinates-for-the-odd-part) in the order emitted by `oddmotion.rows(6)`. Apply the same slope at $9/5$ and the same bin to all 924 masks. Compare a new bin on this board.

| Measurement | Row |
|---|---:|
| Interior roots at $9/5$ | $(-3,-5)$ |
| Lags $1,3$ with lengths $(6,9)$ | $(1,0)$ |
| Lags $2,4$ with lengths $(8,10)$ | $(-1,-2)$ |

The first pair has determinant **5**. It loses a distinction modulo five. The first and third rows have determinant **1**. Thus changing a pair of dyadic probes removes an odd-prime index. At most ten bits of precision cannot do this with the fixed radial row, even if all the lag readings are retained jointly. They depend only on the seven low bits. Summing the two columns by these 128 prefixes gives only $0,\pm(1,0)$, so every resulting determinant is divisible by five. Eleven bits are sharp for the mixed instrument. This proof uses signed populations. Realizing a prescribed pair by prime addresses at twelve sites remains a LVI experiment.

## Checking the calculations

The [checker](lvi_pilot/circles.py) uses the 126 distinct polynomials from the ten-site experiment. For each numerical root suggestion choose a Gaussian integer $c$ at scale $D=2^{38}$. In $D^dP((c+t)/D)$ the larger absolute coordinate of the linear coefficient exceeds the sum of the absolute real and imaginary coordinates of all other coefficients. Rouché's theorem places exactly one root inside $|t|<1$. Pairwise disjointness and the degree certify all 1,008 roots. Integer square roots bound their moduli, check the clear annuli and bound the ratio of products giving the exponential of the gap. A rational exponential series through degree 24, with at most twice the next term for its tail, certifies both decimal bounds. We repeat the disc test separately at twelve sites.

The [second calculation](../test_lvi_circles.py) counts interior roots without numerical seeds. At each step reverse the real coefficient list and subtract a multiple to cancel either the leading or constant coefficient, retaining the polynomial with the larger multiplier. On the unit circle the polynomial and its reverse have the same modulus. Strict dominance preserves the number of interior roots, counting the zero factored out when the constant cancels. A nonzero root on the unit circle would persist through all steps, which is impossible at a nonzero constant. The checks reach a constant with strict steps on every required input. The tests rebuild the ten-site basis independently and obtain both sets of rows.

For LVI freeze the radii and the lag bins before going to a fresh size. Test whether a small mixed family generates the integral row lattice even when each type alone has deficient rank or a nonunit index. Use a missing prime to choose a physical next measurement. In the reverse direction, require the exact result on an actual positive population and charge its order, shared start, chosen scale and precision.
