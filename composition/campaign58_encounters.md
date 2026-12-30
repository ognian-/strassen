# LVIII · A late entrance can change the cost of stationarity

[Forecasts](fiftyeight/encounters.md) · [Calculations](fiftyeight/encounters.py) · [Exact records](../artifacts/campaign58/encounters.json) · [Independent checks](../test_composition58_encounters.py) · [Radial inverse](campaign58_radial.md) · [Overlap](campaign58_acquisition.md)

The failed estimate at transverse exponent three led to an algorithm. Search a small region at each of several late child entrances. Landing on a platform puts the objective close enough to its minimum that ordinary descent can finish cheaply. One implementation uses values to choose a starting point without identifying the entrance. A second tests one time derivative just before each proposed entrance.

The table gives deductions for one fixed family, with independent signed interval draws. The transverse space has five coordinates. Every radius scales a fresh independent uniform **ball** sample. The clock of [the radial experiment](campaign58_radial.md) has parameter $u=3$ throughout the first three rows.

| Transverse law | Success averaged over the draw and the algorithm's independent seed | Reason |
|---|---|---|
| Fresh original radius at every draw | $\Theta(\varepsilon^{-58113/32921})$, exponent about 1.76523 | Recursive late entrances and exact exit recovery in §8 |
| Fresh once-selected radius at every draw | $\Theta(\varepsilon^{-2})$ | Uniform small balls of exponent 4.99 |
| One original radius shared across the tree | $\Theta(\varepsilon^{-2})$, even with its value announced | Condition on a radius bounded away from zero |
| Four uniform coordinates times one Cantor coordinate | $\Theta(\varepsilon^{-2})$ | Independent singular draws of dimension 4.99 |

