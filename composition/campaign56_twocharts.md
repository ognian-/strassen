# Campaign LVI · Which prime first forces a branch message?

[Thick pinch](campaign55_thickpinch.md) · [Prefix contract](campaign54_arcdigits.md#the-permitted-changes-of-address) · [Prediction](fiftysix/measurement_protocol.md) · [Panel](fiftysix/twocharts.py) · [Data](../artifacts/campaign56/twocharts.json) · [Literal checks](../test_composition56_twocharts.py)

The **two** powers on the pinched curve can each force communication. At $p=3$, $n=9$, the cusp and its deformation at contact two first require a trit at horizon 22. In the cusp the series map identifies more nearby first inputs. In the deformation it is the integer map that does so. For $n=45$ at the same contact the offending leading digit becomes invisible to the square test. No horizon needs a message there.

## A complete price for the monomial deformation

Write $n=2e+1\ge3$, $p$ odd prime, $r$ a nonnegative integer or $\infty$. Use $\pi=t$ on $\mathbb F_p[[t]]$ and $\pi=p$ on $\mathbb Z_p$. A common nonzero unit multiplying $c=\pi^r$ can be absorbed by scaling $a,y$ by the second and $n$th powers of the unit. At infinity use $c=0$. Preserve for both marked inputs $a,y\in\pi R$ every level $m\le M$ of
$$
 F(a)=a^{n-1}(a+c^2)\equiv y^2\bmod\pi^m.
$$
This is the completed-square coordinate of the conductor-$e$ family of LV. Use separate prefix isometries from series to integers. The first map depends on $a$, and advises the second with one message. For each message the second map must be an isometry, and the pair map must preserve joint prefixes.

Find an event $(k_0,B,h)$ in the table. Use $h=v_p(q)>0$ and $u=q/p^h$ for the indicated $q$.

| Divisible $q$ | When the event occurs | $k_0$ | $B$ |
|---|---|---:|---:|
| $n$ | $2r-2>h$, including infinity | 2 | $2n$ |
| $n$ | $2r-2=h$ and $u$ square modulo $p$ | 2 | $2n$ |
| $n-1$ | $r$ finite | $2r+h$ | $(n-1)k_0+2r$ |

With an event the **least alphabet** is
$$
 p^{\max(0,M-B-h-1)} .
$$
At $M\ge B+h+2$ advising in reverse fails even with arbitrary separate bijections. Without an event independent maps suffice for every horizon. The first row includes LV's exceptional prime. The last row gives a family of arbitrarily late first messages at fixed thickness as $r$ grows.

## Distances on the two charts

Write $k=v(a)$ and $a=\pi^k v$ with leading unit $\alpha$. For $k<2r$ remove order $b=nk$ from $F$, leaving $v^n+\pi^L v^{n-1}$ with $L=2r-k$. For $k>2r$ remove $b=(n-1)k+2r$, leaving $v^{n-1}+\pi^L v^n$ with $L=k-2r$. Write the normalized expression as $f(v)=v^q+\pi^L v^{q+\epsilon}$ where $\epsilon=-1,+1$ respectively. In the first case only even $k$ and square $\alpha$ can cancel a square. In the second all units qualify.

On a fixed leading ball let inputs differ at position $d\ge1$. With $h=v_p(q)>0$ the two summands' difference orders are

| Ring | First term | Second term |
|---|---:|---:|
| Series | $p^h d$ | $L+d$ |
| Integers | $h+d$ | $L+d$ |

Use Frobenius for the first series power. On integer units each raising to the $p$th power adds one to the difference order, by binomial expansion, and a prime-to-$p$ power keeps it. Since $p^h d>h+d$, when $L>h$ the series is strictly closer. At $L=h$ the series order is $h+d$, while integer cancellation of the first differing digits occurs exactly at
$$
 \alpha=1/u\quad(\epsilon=-1),\qquad \alpha=-u\quad(\epsilon=1).
$$
Indeed after removing $\pi^{h+d}$ and the leading difference, the integer coefficients are $u\alpha^{q-1}+\epsilon\alpha^{q+\epsilon-1}$. These formulas hold for every $d$. When $L<h$ both orders are $L+d$.

## Upper bound with all prefixes

Use the digit isometry $\chi$ taking field digits to their multiplicative Teichmüller representatives. It fixes zero and commutes with shifts. On $y$ use the root of $\chi(y^2)$ with matching leading digit. On an order-$\ell$ fixed leading ball, taking squares adds exactly $\ell$ to difference orders and is onto the corresponding square ball by lifting. This gives a prefix isometry.

On a first leading ball where the two normalized difference orders both equal $d+s$, match values by $\chi$ and invert the target there. Such maps are onto the ball fixed through position $s$ by counting children at every depth. Its centre matches by Teichmüller evaluation at $\alpha$ since the terms occur at distinct positions. This handles $L<h$, regular ties and the unit derivative cases $p\nmid q$. On first balls whose values cannot cancel a square use ordinary digit transport.

At $k=2r$ use $v^{n-1}(v+1)$. If $p$ divides $n$ or $n-1$, its derivative is a unit on every unit ball. Otherwise the sole exceptional ball about $v_* = -(n-1)/n$ is quadratic. Translate $\chi$ on the critical value's leading ball to match the two exact critical values including the order shift. This ball is disjoint from the other strata's values. In either ring the local expression is
$$
 f(v_*+z)=f(v_*)+D z^2(1+zH(z))
$$
with $D$ a unit having the same residue on both sides. Absorb the parenthesis by its square root with initial digit one, a bijective isometry in $z\in\pi R$. The induced value map after subtracting the centre and dividing by $D$ on each side preserves valuation and leading digit of every difference. Lift it through squares as on the second coordinate. On other leading balls use ordinary inverse matching of the translated values. This completes the independent cases.

On each remaining affected stratum take ordinary Teichmüller transport of $v$ and form the discrepancy
$$
 \delta=f_{\mathbb Z_p}(\chi(v))-\chi(f_{\mathbb F_p[[t]]}(v)).
$$
The first $h+1$ digits agree since $L\ge h$ and leading units multiply exactly. Its digit at $h+d$ depends only on the first input through position $k+d$, by the two difference bounds. In a zero-filled message of length $\max(0,M-B-h-1)$ put this digit at slot $k-k_0+d$ for $1\le d\le M-b-h-1$. It fits since $b-B\ge k-k_0$. An unaffected first input sends zeros.

For each possible affected $k$, use second words of order $\ell=b/2$ and read the slots for that $k$. Add $p^b\delta$ from those slots to the transported square before taking its signed root. This is a fixed translation within each leading ball for a fixed message. The orders $\ell$ used are disjoint. A different assumed order cannot cancel the actual value at leading precision, and the correction preserves that precision. In the right order the two transported values coincide exactly when the original test succeeds, at every horizon. Slot $i$ needs the first input only through position $k_0+i$. Its first possible root effect is at $\ell+h+d\ge k_0+i$ for the decoding stratum, **even if that stratum differs from the sender's**. Thus no later first digit is needed to reconstruct an earlier joint prefix. Bijections at the finite levels give joint prefix isometries in both directions. No extra leading-digit or branch address is required.

## Necessity and reverse failure

Suppose $M\ge B+h+2$. A first word with square value of order $B$ has exactly $2p^{B/2}$ replies at level $M$. This count forces the image to have the same value order. A value vanishing at $M$ gives a pure power of $p$ instead. For the low event this order forces $k=2$. For the high event, the only other possibility would be a cancellation at $k=2r$. That is excluded by prefix structure. When $r>0$ the whole ball $a\equiv0\bmod\pi^{2r+1}$ admits replies at horizon $2nr+2$, since $n-1\ge6$ here. The other ball with possible such cancellation, $v=-1\bmod\pi$ at $k=2r$, includes words of value order $2nr+1$ without replies. An isometry maps a ball onto a whole ball. For $r=0$ the competing ball is outside the domain. Thus the active order is again forced.

For the strict low event fix any one square leading ball. At a tie take the preimage of the critical target leading ball, which must be a whole active leading ball by the preceding argument. On this ball the integer and series difference orders have a strict inequality in the same direction for every pair. Vary the next $M-B-h-1$ first digits freely. For any two different choices the smaller output difference order $B+h+d$ is below $M$. On the side where the output values are closer take replies on a common sign ball. Their difference order can be made strictly greater than $B+h+d-B/2$, using the very same reply if the values coincide through $M$. On the other side no such pair exists. The second map on one message is a bijective isometry of reply sets, so these first inputs cannot share a message. This proves sharpness.

For reverse advice, at the **first** exceptional horizon $M_1=B+h+2$ the multiset of first-input fibre sizes over fixed second words would have to agree. Compare the sum of squares of those sizes. Only the event stratum can differ at this horizon. Later affected strata have $b\ge B+n-1$ and agree through $M_1$. Other strata match independently. In the high case cancellation from $k=2r$ also contributes a uniform background on the relevant second words by the unit derivative at $v=-1$.

Group active normalized square values by their digits up to $h$, leaving one last digit. Each last digit has the same number of square-root replies. For $L>h$ the integer first-input mass is uniform across those digits. Each series leading ball sends its entire mass to one digit and there are at most $p-1$ such balls. The series sum of squares strictly increases. For $L=h$ the series is uniform, and in the critical group exactly one integer leading ball concentrates its mass. Other leading balls are uniform or in other groups. Thus the inequality reverses. This argument allows several first leading digits with one leading power, as for $n=21$, $p=7$. The first-horizon discrepancy persists as an obstruction at every larger requested horizon because the earlier test is retained.

[The panel](fiftysix/twocharts.py) compares normalized outputs and correction digits through three successive message positions. It records squared counts on the active chart before the uniform background or common multiplicities. At $(p,n)=(3,9)$ the first normalized squared counts for series and integers are $(9,3)$ at infinity and $(3,9)$ at contact two. At $(3,45)$ and contact two both are three. Independent tests use every length-nine pair via exact fibre counts in the original coordinates for $n=3,r=2$ and $n=7,r=0$. Each agrees through eight and fails at nine. A count of lost digits alone would predict the same sign of the discrepancy in both charts. The first-variation term of the marked deformation determines its direction.
