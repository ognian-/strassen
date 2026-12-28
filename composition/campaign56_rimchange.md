# Campaign LVI · A competing wheel enters through a vanishing low terminal

[Forecast](fiftysix/front_predictions.md) · [LV five-wheel support](campaign55_radiuscap.md) · [Checker](fiftysix/rimchange.py) · [Certificate](../artifacts/campaign56/rimchange.json)

Two scales of the [six-response problem](campaign54_metric.md#the-separating-measurement) behave differently. Write $T(x)$ for the target template with central variable $x$, $R$ for the physical cap and $t=R/(1+R)$.

* On $.5099\le x\le.5101$ and $R\ge131071$ the exact optimum still uses the five labelled wheels of LV uniquely. This enlarges the range in $1/(1+R)$ by a factor of 128 and allows simultaneous changes in the template. The infinite endpoint uses the closed hull.
* Near $R=3.148$ on the central template, a third **local maximum** of the original two-shape normal ties the other two. All five labelled masses are still positive there. On the lower-cap side the local optimum gains quadratically and needs a sixth labelled wheel. At $R=3$ a finite **six-wheel** mixture strictly improves the five-wheel stationary solution, matching every labelled coordinate.

These are two separate certificates. The first loss of **global** support as $R$ decreases is open between them. The third shape is a candidate for that first contact. The local certificate does not exclude an earlier competitor, a disconnected maximizing branch, or a mass disappearing and later returning.

## Where the extra contact occurs

Use the cyclic low, high, low, high pattern $A=(a,b,a,b)$ and the low, low, high, high pattern $B=(t,c,d,e)$. Set $M=(C,H,L)$ for cross sum, high pair, low pair and $F=C+jH+kL$. Keep the LV equations for $(a,b,c,d,e,j,k,r,s)$ including $M(T)=rM(A)+sM(B)$. Let the new low, low, high, high candidate be $W=(0,u,v,w)$. The missing terminal is a limit point. Add the three stationary equations for its remaining coordinates and $F(W)-F(A)=0$, varying $t$ too.

| Template $x$ | Contact cap $R$ | Five-wheel scale | Smallest mass, approximately |
|---|---:|---:|---:|
| .49 | 3.12733608 | .854660 | .0421 |
| .51 | 3.14795154 | .848556 | .0476 |
| .53 | 3.16790180 | .842828 | .0527 |

At the central contact the three transformed coordinates of W are approximately $(.105039,.102534,.101131)$. For each template the checker contracts the 13 equations about a rational center, then verifies negative definite Hessians in all four A coordinates and the three free coordinates of B and W. The positive derivative of F in B's first coordinate forces the cap there. The inward W derivative uses $\eta=\sqrt{u_0}$, where $u_0$ is its first coordinate. As $\eta$ increases from zero the spoke-sum derivative vector is
\[
  (\sqrt u+\sqrt w,\ (1-u)\sqrt u,\ 0,\ (1-w)\sqrt w).
\]
The two new rim terms contribute $k(1-u)/\sqrt u+(1-w)/\sqrt w$. Adding the hub derivative gives a strictly negative result. Thus W is a strict local maximum in the closed domain. The slope of its optimized gap in $t$ is strictly negative. To obtain it replace the zero on the right of the gap equation by a parameter, solve the linearized system and invert $dt/d\mathrm{gap}$. Differentiating the three target entries gives $dt/dx>0$ locally at all three contacts. These derivatives concern the stationary families.

## A local change of optimum, including its order

Consider mixtures from sufficiently small neighborhoods of all labelled A, B and W shapes above. Allow the cap to vary and first include the closed boundary at zero. Use the same neighborhoods on both sides of each contact. For the chosen template put $\delta=t_0-t$, with $t_0$ the contact. Denote the continued two-shape scale by $\Lambda_2(t)$ and the best local scale by $\Lambda(t)$.

**The new contact first takes positive mass on the lower-cap side.** The optimum uses five labelled wheels for small $\delta\le0$. For small $\delta>0$ its least support is six and
\[
  \Lambda(t)-\Lambda_2(t)=
    \frac{\Lambda_2(t_0)^2\,g}{2\kappa F_0}\,\delta^2 + O(\delta^3),
\]
where $F_0$ is the common objective at contact. Here $g$ is minus the $t$ derivative of the old normal's optimized W gap. The constant $\kappa$ comes from the motion caused by assigning weight to W. Both constants are strictly positive. The quadratic coefficients in template order $.49,.51,.53$ are approximately $1.073824,1.087998,1.102218$. At the central event $g\approx.9718544$ and $\kappa\approx.1607538$. With all terminals required positive the new scale is a supremum approachable with six wheels. It is unattained within these neighborhoods.

To prove this, use **raw** coefficients, before division by the sum. Add $zM(W)$ to the right of $M(T)=rM(A)+sM(B)$ and leave the other equations unaltered. Write $J$ for the original 13-by-13 Jacobian. At $z=0$, the derivatives of the unknowns, including $dt/dz$, are
\[
                    J^{-1}(0^{10},-M(W)).
\]
The [checker](fiftysix/rimchange.py) verifies $\kappa=-dt/dz>0$. Thus the three-contact solution exists analytically with $z=\delta/\kappa+O(\delta^2)$. The three moment columns are independent. Otherwise changing just $r,s$ would absorb the added column to first order, contradicting $dt/dz\ne0$. At fixed $t$, deleting the gap row and the $t$ column leaves an invertible matrix since the corresponding entry of the inverse is $-1/g\ne0$. The remaining system at zero weight consists of the two-shape equations followed by W stationarity, with a triangular block Jacobian. In particular the two-shape solution is analytic even under small perturbations of the target moments.

The strict derivatives and Hessian certificates give local support inequalities on fixed neighborhoods by continuity. The old normal supports the old shapes at $\delta\le0$ and ties W only at zero. On the other side the new normal supports all three shapes. To attain that bound assign all of $z$ to any one W labelling. The four cross equations recover the four B weights uniquely after subtracting the A and W contributions. Their sum is $s$ by the cross moment, and they stay positive by continuity. The two other moments then give the remaining labelled entries. Conversely any equality needs the indicated total of each shape by moment independence. Every distribution of the small W mass leaves all four B weights positive, since its change to each cross equation is uniformly small. This proves the support counts. At positive $z$ the W maximizer needs a zero terminal. To approximate it physically take a positive terminal tending to zero. The six labelled columns are independent by moment independence and invertibility of the four B cross columns. Solving anew therefore keeps all six coefficients positive for a sufficiently small terminal.

For the scale expansion fix $t$ below $t_0$ and freeze W at the new solution $W_*$. Allocate a trial amount $q\in[0,z]$ to it. Solve the two-shape equations at $M(T)-qM(W_*)$. Let $S(t,q)$ be $q$ plus the sum of those two raw coefficients. Write $h_q$ for their common supporting functional divided by its maximum on the two shapes. Differentiating the moment equation at fixed cap and applying $h_q$ gives
\[
                 \partial_q S(t,q)=1-h_q M(W_*).
\]
The stationarity equations annihilate each shape derivative. At $q=z$ the derivative is zero. At $q=0$ it is $-g\delta/F_0+O(\delta^2)$, because the two stationary W locations on the same zero face differ by $O(\delta)$, producing only a second-order difference in the old objective. Integrating between the endpoints gives $S(t,0)-S(t,z)=g\delta^2/(2\kappa F_0)+O(\delta^3)$ by smoothness. Taking reciprocals proves the expansion.

This gives a reverse test for [the jump between triangles](campaign56_jumplens.md). A newly tied maximizer can have exactly zero usable mass on the target ray. In such a case a signed exchange of supports can produce only a second-order change of the optimal value. Testing the contact slopes alone would miss the extra moment equation.

## A finite improvement on all six coordinates

Fix $t=3/4$ in place of the equality equation and solve the remaining stationary equations afresh. With $u_0=10^{-12}$, the physical W assigned to labels $(0,2,1,3)$ already has strictly larger support than A. This test alone would reject the normal. To check the actual **ray**, perturb one transformed coordinate of A by $10^{-7}$ in absolute value. Keep the four labelled B columns. Adjoin W and solve the six-by-six matrix equation on all responses with right-hand side $T(x)$. The checker requires positive raw coefficients and their sum strictly below $r+s$. The six-column archive stores these raw coefficients. Normalize by this sum to get the new convex weights. The five-column entries are already normalized. The achieved gains in scale are approximately $1.479,1.721,1.957$ times $10^{-10}$ respectively. These are explicit finite witnesses far below what the optimized local asymptotics would suggest. It also recovers the original labelled B weights from the four cross equations, as in LV. A single extra column with the old A held fixed would generally force the new coefficient to zero. Allowing one A coordinate to move is what makes this certificate possible. [Tests](../test_composition56_rimchange.py) reconstruct the six conductances from physical radii, triangular incidences and hub elimination.

## Uniform upper regime

Take the LV reference at $(x,t)=(.51,1)$, in a box of radii $(60,50,24,17,17,90,360,60,90)$ times $10^{-6}$ in the above nine coordinates. Use the approximate inverse $U$ at the center for the LV system $G$. On the whole parameter rectangle each row satisfies
\[
 |UG_0|+10^{-4}\sup|UG_x|+2^{-17}\sup|UG_t|
 +\sup|I-U G_{\rm variables}|\,\mathrm{radii}<\mathrm{radii}.
\]
Parameter derivatives in the first two suprema hold the nine unknowns at the center. The last derivative uses their full box. This contracts simultaneously for every parameter pair. A centered mean-value bound on F at A retains the previous strict support cutoff. The normals and coordinates lie in the old boxes. The [LIV global exclusion](campaign54_metric.md#global-support-proof) is repeated with the positive-gradient cutoff reduced to the *smallest* cap under consideration. The two interval trees terminate at 136,882 and 313,383 leaves. Their retained boxes pass the original free-coordinate Hessian test. As before, each labelled decomposition is forced by the L moment and the four cross equations. Interval elimination proves nonsingularity and strict positivity throughout.

As a control, the uncapped central plane remains a valid upper bound on every finite-cap subfamily. It cannot itself certify equality on the central ray at any finite cap. Among its global contacts only A can remain available, since every B uses the omitted infinite terminal. The required ray needs positive B mass. The same exclusion applies to the closure at a finite cap, where the transformed coordinates remain bounded away from 1.

All isolated events use a radius of $10^{-26}$, with outward endpoints recorded at 24 decimal places. Positive pivots of the negative Hessians use 10 places, contraction bounds use 12 and uniform scale and support bounds use 9. The support exclusion retains the LIV integer scale.
