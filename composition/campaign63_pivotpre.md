# LXIII · Two inputs installed before the second null line

[Forecast](campaign63_pivotforecast.md) · [The first-jet fibre](campaign62_pivotjet.md) · [Exact Gaussian-integer examples](sixtythree/pivotpre.py) · [Products and probes](../artifacts/campaign63/pivotpre.json)

Keep the known unit and symmetric bilinear metric of the complex octonions under unknown orthogonal transport fixing the unit. First buy the left plane and its first transverse jet at a pure null line $u$. Subsequently an arbitrary **different** pure null line $h$ is named. One may buy the position of its left plane or instead query the inverse transverse operator on preinstalled inputs. Here a paid operator query at $x$ returns $L_h x$ up to an unknown nonzero factor, with zero preserved. Only that vector is supplied. This is a declared operation on the inverse graph, potentially more expensive than reading a single entry of the direct derivative.

| Purchases after the first jet | Sharp worst requirement |
|---|---|
| Only operator probes, installed before naming $h$ | Two prepared, one visited if the name arrives before use |
| Only operator probes, purchased after naming $h$ | One |
| Position of the plane at $h$ purchased | No operator probe unless $L_u h=0$, then exactly one |
| Second line allowed to coincide with the first | No number of repetitions of that same first jet suffices |

The unexpected result is that on most intersecting planes the **position** of the second plane alone suffices. The obstruction is precisely incidence of its input with the first plane.

## What survives unknown speed and gain

At the first label $U=L_u$ has image equal to its kernel $V$. In any complementary chart the leading transverse graph map $K$ identifies $V$ with the quotient by $V$. Its inverse composed with quotient projection is $U$. A ramified local clock with unknown leading coefficient gives a nonzero scalar multiple at the first nonzero order, even after an unknown scalar gain. Normalize by $U1=u$, or choose the representative given by that image if only the line is named. Thus a common gain across the two probes is more information than we require. Ramification changes the date of the coefficient. It cannot be ignored if the truncation stops earlier.

