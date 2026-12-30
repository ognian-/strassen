# LIX · Reacquiring a moving centre under errors

[Forecast](fiftynine/clock.md) · [Local checks](../test_composition59_clock.py) · [Exponent margins](../artifacts/campaign59/clock.json) · [Query orders](campaign59_clock.md) · [Deterministic geometry](campaign58_encounters.md#2-deterministic-audit)

The last step of the old inverse divided by a displacement that could be arbitrarily close to zero. A problem remains even after one moves the sample. Error in an estimated direction grows with travel distance. The way around it is to **measure the centre again at the actual next date**. It need only be found to within a fraction of the width of the well before taking that reading.

## Claim and units

Use the [same public family, v1, §4](https://arxiv.org/pdf/2612.39689v1#page=5), normalization, independent seed and one-half distributional success convention as [the message experiment](campaign59_clock.md). An oracle returns the gradient of $f=c_0g_S(\sqrt S\,\cdot)/S$ with Euclidean error at most $e$. It may return the value too, with absolute error at most $e$. The output is judged on the true gradient. Initially one may think of independent rounding to a grid of mesh $e/4$ per entry with either neighboring choice. All upper bounds below actually allow arbitrary errors within the bounds on **every transcript**, even choices informed by the full tree. An exact oracle is admissible for necessity.

* There is a fixed $c>0$ such that at $e\le c\varepsilon$ the [message results](campaign59_clock.md) and the original hidden, announced and shared query orders survive. No value readings are needed.
* For $e\ge C\varepsilon$ with a sufficiently large absolute constant, even the combined oracle need not permit half-success at **any** cap, with all radii announced. This holds under the original random input law. The lower bound needs no independent random perturbations.

In unscaled coordinates keep the gradient error below a small constant $\eta$, since $\sqrt S=c_0\delta/\varepsilon$. Subtract the known spatial norm term from all spatial readings. As in [the deterministic audit](campaign58_encounters.md#scales-endpoints-and-locality), $A$ is depth, $Z=1+\|z-C(t)\|^2$, $r=\min(1,Z/A)$, $\lambda=r^2(3-2r)$. The five exponents checked [here](fiftynine/clock.py) are positive. Choose the fixed stopping threshold large enough for the constant separations below. This is an asymptotic statement. The very slow gain $D/R=X^{1/2744}$ matters.

## A fresh reading independent of old errors

On a known flat platform with known depth $A$, for $v=z-C(t)$ the corrected spatial gradient is
\[
        F_A(v)=6(1-(1+\|v\|^2)/A)^2v
\]
inside the well. On $\|v\|\le\sqrt A/8$ its tangential derivative is $6(1-r)^2$ and the radial derivative is $6(1-r)(1-(1+5\|v\|^2)/A)$. Both exceed four for large $A$. Project the noisy vector onto the radial image ball and invert on this branch. Subtract the result from the **queried point**. The centre error is at most $\eta/4$ by strong monotonicity and nonexpansion of projection. We allow $\eta$ for a stored location after rounding. There is no sum of errors over prior dates.

At an actual child start the depth near the entrance is exactly $D$. At a node's terminal date it is $3X$. There is no sibling contribution at the new centre. At the end of a last gap the old child cutoff has vanished. Ancestor platforms are full. All assertions persist on the quoted inversion balls by the platform widths and scale separation. These facts cover a leaf and both ends of a recursive suffix.

## A grid with a reliable angular measurement

Let $a_i,P_i,U_i$ be a tested child's start, height and unknown absolute position. Keep the [signed mesh](campaign58_stride.md#a-clock-reading-and-two-radial-directions), of spacing at most $W/4$ and translated by the stored parent position. At $t=a_i-5W/4$ accept a point $z$ if the measured time derivative is below zero. Here $d=\sqrt{D+\|z-U_i\|^2}$ and
\[
      \partial_t g_S=-1+\lambda(2-(P_i/W)s'(3/4-d/W)).
\]
The centre is already still, and the previous sibling is on the other side. With $d\le 0.4W$ the cutoff derivative has a fixed positive lower bound and $P_i/W\to\infty$, so every such point passes. A qualifying entrance has one such mesh point since $\sqrt6/8+1/20<0.4$. For $d\ge 3W/4$ the derivative is one. Every accepted point consequently has $d<3W/4$. The ambiguity between these thresholds is harmless.

Take the twelve points $z\pm (W/12)e_l$ at $t=a_i-W$. At each point $y$ the true corrected spatial gradient is radial about $U_i$, with nonnegative scalar. Two of these rays have lengths of the gradient at least $c_1 X/W$ and make an angle whose sine is at least $c_1$ for an absolute $c_1>0$. To see this, scale by $W$. As the centre ranges over the compact closed ball of radius $3/4$, the maximum wedge area of two displacement vectors has a positive minimum. If zero, all twelve sites lie on one line. Each length is at most $5/6$, so the selected pair has both lengths and sine bounded below. For those points $d_y/W$ is bounded inside $(0,1)$, $Z>A$, and the derivative is $(P_i/W)s'(1-d_y/W)$ times a unit radial vector times $\|y-U_i\|/d_y$.

Use any measured pair passing half the guaranteed thresholds. Both normalized direction errors are $O(\eta W/X)$ and the angle stays separated. Least squares on the two lines returns a position within $O(\eta W^2/X)$. Indeed the sum of their two normal projections has smallest eigenvalue $1-|\cos\theta|$, and each projected error at the true centre is $O(\eta W^2/X)$. This avoids certifying the direction of a near-zero reading.
Since $2bh-1<h/2$, the positional error is $o(\sqrt D)$. Take the fresh reading at $a_i$. A trial used only fixed many extra calls, independent of the subtree.

## A gap without a small denominator

Suppose the gap starts at $z_0$ with estimate $\hat z_0$ within $\eta$. At this fixed point during $[T_e-G,T_e-2W]$ the incoming platform is absent and any old platform stays flat. The known depth satisfies $A\ge D/2$ and $\partial_t A=2$. Write $q=\|C(t)-z_0\|$. The speed is at most 63. While $q=0$, corrected spatial norm is small and the time derivative is near $-1$. Use as a waiting test that the observed corrected norm is below $1/100$ and time derivative below $-1/2$. For $q\ge1$ it fails. Indeed if $r\le0.9$ the spatial norm is at least $0.06(1-\eta)$, and for $r>0.9$ the derivative $-1+2\lambda+3(1-r)^2\partial_t Z$ is positive, since motion is straight away from $z_0$ and $q>\eta$.

Bisect preserving one pass to the left and one failure to the right, with no monotonicity needed in the uncertain zone. At width $1/100$ the right point has $0<q<2$. Do **not** invert that displacement. Around departure the inner positive part is linear. The true departure time is $t_0=T_e-2W-L_e$ with $R\le L_e\le5R$. The right point lies between $t_0$ and $t_0+O(X^{3/8})$, since
\[
 P_X(s)=s\,s_0(s/\sqrt X),\qquad s_0(v)=10v^3-15v^4+6v^5\quad(0\le v\le1)
\]
with constant extensions, and $P_X(s)\ge s^4/X^{3/2}$ in that interval.

Advance the right point by $P_X^{-1}(\sqrt D/200)$. The new longitudinal displacement is between $\sqrt D/200$ and $\sqrt D/100$ for large scales. This uses $P'_X\le3$, $3/8<h/2$ and $L_e\gg\sqrt X$, so the inner positive part remains linear. The full displacement is at most seven times its longitudinal length. Hence $\hat z_0$ is in the inversion ball since $7/100<1/(8\sqrt2)$. Invert there to obtain the travelled vector $v=C(t)-z_0$ within $O(\eta)$. Put $\theta=|v_1|$. Use
\[
 L_e=P_X^{-1}(\theta)+T_e-t-2W,\qquad
 z_{\rm end}=z_0+L_e v/\theta .
\]
On that branch $P'_X(s)\ge P_X(s)/s$, hence the first error is $O(\eta\sqrt{X/D})$. The second is $O(\eta R/\sqrt D)$, using $R\gg\sqrt X$. This is $o(\sqrt D)$ precisely because $R=o(D)$. At $T_e$ reacquire the centre from the new platform. The uniform stored error bound is restored before the next gate, regardless of how many such gates the controller crosses. The bisection costs $O(\log X)$ calls per gap.

At the root end take $t>S$ with $P'_S(t-S)=1/2$, which exists by continuity. The time derivative is now $\lambda=O(S^{-2})$ near the exit. For the estimated exit $z_*$ take $z=z_*-\nabla d_S(z_*)/3072$. The leading spatial term $6(z-z_*)$ cancels the public norm contribution there. The residual is $O(\eta+S^{-1/2})$, by the Hessian bound of $d_S$ and $A\ge3S$. Choose $\eta$ small enough to put the norm strictly below $\delta$. Ordinary descent, when used, also tolerates fixed small relative error. A step by the negative reported gradient of a unit-smooth function gains at least half the difference of squared true norm and squared error. Stop at reported norm below $3\varepsilon/4$ with $e<\varepsilon/8$.

## A matching obstruction on the random family

Vary only the last axial draw of the root by $\Delta$ in raw units, $|\Delta|\le1$. This changes no platform or previous gap. In the last gap $\|C-\widetilde C\|=O(|\Delta|)$ and $\|C'-\widetilde C'\|=O(|\Delta|/\sqrt S)$. Differentiate the displayed gap formula in $L_e$ and the endpoint, using $P'_S=O(1)$, $P''_S=O(1/\sqrt S)$ and $L_e\ge R$. The estimates hold through both joins, then beyond the end with zero velocity. Along this interpolation the objective changes by $O(\sqrt S|\Delta|)$ and its gradient by $O(|\Delta|)$ **at every query**. Inside the well use $\|z-C\|\le\sqrt A$, $\nabla A=O(\sqrt A)$, $\nabla Z=O(\sqrt A)$ and the bounded partial derivatives and $O(1/A)$ second derivatives of $U(A,Z)$ from [the audit](campaign58_encounters.md#derivatives-gap-and-the-last-exit). The $\sqrt A$ from distance cancels $1/\sqrt S$ in the velocity change. Outside the well there is no dependence, with matching derivatives on the boundary. Scaling gives $O(\varepsilon|\Delta|)$ in **both** normalized replies.

A successful point has $t>S$ by the same audit. There $\partial_t g_S=-1+2\lambda+2P'_S(t-S)(1-\lambda)$, so $\lambda\le(1+\delta)/2$, implying $r<3/4$. The corrected spatial norm is at least $(6/16)\|z-C(S)\|$. Consequently success forces distance less than $(16/6)(\delta+1/512)<1/100$ from the true exit. Two legal exits half a unit apart have disjoint success sets.

Partition $[R,2R]$ into unit intervals and a remainder. Always return the exact transcript for the midpoint in the same interval. This is a legitimate adversary at $e\ge C\varepsilon$ by the uniform bounds, even for arbitrarily adaptive queries. Conditional on the bin, all other draws and the seed, every output is now fixed and succeeds on at most $1/50$ of a full bin. The remainder costs at most $1/R$. This yields the distributional obstruction even when both replies are available. It gives no such impossibility for independent mean-zero noise that can be averaged away.

## Precision accounting

With the time partition and scale data supplied as in the original oracle, gradient replies in these trials are bounded in normalized units. A fixed grid with $O(\log(1/\varepsilon))$ fractional bits per coordinate meets the sufficient absolute error. The same order of fractional bits in query positions suffices by the public Lipschitz bound, treating rounding as added gradient error. All trial coordinates have polynomial magnitude. Internal choices can preserve strict margins by projecting and refining local inverses on the indicated branches. The known integer partition and its floor decisions remain public. We do not infer a Turing running time, an optimal code for compressed replies or the best leading constant in the error. The proof applies to the actual gradient and joint query orders. The small arithmetic checks are independent of this all-scale argument.
