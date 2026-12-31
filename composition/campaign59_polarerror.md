# LIX · The noise cost of resolving a frame on a sphere

[Prediction](fiftynine/triality.md#beyond-the-order-of-the-loss) · [Observation formula](campaign59_frameangle.md#all-second-planes) · [Signed control](campaign59_frameangle.md#the-signed-population-selects-two-different-angles) · [Gamma clock](campaign59_precision.md) · [Calibration](campaign59_calibration.md)

**A paid orientation permits almost-sure completion. The price of precision still depends on where the second plane sits.** After one exact product the optimal worst-law mean square under bounded error $\varepsilon$ on one more normalized product is
\[
                        (8+o(1))\varepsilon^2\log(1/\varepsilon).
\]
Here and throughout the logarithm is natural. The minimizing angular placement is already present in the two-question integer solution. This is a deduction from the geometry of the measurement. The numerical substitutions in the [companion](../artifacts/campaign59/angularlaw.json) only check its formulas.

## Rules and result

Use the [quaternion chart](campaign59_frameangle.md#the-remaining-frame) after one exact orthonormal pair with an arbitrary hidden transported multiplication. Fix an orientation class by disclosing the bit. The statistician selects a possibly randomized second input plane. The law is fixed before the choice. The error may depend on the law and the realized question and is a vector of norm at most $\varepsilon$. The error is measured after returning to a normalized product. At a fixed known finite height $H\ge1$ a raw meter error $\eta$ means $\varepsilon=\eta/b_H$. The estimator must return a frame of the disclosed handedness. Charge its squared Frobenius distance from the true frame, averaging over any random choices and taking the worst law and error rule. Thus the loss is the sum of squared errors on three future unit products. This experiment supplies one exact product and one noisy product. It assigns no distribution to physical noise.

For fixed principal-angle sines $0<c<d\le1$ the infimum under these restrictions is
\[
  \left(2K^2+o(1)\right)\varepsilon^2\log(1/\varepsilon),
                   \qquad K^2={1\over c^2}+{1\over d^2-c^2}.              \tag{1}
\]
Uniformly rotating the free final direction $y$ in the three-space $U$ suffices for the upper bound. When $0<c=d<1$, the sharp **order** becomes $\Theta(\varepsilon)$. At $c=0$ or $c=d=1$ the risk stays bounded below by a positive constant.

### The measured loss is intrinsic to the fixed first answer

Fix a reference perpendicular unit $\ell$ and compare two maps $F_i:H\to C$ as in the companion. Since both agree at $1$, their squared Frobenius difference is the squared difference of the corresponding $R$ matrices. In the same orientation class, $F_1^{-1}F_2=T$ is a rotation fixing $1$, hence a quaternion automorphism by the dot and cross product formula. Changing the reference unit to $F_i(p_i)$ with $p_1=T p_2$ replaces $F_i$ by $F_i L_{p_i}$, where $L$ is left quaternion multiplication. The new relative map is $L_{p_1}^{-1} T L_{p_2}=T$. Changing a reference therefore preserves both the loss and the uniform rotation law. The lower bound can take the unknown frame uniform within one class, then condition on any second plane, including a plane chosen by a randomized algorithm. The worst fixed law costs at least this average.

## The two signals that become weak together

In the orthogonal coordinates of the [second observation](campaign59_frameangle.md#all-second-planes), write
\[
    Y=(L(h),\rho(h)e^{i\theta}),\quad
    L(h)=(d h_1,c h_2,ab+cd h_3),\quad
    \rho^2=(A h_3-B)^2+S^2h_2^2,\quad S=\sqrt{d^2-c^2}.
\]
The complex coordinate denotes an ordinary vector in the oriented plane perpendicular to $y$ inside $U$. Set $h=Ry$. Under the uniform law $h$ is uniform on the sphere and the remaining phase on each fibre is uniform. Around either zero of $\rho$, choose a smooth reference $R_0(h)$ taking $y$ to $h$, for example by rotating the centre to $h$ along a short great circle. All frames in the given class are $R_0(h)Q_\phi$ for rotations through $\phi$ about $y$. Let $\gamma(h)$ denote the angle of $R_0(h)^{-1}t$. Then $\theta=\gamma(h)-\phi$ mod $2\pi$. Conditional on $h$ this angle is uniform and independent of $h$. This change of coordinates is used only away from the zero itself.

Take geodesic polar coordinates $(\tau,\psi)$ about a zero $h_0=(\pm S/A,0,B/A)$. On the tangent plane at $h_0$, the differential of $L$ is $c$ times an isometry. Check the orthonormal directions $v$ and $(h_{03},0,-h_{01})$. The second has squared image length $d^2(h_{03}^2+c^2h_{01}^2)=c^2$. Likewise the differential of $R_0(h)^{-1}t$ is $S$ times an isometry, by squaring and using the displayed formula for $\rho$. In particular
\[
 \rho=S\tau+O(\tau^2),\quad
 \partial_\psi\rho=O(\tau^2),\quad
 \partial_\psi\gamma=\sigma+O(\tau),\quad
 \partial_\tau\gamma=O(1)
\]
for a fixed local sign $\sigma$. Indeed divide the smooth two-vector by $\tau$ and use Taylor expansion. The leading term is a circle of radius $S$ parametrized once. All estimates are uniform for angles in any compact region with $c,S$ bounded below.

## Matching upper and lower constants

For the upper bound take $y$ uniform, so $h$ is uniform for each fixed law. Fit $L(h)$ by nearest point on its ellipsoid using the first three coordinates, and read $\theta$ from the direction of the last two. Use $\gamma-\theta$ for the remaining frame angle. On singular inputs or ties use any permitted completion. Away from the zeros this procedure has uniformly bounded local inverse derivative for each fixed $c,S>0$.

In the annulus $D\varepsilon<\tau<\delta$ with $D$ large and $\delta$ small, split the error into lengths $e_1,e_2$ in the two measured summands. Nearest projection to the ellipsoid has differential the tangent projection at a point of the ellipsoid. This follows by differentiating the orthogonality condition for the shortest displacement in a smooth local graph. The invertible linear part of $L$ and compactness keep the nearby branch unique for sufficiently small error. Thus the displacement of $h$ is at most $(1+o_*)e_1/c$ and the angle error of the last vector is at most $(1+o_*)e_2/(S\tau)$. Here $o_*$ can be made arbitrarily small by making $\delta$ small and $D$ large, then $\varepsilon$ small. The polar bounds give
\[
        |\Delta\phi|\le {1+o_*\over\tau}
        \left({e_1\over c}+{e_2\over S}\right)
                 \le(1+o_*)K\varepsilon/\tau.
\]
Changing the smooth reference costs $O(e_1)$ in frame norm. Rotation through a small angle $\alpha$ contributes $8\sin^2(\alpha/2)$ to squared Frobenius loss. Thus the leading upper integrand is $2K^2\varepsilon^2/\tau^2$. The caps inside $D\varepsilon$ cost $O(D^2\varepsilon^2)$ by boundedness and the region outside $\delta$ costs $O_\delta(\varepsilon^2)$. Each pole has radial density $\sin(\tau)/2$. The two annuli therefore give at most the constant in (1).

For the lower bound draw a uniform frame and work with the same annuli, now using the uniform prior. At fixed $\tau$ perturb the independent uniform angles $(\psi,\theta)$ by plus or minus
\[
          \left({\sigma(1-\xi)\varepsilon\over Kc^2\tau},
                   {- (1-\xi)\varepsilon\over KS^2\tau}\right).
\]
Each shifted frame is still uniform. The half-distance of their observations is at most $\varepsilon$ for any fixed $0<\xi<1$ once $\delta$ is small and $D$ large. In fact the two first-order speeds are $c\tau$ and $S\tau$ in orthogonal measured components, and the radial derivative in $\psi$ is $O(\tau^2)$. The half-difference of the unknown frame phases is $(1-\xi+o_*)K\varepsilon/\tau$. The variation of the smooth reference contributes only $O(\varepsilon)$. Feed the midpoint to the decoder. Average squared error on these two frames is at least one quarter of their squared distance, by the parallelogram identity. Integrating gives the reverse constant as $\xi\downarrow0$. This argument averages two permissible error rules on the two marginal priors. An adversary can do at least as well by choosing the worse error at each law and question, even with a randomized estimator.

Together these estimates explain the logarithm. A count of angles at which inversion fails would give measure zero and miss the entire leading cost.

## Colliding poles and varying designs

At $0<c=d<1$ there is one pole with $\rho=A(1-h_3)$. This radius is uniform on $[0,2A]$. Reveal $h$ for free and move just $\theta$ by opposite angles of size $\min(1,\varepsilon/\rho)$. The same midpoint argument costs at least a constant times $\min(1,\varepsilon^2/\rho^2)$ even after that disclosure. Conversely $L$ has a bounded inverse on its image and $t$ varies by $O(\varepsilon)$ when $h$ is fitted. The estimated direction of $t$ and the measured angle both incur $O(\varepsilon/\rho)$ error when $\rho$ is sufficiently large, and bounded loss always suffices. Integrating gives order $\varepsilon$. At $c=d=1$ all phases are invisible. At $c=0$, a nonzero observation after the known parts is removed gives just the image of one unit of $C$ by a specified quaternion axis. Taking that unit for the reference $\ell$ fixes one column of the map and leaves the other two free to rotate. A uniform conditional circle gives a strictly positive lower bound even at zero error.

Can the design approach a degenerate angle as precision improves? Two simple local bounds prevent it.

* Take any sequence $S\to0$, allowing $A,B$ to vary. Around a zero, smoothness of the vector $R_0(h)^{-1}t$ with first derivative of norm $S$ gives $\rho\le(S+C\tau)\tau$ with an absolute constant $C$. The same holds at the double zero with derivative zero. If $\rho$ is identically zero the constant risk bound applies. Fix a small radius $\delta$ and take $S<\delta$. On $\tau<\delta$ reveal $h$ and shift just the fibre phase by opposite amounts $\min(1,\varepsilon/((1+C)\delta\tau))$. Observations stay within midpoint range. Dividing the integrated lower bound by $\varepsilon^2\log(1/\varepsilon)$ gives a limit inferior at least an absolute positive constant times $1/\delta^2$. The radius may be made arbitrarily small.
* If $c\to0$ with $S$ bounded below, the local transverse Taylor estimates are uniform. At the pole the differential of $L$ on the sphere has norm $c$. Moving $\psi$ while fixing $\theta$ therefore changes the whole measured vector with speed at most $(c+C\tau)\tau$. The transverse radial contribution is included here. But the unknown phase changes with derivative of absolute value $1+O(\tau)$ and the reference moves with speed $O(\tau)$. Shift only $\psi$ by opposite amounts $\min(1/4,\varepsilon/((1+C)\delta\tau))$ for $c<\delta$. The same divergent lower bound follows. The constants can depend on the positive lower bound for $S$.

These are uniform prior bounds for **any realized choice** of the second plane. By compactness, any sequence of choices with bounded normalized prior risk has a nondegenerate subsequential limit after passing to a subsequence realizing its limit inferior. In the interior the lower estimate of (1) is uniform. Taking mixtures cannot beat the smallest prior risk. Since $c^2+S^2=d^2\le1$,
\[
               2K^2\ge {8\over d^2}\ge8,
\]
with equality only at $d=1,c^2=1/2$. This gives the sharp asymptotic infimum including angle schedules depending on the noise level.

At that optimum $h_1=\cos\tau$ and (1) of the [observation chapter](campaign59_frameangle.md#all-second-planes) is, after reordering the two other coordinates,
\[
        \left(\cos\tau,\ {1\over\sqrt2}\sin\tau\,e^{i\psi},
                    {1\over\sqrt2}\sin\tau\,e^{i\theta}\right).
\]
Thus each nonsingular latitude is a scaled Clifford torus. Two transverse phases have equal leverage. At a coalesced pole one of those scales vanishes quadratically.

## Pricing the hidden bit and the third query

Without the orientation, a uniform mixture of the two orientation classes gives identical observation laws. In (1) of the companion, $h$ is uniform and $\theta$ is uniform on the fibre in either class. Even an exact second measurement leaves an incorrect class probability of at least one half under that prior. Two orthogonal three-frames of opposite determinant have squared Frobenius distance at least four, since their relative matrix has eigenvalue $-1$. The resulting minimax loss is at least two for frame-valued estimation. At zero error it is exactly two. Choose a regular randomized direction, invert and choose one of the two frames by a fair bit. The other differs by a single reflection. A **delayed** truthful bit by the final decision cures this obstruction and permits (1). Revealing it before choosing the plane does not improve the leading constant.

The [third-call construction](campaign59_frameangle.md#one-more-action-with-uniform-separation) replaces this message and removes the logarithm. With both subsequent products subject to the same error bound its squared loss is $O(\varepsilon^2)$ uniformly, for all laws. A matching lower order follows by taking two frames related by a rotation through a sufficiently small constant times $\varepsilon$. Products of unit inputs vary by at most three times the norm of the change of transport, by expanding the two inputs and the output in turn and using multiplicativity of norm. Give the same midpoint reply to each subsequent question. The true frames remain separate by order $\varepsilon$, regardless of feedback.

The forecast took a known height throughout. An undisclosed height changing with input, a noisy first product and a precision cost for setting a direction would give different experiments. In particular a nominal orientation bit cannot replace the third action when exactness is required on every deterministic branch.
