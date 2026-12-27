# Campaign LIV · A ramified change can erase, preserve or expose the obstruction

[New recurring line](campaign54_plan.md#singular-arithmetic-geometry-and-rdic-descent) · [Conductor square and original obstruction](campaign54_pinch.md) · [The completed Abel map](campaign54_abel.md) · [Tests](../test_composition54_ramified.py)

**On the square elliptic curve the order-two obstruction disappears after a suitable genus-two double cover.** Translating exactly that cover so the fibre over the origin doubles makes the obstruction return. In this example the line class itself fails. A second genus-two example passes the line test and fails solely on the derivative. There is also a family where the line identification has minimum map degree 14 but enforcing the two boundary values has arbitrarily large finite minimum degree.

These are deductions for the specified ordinary geometric family over $\mathbb C$. The degree cost below measures a morphism to the elliptic curve, without any assigned operational price for evaluating it. The inverse determinant continues to descend throughout. No result here uses a synthetic cycle comparison.

## The test and what has to be retained

Write $\theta=\mathcal O_E(O)$, with the fibre at $O$ fixed, and $\mathcal P(x,y)=\theta(x-y)/(\theta(x)\theta(y))$ with constant factors normalized. A quotient of lines denotes tensoring by the dual. For a finite nonconstant parameter map $p:C'\to E$ on a smooth connected projective curve, let $D=p^{-1}(O)$ **as a divisor**. By the [twist calculation](campaign54_pinch.md#reducing-all-possible-twists-to-one-equation), matching the two families requires a morphism $a:C'\to E$ and a nowhere-zero section of
$$
 \mathcal R(p,a)=\mathcal P(p,a)/\theta(p)=\theta(a)/\theta(a+p)
$$
whose restriction in the canonical frame on $D$ is a common nonzero constant. The second equality uses symmetry and the biextension identity. The frame agrees with the ratio of identical lines at $p=O$, including where $a=O$. Conversely a successful section supplies the full identification. In particular one may take the parameter line $\mathcal P(l,a)$ on the normalization chart and the corresponding twist on the boundary chart, using the section and the equality at $x=O$ to match the two branches. The relative degree in $l$ has to be zero since a fixed multiple of a nonconstant $p$ cannot vanish identically. Thus all twists are included.

We test, in order, equality of degrees, triviality of the line, then the class of its section in
$$
              \Gamma(D,\mathcal O_D^\times)/\mathbb C^\times .
$$
A single scalar can only change a representative. For two distinct points the class is their value ratio. At $2R$ with uniformizer $v$ it is the logarithmic derivative, because $a(1+bv)\bmod v^2$ leaves $b$ after division by $a$. The starting obstruction has order dividing two by the twist $a=-p$ for the **square** of the discrepancy, using $\mathcal P(p,-p)=\theta(p)^2$ in rigidified lines. After any base change failure for the first power therefore means order two.

## Three explicit maps on one genus-two curve

[Symbolic check](fiftyfour/ramified.py) · [Results](../artifacts/campaign54/ramified.json)

Take $d\ne0,-4$ and the smooth projective model
$$
 C'_d:\ y^2=z^6+(d+2)z^3+1,\qquad
 E_d:\ V^2=g(U)=(1-3U)^2+dU^3 .
$$
Use the point at infinity of the cubic as $O$. The sextic has six distinct roots by its quadratic in $z^3$, hence genus two. The cubic discriminant is $-27d(d+4)$. Let $\omega$ be a primitive cube root of unity, $\eta=\omega-\omega^2$, and define
$$
 p_0(z,y)=\left(\frac z{(1+z)^2},\frac y{(1+z)^3}\right),\qquad
 p_j(z,y)=p_0(\omega^j z,y).
$$
Direct substitution proves the equations. The involution $(z,y)\mapsto(1/z,y/z^3)$ fixes $p_0$ and its generic fibre consists of these two points. The fixed points are $(1,\pm\sqrt{d+4})$ with images $(1/4,\pm\sqrt{d+4}/8)$. At $-1$ the involution swaps the two points. Each $p_j$ is odd for the hyperelliptic involution. Collinearity of the three images gives
$$
           p_0+p_1+p_2=O .
$$
One can check the determinant of their three rows $(1,U,V)$ on the dense open where all three are finite by reducing the numerator modulo $\omega^2+\omega+1$. The relation extends over the whole curve.

The corresponding pullbacks on Jacobians have Gram matrix
$$
          (p_{i*}p_j^*)_{i,j=0,1}
                =\begin{pmatrix}2&-1\\-1&2\end{pmatrix}.
$$
The diagonal is the cover degree. On a $p_0$ fibre the two $p_1$ values are $p_1$ and $p_2$ with sum $-p_0$, proving the cross term on differences, and duality gives its transpose. Thus $(p_0^*,p_1^*)$ from $E_d^2$ to the Jacobian is an isogeny. It has degree three, since composing with its dual gives the displayed matrix of degree nine (integer Smith factors 1 and 3). The kernel is exactly
$$
       \{(T,-T): T\in K\},\qquad K=\{O,(0,1),(0,-1)\}.
$$
Indeed $p_0,p_1$ have identical fibres over each of $(0,\pm1)$ at $z=0,\infty$ with the corresponding sign. Their origin fibres are linearly equivalent hyperelliptic fibres. Both stated points are flexes by $g(U)-(1-3U)^2=dU^3$. These give three distinct kernel points, all there can be.

### A split fibre that works, including the square lattice

Take $p=p_0$, $a=p_1$. Then $\mathcal R_0=\mathcal R(p_0,p_1)=\theta(p_1)/\theta(-p_2)$. The ratio of canonical theta sections has divisor cut by
$$
                  H(z)=\frac{z+\omega^2}{z+\omega}.
$$
The two zeros and two poles are the required hyperelliptic fibres. Divide that ratio by $H$ to trivialize $\mathcal R_0$. On $D$ the numerator and denominator theta values agree and are nonzero. Both points have $z=-1$, and $H(-1)=1+\omega$ is a common nonzero scalar. This is a genuine identification. The parameter maps $a$ and $a+p$ both have degree two, the smallest nonconstant degree on a genus-two curve.

In coordinates $X=dU+3,\ W=dV$ the cubic is
$$
              W^2=X^3+(-6d-27)X+(d^2+18d+54).
$$
At $d=-9+3\sqrt3$ the constant vanishes. Scaling over $\mathbb C$ gives the square curve $y^2=x^3-x$ in the forecast. This ramified cover kills the obstruction which [persists on every étale cover](campaign54_pinch.md#why-an-isogeny-of-the-moving-base-cannot-fix-this).

### The same cover translated to a doubled fibre

Keep that $d$ and take $p=p_0-t$ at either branch value $t$. Equality of degrees still holds for $a=p_1$. Yet **no** $a$ makes the line trivial.

In fact the following argument works for every nontorsion $t$ in this family when the endomorphism trace lattice is even. By a constant translation write $a=h+b$ with $h$ odd for the hyperelliptic involution. Base it at a Weierstrass point and use its action by $-1$ on the Jacobian. Assuming the degree test, $\mathcal R(p_0,h)$ belongs to $\operatorname{Pic}^0(C'_d)$ and is invariant under that involution, so is two-torsion. Expanding $\mathcal R(p_0-t,h+b)$ modulo $p_0^*\operatorname{Pic}^0(E_d)$ leaves
$$
                  \mathcal R(p_0,h)\otimes h^*\mathcal P(t,-)^{-1}.
$$
Push forward by $q=p_0+2p_1$. The Gram calculation gives $q_*p_0^*=0$ and $q_*p_1^*=3$. Triviality would force $(q_*h^*)(t)$ to be two-torsion. A nonzero endomorphism has finite kernel. Hence $q_*h^*=0$ for nontorsion $t$. The isogeny above now puts a nonzero integer multiple of $h$ in the span of $p_0$ alone, up to translation. Thus $h(\sigma P)-h(P)$ is constant torsion for the deck involution $\sigma$ of $p_0$. A fixed point makes it zero, so $h$ itself factors through $p_0$. The degree equation would then require an elliptic endomorphism of trace $-1$, impossible on the square lattice.

For our two branch values the $X$ coordinate is $3(1+\sqrt3)/4$. Normalize $v(2)=1$ in the quadratic field at 2. Since $\sqrt3+1$ and $\sqrt3-1$ have positive valuation, differ by two and have product two, each has valuation $1/2$. Consequently $v(X)=-3/2$. With $A=-6d-27$ a unit, duplication gives $(X^2-A)^2/(4X(X^2+A))$ of valuation $v(X)-2$ whenever $v(X)<0$. The sequence of valuations cannot repeat, proving nontorsion. This obstruction already holds on the unrigidified line. The next example is needed to test the first derivative.
## The least degree for a translated cover without complex multiplication

Assume now $\operatorname{End}(E_d)=\mathbb Z$. Let $p=p_0-t$. Every map to $E_d$ has the form $r p_0+m p_1+b$ with $r,m$ integers and $b$ constant. Indeed the isogeny gives rational coefficients on Jacobians. The integral degree pairing on morphisms modulo constants is the integer endomorphism given by push-pull. The sublattice above has determinant three. The square of any enlargement index divides three, forcing index one.

The degree is $2(r^2-rm+m^2)$. Matching the degrees of $a$ and $a+p$ forces $m=2r+1$, an odd integer. With $c=b-(r+1)t$, expansion by the biextension identity gives, up to fixed scalar lines,
$$
 \mathcal R(p,a)=\mathcal R_0^m\otimes\mathcal P(p_0,c)\otimes
                                      \mathcal P(p_1,mt)^{-1}.
$$
Use the kernel calculation. This line is trivial exactly when $c=mt\in K$. Thus the first two tests pass together iff $t$ has finite odd order. Let $m_0$ be the order of its class in $E_d/K$ in this case. All solutions have
$$
          a_m=\frac{m-1}{2}p_0+m p_1+\frac{3m+1}{2}t,\qquad
          m\text{ an odd multiple of }m_0 .
$$
A choice of nowhere-zero section of $\mathcal R(p,a_{m_0})$ leaves a well-defined class $\delta$ in the units of $D$ modulo constants. For odd $k$ one has $a_{km}=k a_m+(k-1)p/2$. Hence $\mathcal R(p,a_{km})=\mathcal R(p,a_m)^k$ compatibly with the frames on $D$, using $\mathcal P(p,p)=\theta(p)^{-2}$. These identities are rigidified at zero and the restriction uses the map $p|_D=O$ scheme-theoretically.

It follows that a full identification exists iff $\delta$ has finite odd order $L$. In that case the minimum degrees are
$$
 \boxed{d_{\rm line}=(3m_0^2+1)/2,\qquad
        d_{\rm full}=(3m_0^2 L^2+1)/2 .}
$$
This is also constructive. Take $m=m_0 L$ and raise the first trivialization to its $L$-th power. On a doubled fibre the only finite-order class is zero in the additive coordinate.

## Nine translations, including a failure detectable only on the double point

[First jets](fiftyfour/jetobstruction.py) · [Both signs](../artifacts/campaign54/jetobstruction.json) · [Flex calculation](fiftyfour/flexgluing.py) · [Price table](../artifacts/campaign54/flexgluing.json)

Take $d=-112$. The $j$ invariant is $9938375/21952$, which gives $\operatorname{End}(E_d)=\mathbb Z$ by [integrality of CM invariants](https://ocw.mit.edu/courses/18-783-elliptic-curves-fall-2025/mit18_783_f25_lec19.pdf#page=1). Here are all nine three-torsion translations of $p_0$. An impossible entry means no twist works at any degree.

| $t$ | Count | Minimum degree for the line | Minimum with the full fibre | What is measured |
|---|---:|---:|---:|---|
| $O$ | 1 | 2 | 2 | Common scalar |
| $(0,\pm1)$ | 2 | 2 | 14 | A primitive cube root |
| $7U^2+U+1=0$ | 4 | 14 | Impossible | A ratio off the unit circle |
| $U=1/4$ | 2 | 14 | Impossible | Nonzero first derivative |

For $t=(0,\pm1)$ take $m=1$. The maps $a=p_1-t$ and $a+p=-p_2+t$ both vanish exactly on $D$. Their theta sections give a nowhere-zero ratio. To compare in the canonical frame where both sections vanish, compare their first slopes. Near $z=0$, $dp_1/dp_0=\omega$. At infinity the ratio is $\omega^2$. Thus the two values are $\omega/(1+\omega)$ and $\omega^2/(1+\omega^2)$ up to a common scalar. Their ratio is $\omega$. Three powers suffice and one cannot.

For any other finite flex $t=(u,\beta)$ the equation is
$$
 4g(u)(9+3du)-g'(u)^2
    =3du(du^3+12u^2-12u+4)=0 .
$$
This equates the quadratic coefficient of the tangent squared with that of the cubic at the contact. At $d=-112$ its remaining roots satisfy $(4u-1)(7u^2+u+1)=0$. Write $\lambda=g'(u)/(2\beta)$ and
$$
                  L(U,V)=V+\beta+\lambda(U-u).
$$
This function has divisor $3(-t)-3O$ since the tangent at $-t$ has triple contact. Now $m_0=3$, $a_3=p_0+3p_1+2t$, and a representative of the residual class is
$$
                 W=\frac{1}{L(p_1)\,H(z)^3}\bigg|_D . \tag{1}
$$
Indeed, the nowhere-zero section of $\mathcal R_0$ was obtained by dividing the theta ratio by $H$. On $D$ that ratio is the meromorphic section of $\theta(p_1)/\theta(p_1+t)$. Cubing gives the canonical section of a line from $E_d$ with divisor $3O-3(-t)$ in the $p_1$ variable. In a constant frame its value is a scalar times $1/L$. The other factor from $\mathcal P(p_1,3t)$ is already trivial. This argument uses $p_0=t$ on all of $D$. None of these evaluations encounters a zero or pole here. An origin of $p_1$ or $p_2$ in $D$ would give $u=1$, excluded since $d=-4$ would follow.

### The infinitesimal test

At $u=1/4$ put $B=\pm\sqrt{-108}$ and $R=(1,B)$. Then $t=(1/4,B/8)$, $p_1(R)=(1,-B)$, $\lambda=5B/6$ and $L(p_1(R))=-B/4$. The local parameter is $v=z-1$ and $D$ has ring $\mathbb C[v]/(v^2)$ here. Substitute $y=B(1+3v/2)$ and differentiate with respect to $z$ to obtain
$$
 (\log H)'=\eta,\qquad
 (\log L(p_1))'=-8\eta/3,\qquad
 \boxed{(\log W)'=-\eta/3\ne0}.
$$
These are logarithmic derivatives of units, independent of any logarithm branch. The [checker](fiftyfour/jetobstruction.py) also clears the entire denominator in (1) and takes the polynomial remainder modulo $v^2$ for both signs. The value at $R$ can always be scaled to one. The derivative cannot be scaled away or killed by any nonzero odd multiple. This is a failure of descent **only on the nonreduced overlap**, with the underlying global line already trivial.

### Split pairs and an unbounded price of scalar agreement

For $u\ne0$ on the flex locus write
$$
 d=-4(3u^2-3u+1)/u^3,\quad
 \beta=\eta(u-1),\quad \lambda=\eta(3u-2)/u .
$$
Use either sign by reversing $\eta$ as necessary. For $u\ne1/4$ the two values of $z$ are reciprocal. If $\rho$ is their value ratio in (1), then
$$
                     \rho+\rho^{-1}=\frac{2u^2+8u-1}{(1-u)^2}. \tag{2}
$$
For verification substitute $y=(1+z)^3\beta$, $u=z/(1+z)^2$. Up to inversion the ratio reduces to
$$
  -\frac{\omega z^2-\omega+z^2+2z}{\omega z^2-\omega-2z-1}
$$
using $\omega^2+\omega+1=0$. Reversing the sign of $\beta$ reverses both $y$ and the tangent expression and leaves the ratio unchanged. At the two roots of $7u^2+u+1$ the right side $T$ of (2) satisfies $T^2+5T+7=0$. It is nonreal, which rules out even unit modulus. This completes the table.

At $u=-2$ one gets $d=19/2$, $j=-89915392/6859$ and $T=-1$. Thus $\rho$ has order three. The least degree jumps from **14 to 122**. The first permitted $|m|$ grows from 3 to 9.

There are examples with **unbounded finite price**. Take $L=11^k$, $k\ge1$, set $T=\zeta_L+\zeta_L^{-1}$ for a primitive root and solve
$$
          F(u)=T(1-u)^2-(2u^2+8u-1)=0 .
$$
We show that at least one root gives a curve without complex multiplication. Write $D_0=3u^2-3u+1$. The identities used are
$$
 \operatorname{Res}_u(F,D_0)=T^2+5T+175,\qquad
 j=\frac{27u^3(3u-2)^3(3u^2-6u+4)^3}{(u-1)^3D_0^3}.
$$
Every conjugate of the resultant is at least 169, so a prime ideal divides it. Its residue characteristic is neither 2, 3 nor 11. In characteristic two the equation for $T$ would imply $\zeta_L^4+\zeta_L^3+\zeta_L^2+\zeta_L+1=0$. In characteristic three it would give $(T+1)^2=0$ and then $\zeta_L=1$. Both contradict preservation of order prime to the characteristic, by separability of the roots of $X^L-1$. At 11 one would have $T=2$, but the resultant becomes 189, nonzero there.

Thus $T-2$ is a unit at that prime. In a splitting field one root $u$ integral there must satisfy $D_0(u)=0$ in the residue field. At it $u,u-1,3u-2$ and $3u^2-6u+4$ are all units by substitution. The displayed $j$ has a pole and cannot be a CM invariant. The root gives a smooth member since $u=0,1,1/4$ and $D_0(u)=0$ in characteristic zero are excluded by (2), the nonzero resultant and the order of $\zeta_L$. For this member $\rho$ has order $L$, and the exact costs are
$$
                       14,\qquad (27L^2+1)/2 .
$$
The first two full costs are 1,634 and 197,654. Only the matching requirement has changed between the two costs on each fixed member. The local geometric lengths and the existence of an ordinary identification do not bound this excess.

## Boundaries of the result

The all-translation criterion uses the indicated dihedral genus-two family and $\operatorname{End}(E_d)=\mathbb Z$. The square member uses separate arguments for the origin and nontorsion translations. The [original order-one hexagonal example](campaign54_pinch.md#exact-order) still pulls back to every cover. A degree cost for a twist on the changed parameter, a wire dimension and the order of the line discrepancy are three different invariants. Even the unbounded degree examples have discrepancy of order dividing two before the change of parameter.
