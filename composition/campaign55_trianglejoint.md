# When the active arc ends at the global jump

On the [Pascal triangle enclosure surface](campaign54_metric.md) let both real origins $m,n$ vary. The two events that looked close in the $m=16$ section **coincide exactly once on the continued endpoint sheet for $10\le m\le19$**, comparing with the endpoint B triangles through J or H. The proposed search between 16 and 19 finds a different crossing. Neither coincidence is a three-way tie of distinct enclosing triangles.

| Origin $m$ | Origin $n$ | Width | Event | Slightly smaller $m$ | Slightly larger $m$ |
|---:|---:|---:|---|---|---|
| 10.200184883221 | 21.788740803129 | 3.698885519397 | A reaches the endpoint exactly as B wins | I to J | I to E to J |
| 17.649818947352 | 26.602852844697 | 4.677544229523 | J and H both touch B exactly as B wins | E to J to H | E to H |

Read each row locally in order of increasing $n$. At the central $m$ the intervening interval has length zero. I and E describe the same triangle on their common boundary. Likewise J and H describe the same triangle where the line through R hits both of those points. **A and B remain distinct** at both events. In each neighborhood there is one maximizing triangle off the jump and exactly two on it. At $m=16$ the three events still occur separately at $25.15661596$, $25.62584830$ and $28.99042062$.

## Local equations and a global exclusion

