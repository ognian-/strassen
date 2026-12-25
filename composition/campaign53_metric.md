# Campaign LIII · Which geometric limits are attained?

[Triangle certificates](../artifacts/campaign53/tangencies.json) · [Wheel certificates](../artifacts/campaign53/wheel.json) · [Derivative tests](../artifacts/campaign53/slopes.json) · [Earlier bounds](campaign52_boundaries.md)

## Real transitions for the six Pascal boxes

Take one triangle inside the unit disk with $X+Y\ge1$ throughout. It must simultaneously enclose all four transformed points
$$
 W(a,b)=\left(\sqrt{\frac{a+1/2}{2+a+b}},\sqrt{\frac{b+1/2}{2+a+b}}\right),
 \quad a=p+\delta v,\quad b=0\text{ or }v,\quad \delta\in\{0,1\}
$$
for $p\in[m,m+w]$ and $v\in[n,n+w]$. The following lower endpoints have **strict rational witnesses**. Adding $10^{-30}$ to any one gives **impossibility even for closed real triangles**. The precise threshold in between has just one real enclosing triangle. It touches on all three edges. It has no realization with three rational vertices.

| $m$ | $n$ | Lower endpoint | Remaining triples of boundary bins | Contact on the second upper edge |
| ---: | ---: | ---: | ---: | --- |
| 16 | 15 | 7.289179343231826855386255890546 | 13 | interior, $v\simeq21.76634$ |
| 18 | 15 | 7.801230250958003360296895955607 | 9 | interior, $v\simeq22.10702$ |
| 19 | 15 | 8.040645811782822576546410092773 | 9 | interior, $v\simeq22.25908$ |
| 16 | 32 | 3.313608289841212171251026518717 | 22 | endpoint |
| 18 | 32 | 3.694683947694601998750056809185 | 20 | endpoint |
| 19 | 32 | 3.887495891963459229433341524997 | 14 | endpoint |

### Following the contacts

Write $D(t)=(1-t^2,2t)/(1+t^2)$ and let $x<t<c$ be three parameters in $(0,1)$. For the chord with endpoints $D(a),D(b)$ put
$$
 h(a,b;W)=1+ab-(1-ab)X-(a+b)Y.
$$
The two upper edges require $h(x,t),h(t,c)\ge0$ and the lower one $h(x,c)\le0$. For $W=(X,Y)$ put $\alpha_W=Y/(1+X)$, $\beta_W=(1-X)/(1+X)$, $F_W(a,b)=h(a,b;W)/(1+X)$. Then
$$ F_W(a,b)=ab-\alpha_W(a+b)+\beta_W,\qquad
 f_W(t)=\frac{\alpha_Wt-\beta_W}{t-\alpha_W} $$
gives the other endpoint at a contact. Use $P=W(m,n+w)$ and $R=W(m+n+w,n)$ in both cases.

* At $n=15$, the line through $Z=W(m+n+2w,0)$ and $P$ gives $x,c$. Set $t=f_R(x)$. The second upper edge must support the ellipse with $u=1+1/(m+w+1/2)$ and $uX^2+Y^2=1$. The last equation is
  $$
  (1+tc)^2-(1-tc)^2/u-(t+c)^2=0 .
  $$
  The contact $S=((1-tc)/u,t+c)/(1+tc)$ occurs at $p=m+w$. Inverting the ratio $Y/X$ verifies that its $v$ is strictly between the endpoints.
* At $n=32$, use $Z=W(m+w,0)$ and $S=W(m+w,n)$. The line through $Z,R$ gives $x,t$. Set $c=f_S(t)$. The last equation is $-h(x,c;P)=0$.

[The verifier](fiftythree/tangencies.py) brackets the final equation with strict opposite signs. All divisions, square roots, endpoint orders and contact locations are certified on the **whole final interval**. Existence follows by continuity. The bisection need not presume that a longer interval contains only one zero. For $n=15$ the prescribed contacts $Z,P,R$ hold even at the upper end of the bracket. Every other corner passes there too. Its active tangent test is strictly negative. This is a concrete false positive for a corner-only rule.

