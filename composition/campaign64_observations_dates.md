# Late choice and the width of one balance

[Forecast](campaign64_observations_forecast.md) · [Bellman checks](sixtyfour/observations_dates.py) · [Results](../artifacts/campaign64/observations_dates.json) · [Selector](sixtyfour/observations_digits.py) · [Actual advisers and polynomials](../artifacts/campaign64/observations_digits.json)

## Exactly seven late messages at degree four

In [the ten-bit selector experiment](campaign63_observations_dates.md#two-mixed-readings-but-eight-early-calibration-messages), give the adviser the tail and $z$ but no selector bit $b$. The decoder can choose a table according to the message. Each table must return **all ten bits** of $2m+b$ as binary polynomials of total degree at most four in the 22 measured bits
$$
     (2z+qb,\ 2z+q'b)\bmod 2048 .
$$
Here $m$ has nine bits and $z$ is its weighted version modulo 1024 on the named tail. The same two shifts must be installed for everyone. Seven messages still suffice for **each** of the three common pairs. This disproves the predicted increase. It keeps free computation at the adviser. The message selects an entire polynomial map and is not an extra input variable charged to its degree.

Twelve $z$ positions force seven distinct outputs even at $b=0$, independently of the shifts. In increasing order these are
$$
89,118,139,267,275,411,470,515,539,598,665,793.
$$
This gives the lower bound. If sent before $z$, eight messages are still needed even at free degree. The integral stock comparison from LXIII still requires one physical setting per mark while permitting one unrestricted polynomial. Here late advice can save an actual table even with the decoder degree restricted.

### Building the certificate

Treat all 2,048 pairs $(z,b)$ as possible public inputs. Retain independent truth columns of the square-free monomials through degree four. Keep their *original* monomial masks so solutions directly specify physical measurements. Each demand $(z,m)$ adds two evaluation rows to its table, forcing both selector possibilities together. A table is compatible exactly when eliminating these rows over $\mathbb F_2$ never gives zero with a nonzero ten-bit right side. The assignment search may use just the nine bits of $m$ as right side since the low bit always comes directly from a measurement.

Merge identical demands across tails. There are 2,976. Suppress tail 1 in zero-based order, initially retaining each other demand within one of its original surviving tables. First fix singletons. Assign the remaining overlaps in groups of equal candidate list and equal $z\bmod16$, preferring the smallest rank increase. Then allocate the 192 demands originally unique to the suppressed tail one by one to any compatible table, preferring small rank increase again. No general correctness of greedy allocation is needed. The completed solutions below are checked by back substitution.

| Shifts | Evaluation rank on the public grid | Seven ranks after assignment |
|---|---:|---|
| 415,585 | 1182 | 794,841,728,890,621,766,727 |
| 415,1785 | 1170 | 794,840,728,890,621,766,729 |
| 1015,1633 | 1142 | 794,840,728,890,621,766,729 |

To read the archive index the string of the chosen tail at $z$. A dot denotes an impossible input. For every listed pair of integers in that decoder, XOR the second integer into the result if all bits of the first are present in the two measured words concatenated with the first word low. The archive stores every nonzero coefficient. This gives a direct check on all $8\cdot512\cdot2$ cases per pair without any interpolation software. As in [the disjoint retirement test](campaign64_observations_path.md), binary degree imposes restrictions on a whole set of truth rows. Here it still permits a simultaneous assignment when the earlier decision cannot.

## The exact First price on 233

For **all** $k\ge5$, movement fee one and $p,f\ge0$, let $m=\lceil k/2\rceil$. With the same caps and alternatives as [LXI](campaign61_observations_dates.md#first-has-arbitrarily-many-strict-intervals), subtract $6+2f+k+p$ from the optimum. The exact remainder is
$$
\min\left\{
 \max(mp,1-f+(m-1)p),\quad
 \max(f-2,1-f,0),\quad
 \min_{2\le i<m}\max(f-2i,1+ip)
\right\}.
$$
Multiply all movement terms back by a common positive fee after rescaling $p,f$. The six-unit purchase stays fixed. The first activation on either word adds its one payment by [LXIII](campaign63_observations_dates.md#the-first-activation).

Here is the derivation. After the first return all arms are paid and at least one start on 4 has been charged. The good states are 233 and its two neighbours 433 and 244. Any departure from 233 forces a branch with two more starts, two movements and two mismatches, and the returning branch bills at least one start. The last outsider completion always has at least one mismatch and two movements.

* With only good returns from time one, the last departure from 233 is on move $k$ or $k-1$. In the latter case there are $m-1$ such departures from time one, giving $mp$ on its compulsory two-start branch and at least $1-f+(m-1)p$ on the final completion. In the former case at least $m-1$ departures give at least $1+mp$. The first term is attained by alternating 233 and 433 ending at 233, using 434 on departure and 223 on return. Start on 233 for even $k$, on 433 for odd $k$.
* Otherwise let $a$ be the number of moves left just after the last bad return. Its stop costs at least $f-a$ in reduced units. When $a\le2$, the last completion also gives $1-f$. For $1\le f\le2$ and $a=2$ the extra lower bound zero follows from the completion 224 or 242 leaving 344 for 244. If leaving 422 for 433, the final completion instead costs at least $2-f$. A direct good successor is impossible from 322. Attain the second term by alternating 344 and 244 up to the bad stop at $k-2$, then taking $344\to244\to233$. Use 224 on the first step, 223 on the second and 334 whenever returning to 344.
* For $a\ge3$ let $i=\lceil a/2\rceil$. Entry to 233 forces at least three movements in two moves. Then there are $i-1$ departures. The last two-start branch exceeds or equals $1+ip$ by counting the $i-2$ earlier departure starts, the entry cost, and two movements per intervening pair. Together with the bad stop this gives the third bound. For each $i$ take $a=2i$, using the preceding prefix and entry followed by $i-1$ alternating pairs from 233. The last return completion costs $2-f+(i-1)p$, covered when $f+p\ge1$. All other branches fit by the same edge counts. If $f+p<1$ the second term is already at most one, so this interior construction is unnecessary.

In both prefixes start on 344 or 244 according to parity so the chosen last bad time has state 344. In particular crossing the boundary of the useful balance cannot silently discard the expiry cost. The direct recursion compares all interruptions and all actual completions on 440 prices including zeros and with movement one or three.

## A global bound for a fixed number of quotes

With $q$ affine outside prices on one base, counting the cap, the number of strict winning components on **all** $p\ge0$ on 233 is
$$
                    O(\min(k,q\sqrt k)).
$$
The two endpoint terms give only constantly many intervals since each affine service piece lies below a concave price envelope on an interval. In the interior term put $x=(f-1)/(p+2)$. Outside $2\le x\le m-1$ one endpoint index suffices. Inside, only the adjacent integers matter. Including the subtracted $p$, the price lies between $E=p+f-2x$ and $E+2$, by rounding down. Thus a change relative to one affine outside quote can occur only where
$$
                0\le 2x^2+Ax+B\le2x\le2m
$$
for constants $A,B$, after multiplying the difference from $E$ by $x$. This is a union of at most two intervals of length $O(\sqrt m)$ by completing the square. Between consecutive integer indices there are constantly many affine comparisons. Each quote is active on an interval. Independently there are $O(k)$ service pieces, each winning on at most one interval within its domain.

The two price scales behave differently as the menu grows.

* At $f=1+7N/2$, $k=48N$, $4/3\le p\le5/3$, the true interior price including $p$ is [the 232 remainder](campaign63_observations_dates.md#interleaving-actual-prices) at $f'=6+7N/2$ minus one. Indeed the balance indices and both rounded branches coincide after that shift. The endpoint terms cannot intervene. With common outside base $5+f$, reduce each noncap increment in the earlier construction by six to compensate the service and base changes. The intercepts remain positive and the cap still clears the service. Thus the same sharp order $\Theta(\min(N,q\sqrt N))$ holds for $q\ge2$.
* At $f=1+2N^2$, $k=8N$, $N\le p\le 2N$, even arbitrarily many **integer-slope** quotes give only $O(\sqrt N)$ components. Here $1\le E'\le5$. Only a bounded number of distinct slopes 0 through 6 can matter in that range of slopes. Larger slopes form one initial portion of the lower envelope, on which the difference from $E$ increases at speed at least two. The width-two band then covers only bounded length in $p$ and hence in $x$ as $|dx/dp|\le2$. Negative slopes, if allowed, work the same at the other end. The matching two-quote lower bound is the original LXI construction. The price tests return one common base and a single additional quote at both scales on $N=64$.

Consequently fixed menus cannot produce linear growth on this word under any common positive movement rate. For 232 the comparable all-window question remains open.
