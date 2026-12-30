# Making the second deadline law with real products

[Prediction](fiftyeight/turns.md) · [Original installation](context/driver/pappus.md) · [Exact intervals and numerical checks](../artifacts/campaign58/turns.json) · [Code](fiftyeight/turns.py) · [Checks](../test_composition58_turns.py)

**The uniform control has a multiplication realization.** An arbitrarily small perturbation of a 24-product rotation installation changes the message counts from $(2,6,7)$ to $(3,12,15)$, at the same optimal real product count. These are first messages at purchase three, separate histories at six and histories at six when the first minimum must also be attained. Even within the new context, where the menu is constant, the accuracy price for a newly available basis diverges near the old context.

## Moving all nine sites at once

Use the real scalar products for $A R_\theta B$, $A$ of shape $3\times2$, $B$ of shape $2\times3$, rotation chosen after installation. A rank-one real product is represented, up to a common normalization, by
\[
 D=u\bar w^T,\qquad E=u w^T.
\]
We need all pure $D$ and must cancel $E$. Use two phases $(D,E),(iD,E)$ at each site and a third $(-D,E)$ at each helper site. This convention can equally use any third distinct unit phase on $D$ keeping $E$ fixed. The real affine span of the three phases is the plane. The replay uses $(-3+4i)/5$. For the subsequent erasure and deadline comparisons use **this nonparallel third phase** throughout, including at zero perturbation. The antipodal phase above suffices only for ordinary undamaged readout. Losing the second projection there would leave a parallel pair.

Set $\delta=1/4,\ \omega=\exp(2\pi i/3),\ \eta=1+2i$. Let $t_j$ be the three roots of $t^3-t-\delta$, positive first and then the negative roots in increasing order. Label sites $a$ through $i$ in order of $(k,j)$ with $k$ first. Continue each $x=\omega^k/t_j$ as a solution of
\[
 \bar x=1/x-\delta x^2+\varepsilon\eta,\qquad \varepsilon\in\mathbb R.
\]
At zero this reciprocation just reverses the angular ordering of the original $z$ sites. Differentiate $|x|^2=1-\delta x^3+\varepsilon\eta x$ and write $v=x'/x$. The two diagonal entries in the real linear system are nonzero,
\[
 (3t_j^2-1)\Re v=t_j\Re(\eta\omega^k),\qquad
 (3t_j^2-3)\Im v=t_j\Im(\eta\omega^k).
\]
Thus all branches exist by the real implicit function theorem and stay distinct and nonzero locally.

For the new sites let
\[
 z_i=1/x_i,\quad \Phi(Z)=\prod_i(Z-z_i),\quad
 \lambda_i=z_i^2/\Phi'(z_i),\quad u_i=\lambda_i p(z_i),\quad
 w_i=p(z_i),\quad p(z)=(1,z,z^2)^T .
\]
At zero $\Phi(Z)=(Z^3-\delta)^3-Z^3$ and $\lambda_i=1/[3(3t_j^2-1)]$. This is a fixed nonzero real rescaling per site of the earlier installation. Hence the $D$ form a complex basis and $E$ has real rank six there. Independence of $D$ and the six independent $E$ persist.

The point of the perturbation is to keep **exactly** three real relations even though the angular symmetry breaks. For every $m\le7$, $m\ge0$, interpolation gives $\sum z_i^m/\Phi'(z_i)=0$. Multiplying $1,x,\bar x$ by $z^2$ gives $z^2,z,z^3-\delta+\varepsilon\eta z^2$. Multiplication by any remaining $z^{i+j}$, $0\le i,j\le2$, keeps degree at most seven. Thus the real kernel of $E$ is precisely
\[
             \operatorname{span}_{\mathbb R}(1,\Re x,\Im x).
\]
A six-set of helpers fails exactly when the three omitted $x$ sites are collinear. The second divided difference of $1/x-\delta x^2+\varepsilon\eta$ at three sites is $1/(x_1x_2x_3)-\delta$. Its vanishing is equivalent to collinearity, since the slopes of the secants of conjugation are $\bar d/d$ for the displacements $d$.

At zero the nine exceptional lines are the three constant angular rows and the six permutations of the radii across the three rows. On each, the imaginary part of the logarithmic derivative of the triple product is
\[
             \sum_{(k,j)\text{ on line}}\frac{t_j^2}{3\delta}\Im(\eta\omega^k).
\]
The three angular weights are $2,-1+\sqrt3/2,-1-\sqrt3/2$. Rational bisection in the [certificate](../artifacts/campaign58/turns.json) bounds the absolute values of all nine sums strictly above $0.35$. Every defective triple opens to first order. The other 75 stay valid. Consequently the dual is uniform for all sufficiently small nonzero perturbations on **both** sides.

