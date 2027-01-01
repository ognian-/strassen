# A degree-independent obstruction from six return clocks

[Results](campaign62_scroll.md) · [Forecast](campaign62_scroll_forecast.md) · [Clock and control calculations](sixtytwo/scroll_clocks.py) · [Checks](../artifacts/campaign62/scroll_clocks.json)

**Claim.** On $X=\{\sum x_i^{33}=0\}\subset\mathbb P^5$, a union of homogeneous binomial divisors and coordinate hyperplanes carries **no** nonzero component of the exceptional orbit $(19,7,13,10,28,22)$ in degree-four rational cohomology. The degree is unrestricted. In particular every single polynomial whose exponent support lies on an affine line fails. This applies also to sections with arbitrary complex coefficients and to projections of supported classes outside the pure summand. We give the argument for the weight-four image into $X$.

Here a class is carried by $D$ when it vanishes on $X\setminus D$. By [localization and the resolution argument](campaign62_scroll_tube.md), the classes to consider are images from degree-four homology of smooth proper resolutions of the divisor components. For the Hodge projection one may equivalently use surfaces on those resolutions. This reduction to one component at a time matters for a union. Coordinate boundaries can be discarded since their images have zero projection by the missing-coordinate rotations in the [graph comparison](campaign61_scroll_graph.md). The same comparison gives injectivity of primitive restriction to $X^\circ$ on the projective torus. Thus it suffices to show vanishing of the relevant contributions on the torus.

After removing monomial factors and factoring a univariate Laurent polynomial over $\mathbb C$, one equation remains,
\[
                 x^q=c,\qquad \sum q_i=0,\quad\gcd(q_i)=1,\quad c\ne0 .
\]
Its solution in the projective torus is a translate of a four-dimensional torus $T$. Choose a coordinate in the support of $q$ to set equal to one. The restriction of $\sum x_i^{33}$ is a Laurent polynomial $F$ on this translate. Let $V$ be its zero set. The residual deck group $B$ consists of projective coordinate rotations by 33rd roots with $x^q$ unchanged. It acts by translations on $T$.

We may restrict a cycle to $V_{\rm reg}$, the smooth part of $V$. A surface there has a degree-two class by duality. More generally the same holds for the restriction of any homology class pushed from a resolution, using locally finite homology on the opens. Its class on the smooth part comes from a smooth proper resolution of a compactification and has weight two. We will rule out precisely the character required of such a class. Isolated points discarded in the process have no degree-four homology and cannot contribute on pushing forward to $X^\circ$.

## The smooth reference calculation

Write $I=\{i:q_i\ne0\}$, $J=I^c$ and $z=|J|$. The exponents in the core $I$ have a unique affine dependence $q$, with every core coefficient nonzero. The remaining monomials add $z$ independent vertices. The full Newton polytope $\Delta$ has dimension four. In the case $|I|=2$ the two core monomials coincide after substitution, and we use the polytope before any cancellation. Vary one core coefficient slightly if needed. For a general such variation the polynomial is nondegenerate on every face, including the whole polytope. Indeed a torus singularity on a face requires an affine dependence with all coefficients nonzero on that face. Only the full core can qualify. There the values of the monomials including coefficients would have to be proportional to $q_i$, which determines the exceptional parameter by the monomial relation. This argument includes cancellation at the single core vertex when $|I|=2$.

