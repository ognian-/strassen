# LXI · Thirteen after two losses and the cost of nearly coincident products

[Forecast](sixtyone/displaced.md) · [Code](sixtyone/displacedthirteen.py) · [Products and obstructions](../artifacts/campaign61/displacedthirteen.json) · [Independent test](../test_composition61_displacedthirteen.py) · [Earlier four conics](campaign60_broken_conics.md)

Hold the seven identity products and test orders three, five and six with two announced erasures. The normalized requests include $AB,ADB$ at zero and the prescribed chamber turns $D+tE$ at $|t|=1/65536$. Here $D=(2c,-2,2,-2c)$ and $c=\cos(\pi/m)$.

* With Euclidean row error $10^{-3}$, **thirteen suffice if the decoder gain is free**, even with both new coefficient maxima bounded by eleven. Thirteen are necessary by deleting the two last purchases and using the four private coordinates.
* At gain 100, **fourteen suffice** under that same factor cap. Every thirteen-product candidate below fails even with the best permissible readout. The unrestricted price at error $10^{-3}$ still lies in 13–14.
* At gain 100 the general impossibility for thirteen now reaches **error $10^{-6}$**, including order three. The earlier uniform bound at five and six was $10^{-12}$. The improvement comes from multiplying functions on three actual points. No minimum gap between two points is assumed.

## A finite gain obstruction in the original experiment

In the first construction perturb the four $D$ response rows independently across the sixteen physical coordinates, with each perturbation of norm $0.0008$. Join them to the seven purchases. Restrict additional rank-one products to the resulting trial eleven-space by solving five bilinear equations in the two factors. Sample six products at a time and score the least singular value of the worst set of eleven survivors. This gave candidates near the four exact conics which nearly lose rank after certain erasures. The proof of the receipts uses only the stored rational factors. In particular it requires no exact intersection with that trial eleven-space.

| Order | Error upper at zero | Gain upper on 13 | Lower bound on the same list | Deleted addresses for the lower bound | Gain upper on 14 |
|---:|---:|---:|---:|---|---:|
| 3 | 0.000558 | 24,137 | 24,120.581 | 3, 7 | 90.750 |
| 5 | 0.000673 | 26,591 | 26,563.446 | 0, 6 | 43.144 |
| 6 | 0.000680 | 2,122 | 2,120.389 | 1, 4 | 53.920 |

