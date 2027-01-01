# LXIII · Recovering a quartic by continuing its mark

[Forecast](campaign63_calibrations.md#predictions-before-the-fresh-tests) · [Installed binary quartics](campaign62_ruler.md#moving-every-binary-root) · [Joint comparison](campaign63_plan.md#1-can-the-product-be-calibrated-before-the-second-input) · [Measurements](sixtythree/ruler.py) · [Checks](../artifacts/campaign63/ruler.json)

## Three indistinguishable moments and one ordered operation

Keep the four distinct finite roots $r_i$ of a monic quartic $P$, the [quartic hypersurface and normalized mark](campaign62_ruler.md#moving-every-binary-root), and the ordered labels of the roots. Write
$$
 A_i=r_i^2-\left(\sum_j r_j\right)r_i,\qquad
 v_i=(1,r_i,r_i^2)/P'(r_i).
$$
Transport the class around an ordered loop and buy its three normalized binary readings on return. After removing the known constant factor, this gives $M_\pi=\sum_i A_{\pi(i)}v_i$ where the permutation specifies which original weight returns to each labelled root. The empty reading is always $M=(0,1,0)$. Every three $v_i$ are independent and $\sum v_i=0$ by Vandermonde and interpolation. The observation here is numerical, not just a certificate that the class moved.

One admissible motion family is $P\mapsto P+y^2g$ with $g$ a general binary quadratic. This is the [earlier motion](campaign62_ruler.md#why-a-binary-family-of-loops-decides-the-full-problem) with $q=y^2,c=0$. It changes the last three coefficients freely and fixes the leading coefficient and sum of roots. In ordered root space it is the quotient of the complement of the diagonals inside the fixed-sum hyperplane. This complement is path connected over the complex numbers, so all permutations occur by loops, with the remaining six coordinates unchanged. Alternatively exchange two labelled points around their midpoint, making a detour avoiding the other points. Roots and coefficients need not stay real along the motion. One unit of price here is a **specified permutation followed by one return measurement**, with independent restarts. It grants an external ordered transport service, without access to coefficients or the route as additional data. A loop restricted to a successful equation preserving the class would supply none of this information.

At the three actual rivals, in the indicated label order, one transposition of the first two labels gives the following triples.

| Labels | Unchanged moment | After $(01)$ | Number of distinct full returns over all 24 permutations |
|---|---|---|---:|
| $(-2,-1,1,2)$ | $(0,1,0)$ | $(3/4,0,3/2)$ | 6 |
| $(-1,0,1,2)$ | $(0,1,0)$ | $(2,1/2,1/2)$ | 12 |
| $(0,1,2,3)$ | $(0,1,0)$ | $(10/3,7/2,5/2)$ | 24 |

Consequently the exact cost to identify this rival, hence its minimum-equation dimension, is **one**. This holds even with a different nonzero common scale on each returned triple. At known scale just its first coordinate suffices. With one erased return the price is two by repetition. The count of distinct absolute returns follows because two permutations can differ only by a common additive shift of weights, necessarily zero by summation. The tests keep the mark attached to its original labels. Rebuilding the mark from the ending polynomial would always return $M$.

## Exactly five fixed transpositions recover arbitrary labelled roots

With a common scale, the initial moment calibrates that scale once. Write
$$
 W_{ij}=M_{(ij)}-M=(A_j-A_i)(v_i-v_j).
$$
An edge is zero exactly when its *other* two roots are opposite, since $A_i-A_j=-(r_i-r_j)(r_k+r_l)$. Hence the zero edges form a matching. This gives another way to recover which extra minimum equations occur in LXII. But each nonzero difference also measures the direction of an edge in a three-dimensional tetrahedron.

**Any five of the six transpositions suffice to reconstruct all four labelled roots.** Thus six tolerate one announced loss. Indeed
$$
  \sum_{i<j}W_{ij}=-4M
$$
by $\sum v_i=0$. This recovers the missing transposition exactly, before taking directions. The remaining nonzero edges contain a four-cycle. Along that cycle any three edge directions are independent by affine independence of the $v_i$. There is a unique linear dependence up to scale, so the four directions determine the actual oriented edge vectors up to common scale by making them sum to zero. Recover positions up to translation and scale. The centroid condition fixes translation, and each $r_i$ is the second coordinate divided by the first, so scale is immaterial.

A control shows the erasure promise is real. If edges 01 and 23 are missing, take ordered roots $(a,b,-a,-b)$ versus $(-b,-a,b,a)$ for $a,b$ nonzero and $a^2\ne b^2$. The remaining zero edges 02,13 stay zero. Edges 03 and 12 agree because the two roots at each are swapped and $W_{ij}$ is symmetric in them on the fixed unordered quartic. Thus no four-reply guarantee under arbitrary losses holds on this panel. This treats two disjoint omissions. The adaptive test below will also exclude every fixed choice with adjacent omissions.

## Three star readings usually suffice and one adaptive return always does

Buy the three swaps incident to label zero. Form the **addressed sum**
$$
                    M+\sum_{j=1}^3 W_{0j}
            =\left(\sum_i A_i-4A_0\right)v_0 .
$$
If it is nonzero, recover $v_0$ up to scale. Each nonzero $W_{0j}$ now gives $v_j$ in the same scale, as the other intersection of the line through this representative in direction $W_{0j}$ with the cone $y^2=xz$. The intersection is unique since the two known-to-exist points are nonproportional and this nonsingular projective conic contains no line. At most one $W_{0j}$ vanishes. Recover any remaining vertex by the zero centroid. Thus three swaps suffice away from this explicit mean condition, with **no** prior knowledge of the roots or their magnitudes.

If the addressed sum vanishes let $d_j=A_j-A_0$, so $d_1+d_2+d_3=0$. One more swap suffices.

* If $d_j=0$, choose $k\ne j,0$ and let $l$ be the remaining index. Purchase $W_{jk}$. Then $W_{0k}-W_{jk}=d_k(v_0-v_j)$. The other two edges from zero already give their vertex differences in this same scale since $d_l=-d_k$.
* Otherwise purchase $W_{12}$. It is
  $$
           (d_2-d_1)(W_{02}/d_2-W_{01}/d_1).
  $$
  The two observed directions are independent, so the coefficient of $W_{01}$ gives $d_2/d_1$, including equality. The sum determines $d_3/d_1$. Thus every incident edge can again be put at the same scale.

The centroid and the vertex ratios finish reconstruction. This is sharp **after buying the star**. The different ordered roots $(28,-7,14,-14)$ and $(13,-52,26,-26)$ give exactly the same three paid returns:
$$
 (0,1,0),\quad(-1/20,1/10,-91/5),\quad(1/20,9/10,91/5).
$$
They separate on $(12)$ but also agree on $(23)$. Indeed $W_{23}=2(W_{02}+W_{03})$ since $d_2=-d_3$. Thus even adding that fourth edge fails. The two omitted edges now meet at label 1. By relabelling, the two controls exhaust the possible graphs of four distinct swaps on four vertices. Repetitions cannot help identifiability. This proves the sharp price **five for preselected transpositions, six with one loss**, with a common gain. In comparison the adaptive rule uses at most **four**, strictly better. At the zero of the addressed sum one must choose the cross edge using the actual observations. We leave open whether a different adaptive rule can guarantee three, and set no lower bound for arbitrary permutations as a single paid operation.

## Drifting gain creates an exact exceptional family

Now only the projective class of each returned triple is known. Allow an arbitrary nonzero multiplier for each loop, even when comparing two products of commuting swaps. Subtracting separately normalized vectors is not a valid difference in this model.

**Nine prescribed loops suffice for all quartics except the even ones. For even quartics even all permutations need not suffice.** For each of the three complementary edge pairs buy the two individual transpositions and their product. Put $X=M_{(ij)},Y=M_{(kl)},Z=M_{(ij)(kl)}$. The identity
$$
                       M+Z=X+Y
$$
makes the scale recoverable whenever $M,X,Y$ are independent. Indeed the four projective representatives have a unique dependence and the coefficient of the known $M$ fixes the other three coefficients. No gain is estimated by dividing by a particular possibly vanishing coordinate.

Independence holds precisely when both swaps have unequal endpoint weights and $A_i+A_j\ne A_k+A_l$. This follows in the quotient by the single relation on the $v_i$. With all weights distinct at most one complementary pairing fails, since two equal-sum conditions would imply two equal weights. With exactly one equal pair both crossing pairings work since the singletons have different weights. Thus two calibrated pairings give a whole cycle and the previous construction applies. When the quartic is even two weights each occur twice and every determinant vanishes. This diagnoses the exception using just the same nine projective measurements.

For roots $(a,-a,b,-b)$, the returned vectors, up to scale, are sums of the two vertices receiving $a^2$. Assigning them to an opposite pair gives the original projective vector. Assigning them to a crossing pair with representatives $x=\pm a,y=\pm b$ gives
$$
                 [\,1:0:-xy\,].
$$
Here the two denominators of the derivatives have opposite $a^2-b^2$ factors. Thus the product of the magnitudes can survive while the two magnitudes separately disappear. With ordered labels $(-6,-1,1,6)$ and $(-3,-2,2,3)$ all 24 projective returns agree. The two absolute $(01)$ readings are $(7/12,0,7/2)$ and $(5/12,0,5/2)$. Their first coordinates alone separate them at common gain.

**Return to the geometric problem.** A local ambiguity in gains can be corrected by measuring an entire commuting square. The missing global normalization survives exactly where opposite pairs give the largest smooth minimum family. This recovers the opposite-pair test from transported periods without knowing the polynomial. Conversely, knowledge that the binary family is the smallest or the singular middle one predicts the existence of two usable squares without computing any gains. The ambiguity concerns measurements of continued classes, with the normalized original mark and specified motions. There is no assertion of an ambiguity of the underlying cohomology class when its actual polynomial and coefficients are supplied.

## An early phase with unannounced role

[Two displaced signs](campaign62_displaced.md#buying-the-fourth-phase-before-learning-the-sign) · [Physical error laws](campaign61_displacedphase.md#prices-at-actual-displacement) · [Exact fractions and bill replays](../artifacts/campaign63/ruler.json)

Take the same one-error ceilings and local inverse charge as LXII. Preinstall one of the two additional tangents per site. Once the sign is revealed one can call it **either** the third or the fourth and purchase the other. The minimum integer inverse ceiling is still **140,805**. In fact at this ceiling the early tangent at the controlling site $b$ has minimum rational denominator **2,112,067** and minimum rational height **2,112,082**, where height is the maximum absolute numerator and denominator in lowest terms.

For each sign the two additional tangents at $b$ are interchangeable as a pair, but one has to occupy the small negative interval for that sign below $-1$. The disjoint intervals from [the contact proof](campaign62_displaced.md) have width below $10^{-7}$. At any competitive cap the other tangent cannot occupy the same interval, by the pairwise inverse formula. The near-primary alternatives lie above $-1$. Therefore an early purchase cannot take the negative role for either sign. It must take the near-primary role in both. This proves the earlier lower bound and excludes buying both directions before sign disclosure even with the two roles unannounced. Choosing the negative direction in advance is still impossible. The earlier unconstrained-height witness attains the ceiling by buying only the late negative directions after sign.

For the rational price, near zero the old bound is above 160,526. The inner extensions cost at least 500,000. Hence the early tangent is
$$
 w=1+k/n,\quad k,n>0,\quad n/k\ge (U-1)^{-1}=140804.462510\ldots ,
$$
where $U$ is the tighter of the old outer endpoints near one. At fixed $k$ choose the smallest integer $n$ allowed here. Increasing it only increases $I(1,w)$. The exact comparisons in the receipt exclude $k=1,\ldots,14$ and for $k=15$ yield
$$
       w=2112082/2112067,\qquad I(1,w)=140804.966668\ldots .
$$
Larger $k$ would already require bigger numerator and denominator. Replay this tangent at both signs against every old quote and pair, leaving every other entry unchanged. Both ceilings still pass. This optimizes the **controlling purchased tangent** only. The other coordinates retain their original precision. The other error laws have different contacts, so the denominator claim does not transfer to them automatically.
