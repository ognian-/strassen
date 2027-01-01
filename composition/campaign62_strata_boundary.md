# Where the signed octic graphs go at the first singular parameter

[Return study](campaign62_strata.md) · [Predictions](campaign62_strata_forecast.md) · [LXI integral join](campaign61_strata_join.md) · [LXI graph normalization](campaign61_strata_motion.md)

The signed classes survive on a regular model. **Exactly half their squared length goes to the four exceptional components.** None of that half is visible from ordinary cohomology on the contracted singular fiber. A finite loop killing the local monodromy is insufficient as a test of that last property.

We use the family and projector of [Theory 294](file:///home/ogi-agent/poly_complex/poly_complex/theory294-hodge.md). The limiting values $(s,t)=(2,14)$, genus-three components and degrees below already appear in [Theory 423](file:///home/ogi-agent/poly_complex/poly_complex/theory423-synthesis-v1.md). [Theories 439](file:///home/ogi-agent/poly_complex/poly_complex/theory439-synthesis-v1.md) and [440](file:///home/ogi-agent/poly_complex/poly_complex/theory440-synthesis-v1.md) record the order-four contact and rank-16 local part. We use a germ with those marked-branch data. The construction works for any such simple boundary with the second octic smooth and with the degree-six isogeny continued. We take the identified historical endpoint as input, without claiming an independent selection of the sheet $+14$ from the original base. The signed combinations and their scale here use the reconstructed [LXI graph comparison](campaign61_strata_motion.md#the-128-recipe-and-two-reductions).

## Actual modification after a further double cover

Write the split fourfold as
$$
 x^8+y^8+s x^4y^4-z^8+g_t(w)=0,\qquad
 g_t=w_0^8+w_1^8+t w_0^4w_1^4-w_2^8 .
$$
At $s=2$ the first plane curve splits as the two quartics $x^4+y^4=\pm z^4$. At each of their four common points use $y=1$ and $U=x^4+s/2$. This is an étale coordinate at each root $r^4=-1$. Normalize the parameter by $a^8=(s^2-4)/4$ after an additional quadratic cover of the given contact-four germ, absorbing a unit in the local parameter. Thus $s=2$ at zero and the total equation here is exactly
$$
                    U^2-z^8+g_{t(a)}(w)-a^8=0 .
$$
Take the weighted blowup of this germ with weights $(4,1,1,1,1,1)$ on $(U,z,w,a)$. It is an algebraic local modification by weighted order ideals. The centers are distinct and the parameters are étale, so it may be done at all four points. In each chart where a weight-one coordinate is distinguished, divide the strict transform by the eighth power of that coordinate. The exceptional hypersurface is
$$
        E_r:\quad H^2-Z^8+g_{14}(W)-A^8=0
                   \quad\text{in }\mathbf P(4,1,1,1,1,1).
$$
It avoids the single weighted singular point. The derivatives and the smoothness of the second plane octic show that both $E_r$ and its section $D_r$ at $A=0$ are smooth. At $D_r$ the parameter is a product of the radial variable and the transverse $A$. At other exceptional points it is just a radial parameter up to a unit. Away from these charts the central fiber is smooth. Thus we get a regular total space with reduced simple normal crossings central fiber, consisting of a main component and four disjoint $E_r$ attached by the $D_r$. The point with only weight-four coordinate nonzero cannot occur, so no additional quotient chart is needed.

For the first curve itself drop $w$. The main components are the two smooth genus-three quartics and the four tails
$$
                 H_r:\quad H^2=Z^8+A^8\subset\mathbf P(4,1,1)
$$
are genus-three double covers with eight simple branch points. Each joins the two quartics at its two points over $A=0$. The graph has six vertices, eight edges and first Betti number three. This gives genus $6\cdot3+3=21$. It is important that the three graph directions are retained when analyzing monodromy before projection.

## The selected local system

Write $C_s$ and $C_t$ for the two plane octics. Under the [integral join on nearby smooth fibers](campaign61_strata_join.md#integral-conclusion-and-deforming-the-equations), the selected labels are $(i,j,2n,-n,-n,2n)$ modulo eight, $n$ odd, each triple summing to zero. This statement selects whole family symmetry spaces. Shifting both binary labels by four changes $n$ to $n+4$ on the second side and stays in the indicated set. For either first $z$-exponent $c=2,6$ the second curve gives two dimensions. Those are unchanged in the smooth second family.

On the first curve, rotation of $z$ by $\zeta_8$ interchanges the two main components and fixes the tails as sets. The square of this rotation acts trivially on the attachment graph. For exponents 2 and 6 there is therefore no graph summand. Concretely, cutting a smooth curve at the plumbing necks gives the cycles of the component normalizations, the neck circles modulo the vertex relations, and dual crossing paths indexed by graph cycles. The latter two spaces are dual to one another and the square of the rotation acts trivially on both. Projecting to eigenvalues $\pm i$ leaves exactly the cohomology on the normalizations.

On one main quartic the square rotates $z$ by $i$ and its $-1$ space has dimension two, by the quartic Fermat labels with last exponent two. The pair of main components consequently gives two dimensions for **each** of $c=2,6$. On a tail, $Z^{k-1}dZ/H$ for $k=1,2,3$ on $A=1$ and their conjugates give one dimension for each $c=2,6$. The entire first-curve multiplicity is $2+4=6$ per exponent. Tensoring with the second curve gives $8+16=24$. A simple positive circuit of the original smoothing rotates $Z$ by $\zeta_8^{-1}$ and $H$ by $-1$ in the scaled tail chart, up to reversing the transport convention. Its two selected eigenvalues are $\pm i$. The quartics remain fixed. This recovers the order-four local sector and explains why four circuits kill its monodromy.

There is an independent local bound directly on the fourfold. The local weighted Milnor algebra has basis with exponent labels $1$ in the square variable and $1,\ldots,7$ independently in the four degree-eight variables after deforming the smooth second octic to Fermat. This deformation preserves the second pair symmetries and has no critical point in the homogeneous projective leading part, so the character multiplicities persist. In the Fermat case this is also immediate from the product of the reduced homologies of the power fibers. Keeping the last four exponents $(2n,-n,-n,2n)$ leaves four dimensions at each point, with monodromy $-\zeta_8^{2n}$. Thus the sixteen directions are all nonunit-eigenvalue local directions in this projector. The comparison to the smooth join realization uses the selected projector throughout, without inferring the unit monodromy of the entire fourfold.

## The elliptic maps have opposite relative signs on the two levels

Use $c_s^4=s^2-4$, so $c_s=\kappa a^2$ with $\kappa^4=4$. The marked elliptic target
$$
             E_s^{\rm ell}:\quad Y^2=X(X^2+8c_s X+8(c_s^2+s))
$$
is smooth at $a=0$, with equation $Y^2=X^3+16X$. Use the corresponding smooth branch at $t=14$ on the second side and the marked isogeny $\psi$ of degree six. It extends over the disk by good reduction. Equivalently continue its finite kernel inside the étale six-torsion group and the identification of the quotient with the second family. The maps of curves to elliptic curves extend on the regular curve model. Indeed resolve indeterminacies at points and use constancy on exceptional rational trees, then descend by normality. The same argument applies to a morphism to the good second Jacobian.

Write $v=z^2/(xy)$, $W=x^4/y^4-y^4/x^4$, $Z_0=W/v^2$, and use
$$
 q_+=v+c_s/v,\qquad q_-=i(v-c_s/v),\qquad
 X=2(Z_0+q_\pm^2)-4c_s,\qquad Y=2q_\pm X .
$$
The two invariant differentials are $dq_\pm/Z_0$ by the [smooth formula](campaign61_strata_motion.md#a-signed-graph-calibration-via-one-fourier-coefficient). At a generic point of either main component, $q_+$ tends to $v$ and $q_-$ to $iv$. On the chart $A=1$ of a tail,
$$
 v=a^2 Z^2/x,\qquad W=2a^4 H+O(a^8),\qquad
 Z_0\to 2r^2 H/Z^4,\qquad
 q_+\to \kappa r/Z^2,\quad q_-\to -i\kappa r/Z^2 .
$$
Hence on holomorphic forms the second channel equals $+i$ times the first on the main quartics and $-i$ times the first on each tail. Treating the two signs as equal would make the two smooth orthogonal channels restrict in the same proportion everywhere, contradicting their orthogonality.

On a tail either map has degree two since its target coordinates recover $Z^2$ and $H$ on a dense open. The two main degrees are equal. Use the rotation $z\mapsto\zeta_8 z$. It swaps the two components and takes the limiting $q_+$ to $i q_+$ and $Z_0$ to its negative. This induces $(X,Y)\mapsto(-X,-iY)$, preserving the degree. The smooth degree 16 splits by pulling back a target point divisor to the regular surface and taking degrees on the reduced central curve, so each main degree is four.

## Which actual cycles reach the exceptional components?

The input surface terms $T_{ij}$ are the joins of the mixed pullbacks of
$$
                  [\operatorname{Graph}\psi]
                    -[E_s^{\rm ell}\times O_t]-6[O_s\times E_t^{\rm ell}] .
$$
We follow this entire signed divisor, including the two end corrections. A homomorphism of degree six and its marked graph are different from an unmarked equality of periods. Pullback is via the actual elliptic maps on both curve factors. Write $M_{ij,r}$ for the mixed divisor class on $H_r\times C_{14}$ after restriction. All three terms have geometric representatives using the limiting maps. The classes are mixed by the two degree corrections. We claim the restriction of the horizontal closure of $T_{ij}$ to $E_r$, modulo the hyperplane square, is the weighted join of $M_{ij,r}$.

In the affine first chart $y=1$ a joining line uses the first point and $w=\lambda w'$ with $[w']$ on $C_t$. After the modification the open $A=1$ uses $U=a^4H,z=aZ,\lambda=a\lambda'$. Thus it is exactly the affine line family over $H_r\setminus\{A=0\}$ and $C_{14}$ in the limit. The map from the line bundle is proper onto this chart over the incidence image, since the auxiliary curve direction lies in a projective variety. Pull the signed divisor up before pushing. Its components have no vertical component on the tail product because both limiting maps are nonconstant there. Specialization on this chart commutes with the proper pushforward, including the contracted zero sections. This proves equality on the chart. The omitted $D_r$ only contributes multiples of $h^2$ to $H^4(E_r)$ by localization. Indeed its $H^2$ is spanned rationally by the hyperplane via the finite quotient of the smooth ordinary octic obtained by $H=V^4$ and weak Lefschetz. This proves the claimed primitive comparison.

The weighted join here is the closure of the lines obtained by weighting $H$ by four and the other coordinates by one. Pull it back by $H=V^4$ to the ordinary smooth octic. The result is the ordinary join with the degree-four pullback of $M_{ij,r}$ on the first curve. This follows on the dense open of lines and with multiplicities by finite flat pullback. Both finite covers have degree four. Thus the product of two such weighted mixed joins is **minus eight** times the product on the curve pair.

For clarity, the ordinary join pairing in degree $d$ is $-d$ times the curve-product pairing. Blow up the disjoint two curve ends in the smooth fourfold. The strict joining divisor is the projective bundle on the curve pair. Its class is $d$ times the hyperplane less $d$ times each end exceptional divisor since the other form vanishes there to order $d$. It has degree $-d$ on a joining line. The push from the bundle of a pulled-back mixed class is the pullback of its original push to the fourfold. To check this, its pairings with the extra blowup summands vanish. Those summands arise on each exceptional divisor from a degree-two class on its curve or the tautological class. On the intersecting section over the curve pair both are combinations of factor classes since the normal bundle at each end is a sum of three copies of the hyperplane line. They pair trivially with mixed classes. Orthogonality to the exceptional summands and proper pushforward now give the assertion. Self-intersection of the divisor supplies the factor $-d$. This argument also proves injectivity of the weighted mixed join.

## The exact loss in the ordinary fiber

Use the [signed basis](campaign61_strata_motion.md#the-128-recipe-and-two-reductions) and take the integral input $8(p v_1+q v_2)$ for integers $p,q$. Four times this input is the sum of the $T_{ij}$ with coefficient matrix
$$
                   R=\begin{pmatrix}-p+q&p+q\\p+q&p-q\end{pmatrix}.
$$
Its determinant is $-2(p^2+q^2)$. The limiting mixed pullbacks for different second channels are orthogonal because the two differential lines on $C_{14}$ are orthogonal, as on the smooth marked family. For the two first channels on a single component their cross pairing with the same second channel also vanishes. The relative quarter-turn on the first elliptic $H^1$ has trace zero, and tracing the other slots contracts with a scalar by the isogeny and the degree of the second map. Explicitly the mixed graph gives a contraction by $\psi$, and the polarization adjoint composed with this isogeny is multiplication by six. Translation of a limiting map on the elliptic curve does not change $H^1$.

The mixed graph itself has square $-12$, by the two end corrections and the zero self-intersection of the elliptic graph. On a component with first degree $d_0$ the pulled-back square is $-12\cdot16d_0$. Since $\sum R_{ij}^2=4(p^2+q^2)$, the signed sum divided by four has square $-48d_0(p^2+q^2)$ on that curve pair. Consequently on **each** exceptional fourfold its primitive restriction has square
$$
                          768(p^2+q^2).
$$
The four contributions sum to $3072(p^2+q^2)$, half of the smooth square $6144(p^2+q^2)$. On the two main curve components the degrees $4,4$ give the other half under the join pairing. This last assertion measures the main summand in the normalization calculation of the limiting curve cohomology.

These exceptional measurements really are nearby-cycle tests. Primitive degree-four classes on $E_r$ restrict to zero on $D_r$ since $H^4(D_r)$ is the hyperplane line and pairing with its hyperplane tests exactly the ambient coefficient. They therefore have compactly supported lifts on $E_r\setminus D_r$. Represent the lifted tests on a compact subset of this smooth chart and transport to nearby fibers by submersion. Pairing with a class of the total space on the nearby fiber equals pairing with its restriction on $E_r$ by this same transport. All such tests contract into an arbitrarily small neighborhood of the original singular point. Any ordinary class on the contracted fiber, pulled to the regular model and then compared via specialization, restricts trivially to the positive degrees of $E_r$. Equivalently it vanishes on the local Milnor tests by local contractibility. Taking the primitive restriction itself as test gives the displayed strictly positive value for every nonzero marked combination. Thus **no nonzero combination of the two continuing directions comes from ordinary cohomology of the singular fourfold**, even after the order-four return becomes trivial. The four restrictions are compatible with gluing along the $D_r$ because the primitive terms restrict to zero there. This is a geometric reason to keep the extra components.

There is no new denominator for a **signed flat integral cycle on the modified family**. Use the actual smooth divided Poincaré construction from [LXI](campaign61_strata_join.md#a-relative-consequence-with-a-sharp-coefficient-bound) for $8(p v_1+q v_2)$. Restrict to the covered punctured curve and take the horizontal closures of its finitely many signed components in the regular projective model. Each is flat over the curve by torsion-freeness over the local discrete valuation ring. The resulting integral cycle on the regular total space gives an integral specialization on the central fiber with refined component restrictions. The compact tests just described show that its primitive exceptional restrictions agree rationally with the quarter-formula. Indeed closures with the same nearby Betti class pair equally with every such test. This proves sufficiency without dividing an integral cycle on a singular fiber. Necessity of eight for a basis vector on a family retaining the original marked input follows already at a smooth fiber. We make no integral claim about selecting the primitive summand separately or identifying the two signed formulas in Chow.

