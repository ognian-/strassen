# LX · One time reading and the last moving centre

[Prediction](sixty/gamma.md) · [LIX precision](campaign59_precision.md) · [Support and normalization](campaign58_encounters.md) · [Exact cap bounds](sixty/cap.py) · [Evidence](../artifacts/campaign60/cap.json) · [Directory results](campaign60_gamma.md)

For the seven-dimensional family and error contract of LIX we can replace unspecified small and large constants by **1 and 1.15**. Removing a single component during just the last smoothing window reduces both limiting bounds to one.

Use $S=(c_0\delta/\varepsilon)^2$ with $\delta=1/4096$. A gradient error of norm $e$ in the scaled function corresponds to $\eta=\delta e/\varepsilon$ in raw units. An optional value observation has its own absolute error allowance $e$. Success means true gradient norm below $\varepsilon$ with probability at least half. Errors can be adversarial across the run.

* At every fixed $e/\varepsilon<1$ the query orders in the [directory calculation](campaign60_gamma.md) are attainable with gradients. This includes the linear regime. The controller needs at most one final position correction per crossed gap and it can do this **before** the next platform.
* At $e/\varepsilon\ge23/20$ even the combined oracle and all radial variables need not allow half-success at any cap, for the original and selected clocks. This part needs a strictly positive terminal radius almost surely and fresh uniform interval and unit-ball draws. The argument allows dependence among radii independent of those draws.
* Withhold only the **time component** for $S-2W-\sqrt S<t<S-2W$ on the root's last gap, in raw coordinates. Keep the optional value and all spatial readings. Then every fixed ratio **above one** is impossible under the same positive-radius hypotheses. The upper construction for ratios below one still works. The value exactly at one and the gap $[1,23/20)$ with full access remain open.

## A correction before arrival