Use the same decoder after reversing the chamber determinant sign. Ignoring the small rotated swap costs at most $8|t|$ by the [gallery norm estimate](campaign60_broken_conics.md#a-sharp-restriction-on-where-the-spares-live) and direct order-three slopes. This works at both signs of the tiny displacement. Conversely the aligned turns average to $D$ in every tested sign family. The [dual gain test](campaign61_displacedretained.md#a-certificate-against-optimistic-decoding) at zero therefore applies to the whole perturbed family with the same gain.

For thirteen, multiply each new integer factor by $11/10^{15}$. Readouts have denominator $2^{42}$, the products denominator $10^{30}$. The program uses arbitrary precision integers for every residual after all 78 pairs of deletions, enclosing each target at $2^{-34}$. For fourteen it takes the [order-three quartic directions](campaign60_turnprice.md#how-to-verify-the-witnesses), rounding the last coordinate of the left factor to $10^{-12}$ and recomputing the right minors. At five and six it takes the larger [quartic sections](campaign60_broken.md#escaping-the-eleven-dimensional-space). Normalize each new product row to the earlier integer-floor scale 120. Every entry lies below 121 in magnitude, so balancing the two factors gives the cap of eleven. The separate integer receipts over all 91 erasures bound the squared errors at zero by $10^{-12}$. Rounding is part of the list.

## A uniform lower bound independent of purchase scale

The next proof assumes arbitrary real purchases at any scale, gain 100, and error $\epsilon\le10^{-6}$. Work with $AB,ADB$, using the above averaging if necessary. Write $P$ for the old span and $B$ for the four $D$ rows as columns. Let $R$ be the four signed private entries in [the earlier proof](campaign60_broken_conics.md#even-unbounded-purchase-scales-do-not-remove-the-gap), so $RP=0$, $RB=2I$. Keep any four new purchases after two new erasures and write $T$ for their span. They contain the columns $B+E_0$ minus their old corrections, where $\|E_0\|\le 2\epsilon$ by the four residual bounds. These four columns projected by $R$ give $2I+RE_0$, so $T$ has dimension four. For every $v\in T,w\in P,\|w\|=1$ the same comparison as before gives

$$
 \|v-w\|\ \ge\ 1/204.
$$

Indeed the combination coefficients of $v$ have norm at most $\|v-w\|/(2-2\epsilon)$. Each old correction has norm at most 200, and $\|B\|<4$. Thus $\|v\|\le(404+2\epsilon)\|v-w\|/(2-2\epsilon)$.

Put $s=\sin(\pi/m),\ h=1-c,\ \beta=-c+is,\ \gamma=c+is$. Use the two complex matrices $Q=uv^\top,\ W=u\bar v^\top$ on a product $z=X\otimes Y$, where $u_i=X_{i0}+\beta X_{i1}$ and $v_j=Y_{0j}+\gamma Y_{1j}$. Both extend real-linearly. In this part $v$ denotes the complex factor. Write $Lz=(Q,W)$. Its norm and inverse norm have product at most $(1+c)/h<13.93$ and $\|L^{-1}\|\le1/(\sqrt2 h)<5.3$. This follows from the real changes on each factor, with singular values $\sqrt{1\pm c}$, and the final two complex products, which multiply Euclidean norms by $\sqrt2$ together. Also $\|Q\|\le\sqrt{2+2c^2}$ as an operator, by the two orthogonal real and imaginary rows on each block.

The [same substitution](campaign60_broken_conics.md#the-four-conics) works at all three orders. $QB=0$ and $Q(P)$ consists of

$$
 M(a,b,d)=
 \begin{pmatrix}a&a+(1-\gamma)b\\-a+(1+\beta)d&-a\end{pmatrix},
 \qquad
 \det M=h\{a(b-d)-2bd\}-is\,a(b+d).
$$

Write $\Pi$ for the perpendicular projection off this real three-space. On $T+P$ the exact identity

$$
 \Pi Q(z)=\Lambda z,\qquad
 \Lambda=\Pi Q E_0(2I+RE_0)^{-1}R
$$

holds. In particular $\|\Lambda z\|\le1.872\epsilon\,\|Rz\|$. The map $\Lambda$ may depend on the deletion. The following classification of an individual product does not.

### Four local charts

Normalize $\|Q(z)\|=1$, which costs no generality for a nonzero product. Then $\|z\|\le1/h<8$. Writing $Q=M+H$ by orthogonal projection gives $\|H\|<15\cdot10^{-6}$ and $|\det M|<16\cdot10^{-6}$ by the determinant derivative bound. Scale the largest absolute parameter of $M$ to one. The factor is at most 4.001 since $\|M\|\le2|a|+|b|+|d|$. Hence

$$
 |a(b+d)|<0.0008,\qquad |a(b-d)-2bd|<0.0032 .
$$

When $|a|\le0.1$ take $b=1$ or $d=1$. The other small parameter has magnitude below 0.055, so $|a|<0.00085$ and substitution bounds that other parameter by 0.0021. For $|a|>0.1$ we have $|b+d|<0.008$. If $|b|$ or $|d|$ is one, substituting gives $|a|\ge0.9864$. Scale $a$ to one. Now $|b+d|<0.00083$, and $|b(1+b)|<0.003$ by substitution. Thus $b$ is within 0.006 of zero or $-1$, with $d$ within 0.00683 of the corresponding opposite value.

This assigns each point uniquely to one of the centres $(1,-1,1),(0,0,1),(0,1,0),(1,0,0)$. For the two smaller centres the absolute matrix error in that chart is at most $2(0.00085)+0.0021+0.000062$ against norm $\sqrt{2h}>0.517$. On the larger two it is at most $0.006+0.00683+0.000062$ against norm two. After dividing by the real component along the corresponding unit matrix $Q_0$, we have

$$
                    Q=Q_0+x,\quad x\perp_\mathbb R Q_0,\quad\|x\|<0.01 .
$$

The map $Jx=(\Pi x,d\det_{Q_0}x)$ on this perpendicular space is invertible and

$$
                 \|J^{-1}(y,v)\|\le5.47(\|y\|+|v|).
$$

Indeed the squared singular values of the determinant derivative restricted to the three-space perpendicular to its radial kernel are $(2-h)/4,h/(4-h)$ at the larger centres and $1,(2-h)/(2(4-h))$ at the smaller ones. These follow by multiplying the two real derivative rows of the displayed determinant by the inverse Gram matrix of $M$, then by their transpose and dividing by the squared centre norm. The Gram has diagonal $4,2h,2h$ and off-diagonal entries $h,-h,0$. On all matrices the derivative norm is one. Orthogonally separate $y$ before solving for the tangent part. The inverse estimate follows since $\sqrt{1+(4-h)/h}<5.47$.


### Work directly on three measured phases

Choose unitary bases so the first coordinate dyad is $Q_0$. Write the matrix $Q_0+x$ in these bases as

$$
 \begin{pmatrix}1+\alpha&b'\\a'&d'\end{pmatrix}.
$$

Use conjugated second basis for $W$. Every rank-one lift then has

$$
 W=q\,B(x),\qquad B(x)=
 \binom{1+\alpha}{a'}
 \left(1,\frac{\overline{b'}}{1+\overline\alpha}\right),
 \qquad |q|=1.
$$

This follows by fixing the first column as one factor and transferring a complex scalar between the two factors. The formula also defines $Z(x,q)=L^{-1}(Q_0+x,qB(x))$ before imposing the determinant. A product in this chart on $T+P$ solves

$$
 x=J^{-1}\big(\Lambda Z(x,q),-\det x\big).
$$

If the unitary change multiplies the determinant by a phase, use that same phase on both terms in the determinant equation. At fixed $q$ the equation has at most one solution of norm below 0.01. In fact on that ball $B$ has Lipschitz bound two by the reciprocal formula, $\|\Delta Z\|\le16\|\Delta x\|$, and the right side has Lipschitz bound $5.47(1.872\epsilon\cdot16+0.01)<1$. Thus distinct products up to scale in any independent set have distinct phases in the same chart.

Use any three distinct points $q_j=e^{i\theta_j}$ of the unit circle. Every vector-valued function on them has unique coefficients in the basis $1,\cos\theta,\sin\theta$. Give it norm $\|\cdot\|_\Sigma$ equal to the sum of the three Euclidean coefficient norms. This norm dominates the sample supremum. All estimates below are uniform even as two points coalesce. The key identity on the samples is

$$
 q^2=(q_1+q_2+q_3)q-(q_1q_2+q_1q_3+q_2q_3)+q_1q_2q_3\bar q.
$$

Consequently pointwise bilinear maps of norm one cost at most five in this coefficient norm. For example $\cos^2\theta=(1+\Re q^2)/2$ has coefficient norm at most $(1+3+4\sqrt2)/2<5$, as do the other products of basis functions. Multiplication by $q$ costs at most six, by writing $q\cos\theta=(q^2+1)/2$ and $q\sin\theta=(q^2-1)/(2i)$. In each expression the coefficient magnitudes from $q^2$ are bounded by $3,4,4$.

Set $r=0.00005$. On the ball $\|x\|_\Sigma\le r$, the change $B(x)-B(0)$ has a linear part of norm at most $\|x\|_\Sigma$. The other two corrections have numerators $(\alpha-\bar\alpha)\bar b'$ and $a'\bar b'$ divided by $1+\bar\alpha$. The geometric series and the product bound give

$$
 \|B(x)-B(0)\|_\Sigma\le r+15r^2/(1-5r)<1.001r ,
$$

and a Lipschitz bound $1+30r/(1-5r)+75r^2/(1-5r)^2<1.002$. Thus the lift is Lipschitz with constant at most $5.3(1+6\cdot1.002)<38$.

A smaller centred estimate matters. Write $Q_0=uv^\top$ with both vectors unit and take factors $e^{i\theta/2}u,e^{-i\theta/2}v$. Each real coordinate recovered from one complex entry is a sinusoid with amplitude the entry modulus divided by $s$. Each of the four private products uses one different pair $ij$. Its constant magnitude and its harmonic amplitude are each at most $|u_iv_j|/(2s^2)$. Therefore

$$
 \|RZ(0,q)\|_\Sigma\le(1+\sqrt2)/(2s^2)<4.83.
$$

For the determinant use the symmetric bilinear norm $1/2$. The fixed point map is a contraction on the coefficient ball, since

$$
\begin{aligned}
 5.47(1.872\cdot10^{-6}(4.83+38r)+2.5r^2)&<r,\\
 5.47(1.872\cdot10^{-6}\cdot38+5r)&<1 .
\end{aligned}
$$

The solution agrees pointwise with any supplied products by the preceding uniqueness argument. We may include an arbitrary third phase to treat a pair. This avoids imposing the same $\Lambda$ on different sets of surviving products.

### Return to the gain

Every unperturbed conic has basis coordinates $1,\cos\theta,\sin\theta$ in its three-dimensional span. Indeed under $L$ these become the three orthonormal coefficient vectors of $(Q_0,qB(0))$. In particular the inverse basis map costs at most $\|L\|$. On the selected two or three points the deformed vectors are therefore given by one linear map from the original conic plane differing from identity by at most

$$
   \|L\|\|L^{-1}\|(1+6\cdot1.001)r
       <13.93\cdot7.006r<1/204.
$$

Among six new products there are either three of the first type or two of one of the other types. Include them in a surviving four. Three distinct points of the exact first conic span the first old product. For any other type, two points span a two-space meeting the two-dimensional span of its old products, within a three-space. Take a unit $w$ in that old intersection. Its deformed image belongs to $T$ at distance strictly below $1/204$. This contradicts the gain separation and proves the lower result.

The return to the three-sample experiments is concrete. Instead of dividing by a small gap in measured angles, first reduce products on the observed phase set, then bound the norm of the resulting interpolation operator. In reverse test the two- and three-phase bound with the actual old exposure measured in the decoder's absolute-sum norm. The Euclidean conversion here still loses a factor. We have no exclusion at the operational $10^{-3}$, and the large gains of the named thirteen-product lists alone cannot give one.
