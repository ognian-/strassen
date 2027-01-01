# The Pascal crossing continues after it loses its peak

[Movement](campaign61_movement.md) · [Prediction log](sixtyone/movement.md) · [Intervals](sixtyone/movement_ridge.cpp) · [Robust prices](sixtyone/movement_ridge.py) · [Record](../artifacts/campaign61/movement_ridge.json) · [Checks](../test_composition61_movement_ridge.py)

Follow the simultaneous $S,B$ contact of the [Pascal width study](campaign60_movement_pascal.md) for $36\le n\le40.75$. **Both the origin $m=M(n)$ and the width $u=U(n)$ decrease strictly on the whole curve. Yet the width is a strict local maximum in the transverse $m$ direction only above $n_0=36.667056\ldots$.** Below and at the threshold the enclosure strictly improves somewhere arbitrarily close on the right. Two later releases change the supporting point while preserving transverse maximality.

| Event | $n$ within $10^{-6}$ | $m$ within $5\cdot10^{-6}$ | $u$ within $2\cdot10^{-6}$ |
|---|---:|---:|---:|
| Horizontal derivative vanishes | 36.667056 | 44.383496 | 5.731014 |
| Tangent enters at $m$ | 38.015796 | 39.588156 | 4.879597 |
| Tangent exits at $m+u$ | 40.382693 | 31.512283 | 3.717798 |

