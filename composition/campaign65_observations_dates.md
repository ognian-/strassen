# The first and last 443 on the 232 service word

[Forecast](campaign65_observations_forecast.md) · [Earlier window](campaign62_observations_dates.md) · [Bellman tests](sixtyfive/observations_dates.py) · [Results](../artifacts/campaign65/observations_dates.json)

For every $k\ge2$ and all nonnegative start and mismatch fees the First price on **232** reduces to a fixed number of endpoint comparisons and two integer balances. At any positive movement rate and with $q$ outside quotes counting the cap, the number of strict winning components is **$O(\min(k,q\sqrt k))$ for integer slopes**, matching the [order already attained](campaign63_observations_dates.md#interleaving-actual-prices) for $q\ge2$. The qualifier matters. If fractional slopes are allowed, one slope $3/2$ plus the cap gives $\Theta(k)$.

## The exact formula

Write $p,f$ in units of one movement, whose original fee is $w>0$. Subtract $6+w(2f+k+p)$ from the First price and divide the rest by $w$. Use good states $223,224,332,334,442$ and a single bad state $443$. Let $A,B,C,D,E$ be their good-only continuation prices with the baseline of $6+2wf$ removed and in movement units, **before** removing movement and start charges. Initialize by $(0,0,-f,0,0)$. Write $V$ for the continuation leaving 443 without counting its immediate stop. Use the actual [interruption geometry](sixty/observations_faces.py).
$$
\begin{aligned}
 A'&=\max(2+2p,1+p+B),\\
 B'&=\min(\max(2-f,1+A),2+D),\\
 C'&=\min(2+2p+E,\max(2+2p,1+p+D)),\\
 D'&=\min(\max(0,2-2f,1+C),2+B),\\
 E'&=\max(0,2+C),\\
 V'&=\min(2+A,\max(2-f,1+E)).
\end{aligned}
$$
In the $E'$ line $2+C\ge2-f$ covers the best external $2-2f$ payment. Each minimum is over returning edges, after the cheapest outsider completion on that edge. For example $334\to332$ permits completion 232, costing two movements and no mismatches. The other good edge returns to 224 at movement cost two, with the same best completion. This explains the two terms in $D'$ including the immediate stop. These recurrences charge even expensive early completions.

The reduced price is the minimum of
$$
\begin{gathered}
 A_k-k-p,\ B_k-k,\ C_k-k-p,\ D_k-k,\ E_k-k,\\
 \max(f-2/w,V_k)-k,\qquad \max(f,1),\\
 \min_{1\le j<k}\{\max(f,V_j)-j\}.
\end{gathered}
$$
The first line covers no 443. Only the two starts lacking a 4 avoid its opening charge. Every first return and completion fills the procurement bill. At length at least two the reduced initial stops of the good states are dominated by their own continuation terms. A sole initial 443 has a real **two-unit** saving on immediate stop, giving the $2/w$ above. The single-move case is excluded because the initial 334 stop too can have a procurement saving.

If the final 443 occurs later, at least one start has been billed and the prefix costs at least one movement per step. Entry from 442 forces the two-movement completion 433, leaving one extra above the movement baseline. Entry from 223 costs at least one extra movement directly. The last bad stop therefore contributes $\max(f,1)-j$ with $j$ moves left. When $j>0$, $V_j\ge1$ covers that extra. Attain the bound by alternating 442 and 443 until the desired date, ending at 443. The other completion 242 on the way back to 442 and all earlier stops fit. This checks both boundaries of the service period. The [paid first enable](campaign63_observations_dates.md#the-first-activation) adds its single bill as before.

## Two regimes for the balance

For $0\le p\le2$, **every entry including $V$** at layer $j\ge9$ is that at $j-2$ plus $2+p$. Here is a verification. Put $u=(1-f)_+$. At one step $B_1=1+u$, $D_1=2u$ and $A_1=C_1=2+2p$. Then $B_2\ge2$, $D_2\ge3$, and from layer three $B,D\ge1+p$ by the recurrence. Also $E_i\ge D_i+1$ for $i\ge2$. Thus from layer four $A_j=1+p+B_{j-1}$, $C_j=1+p+D_{j-1}$. For $j\ge5$,
$$
 B_j=\min(2+p+B_{j-2},2+D_{j-1}),
$$
and similarly with $B,D$ exchanged. At $j\ge6$ expand the last term as the minimum of $4+p+D_{j-3}$ and $4+B_{j-2}$. Both are at least the first term. This proves the period for $B,D$, then $A,C$, then $E$ and $V$.

For $p\ge2$ one has
$$
 (B_j,D_j)=(2j-2,2j-2)+
 \begin{cases}(1+u,2u)&j\text{ odd},\\(2u,1+u)&j\text{ even} .\end{cases}
$$
Indeed $B_2=2+D_1$ and $D_2=2+B_1$. For $j\ge3$ the competing terms cost at least $2+p$ plus the same entry two dates earlier. The lower bound for $C_{j-1}$ used here follows from $E_i\ge D_i$ also at $i=1$. Consequently for $j\ge4$ with $z=D_{j-3}$,
$$
 V_j=\min(\max(4+2p,5+p+z),\max(5+2p,4+p+z)).
$$
The $A,C$ formulas in this regime retain their maxima with $2+2p$. Thus each parity and branch takes the minimum over allowed $j$ of a decreasing line against an increasing one, each of unit absolute slope in $j$. Outside the balance index only the nearest feasible endpoint matters. Inside, take the neighbouring indices. All first and last fragments are priced separately.

## Counts on the whole price axis

On $[0,2]$ each parity gives balances of the form
$$
 p+\min_{0\le i\le m}\max(F-2i,A+bp+ip)
$$
on a bounded number of affine pieces, since the base layers have bounded depth. For $x=(F-A-bp)/(p+2)$ interior, rounding to the lower integer bounds the error above $p+F-2x$ by two. Against any affine quote, a crossing therefore requires $|2x^2+Cx+D|\le 2(m+|b|)$ as in the [233 proof](campaign64_observations_dates.md#a-global-bound-for-a-fixed-number-of-quotes), upon multiplying by $x+b$. Here $b$ is bounded, and the zero of the multiplier can be treated separately. Completing the square gives intervals of combined length $O(\sqrt k)$. A constant balance index requires only bounded work. Consecutive integer indices admit boundedly many affine comparisons. This gives $O(q\sqrt k)$, and each individual index has boundedly many affine pieces, each winning against a concave envelope on an interval, giving $O(k)$ as well.

At $p\ge2$ each late term including the opening $p$ has slopes 1, 2 and 3. Against a single integer-slope quote only slope 2 needs attention. Subtract $2p$. For a fixed parity the two inequalities on the variable slopes loosen monotonically as $j$ increases. The third, constant-in-$p$ comparison only determines which $j$ are eligible. Hence the largest eligible $j$ alone suffices on each branch. This gives $O(q)$ in this range, including the bounded number of endpoint pieces.

For a control outside that tariff take $w=1$, $f=N$, $k=4N$ and $N/6\le p\le N/4$, $N$ large. Then $f$ dominates $5+2p$. Each odd interior $j\ge5$ is dominated by the next even $j$ when available. The interior expression before the added $p$ on even indices is $\max(N-j,p+j-4)$. Small indices and endpoints are larger by order $N$. The optimum including $p$ is
$$
 3p/2+N/2-2+\operatorname{dist}((N+4-p)/2,2\mathbb Z).
$$
Use outside base $5+N$, the original cap $(k+1)p$, and increment $1+N+k+N/2-2+1/2+3p/2$. This gives alternating strict intervals through the entire range. Direct Bellman prices at $N=64$, $p=12,14,16$ give signed differences $1/2,-1/2,1/2$. The archive separately tests the full formula on 640 prices and both movement fees. The half-slope gain therefore depends on changing the permitted quote, even with no change to the physical service.
