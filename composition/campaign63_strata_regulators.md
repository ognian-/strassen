# Two physical scrolls, one global identification

[Study](campaign63_strata.md) · [The pilot](campaign62_atc_context.md#2-a-hodge-detector-for-local-identifications-which-do-not-glue) · [The other realization by a graph](campaign63_strata_seven.md) · [Checks](sixtythree/strata.py)

Use the actual cycles on the smooth degree-33 fourfold $X$, over the [common defining field](campaign61_scroll_descent_geometry.md) $L=\mathbf Q(\xi_{33},b_0)$ of degree 120. As in the [integral and rational calibration](campaign61_scroll_lattice.md#the-arithmetic-cost-of-one-missing-family), use pullback by $\tau=\tau_0^7$ and put
$$
     A=T_+-891H^2,\qquad B=(\tau^2)^*A.
$$
Use a fixed linear section for the ambient correction. The Gram entry at separation two is zero, the diagonal is $D=4\cdot33^4=4743684$. Hence coefficients in the two-dimensional summand can be read by the actual intersection operations with $A/D,B/D$. This division matters for integral data.

## Two cycles and their exact contractions

In $CH^3(X,1)_{\mathbf Q}$ take
$$
                  e=A\{5\}+B\{7\},\qquad f=A\{35\}.
$$
Each term is the exterior product of the specified codimension-two cycle with a constant unit of the field. In the cubical model this is its product with that point of the punctured line. Use the additive notation for unit symbols. For any rational codimension-two cycle $C$, intersect on $X$ and push to the field. The projection formula gives the following identities already in $CH^1(L,1)_{\mathbf Q}=L^\times\otimes\mathbf Q$.
$$
 \begin{array}{c|cc}
     &e&f\\\hline
   A/D&\{5\}&\{35\}\\
   B/D&\{7\}&0\\
   (A+B)/D&\{35\}&\{35\}\\
   C &(C\cdot A)\{5\}+(C\cdot B)\{7\}&(C\cdot A)\{35\}
 \end{array}
$$
In particular the sum detector misses the difference even before realization. The unsplit $T_+$ still gives the first row multiplied by $D$ because both classes are primitive.

Write $\kappa$ for the $\ell$-adic Kummer map normalized so a uniformizer has residue $+1$ at a place away from $\ell$. On the Tate plane $V=\mathbf Q_\ell(1)^2\subset H^4(\bar X,\mathbf Q_\ell(3))$ use the inclusion $j$ given by $A,B$ and the retraction $\pi$ given by the displayed duals. Then
$$
        \pi_*\mathrm{AJ}_\ell(e)=(\kappa 5,\kappa 7),\qquad
        \pi_*\mathrm{AJ}_\ell(f)=(\kappa 35,0).
$$
Applying $j_*$ returns the entire classes in degree-one Galois cohomology. Indeed the ordinary classes of the constant symbols vanish geometrically and have first edge the Kummer class. Cupping with the cycles gives these formulas by multiplicativity of the Hochschild–Serre filtration. For the realization conventions see [Cisinski–Déglise, Étale motives, Theorem 7.2.24 and Remark 7.2.25](https://deglise.perso.math.cnrs.fr/docs/2014/DMet.pdf#page=98). Equivalently one can take compatible Kummer cocycles of the constant symbols, multiply them by the geometric cycle classes and apply the trace. In the Hodge realization with Tate lattice $2\pi i\mathbf Q$, the two rows are $\log5,\log7$ or $\log35,0$. The irrationality of $\log5/\log7$ follows by unique factorization.

Globally the two Kummer inputs are independent by their valuations at places over 5 and 7. This uses the Kummer group of the field and the valuation component at either prime, including when its residue characteristic equals $\ell$. Thus the least coefficient subobjects, inside the supplied Tate plane, have ranks **two and one**. For a common family containing both the least support is the plane. In general with this same physical basis and arbitrary further independent cycle axes, on inputs built from rational primes take the valuation columns at one place per prime and divide by the ramification index. The span of these columns is exactly the least coefficient subspace. A linear quotient kills the extension precisely when it kills every column. For several classes concatenate their lists. This is the split computation of the support condition in [XVI.A, “The smallest supporting coefficient”](https://github.com/openai/math/blob/c2ab1aacf3956511db957253dc2a81f987ce529a/preprints/The-arithmetic-tensor-curve-December-30-2026/XVI.A/paper.tex). It needs no global assertion about the arithmetic tensor curve.

## The omitted coefficient places change the answer

Use one fixed $\ell$. At a finite place away from $\ell$, rational local Kummer sees only valuation. The unit group has an open pro-residue-characteristic subgroup and finite quotient, both giving zero after rational $\ell$-adic completion. Thus above 5 the two readings agree, above 7 an axis exchange identifies them, elsewhere both are zero. At these places the exchange is even an isometry of the scroll pairing.

At a place over $\ell$, restrict first to constants from $\mathbf Q_\ell$. This loses no information on the two rational numbers because restriction to a finite extension is injective by corestriction with rational coefficients. Local rational Kummer on these constants has coordinates
$$
             x\longmapsto(\operatorname{ord}_\ell x,\ \log_\ell x),
             \qquad \log_\ell\ell=0.
$$
Here $\ell$-adic logarithm is taken after removing the finite unit torsion, using $1+4\mathbf Z_2$ for the series at two. This follows by the valuation decomposition and logarithm on an open subgroup of the units.

| Coefficient prime | Local coefficient ranks of $e,f$ | Can a local $\mathrm{GL}_2(\mathbf Q_\ell)$ identify the classes? |
|---|---|---|
| 5 | 2, 1 | No. The unit 7 and uniformizer 5 are independent. |
| 7 | 2, 1 | No. The unit 5 and uniformizer 7 are independent. |
| All other primes | 1, 1 | Yes. Both coefficient vectors are nonzero and multiply the same unit direction. |

In the last row put $u=\log_\ell 5,v=\log_\ell 7$. Both and their sum are nonzero, and $u/v\notin\mathbf Q$. Indeed a rational relation forces an integral power product $5^a7^b$ to be a root of unity, so both exponents vanish. One local change of frame with rows $(1,1)$ and $(v,-u)$ sends $(u,v)$ to $(u+v,0)$. **No rational-coordinate change does so** by the same irrationality. Even allowing $\ell$-adic coefficients while requiring an isometry fails, since the two squared lengths differ by $2Duv\ne0$. Thus for $\ell=13$ there are local linear identifications at *every* finite place but none simultaneously, and the coefficient place detects even the individual failure under rational or metric calibration.

This is visible with very little precision. For odd $\ell$ and an $\ell$-adic unit $x$ use $x^{\ell-1}$, whose distance from 1 has the same valuation as $\log_\ell x$. At 13, $(\log_{13}5,\log_{13}7,\log_{13}35)/13$ gives $(12,4,3)$ modulo 13. At five the unit 7 vanishes at the first such test, since $7^4-1=2400$ has valuation two. Dividing by $5^2$ reveals the leading digit four modulo five. At seven the unit 5 has logarithm of valuation one with leading digit one. These are normalized input coordinates after rational projection. A first digit of an unnormalized cycle contraction may be lost at primes dividing $D$.

**Decision date.** At the separated valuation detectors over 5 and 7, with the two axes returned unordered and $\ell$ distinct from both, the unresolved question is whether the nonzero entries occupy a common axis. One early bit fixing the relative permutation is necessary and sufficient on the two-model promise. A common labelled $A/D$ measurement above 7 suffices alone. If the receiver can choose the calibrated metric at thirteen first, the lengths already distinguish without any bit. Inferring the same price from unmarked local linear equivalence would erroneously discard that detector.

## Reversing the construction by residues

Use the [native octic higher Chow transport of Theory 321](file:///home/ogi-agent/poly_complex/poly_complex/theory321-hodge.md) as a starting point. On $X\times\mathbf G_m^2$ take
$$
             E=A\{x\}+B\{y\},\qquad F=A\{xy\}.
$$
At $x=0,\infty$ the localization rows are $A,-A$ for both, at $y=0,\infty$ they are $B,-B$ versus $A,-A$. Indeed the boundary of a unit symbol is its divisor and exterior product commutes with the proper pushes realizing the cycles. These are actual Chow classes on the remaining product with one free coordinate. Specialize that coordinate to 1 to get the original cycles back. In Betti cohomology the corresponding two circle integrals extract the two $d\log/(2\pi i)$ components. The **family** can have nonzero Betti class even though each constant-symbol specialization is homologically trivial. At $(1,1)$ both specialize to zero.

For a fixed closed $Z\subset X$, say the class is carried by $Z$ if it restricts to zero on its complement. Then $E$ is carried by $Z\times\mathbf G_m^2$ exactly when both $A$ and $B$ are carried by $Z$, and $F$ exactly when $A$ is. Necessity follows by taking the above boundaries on the complement, sufficiency by forming the products there. This is true separately in Chow and in ordinary Betti cohomology. It makes no claim that a single specialization recovers the closed carrier. Nor does it change the [unresolved section-degree tests](campaign62_scroll.md). In reverse an actual better common carrier would instantly give a better closed support for the variable cycle.

The same test applies to the [new integral obstruction on the sixfold pair](campaign63_strata_real.md). For an integral cycle on the product with $\mathbf G_m$ whose circle residue is the specified signed Betti product, the Chow boundary at zero is an integral cycle with that class over the original constant field. Conversely multiply a realized class by $\{x\}$. Thus the minimum multiplier is two over $\mathbf Q$ and one over $\mathbf Q(i)$ even after allowing arbitrary level-one cycles with this residue. This conclusion needs localization with integral coefficients and comparison on the chosen circle. Testing constant specializations alone would lose the obstruction.

## Three different prices, and a fourth weight

Here higher Chow **degree** means the second index $r$ in $CH^b(Y,r)$. Use the coefficient $H^{2b-r-1}(Y)(b)$ of the first edge, as in [XVI.A, “Using the same cycles in both directions”](https://github.com/openai/math/blob/c2ab1aacf3956511db957253dc2a81f987ce529a/preprints/The-arithmetic-tensor-curve-December-30-2026/XVI.A/paper.tex). Compare smooth sources, maps respecting the mixed Hodge realization and its weight filtration, and rational coefficients. For the split plane $V$ both directions already work in degree one, using the very same cycles $e,f$ and the maps $j,\pi$. Degree zero is impossible because the weights of this coefficient are at least $-r-1$ by the smooth-source weight bound. This excludes embedding or projecting onto any Tate line of weight $-2$ at degree zero. It is also impossible to push out a nonzero class supported in $V$ from this degree.

To test a change of **embedding cost** keep the classes and enlarge $V$ to $V'=V\oplus\mathbf Q(2)$, with zero component on the new line. With arbitrary maps and only the return identity on the required extensions, degree one still works in both directions, by ignoring the last slot. With an embedding of the whole coefficient or a surjection onto it, degree at least three is necessary by its weight $-4$. In this case one can realize that exact cost on a simple smooth product.

Use $Y=X\times\mathbf G_m^2$ and $CH^5(Y,3)$. Send $e,f$ to their products with $\{x\}\{y\}$ in that order. In the coefficient $H^6(Y)(5)$ place $V$ in the old two cycle axes times the two circle classes, and $\mathbf Q(2)$ in $H^6(X)(5)$ by a cube of a hyperplane. This is a split inclusion. Use the same intersection duals after extracting the ordered circle component, and pair the cube with the hyperplane divided by its top degree after restricting both variables to 1. Künneth shows the composite is the identity on **all** $V'$. By the product filtration the first edge of the new cycle is the old edge times the two geometric circle classes. It has zero component on the remaining slot. Taking the two ordered residues also recovers the original level-one cycle. This constructs both arrows with the same cycles and no general motivic splitting theorem. The same proof works on the [K3 square below](campaign63_strata_seven.md) using an ample divisor.

Finally, reusing one **fixed** cycle across the two requests depends on permitted output maps. In the two-axis plane the map $(a,b)\mapsto(a+b,0)$ sends the first regulator to the second, whereas no coefficient map sends the rank-one class back to the rank-two one. If each request requires the same return retraction and the fixed input, its answer cannot change. If a single ordinary cycle times one unit is required, it has coefficient rank at most one. These distinctions involve actual arrows and deadlines. None counts the number of irreducible supports or sets an arithmetic tensor curve tariff.