The first and third rows have **identical one-draw laws**. The first and second have the same closed support. The upper bound in the first row uses the [recursive construction](campaign58_encounters.md#8-recovering-a-suffix-recursively). For the corresponding lower analysis and gradient-only implementation see [the separate proof](campaign58_stride.md). The simpler plateau method of §5 already separates these distributions without recursive exact inversion. If every fresh radius in the first row is announced before the first query, the [sharp cost](campaign58_stride.md#public-groups-of-radii) drops further to $\Theta(\varepsilon^{-116226/78169})$.

## 1. Source and contract

The source is Huanjian Zhou, Chengchang Liu and Taiji Suzuki, [*Gradient Descent is Optimal for Nonconvex Optimization when d ≥ 7*, v1, 23 December 2026](https://arxiv.org/abs/2612.39689v1). I checked the [paper](https://arxiv.org/pdf/2612.39689v1) and the [versioned source](https://arxiv.org/src/2612.39689v1), particularly `recursive_family.tex`, `query_bound.tex`, `geometry.tex` and `app3.tex` through `app4.tex`. Their Theorem 7 is a worst-case lower bound for first-order optimization. The changes of law, search, thresholds and comparisons below are our deductions. There is no priority claim.

Freeze $d=7$, $\beta=1$ and the paper's deterministic family. The split into time, signed longitudinal coordinate and five transverse coordinates remains fixed. For sufficiently small $\varepsilon$ the family parameters, time partition, scales and probability model are public. Exact queries return value and gradient. A procedure has a cap on calls for every run. Its output, possibly unqueried, must have gradient norm strictly below $\varepsilon$. Use measurable decision rules on all histories, an independent seed and a success probability at least $1/2$. Distinguish the following conventions.

* **Distributional** success averages over the specified law as well as the seed. Compare algorithms under the same oracle, normalization, time partition and accuracy. The first table uses this convention.
* **Worst case** requires success on each promised function separately. A distributional lower bound also holds in the worst case on that support. A distributional upper bound needs an additional guarantee for a worst-case conclusion. Section 5 gives an explicit promise making the fast search uniform. On the full normalized class the worst-case exponent stays two.

In the paper's [§4](https://arxiv.org/pdf/2612.39689v1#page=5), write $S$ for the root duration, $S_0$ for the fixed stopping threshold and $X$ for any node duration. Put
\[
 b=11/14,\quad h=b+14^{-3},\quad p=1/2,\quad
 D=X^h,\quad R=X^b,\quad W=20D^b,\quad w(X)=\sqrt X.
\]
A node has $n=\lfloor X/(D+16R)\rfloor$ children when $D\ge S_0$, each of duration $D$, separated and flanked by $n+1$ equal gaps of length $G$. Otherwise it is a leaf. The vector $u_i$ points from the node entrance to child $i$'s entrance. The final $u_{n+1}$ points to the node exit. Keep the sign $(-1)^{n+1-i}$ on the entire vector, multiply by $R$ and use a uniform longitudinal coordinate on $[1,2]$ independent of a vector $Z_\perp$ in the unit five-ball. The child exit is $v_i=u_i+V_i$. Here $V_i$ is the child's own terminal draw at scale $D^b$. It must be used consistently by child and parent. It is not sampled again. The baseline uses independent draws at all distinct addresses.

One $S_0$ and one normalization constant can be used in the whole table. The deterministic estimates are uniform over the allowed supports. Increase $S_0$ to meet all the finitely many probabilistic requirements before sending $S$ to infinity. None of the exponents below is inferred by treating a concentration exponent as ambient dimension.

## 2. Deterministic audit

Here are the support checks behind [Appendix B and Lemmas 3–6](https://arxiv.org/pdf/2612.39689v1). They apply to every allowed draw, including singular and repeated transverse scales. I use $A$ for the depth, $\Pi$ for the sum of platforms, $C$ for the center and $Z=1+\|z-C(t)\|^2$ for the well variable. The displacement law $Z_\perp$ is separate.

### Scales, endpoints and locality

1. The decisive positive exponents are
   \[
   h-b,\quad 1-h,\quad bh-p,\quad \gamma=b(1-h),\quad
   h(b+p)-1,\quad h(2b-p)-b .
   \]
   The last two are $205/19208$ and $2171/38416$. They imply $X=o(W w(D))$ and $w(D)/D^b\le D^b/R$. Take $S_0$ large enough that $w(D)\le w(X)\le D^b$, $3W<R$, $16R\le D$ and $D+16R\le X$. The floor in $n$ gives $8R\le G<16R+D/(n+1)<2D$ internally. At a leaf $G=X\ge8R$. The upper bound $2D$ is needed only for internal outgoing gaps.
2. The bounds $\|u_i\|\le3R$, $\|V_i\|\le3D^b$ and alternate longitudinal signs imply that every segment has signed longitudinal length of the prescribed sign, absolute length $L\in[R,5R]$ in that coordinate, and total length at most $7R$. This includes travel from the origin of the node to its first entrance. With $P_X$ the paper's smoothed positive part, the distance traversed on a gap ending at $T_e$ is
   \[
   \theta=P_X(L-P_X(T_e-t-2W)).
   \]
   Its two joins are flat through order two. The cutoff has $0\le P'_X\le3$ and $P''_X=O(1/w(X))$. Since $L+2W<G$, the motion starts within the gap and finishes by $T_e-2W$. The displacements telescope because $v_i=u_i+V_i$. Thus the child entrances and exits are reached exactly, $\|C'\|\le63$ and $\|C''\|=O(1/w(X))$ there. Convexity on each gap and induction through children bound distance from the node entrance by $4R$ throughout.
3. For a child starting at $a$ the platform is confined to the open interval from $a-2W$ to the end of its outgoing gap and to a ball of radius $2W$ at its entrance. Sibling supports can overlap in time only on their common gap and the spatial balls there are disjoint. Every strict descendant contributing within a child lies within $4D^b$ of its entrance. Indeed at any node the sum of two platform widths, the possible displacement $4D^b$ inside a child and the entrance bound $3R$ is below $4R$. Closed interval endpoints cause no stray derivatives because the cutoffs are flat.
4. Descend while the time lies in a child and its smoothed distance $d_D=\sqrt{D+\|z-U_{\rm child}\|^2}$ is at most $W$. Every ancestor platform then has full height. By telescoping at the stopping node the depth is $X+2\tau$ at local time $\tau$, less at most one partially or fully contributing child height $X+2t_i-D$, where $t_i$ is its local start. Hence $D/2\le D-4W\le A\le3X$ there. For $t<0$ the depth is between $S-2w(S)$ and $S$, and after $S$ between $3S$ and $3S+2w(S)$. In particular $1\le A\le4S$.
5. Where $Z<A$ the full-height property propagates down **every** interval containing the time. At each step $\|z-C(t)\|<4w(X)$ and $d_D\le w(D)+4w(X)+4D^b<W$ for the next child. Thus a miss beyond radius $2W$ during a child removes the well and its descendants. On a gap only ancestors and the adjacent children can contribute. A zero well has zero gradient including at equality. These are statements about the exact reply.

### Derivatives, gap and the last exit

Only the one additional platform can have a nonzero derivative. Its height is at most $3X$. Its two cutoffs give
\[
 \|\nabla\Pi\|\lesssim X/W=o(\sqrt A),\qquad
 \|\nabla^2\Pi\|\lesssim X/(W\sqrt D)=o(1).
\]
Here the small parameters are uniform as $S_0$ increases. Hence $\|\nabla A\|=O(\sqrt A)$ and $\|\nabla^2 A\|=O(1)$. Inside the well $\|\nabla Z\|=O(\sqrt Z)$ and $\|\nabla^2 Z\|=O(1)$ because the acceleration is multiplied by a distance at most $4w(X)$ on its gap. Elsewhere no derivative of $Z$ is needed.

Write $U=A-(A-Z)_+^3/A^2$ and $r=\min(Z/A,1)$. Its derivatives with respect to the two scalar arguments are
\[
 u=r^2(3-2r),\qquad v=3(1-r)^2,\qquad
 \nabla^2_{A,Z}U=-6(1-r)(-r,1)^{\otimes2}/A .
\]
Thus $1\le U\le A$, inside the well $Z\le U\le3Z$, and the chain rule gives a bounded Hessian everywhere, including the boundary. The actual unscaled function is
\[
      g_S=-S-t+2P_S(t-S)+U+d_S(z)/512 .
\]
Consequently the gradient has a uniform Lipschitz bound $C_*$. The initial value is at most $-S+3+w(S)/512$ and the infimum is at least $-2S-2w(S)$. The initial gap is at most $3S$.

For clarity, the small-gradient exclusion in [Appendix C.3](https://arxiv.org/pdf/2612.39689v1) also survives unchanged. Remove the final norm term to form $F$, and on $[0,S]$ differentiate along $\mathcal D=\partial_t+C'\cdot\nabla_z$, keeping $Z$ fixed. If $\|\nabla F\|\le1/256$ then $3/4\le u(2-\mathcal D\Pi)\le5/4$. The lower inequality and $\|\nabla A\|=O(\sqrt A)$ force $Z\gtrsim A^{3/4}$. In particular $\|\nabla_z Z\|\gtrsim \sqrt Z$ uniformly for large $S_0$. As $u\|\nabla_z\Pi\|=o(\sqrt Z)$ the spatial equation forces $v=o(1)$, hence $u>3/4$ and $\mathcal D\Pi>1/3$.

* On or after the contributing child's start, a point outside the well has $\partial_t F\ge1$. Inside the well it must be in the outgoing gap. If the radial cutoff varies, $z-U_{\rm child}$ has length greater than $W/2$ and differs from the traversed segment vector by at most $3D^b+4w(X)<W/2$. Its inner product with the direction of motion is positive. Both cutoff contributions therefore give $\mathcal D\Pi\le0$.
* Before that start the center is already fixed at the entrance. Now $Z>D/4$ and the spatial distance is at least $w(D)/8$. The incoming cutoff gives $\mathcal D\Pi\le27\|\nabla_z\Pi\|$. Both contributions to $\nabla_z F$ point outward, so $\mathcal D\Pi\le36\|\nabla_z F\|<1/3$.

Both cases contradict the required rise. Restoring the norm term changes the gradient by at most $1/512$. For negative time the center is zero and the platforms vanish. Inside radius $w(S)/4$ the time derivative is at most $-1/2$ for large $S$. Outside, the spatial norm term contributes at least $1/(512\sqrt{17})$ without cancellation. For $t>S$ the time derivative is one whenever $Z\ge A$ or $t\ge S+w(S)$. Thus gradient norm at most $\delta=1/4096$ requires $S<t<S+w(S)$, $Z<A$ and distance below $4w(S)$ from the final exit.

No step in these deterministic estimates uses uniform transverse volume. The independent coordinates and the law of the draws become important in the next step.

## 3. The conditional encounter estimate

### One candidate

Assume a uniform bound $\sup_y\Pr(\|Z_\perp-y\|\le r)\le K r^s$ for $0<r\le1$, $0<s\le5$, $K\ge1$. For larger radii use the trivial bound one. Distinct addresses can have different laws if they satisfy this common estimate. Condition on a field specifying the node entrance and a query. There are two contracts from [§5 and Appendix D.1](https://arxiv.org/pdf/2612.39689v1#page=30).

* A later stage $i$ requires fresh independent $(u_i,V_i,u_{i+1})$. A hit means closeness within $2W$ of the child entrance during that stage, or a connection hit during its outgoing gap.
* At the current child's connection, $u_i$ is known. The two draws $(V_i,u_{i+1})$ must still be independent of that field and of each other. In the gap a connection hit means membership in the well or closeness within $2W$ of the next entrance, including the terminal exit.

For $v_i$ take $\sigma=R$ in the first case, $\sigma=D^b$ in the second. Its transverse probability in a ball of physical radius $r$ is at most $K(r/\sigma)^s$. The full spatial probability is at most $2K(r/\sigma)^{1+s}$ by the independent interval coordinate. In the first case one may hold $V_i$ fixed and use a translated ball for $u_i$, then average. The sum retains independence between longitudinal and transverse coordinates. The same estimates with $\sigma=R$ apply to every fresh entrance at that scale.

There are three ways to hit.

1. An entrance ball uses the full bound at $2W$ and scale $R$.
2. While the center still waits at the outgoing child exit the coarser radius $4w(X)$ is insufficient for the estimate. The current platform is still at full height, since the wait implies $T_e-t-2W\ge L$ and $w(D)+4w(X)+3D^b<W$. Therefore $A\le3D+2G<7D$ and the well implies distance less than $7w(D)$ to $v_i$ relative to this node. Use $w(D)/D^b\le W/(20R)$. This step is essential for a **known** child entrance.
3. After departure let $H_e=P_X(T_e-t-2W)$. The inequality $|L-\theta-H_e|\le w(X)$ forces the next longitudinal coordinate within $5w(X)$ of $(z-U_j)_1+(-1)^{n-i}H_e$. This interval is known before revealing either longitudinal coordinate. Its probability is at most $10w(X)/R$. Given those coordinates the interpolation fraction $\lambda=\theta/L$ is fixed. Hold the endpoint with the smaller transverse coefficient fixed. The other lies in a ball of radius at most $4w(X)/\max(\lambda,1-\lambda)\le8w(X)$. The probability is bounded by $K(8w(X)/\sigma)^s$ uniformly in the first coordinates. Integrate with the interval indicator. Directly multiplying two unconditioned hit probabilities would lack justification. For $t>S$ on the final gap $\lambda=1$ and $H_e=0$, so the same argument works.

Put $J=(W/R)^{1+s}$ and $Q=(w(X)/R)(w(X)/D^b)^s$. We obtain
\[
             P_{\rm later}\le 2^{19}KJ,\qquad
             P_{\rm connection}\le2^{19}K(J+Q).
\]
Indeed two entrance balls cost at most $256KJ$, the wait at most $2KJ$, and $10\cdot8^5<2^{19}-258$. Only **one** factor of $K$ is charged in each estimate, a useful feature when truncating radial tails.

### Why an adaptive transcript still admits that candidate

Use the hidden chronological pointer of [Definition 10 and Appendix D.3](https://arxiv.org/pdf/2612.39689v1#page=33). A scan counts the next leaf and possibly skips a block. At a node containing the pointer, a later stage hit skips through the end of the node. A current connection hit skips through the end of its child. Otherwise descend into that child if the query time is inside it, or count just the current leaf. Count all leaves advanced by either hit rule as skipped. Use half-open times, extend the last gap of the root to infinity and scan the output last. The pointer is bookkeeping hidden from the observer.

For target leaf $\ell$ take the seed and all primitive draws dated by its start. Each child entrance is dated by its start and each node exit by its end, including a terminal exit even when its gap is extended. Construct one candidate without conditioning on reaching $\ell$.

* Simulate scans at earlier pointers $m<\ell$. Negative time has a fixed answer. In a leaf the draws through its end suffice. At a node on $m$'s path its ancestors and current child's entrance are known. An initial gap or earlier stage uses only draws through the current child's start. Descend if appropriate.
* A later stage or current outgoing test whose end date is already available can be evaluated exactly, including its reply. The curve and its velocity on a gap use the two adjacent endpoints and any platforms use their known entrances. In a child interval all descendants' draws are dated by its end.
* If the test end is later than the start of $\ell$, a true hit would advance at least through $\ell$. Simulate a miss instead. Return the public background less the path platforms and, only on the current connection, the current child's platform. Section 2 proves equality of values **and gradients** on a miss. Use decision maps defined on arbitrary transcripts, even if a simulated history is unrealizable.

Stop before scanning at $\ell$ and take that point as the candidate. A run that never starts this scan can use a fixed negative-time default in the simulation. Every true scan preceding an actual start at $\ell$ left $\ell$ uncounted. By induction the simulated replies and pointers agreed through that prefix. Thus the candidate agrees whenever needed. The current child exit and next entrance, and every later triple, are dated strictly later than this field. The fixed candidate time belongs to at most one later stage. There is no factor $n$ here.

The resulting bound is on the **joint** event of starting there and skipping by the indicated rule. It need not bound a conditional probability given that the pointer arrived. For instance, if a previous scan skips the target on three out of four equiprobable hidden outcomes, a candidate that hits only the fourth has unconditional probability $1/4$ but hits with certainty on arrival. The finite control tests exactly this failure of conditioning.

### Summation and normalization

Fix a leaf that might be skipped. At each ancestor there are at most $X$ possible starting leaves for a later-stage hit and at most $D$ for a connection hit since in the latter case both leaves must occupy the same child. Using $D\le X$ and $\gamma=b(1-h)$, the bound per ancestor is
\[
 \begin{split}
  2^{19}K[(X+D)J+DQ]&\le 2^{46}K X^{-\min(A_s,B_s)},\\
  A_s&=\gamma(1+s)-1,\qquad
  B_s=b-p+s(bh-p)-h .
 \end{split}
\]
The two terms have different clients. Charging $X$ instead of $D$ to $Q$ would spoil the argument.

| Transverse power | $A_s$ | $B_s$ |
|---|---:|---:|
| 3 | $-3147/9604$ | $-5665/38416$ |
| 4.9 | $-3197/384160$ | $4173/54880$ |
| 4.99 | $26143/3841600$ | $332781/3841600$ |
| 5 | $163/19208$ | $3373/38416$ |

The stage and connection thresholds are respectively $31959/6457$ and $19222/4519$. Both supplied arithmetic checks hold. At the first equality the pure power estimate is constant, so the positive-margin proof stops.

For **any** decay power $v>0$ the durations obey $X_{j+1}=X_j^h$, whence $X_j^{-v}/X_{j+1}^{-v}\le S_0^{-v(1-h)}$. Taking $S_0$ large enough makes the ratio at most $1/2$. Therefore $\sum_j X_j^{-v}\le2S_0^{-v}$, independently of the depth. The gap loss per level is at most $16R/D+D/X\le17X^{-\min(h-b,1-h)}$. Apply the same sum at that power. At least half the total duration belongs to leaves, each of length in $[S_0,S_0^{1/h})$. Thus their number $N$ lies between $S/(2 S_0^{1/h})$ and $S/S_0$.

For profitable decay choose $S_0$ to make the probability of skipping any fixed leaf at most $1/4$. The [dyadic lower limits](../artifacts/campaign58/encounters.json) on $\log_2 S_0$ are sufficient choices for the partition and probability sums only, with $K\le256$ and even the mesh inflation below. The uniform derivative and stationarity conditions can require a larger choice.

A successful output must lie in the extended last gap and hit its well, exhausting the pointer under either applicable rule. With at most $q$ calls there are at most $q+1$ unskipped leaves. The success probability is bounded by $(q+1)/N+1/4$, at most $3/8$ for $q\le cS$, $S\ge1/c$, $c=1/(32 S_0^{1/h})$. This is the counting step of [Appendix D.4](https://arxiv.org/pdf/2612.39689v1).

Choose $0<c_0\le\min(1/3,1/C_*)$. Set
\[
     S=(c_0\delta/\varepsilon)^2,\qquad f(x)=c_0\,g_S(\sqrt S x)/S .
\]
Then $f$ has initial gap and gradient Lipschitz constant at most one. A call to either oracle simulates the other under the known scaling, with gradients multiplied by $\varepsilon/\delta$ in passing to $f$. Hence the bound costs $\Omega(\varepsilon^{-2})$ calls. The matching general upper bound follows from unit-step descent, which decreases $f$ by at least $\varepsilon^2/2$ at each unsuccessful call.

## 4. Two different sources of exponent 4.99

For $Z_\perp=T U_5$, with $U_5$ uniform in the unit ball independent of the positive radius $T\le1$, the centered ball is most probable among translates. Condition on $T$ and use the smaller of the two ball volumes as the intersection bound. Writing $F_T$ for the radius distribution, the concentration function is
\[
  \mathbb{E}\min(1,(r/T)^5)=r^5\left(1+5\int_r^1 F_T(t)t^{-6}\,dt\right).
\]
The [original-clock calculation](campaign58_radial.md) uses the Laplace transform $L_u$, $F_T(t)=L_u(t^{-2}-1)$ and the selected transform $(L_u(v)-L_u(v+1))/(1-L_u(1))$. For clarity the needed orders also follow directly. The Thorin measure has mass $1/2$ and finite absolute logarithmic moment, giving $L_u(v)\sim C_u v^{-u/2}$ by factoring out $v$ inside the integral. The logarithmic exponent has derivative $\int(v+\lambda)^{-1}d\rho(\lambda)\sim1/(2v)$ by dominated convergence. Integrate over $[v,v+1]$ to see that selection multiplies the transform asymptotically by $u/(2v(1-L_u(1)))$. Thus at three the original radius has $F_T(t)\asymp t^3$ while the selected one has order $t^5$. The latter gives concentration $O(r^5\log(e/r))=O(r^{4.99})$ with a uniform constant, but no finite constant at power five. The proof uses a fresh exponential for the radius denominator and a separate selection event.

For the singular control take $U_1,\ldots,U_4$ independent uniform on $[-1,1]$ and $Y$ the independent equal-probability Cantor law of the maps $x\mapsto\rho x$ and $x\mapsto1-\rho+\rho x$, $\rho=2^{-100/99}$. Take
\[
 Z_\perp=(U_1,\ldots,U_4,2Y-1)/\sqrt5.
\]
At depth $j$ the intervals have length $\rho^j$, mass $2^{-j}$ and positive sibling gap $(1-2\rho)\rho^{j-1}$. Their total length tends to zero, proving singularity. For an interval of length $\rho^j\le l<\rho^{j-1}$, at most two parent intervals meet it. Its mass is at most $4 l^{99/100}$. A ball of radius $r$ projects to an interval of length $\sqrt5 r$ in $Y$ and has probability at most $(\sqrt5 r)^4$ in the other coordinates. Thus $K=256$ suffices for $s=4.99$. This estimate gives the lower dimension bound by summing masses of any small-ball cover. Covering the four-cube by $O(\rho^{-4j})$ boxes at depth $j$ and using all $2^j$ cylinders gives the matching upper bound. The support dimension is exactly 4.99. The smooth radial mixture instead has five-dimensional support. The [finite check](../artifacts/campaign58/encounters.json) encloses all 128 depth-seven cylinders by rational endpoints and tests interval counts at eight widths. The proof at all depths uses separation.

### A finite alternative

A fixed atomic transverse law cannot satisfy the continuous bound at arbitrarily small radii. For a finite restriction at fixed $S$ instead quantize **physical** draws at each scale, independently snapping the longitudinal coordinate to an interval net and the transverse vector to a net in its support, each within distance one. These finite nets exist by compactness, using the closed support. Every radius tested in the proof is at least one, so inflating the radius by one increases the bounds by at most $2^{1+s}\le64$. The physical signs, norms and independence survive. This accounts for the $2^{52}K$ allowance in the program. The statement concerns an alternative finite hard distribution per duration. It gives no continuous law below its mesh or unchanged sampling frequencies after rounding.

## 5. From a failed estimate to a faster search

The relevant event is **one sufficiently late entrance close to the longitudinal axis**. It need not be the terminal exit. On the fixed tree put
\[
 a=\frac{6\gamma-h}{5}=\frac{534}{12005},\qquad
 r_X=X^{-a},\qquad u_*=\frac{1-h}{a}=\frac{20545}{4272}\simeq4.809223 .
\]
In particular $0<a<\gamma$. The choice of $a$ makes the price of gridding one narrow entrance region comparable to a child duration $D$.

### A uniform guarantee on a geometric promise

Fix $1\le M\le n$ at the root. Promise that at least one of the last $M$ children has transverse entrance of norm at most $Rr_S$ relative to the root. No index or actual entrance is supplied. The following procedure uses $O(MD)$ value-and-gradient queries on **every** such input.

1. For each of these children query at its publicly known start time $t_i$. Grid the signed longitudinal interval of length $R$ and the transverse box $[-Rr_S,Rr_S]^5$ at spacing at most $W/4$, using the unscaled coordinates and then dividing by $\sqrt S$ to query $f$. Endpoints are included. Keep a point with the lowest value among all replies.
2. Run unit-step descent on $f$ from that point, testing the gradient norm. Cap the descent after $\lceil16MD/(c_0\delta^2)\rceil+1$ calls even on an input violating the promise.

The grid for each child costs
\[
 O\left((1+R/W)(1+r_S R/W)^5\right)
      = O(S^{6\gamma-5a})=O(D).
\]
On the promised child a grid point lies within $\sqrt6\,W/4$ of the true entrance. The smoothed distance is at most $W$ since $D\le W^2/400$. Its own platform is at full height **at the left endpoint**. The first cutoff is still one because its outgoing end is $D+G$ later. The second sees zero time penalty. Using the platform height $S+2t_i-D$ and the nonnegative well,
\[
              g_S(t_i,z)\le -S-t_i+D+d_S(z)/512 .
\]
Here $S-t_i\le M(D+G)<3MD$, $\|z\|\le3R+W$ and $w(S)\le D$. Subtracting the global lower bound $-2S-2w(S)$ gives an unscaled residual gap at most $8MD$. Taking the smallest observed value can only improve this guarantee. Its normalized gap is at most $8c_0MD/S$. The decrease of $\varepsilon^2/2$ per unsuccessful step proves the cap. This argument uses no gradient information about how to follow a particular connector.

### Testing before the platform opens

An independent review suggested a stronger implementation. The gradient alone suffices under the same exact arithmetic. Probe the **same grid** one width earlier, at $t=t_i-W$. The center has already reached the entrance and is stationary. The previous sibling's platform vanishes there by the opposite longitudinal sign and separation of the two allowed intervals. No lower-level platform contributes on the gap. Write $d=d_D(z-U_i)$ for the smoothed distance to this root-child entrance. The time cutoff ending at the outgoing gap is one. The argument of the radial cutoff is $1-d/W$, since $P_D(W)=W$ and $P_D'(W)=1$.

If $d<W$, then $d>0$ and the platform time derivative is strictly positive, proportional to the derivative of the quintic cutoff at $1-d/W\in(0,1)$. The well variable has zero time derivative. Consequently
\[
           \partial_t g_S=-1+u(2-\partial_t\Pi)<1
\]
since $0<u\le1$. If $d\ge W$ the platform and its derivatives vanish. The well is inactive since the distance is at least $\sqrt{W^2-D}>4w(S)$. The derivative then equals one. This includes the equality case. Thus a single strict comparison, with the corresponding rescaling for $f$, certifies a point $(t_i,z)$ at full height. Advancing by $W$ and starting descent there gives the same cap. This version depends on exact gradients and does not provide a uniform noise margin near the cutoff.

### Fresh original samples

At the root, the number of children satisfies $n\asymp S^{1-h}$. Suppose radii are fresh and hidden, and write $F_T$ for their distribution. A radius at most $r_S$ suffices for the promise. Whenever $S^{1-h}F_T(r_S)\to\infty$, choose
\[
              M=\left\lceil 2/F_T(r_S)\right\rceil=o(n).
\]
The failure probability of the promise is at most $(1-F_T(r_S))^M\le e^{-2}$. The algorithm need only know the law or a sufficient lower bound on $F_T(r_S)$. It does not learn any individual radius. This proves an $o(S)$ cap with success greater than one half.

In particular, for $F_T(r)\asymp r^u$ with $0<u<u_*$ the cap is $O(S^{h+au})$. The original clock at three gives
\[
 \boxed{\quad h+3a=\frac{88311}{96040},\qquad
        q=O\left(\varepsilon^{-88311/48020}\right).\quad}
\]
The [exact cost control](../artifacts/campaign58/encounters.json) sets $S=2^{192080}$ so the relevant powers of $S$ are integral. With the ordinary control $F_T(r)=r^3$ use $M=4r_S^{-3}=2^{25634}$. The root has $\lfloor\log_2 n\rfloor=41089$. The grid for one child has floor binary logarithm 150,981, below $\log_2 D=150990$. These are symbolic integer counts. The check computes the floor and gap inequalities directly. It does not materialize the tree or query these points. The clock-specific guarantee uses the proved asymptotic and allows its own constant.

### A matched worst-case comparison

Use the same $M$ as in the original-clock strategy. The selected independent law has probability at most $M\,O(r_S^5\log(e/r_S))=o(1)$ of satisfying the geometric promise, by the centered transverse estimate. Its complement therefore carries a hard distribution too. Conditioning the success bound of $3/8$ on that complement raises the bound to at most $(3/8)/(1-o(1))<1/2$. Consequently, among the same normalized channel functions, a late core entrance admits the uniform faster procedure above, and the promise of **no** such entrance has worst-case complexity $\Theta(\varepsilon^{-2})$. These promises refer to the generating channels. Even if two representations produced the same function, the argument would still work on their respective images. The input reveals only which of the two contracts is being used.

For the first two rows of the opening table the radius distributions themselves have the same closed support. Taking a worst case over that common support without a promise would erase their distributional distinction.

## 6. A converse with the same dividing power

For hidden fresh radii the threshold $4.949512\ldots$ in the unmodified encounter calculation is sufficient but can be improved. For the same $a$ as above assume either

* $F_T(r)=O(r^v)$ for some $v>u_*$, or
* $F_T(r)=O(r^{u_*}(\log(e/r))^{-\lambda})$ with $\lambda>0$.

Then the distributional cost is $\Theta(S)$. The proof pays for all exceptional draws at a given ancestor **once before summing over pointer positions**.

Fix one target leaf and just one of its ancestors of duration $X$. Set $\tau=X^{-a}$. There are at most $2n+1=O(X^{1-h})$ draws $u_i,V_i$ used directly by the stage and connection tests of that ancestor, including its terminal exit. An exceptionally small radius among them has probability at most $C X^{1-h}F_T(\tau)$. Do not charge exceptional events in every subtree of the whole partition.

On the complementary event, each of these radii is restricted separately to exceed $\tau$. The conditional joint law remains a product since the list is fixed before the run. All draws outside the list and the seed retain their laws. The same candidate simulation from §3 works under this new product law. **No individual radius is revealed**. The transverse bound now has exponent five and constant
\[
          K_X=\mathbb E[T^{-5}\mid T>\tau] .
\]
This follows by conditioning on the radius for the ball estimate and integrating it back out. It would be invalid after disclosing the individual radius. It suffices to truncate only the draws at this ancestor. No other draws are used in its conditional probability estimate.

In the first case decrease $v$ if necessary to arrange $u_*<v<5$. In the second take $v=u_*$. Write $L(r)=1$ in the first case and $(\log(e/r))^{-\lambda}$ in the second. Integrating the tail,
\[
 K_X\lesssim 1+\int_\tau^1 F_T(r)r^{-6}\,dr
     \lesssim \tau^{v-5}L(\tau).
\]
The denominator is bounded away from zero. For the logarithm split at $\sqrt\tau$. On the lower interval the log factors are comparable to the one at $\tau$, and on the upper interval the smaller power divergence absorbs the missing log.

Since $0<A_5<B_5$ and $A_5=6\gamma-1$, the complete ancestor charge is at most
\[
 C\left(X^{1-h}\tau^v+X^{-A_5}\tau^{v-5}\right)L(\tau)
       =O\left(X^{1-h-av}L(X^{-a})\right).
\]
In particular this proves hardness for fresh hidden radius power $4.9$ **on the original scales** despite the negative stage margin in the table. The calculation uses mixture structure. It gives no such inference from a generic exponent-4.9 ball estimate alone.

For $v>u_*$ use the geometric power sum in §3. At equality with the log gain, $\log X_{j+1}=h\log X_j$, so
\[
             \sum_j(\log X_j)^{-\lambda}
             \le\frac{(\log S_0)^{-\lambda}}{1-h^\lambda}.
\]
It again tends to zero with $S_0$. On the other hand $F_T(r)\asymp r^{u_*}(\log(e/r))^\lambda$ with $\lambda>0$ gives $O(S/(\log S)^\lambda)$ by §5. Thus the strict pure powers and the two directions of logarithmic change at the threshold have different verdicts. For $F_T(r)\asymp r^{u_*}$ itself this argument has a constant charge per level and the late-grid strategy can cost order $S$. The recursive analysis in §8 resolves this failure with a slowly shrinking probe region.

## 7. What changes if the radius is shared or disclosed

Let $T$ be one original radius across the entire tree. Even conditioning publicly on its value leaves fresh signed interval coordinates and independent uniform balls scaled by that value. Choose $\tau_0>0$ so $\Pr(T<\tau_0)<1/5$. For every larger value use $s=5$, $K=\tau_0^{-5}$ and one fixed sufficiently large $S_0$. The conditional success bound for a short run is $3/8$ uniformly in those values. Thus overall success is at most
\[
                  3/8+(5/8)\Pr(T<\tau_0)<1/2 .
\]
Giving the radius for free can only help the algorithm, so this also proves the hidden case. The first and third rows of the opening table use the same normalized one-draw distribution. The difference is real at the level of adaptive search.

The specific failure of the late-grid strategy can be located. Put $M=O(r_S^{-3})$. With one shared radius, splitting at $T=r_S^{1/5}$ bounds the probability of **any** of those $M$ transverse entrances landing in the core by
\[
            F_T(r_S^{1/5})+M(r_S/r_S^{1/5})^5=o(1).
\]
In contrast, with separate radii the probability can be made arbitrarily close to one by increasing the constant in $M$.

### Many restarts can still be hard

More generally use a fixed grouping of primitive draws into radius labels, with each label having the original $u=3$ marginal. Keep every longitudinal and unit-ball draw independent of all labels and of the other local draws. Suppose at each internal node at most $C X^\nu$ distinct radius labels occur among its immediate stage operands, including the child exits. Count any inherited exit. Grouping and all radius values may be public, with the independent local draws still hidden on schedule.

For this ancestor alone the chance that some such label falls below $X^{-\rho}$ is $O(X^{\nu-3\rho})$. On the complement condition on **all** labels, using $K\le X^{5\rho}$, without a truncated moment calculation. Hence the lower bound persists for
\[
             \nu<3\rho,\qquad 5\rho<\min(A_5,B_5).
\]
For $\rho=1/1000,\ \nu=1/500$ the three positive margins are $837/240100,\ 79523/960400,\ 1/1000$. The resulting sufficient growth range is $\nu<489/96040$. This includes a bounded number of new radii per node with many independent restarts throughout the tree. The count is local. One can give each internal node a new radius for all child entrances and child exits, keeping the terminal exit of that node under its parent's label. At most two labels then occur in its tests. A fresh radius for every draw has local growth $X^{1-h}$, beyond the range. This is a uniform sufficient guarantee over groupings. The converse below constructs a particular arrangement beyond this range.

### Sharpness for a guarantee over public groupings

For any $\nu>489/96040$ choose
\[
  489/96040<k<\min(\nu,1-h),\qquad A_5/5<\rho<k/3 .
\]
Assign independent radii to the last $\lfloor S^k\rfloor$ child entrances of the root. Give all remaining vectors one further radius. This meets the local growth constraint even counting inherited exits. With probability tending to one at least one of the late labels is at most $S^{-\rho}$ because $S^k F_T(S^{-\rho})\to\infty$. Use the public labels to choose just one such child. The grid for that child costs $O(S^{6\gamma-5\rho})$ and descent costs $O(S^{h+k})$, both sublinear.

The [recursive comparison for public groups](campaign58_stride.md#public-groups-of-radii) resolves equality and gives optimal uniform bounds above it. At $\nu=489/96040$ every such grouping requires $\Omega(S/(\log\log S)^{5/3})$ calls, attained by one arrangement with independent labels late in each node. For larger $\nu$ the sharp uniform lower power of $S$ is $\max(6\gamma-5\nu/3,58113/78169)$. The second power is attained when every draw has an independent announced radius. A shared radius across the entire tree remains hard even if its label budget allows many more labels.

For the fresh selected law there is a separate comparison at **fixed distribution**. Announce just one qualifying address, or a failure symbol, among the last $\lceil C S^{5a/2}\rceil$ children. A qualifying radius is at most $S^{-a/2}$. With a large enough constant $C$ this succeeds with probability above one half since $F_T(t)\asymp t^5$. Grid just the designated child and use descent. The two bills balance at $O(S^{h+5a/2})=O(S^{17235/19208})$. This removes the linear lower bound by adding at most $(267/2401)\log_2 S+O(1)$ bits **before** the queries. The field in §3 cannot include this hint as independent of future draws. The argument gives a sufficient message size.

## 8. Recovering a suffix recursively

The direct descent in §5 can be improved. Learn the exact entrance that was hit and recover its child's exit by recursion. Knowing the start of a gap then gives a cheap way to find the start of the next child. These operations use the exact oracle and public constants. They require no access to the underlying draws.

First assume $F_T(t)\asymp t^u$ for fresh independent radii, $(1-h)/h<u<u_*$. The lower limit ensures the transverse grid grows in units of its pitch. Set
\[
 r=\frac{6\gamma u}{5(1-h)+hu},\qquad
 a'=\frac{(1-h)r}{u},\qquad k=(1-h)r .
\]
These satisfy $0<r<1$, $k=ua'$, $6\gamma-(5-u)a'=r$, and $6\gamma-5a'=hr$. In particular $0<a'<\gamma$. For three the duration exponent is $58113/65842$.

### Obtaining an exact entrance without inspecting the subtree

At a node of duration $X$ suppose its entrance and the path entrances are known. Work in the original coordinates. At a tested child start, the only possible platforms are on the known path and at that child. No descendant platform is nonzero even at the endpoint. Write $P_i$ for the child height, $U_i$ for its absolute entrance, $d=d_D(z-U_i)$ for the smoothed distance, and $\chi$ for the quintic cutoff.

Subtract $g_S$ from the background less the known path platforms. The residual is strictly between zero and $P_i$ **exactly** when $W<d<2W$. Indeed inside the plateau the platform contributes $P_i$ and the residual also includes a nonnegative well. When $d>W$ the well and its derivatives vanish. Outside the platform the residual is then zero. On the open shell it equals $P_i\chi(2-d/W)$ and its spatial gradient is a strictly negative multiple of $z-U_i$. Invert the strictly increasing cutoff on $(0,1)$ for $d$ and take the gradient direction towards $U_i$ with length $\sqrt{d^2-D}$. This recovers the actual entrance, even if the query was designed for a different possible location.

At each candidate child take the box grid of §5 in the current node's coordinates, with transverse radius $L X^{-a'}$ in normalized units for a fixed large $L$. Shift every probe by $3W/2$ in one transverse direction. Before the shift the nearest grid point for an entrance in the box was within $\sqrt6\,W/8$ using both endpoints and mesh at most $W/4$. Thus after the shift the smoothed distance is strictly between $W$ and $2W$ since $\sqrt D\le W/20$. Every qualifying entrance is identified. Testing one child costs $O_L(X^{6\gamma-5a'})=O_L(X^{hr})$. Crucially even the replies to unsuccessful tests at these start times are functions only of the path and child entrances. The terminal displacement of the child and all internal draws remain independent of the test.

### Reading across a gap in logarithmically many calls

Suppose the absolute position $z_0$ at the start of a gap is known. For an outgoing gap this is the exit just recovered and we know the preceding child's entrance too. For an initial gap it is the node entrance. Work at the single spatial position $z_0$ on $[T_e-G,T_e-2W]$. Path platforms are known. The outgoing child, when present, stays at full height there because its exit is within $3D^b$ of its entrance. Any next child's platform is absent throughout this closed interval. Hence $A$ and the background minus platforms, including spatial derivatives, are known. These facts cover an initial gap, a leaf and the final exit.

At each time compare the exact value with the predicted value for a center still at $z_0$. Equality holds exactly while $\theta=0$. Indeed $Z=1$ there and $A>1$. The function $U(A,Z)$ strictly increases from $Z=1$ until it reaches its plateau $Z=A$, and all later values of $Z$ give that strictly larger value. The predicate therefore detects departure permanently. The left endpoint tests as waiting and the right as departed.

Bisect to width $1/100$ and take the departed endpoint. It takes $O(1+\log X)$ calls. Since the speed is at most 63, the center has moved a distance in $(0,63/100]$. This lies inside the well by the lower bound on $A$. Invert the cubic using the value to recover $Z$. The spatial derivative, after removing the known terms including $u\nabla_z A$, equals $2v(z_0-C(t))$ with $v>0$. Thus the entire position $C(t)$ is known. The absolute longitudinal displacement is $\theta>0$. Recover the entire segment by
\[
 L_e=P_X^{-1}(\theta)+P_X(T_e-t-2W),\qquad
 z_{\rm end}=z_0+\frac{L_e}{\theta}(C(t)-z_0).
\]
Here the inverse uses the strictly increasing positive branch of $P_X$. This recovers the unknown endpoint exactly without any lower bound on how far past departure the probe landed. That feature depends on exact operations, including inversion of known scalar functions.

### Paying for the calls

For a leaf read its only gap. Otherwise test children **from last to first**, stopping at the first successful entrance. If none succeeds, read the initial gap to find the first entrance. Starting at the recovered child, recursively read each remaining child exit and its following gap. The last gap gives the node exit. The algorithm is correct for every realization if allowed to finish.

For all sufficiently large $X$ an individual trial succeeds with probability at least $c_1 L^u X^{-k}$ for a fixed $c_1>0$. Choose $L$ so $c_1 L^u\ge4$ and then a fixed lower duration beyond which this estimate applies. The expected number of tests is bounded by the truncated geometric mean, at most $X^k/4$. The number of children that must be processed equals the number tested, also in the all-miss case. Conditional on the test result and all those entrances, their internal draws have the original law. The decision to process each child is already fixed. Recovering earlier exits and following gaps does not inspect any later child's interior.

Let $B(X)$ bound the expected number of calls needed for a node exit, uniformly in the known path. The path supplies only known offsets, so the two operations above give
\[
           B(X)\le C X^r+\tfrac14 X^k B(X^h).
\]
The cost of gap bisections fits the first term since $k<r$. Below the fixed lower duration one can recover every gap in order for a uniformly bounded price. Induction gives $B(X)\le C'X^r$ since $k+hr=r$. For example take $C'\ge4C/3$ covering the bounded cases. This use of a large **fixed** radius multiplier avoids a growing constant per level.

After learning the root exit the complete formula beyond time $S$ is public. The function is coercive by its displayed expression and the smoothed norm. Its global minimum is stationary and must occur beyond $S$ by §2. By continuity a rational point with gradient norm strictly below $\delta$ exists there. One can enumerate a fixed dense rational list and use the known formula until the inequality holds, with no further oracle calls. In this oracle model decision maps may be arbitrary measurable functions. No bit complexity or stable numerical implementation is asserted.

Cap the run at $\lceil4C'S^r\rceil$ calls and return an arbitrary point on exhaustion. Markov's inequality gives success probability at least $3/4$. Thus the fresh original law at three has complexity at most $O(S^{58113/65842})=O(\varepsilon^{-58113/32921})$. The [sparse-leaf analysis](campaign58_stride.md#a-constant-factor-lower-bound-below-the-threshold) supplies a matching lower bound. Two [gradient-only procedures](campaign58_stride.md#gradients-alone-suffice) replace the value-dependent entrance and gap tests with the same asymptotic cost.

### When the transverse grid becomes a bounded list

For $0<u\le u_c=(1-h)/h=587/2157$ put $r=\gamma(1+u)$ and use normalized transverse radius $L X^{-\gamma}$. In each transverse coordinate this is only a constant multiple of a grid step. The longitudinal interval still costs order $X^\gamma$. With $L$ large as before the mean number tested is at most $X^{\gamma u}/4$. The price bound becomes
\[
           B(X)\le C X^r+\tfrac14 X^{\gamma u} B(X^h).
\]
Since $hr\le\gamma$, we get $B(X)=O(X^r)$, including equality at $u_c$ where the two formulas for $r$ agree. This restriction on the earlier calculation is necessary. Past this change, counting a fractional transverse grid size would underestimate the price.

One separate control permits an atom of fixed positive mass at $T=0$, keeping the independent interval draw. The same test now has a uniformly bounded mean number of trials, say $C_1$. With $r=\gamma$ the recursion has a term $C_1 B(X^h)$. As $X^{h\gamma}=o(X^\gamma)$ it is still absorbed for sufficiently large $X$. The [matching lower bound](campaign58_stride.md#stage-hits) includes all $0\le u\le u_c$. At zero the axial interval alone forces $\Omega(S^\gamma)$ calls and the actual atom permits the corresponding upper bound.

### Pure power at the threshold

At $F_T(t)\asymp t^{u_*}$ take $r=1$, $k=1-h$, $a'=a$. A fixed grid multiplier in §8 would have cost a constant fraction of $X$ at each node, since $6\gamma-5a=h$. Instead let $j$ be the number of internal levels remaining at this node, with $j=1$ for a parent of leaves. Set
\[
             L_j=C j^{-1/u_*},\qquad \lambda=5/u_*-1>0 .
\]
Use the same grid at radius $L_j X^{-a}$. The normalized radius shrinks but $L_j X^{\gamma-a}\to\infty$ because $\log X\ge h^{-j}\log S_0$. Thus the bound on the grid, including its rounding, is still $O(L_j^5 X^h)$ per child. Test only the last $\lfloor n/2\rfloor$ children. With no success, read the initial gap and process all children. With a success process at most half.

As $j$ grows, $n\asymp X^{1-h}$ and each tested child succeeds independently with probability at least $c_1 C^{u_*} X^{-(1-h)}/j$. Hence the chance of any success is at least $1-\exp(-c_2 C^{u_*}/j)$. For any fixed $K>\lambda$ choose $C$ large and then $j$ sufficiently large to make this at least $2K/j$. Success saves at least half the child calls. The expected fraction processed is at most $1-K/j$. The extra $O(n(1+\log X))$ calls for gaps are negligible relative to $X j^{-5/u_*}$, uniformly at that depth.

Let $B_j$ now be the supremum of expected calls divided by $X$ at depth remaining $j$, still uniformly in the incoming path. The identity $nD\le X$ and independence of internal draws give
\[
                 B_j\le (1-K/j)B_{j-1}+C'j^{-1-\lambda}.
\]
The bounded initial levels can use the full traversal. Iterating and bounding the product from $i+1$ to $j$ by $((i+1)/(j+1))^K$ gives $B_j=O(j^{-\lambda})$. At the root $j=\Theta(\log\log S)$, and the same cap by Markov's inequality proves
\[
            q=O\left(\frac{S}{(\log\log S)^{5/u_*-1}}\right).
\]
Thus equality already permits a strictly sublinear strategy. The gain is only a power of a double logarithm. Finite slopes would be a poor way to identify it.

### Matching the critical comparison and adding a logarithmic tail

At pure equality the [critical comparison](campaign58_stride.md#the-exact-loss-at-the-critical-radius-power) sums the good skip charges by candidate. At most one ancestor on the candidate's chain has an eligible time. This saves an entire factor of the number of levels and matches the upper bound above. The exact power of the double logarithm is $163/4109$.

One can also sharpen the logarithmically heavier case of §6. Suppose
\[
           F_T(t)\asymp t^{u_*}(\log(e/t))^\lambda,\qquad \lambda>0.
\]
Write $u=u_*$ and $z=5\lambda/u$. The cost is $\Theta(S/(\log S)^z)$.

For the upper bound use the last-to-first recursion on all children with normalized radius $C X^{-a}(\log X)^{-\lambda/u}$. The hit probability per child is at least $c_1 C^u X^{-(1-h)}$ for sufficiently large $X$ since $\log(1/\text{radius})\sim a\log X$. Choose $C$ large so the mean number processed is at most $h^z X^{1-h}/4$. The grid price per trial is $O(X^h/(\log X)^z)$. The induction now uses $\log(X^h)=h\log X$ and again contracts by a factor at most $1/4$. It gives the upper bound after capping.

For necessity, use all leaves in the [spaced scan](campaign58_stride.md#what-one-ancestor-costs) with spacing $d_0=\lceil K(\log S)^z\rceil$. For a fixed target leaf and its ancestor at depth $j$ **from the root**, let $X=S^{h^j}$ be that ancestor’s duration. Use the local radius cutoff
\[
            \tau=c(j+1)^{-2/u}X^{-a}(\log X)^{-\lambda/u}.
\]
The two terms of that scan's estimate (1) acquire the factor $(\log(e/\tau))^\lambda$ from the exceptional probability and the truncated negative moment respectively. The latter follows by integrating $t^{u-6}(\log(e/t))^\lambda$ from $\tau$ to one as in §6. With $S_0\ge e$,
\[
 \log(e/\tau)\lesssim (1+|\log c|)(1+\log(j+1))\log X .
\]
There are at most $X^{1-h}$ children, and the good charge uses at most $X$ leaves for the later-stage term and $X^h$ for the connection term before stride division. Using $au=1-h$, $a(5-u)=A_5<B_5$ and $\log X=h^j\log S$, the sum of the two charges is at most
\[
 C(1+|\log c|)^\lambda(1+\log(j+1))^\lambda
 \left(\frac{c^u}{(j+1)^2}
       +\frac{c^{u-5}}{K}(j+1)^{2(5-u)/u}h^{jz}\right).
\]
Both series converge. First choose $c$ small and then $K$ large to bound the probability of skipping any fixed leaf by $1/4$. The ordinary progress allowance is at most $2d_0$ leaves per scan, yielding the desired lower bound. If the exponent of the logarithm in the radius law is **negative**, §6 already gives linear cost. The proof here uses $z>0$ essentially. Simply substituting $z=0$ would lose convergence.

## 9. Two checks on the scope of the threshold

### The logarithmic endpoint for a general transverse measure

For the uniform small-ball test alone, the pure-power margin $A_s$ vanishes at $s=s_0=31959/6457$, with $B_{s_0}>0$. If instead the transverse concentration is bounded by $K r^{s_0}(\log(e/r))^{-\lambda}$ for some $\lambda>0$, all stage terms retain this inverse log. The tested normalized radii are at most a constant times $X^{-\gamma}$ for entrance and wait, and at most a constant times $X^{p-b}$ for travel on a later stage. Both powers are negative. The connection term involving $Q$ already has positive polynomial margin. The inverse-log ancestor sum in §6 proves a linear lower bound. Unlike §6, this argument requires no representation as a mixture of balls. The two thresholds answer different questions.

### Changing the partition after the fixed-law comparison

The audit in §2 allows other fixed $b,h$ at $p=1/2$ whenever the six displayed powers are positive and $0<b<h<1$. At $b=781/1000$, $h=7811/10000$, the test at 4.9 has positive margins $866931/10^8$ and $3909159/10^8$. In particular the derivative margin $h(b+1/2)-1=5891/10^7$ remains strictly positive. This changes the partition, unlike the conditional argument at 4.9 on the original tree.

One can locate the limit of retuning for this particular list of sufficient inequalities. Let $b_0=(\sqrt{17}-1)/4$. Since $h>\max(b,1/(b+1/2))$,
\[
 b(1-h)<\min\left(b(1-b),\,b(1-1/(b+1/2))\right)\le b_0(1-b_0).
\]
Indeed $b>1/2$, the two bounds coincide at $b_0$, the first decreases and the second increases. At the limiting pair $h=b=b_0$, the waiting margin is positive and the connection test requires only $s>1/(1-b_0)$. This is weaker than $s>1/(b_0(1-b_0))-1$ from the stage test. Hence the latter threshold is the strict infimum for **positive margins by these checks**, approached by $b=b_0$ and $h$ just above it. This is neither a dimension threshold for gradient descent nor a necessity result about the measures.

## What are the new deep connections between the recurring lines that the past campaigns revealed?

1. **A one-time observation can recover a whole law and still fail to price a search.** The [radial inverse](campaign58_radial.md) recovers the distribution of a radius. The first and third rows of this chapter have exactly that same curve at every position, but different powers of query complexity. A two-trial overlap reads the variance of the conditional hit probability. In the [finite RDIC experiment](campaign58_acquisition.md) try using the actual first two overlap moments to predict prices after three restarts. In reverse construct two reuse schedules with matching pairwise overlap probabilities and compare their late entrance costs. The number of independent opportunities in a **particular suffix** must be retained for that test.
2. **A marked address can substitute for many prospective queries.** The selected law can be hard with hidden scales yet easy with a single announced address. This is a return to the [integral acquisition menus](campaign58_geometry.md). Fix one unavailable address and compare paying for two marked qualifying children with scanning for a backup. Conversely give an integral menu sensor only one predicate on a group of places, and test whether a candidate continuation can still be defined after an unavailable test. The operation must produce a legal choice in the actual order.
3. **A common continuation has to be dated.** A candidate works because unrevealed successes would already have crossed the proposed pointer. The [sparse scan](campaign58_stride.md) uses the date of the last required draw to shorten the advance. In reverse test the [proof client substitutions](campaign58_geometry.md#6-continuing-the-proof-audit-without-crossing-the-verification-boundary) by exposing a declaration exactly when it becomes needed for a shared client. The diagnosis fails if its value or its type can affect an earlier answer. Feed such a failure back by revealing a future radius statistic before the current gap. Determine which conditional concentration bound still holds with that extra datum.
4. **Exact local recovery and cheap enough recovery have different regularity requirements.** Recursion recovers a displacement by dividing by a possibly very small travelled fraction. A finite-resolution radial observation has a related denominator in its difference quotient. Test $B$ bits of absolute precision at both steps, propagate recovered intervals through the next two gaps, and compare the required precision with a strategy using only the initial platform value and descent. Transfer the resulting precision budget to interval calibration in the [radial experiment](campaign58_radial.md) while retaining the cost of the Bernoulli observations. Losing a gap endpoint in this test would have no bearing on the exact-real proof.

## Research omissions and constraints

### Policy restrictions

None arose in the encounter study.

### Interrupted investigations

No numerical or proof calculation in this chapter remains interrupted. The original concentration test at three completed and failed both inequalities. The cheaper strategy was proved separately.

### Mathematical obstacles

* The sharp powers in the opening table concern specified random channels under distributional success. The properties of the full class, and success conditioned on a promised late entrance, have distinct quantifiers. No new threshold in ambient dimension or rate improvement on the full class is claimed.
* The public-group bound is sharp across the permitted groupings. Characterize individual arrangements and partial disclosures. Determine whether fewer timely bits than the selected-law address suffice. Nonradial singular inputs with the same concentration exponent need not give the same grid opportunities.
* Exact inverse operations and the public terminal formula remove the cost of arithmetic and computation between oracle calls. A noise or bit-cost analogue and a lower bound for such a modified oracle remain to be established. The objective here was transfer to the stated oracle.

### Technical limitations

The [small panel](fiftyeight/encounters.py) and [12 checks](../test_composition58_encounters.py) each ran twice under the shared one-core pacing, and the two panel outputs agreed byte for byte with [the archive](../artifacts/campaign58/encounters.json). They test rational exponents, rounding, singular cylinders, cutoffs, inverse identities, oracle timing and geometric costs. The very large scales were handled symbolically. These tests are separate from mathematical proofs, full-channel simulation and formal verification. The page and source references are to v1 only.

### Scope deviations

The forecast concerned the fixed-scale transfer at 4.99. The search in §5 was motivated by the negative margins at three. Conditional truncation, shared-radius tests, the recursive improvement with its critical controls, matching comparisons with [the stride study](campaign58_stride.md) and the separate alternative partition extend the original assignment. Keep the distinction between the pure ball exponent test, radial tail threshold and availability of future information in the next scope. The other parts of the handoff have their own [radial](campaign58_radial.md) and [RDIC](campaign58_acquisition.md) evidence.