Use the [mesh and two-ray inverse](campaign59_precision.md#a-grid-with-a-reliable-angular-measurement), with the same $D=X^h$, $R=X^b$, $W=20D^b$. At stored error at most $\delta$ and measured error at most $\delta$, the strict large-scale entrance margins and separation of the two measured rays still hold. The waiting test in the gap also survives. At rest the corrected spatial norm is at most $7\delta<1/100$ and the time reading is below $-1/2$. At displacement at least one, either the spatial component exceeds $0.06(1-\delta)-\delta$ or the $r>0.9$ time test passes to the other side. On the final window specified above the waiting test must fail by the known travel distance alone. No time reading is required there.

Thus the [LIX shifted bisection](campaign59_precision.md#a-gap-without-a-small-denominator) still supplies an estimate of the next centre to $O(\delta R/\sqrt D)=o(\sqrt D)$. At a leaf the same estimates use the single gap. The tentative estimate alone is too imprecise to carry repeatedly. Make one fresh correction at
$$
 t_*=T_e-2W-\sqrt X .
$$
The remaining longitudinal displacement is exactly $\sqrt X$. Write $z_0$ for the starting centre, $C_*$ for its current position and $l=|(C_*-z_0)_1|$. Then $l=L_e-\sqrt X$ and
$$
 z_{\rm end}=C_*+\sqrt X(C_*-z_0)/l .
$$
Evaluate the inverse of this last affine-segment calculation on the tentative endpoint. It predicts $C_*$ to $o(\sqrt D)$ since $L_e\ge R\gg\sqrt X$ and the direction ratio is at most seven. Here the outgoing platform is spatially absent, the incoming one has not begun and the ancestor cutoffs are flat. The depth is known. Invert the corrected spatial gradient on the small radial branch at this date. On a ball of radius $o(\sqrt D)$ both radial and tangential derivative magnitudes tend uniformly to six by [the exact formula](campaign59_precision.md#a-fresh-reading-independent-of-old-errors). For example take a ball twice the proved position bound and project the measured vector onto its image before inversion.

The resulting position error is at most $\eta/(6-o(1))$. The endpoint formula multiplies it by at most $1+O(\sqrt X/R)$, adding only $O(\delta\sqrt X/R)$ from the old reference. The same small-radius inversion works for a purchased entrance. Increase the fixed bottom threshold to preserve stored error at most $\delta$ at every date. Full traversal under this rule is linear since $\sum X^{-h}(1+\log X)$ over the depth scales is bounded, accounting for the internal gaps per unit length, and the leaves have bounded duration. Ordinary noisy descent is unnecessary.

At the root the endpoint error improves to $\eta/6+o(1)$. Choose the exit time as in LIX and correct the spatial coordinate for the known term $d_S(z)/512$. The raw norm is at most $\eta+o(1)<\delta$. All margins use a fixed ratio below one. This calculation accounts for an actual moving measurement. Calling that measurement a free prediction would hide the cost of the new information.


## Cost of a tangent change

Now vary only the final transverse displacement at the root, leaving its radius, longitudinal draws, last child exit and all earlier data fixed. The difference of the two ends of the last leg is $(L,w)$ in axial and transverse coordinates. Put $s=\|w\|/L$. We have $s\le1+o(1)$ by the alternating signs, independent axial draws in $[1,2]$, and child displacement $O(D^b)=o(R)$. Consider a unit variation $d$ in the five transverse coordinates orthogonal to $w$. The position changes by $\psi d$, where $\psi\in[0,1]$ is the travelled fraction, and its velocity by $O(1/R)$. The trajectory velocity $V$ is perpendicular to $d$. No platform depends on that endpoint. Before the final gap nothing changes.

Inside the well write $v=z-C(t)$, $r=(1+\|v\|^2)/A$, $u=v/\|v\|$ and set
$$
 a=(1-r)^2,\quad b=4r(1-r),\quad M=aI-buu^\top .
$$
Use any $u$ at zero. The six spatial components of the gradient vary by $-6\psi Md+o(1)$ per unit change. The time component varies by $6\psi V^\top Md+o(1)$. Indeed differentiate $6(1-r)^2v$ and its negative pairing with velocity. Replacing $\|v\|^2/A$ by $r$ costs $O(1/A)$. The extra velocity term is $O(\sqrt S/R)$ and the depth derivative contributes $O(\|\nabla A\|/\sqrt A)=o(1)$ by the [platform estimates](campaign58_encounters.md#derivatives-gap-and-the-last-exit) on this gap. At the well boundary the derivatives match. Outside it the variation vanishes. The value in units comparable with the gradient, i.e. raw value divided by $\sqrt S$, changes by at most
$$
 6\sqrt{3+o(1)}\max_{[0,1]}\sqrt r(1-r)^2<6
$$
per unit change. Here $A\le3S+2\sqrt S$.


Writing $p=(u\cdot d)^2$, the squared gradient sensitivity divided by 36 is bounded up to $o(1)$ by
$$
 \psi^2\left((a-bp)^2+(1+\|V\|^2)b^2p(1-p)\right).
$$
Only one smoothing part of $\theta=P_S(L-P_S(S-t-2W))$ can be in transition. The derivative of the positive part on its unit transition is $40x^3-75x^4+36x^5$, with maximum $16/9$ at $2/3$. Thus $\|V\|^2\le(256/81)(1+s^2)$. The extra term from $s^2$ is bounded by $64s^2/81$. For fixed squared speed bound $J$, maximizing the concave quadratic in $p$ gives at most $a^2$ when $(1+J)b\le2a$, and otherwise at most
$$
 a^2+\frac{((1+J)b-2a)^2}{4J}.
$$
The [rational Bernstein certificates](../artifacts/campaign60/cap.json) bound this last quartic by $227/200$ for $J=256/81$ on $[81/755,1]$, and by one for $J=2$ on $[1/7,1]$. Below each interval the first bound applies. We can therefore use
$$
 K(s)^2=227/200+64s^2/81
$$
as an upper bound on the leading squared sensitivity divided by 36.

Without the indicated time reading, use $K=1$. During the initial smoothing $\psi=O(\sqrt S/R)$, during bulk travel $\|V\|^2\le2+o(1)$, and during the final taper only the spatial part of this test is available, whose normalized operator norm is at most one. After the taper the centre is stationary.


## A whole transcript for an uncertain exit

Let $q=11499/10000$ for full access. For the restricted time channel choose any $1<q<e/\varepsilon$. Use geodesic distance
$$
 \rho=\frac{\delta q}{6 K(s)}
$$
on the four-sphere of possible $w$ with its length fixed. Take a uniformly random direction on that sphere's tangent space and move by $\rho$ to a substitute $w'$. Answer **every** query using the same substitute. The preceding bounds along the arc and the slack in $q$ make this a valid adversarial oracle for all large $S$. We can answer truthfully on exceptional support events as follows.

Condition on all radial variables and all other primitive draws. The transverse endpoint is uniform in a five-ball of radius $R T$. Up to a translation this is the distribution of $w$. With probability tending to one the point is at least ten units inside its support and $\|w\|$ tends to infinity. For definiteness require $\|w\|\ge\sqrt R$ and use the exact oracle outside these two conditions. The exceptional probability tends to zero by the volume bounds conditional on each $T>0$, then bounded convergence. Discarding another fixed-width boundary layer costs $o(1)$ as well.

Conditional on $\|w\|$ the initial law is surface measure restricted to the translated ball. The fixed-angle transition is symmetric for surface measure by rotation invariance. Consequently, given a substitute away from the boundary, the possible true vectors are uniform on the reverse latitude, a three-sphere of Euclidean radius $\|w\|\sin(\rho/\|w\|)=\rho+o(1)$ in an affine four-space. For example, on seeing a substitute at least twelve units inside, every reverse neighbour satisfies the ten-unit test. Giving the controller all these conditioning data and the substitute can only help. Its replies still reveal nothing about the remaining latitude. This also handles adaptive stopping. One can fix an adversary seed by averaging.

A successful point must lie after the root end. The [LIX argument](campaign59_precision.md#a-matching-obstruction-on-the-random-family) first bounds the distance from the true centre by $1/100$. Substituting this bound gives $r=O(1/S)$ there. Thus for **fixed output** the true centre must lie within $\delta/6+o(1)$ of $z+\nabla d_S(z)/3072$ by the spatial gradient alone. On the reverse latitude a ball with radius fraction $v<1$ covers at most the cap above height $\sqrt{1-v^2}$, by tangent geometry. Take $v=K(s)/q$ in the limit. The cap fraction is strictly below half. This finishes the time-restricted result where $K=1$. For full access we must also bound the chance that $v\ge1$.


## Integrating the exceptional angles

Use the upper bound one for $v\ge1$. Otherwise write $u=\sqrt{1-v^2}$. The coordinate density on the unit three-sphere is $2\sqrt{1-x^2}/\pi$. Using $\sqrt{1-x^2}\ge 1-x^2$ and $\pi<22/7$ bounds the cap fraction by
$$
 \tfrac12-\tfrac7{11}(u-u^3/3).
$$

After scaling by $R$, the longitudinal length is the sum of two independent uniform $[1,2]$ draws up to a uniform $o(1)$ from the last child exit. The transverse length is dominated up to the same error by the distance $Y$ between two independent full unit five-ball draws. Indeed shrinking either ball can only increase the chance their difference lies in a fixed centred ball. Condition on the point in the ball being shrunk and integrate the intersection volume in the other ball. By slicing parallel to the line of centres this volume decreases with separation. This argument works **conditional on the scales**, and the axial draws remain independent.

By intersecting two unit balls at separation $s$, the radial density of $Y$ is
$$
 5s^4\left(1-\frac{15}{8}\int_0^{s/2}(1-x^2)^2\,dx\right)
 \quad(0<s<2).
$$
Thus the cumulative function is $s^5-\frac{75}{8}(s^6/12-s^8/96+s^{10}/1600)$. Partition both this radius and the triangular sum of the two interval draws into bins of width $1/64$. Use the largest radius and smallest axial sum on each rectangle for the increasing cap bound. At the discontinuity use the larger value. The comparison law is continuous, so the uniform vanishing length errors do not affect the limiting integral. The [exact upper sum](../artifacts/campaign60/cap.json) is below **0.493639** with square roots rounded down to six places. The coarser width $1/32$ failed to certify a strict half. The finer bound proves the impossibility claimed at $23/20$.

Run `python -B -m composition.sixty.cap --out /tmp/cap.json`. The archive verifies the two quartics and the integrals. The distributional argument depends on fresh directions, positive terminal scale and a common substitute over all queries. At a zero atom the ball can collapse and this particular obstruction is unavailable. The [block law](campaign60_gamma.md) retains the atom separately. A natural return experiment is to allow a fixed number of time probes in the missing interval and price their improvement against the angular ambiguity.