Use the [line of products](campaign62_pivotjet.md#the-exact-fibre) compatible with this first measurement. Choose a complementary pure null $v$ with $\langle u,v\rangle=2$ and let $w$ satisfy $Uv=-2-2iw$. Write $H=\langle 1,u,v,w\rangle$ and $C=H^\perp$. On $C$, put $P=C\cap V$ and take $A=-L_v|_P/4$ for a reference product. Then $C=P\oplus AP$, $UA=I_P$. For the product at $c$ the moving plane is $A_cP=(A+cI)P$. These planes have pairwise zero intersection. On $C$,
\[
 L_v^{(c)}=-4A_c(I-A_cU),\qquad
 L_w^{(c)}=i(I-2A_cU).
\]
The product on $H$ remains fixed. Take the preinstalled inputs to be $v$ and a fixed $p\in C$ of nonzero norm. Decompose
\[
 h=\rho u+\tau v+\alpha w+\xi,\qquad
 p=p_0+Ap_1,\qquad \xi\in C,\quad p_0,p_1\in P.
\]
The two $p_i$ are independent since $\langle p,p\rangle=2\langle Ap_1,p_0\rangle$ and the pairing $\langle A-, -\rangle$ is skew.

* If $\tau\ne0$, visit $p$. Apply $U$ to the $C$ component of the result. Up to gain the answer is
\[
                   -4\tau p_0+(4\tau c-i\alpha)p_1 .
\]
The $p_0$ coordinate calibrates the $p_1$ coordinate and determines $c$.
* Otherwise visit $v$. Now $\xi\ne0$ by nullity and independence. The $C$ component of $L_h^{(c)}v$ is $-L_v^{(c)}\xi$. If nonzero, its projective point lies on exactly one $A_cP$. If zero, $\xi$ itself lies on exactly one $A_cP$. In either case recover $c$ from $z=(A+cI)Uz$ on the resulting nonzero vector $z$.

For necessity take any one preinstalled input with pure part $x$. Compare any two distinct products in the fibre. The difference of their left operators at $x$ is skew and kills $1,u,x$ by the known first operator, anticommutation and fixed quadratic form. If $x$ is dependent on $u$ the difference vanishes. Otherwise skew rank is even, giving at least four kernel dimensions, at least three pure. Choose a two-plane of the pure kernel disjoint from the line of $u$. It contains a nonzero null vector $h$ over the complex numbers. Both products give the **same calibrated answer** at $x$ on this second line by anticommutation. This excludes every one-input installation. If the role is not announced until after the readings, paying both queries always suffices and this obstruction makes two compulsory in the worst case.

## Which plane positions are enough?

For $\tau\ne0$ the Clifford relation $UL_h+L_hU=-4\tau I$ identifies $\operatorname{im}L_h$ with $V$ by $U$. The lift obtained by inverting that restriction is $D=-L_h|_V/(4\tau)$, so $L_h=-4\tau D(I-DU)$. Apply the preceding test.

Suppose $\tau=0$ and use one rival product as reference. Its competitor is the shear $F_s=I+2s(wu^\top-uw^\top)-2s^2uu^\top$, $c=is\ne0$, fixing $C$ pointwise. Write $T=L_h^{(c)}-L_h$. On $y\in C$ the $H$ component is $(F_s-I)(\xi y)$ and the $C$ component is $-2ic\alpha Uy$.

If $U\xi\ne0$, compare the two plane images by applying $L_h^{(c)}$ to $L_h(1+iw)$. Equivalently compare on the common input $1+iw$ by asking if $T(1+iw)$ is killed by $L_h$. The difference there is $-2cU\xi$. Its image by $L_h$ has $C$ component $-2ic\alpha U\xi$, excluding equality if $\alpha\ne0$. At $\alpha=0$, choose $y\in C$ such that $\langle \xi y,u\rangle=\langle y,U\xi\rangle\ne0$. Then $Ty$ lies in $\langle u,w\rangle$ with nonzero $w$ coefficient. Its product by $h$ has nonzero $C$ component because $\xi u=-U\xi$ and $\xi w=-i(\xi-2AU\xi)$ are independent. This excludes equality in the last case.

If $U\xi=0$, then $\alpha=0$ by nullity. The image of $T$ lies in $\langle u,\xi\rangle$. On $C$ the shear correction is a multiple of $u$, at $v$ it is $4c\xi$, and at $1,u,w$ it vanishes. Both $u,\xi$ are killed by $L_h$, so the planes agree on the entire fibre. This condition is equivalent to $Uh=0$. One more first-jet observation at $v$ recovers the product. This is an ordered continuation with a decision made **after** the base plane but **before** the next derivative.

The verifier uses the actual multiplication table, five transports and named probes both in and outside the exceptional plane. It checks equality of plane positions by a zero product of square-zero operators of half rank, and each controlled reading by all projective minors, retaining the zero case separately. All entries use Gaussian integers at heights where the real and imaginary integer computations are exact.

## Removing order as well as relative gain

In fact even an **unordered pair** of these two answers determines the product once $h$ arrives. Compare two distinct products, taking one as reference, so the relative change is a nonidentity shear $F_s$ above. The $H$ component of the $v$ answer is the fixed
\[
        \rho(-2-2iw)+\alpha wv .
\]
That of the $p$ answer is $\xi p$ or $F_s(\xi p)$ since $C C\subset H$ and $H C\subset C$ in the quaternionic splitting. If the two measurements were interchanged, these last two components would be proportional to the fixed one whenever it is nonzero. But $F_s$ is unipotent, with fixed space in $H$ equal to $\langle1,u\rangle$. This meets $\langle1+iw,wv\rangle$ only in zero since $wv=iv$. If the fixed component is zero then $\rho=\alpha=0$ and interchange forces $\xi p=0$, so $\xi=0$ by nonzero norm of $p$. Now $h$ is on the line of $v$. The $v$ answer vanishes and the $p$ answer does not, again precluding an interchange.

This saves the entire order bit even with independent projective gains. The [checker](sixtythree/pivotpre.py) tests the crossed pairings too.

There is also a second installation with a null operand. Take any $p\ne0$ in $P$. For $\tau\ne0$ its answer in $C$ is $-4\tau A_c p+i\alpha p$. This projective point fixes $c$ by the ratio of the two coefficients in $Ap,p$. The previous $v$ argument applies for $\tau=0$. In the interchange proof the only remaining case is $\rho=\alpha=0$ and $\xi p=0$. Both $C$ components then belong to $A_cP$. Interchange between different products forces both to vanish since these planes are disjoint away from zero. At $\tau\ne0$ this contradicts the displayed formula and at $\tau=0$ the two zero $v$ answers would put the same nonzero $\xi$ on two different planes. Thus even a **pair of null purchases** suffices.
