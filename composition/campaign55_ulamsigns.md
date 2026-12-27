# When one angular measurement replaces a winding test

[Plan](campaign55_plan.md) · [Frozen tests](fiftyfive/ulam_plan.md) · [Moving centres](campaign55_spirals.md) · [Wave viewer](campaign55_orbit.html) · [Evidence](../artifacts/campaign55/ulamsigns.json)

**A closed path's periodic power can leave an exact ambiguity that one additional power at a different frequency removes.** This holds for every length of the [LIV switch family](campaign54_flows.md). There is an explicit choice of that frequency. Repeating two marks can erase the signal at every frequency. Whether a winding measurement then helps depends on whether the physical positions were changed too.

## The path, its marks and its clocks

Use fixed compass, radius two, $k$ switches $s_j\in\{-1,1\}$ and the chronological steps
\[
  1,\quad 1+s_j+2i,\quad 1-s_j-2i,\quad 1
\]
per block, followed by the single chord $-4k$. The full period is $L=4k+1$, length $\ell=k(8+2\sqrt2)$. The public index list is $(1,2,14,28)+28j$ per block, followed by $28k+1$. The last step is the specified backwards chord. Only the first block fits the initial 32-label catalogue. The longer lists are synthetic extensions.

Call the two affected departures in each switch $B,C$. Each has its own positive mark $p_h$ and contributes $v_h p_h^{i\gamma}$ to the sum $W_\gamma$. The observation is $|W_\gamma|^2/\ell^2$. Multiplying all marks by five, rotating all axes or moving the first date together with the marks leaves this power unchanged. The panel checks these operations on the additional frequencies. Constant marks cancel by closure. With the actual shortcut clock $1,2$ across two laps, each departure meets each value once since $L$ is odd. The sum is $(1+2^{i\gamma})\sum v_h=0$ identically.

For marks $2^h$ set $z=e^{i\gamma\log2}$. The wave is the chronological polynomial $\sum_h v_h z^h$. Compare three observations.

* The open $4k$ steps and all their ordinary lags give precisely the choices $s$ and $-s^R$ by the [LIV proof](campaign54_flows.md), with reversal denoted by $R$.
* The closed $L$ steps and their $L$ **cyclic** lags give exactly the same choices, as proved below.
* All ordinary lags including the chord give just one choice. In fact one explicitly chosen power on this last path suffices in exact arithmetic.

### Proof for the closed period

At an $L$th root of unity move the chord to date zero by cyclic rotation. Write $w=z^4$, $U=\sum_{j=0}^{k-1}w^j$, $S=\sum_j s_j w^j$, $D=z^2(1-z)$. At every nontrivial root the wave becomes
\[
   V(z)=-L+DS+2iDU.
\]
Indeed the other constant horizontal terms sum to $-1$. Write $S^R=w^{k-1}S(1/w)$. Since $z^L=1$, $\overline{DS}=-DS^R$ and $\overline{DU}=-DU$. The number $b=2iDU$ is real and nonzero. The powers at $z$ and $\bar z$ are therefore
\[
  |-L+DS+b|^2,\qquad |-L+DS-b|^2 .
\]
Their difference recovers $\Re(DS)$, their sum then recovers $|DS|^2$. Thus the observations determine $S-S^R$ and $SS^R$ at every such $w$. The map $z\mapsto z^4$ permutes the roots. There are $4k$ distinct sample points for polynomials of degree at most $2k-2$. It follows that $(S+S^R)^2=(S-S^R)^2+4SS^R$ is determined as a polynomial. Its square root is unique up to sign, giving precisely the two schedules claimed. Conversely both candidates reproduce every cyclic power, including zero at $z=1$. The argument uses the complex planar power, retaining its directional dependence at conjugate frequencies.

### A single prescribed angle for all schedules

This additional theorem was obtained after fixing the numerical windows. It uses no zero selection. For any positive even integer $t$ with $\gcd(1+t^2,k)=1$, use
\[
   z_t=\frac{1+it}{1-it},\qquad \gamma=\frac{2\arctan t}{\log 2}.
\]
One such choice is $t=2k$. A single $t=4$ works for all four experimental lengths. **The power at this angle with the geometric marks is injective on the entire schedule set.**

Keep the chord last. For two distinct schedules let $a,b$ be the first and last differing switch indices. Compare their unnormalized power Laurent polynomials $\sum_{u,h}\bar v_{u} v_{h} z^{h-u}$ over ordered pairs of step numbers. The largest possible positive differing lag is
\[
 d=\max(4k-1-4a,\ 4b+2).
\]
The two arguments are distinct modulo four. At the larger lag there is a unique differing endpoint pair, either the first changed departure against the chord, or the initial unit step against the last changed departure. The coefficient is respectively $\pm8k$ or $\pm2$. These are exact Gaussian integer lags. Multiplying the difference by $z^d$ gives an ordinary polynomial of degree $2d$ with that leading coefficient.

