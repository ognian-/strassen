# LIX · Resonance buys precision on polygon returns

[Predictions](fiftynine/tapsclock.md) · [Earlier experiment](lix_pilot/tetrahedral.md#7-a-paid-return-and-two-useful-negative-controls) · [Gap ordering](fiftynine/_respond.py) · [Census](fiftynine/aperture.py) · [Records](../artifacts/campaign59/aperture.json) · [Checks](../test_composition59_aperture.py)

## Where to pay for a second angle

The hidden subject is a moving point on one of two polygons of orders $m,2m$, $m>1$ odd. Embed both in the larger polygon and write a pair of legal histories at offset $u$ as
\[
           x=s+2g u,\qquad y=t+h u \pmod{2m}.
\]
The strides $g,h$ are units in their respective polygons, $s$ is even and $t$ arbitrary. One address $a$ at positive tick $j$ costs one report, at offset $j a$ with $a$ a unit modulo $2m$. All cursors advance together. The value is $I(\cos(\pi x/m))$ or its $y$ counterpart. A single physical history must account for **every** report. A possible absolute error of $\epsilon$ applies separately to every received value. Pairwise closed error boxes intersect at equality, so half the minimum maximum gap is an **excluded** endpoint. A zero endpoint means even exact readings can agree.

The transferred law is convexity on the cosine axis. Take a continuous strictly increasing convex $I$ differentiable inside, including the first height $1/3+c/12$ and the real tetrahedral response
\[
 I(c)=\int_0^1\frac{(1-r)^2(1-rc)}{1-2rc+r^2}\,dr.
\]
At fixed $0<r<1$, the derivative in $c$ is $(1-r)^2 r(1-r^2)/(1-2rc+r^2)^2$, positive and increasing. Continuity up to $c=1$ follows by bounding the absolute integrand by $1-r$. Thus this timing test extends to other positive radius mixtures having a continuous finite response. No logarithmic aggregation is made.

**Two-tap law.** Equal parities of $u,v$ admit an exact collision. With opposite parities put $d=\gcd(v-u,m)$. The sharp endpoint is
\[
 E_I(d)=\tfrac12\left[I\left(-\cos\frac{(d+1)\pi}{2m}\right)-
                         I\left(-\cos\frac{(d-1)\pi}{2m}\right)\right].
\]
The prediction on 21/42 was fixed before enumeration on either size. The following proof also supplies hardest histories without inspecting that board.

Write $r=\operatorname{dist}(x-y,2m\mathbb Z)$ and $q=\operatorname{dist}(x+y,2m\mathbb Z)$ at one time, $r',q'$ at the other. At equal parities choose $g=1,h=m+2$ and absorb the common offset difference in $t$. At opposite parities the changes in the two signed arguments are odd multiples of $d$ modulo $2m$. Consequently $r+r'\ge d$ and $q+q'\ge d$. At one date both distances are odd, at the other both are even. Some date has positive distances summing to at least $d+1$. Indeed the sums are even and add to at least $2d$. If a distance vanishes at the even date, the corresponding odd distance is at least $d$ and its partner at least one.

Reflection of an exponent only permutes the two distances. Folding the two angles into $[0,\pi]$ gives a pair of cosine values equal, up to simultaneous sign, to $-\cos((r+q)a),-\cos(|r-q|a)$ for $a=\pi/(2m)$. The displayed pair has nonpositive midpoint. Convexity makes its gap the cheaper of the two. That gap
\[
 G(r,q)=I(-\cos((r+q)a))-I(-\cos((r-q)a))
\]
increases weakly in each distance on $[0,m]^2$. For $r\ge q$, differentiation in $q$ adds nonnegative terms. In $r$ use the increasing derivative and $\sin((r+q)a)-\sin((r-q)a)=2\sin(qa)\cos(ra)\ge0$. Use continuity on the boundary. Reduce the two positive distances to sum $d+1$, keeping each at least one. The gap there is smallest for the greatest difference, at $1,d$. This proves the lower bound. In particular $E_I(d)$ increases strictly with odd $d\le m$ because the successive positive cosine increments increase strictly up to this central interval and $I$ is increasing and convex.

For equality choose $x,y$ at the first date from the adjacent pair $m-(d-1)/2,m-(d+1)/2$, with $x$ even. Their sum is $2m-d$. Choose $g$ a unit modulo $2m$ with $g(v-u)=d$ modulo $2m$ by inverting after division by $d$ and lifting away from the remaining primes. Take $h=-g$ and set $s,t$ to give the prescribed first pair. The second sum vanishes modulo $2m$. These histories meet at the second reading and pay exactly the predicted gap at the first.

At a fixed address the first two-report deadline attaining level $d$ is $1+d$. Choosing $1$ then the odd lift of $(m+1)/2$ modulo $m$ instead reaches $E_I(m)$ at ticks one and two. This explains why a divergence of strides that is usually bad for recovering a frequency can improve **discrimination of the sizes**. Buying the phase or changing the stride permissions changes the eligible hard histories. If both strides and starts are allowed on the same $2m$ clock, even identical paths become eligible.


## One known erasure changes the law

At exact precision the pilot gave the parity deadline $2e+2$ with $e$ known losses and no origin. Here take the first damaged deadline, ticks 1 through 4. Each side of the parity partition must have two reports. At a given pair of histories use the **second largest** gap. With each report individually vulnerable the adversary removes a largest one. Equivalently minimize over all four surviving triples. In this section $I$ denotes the integrated sensor, and $E_I(j)$ is the same expression for any odd $1\le j\le m$, whether or not $j$ divides $m$.

**Fixed address.** For every odd $m>1$ the integrated endpoint is exactly
\[
           E_I(1)\quad(3\nmid m),\qquad
           E_I(3)\quad(3\mid m).
\]
The height-one endpoint is always its own $E(1)$. **With up to one address change** the optimal integrated endpoint stays the same for every $m=P$ or $3P^a$ with $P$ prime greater than five, $a\ge1$. At $m=P^a$ with $a>1$ it rises from $E_I(1)$ to $E_I(3)$. At $m=15$ one change gives $E_I(5)$, strictly better. Thus the held prediction that one change always helps was false. There is a reason for the failure that can be read from the legal displacements.

First characterize the smallest possible collision on **any** four distinct offsets balanced by parity. For the integrated tap a positive gap strictly below $2E_I(3)$ requires $x=m\pm1,y=m$. Indeed a span of two or more steps has larger gap by convexity and the minimal cosine separation at the endpoints. Among the one-step gaps, all except the first and last cost at least $2E_I(3)$. For the positive endpoint put $c=\cos(\pi/m)$. If $m\ge5$,
\[
 I(1)-I(c)\ge2(1-c)(I(1)-I(1/2))>(1-c)/4,\qquad
 I(-\cos(2\pi/m))-I(-c)\le3(1-c) I'(0) < (1-c)/4 .
\]
Here $I(1/2)=5/4-\pi\sqrt3/6$, $I'(0)<\int_0^1r(1-r)^2\,dr=1/12$. At $m=3$ substitution gives gaps above $0.15$ and below $0.06$ respectively.

A nonzero gap of the cheapest type can occur only once because $h$ is a unit. Thus a surviving triple below the second level has a single offset $u$ at the exceptional parity and two exact matches at $u+p,u+q$. Both $p,q$ are odd. At the two exact matches one must have $x=y$ or $x=-y$ modulo $2m$. At $u$ both $x-y,x+y$ equal the same sign $\sigma=\pm1$ modulo $2m$. The two subsequent equations must use different signs, since hitting $-\sigma$ forces a unit multiplier and the offsets are distinct. Consequently, up to exchanging $p,q$,
\[
             (2g-h)p=-\sigma,\qquad (2g+h)q=-\sigma \pmod{2m}.
\]
This is possible **if and only if**
\[
                         \gcd(pq(p-q)(p+q),m)=1.
\]
To see sufficiency, both right-hand quotients are odd. Their sum determines $4g$ modulo $2m$ and their difference determines $2h$. Solve for $g$ modulo $m$, then use the first equation to give $h$ with its required odd parity. Necessity follows by taking the sum and difference modulo $m$. Set the origins to give the prescribed values at $u$. This tests the first collision with **incidence and order on three offsets**. Any prime three in $m$ rules it out, since two units are equal up to sign there.

For a fixed address normalize it to one. Use $u=1,p=1,q=3$ when $3\nmid m$. Otherwise the lower bound is $E_I(3)$, and
\[
             x=(m-1)(j-2),\qquad y=(m-2)(j-2)
\]
attains it on the first three dates. Height one admits a different collision at its two equally cheap endpoints. At tick two set $x=m-1,y=m$. At tick four take $x=0,y=1$. The respective steps modulo $m$ are $(m+1)/2,(1-m)/2$, with even and odd lifts. The tick-three sum vanishes modulo $2m$ by parity, giving equal readings. The two-tap law gives the matching lower bound on every surviving triple.

### The second congruence

Switching after one or three taps leaves a scaled three-term progression. For $3\mid m$ it admits the preceding $E_I(3)$ collision. For $3\nmid m$, three consecutive terms also achieve $E_I(3)$ as an upper bound, but this alone would not give the asserted stronger upper bound $E_I(1)$.

Take $m=P$, a prime greater than five. For an outside cut normalize the three equal addresses. The three offsets are consecutive. The fourth offset has the parity of the middle one. If its residue modulo $P$ lies outside that three-term progression it is a valid singleton for the cheapest-collision test. If it coincides with an endpoint modulo $P$, the **other** endpoint is a valid singleton. If it coincides with the midpoint it is exactly the same offset modulo $2P$. Erase one endpoint and use the two-tap law on the two remaining distinct offsets. In each case $E_I(1)$ is an upper bound.

For $m=P^a$, $a>1$, buy $(3+2P,1,1,1)$ at the four dates. The two odd offsets agree modulo $P$ at the midpoint of the two even ones but remain distinct modulo $2m$. No singleton works. The $E_I(3)$ upper bound from the final progression is therefore sharp. The difference between agreement in one layer and equality of the actual offsets changes the cost of the same legal switch.

For an inside cut the four offsets are $(1,2,3b,4b)$ after normalization. For $m=P^a$, try each of the first two as singleton. For the first to fail one must have $4b-1=0,\pm1$ modulo $P$. For the second, $3b-2=0,\pm1$. The candidate lists $\{1/4,1/2\}$ and $\{2/3,1,1/3\}$ have no common element at $P>5$. A successful congruence gives a triple even if another offset elsewhere is repeated. Thus the middle cut cannot improve on $E_I(1)$.

For $m=3P^a$ use $x=m+1,y=m+2$ at the singleton. Require $(2g-h)p=1$ and $(2g+h)q=-3$. It suffices that $p$ be a unit, $q$ coprime to $P$ and $q\ne\pm3p$ modulo $P$. Take $2g+h=0$ modulo three even when $q$ vanishes there. The two odd quotients then give units as above. At singleton $2$ try $p=-1,q=3b-2$. If $q$ is coprime to $P$, it is also a unit at three, and exchanging $p,q$ if necessary works since $9\ne\pm1$ modulo $P$. Otherwise $b=2/3$ modulo $P$. At singleton $1$ take $p=1,q=4b-1$ with residue $5/3$. This works unless $P=7$. In that case take singleton $4b$ and $p=-b,q=1-4b$, with ratio $5/2$ modulo seven. This completes the upper bound. At 15, using $(1,1,-1,-1)$ keeps at least one pair of displacement five after every erasure. The census gives the matching upper bound even over all choices of one change.

## Returning to the installed sensors

The two-tap levels below are half gaps rounded to nine decimal places. The census covers all 465 and 903 unordered pairs with repetition, including the 240 and 462 zero endpoints.

| Orders | $d$ | Height one | Integrated |
|---|---:|---:|---:|
| 15/30 | 1 | .000910517 | .000256824 |
| | 3 | .002691756 | .000779611 |
| | 5 | .004355353 | .001330457 |
| | 15 | .008710705 | .005409403 |
| 21/42 | 1 | .000465382 | .000130844 |
| | 3 | .001385751 | .000394897 |
| | 7 | .003113754 | .000949618 |
| | 21 | .006227508 | .003860140 |

The two predicted addresses are 23 and 11. At tick two they land at offsets $16,22$ relative to tick one's offset 1. Keeping the same address would take 16 and 22 ticks for those endpoints with two reports. Closing the lap in either case costs another $2m-j$ ticks after the last purchased date $j$.

The next table uses all four ticks and allows one report to disappear. Counts of simultaneous optima normalize the first purchased address to one. The last two columns give physical optimal words, minimizing the extra travel cost in parentheses. This added charge counts adjacent steps in the cyclically ordered list of installed units, minimized over joint multiplication by a unit. Changes count all switches independently of that tariff. The original clock simply advances every cursor together.

| $m$ | Changes allowed | Height one | Integrated | Common optima / words | Height one word | Integrated word |
|---:|---:|---:|---:|---:|---|---|
| 15 | 0 | .000910517 | .000779611 | 1/1 | 1 1 1 1 (0) | 1 1 1 1 (0) |
| | 1 | .004355353 | .001330457 | 2/22 | 1 1 29 29 (1) | 1 1 29 29 (1) |
| | 2 | .005828600 | .001930288 | 2/169 | 7 11 17 17 (3) | 7 11 17 17 (3) |
| | 3 | .005828600 | .005409403 | 0/512 | 7 11 17 17 (3) | 11 13 17 19 (3) |
| 21 | 0 | .000465382 | .000394897 | 1/1 | 1 1 1 1 (0) | 1 1 1 1 (0) |
| | 1 | .001385751 | .000394897 | 8/34 | 1 1 5 5 (1) | 1 1 1 1 (0) |
| | 2 | .003113754 | .000949618 | 12/397 | 11 5 1 1 (2) | 11 5 1 1 (2) |
| | 3 | .003113754 | .003860140 | 4/1728 | 11 5 1 1 (2) | 17 5 1 41 (5) |

At full switching the receiver preference **reverses** at 21. At 15 even the optimal words are disjoint. Both boards reach the integrated $E_I(m)$ level without two disjoint opposite pairs at separation $m$. Tick three cannot supply one of those pairs as it is divisible by three while the even ticks are not. Thus the two-report theorem alone cannot certify this attainment.

### The cost of the origin

Charge the original chord $2-2\cos(\pi s/m)$ as an extra vulnerable report and tap at zero. Compare forcing a common phase $s=t$ for free, then naming that phase zero. Entries below are best four-day thresholds with **one** erasure, in increasing change allowance $0,1,2,3$, multiplied by $10^6$ and rounded.

| $m$ | Start information | Height one | Integrated |
|---:|---|---|---|
| 15 | Purchased chord | 4355, 8711, 8711, 8711 | 2110, 5409, 5409, 5409 |
| | Shared phase | 4355, 8711, 8711, 8711 | 2110, 5409, 5409, 5409 |
| | Named zero | 8711 throughout | 5409 throughout |
| 21 | Purchased chord | 2275, 5389, 6228, 6228 | 1061, 2867, 3508, 3860 |
| | Shared phase | 2275, 5611, 6228, 6228 | 1061, 2867, 3508, 3860 |
| | Named zero | 6228 throughout | 3860 throughout |

Buying a chord and identifying a phase have different operational consequences. Already on 21 with one change, the best height-one threshold separates them. With a paid chord one word is optimal for both observers. With shared origin their optimal sets have empty intersection. Under named zero the best value needs no switch, although at 21 some switches hurt.

### Audit

All nonzero optima at each tuple of origin charge, loss allowance, time, reports on positive ticks, changes, distinct addresses and travel are in the records, including subsets of the four dates. Excluded zero cells have a collision. For the largest change-allowance comparisons the records also give actual hardest $(s,2g,t,h)$ and all the gap ranks in time order, followed by the chord if present. Multiplying all addresses by a unit permutes the allowed stride pairs. Independent reflection of the two paths allows positive representative strides below $m$ at independent and named starts. Shared phase requires simultaneous reflection. The resulting history counts at 15 are 7,200, 16 and 480 respectively, and at 21 are 31,752, 36 and 1,512.

The [computation](fiftynine/_respond.py) orders gaps before rounding. It uses exact cyclotomic equality for rational multiples of cosine differences. The real integrated responses at interior angles $\theta$ use
\[
 3c/2-\cos(2\theta)+(1-c)\left[\log(2-2c)\cos(2\theta)+(\theta-\pi)\sin(2\theta)\right]
\]
from the series, with endpoints $1/2,4\log2-5/2$. Fifty-place interval evaluations separate all unequal gap keys including comparisons to the chord. The last number on each label is the lower integer part of $10^{14}$ times the half gap. The tests independently integrate the receiver and replay the hard histories.

This study compares single real observations at legal addresses with known erasures and bounded error. Pricing simultaneous multi-address products, free posterior changes and estimating an unconstrained phase are different requests. The ordinary Niven and translated knot clients keep their own measurement laws.