For completeness, interior extrema reduce to the ten arcs of [LII](campaign52_boundaries.md#why-endpoints-alone-are-insufficient). The inverse uses $1-X^2-Y^2=1/(2+a+b)$, so an open parallelogram maps to an open set. At fixed $b$ the ellipse has coefficients $(1,1+1/(b+1/2))$. For $a=p+\delta b$ the coefficients are $(1+1/g,1-\delta/g)$ with $g=p+(1-\delta)/2$. For the positive normal $(d,e)=(1-ab,a+b)$ of a chord, a minimum occurs at an endpoint. Check also a possible maximum at $X^2=(d/u)^2/(d^2/u+e^2/v')$ for an ellipse $uX^2+v'Y^2=1$. All unlisted contacts have strictly positive slack. The equalities above follow from incidence and the last equation. An interval merely containing zero would be insufficient.

### Why there is no other enclosing triangle

Enlarge each triangle from an interior point until all vertices are on the boundary of the circular segment. The old triangle stays inside the new one. [The localization](fiftythree/_arcs.py) uses four points from the smaller width rounded down to three decimal places. They are $Z,R,P$ and $W(m+w,v)$, with $v=21.8,22.1,22.3$ respectively in the first three cases and $v=n$ otherwise, all evaluated at that smaller width. Split the curved arc into 256 equal parameter bins and the straight side into 256 linear bins. For any proposed forward edge the arc from the end of its first bin to the start of its second is contained in the arc actually cut off. Reject only if this smaller cap already excludes a required point, allowing every ambiguity of a point enclosure. Test all three arcs in cyclic order including the wrap. This retains the counts above. All retained triples have distinct bins on the curved arc, with $x,t,c$ in three disjoint ranges.

For instance, $(19,15)$ requires $256x\in[7,10]$, $256t\in[75,77]$, $256c\in[117,119]$. In each case use the certified ranges for that box and now the four **true** contacts at a root. For a first upper contact $L$ chosen below, $\alpha_L<t<\alpha_S$, so any admissible triangle has $x\ge f_L(t)$ and $c\le f_S(t)$. Every lower witness $H$ has $x<\alpha_H<c$. Relaxing $x,c$ to the displayed bounds can only decrease $F_H(x,c)$, hence
$$
 G(t)=(t-\alpha_L)(\alpha_S-t)\,F_H(f_L(t),f_S(t))\le0 .
$$
This is quadratic. At $n=15$ take $(L,H)=(R,P)$ on the left of the proposed middle parameter and $(R,Z)$ on the right. At $n=32$ take $(Z,P)$ and $(R,P)$ respectively. The archived intervals certify negative quadratic coefficients in all twelve cases and strict positivity at the corresponding outer ends of the middle range. At the proposed parameter $G=0$ by exact incidence. Strict concavity excludes both open sides. Equality forces both other parameters too. If an original vertex moved during enlargement, it is interior to the enlarged triangle. A triangle with such a vertex and its other two vertices on the remaining rays cannot contain all three relative-interior edge contacts of the enlarged one. Thus uniqueness also holds before enlargement.

For a fixed triangle the derivative of the lower slack $-h(x,c;P)$ in $w$ is strictly negative at the root. Consequently this unique triangle already fails for every sufficiently small increase. Nested boxes give impossibility for every larger width. This also proves uniqueness of the root in the verified bracket. Every contact uses an extreme parameter lost at smaller widths. Compactness then gives positive clearance and rational arc approximation. For a constructive check the verifier isolates the root to another twenty places and tests three rational arc parameters at the original lower endpoint over **all** arcs.

### Why rational vertices cannot attain the limit

Suppose all three vertices are rational, so the chord equations are rational as well. If the two squared coordinates of an incident point are rational, the coordinates are rational. Indeed the line has rational nonzero coefficients and nonzero offset, so isolating and squaring one term determines the other linearly.

At $n=15$ the squared support equation makes $u$, and hence $w$, rational. Thus $Z,R$ have rational coordinates. Put $D_0=2(m+n+w+2)$ and $g=2m+1$. From $R$ the numbers $D_0+30,D_0-3$ are 31 times rational squares. From $Z$ the numbers $2D_0-g-33,2D_0-g-36$ are rational squares. If $D_0$ has a denominator divisible by five, its valuation there is even by the first condition. Clear that power by a square. Modulo five a nonzero square and twice that square would both be squares. If $D_0$ is integral at five, each pair differing by three must reduce to $(4,1)$. This requires $D_0=4$ and $g=1$ modulo five, impossible for $g=33,37,39$.

At $n=32$, put $q=m+w$. Each of $Z,R$ lies on the same rational line and on its own rational ellipse with $b=0,32$ respectively. In either description $q=(b+1/2)/Y^2-2-2b$ has degree at most two. If it were irrational the second intersection in each description would give the same conjugate. For the line $dX+eY=L$ and ellipse $X^2+v'Y^2=1$ the other ordinate is $2Le/(v'd^2+e^2)-Y$. The first conjugate estimate lies below 44 and the second above 6,600 in every case. Thus $q$ is rational. Now $S,P$ have rational coordinates, yet $Y_S^2/X_P^2=65/(2m+1)$ is never a rational square.