If its value at $z_t$ vanished, multiply by $(1-it)^{2d}$ and apply the ring map $i\mapsto-t$ modulo $1+t^2$. Every term except the leading one vanishes. The leading term becomes the stated coefficient times $2^{2d}$, a unit by the hypotheses. This proves injectivity. The panel uses integer numerators for the exact comparison. A nonzero normalized gap is at least $1/((1+t^2)^{4k}\ell^2)$, since each positive or negative lag has denominator dividing $(1+t^2)^{4k}$. This conservative bound illustrates the importance of pricing precision.

| Switches | Minimum gap at $t=4$, all | Same, lag partners only | Quarter-turn gap at one differing departure |
|---:|---:|---:|---:|
| 3 | .009377 | .021286 | .007581 |
| 5 | .00015786 | .005354 | .002729 |
| 7 | .000001937 | .002078 | .001392 |
| 9 | .0000003241 | .001412 | .0008423 |

An ordinary periodic frequency samples the root grid and therefore cannot implement this extra observation. Geometric marks grow exponentially in numerical value, with $4k+1$ bits for the largest label. The preset angle supplies the same phases without transmitting the labels individually if the rule is shared.

## The cost of the missing direction

The probe at $4j+3/2+i$ has winding $w_j=(s_j-1)/2$. For a known lag pair, choose the first differing index. The test visits exactly one puncture and separates the pair. Among 256 pairs for $k=9$ the chosen indices 0 through 4 occur $128,64,32,16,16$ times. Since $k$ is odd, installing just the middle probe in advance also suffices. For even $k$, one index from each mirrored pair suffices as a fixed menu. It is necessary because all other mirror pairs can be chosen antisymmetric, leaving a difference only in that pair.

Continuing a spatial complex power $(Z-a)^\beta$ around the path multiplies it by $e^{2\pi i\beta w_a}$. In particular a square root at the middle puncture gives the middle sign. The panel checks this via the sum of principal arguments of successive displacement ratios relative to the puncture. No path touches the puncture. Positive label logarithms use the real log at each departure and have no such branch continuation.

For a separate power reading at zero frequency turn just departure $B$ of block $j$ through angle $\theta$. Closure leaves $(e^{i\theta}-1)v_B$. Since $|v_B|^2$ is 4 or 8, a quarter-turn gives powers $8/\ell^2,16/\ell^2$ and a half-turn doubles both. A half-turn maximizes the gap among all single controlled departures since only $B,C$ depend on the sign. With absolute errors at most $\epsilon$, a quarter-turn is sufficient exactly when $\epsilon<4/\ell^2$. A half-turn requires $\epsilon<8/\ell^2$. At nine switches both pass at $2^{-12}$ and fail at $2^{-8}$. The site menus and the one adaptive query have the same prices as the winding tests under the corresponding precision condition.

### Reading many signs together

Without the lag observation, a controlled-phase method needs a distinct phase between $B,C$ at **every** switch. Omitting both makes that switch invisible. This gives a lower bound of $k$ installed individual departure changes. A single power on the otherwise unmarked path achieves it.

1. Rotate $B$ in block zero by $3\pi/4$. For $j\ge1$ put $w=2^{-j-3}$ and rotate $B$ by $-\arcsin w$. Leave all other steps alone.
2. The first marked contribution after subtracting the unmarked path has real part at most $-\sqrt2$ and imaginary part at most $-2$. Later changes have total magnitude less than $1/2$, since $|v_B|\le 2\sqrt2$, the phase change has modulus at most $\sqrt2 w$ and $\sum w<1/8$. They have nonpositive imaginary part. Changing the first sign raises the first contribution's squared magnitude by $4(2+\sqrt2)$. Each tail perturbs the squared magnitude by at most $4\sqrt2+1/4$, leaving a gap greater than one across that first sign.
3. At equal first sign, a lexicographic increase makes both coordinates more negative. The first differing weight exceeds its finite tail. The same holds for $1-\sqrt{1-w^2}$ since halving $w$ reduces that quantity by at least a factor of four. The imaginary decrease is at least $2w_{k-1}$. Thus the normalized power increases by at least $2^{1-k}/\ell^2$ between successive words.

A second design pays $2k+1$ phase changes for better resolution. Turn the chord by $\pi/2$ and apply opposite rotations $\pm\arcsin 2^{-j}$ to $B,C$. The real part is independent of every sign. The imaginary part is
\[
 -4k+2\sum_{j=0}^{k-1}2^{-j}s_j.
\]
It stays negative and advances in uniform steps $h=2^{3-k}$, ending at $-b$ where $b=4k-4+h/2$. The exact minimum power gap is $(2b+h)h/\ell^2$. At nine switches the first design has minimum gap $4.127\cdot10^{-7}$, while this one has $1.0534\cdot10^{-4}$. At $2^{-16}$ the first leaves 24,238 unresolved pairs and the second leaves zero.

