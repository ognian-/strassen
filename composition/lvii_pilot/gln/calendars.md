# How many dates must survive on the 36, 60 and 70 calendars?

[All-horizon theorem](frobenius.md) · [Earlier anonymous calendars](../../campaign57_calendar.md) · [Schedules](../../../artifacts/campaign57_pilot/gln_calendars.json) · [Integer maps](calendars.py) · [Checks](../../../test_composition57_gln_calendars.py)

Keep the clocks in the [earlier experiment](../../../artifacts/campaign57_pilot/calendar.json). Give each named first-return layer three unknown signed multiplicities on the weights $1,2,4$. A reading at a positive integer $r$ is the sum of the $r$-th powers of the weighted roots on all these layers, counted with their multiplicities. Dates are chosen in advance, with one possible erasure whose position is disclosed. These are new measurement rules. For example, although the support table on the 70-clock admits the exchange of layers 5 and 7, their unweighted traces first differ at date five. Indeed for a prime $p$ the trace is $p[p\mid r]-1$. This uses a known power number, which was absent from the support relation.

Let $L$ be the period and $Q=2^L$. The [general theorem](frobenius.md#exact-erasure-and-precision-frontier) gives rational recovery by $4L$ and the cheapest possible universal integer multiplier
\[
 M=L\,Q^5(Q-1)(Q^2-1)
\]
by $6L$, with both dates sharp. We can now price how many **distinct scheduled dates** this takes. A uniform use of six dates per gcd class is always sufficient.

| $L$ | Unknowns | Rational minimum | Last rational date | Minimum reads for $M$ | Uniform six per class | Last date for $M$ |
|---:|---:|---:|---:|---:|---:|---:|
| 36 | 27 | 36 | 144 | **44** | 54 | 216 |
| 60 | 36 | 48 | 240 | **62** | 72 | 360 |
| 70 | 24 | 32 | 280 | **48** | 48 | 420 |

The lower bounds on read counts hold even if one can wait longer. The schedules attain the counts by the earliest possible date. On the first two calendars a cheaper schedule is possible because some gcd classes have more legal time residues.

## The exact allowance per class

Use the equivalent regular-polygon unknowns $P_a$. For $g\mid L$ put $B_g=\sum_{a\mid g} a P_a$. A date $r$ with $\gcd(r,L)=g$ reads $B_g(2^r)$. Let $c_g$ be the universal integral reconstruction multiplier of that class's Vandermonde matrix over the allowed erasures, and $\gamma_g=\operatorname{lcm}\{a\mid L:g\mid a,\ \mu(a/g)\ne0\}=g\,\operatorname{rad}(L/g)$. Then a universal multiplier $M'$ works **if and only if**
\[
                       \gamma_g c_g\mid M'\quad(g\mid L).
\]
Indeed $P_a=a^{-1}\sum_{g\mid a}\mu(a/g)B_g$. Sufficiency follows by this formula. For necessity regard all $B_g$ as independent variables over $\mathbb Q$. This is legitimate for an integer linear identity that holds on the full-rank input lattice. In the reconstruction of $M'P_a$, the terms involving the readings from the class $g$ alone must realize $\pm(M'/a)I$ on $B_g$ when $\mu(a/g)\ne0$. The coefficient must be integral and a multiple of the class price. Each class can be the one suffering a loss.

## Lower bounds and witnesses

Write $h=L/g$, $W=2^g$. Eligible dates have the form $gu$ with $\gcd(u,h)=1$. Three unknown coefficients force at least four readings in each class. The following three cases exhaust the divisors of the three clock lengths.

* **$3\nmid h$ needs six.** In each such case the [calculation](calendars.py) exhibits a modulus $b>1$ dividing $W^2+W+1$, coprime to $M/\gamma_g$, with $W^3=1\bmod b$. If a residue modulo three has at most one scheduled $u$, erase it when present. At most two distinct evaluation points remain modulo $b$. A monic quadratic vanishing on those points cannot be recovered with a unit multiplier. Each of the three residues therefore needs two representatives. The six values $u=1+jh$ for $0\le j<6$ suffice.
* **$h=3,6$ needs five.** Suppose four suffice. After losing any one, the other three form a square Vandermonde. Every pairwise difference must divide $M/\gamma_g$ by the leading Lagrange coefficients. Here $\gamma_g=L$, so every gap $t$ in the $u$-coordinates satisfies $(W^t-1)\mid (Q-1)(Q^2-1)$. This forces $t<3h$ by size. The exact possible gaps in that range are the divisors of $2h$, checked by integer remainders for each case. For $h=3$ these are $1,2,3,6$. There cannot be four such units modulo three. If the span is six, the only possible interior offset from the first point is three. If the span is at most three, four consecutive positions would include a multiple of three. For $h=6$ all dates are odd in $u$-coordinates, so divide the differences by two and reduce to the same argument. More explicitly, subtract one from each $u$ and halve, which forbids one residue modulo three and gives the preceding gap list. The witnesses are $1,2,4,5,7$ and $1,5,7,11,13$ respectively.
* **Other $h$ need four.** For $h=9$ take $1,4,7,10$. For $12,36$ take $1,5,7,13$. For $18$ take $1,7,13,19$. For $15$ take $1,2,4,7$. For $30,60$ take $1,7,11,13$. All dates are again multiplied by $g$.

## Exact decoder checks

For each retained set of nodes form $A$ with rows $(1,x,x^2)$. The second determinantal divisor is the gcd of pairwise differences. Indeed every two-row minor contains the difference as a factor, and the first two columns attain it. The third is the gcd of three-point Vandermonde products. Their quotient is the exact multiplier. The program combines the corresponding adjugates with Bézout coefficients and divides by the second divisor, which divides every adjugate entry. It checks $RA=cI$ over the integers for each surviving class. The divisor formula then recovers the original first-return coefficients. The test vectors are deterministic signed multiplicities supplied for this experiment. None are claimed to be physical observations in the older archive.

Run `python3 -B -m composition.lvii_pilot.gln calendars`. The JSON gives each class as $g,h$, absolute scheduled dates, class multiplier, $\gamma_g$ and its lower-bound certificate.