For a general nearby member $V_s$ on the torus, restriction gives
\[
             H^2(T,\mathbb C)\ \simeq\ H^2(V_s,\mathbb C)
\]
by dualizing [Danilov and Khovanskii, Proposition 3.9](https://www.math.toronto.edu/askold/1986-Izvestiya-5-english-s-Danilovym.pdf#page=11). This group has weight four and $B$ acts trivially. A smooth nondegenerate member therefore has zero weight-two image.

Here are the compactification details for comparing to a singular member. Use a smooth projective toric refinement of the normal fan of $\Delta$. Retain the cone normal to the entire core and its faces without subdivision. In our coordinates these are coordinate cones for the $z$ free variables $x_j$, so already smooth. The corresponding open ambient variety is
\[
 T_{\rm core}\times\mathbb C^z,\qquad \dim T_{\rm core}=4-z .
\]
This choice can also be made by resolving a toric compactification away from its nonsingular charts. The face test above proves transverse intersection with every orbit at infinity outside this open. In a toric chart one divides the section by its local monomial frame, and the terms on the orbit are exactly the terms at the minimizing face. Their logarithmic derivatives along the orbit have full hypersurface rank. In particular no new boundary component appears even in the two-core-term case. A cancelled vertex there leaves an exceptional point in the retained open.

The singular points in this open occur only when all $x_j=0$ for $j\in J$ and the remaining projective powers satisfy $x_i^{33}=\lambda q_i$ for $i\in I$. When they exist they form one $B$-orbit. Locally the core has a nondegenerate quadratic critical point, since $\sum q_i u_i^2$ on $\sum q_i u_i=0$ has radical exactly the constant vector, removed by projectivization. By the holomorphic Morse lemma in the core alone the local model is
\[
        u_1^2+\cdots+u_{4-z}^2+\sum_{j\in J}x_j^{33}=0 .
\]
In the dimension-zero core case there are no $u$ variables. Perturbing one core coefficient smooths the singularities, since its derivative as a parameter is nonzero at them.

Away from small disjoint Milnor balls, the nearby and central members are identified compatibly with $B$ and restriction from the ambient variety. Indeed the family there is a proper submersion transverse to the boundaries and the strata at infinity. Lift the parameter vector field locally tangent to all boundary components, patch and average by $B$, then remove infinity. On the nearby member the pieces inside the balls are smooth Milnor fibers. Below, extending a degree-two class by zero across those pieces means applying Mayer–Vietoris when it restricts trivially to the links.

## Missing coordinates

Suppose $z>0$. Work first with the free coordinates allowed to be zero. On the regular part of this larger intersection take the required $B$-character $\chi$ from $v=ta$ for any unit $t$. It is nontrivial on every single free-axis rotation. Removing the free-coordinate zero sections preserves that character in cohomology. Indeed a group element rotating a missing coordinate acts trivially on the corresponding stratum, and on the oriented normal Thom class. Use the filtration by the zero strata or duality with their union. At smooth points the partial derivatives for zero free axes vanish, so these coordinate strata meet transversely. In particular this also gives the unique extension of the $\chi$ part from the torus to the regular part of the larger intersection. On a nearby member this character space in degree two is zero by the smooth calculation.

In the special fiber consider the simultaneous rotation of all $x_j$, $j\in J$, by $\xi^2$ for $\xi=e^{2\pi i/33}$. It fixes every singular point and acts trivially on its link cohomology. In fact the local equation admits the circle action
\[
           (u,x_J)\longmapsto(e^{33 i s}u,e^{2 i s}x_J).
\]
At $s=2\pi/33$ this is the specified rotation and the path preserves a small sphere in these coordinates. But the required character has value $\xi^{2\sum_{j\in J} v_j}\ne1$. No proper nonempty subset of $a$ sums to zero mod 33, checked by [all 62 subsets](../artifacts/campaign62/scroll_clocks.json). There is therefore no such character on any link. A putative degree-two class in this character must extend by zero into the nearby member, where it vanishes. Restricting back gives zero, as required.

## Full support and the clock lemma

Now $z=0$. Each singularity is an ordinary double point in the torus itself, and $B$ acts freely and transitively on the set of nodes. We need an actual test for their links. For either sign of $v$ take least positive representatives $w$ of the signed label. All six are nonzero and sum to 99. Consider
\[
        p(s)=\sum_{i=0}^5 \left\{\frac{w_i+s q_i}{33}\right\},
                   \qquad 0\le s<33 .
\]
Off its jump set this is integer valued with mean three. It cannot be constant. Otherwise the multisets of times of positive and negative crossings agree with multiplicity. On writing $Z=\exp(2\pi i s/33)$, equality of these roots gives
\[
   \prod_{q_i>0}(1-\xi^{w_i}Z^{q_i})
     =\prod_{q_i<0}(1-\xi^{-w_i}Z^{-q_i}).
\]
The coefficient of degree $\min |q_i|$ would give a signed sum of roots equal to zero. The first-five labels mod eleven are distinct in one coset of the squares and their negatives lie in the other, while the last label is zero mod eleven. Thus all terms have different eleventh-root parts. Any set of at most six distinct eleventh roots are linearly independent over $\mathbb Q(\zeta_3)$, since the eleventh cyclotomic polynomial stays irreducible there and the only relation among all eleven is their sum. This is impossible.

Choose $s$ off the jump set with $p(s)\le2$. Put
\[
 m_i=w_i-33\left\lfloor(w_i+s q_i)/33\right\rfloor.
\]
If $p(s)=1$ add 33 to any one entry. Thus $m$ is integral of sum 66, and $m+s q$ is strictly positive in every slot. On the torus of the binomial, the exponent of $x^m$ is therefore interior to $2\Delta$ after dehomogenizing, since we quotient exponents by the direction $q$. The individual $m_i$ may be negative. The deck character of this monomial is the restriction of $w$.

## Local periods obstruct a global class on the resolution

Choose $w=-v$ in that construction. On $T$ let $\Upsilon$ be the invariant logarithmic four-form. The form
\[
                      \frac{x^m \Upsilon}{F^2}
\]
extends on the smooth toric compactification with poles only along the hypersurface. Indeed at each boundary ray the interior lattice exponent gives at least one order beyond twice the minimum defining the frame, cancelling the simple logarithmic pole. Its topological residue gives a degree-three class on the smooth compactified hypersurface with the nodes deleted. To define this residue remove the nodes from the ambient variety too and apply the Gysin sequence there. Its character is $\chi^{-1}$.

This class has nonzero restriction to every node link. In local Morse coordinates the form is a holomorphic unit times $du_1\cdots du_4/(\sum u_i^2)^2$. In the local complement integrate on $u=r e^{i\theta}p$, $p\in S^3\subset\mathbb R^4$, $0\le\theta\le2\pi$. This need only be a parametrized cycle. The powers of $r e^{i\theta}$ cancel, leaving up to sign $i\,d\theta$ times the sphere volume and the unit. As $r\to0$ the integral has nonzero limit. The residue is an isomorphism in these degrees locally since the punctured ambient ball has zero cohomology in degrees four and five. The link has one-dimensional $H^3$ and $H^2$. For instance the equations in real and imaginary parts identify it with the unit tangent bundle of $S^3$, trivialized by the quaternionic frame.

A degree-two class coming from the proposed support extends over the compactification away from the nodes. For surfaces take their closures. More generally one may dominate the original and the toric compactifications by a smooth projective resolution of the graph, pull back the degree-two class there and push forward on the regular part. Project to $\chi$ by the deck average with the character weights. The sum of the link pairings of its restrictions with the preceding degree-three class is zero by Stokes on the compact smooth manifold with the node balls removed. In these two character spaces each local pairing is equal to every other, because the two character factors cancel and $B$ permutes the nodes transitively preserving orientation. The degree-three restriction is nonzero everywhere. Poincaré duality of the five-dimensional links thus forces the degree-two restriction to vanish everywhere.

It follows that the class on $V_{\rm reg}$ is in the image of $H^2(T)$. Indeed extend it by zero to the nearby member, use the smooth torus restriction isomorphism there, and restrict back to the common exterior of the node balls. That exterior is homotopy equivalent to the regular part of the central member by the local cone model. The resulting ambient restriction is an algebraic cohomology map from a pure weight-four group. Its image has zero intersection with the weight-two image from a projective resolution by strictness. This last step includes the case where $\chi$ is trivial on $B$. Therefore the original class gives zero on the torus. Proper pushforward and projection under $B$ commute, so it cannot produce any full-diagonal character restricting to $\chi$. This proves the claim.

## A sharp distinction within one and the same section

For each $34\le k\le50$ take
\[
 q=(k-3,3-k,2,-2,1,-1),\qquad c=(-1)^k.
\]
There are nodes because the projective powers proportional to $q$ have $q$-product $c^{33}$, and the primitive difference character permits the required root choice. These sections contain the plane $x_{2i}=-x_{2i+1}$. Its primitive class is nonzero, detected for example by the pole-three numerator $\prod_{i=0}^2 x_{2i+1}^{31}$. On the three even-coordinate derivative opens the [plane calibration](campaign61_scroll_period.md) now gives trace $-1/(2\cdot33^3)$ after division by $(2\pi i)^2$. Thus the section carries the character $(1,32,1,32,1,32)$ up to complementation in its class projection, while it fails for the exceptional orbit. For those paired labels the six clocks cancel pairwise and the mean is attained identically off the jumps. The [exact time lists](../artifacts/campaign62/scroll_clocks.json) retain the exceptional crossing and interior-exponent witnesses. Averaging the two experiments before comparing the crossings would give exactly three in both cases.