These are local peak claims on the continued curve. On the old rectangle the stronger global-in-section result still applies. The two releases here are on a different route from the [formal T path](campaign60_movement_pascal.md#the-two-releases), where a curvature jump of $+0.0017632919\ldots$ was followed by a first-derivative jump. The old independent sections at $m=40$ and $n=37.8$ retain their opposite derivative tests.

## Contacts and the first strict comparison

Use the [same notation and ten boundary arcs](campaign60_movement_pascal.md#an-exclusion-test-surviving-the-old-lens-failure). At each $m,n,u$ take $x,c$ from $Z,P$, put $t_*=(5+2\sqrt6)x$ and compute $v$ from $x,t_*$. Clip $v$ into $[m,m+u]$ to give $a$. Set $L=W(a,0)$ and $t=f_L(x)$, equal to $t_*$ at interior contacts. Write
$$
 f=F_S(t,c),\qquad g=F_B(t,c).
$$
The two equations defining the continuation are $f=g=0$. Clipping gives the correct support for the first ellipse. For a fixed $x$, the unconstrained tangent gives the least $t=f_{W(a,0)}(x)$ at $v$. To check the right release, at $a=m+u<v$ the maximizing ratio $d/3$ for $d=(x+t)/(1-xt)$ must be below $1/\sqrt{2a+1}$. At $t_*$ it already is. Increasing $t$ to equality would make the full ellipse fail, since
$$
  (1+xt)^2-(1-xt)^2-(x+t)^2/3=-(t^2-10xt+x^2)/3<0.
$$
The violating support there is precisely $W(a,0)$. Its slack strictly decreases in $t$, so the endpoint solution lies strictly between. The left release is the original monotone ratio test. At both events tangency makes the first derivatives agree.

The guard checks give the other arc inequalities, all fourteen nonincident lower corners and the straight-side exclusions. The old strengthening $r<t$ fails **throughout**. At the intersection the $S$ equation alone gives the [two concave quadratics](campaign60_movement_pascal.md#an-exclusion-test-surviving-the-old-lens-failure) for exclusion, using $P$ up to $t$ and $Z$ from $t$ to $0.34$. The only feasible middle parameter is $t$ and all vertices are forced. Increasing $u$ loses the $P$ contact, so nesting gives the exact maximum width for that $m,n$.

## Why an apparent failure of the $B$ test is harmless

Subscripts here hold the other coordinates fixed. At each joint contact $f_m>0$ and $f_u,g_u<0$. Vary $m$ to the left at fixed width. The $S$ slack is negative and the same two quadratic tests are now strict even at $t$, excluding the width. To the right $g_m$ determines the answer, but the $B$ test alone has a defect.

For $V=S,B$ set $p_V=\alpha_V$ and
$$
 H_V(y)=F_Z(f_L(y),f_V(y)),\qquad
 K_V=\frac{l-x}{t-l}(c-z)+\frac{c-p_V}{p_V-t}(x-z).
$$
At a contact $K_V=\partial_y H_V(t)$. The sign of $K_B$ changes. Restricting the old fixed $1/1000$ comparison to its positive regime would cut off the continuation too soon.

Suppose $g_m<0$. With a positive displacement $h$ in $m$ and the original $u$, the $B,P$ quadratic excludes all $y\le t$ in the necessary range. At its left endpoint $f_B(\mathrm{lo})<p$ and at $t$ the negative $g$ forces $f_B(t)<c$. Here and below $t$ follows the displaced contacts $Z,P,L$. Any surviving $y$ approaches $t$ by compactness and the strict $S,Z$ test away from $t$. Write $y=t+e$, $e\ge0$. At the moving lower limit,
$$
 H_V(t)=(x-z)F_V(t,c)/(p_V-t).
$$
Set $A=f_m/(p_S-t)>0$ and $D=-g_m/(p_B-t)>0$ at the joint contact. Since $K_S>0$, $H_S(y)\le0$ forces $e=O(h)$ with $\limsup e/h\le(z-x)A/K_S$. But
$$
 H_B(y)=(z-x)Dh+K_B e+o(h).
$$
Either $K_B>0$ or the strict bound $D K_S+A K_B>0$ holds. Both alternatives contradict $H_B(y)\le0$. Thus the right also loses. At the isolated zero of $g_m$ the fixed-width second derivative $g_{mm}>0$ instead. For $n\le n_0$ both $f,g$ are strictly positive immediately to the right, and all other required inequalities persist. Increasing width slightly preserves feasibility. This proves the claimed transition, including its endpoint.

## Interval certificate

Cover five overlapping sections by dyadic intervals in $n$. The first three use $a=m$ on $[36,36.5]$, $[36.5,36.75]$ and $[36.75,38.125]$. The fourth uses $a=v$ on $[38,40.5]$. The last uses $a=m+u$ on $[40.375,40.75]$. These formulas continue across the overlap before clipping. At half-width $h$ bound the preconditioned fixed-point map in a box of radii $5h,h$ for $m,u$. Each row sum includes the center residual, derivative in $n$ times $h$, and the derivative of the iteration in $m,u$ times their radii, divided by the output radius. Require this to be less than one. Contract the shared endpoints in common boxes of radius $2^{-22}$. The box at $37.8$ also contains the earlier high-precision peak in its interior.

Differentiate the system on each closed box. Throughout, $M',U'<0$, and both $v-m$ and $v-m-u$ increase. In the second section nested differentiation gives $d g_m/dn<0$ **along the curve** and $g_{mm}>0$ in the fixed section. Elsewhere the sign of $g_m$ is checked directly. The three event brackets have width $3\cdot2^{-22}$. A single additional box at each meets all covering sections, with its coordinate box contained in every relevant tile and the endpoint isolations contained in it. The two support formulas agree identically at a release, so uniqueness attaches the pieces there.

The 2,890 tiles use outward IEEE binary64 intervals without contraction or fast math. The archive writes the three brackets in units of $2^{-22}$ and their $m,u$ bounds in millionths. The iteration ratio uses $10^8$, guard and derivative bounds $10^{12}$. The ordered ranges are $M',U',f_m,g_m,f_u,g_u,(v-m)',(v-m-u)',K_S,K_B,D K_S+A K_B,dg_m/dn,g_{mm},t-r$. The two second derivatives are calculated only in the second section. Elsewhere those two entries are unused.

## The price of correlated origin shifts

Choose $m$ before a shift of magnitude at most $d$ in each origin, centered at $n=37.8$, keeping every shifted point in the old rectangle. The [four partial derivative bounds](campaign60_movement_pascal.md#a-whole-interval-of-peaks) make this a sharp decision experiment. With common shifts both branches decrease along the diagonal. With opposite shifts the decrease in $n$-direction still dominates the horizontal contribution. Thus both laws are worst at $N=37.8+d$. Their optimal centers are $M(N)-d$ and $M(N)+d$ and both yield $U(N)$. With independent shifts the worst width instead equals
$$
 \min\{u_S(m-d,N),u_B(m+d,N)\}.
$$
The optimum occurs at their unique equality. These are adverse corners of a single uncertainty rectangle. No new shape is substituted into the enclosure.

| $d$ | Best common center | Best independent center | Width loss from independence | Regret if the rule is hidden |
|---|---:|---:|---:|---:|
| .01 | 40.298186702 | 40.312303498 | .000430250 | .000303809 |
| 1/32 | 40.202028139 | 40.245883124 | .001360318 | .000955684 |
| 1/16 | 40.060838304 | 40.147785445 | .002766646 | .001929086 |

In the last column choose one center before knowing whether the common or independent rule applies. Between the two optimum centers the common guarantee decreases on $B$ and the independent guarantee increases on $S$. Outside this interval moving toward it improves at least one objective without sacrificing the other. Equalize the two shortfalls from the separate optima. The signed equations give the displayed strictly positive regret. One bit before choosing the center removes it. No bit after choosing can do so. Widths and centers are isolated in the archive at scale $10^{16}$.

This returns a timing test to the [earliest Collatz menu](campaign61_movement_zero.md). Keeping a common perturbation and allowing different perturbations at two contacts give different worst admissible choices even with the same marginal ranges. At a fixed initial zero each competing reference must use the **same offset**. Independently optimizing its offset would let any shorter offer in band reach its threshold. Conversely the earlier stopping calculation suggests exposing just the extremizing contact before choosing the origin. A law can be hidden even though the current contact is known. A next test is to give only that contact bit under a strict cap on changes of the shift sign.
