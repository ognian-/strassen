# Tetrahedral heights and the price of retaining orientation

30 December 2026 · [LIX scope](../campaign59_plan.md) · [Study protocol](../context/atlas/study-sheet.md) · [Exact pilot](tetrahedral.py)

**Recommend inclusion.** The useful intervention in `tetrahedral-series.md` is to keep a local response fixed and change how a receiver acquires, remembers or composes it. The strongest returns to LIX are a sharp feedback deadline on the five-state clock, a way to distinguish the two hidden dimensions of an ordinary Gamma experiment, and an integral readout price on real installed products. All three are testable without numerically estimating $\pi$.

This is a scope assessment and a small pilot. The binomial series is known. The handoff supplied the quarter-turn construction, the moment comparison, the two-query result and the finite chain. The three-query prices, two-observation dimension inverse, installation prices and ordered-link tests below extend the assessment. No priority claim is intended.

## 1. Which Pascal observation is actually being made?

The [Pascal volume formula](../pascal_routes.md#3-raising-the-dimension-and-raising-the-height) gives the same integral to each Bernstein site on the unit probability simplex with Euclidean surface measure. Put $b_d(h)=B(h+1,d)$ and let $d$ denote affine dimension. The Euclidean integral is $\sqrt{d+1}\,b_d(h)/\Gamma(d)$, whereas the probability mass is $d b_d(h)$. At $d=3$ the **Euclidean** integral is exactly
\[
 b_3(h)=\frac{2}{(h+1)(h+2)(h+3)}=\frac1{3\binom{h+3}{3}} .
\]
This distinction accounts for the factor in [the recorded binomial form of Nilakantha's series](https://www.cut-the-knot.org/arithmetic/algebra/PiInPascal.shtml). Height $2j+1$ uses tetrahedral index $2j+2$. Height zero is the constant polynomial on the same simplex.

Write $F_d(z)=\sum_{h\ge0}b_d(h)z^h$. At the quarter turn, integrating the geometric series gives
\[
 F_3(i)=\int_0^1\frac{(1-x)^2(1+ix)}{1+x^2}\,dx
       =1-\log 2+i(\pi-3)/2.
\]
Write $F_{3,H}(i)=a_H+i b_H$ for the partial sum, using $b_H$ locally for the skew coefficient. For every $H\ge1$, $3/10\le a_H\le1/3$ and $1/15\le b_H\le1/12$ by alternating pairs. Trace, singular values and unordered spectrum forget the orientation of $a_H I\pm b_H J$, where $J$ is the positive quarter turn. One marked skew entry in a calibrated frame suffices at absolute error $<1/15$ uniformly. At $H=3$ the closed error intervals touch at equality.

If the origin is a hidden quarter phase, the eight candidates are $i^j(a_H\pm ib_H)$. Their minimum distance in the maximum coordinate norm is $2b_H$ since $a_H-b_H>2b_H$. Two cardinal readings suffice at the same error bound. Any one cardinal reading has exact collisions. An arbitrary linear combination is a different sensor.

**First control.** If the phase is the only requested answer and height one can be bought separately, $1/3+z/12$ already gives it. Require a preinstalled integration law, an unavailable height, a specified mixture, or an integral implementation for a meaningful comparison.

## 2. Feedback first helps at the third query

Use the [LVIII five-state pair](../campaign58_acquisition.md#what-if-every-fixed-radius-stream-agrees), one uniformly initialized trajectory, no restarts, independent conditional unit-ball samples and a known centre. At each date choose $x=r^4$ and receive one membership bit. Guess the transition sign. Optimize the smaller of the two success probabilities, allowing randomization. A fixed strategy can randomize its entire schedule before the first reply. Both kinds can use the whole transcript for the verdict.

| Replies | Optimal fixed schedule | Optimal adaptive strategy | Equal-prior optimum for both |
|---:|---:|---:|---:|
| 1 | $1/2$ | $1/2$ | $1/2$ |
| 2 | $271/540$ | $271/540$ | $251/500$ |
| 3 | $543891/1080500$ | $719837/1430000$ | $1259/2500$ |

At three replies the worst-case gain is exactly $39497/3090230000$, about $0.00001278$. It disappears if the first two radii are committed in advance even when the third is adaptive. Conversely learning **only the first bit** before committing the last two suffices. The two preset fourth powers $p=1/5,q=1/2$ suffice. A single fixed radius gives no information at any length by LVIII. This is a distinction between the decision criteria, even on the same state dynamics.

### Direct witnesses

For two attempts take $p,q$. Guess plus for unequal bits and with probability $4/27$ on two hits. Otherwise guess minus. At three, for bits $i,j,k$, define two rules.

* Rule A guesses plus if $j=1$ or $i=k=1$. The fixed version uses $q,p,q$. The adaptive version starts at $q$ and chooses $p,q$ after a miss or $q,p$ after a hit.
* Rule B always uses $q,p,q$. It gives the same verdict as A except it guesses minus on $111$.

Choose A before starting with probability $2488/19449$ for the fixed game or $311/2431$ for the adaptive game. Choose B otherwise. The [pilot](tetrahedral.py) computes both conditional success probabilities by summing over the actual state paths and bit strings. In each game they coincide at the displayed value. Rule B alone achieves the three-query equal-prior price.

### Upper certificates

The terminal Bayes score on two unnormalized state vectors is the larger of their total masses. For each action, multiply each vector componentwise by the hit vector $q_i(x)=\min(1,(6-i)x)$ or its complement, then apply the corresponding transition. Add the optimal scores of the two successors and maximize over allowed actions. For advance commitments enumerate the fixed prefix **outside** the recursion. The last transition in the code preserves both totals.

For a fixed deterministic tree the weighted score is affine separately in each threshold between successive knots $0,1/5,1/4,1/3,1/2,1$. This holds also for a shared decision variable across branches at one date since each transcript uses it once. It need not hold for a tied threshold across dates. Thus knots give an upper certificate even with continuous choices. Randomization cannot beat the largest Bayes score. At priors on plus of $541/1080$ for two replies, $2169/4322$ for three with two advance commitments and $287/572$ for three unrestricted, the recursion attains the stated worst-case bounds. For any strategy its smaller success is at most that weighted average. This independently reproduces the handoff's two-query result and certifies the strict gap at three.

### How much resolution makes feedback worthwhile?

Keep the comparator at the unrestricted fixed optimum. Use a uniform dyadic grid with $B$ fractional bits for the indicated control, including zero and one. The receiver can use exact randomization. The grid constrains the requested number, with the instrument assumed to realize the corresponding ball exactly.

| Calibrated number | First $B$ beating the comparator | Low and high settings, divided by $2^B$ | Success margin above fixed |
|---|---:|---|---:|
| $r^4$ | 8 | 51, 128 | $3.8053\cdot10^{-6}$ |
| $r^2$ | 9 | 229, 362 | $7.1183\cdot10^{-6}$ |
| $r$ | 11 | 1369, 1722 | $4.9142\cdot10^{-6}$ |

Use adaptive A and fixed B as above, replacing $p,q$ by the actual fourth powers. Equalize the two model successes by recomputing the mixing probability. For the lower resolution test use the two grid neighbours of each knot in the calibrated variable, transforming them back to fourth powers. Every other admissible action lies between two such values on an affine segment. The same Bayes recursion at the previous bit depth gives a score below the comparator. Use prior $287/572$ in the first two rows and $1006/2005$ in the third. The grids nest. All comparisons use integers and fractions. The rounded margins give a sense of the scale. These are **fractional bits of actuator resolution**, distinct from selecting between two preinstalled calibrated radii or paying for a random seed.

## 3. Recovering two hidden dimensions from one threshold

For the ordinary rate-one Gamma control of shape $d$ the squared scale $S=T^2=X/(X+E)$ has CDF $s^d$ on $[0,1]$. Consequently $\mathbb E(1-S)^h=d b_d(h)$. In the [radial experiment](../campaign58_radial.md), write $b=m/2$ for the ball parameter. The measured squared radius is $S$ times an independent variable with CDF $s^b$. Fresh single-time observations cannot distinguish $d,b$ from $b,d$, even with the whole membership curve.

**The swap can be resolved using the same threshold twice.** Hold $S$ fixed across each pair, use fresh directions and restart independently between pairs. At any squared threshold $0<t<1$, put $Q=\min(1,(t/S)^b)$. The one- and two-hit probabilities are $H_1(t)=\mathbb E Q$ and $H_2(t)=\mathbb E Q^2$. For the ordinary family these two exact probabilities identify both parameters. Indeed
\[
            \Pr(Q\le z)=[1-t^d z^{-d/b}]_+,\qquad 0<z<1 .
\]
Two distinct such CDFs can exchange their order at most once, since on the common positive part the log survival curves are affine in $\log z$. Equal first moments force the difference to have integral zero. If nonzero it must change sign. Multiplying by $z$ minus the crossing point now gives a strict integral sign, forbidding equal second moments. Identical CDFs determine $b$ from the lower support endpoint and $d$ from the atom at one.

At $t=1/2$ both $(m,d)=(2,3),(6,1)$ give $H_1=11/16$. The shared two-hit probabilities are $1/2$ and $191/320$. Fresh independent scales give $121/256$ for both. In contrast the five-state pair defeats **every** fixed-radius stream. Specify which kind of persistence is present before pricing an observation. Two probability readings require repeated trials to estimate.

There is a useful extension outside this family. For arbitrary positive $S\le1$ and the same two-hit protocol,
\[
 H_k(t)-\frac{t}{kb}H'_{k,+}(t)=\Pr(S\le t),\qquad
 b=\frac{t(2H'_{1,+}(t)-H'_{2,+}(t))}{2(H_1(t)-H_2(t))}.
\]
Differentiate the unsaturated part to the right, which treats atoms at $t$ as already saturated. The second formula needs $H_1>H_2$, equivalently positive mass above $t$. Thus a local pair of slopes calibrates the unknown dimension and the whole curve then recovers the scale law. A small denominator warns where a finite price can be high.

### A genuinely finite one-bit estimator

For $V$ the measured squared radius and smooth $f$, put $g(v)=f(v)+v f'(v)/b$. The conditional beta integral gives $\mathbb E[g(V)\mid S]=f(S)$. The handoff's randomized membership estimate is unbiased for exact uniform thresholds. A discrete version avoids evaluating $g'$ in the instrument. Choose uniformly among $M=2^B$ equal cells $[l,r]$ of $[0,1]$, ask one membership question at squared threshold $(l+r)/2$, and report
\[
        g(1)-M(g(r)-g(l))\,\mathbf1_{\{V\le(l+r)/2\}} .
\]
Conditional expectation telescopes to $g$ of the nearest grid endpoint to $V$, with midpoint ties going down. For $f(s)=(1-i(1-s))^{-1}$, the bound $\|g'\|_\infty\le C_m=1+6/m$ gives bias at most $C_m/(2M)$. The endpoints give rational complex values. With independent restarts the random error in both components is at most $e$ with probability at least $1-\delta$ for $N\ge2C_m^2\log(4/\delta)/e^2$ by the bounded range of each component. Charge $B$ random bits, the extra midpoint precision, address storage and the physical radius separately.

## 4. A changed price on the actual 49-product installation

Use [the installed forms](../../hub_composition.py) and the [77, 78 and 79 product completions](../campaign58_exterior.md#actual-mixed-inputs-with-one-and-two-directions) of LVIII. Keep every input form unscaled. For $D_H=A(I_2\otimes(a_HI+b_HJ))B$, the ordinary output $AB$ and any $D_H$ at $H\ge1$ recover the inserted turn by real linear readout. The factor $b_H$ is bounded away from zero. Height zero or averaging the signs removes the inserted demand. This gives no new lower bound on multiplication count.

Instead pay the least integer scale $m_H$ clearing $a_H,b_H$. Write $A_H=m_Ha_H$, $B_H=m_Hb_H$. What **further** factor is needed so every entry of $m_HD_H$ has an integral readout?

| Height | $(A_H,B_H,m_H)$ | Naive products | 77 slots | 78 or 79 slots |
|---:|---|---:|---:|---:|
| 1 | $(4,1,12)$ | 1 | 2 | 4 |
| 3 | $(9,2,30)$ | 1 | 1 | 2 |
| 7 | $(385,88,1260)$ | 1 | 1 | 1 |

The form lists in each installation are independent. Exact elimination in all 256 monomial coordinates shows the unique ordinary readouts are integral and the least common denominator for the inserted turn is $d_0=2,4,4$, respectively. The checker substitutes each coefficient vector back into the original forms. The further factor is therefore exactly
\[
                            d_0/\gcd(d_0,B_H).
\]
The mixed lists replace an inserted slot by two opposite polarizations. Recovering it uses half their sum and subtracts a known old slot. The extra division is observable at height one. The 78- and 79-slot lists remain indistinguishable by this price alone. The table concerns these installations only, with the charge for clearing the target recorded separately.

## 5. From a shift to an ordered loop

Write $D_s=I-sJ$ at sign $s$. With $S$ the sign diagonal, the unmarked link on second coordinates gives $\left(\begin{smallmatrix}I&S\\-S&I-N\end{smallmatrix}\right)$. Adding $S$ times the upper block row to the lower, then clearing the upper right, gives $I\oplus(2I-N)$ integrally. No link, open shift and cyclic shift give respectively $n$ copies of 2, one $2^n$, and one $2^n-1$ as the only possible nonunit Smith factors. For the latter two the shifted minor of order $n-1$ is a unit. Omit a factor equal to one. The open case agrees with the [finite shift calculation](../campaign56_cohomology.md#what-is-locally-zero). The shared asymptotic log determinant does not transfer a theorem on a completed object.

For a cyclic link $-L$ between successive sites define $A_s=(I+sJ)L$. The signed determinant is
\[
             2^n-\operatorname{tr}(A_{s_1}\cdots A_{s_n})+(\det L)^n .
\]
Factor out $D_s$ at each site and eliminate around the cycle to leave $I-\prod_j D_{s_j}^{-1} L$. This explains the rank-one count-only result for a common link. It also shows precisely where order can enter.

**First four-site order collision.** For $++--$ versus $+-+-$ the signed determinant difference is
\[
  -\det(A_{+} A_{-}-A_{-} A_{+})
   =4\det L\left((L_{11}-L_{22})^2+(L_{12}+L_{21})^2\right).
\]
Expand the square of the trace-zero commutator and use cyclicity for the first equality. The second follows by substitution. The minimum common link rank for this determinant test is two. The identity still fails. For $L=\left(\begin{smallmatrix}1&1\\0&1\end{smallmatrix}\right)$ the full Smith lists are seven units followed by 20 and 16. The checker takes the gcd of every order-seven minor. The **cokernel sizes** modulo $2^k$ first distinguish at $k=3$.

**A limit that remains for every common link.** Any binary product of two fixed two-by-two matrices has the same trace as its reversal. If adjacent letters agree, rotate them together and replace their square by a linear combination of that letter and the identity using Cayley–Hamilton. Induct on length, reducing the corresponding square in the reversed word as well. A cyclically alternating word has a reversal which is a rotation. Single letters are immediate. Thus varying a homogeneous $L$ cannot solve reversal by determinant.

### One different edge with unknown origin

Keep the shear above except at one designated edge. The two candidate cyclic histories are $++-+--$ and its reversal $--+-++$, distinct even up to rotation. Each report is the absolute determinant with the marked edge installed. The unknown origin persists across reports. Allow a move by one edge in the specified positive direction. In site order, replacing the shear by $I$ gives

~~~text
75  81  85  73  87  69
87  73  85  81  75  69
~~~

The unordered lists agree and the ordered consecutive pair lists are disjoint, including wraparound. One report fails, two reports with one move suffice. Now allow an orientation-preserving integral mark $M$ with determinant one. None of the 20 marks with entries in $\{-1,0,1\}$ gives disjoint lists. Entry bound two suffices with $M=\left(\begin{smallmatrix}2&1\\-1&0\end{smallmatrix}\right)$. Its two lists are

~~~text
99   101  85  77  135  101
119  121  113 81   83   81
~~~

These are disjoint modulo 32 but overlap modulo 16. Allowing a reflection $\operatorname{diag}(1,-1)$ already suffices with entry bound one and the same residue threshold. All these determinants are odd. Their **cokernel sizes at two** cannot distinguish them at any precision. An observed determinant residue and a local cokernel size are different measurements. This test assumes access to the named orientation and the marked edge in an integral frame. A change of basis must transport the connections at both ends as well as the local blocks. Prices count reports and movement here, with no free claim on the arithmetic work behind a determinant.


## 6. The price of a fractional dimension shift

Put $f(h)=\int_0^1 x^h\,d\mu(x)$, $\mu$ finite positive, and $g(h)=\int x^h(1-x)^s\,d\mu$ for $s>0$. This is the handoff's positive semigroup. Its binomial series is absolutely summable for every positive noninteger order and terminates for integer orders. It sends $b_d$ to $b_{d+s}$. Any atom at one is erased for all $s>0$, so continuity at zero on the whole class fails. On measures without that atom dominated convergence gives continuity for each height. This is a dimension parameter on moment laws. A metric or module realization requires further data.

**A sharp precision law for the assessment.** Suppose $\mu([1-t,1])\le K t^\alpha$ for $0<t\le1$, with $K,\alpha>0$ fixed. This excludes the endpoint atom. Observe all shifted heights with arbitrary absolute errors at most $\delta$. Also buy the original $f(0),\ldots,f(k-1)$ exactly. For fixed integer $k\ge0$, the minimax absolute error for $f(k)$ has order
\[
             \boxed{\delta^{\min(1,\,(\alpha+k)/(\alpha+s))}}.
\]
No calibration is purchased when $k=0$. In particular the uncalibrated height-zero error is of order $\delta^{\alpha/(\alpha+s)}$. The same order holds for the uncalibrated first height, by starting the reconstruction at index one and using the same near-endpoint example. Buying the total mass makes the first-height error linear for $s\le1$ and improves the exponent to $(\alpha+1)/(\alpha+s)$ for $s>1$.

**Upper bound.** Determine $f(k)$ from $\Delta^k f(0)$ and the purchased heights, with $\Delta f(h)=f(h)-f(h+1)$. For $s\le k$ this is $\Delta^{k-s}g(0)$, bounded in error by the absolute coefficient sum times $\delta$. When $s>k$ write $a=s-k>0$. Approximate $\Delta^k f(0)$ by
\[
                    \sum_{j=0}^{N}\frac{(a)_j}{j!}g(j)
\]
with rising factorial $(a)_j$. The cost is $N+1$ shifted readings and the error from readout is at most $\delta(a+1)_N/N!$. For the bias use $d\nu=(1-x)^k d\mu$, whose upper tail is bounded by $Kt^{\alpha+k}$. The residual multiplier
\[
 R_N(x)=1-(1-x)^a\sum_{j=0}^{N}\frac{(a)_j}{j!}x^j
\]
vanishes at zero and has derivative $x^N(1-x)^{a-1}/B(N+1,a)$ by cancellation of successive terms. Integrate the derivative against the tail of $\nu$. The bias is at most
\[
 K\,B(N+1,a+\alpha+k)/B(N+1,a)=O(N^{-\alpha-k}).
\]
Choose $N$ of order $\delta^{-1/(\alpha+s)}$. The case $s<k$ also admits finite truncation, since its binomial tail is $O(N^{-(k-s)})$ and $|g(j)|\le K$. This last bound on the number of readings need not be optimal.

**Converse even with unlimited shifted readings.** Put atoms at $1-(i+1)t$ for $i=0,\ldots,k$ with weights $c\,t^\alpha\binom{k}{i}$. Send the even and odd atoms to different measures. Take $c2^k\le K$ and $(k+1)t<1$. Both tails satisfy the bound. The first $k$ original heights agree by finite differences. Their next heights differ by $c k!t^{\alpha+k}$. Every shifted reading differs by at most $c2^k(k+1)^s t^{\alpha+s}$, so for $t$ a suitable constant times $\delta^{1/(\alpha+s)}$ the two error boxes intersect at every height. For $k\ge s$ fix a small $t$ and scale both measures by a constant times $\delta$ instead. This proves the matching linear floor. The proof is deterministic. A sampling budget for acquiring the moments is a separate question.

## 7. A paid return and two useful negative controls

The real part of $F_3(e^{i\theta})$ is strictly increasing in $c=\cos\theta$. Differentiation for $-1<c<1$ gives the positive integral in the note, bounded below by $\int_0^1 x(1-x)^3/8\,dx=1/160$. The imaginary part has the sign of $\sin\theta$. At height two, monotonicity fails but all distinct root-of-unity cosines still separate. Equality for $c\ne c'$ would imply $2c+2c'=-5/2$, impossible for a rational algebraic integer. At height three the derivative is $(6c^2+4c+1)/30\ge1/90$. Thus a continuously noninjective sensor can still be injective on the polygon population. Its smallest noise margin is another matter.

For odd $m>1$ compare orders $m,2m$ with arbitrary origin and unit stride **in the respective polygon**. Use odd physical addresses coprime to $2m$ and the real height-one response on one address per positive tick. This modifies the [translated Niven experiment](../campaign57_nivenclock.md) by changing what a tap reads and allowing two sizes. Count known erasures of whole reports. For $m=15$ both primitive products are one, both cardinalities eight. The primitive cosine sums are $1,-1$ by inclusion–exclusion. The integrated real lists therefore differ even without labels.

A schedule with a single tick parity always has an exact collision. Embed the small polygon in the even exponents modulo $2m$. Compare stride one there, giving step two after embedding, with stride $m+2$ on the larger polygon. At tick $j$ and odd address $a$ the difference is $mja$ modulo $2m$, constant on each parity and absorbed in the unknown origin. Conversely the small exponents always remain even and the large ones alternate parity, visible up to reflection from the real reading. With $e$ known erasures one needs $e+1$ of each tick parity. One report per tick gives first deadline $2e+2$.

At address one and ticks one and two, the sharp absolute error threshold for height one is **strictly below** $(1-\cos(\pi/m))/24$. Indeed at one tick the two exponents have opposite parities, forcing cosine distance at least $1-\cos(\pi/m)$. The response scales it by $1/12$. The embedded exponent pairs $(0,2)$ and $(1,2)$ attain the bound. A given free zero or the requirement that both strides be units in one common $2m$ clock changes the problem. Use the actual integrated tap and travelling costs in the next study.


## What are the new deep connections between the recurring lines that the past campaigns revealed?

LIX should make five comparisons. Keep the results above as controls and preserve all 57 individual assignments.

1. **Acquisition and precision.** On the same chain, predict a strict feedback advantage for four replies under at least one of the two success rules. Compare a planned restart after two attempts, a restart chosen after observing the first pair and one uninterrupted path. Then charge for actual randomization and noisy actuation. Return the first decisive prefix to the [partial gradient disclosure](../campaign58_stride.md#public-groups-of-radii) experiment. The finite threshold alphabet does not give a gradient algorithm.
2. **Pascal and the actual Gamma law.** Put $S=T^2$ and $Y=1-S$. Differencing $\mathbb E Y^h$ weights the law by $S$. Renormalizing gives the exact next shape in the ordinary family. For the [original clock](../campaign58_radial.md#ordinary-control-and-a-second-critical-logarithm), compare that intervention with time increased by two and with one successful exponential comparison followed by a fresh radial draw. At time three the respective expansions are $A s^{5/2}(1-cs+O(s^2))$ for $\Pr(S\le s)$, with different leading constants and $c=125/42,25/6,65/12$. The first follows by integrating $s\,dF(s)$ for the original CDF. The other two follow from the LVIII expansion. Recover the difference from high moments using $h\int_0^1(1-s)^{h-1}F(s)\,ds$ before reading the intervention. Reusing the successful comparison instead forces $S\ge1/2$. Apply the fractional inverse with charged calibration and acquired, correlated errors.
3. **Returns and harmonics.** Test the installed integrated sensor against height one at 15/30 and a second pair such as 21/42. The parity theorem above already covers both. Freeze the predicted *noise and movement frontier* on the second pair before enumeration. Reverse the comparison by requiring actual translated addresses, losses, a paid origin and a common phase frame. Keep the ordinary Niven readouts as a separate observer. Preserve indexed measurements before summing logarithms.
4. **Gadgets, integral transport and knots.** Predict which additional polarizations have denominator four or higher, then try identifying the installation from its three prices alone. Interchange rescaling a stored product and paying a final multiplier. On the cyclic chain distinguish a reversal with a paid edge, then transport the frames and the edge together. Test which distinctions survive as periods, Smith data, or directed braid measurements. No link invariant or infinite cohomological comparison has been established.
5. **Moving centres and octonions.** Revisit the 46 higher-order ties and 386 cubic controls of [the sixth-order walk](../campaign56_sixthjet.md). Use $(3+2b_H)/(1-a_H)$ to synthesize $\pi/\log2$. Bound the two alternating tails separately and locate the first *certified* change of a decision at the actual permitted origins. Compare the supplied frequency and an equally detuned unrelated frequency. A split under detuning is no evidence for a new wave or zeta law. For $H\ge1$ a single imaginary octonion action still gives $a_H I+b_H L_u$. Compare the cost of the product direction with deriving it by a paid application to $v$. Require the signed residual $L_{uv}w-L_uL_vw$ under transported frames and the [zero versus $2e_7$ control](../campaign56_octonions.md). Real matrix composition remains associative.

## Replay and limits

Run `python -B -m composition.lix_pilot.tetrahedral` from the repository root with assertions enabled. It uses standard-library arithmetic and the LVIII form definitions. It checks the mass recurrences, the two shared-scale examples, fractional identities and finite-difference witnesses, Bayes bounds and explicit randomized decisions, determinant and minor tests and all 16 readouts for each installed bank. The four chain installations include every sign word through length six. A first local draft transposed the marked outer product. The one-site test caught the sign change. The retained replay uses $e_1(1,2)$, as in the handoff. The two final executions agree exactly.

The probability optima apply to the stated three-call game. Grid comparisons use exact memberships and uncharged randomization. They are separate from physical radius uncertainty and finite-sample confidence. The determinant examples concern a fixed family of assemblies. The fractional theorem prices deterministic errors with a specified tail and exact calibration. Its sampling version, the longer games, wave tests, calibrated octonion costs and new feedback through the full campaign remain prospective.