## Two different kinds of sensitivity

The [lower bound for six](context/harmonics/larger.md) combines with the 18 requested directions to give 24. More explicitly, a successful list must have real span containing $(D,0)$ for all $D$, and its projection onto the unwanted component must have real rank at least six. Our list attains equality. The complete [price and menu proof](campaign57_flatmenus.md) transfers since its input is the labelled dependence structure. This does not claim the same projective realization as the earlier moment curve.

Fix one of the nine newly valid helper sets. The determinant of its six columns in smooth coordinates on the $E$ span vanishes to order one. Indeed complementary minors of the kernel and row space agree up to signs and a smooth nonvanishing common factor, as is also seen by row reducing a persistent basis to the identity. The kernel minor is the signed area of the triple, proportional to its divided difference up to nonzero factors. At zero just one dimension is lost. Thus the smallest singular value is $\Theta(|\varepsilon|)$ and the others stay bounded below.

A pure $D_i$ at an omitted site requires subtracting precisely $E_i$ via the helpers, up to the fixed phase normalization. At least one such $E_i$ at zero is outside their span. Its subtraction costs $\Theta(1/|\varepsilon|)$ in maximum coefficient, and this is also the worst order on the ordinary output coordinates since the $D$ basis stays well conditioned. This forces $\log_2(1/|\varepsilon|)+O(1)$ extra absolute input bits for worst-case independent stored product errors at fixed output accuracy. It concerns a fixed installation and direct linear readout.

| Perturbation | Valid six-sets | Largest absolute coefficient over newly valid sets |
|---:|---:|---:|
| 0 | 75 | unavailable |
| .001 | 84 | 180558 |
| .0005 | 84 | 360387 |
| .00025 | 84 | 720043 |

Here the numerical solve actually forms real products of two six-coordinate linear forms. It checks all 18 output arrays of $AB,AJB$ in the 36 monomials at every accepted placement. The table illustrates the exact local proof. Floating-point ranks alone would be insufficient to establish the result.

**Root collision instead.** Keep the original $1/t$ normalization and approach the first positive collision $\delta=2/(3\sqrt3)$. Set $t=(-2f,f-h/2,f+h/2)$ with $f=-\sqrt{(1-h^2/4)/3}$ and $\delta=\prod_j t_j$. Transform the three angular rows by the fixed three-point Fourier matrix. The radial $D$ columns then have powers $(-1,1,3)$ in the zero band and $(0,1,2)$ in each other band. Replace the last column by the difference of the last two divided by $h$. In the limit each block is invertible. For the zero band use $t^3=t+\delta$, also true to first order at the double root, and multiply the functions by $t$. This reduces to interpolation by quadratics with a double condition. The other bands already have this form.

At $h=2^{-12}$ raw inverse infinity norms of these column matrices are 6373 and 5307. With the new columns they are 3.40 and 1.61. Raw inversion costs $\Theta(1/h)$ by the same rank loss. Independently delivered normalized differences would have bounded amplification in this radial test. Forming them from readings with error bounded by $\sigma$ can incur $2\sigma/h$. At the collision the derivative needs an extra observation law. This test on the $D$ blocks alone gives no free derivative product or bound on all helper cancellations.

## What the representation changes

For several independent input blocks with **separate outputs**, two angles $0,\pi/2$ common to every block already demand every $AB$ and $AJB$ individually. Allowing independent angles changes no linear output obligation, even for an installer who mixes blocks. If only the **sum** is reported for $m$ blocks with identical frequency, common angles require 18 real directions, independent angles require $18m$ by varying one at a time and differencing opposite angles. Distinct positive harmonic frequencies of a common continuous angle recover $18m$ by Fourier separation. These are dimensions of readout spaces. No direct-sum theorem for bilinear rank is needed.

Fixed rotations of either input translate the phase. Reflection obeys $F R_\theta=R_{-\theta}F$. A reflected family alone therefore costs 24 by one fixed input change. Requiring both families gives $I,J,F,S$ in the middle, hence all 36 monomials, and costs exactly 36. Keeping both sine signs matters when matching oriented outputs across frames.

The [two connections](context/harmonics/loops.md#2-a-finite-experiment-on-four-rectangles) make this a test of what the controller learns. Take $s=t=\log 2$ and both signs of each side. Giving signed area identifies $(s,t)$ and $(-s,-t)$. The first transport agrees. The second differs by twice its $S,F$ terms, both nonzero. Even unlimited products cannot reconstruct the second output from area alone for arbitrary inputs. One further sign is necessary and sufficient on this panel. Given both signs, the four Walsh combinations isolate the four middle matrices for the second connection. The first requires just the rotation family. Thus a change of **observed** context can cost a bit before the product bill of 24 versus 36 is meaningful.