The [interval library](fiftythree/_bounds.py) rounds each operation outward on integers scaled by $10^{78}$. The archive gives widths in $10^{-30}$, endpoint signs and strict inner slack in $10^{-42}$, and the remaining enclosures in $10^{-24}$ unless stated otherwise.


## Three sharp inequalities for the tangent wheel

Normalize the hub radius to one. The four positive rim radii are free, with the [LII tangent-triangle conductances](campaign52_boundaries.md#one-linear-inequality-separates-the-entire-wheel-interval). This model prescribes the local triangle weights. It imposes no extra planar embedding or angle-sum condition. Eliminate the hub and write $c_{ij}$ for the positive conductance between boundary labels. Distinguish terminal 3 and write $E=c_{03}+c_{13}+c_{23}$. The results apply to the following three support functions.

| Quantity | Sharp upper value, displayed to about 13 places | Attainment |
| --- | ---: | --- |
| $E+c_{13}$ when 1 is opposite 3 | $4\sqrt{\varphi(2-\varphi)}/(1+\varphi)=1.201132424003$ | finite, alternating radii $1,\varphi^{-1},1,\varphi^{-1}$ |
| $E$ in every order | $1.0781113290878\ldots$ | finite, unique up to relabeling |
| $E+c_{13}$ when 1 is adjacent to 3 | $1.6094370741197\ldots$ | only as the radius opposite 3 diverges |

Here $\varphi=(1+\sqrt5)/2$. For the last two numerical constants the exact definition is the unique maximizer's value in the indicated parameter box, characterized by the stationary equations below. The rational enclosures have length $10^{-46}$.

**Order matters for the first separation.** For the two-interior template throughout $r_4\in[0.50950,0.51050]$, $E+c_{13}$ lies between 1.42578 and 1.43058. With the new order this one scalar can even be matched. At equal rim radii four, all spokes and rims give $E+c_{13}=31/30$ for an adjacent pair. Continuity along a path to the third row gives every intermediate value. Yet **the degree $E$ alone separates the entire template from the convex hull of all wheels in all orders**. The template gives $E>1.14145$. This also rules out limits and arbitrary probability mixtures. [The direct interval check](fiftythree/wheel.py) starts from the six face weights and eliminates the two interior vertices successively, over the whole interval at once.

### Fixed order, an analytic maximum

For an incident pair of radii $x,y$ put $\rho=\sqrt{xy/(1+x+y)}$. The spoke contribution at $y$ is $\rho/(1+y)$, the rim contribution $\rho/(x+y)$. Fix $x$ and put $r=x/(1+x)$. Define
$$ a(z)=(1+\sqrt{1+8z})/2,\qquad
 f(z)=\frac{\sqrt{a(z)(2-a(z))}}{1+a(z)}. $$
Maximizing the two contributions separately in $y$ gives $f(1-r)$ at $y=1/a(1-r)$ and $f(r)$ at $y=x/a(r)$ respectively. Differentiating gives $1-y=2(1-r)y^2$ for the spoke and $1-y/x=2r(y/x)^2$ for the rim. Each maximum is unique.

Write $s_i$ for the total spoke at $i$. For opposite 1 and 3, the star term in $E+c_{13}$ is $s_3(s_0+s_2+2s_1)/\sum s_i$. This increases in both $s_1,s_3$. They have the same upper bound $M=f(1-r_0)+f(1-r_2)$, where $r_i$ now denotes the transformed radius. Substituting it for both gives exactly $M$. The two rims add at most $f(r_0)+f(r_2)$.

To maximize $f(r)+f(1-r)$ take $r>1/2$, $a=a(r)>b=a(1-r)$, $q=a+b$ and $P(a)=(1+a)^4a(2-a)$. Then $f'(r)=-2/\sqrt{P(a)}$. Using $a^2+b^2-a-b=2$,
$$
 \frac{P(a)-P(b)}{a-b}
 =\frac{(q-2)(q+1)(q^3+q^2-12q-16)}4<0.
$$
Indeed $3\le q\le 1+\sqrt5$ by concavity, and the cubic is increasing there and negative at the right end. Thus the sum decreases past the midpoint. Both neighboring radii must be one, and their two separate maxima then hold simultaneously at $y=\varphi^{-1}$. This proves the first row including the equality case.

### A global localization followed by a local derivative proof

Fix cyclic order $(0,1,2,3)$. For the adjacent case call the extra edge $03$ by exchanging labels. Set $u_i=r_i/(1+r_i)$ for actual radii $r_i$. For adjacent $a,b$ in these coordinates write
$$
 w=\sqrt{ab/(1-ab)},\quad J=a(1-b)+b(1-a),\quad
 R(a,b)=w(1-a)(1-b)/J .
$$
The two spoke contributions are $w(1-a),w(1-b)$. With $A=s_3,B=s_0,C=s_1+s_2$, the functions for $j=0,1$ are
$$
 F_j=(1+j)R(u_3,u_0)+R(u_2,u_3)+\frac{A((1+j)B+C)}{A+B+C}.
$$
At $j=0$ the unique maximizing $u$ starts $(.2686624761,.6536343667,.2686624761,.2428245332)$. At $j=1$ it starts $(.2478488865,1,.2742491911,.2337088510)$. The exact isolating boxes in the [archive](../artifacts/campaign53/wheel.json) have radius about $10^{-5}$ at scale $2^{36}$, clipped at one. Impose $\partial_i F_j=0$ on all free coordinates and $u_1=1$ for $j=1$.

1. [Integer subdivision](fiftythree/wheel.cpp) covers the entire closed unit cube, using upper bounds valid along sequences from the open cube at singularities. For spokes use also $w(1-a)\le\sqrt{a(1-a)}$. For rims bound $R$ by $\frac12\sqrt{(1-a)(1-b)/(1-ab)}$ at the lower endpoints by AM–GM. The star term increases in $A,B$. After substituting upper bounds choose the endpoint of $C$ according to the sign of $A-jB$. Prune below a certified attainable value or limit.
2. On continuous boxes with nonzero star denominator, exclude also a strictly improving coordinate direction where the domain permits it. For a varying $a>0$, after multiplying by $2a$, the derivatives of the two spoke contributions and the rim are $w/(1-ab)$ times
   $$
   1-a-2a(1-ab),\quad 1-b,\quad
   \frac{(1-b)((b-a)(1-a)-2a^2(1-b)^2)}{J^2}
   $$
   respectively. The three star derivatives in $A,B,C$ have common denominator $(A+B+C)^2$ and numerators $(B+C)((1+j)B+C)$, $A(A+j(A+C))$, $A(A-jB)$. Every box with an ambiguous singularity uses value bounds or is subdivided. A converging subsequence approaching the supremum must have a further subsequence in one leaf. A surviving derivative exclusion would allow a strictly larger value on a continuous coordinate slice, approachable from the open cube. Thus the limit lies in a retained neighborhood. The two partitions have 502,311 and 57,533 leaves, both ending at depth 84.
3. [Interval differentiation](fiftythree/_hessian.py) over those neighborhoods shows $\partial_1F_1>0.08758$ in the second case. Its optimum is on $u_1=1$. In the remaining coordinates the negative Hessian is positive definite with all eigenvalues above $1/1000$. Multiply the radii in the Gershgorin test by the column weight divided by the row weight. The respective weight vectors are $(10,5,10,8)$ and $(10,13,9)$ in free coordinate order. The archived diagonal gaps are lower bounds in thousandths. This proves strict concavity and uniqueness. All free coordinates are interior to the physical cube at the maximum, so the stationary equations hold.
4. For the supplied rational approximation $v$ the free gradient gives $\|v-u^*\|_2\le1000\|\nabla F_j(v)\|_1$ by the negative Hessian bound on the connecting segment. Use this error directly to enclose the sharp value. The archive reports coordinate enclosures at scale $10^{48}$ and a distance upper bound at scale $10^{78}$. In the adjacent case hold the three free coordinates fixed at the optimum and take $u_1=1-1/N$ for $N$ tending to infinity. The verified derivative gives strict improvement in that final interval. Every finite wheel falls strictly short.

## Returning the contact test to Fox-H

[The six purchase optima](campaign53_boundaries.md#a-complete-purchase-classification-for-the-fox-h-panel) each have a unique worst point. Following the contacts gives more than its location. For **every** optimal purchase for every ban, all three tied rows are locally indispensable to the active expression. The least radial gain can be followed up to an explicit first event, including its endpoint.

Let $D$ be the signed maximum row, $N_i$ the three signed ties at the worst point $z$, and $p$ their common ratio there. Define $d=\nabla D/D(z)$ and $g_i=(\nabla N_i-p\nabla D)/D(z)$. Take $\|v\|_\infty=1$. Up to the recorded radius the exact gain after a move of length $s$ is
$$
 \frac{s\max_i g_i\cdot v}{1+s\,d\cdot v}.
$$
Indeed, the four higher mandatory readings stay above the ties, which stay above all lower readings. The same row remains maximal. The prices and signs follow from 392–398 affine inequalities per point. For slack $a$ and gradient $b$, the first possible contact is $a/\|b\|_1$. The two optional ties are in every forced survivor set. Retaining any other higher reading from a bank or a purchase loss only increases the fifth score. The loss and bank realizing the bound are already certified.

| Level | Ties | Radius of the joint inequalities | Minimum first derivative | Pair on a minimizing direction |
| ---: | --- | ---: | ---: | --- |
| 90 | −7,4,31 | $6.99275\,10^{-8}$ | .895240 | −7,31 |
| 91 | −7,12,35 | $7.80930\,10^{-8}$ | 1.148967 | 12,35 |
| 92 | −7,4,35 | $8.50950\,10^{-8}$ | .163740 | 4,35 |
| 98 | −7,18,23 | $2.45352\,10^{-7}$ | .389175 | −7,23 |
| 99 | −7,12,23 | $1.80469\,10^{-7}$ | .389986 | −7,23 |
| 100 | −7,4,23 | $1.40970\,10^{-7}$ | .390300 | −7,23 |

[Exact tests](fiftythree/slopes.py) on each side of the unit square need just endpoints and crossings of two numerator slopes. On each intermediate segment a single affine ratio applies. The same minimizing direction wins at zero and at the joint radius. Each comparison between two candidate directions clears to a linear inequality in $s$, so that direction wins throughout. Omitting **any** tie from this local maximum makes the least first derivative strictly negative in all 18 tests. A rule using only the two visible slopes on the minimizing ray would therefore give the wrong answer in nearby directions. These deletion tests concern the active expression. The purchasing rules and allowable physical losses remain as in the full bank calculation.
