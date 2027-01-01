# A reduction which forgets half the pencil, and the missing Frobenius sections

[Study](campaign62_strata.md) · [Prediction](campaign62_strata_forecast.md) · [Six origins in characteristic zero](campaign61_strata_kummer.md) · [Actual Kummer graph](lvii_pilot/gln/k3graph.md) · [Checks](sixtytwo/strata.py)

Use the [two-field control](campaign61_strata_kummer.md#which-projections-the-counts-miss) at $a=2,p=5$. The count of the two K3 surfaces is 96 versus 56 over the ground field, then 1176 on both sides over the quadratic field. There is a geometric source of hidden information even on that second comparison. The old six sections reduce to **five points generating only two independent differences**. The missing rank two comes from a degree-five Frobenius. The resulting two blocks together still miss an index of four. We give the integral gluing and then return to the two distinct arithmetic markings.

## Use the graph before changing the marking

Retain the [two pencil changes](lvii_pilot/gln/k3graph.md#two-changes-of-pencil) from the Kummer surface $K$ to the surface $Y'$, with $\delta^2=-3$, $\zeta=(-1+\delta)/2$. The necessary cube root of $(a-1)/(a+1)=2$ is already 3. Here $c=2(a^2+1)/(a^2-1)=0$. Use either **nonzero** root of $F(Z)=Z^3-3Z$ and the indicated sign of $\delta$ in the second quartic step. Both are available over $\mathbf F_{25}$. This gives the graph isomorphism there, with the old sign on the two-form. The vanishing root is excluded from that recipe. Changing the origin on a smooth generic fiber translates points and cancels in their differences.

In this marking use $U=\delta h/2$ on $K$ where $h$ is rational over the ground field, while $U=Dy'/d^2$ is rational there on $Y'$. The intermediate pencil on $K$ is
$$
          Y_0^3-U^2 Z^3+3(U^2-1)ZW^2=0 .
$$
The point $(Z:Y_0:W)=(0:0:1)$ is a flex and is now our origin. Write $\Delta=U^2-1$ and $\kappa=1728$ reduced mod five. In these coordinates the generic fiber becomes
$$
      X=-12\Delta Y_0/Z,\qquad Y=72\Delta^2 W/Z,\qquad
      Y^2=X^3+\kappa U^2\Delta^3.
$$
This is also exactly short model (3) of the graph. Use that model on $Y'$ via its final change $x_2=\delta^2 LX',\ y_2=-\delta^3 LM$ in the notation there. The flex model and the old pointed model on $K$ may differ by translation and a short-model automorphism. For comparison fix the displayed flex coordinates and the indicated identification with the short model on $Y'$. These give an explicit alternative birational map using the graph through its first two pencils. It extends on the smooth K3 models by the same minimality argument.

Choose $s^2=3,\ \beta=72/s,\ \eta=72/\delta,\ \rho=-12$, so $\beta^2=\kappa,\ \eta^2=\rho^3=-\kappa$. Let $\zeta$ act by $X\mapsto\zeta X$. The two sections from the zero root coalesce at the flex. The other four from the old list are $\pm\zeta P,\pm\zeta^2 P$, where
$$
              P=(\rho\Delta,\ \beta\Delta^2).
$$
They and the origin generate $\mathcal O P$ with $\mathcal O=\mathbb Z[\zeta]$. Here $\mathcal O$ denotes the abstract Eisenstein ring acting by the displayed automorphism. A second section is
$$
              Q=(\rho U^4\Delta,\ \eta U\Delta^4).
$$
The fifth-power identity $\Delta^5=U^{10}-1$ verifies it. It is negated under $U\mapsto -U$, whereas $P$ is unchanged. This distinction is invisible to the limiting list of old points.

## Two quotients of one curve

Work over an algebraic closure. Trivialize the twist on the smooth genus-two curve
$$
       C:\quad v^2=r^6-1,\qquad U=r^3,\qquad
       x=X/(rv)^2,\quad y=Y/(rv)^3 .
$$
Its order-six generator $\tau:(r,v)\mapsto(\zeta r,-v)$ acts on the constant elliptic curve $E:y^2=x^3+\kappa$ by $\sigma:(x,y)\mapsto(\zeta x,-y)$. Sections over the geometric rational function field are precisely equivariant maps $C\to E$. They correspond bijectively to homomorphisms $b:J(C)\to E$ with $b\tau_*=\sigma b$. Indeed a map inducing such a homomorphism has constant equivariance error. Translating by a unique constant corrects it, since $1-\sigma=1+\zeta$ is a unit. The identity $1+\zeta+\zeta^2=0$ holds as endomorphisms, by the three collinear points with fixed $y$. This argument excludes torsion and also guarantees that the passage from homomorphisms to actual sections loses no sign.

On $C$ consider the two degree-two quotient maps
$$
        p=(\rho/r^2,\ \beta v/r^3),\qquad R=(\rho r^2,\ \eta v)
                         \quad\text{to }E .
$$
They are the quotients by $(r,v)\mapsto(-r,-v)$ and $(r,v)\mapsto(-r,v)$. The section $P$ gives $p$, while $Q$ gives $-\pi R$, where $\pi:(x,y)\mapsto(x^5,y^5)$ on $E$ since $\eta^5=-\eta$. The maps satisfy $p\tau=\sigma p$ and $R\tau=\bar\sigma R$, with the bar sending $\zeta$ to its inverse.

Write $\alpha=(p^*,R^*):E^2\to J(C)$ using divisors of degree zero. Its polarization adjoint is $(p_*,R_*)^t$. Each diagonal product is multiplication by two and both cross products vanish. Indeed the involution fixing one quotient acts as negation on the other. Thus $\alpha$ has degree four and its kernel lies in $E[2]^2$. The kernel can be read on the six Weierstrass points. If $T=(\rho\zeta^j,0)$ then $p^{-1}(T)$ is the same divisor as $R^{-1}(\pi T)$ since $r^6=1$ there and $5=-1\bmod3$. The preimages of the origins are respectively the points over zero and infinity, whose difference is principal by the function $r$. Consequently
$$
                       \ker\alpha=\{(T,\pi T): T\in E[2]\}.
$$
All four elements have been accounted for, including multiplicities since the kernel has order prime to five.

## The full group and heights

For a section take the two components of $b\alpha$. The first commutes with $\sigma$ and the second intertwines $\bar\sigma$ with $\sigma$. They have the form $(a,-b_0\pi)$ with $a,b_0\in\mathcal O$. Here are details of the integral assertion.

* A commuting endomorphism $f$ lies in $\mathcal O$. To see this rationally one can use the two-dimensional 2-adic Tate space, where the minimum polynomial of $\zeta$ is irreducible. Every commuting matrix is $A+B\zeta$ with 2-adic coefficients. The traces of $f$ and $\zeta f$ are integers, each given by $1+\deg g-\deg(1-g)$ for the indicated $g$ by the Weil pairing and the determinant-degree identity. The two trace equations have determinant $-3$, hence $A,B$ are rational. Faithfulness follows because a nonzero elliptic homomorphism has finite kernel. Integrality follows from the same trace and degree formula and the maximal order $\mathbb Z[\zeta]$.
* For the second component its differential must be zero since the two tangent eigenvalues are different in characteristic five. It factors through $\pi$ since functions with zero differential are fifth powers over the perfect ground field and $E$ is defined over $\mathbf F_5$. The remaining homomorphism commutes with $\sigma$ by $\pi\bar\sigma=\sigma\pi$, proving the claim.

The pair descends through $\alpha$ exactly if it kills the indicated kernel. On $E[2]$ we have $\pi^2=1$ and $\mathcal O/2$ acts faithfully since the order-three automorphism cycles the three nonzero points. Thus **the full geometric group**, expressed in its rational span, is
$$
          \left\{(aP+b_0Q)/2:\quad a,b_0\in\mathcal O,\quad
                                      a\equiv b_0\pmod{2\mathcal O}\right\}.
$$
Indeed $2b=(b\alpha)\alpha^\dagger$, so the displayed expression follows on actual sections by uniqueness of the constant correction. This constructs $H=(P+Q)/2$ using an algebraic quotient. There is no assumption of arbitrary halving in the section group. A basis over $\mathcal O$ is $P,H$, and the two separate blocks have index four. Rotating one factor of the gluing by $\zeta$ while holding the other fixed fails already on the three nonzero kernel points.

There is a particularly small representative on the original pencil. Choose $\delta=2s$ in characteristic five. Then $\beta=-s,\ \eta=2s$. The [low-degree search](campaign62_strata_forecast.md#after-reconstructing-the-integral-quotient) gives
$$
       H(U)=\big(U(U+1),\ sU(U+1)^2(U+3)\big).
$$
Indeed substitute in the short equation using $s^2=3$. For $\iota U=-U$ the chords from $H$ to $H^\iota$ and to $-H^\iota$ have slopes $3s$ and $s(U^3+2U)$ respectively. The short addition law gives
$$
                H+H^\iota=P,\qquad H-H^\iota=Q .
$$
These polynomial identities verify the answer independently of the search and exhibit the glue on both geometric quotients. In the reverse direction $H,H^\iota$ themselves form an integral $\mathcal O$-basis. Installing their sum and difference in place of the two sections loses exactly the two-torsion calibration. The [check](sixtytwo/strata.py) also tests both expressions at all 22 smooth finite base values over $\mathbf F_{25}$.

Normalize the squared height over a function field by twice the canonical height for the point at infinity. On the constant curve a map of degree $e$ has squared height $2e$, by pulling back the origin and composing with multiplication by integers. Divide by the base degree six here. The blocks have squared norms $2/3$ and $10/3$ on $P,Q$, and are orthogonal by the base involution. Multiplying by $a$ scales the squared norm by $a\bar a$ by elliptic degree. Thus the two separate Gram blocks have determinants $1/3$ and $25/3$. Adjoining the missing glue gives determinant $25/144$. This computation determines the lattice without assuming a Picard rank after reduction.

## Returning the two arithmetic markings

At five the three constants $s,\delta,\zeta$ conjugate to $-s,-\delta,\bar\zeta$. In the short equation with $U$ formally rational, both $P,Q$ change sign. The markings alter this test in different ways.

* On $K$ the base also changes by $U\mapsto -U$, while the flex coordinates use only $\Delta$ in their multipliers. Thus the action is $P\mapsto-P,\ Q\mapsto Q$ and coefficients conjugate.
* On $Y'$ the short $Y$-coordinate also changes sign through $\delta^3$ while the base stays fixed. Thus $P,Q$ are both fixed and coefficients conjugate.

Put $b=1+2\zeta$ in the Eisenstein ring, of norm three and congruent to one modulo two. The fixed lattice on $K$ has basis $bP,(bP+Q)/2$ with Gram determinant $5/3$. On $Y'$ it has basis $P,H$ with determinant $5/9$. Both have rank two. The two determinants separate markings that a fixed rank would conflate. Over the quadratic field both actions square to the identity and the geometric group is available. The [rotation tests and counts](campaign61_strata_kummer.md#which-projections-the-counts-miss) concern the two full surfaces. The section calculation uses this particular pencil, with no inference from equality of point counts to an integral identification over the smaller field.

Conversely, try to infer the extra directions by moving only the six origin labels of the old characteristic-zero instrument. Every difference after reduction stays in the first block, even with unlimited repetitions. On the full reduced pencil a second reading of odd parity in $U$ finds the missing rational block, but preserving its integral extension requires identifying the shared two-torsion. This is the same distinction between rational separation and an integral gluing instruction tested on the [moving sixfolds](campaign62_strata_gluing.md), here with an actual geometric descent through the common kernel.