There is an all-size lower bound on precision. Every fixed unit-phase assignment gives $W=C+\sum d_j s_j$, $|d_j|\le2$, with $|C|,|W|\le\ell$. For uniform independent signs the mean squared variable part is at most $4k$. At least three quarters of words lie within $4\sqrt k$ of $C$. Their normalized powers lie in an interval of length at most $16\sqrt k/\ell$. Hence for a single real power the smallest gap is $O(2^{-k}/\sqrt k)$. Absolute precision costs at least $k+\tfrac12\log_2 k-O(1)$ bits, and the turned-chord design costs $k+\log_2 k+O(1)$. Closing this gap remains open. These prices concern additive errors on powers. If the phases themselves have errors bounded by $\eta$ radians, add $2\eta$ to the error budget by the triangle inequality.

## Repetition can remove the possibility of recovery

Give $B,C$ the same earlier mark on a set $E$ of switches. On the **same drawing**, each such pair contributes $2p_B^{i\gamma}$ independent of its sign. For the other switches use distinct prime marks. The full label wave loses exactly the erased signs. The curvature at zero already separates the unerased signs by the [signed logarithm argument](campaign55_spirals.md#a-phase-from-the-supplied-integer). The common real log sum stays negative and the remaining ratios involve disjoint prime labels. There are $2^{k-1}(2^{|E|}-1)$ unordered collisions. With $E$ equal to the even indices, there are 12, 112, 960 and 7,936 for lengths 3, 5, 7 and 9.

Adding the **original** lag information leaves only the partner pairs whose signs agree outside $E$. For even-index repetition the counts are 0, 8, 0, 64. Indeed for $k=2q+1$ and odd $q$, the middle sign is unerased. For even $q$ the $q$ odd indices have to be antisymmetric in mirrored pairs. The even positions are free, giving $2^{3q/2}$ unordered partner pairs. In this fixed-drawing problem the winding or a suitable extra phase still works.

If the actual indices are repeated, recompute the [parent chart](campaign54_flows.md). The point formerly at index $14+28j$ now has index $2+28j$. Both parent choices give the same point, from a unit move at the anchor or a zero move at the previous site. The affected steps become $0,2$. Hence the marked wave numerator with equal marks stays the same, while the path length drops to $8k+2(k-|E|)\sqrt2$. All observations of this physical path, including every winding and every subsequent controlled phase, lose the erased choice. The archived partner counts for these controls refer to the **original** paired schedules. They do not assume the former lag measurement can still be obtained from the changed path.

## Tests at finite precision

The [protocol](fiftyfive/ulam_plan.md) fixed two additional five-ordinate panels, 6–10 and 26–30, and five controls each. Use the quarter, half and three-quarter points of the following gaps, an equally spaced grid with the same endpoints, and each true ordinate shifted by .01. The table shows minimum Euclidean distances across five powers on ordinary prime marks and the best alternative distance among those five controls, for all pairs.

| Switches | 6–10 | Best control | 26–30 | Best control |
|---:|---:|---:|---:|---:|
| 3 | .05784 | .05760 | .07531 | .08360 |
| 5 | .03430 | .03460 | .02008 | .02150 |
| 7 | .01154 | .01770 | .00818 | .01279 |
| 9 | .00929 | .01107 | .00705 | .00796 |

The outcome can reverse when restricting to ambiguous lag partners. At nine switches, 6–10 gives .03328 versus .03320 for the best alternative. The other panel gives .01221 versus .01263. This deterministic comparison does not select zeta ordinates as a generally preferred instrument.

Count a pair as unresolved if every coordinate difference is at most $2\epsilon$. At $k=9$ there are 130,816 unordered pairs. For $2^{-8}$ the two true prime panels leave 2 and 319 pairs respectively, but neither misses any lag partner. Index marks leave 32 and 644 pairs and geometric marks leave 26 and 42. Every true and control panel for these three distinct mark lists resolves all schedules at $2^{-12}$ for each tested length. Prime curvature alone leaves 22,031, 1,192, 28 and 0 pairs at the four registered precisions at $k=9$. Geometric curvature sees just counts and leaves 24,054 even at $2^{-24}$. Repeating the even marks leaves at least the 7,936 forced collisions even at arbitrary precision.

[Panel](fiftyfive/ulamsigns.py) · [Archive](../artifacts/campaign55/ulamsigns.json) · [Independent checks](../test_composition55_ulamsigns.py). For each numerical panel the two rows concern all and partner pairs. Entries are the minimum Euclidean distance, two example schedule numbers in lexicographic sign order starting at zero, and unresolved counts for error exponents 8, 12, 16, 24. The numerical comparison uses binary64 with a margin check against the budgets. Tests repeat the nearest nine-switch true-panel readings at 50 decimal digits and the rational-angle minima at 180 digits. The algebraic phase design and exact structural losses were derived separately from the registered panel comparison.

A next reverse test is to take the **same** per-departure phase assignments into the coupled derivative experiment and determine what precision of the observed return still separates the signs. In the opposite direction the derivative's first missing coefficient should specify which controlled phase to add. An unchanged physical path after repeating indices is a necessary failure control.
