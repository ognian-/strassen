# Power precision, rotated logs and a new connection to sparse addresses

[Registered tests](fiftysix/integer_contract.md#periodic-comparison) · [LV path](campaign55_ulamsigns.md) · [Exact collisions](campaign56_powerfibres.md) · [Panel](fiftysix/returnphase.py) · [All angles and prices](../artifacts/campaign56/returnphase.json) · [Checks](../test_composition56_returnphase.py)

**Any prescribed lexicographic one-power design needs $k+\log_2 k+O(1)$ bits at optimum. Freeing the order saves an unbounded additive number of bits for all sufficiently large lengths.** We reduce the optimum on collinear phase differences to a separated subset-sum question, use an external theorem to improve the general upper cost, and give concrete finite designs. The exact asymptotic optimum over all phase assignments remains open in this work.

## Identical marks on two instruments

Use the [LV chronological departures](campaign55_ulamsigns.md#the-path-its-marks-and-its-clocks) $v_h$ including the chord. The common path length is $\ell=k(8+2\sqrt2)$. Give departure $h$ the unit phase $q_h$ and observe $W=\sum_h v_hq_h$. The normalized power is $P=|W|^2/\ell^2$. Local derivatives $2^{\Re(v_hq_h)}$ multiply around the lap to $M=2^{\Re W}$. The second lap with phases $-iq_h$ yields $M'=2^{\Im W}$. Hence
\[
               \ell^2 P=(\log_2 M)^2+(\log_2 M')^2.
\]
The code checks the two separate products as well as the sum on every word through nine switches. At the [consecutive marks](campaign56_switchdegree.md) the **first** real logarithm alone recovers the word with a known compass and reference, even modulo one. The very same marks on the power instrument produce the [three exact ambiguities at five](campaign56_powerfibres.md).

For calibrated logs the known all-minus value is computed at no measurement cost when all offsets, labels and phases are specified. Otherwise a matching physical reference costs one additional scalar reading. The consecutive circular separation is $h=2^{-k}$. With worst absolute errors $e,e_0$ in the two logarithms one needs $e+e_0<h/2$. For multiplicative gain intervals with relative error $\rho<1$ the width in log units is $d(\rho)=\log_2((1+\rho)/(1-\rho))$. Thus the sharp uniform relative condition on circular observations is $d(\rho)+d(\rho_0)<h$, taking zero reference error when known. A common multiplicative gain cancels in a measured ratio. For absolute gain errors $E$ the corresponding relative width depends on the actual multiplier through $\rho=E/M$. Uniformly one may substitute the smallest possible multiplier. For an unwrapped absolute gain observation with known reference the sharp threshold is half the smallest actual gain separation.

A common rotation leaves power invariant. If unknown and continuous, a single projected calibrated difference can always be zero for any word after choosing a suitable compass. Even two orthogonal log differences leave a rotation ambiguity. The two words with just their first or just their last switch changed have equal difference magnitude. With two raw orthogonal logs and a similarly measured nonzero reference the complex ratio fixes the orientation. The all-minus reference is nonzero for the consecutive marks, since $A+iB$ in the [field decomposition](campaign56_powerfibres.md) cannot vanish with $A,B\in\mathbb Q(i\sqrt{15})$ and $B\ne0$. This design pays two raw and two reference scalars. A known calibration chord with real residual $8k$ would also give a nonzero orientation reference.

A slip at one departure is different. Changing just the first middle phase of one switch to equal its partner makes their sum independent of the switch. This destroys even the complex reading. A selected winding at that site repairs the loss on the unchanged drawing. When the physical indices themselves collapse, that repair also fails. With a phase error at most $\eta\le\pi$ at one known departure, the complex change is bounded by $2|v_h|\sin(\eta/2)$. Use that bound also for a scalar log and add any reference error. With common error in the whole compass the same bound holds with $|W|$ in place of $|v_h|$.

## How precision depends on the order of the signs

Write $W=C+\sum d_js_j$ where $d_j=q_{B_j}-q_{C_j}$ and $|d_j|\le2$. Consider the order on the $2^k$ words induced by increasing power. A collision makes the minimum gap zero. Otherwise let $B$ be the greatest rank distance across any edge of the Boolean cube, meaning a one-sign change. An edge changes $W$ by at most four, hence power by at most $8/\ell$. Consequently
\[
                \min\Delta P\le \frac{8}{\ell B}.
\]
In a lexicographic order, including any permutation and reversal of coordinates, $B=2^{k-1}$. The [LV turned chord](campaign55_ulamsigns.md#reading-many-signs-together) attains the resulting order of magnitude $1/(k2^k)$. This settles the precision gap for order-preserving designs. More generally any asymptotic improvement must shorten every long cube edge in the induced order. The unrestricted [LV concentration bound](campaign55_ulamsigns.md#reading-many-signs-together) gives $O(2^{-k}/\sqrt{k})$.

### A different ordering and a return to the address problem

Let $f_{\mathbb R}(k)$ be the smallest possible largest member of a positive real list with all subset sums separated by at least one. Restrict first to **collinear** $d_j$, which can still give noncollinear $W$ because of the constant term. Then the optimal single-power gap is
\[
                      \Theta\left(\frac1{k f_{\mathbb R}(k)}\right).
\]

For the upper bound reflect signs to make every $d_j$ a nonnegative multiple of a fixed unit vector. Two subset sums of these lengths have distance at most $2/f_{\mathbb R}(k)$ by rescaling. Their two complex amplitudes differ by at most $4/f_{\mathbb R}(k)$ and hence their powers by at most $8/(\ell f_{\mathbb R}(k))$.

Conversely, for separated weights $a_j\le F$, set $w_j=a_j/F$. At the two middle departures use conjugate phases with imaginary parts $w_j,-w_j$, taking nonnegative real parts. Turn the chord by $\pi/2$, then rotate **every** phase by $-\pi/2$ for the log comparison. Now the imaginary part of $W$ is independent of the word and
\[
                       \Re W=-4k+2\sum_j w_js_j.
\]
All real parts are at most $-2k$ and separated by $4/F$. Hence the normalized power gap is at least $16k/(F\ell^2)$. The same phases yield a single unwrapped log gap at least $4/F$. This proves the equivalence on the stated subclass. It also shows how an advance in subset sums translates to unrestricted power measurements.

For positive integer weights write $f(k)$ for the corresponding minimum. The [machine-checked disproof of Erdős problem 1, statement and scope](https://github.com/tadamcz/erdos1/blob/4b1b079aca49e7fea8ff47cc5a4e95af8285b168/README.md#the-result) gives arbitrarily large lengths with $f(k)/2^k$ arbitrarily small. We use this as an external theorem, without replaying the Lean development. Doubling a valid list and adjoining one gives $f(k+1)\le2f(k)$. Thus $f(k)/2^k\to0$ along **all** lengths. Since $f_{\mathbb R}(k)\le f(k)$, the general sufficient absolute precision cost improves from $k+\log_2 k+O(1)$ to at most
\[
        k+\log_2 k-\log_2(2^k/f(k))+O(1).
\]
The saving diverges. The theorem supplies no effective onset or rate here. A broad gap from the $k+\tfrac12\log_2 k-O(1)$ lower bound can remain. The collinear converse does not apply when the differences point in independent directions.

The same fact strengthens the [fixed-site theorem](campaign56_splitdegree.md). For any fixed integer $C$, eventually $f(\lfloor\log_2 N\rfloor+C)<N$. Leave those positions untouched and label the others independently. Distinct sums suffice for integral recovery. Therefore the maximum number of fixed sites exceeds $\log_2 N$ by a quantity tending to infinity. In reverse our two-degree projections permit equal sums that an ordinary subset-sum code forbids. Whether this weaker requirement reaches the upper correction $\tfrac52\log_2\log_2 N+O(1)$ is a separate question.

### Concrete prices

For lengths one through nine take $a_i=u_k-u_i$ for $0\le i<k$, using $u=(0,1,2,4,7,13,24,44,84,161)$ here solely as a finite list. These initial numbers appear in [the distinct sums table](https://mathworld.wolfram.com/ErdosDistinctSubsetSumsProblem.html). Every signed sum was checked directly. No optimality claim about the resulting phase assignments is needed.

| Nine-switch marking | Minimum normalized power gap | Raw base-two log gap | Raw gain gap |
|---|---:|---:|---:|
|Consecutive|$3.53\,10^{-7}$|0.005859|$1.12\,10^{-10}$|
|Turned chord and binary weights|0.00010534|0.015625|$9.96\,10^{-15}$|
|Turned chord and separated sums|0.00012654|0.024845|$6.96\,10^{-17}$|

The improvement in power and log resolution costs **more** precision when the physical error is absolute on a very small gain. This is a reason to state the instrument and calibration explicitly.

## Independent five-frequency controls

Use the [full LV protocol](fiftyfive/ulam_plan.md#periodic-comparison-on-marked-departures) through length nine, with new ordinate indices 11–15 and 31–35. The panel computes the ordinates and right neighbours at thirty working digits with substitution. It compares all five alternatives, including the translated panel, without choosing a winner in advance. The table gives minimum Euclidean separations of five powers using the public prime marks at the prescribed indices. Each entry is true / strongest control.

| Switches | 11–15 | 31–35 |
|---|---|---|
|3|0.10197 / 0.10927|0.03950 / 0.06903|
|5|0.02187 / 0.03528|0.02252 / 0.03913|
|7|0.024376 / 0.024370|0.01197 / 0.01554|
|9|0.010109 / 0.010022|0.005470 / 0.006900|

At nine and componentwise error $2^{-8}$ the two true prime panels leave 43 and 356 indistinguishable pairs. Restricting to the ambiguous lag partners leaves zero in both tests. At $2^{-12}$ both separate all pairs. There is no uniform advantage for the true panel. The archive retains all four budgets, geometric and index marks, prime and repeated marks, the changed physical paths, and curvature separately. Its row convention is minimum distance, pair labels and unresolved counts in increasing precision. Here schedule indices use chronological lexicographic order. The [exact recurrence](campaign56_powerfibres.md) labels its separate witnesses with the first bit least significant.

On each path the open ordinary and closed cyclic lag probes retain the pair $s,-s^R$. Including the chord in ordinary lags separates all pairs. Closure and the two-lap shortcut clock again cancel at every frequency. Repeating every even physical index erases 7,936 pairs at nine. Moving the first date and its marks together, multiplying the labels by five, and rotating the compass leave normalized power unchanged. For the surviving ambiguous lag pair on an unchanged drawing, a measured winding at the first differing switch or a continued spatial square root there recovers the sign. Turning just the selected departure at zero frequency by a quarter or half turn gives power gaps $8/\ell^2$ or $16/\ell^2$. This uses the disclosed location. Without it the fixed winding list needs the middle site for odd lengths or a member of each mirror pair for even lengths.