Use the [previous notation and ten boundary arcs](campaign54_metric.md#why-these-triangles-enclose-the-entire-family). In projected coordinates $F_U(a,b)=(a-\alpha_U)(b-\alpha_U)+\rho_U$, $f_U(a)$ gives its other root and $x<t<c$ are the three abscissae. A has $x,c$ through Z,P and $t=f_R(x)$. B has $x,t$ through $L,R$ with $L=J$ or H and $c=f_P(x)$. Set $Q=m+w$, $u=1+1/(Q+1/2)$ and
\[
 v_*=(Q+1/2)\left(u(t+c)/(1-tc)\right)^2-1/2 .
\]
For A take $S_A=W(Q,\max(n,v_*))$ and use the interior tangent equation for I or the endpoint equation for E. Throughout the two small neighborhoods B uses $S_B=W(Q,n)$. Its $v_*-n$ at the first event is approximately $-.05447$. E, J and H use $F_S(t,c)=0$. Solve E and J simultaneously with $v_*-n=0$ on A for the first row and $F_H(x_B,t_B)=0$ on J for the second.

[The event proof](fiftyfive/trianglejoint.py) isolates each solution by contraction at radius $10^{-42}$. It also verifies strict signs over a box of radius $10^{-9}$, including signed width brackets for each branch when the two parameters move by at most $10^{-11}$. The root equations have negative width derivatives. The derivatives of $v_*-n$ along I,E in $n$ are strictly negative at the first event. At the second, J's H-slack decreases along J and H's J-slack increases along H. Thus for each family A or B there is one admissible branch across its own contact change. Coincidence of the roots there follows from tangency or collinearity. The other enclosure signs use the ten arcs exactly as in LIV. In particular $v_*<n+w$ throughout. Compare the admissible roots by taking the larger width.

The subtlety in proving global optimality is that **the two candidates may require different S witnesses**. At the chosen width both satisfy $F_{S_i}(t_i,c_i)\le0$, strictly for the loser. For B use the fixed L valid at its own root as a necessary test even if its other slack changes later. For A the active residual changes formula at $v_*=n$ with identical sign on that boundary. The tangent equation has the sign of the interior slack, by comparing the positive linear form to its ellipse maximum. Strict decrease of both equations with width therefore gives the asserted signs.

The [lens argument](campaign54_metric.md#global-exclusion-without-bins) with either S forces boundary vertices and $r<t<s$ for each witness. Here $r=\alpha_R$, $s=\alpha_S$. For $U=P,Z$ and $V=L,R$ the necessary inequality is
\[
 (t-\alpha_V)(s-t) F_U(f_V(t),f_S(t))\le0 .
\]
Use the following four tests, with $t_0=(t_A+t_B)/2$.

| Interval | V | U | S |
|---|---|---|---|
| $[r,t_B]$ | L | P | B |
| $[t_B,t_0]$ | R | P | B |
| $[t_0,t_A]$ | R | P | A |
| $[t_A,s_A]$ | R | Z | A |

Each left side is strictly concave since $F_U(\alpha_V,s)>0$. Both midpoint tests give strictly positive $F_P$, including when the contacts have separated. The outer tests at $r,s_A$ are strictly positive, using the limit after multiplication at $s_A$. At $t_i$, $f_S(t_i)\le c_i$ and $f_V(t_i)=x_i$, so the left side is nonnegative, strictly positive for the loser. This excludes every remaining open interval. Equality forces both other vertices by the two bounds and the chord test. The touching points lie inside the respective sides, precluding a smaller triangle before enlargement to the boundary. Holding either maximizer fixed, P immediately fails on increasing the width. Nesting excludes all larger widths.

## Transversality and continuation

For the branch equation $g=0$ use $(w_m,w_n)=-(g_m,g_n)/g_w$. In all comparisons $w_{B,n}-w_{A,n}>0$, so the jump graph has slope $(w_{A,m}-w_{B,m})/(w_{B,n}-w_{A,n})$. The corresponding contact graph for slack $h$ has slope $-(h_m+h_w w_m)/(h_n+h_w w_n)$.

| Event | Contact slope | Jump slope using the first branch | Using the other branch |
|---|---:|---:|---:|
| A endpoint | .629556 | .732068 to .732078 | .732067 to .732080 |
| J and H | −1.209513 | .580188 to .580200 | .586349 to .586362 |

The slope order proves the stated local sequences by the implicit function theorem. At the first event the I and E gradients agree by stationary contact. The jump graph at the second has a corner.

To test uniqueness of the first event, [continue](fiftyfive/endpointcurve.py) the E equation and $v_*-n=0$ in $(n,w)$, before testing which branch wins. The [contraction test](fiftyfive/_proofbox.py) uses a rational center and an approximate inverse $U$. For half-width $d$ in each variable and $m$, require each row sum of
\[
 |Ug(\text{center})|/d+\sup|U g_m|+\sup |I-Ug_{n,w}|\,\mathbf 1
\]
to be below one, where $g$ now denotes the two equations. The last two terms use the full box. This contracts in $(n,w)$ for every $m$ in the slab. Separate radius $10^{-8}$ isolations at the center and both ends lie inside it. Each neighboring pair shares the endpoint isolation. The first 256 slabs cover $[10,11]$ and another 343 cover $[11,19]$. The local first event lies in the slab centered at $10+103/512$, as checked by the [tests](../test_composition55_trianglejoint.py).

Along this curve the common endpoint witness is valid for comparison. On $[10,11]$ the LIV divided difference $\Delta_J$ goes from negative to positive with derivative at least $.000011150798$ and the H alternative fails its opposite slack. On $[11,19]$ both divided differences are positive by a center enclosure plus the along-curve derivative bound. This proves uniqueness for the continued sheet and these endpoint competitors. The local global-optimality proof does not classify the full two-parameter plane or additional disconnected sheets.

[Event intervals](../artifacts/campaign55/trianglejoint.json) use 36 decimal places for the centers, 30 for the triangles, 24 for the endpoint tests, 10 for partial derivatives, 14 for lower bounds on guards, 8 for slopes and 40 for the old section. [Continuation](../artifacts/campaign55/endpointcurve.json) gives the maximum contraction rounded down in units $10^{-10}$, the minimum J derivative in $10^{-12}$, and the sample origins and differences in $10^{-7},10^{-10}$. Contraction numbers at isolated points use $10^{-12}$. The old 54 irrational brackets and incompatible conjugates are rechecked directly. The [Fox-H boundary control](campaign54_fox.md) also replays unchanged. Its isolated, flat and missing cases show why the geometry of the equality set matters before counting intervals. Here an endpoint can remain on the stationary sheet long after global optimality has switched, so the converse test needs the extra competitor.
