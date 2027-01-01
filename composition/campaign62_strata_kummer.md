# One fixed smooth Kummer fiber for every multiple

[New comparisons](campaign62_strata.md) · [Prediction](campaign62_strata_forecast.md) · [Marked strip, normalization and bounds](campaign61_collapse_kummer.md)

The earlier calculation could choose a rational complex parameter after a nonzero multiplier was disclosed. We now specify **one** parameter before any multiplier, using a monotone inverse of an actual geometric measurement. The value is computable by interval bisection. We make no algebraicity claim for this parameter.

Take the same resolved family $\operatorname{Km}(E_a\times E_a)$, $E_a:w^2=x(x-1)(x-a)$, the same signed higher cycle in codimension two and level one, and the same negative-real cut normalization of the [native chain](campaign61_collapse_kummer.md#the-native-chain). Its degree-three twist-two regulator evaluated on the holomorphic two-form has raw scalar $-mI$ modulo the integral periods. The orientation, endpoint and exceptional caps in that calculation are retained. The change here is the choice of fiber and the ability to exclude the entire rational span of periods.

Use the upper arc $a=-e^{-i\theta}$, $d=|1+a|=2\sin(\theta/2)$ and $0<d\le d_*=2/\sqrt{1025}$. Write $\rho=e^{-i\theta/2}$. With the [flat elliptic periods](campaign61_collapse_kummer.md#period-normalization-and-an-effective-regular-part) $A,iC$, write
$$
 U+iV=\rho A^2,\qquad L=|A|^2,\qquad
 q(d)=-2\operatorname{Re}(\rho I)/U=
        K_d\,\frac{L+V}{U}.
$$
The [closed-period comparison](campaign61_collapse_kummer.md#separating-integral-periods-at-a-named-point) gives $2\operatorname{Re}(\rho w)/U\in\mathbb Z$ for every integral period $w$. The other factor is
$$
 K_d=\mathbb E\max(T,T'),\qquad
 0\le T,T'\le1\quad\text{independent with density proportional to}\quad
 H_d(t)=\frac{1}{\sqrt{1-t^2}\sqrt{(1-t^2)^2+d^2t^2}} .
$$

## The two independent readings both move strictly

For $d_2>d_1$ the likelihood ratio $H_{d_2}(t)/H_{d_1}(t)$ is strictly decreasing on the interior since $t/(1-t^2)$ increases. Normalizing gives a unique crossing of the densities. The distribution function is therefore strictly larger for $d_2$ on the whole open interval. Integrating one minus its square shows $K_d$ decreases strictly. It tends to one as $d$ tends to zero by concentration of the normalized mass at the right endpoint, as also seen in the earlier bound.

For the other factor put $\phi=\arg(\rho A^2)$. Along this arc $\overline A=\rho C$, so $e^{i\phi}=A/C$. The two functions are independent solutions of the Legendre period equation
$$
 a(1-a)y''+(1-2a)y'-y/4=0 .
$$
Independence follows directly from $A(-1)=C(-1)>0$ and $(C^2-A^2)'(-1)=4\pi$ in the earlier calculation. Their Wronskian is a nonzero constant divided by $a(1-a)$. Since $C$ has no zero on the arc, $A/C$ has nowhere zero derivative. In particular $\phi$ moves with a fixed sign, negative since $-\theta/2<\phi<0$ and $\phi(0)=0$. Thus
$$
 \frac{L+V}{U}=\frac{1+\sin\phi}{\cos\phi}
                  =\tan(\pi/4+\phi/2)
$$
decreases strictly from one. Both readings are positive and continuous throughout the chosen interval. This proves strict decrease for their product.

## Choosing the parameter before the multiplier

Write $D=2^{17}$. At $d_*$ the [explicit endpoint bound](campaign61_collapse_kummer.md#separating-integral-periods-at-a-named-point) gives $q(d_*)<1-1/25000$. Consequently there is a unique $d_\circ\in(0,d_*)$ with
$$
          q(d_\circ)=1-\sqrt2/D,\qquad
          a_\circ=-1+d_\circ^2/2+i d_\circ\sqrt{1-d_\circ^2/4}.
$$
This specifies a single smooth fiber. Both positive-density integrals and the elliptic periods are computable at positive rational arguments in their domains. The substitution $t=\sin u$ removes the square-root endpoint for $H_d$. Use the analogous sine-square substitution on the Legendre intervals. Bound the continuous integrands with rational interval enclosures on successively finer partitions, splitting at $T=T'$ for the maximum. To avoid any need to decide equality at a bisection point, dovetail two interior trisection comparisons. At least one must eventually give a strict certified comparison and shortens the bracket by a factor at most $2/3$.

The irrational normalized projection excludes every rational period combination at this parameter. More quantitatively for $m\ge1$ let $n$ be the nearest integer to $m\sqrt2/D$. Then
$$
 \left|m\sqrt2/D-n\right|
   =\frac{|2m^2-D^2n^2|}{D(m\sqrt2+Dn)}
   \ \ge\ \frac{1}{D^2m}
$$
since the numerator is a positive integer in absolute value and $Dn\le m\sqrt2+D/2$. This gives a certified separation threshold from every integral period for the $m$-fold reading on this **same** parameter. A nonzero raw higher-cycle coefficient remains nontorsion in this holomorphic quotient. A torsion Deligne class would give a torsion holomorphic reading, hence is excluded for the named lift. The conclusion uses the inherited marked higher cycle and period convention. It makes no claim of a nonzero projection to the real regulator.

In reverse a disclosed multiplier gives a precision budget. If an unknown value is promised to be either the marked multiple or a period, two measurements with individual errors less than $1/(2D^2|m|)$ in the indicated units suffice to separate them when the frame is supplied. The price is not uniform as the allowed multiplier grows. The previous algebraic point $-(1-i/32)/(1+i/32)$ retains its earlier single-multiple exclusion. This proof gives no irrationality conclusion at that algebraic point.

