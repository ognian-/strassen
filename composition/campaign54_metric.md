# Campaign LIV · Contact changes and arithmetic thresholds

[Plan](campaign54_plan.md) · [LIII contacts](campaign53_metric.md) · [Continuous transitions](../artifacts/campaign54/trianglepath.json) · [Rational triangles](../artifacts/campaign54/widthguards.json) · [Irrationality certificates](../artifacts/campaign54/widthproof.json) · [Fox-H comparison](campaign54_fox.md)

## A moving origin in the Pascal triangle problem

**There are three different types of change.** The contact reaches an endpoint with continuous velocity of the optimal width. Later the entire optimal triangle jumps. At exactly that origin two different triangles solve the global problem. For $m=16$ a third change alters the derivative of the width while the triangle stays continuous.

Use $m=16,18,19$ separately, with **every real** $15\le n\le32$.
Maximize $w\ge0$ such that a triangle in the unit disk with $X+Y\ge1$ encloses all points
\[
 W(a,b)=\left(\sqrt{\frac{a+1/2}{2+a+b}},\sqrt{\frac{b+1/2}{2+a+b}}\right),
\quad a=p_0+\delta v,\quad b=0\text{ or }v,\quad \delta\in\{0,1\}
\]
for $m\le p_0\le m+w$ and $n\le v\le n+w$. Allow closed contact. The optimum is continuous and strictly decreasing in $n$. The only changes of the active constraints are below. Entries are approximate. Jumps are right minus left. Derivatives use the origin $n$.

| $m$ | Change | $n$ | Width | Change in $w'$ | Change in $w''$ if $w'$ agrees |
|---:|:---|---:|---:|---:|---:|
|16|I to E|25.15661596|4.61339895|0|0.04216516|
|16|E to J|25.62584830|4.48529159|0.00209025| |
|16|J to H|28.99042062|3.76665810|−0.00023734| |
|18|I to E|26.21236370|4.87929902|0|0.04114144|
|18|E to H|26.80729597|4.71642102|0.00178295| |
|19|I to E|26.72415955|5.00522040|0|0.04061289|
|19|E to H|27.38170448|4.82513453|0.00152439| |

### Four rules suffice

Project to $(\alpha,\beta)=(Y/(1+X),(1-X)/(1+X))$. Lines map to lines and the allowed region becomes $\alpha^2\le\beta\le\alpha$. Write $D(a)=(1-a^2,2a)/(1+a^2)$ in the original coordinates. This projects to $(a,a^2)$. A chord through $D(a),D(b)$ has slack
\[
 F_U(a,b)=ab-\alpha_U(a+b)+\beta_U=(a-\alpha_U)(b-\alpha_U)+\rho_U,\quad
 \rho_U=\frac{1}{(2+a_U+b_U)(1+X_U)^2}
\]
for $U=W(a_U,b_U)$. At contact the other endpoint is $f_U(a)=\alpha_U+\rho_U/(\alpha_U-a)$. For vertices $D(x),D(t),D(c)$ with $x<t<c$, the required signs are $F_U(x,t),F_U(t,c)\ge0$ and $F_U(x,c)\le0$. Use lower-case letters for the $\alpha$ of the following points. Put $Q=m+w$ and
\[
 Z=W(Q+n+w,0),\quad P=W(m,n+w),\quad R=W(Q+n,n),
 \quad H=W(Q,0),\quad J=W(m+n,0),\quad S=W(Q,v).
\]

* In **A**, take $x_A,c_A$ from the chord through $Z,P$, and $t_A=f_R(x_A)$.
* In **B**, take $x_B,t_B$ from the chord through $L,R$ with $L=J$ or $H$, and $c_B=f_P(x_B)$.

To specify the last contact, put
\[
 u=1+\frac{1}{Q+1/2},\qquad e=\frac{t+c}{1-tc},\qquad v_*=(Q+1/2)(ue)^2-1/2.
\]
Use A with $S$ at $v_*$ for **I**, solving the tangent equation $2(1-tc)^2/(2Q+3)-(t-c)^2=0$ on $uX^2+Y^2=1$. Use A with $S$ at $v=n$ for **E**, solving $F_S(t,c)=0$. Use B with this endpoint equation for **J** and **H**, named after $L$. In I we have $n\le v_*<n+w$, elsewhere $v_*\le n$.

The changing tests are $v_*-n$, the divided difference
\[
 \Delta=\frac{F_S(t_B,c_B)-F_S(t_A,c_A)}{x_B-x_A}
 =\frac{\rho_R(c_A-s)}{(r-x_A)(r-x_B)}
 +\frac{\rho_P(t_B-s)}{(p-x_A)(p-x_B)}
\]
with a **common** $S$, and the slack of the other point of $\{H,J\}$ on $x_B,t_B$. In A compare with $L=H$ except in E at $m=16$, when $L=J$. A has $\Delta\ge0$ and B has $\Delta\le0$. In B the other point must have nonnegative slack. Tracking just the two contacts used in the six earlier cases misses the J interval.

### Why these triangles enclose the entire family

The [verifier](fiftyfour/_triangles.py) certifies the strict inequalities in this proof on closed intervals, leaving the equalities to incidence and the scalar equations. In original coordinates $(1+X)F_U(a,b)=1+ab-(1-ab)X-(a+b)Y$. Minima of the positive linear form on the ten [boundary arcs](campaign52_boundaries.md#why-endpoints-alone-are-insufficient) occur at corners. This handles the $x,c$ constraint. For the other two, maximize $X+kY$ with $k=d=(x+t)/(1-xt)$ or $k=e$. On an ellipse $u_0 X^2+v_0 Y^2=1$ the maximizing ratio is $Y/X=ku_0/v_0$.

1. For $b=0$ the two arcs on $X^2+3Y^2=1$ use $a\in[m,Q]$ and $[m+n,Q+n+w]$. For $d$ the first maximum is at $H$. For the second arc either the entire ellipse passes strictly or its maximum on the arc is at $J$. For $e$ the maximum over both arcs is at $a=m$.
2. With $b>0$, all points satisfy $(1+1/Q)X^2+(1-1/Q)Y^2\le1$ by $a-b\le Q$. Also $Y\ge Y_R$. At $R$ the ratio is already beyond the maximizing ratio for $d$, so $R$ controls that side.
3. For $e$ with $\delta=0$, all points satisfy $uX^2+Y^2\le1$ with $Y\ge Y_{W(Q,n)}$. This gives exactly the rule for $S$. With $\delta=1$ at fixed $v$, the ellipse is $X^2+(1+1/(v+1/2))Y^2=1$. Even the smallest maximizing ratio exceeds the largest available ratio. Move to $p_0=m$. Along that arc $(1+1/m)X^2+(1-1/m)Y^2=1$ the same comparison gives $v=n+w$, which passes strictly.

### Global exclusion without bins

Extend the three vertices along rays from an interior point until they reach the boundary. The original triangle stays inside. Order the new abscissae $x\le t\le c$. Necessarily $x\le z$ and $c\ge p$. The lower convex chain must have a middle vertex. Even the parabola chord from $z$ to $s$ excludes $R$ since $f_R(z)<s$, and a single edge spanning $x$ to $c$ would be higher. The middle vertex must therefore be on the parabola.

The lower chain lies at or above the two corresponding parabola chords. Testing $S,R$ gives
\[
 z<\mathrm{lo}=f_S(p)\le t\le f_R(z)=\mathrm{hi}<s .
\]
For the lower bound only $t<s$ needs testing and for the upper only $t>r$. If the leftmost vertex is on the straight boundary, the lower chain at $z$ has height at least $tz\ge\mathrm{lo}\,z>\beta_Z$. At the right the corresponding bound is $p+\mathrm{hi}(p-1)>\beta_P$. Hence all vertices are on the parabola. The $x,c$ side now forces $x<z$, $p<c$ and $c\ge f_P(x)\ge f_P(0)>f_S(r)$. Using $S$ gives $r<t<s$.

For an upper witness $V=L$ or $R$ and a lower witness $U=P$ or $Z$, we have $x\ge f_V(t)$ and $c\le f_S(t)$. Since $x<\alpha_U<c$, relaxing both bounds can only decrease $F_U$. Necessarily
\[
 G_{VU}(t)=(t-\alpha_V)(s-t)F_U(f_V(t),f_S(t))\le0.
\]
This is a quadratic with leading coefficient $-F_U(\alpha_V,s)$, certified strictly negative in each of the following tests.

| Interval | $(V,U)$ | Endpoint checks |
|---|---|---|
| $[r,t_B]$ | $L,P$ | Direct strict positivity at $r$, B contact comparison at $t_B$ |
| $[t_B,t_A]$ | $R,P$ | B and A contact comparisons |
| $[t_A,s]$ | $R,Z$ | A contact comparison, positive limit at $s$ by $f_R(s)>z$ |

Indeed $x_B<x_A$ and the sign of $\Delta$ imply that the unused candidate has $F_S\le0$. For both candidates $f_S(t_i)\le c_i$. With $f_V(t_i)=x_i$ and $F_U(x_i,c_i)=0$ the endpoint test is nonnegative, strictly positive for the unused candidate when $\Delta\ne0$. Strict concavity excludes all open intervals. Equality determines $x,c$ as well. At $\Delta=0$ both triangles pass. In all cases there is a contact in the relative interior of each edge, so no original vertex could have moved in the enlargement.

At every optimum the lower constraint fails immediately on increasing $w$, using $P$ with the triangle held fixed. This is the strict derivative test `fails_larger`. Nested boxes then exclude **every** larger width. Below the threshold the active contacts disappear, with the possible exception of $J$. When $J$ stays, a small increase of $x$ creates strict slack there too. Indeed $t>j$ and $F_J(x,t)$ increases with $x$ while the other two edges already have margin. Thus rational triangles exist at every smaller width.

### How the coverage and derivatives were certified

[The parameter code](fiftyfour/_parametric.py) uses first derivatives with outward rounding on integers scaled by $10^{78}$. Each tile uses the width interval containing signed brackets at both ends of its $n$ interval. Throughout this rectangle the active equation has strictly negative derivatives in $w$ and $n$. The intermediate value theorem and monotonicity give one decreasing branch inside the tube. Adjacent tiles share endpoint brackets. Side tests use interval signs or a strict along-branch derivative plus the appropriate endpoint. The three covers have 317, 307 and 305 leaves.

Each event lies in one $10^{-40}$ origin interval with a $10^{-30}$ width bracket. On this interval both formulas pass the tube checks. The changing test has strictly opposite signs at the two ends and strictly signed drift on each branch. The two zeros coincide by the equations. At $v_*=n$ the endpoint lies on the same tangent. At $\Delta=0$ both candidates meet $S$. At the final change for $m=16$ the line through $J,R$ also contains $H$. This identifies the roots because both formulas have unique roots in the common tube. The tests retain the endpoints of both tiles in full.

The [derivative check](fiftyfour/trianglepath.py) certifies the positive or negative jumps directly by implicit differentiation. At a tangent change write $\phi=F_S(t,c)$ with $S=W(Q,v)$ and $t,c$ from A. The unnormalized contact $(1+X_S)\phi$ is stationary in $v$ at $v_*$. At the crossing $\phi=\phi_v=0$, so $w'$ agrees on both sides. With $\theta=\arctan\sqrt{(v+1/2)/(Q+3/2)}$ on the ellipse,
\[
 \phi_{vv}=\frac{1+tc}{1+X_S}\frac{2Q+3}{4(2n+1)(Q+n+2)^2},\qquad
 w_E''-w_I''=-\frac{\phi_{vv}}{\phi_w}\left(\frac{d(v_*-n)}{dn}\right)^2>0.
\]
This follows by differentiating the stationary condition along the tangent branch at the crossing. Its nonzero drift gives a genuine second derivative jump. At the two-triangle ties the left vertex parameter jumps down by about $0.004872$, $0.004226$ and $0.003636$ respectively.

For **all 54 integer rectangles** the [arc replay](fiftyfour/widthguards.py) uses rational vertex parameters at the lower end of each $10^{-30}$ bracket and independently verifies strict containment by the LIII ten-arc test. The opposite end is infeasible by the signed root and exclusion proof. The counts in order I, E, J, H are 35, 1, 3, 15. All six LIII brackets agree exactly.

## The widths themselves are algebraic irrational numbers

For these 54 integer rectangles, a rational-root argument combined with certified narrow intervals proves the claim. Failure of rational vertices alone would leave this question open.

1. For a supporting point $W(a,b)$ set $D=2(a+b+2)$, $X'=\sqrt{D(2a+1)}$ and $Y'=\sqrt{D(2b+1)}$. Write
   \[
   f_U(x)=N_U/E_U=(X'-D+xY')/(-Y'+(D+X')x).
   \]
   In both constructions $c=f_P(x)$ and $t=f_R(x)$. The other chord gives $f_Z=f_P$ or $f_L=f_R$. Clearing denominators gives a quadratic $F$ in $x$. Substitution in the tangent or endpoint equation gives $G$ of degree at most four or two respectively.
2. Take the Sylvester determinant in $x$ and multiply over independent signs on the six or eight formal radicals. This expression has only even powers of each radical. Replacing their squares by the radicands gives an integer polynomial of $w$ vanishing at the optimal width. It is nonzero. The [specialization check](fiftyfour/_widthpoly.py) at $w=1$ verifies every sign separately. For $F=ax^2+bx+c$, $a\ne0$, reduce $G$ to $ux+v$ by multiplying through by $a$ on each step. The test $av^2-buv+cu^2\ne0$ excludes a common root, even if $G$ loses degree.
3. Bound the sum of absolute coefficients before replacing the squares by weighting each radical by its positive value at $w=1$. The radicands and $D$ have nonnegative coefficients, so the bound survives substitution. In every packet $D+X'+Y'<2^9$ at one. Thus $N,E$ have bounds $2^9$, $F$ has $2^{19}$, and $G$ has $2^{44}$ for I or $2^{28}$ otherwise. For I use $2(E_PE_R-N_PN_R)^2-(2Q+3)(E_PN_R-N_PE_R)^2$ and $2+2(m+1)+3<64$. For the endpoint use the two diagonal products with coefficients $D\pm X'$ and two mixed products with $-Y'$. The product of row sums bounds the determinant. After 64 or 256 sign choices the polynomial has coefficient bound $2^h$ with $h=10496$ or $24064$. A reduced rational root would have denominator at most $2^h$.
4. The [final verifier](fiftyfour/widthproof.py) decodes four big-endian integers from base64 for each width. It checks $a/b<c/d$ strictly inside the earlier bracket, $bc-ad=1$, positive denominators and $b+d>2^h$. [Integer interval arithmetic](fiftyfour/_dyadic.py) at binary scale $2^{2h+256}$ certifies opposite strict signs at the two fractions. Any reduced fraction between them has denominator at least $b+d$, a contradiction. Floating point and continued fractions only propose the endpoints.

No optimal triangle in this integer panel has all vertices rational. In I the tangent equation would make $Q$ rational. In the other stages the two rational upper chords through $R,S$ would each meet $X^2+v_0Y^2=1$ with $v_0=1+1/(n+1/2)$. The ordinate determines $Q=(n+1/2)/Y^2-2-n-j$ with $j=n$ at $R$ and $j=0$ at $S$. Thus the irrational $Q$ would be quadratic. On a chord $dX+eY=L$ the other ordinate is $2Le/(d^2 v_0+e^2)-Y$. Evaluating $Q$ there must give the same conjugate in both cases. The verified values are above 4800 and below 40 respectively. This proof makes no irrationality claim for arbitrary real origins.

## How much of the two-interior response can wheels realize?

[Global and local certificates](../artifacts/campaign54/wheelhull.json) · [Support equations](fiftyfour/_support.py) · [Global verifier](fiftyfour/wheelhull.cpp) · [Checks and controls](fiftyfour/wheelhull.py)

Use the [LIII wheel model](campaign53_metric.md#three-sharp-inequalities-for-the-tangent-wheel) with positive rim radii, unit hub, arbitrary order and no angle-sum constraint. Let $T(z)$ be the labelled two-interior template at $z=r_4\in[0.5095,0.5105]$. All six conductances must be multiplied by the **same** positive number $\lambda$. The largest scale in the closed convex hull decreases strictly across this interval.

| $z$ | Largest scale | Support value |
|---:|---:|---:|
| .5095 | .8986561222391770 | 2.076075168936390 |
| .5100 | .8985087491429378 | 2.076022723797557 |
| .5105 | .8983616113886585 | 2.075970326448608 |

The equality representation uses **five distinct conductance vectors**, uniquely weighted. One is an ordinary wheel and four require a diverging radius. No probability mixture of finite wheels can realize equality. Every smaller positive scale can be realized by a finite mixture, with exactly five wheels necessary and sufficient immediately below the threshold.

### The separating measurement

Call $0,2$ low and $1,3$ high. Define $C$ as the sum of the four low to high conductances, $H=c_{13}$ and $L=c_{02}$. Use
\[
 F=C+jH+kL,\qquad
 j\simeq2.398104279411,\qquad k\simeq-1.028761418571
\]
at $z=.51$. The coefficients depend on $z$ and the equations below specify their exact values. Every wheel in every order satisfies $F\le h$, where $h$ is the support value in the table for the chosen template. The central inequality alone separates the **whole interval**. Even $0.92 T(z)$ has $F>2.12$ and passes all four previous degree bounds and all previous order-free adjacent bounds. This includes the order that defeated the original fixed-opposition test.

The normal is independent of the span of all degree normals. Any sum of vertex prices has equal totals on complementary pairs of edges, whereas $j+k<2$. Conversely a star with its three arms at .37 and all other entries .02 passes all six label choices of the new test while its center degree 1.11 fails the old one. This last vector is a test of the inequalities in the positive orthant.

### Recovering all six labels

In the coordinates $u_i=r_i/(1+r_i)$ there are two shapes.
The order for **A** is low, high, low, high, with $(u_i)=(a,b,a,b)$. The order for **B** is low, low, high, high, with $(u_i)=(1,c,d,e)$. Read the value at one by continuity. The first low terminal then has all conductances zero. Write $M(V)=(C,H,L)$ for a response vector $V$.

The nine unknowns $a,b,c,d,e,j,k,\rho,\sigma$ solve
\[
 \nabla_{a,b} F(A)=0,\quad \nabla_{c,d,e} F(B)=0,\quad
 F(A)=F(B)=h,\qquad M(T)=\rho M(A)+\sigma M(B).
\]
Here $h$ is just the common value. Then $\lambda=1/(\rho+\sigma)$ is the upper bound by linearity. At the central point the five free radii in transformed coordinates are approximately
$(.24886360,.22262739,.37519221,.30185242,.31630904)$.

To reach the bound give A mass $\lambda\rho$. Subtract $\rho A$ from $T$. For each low terminal take its two remaining cross entries $w_1,w_3$. The second low terminal in B has entries $m>n>0$ to its two high neighbors in the given labelling of the coordinates. Use the two permutations placing this active low terminal at the selected label and giving its two high entries in the two possible orders. Solve
\[
 \begin{pmatrix}m&n\\n&m\end{pmatrix}
 \binom{\beta_+}{\beta_-}=\binom{w_1}{w_3}.
\]
Multiply the answers by $\lambda$ for the masses. Summing the cross equations proves that all four $\beta$ sum to $\sigma$. Thus the internal entries agree by the last two moment equations. All masses are positive. At the center they are approximately $.637397,.049095,.087491,.091674,.134345$. Uniqueness follows first from $L(A)>0=L(B)$, then from $m^2>n^2$. The support proof below excludes every other maximizing vector.

### Certifying the moving solution

For each of eight equal closed subintervals the [calculation](fiftyfour/_support.py) proves a zero of the nine equations for **every** $z$. With residual $G$, rational center $p$, component radii $b_i$, approximate inverse $U$ and enclosing Jacobian $D_xG$, bound the row sums
\[
 \frac{|(UG(p,z_0))_i|+\delta\sup|(U\partial_z G)_i|
 +\sum_l\sup|(I-U D_xG)_{il}|\,b_l}{b_i}<1.
\]
Here $\delta$ is the half-width around $z_0$. Precondition the derivative before expanding the displacement in $z$. These bounds prove that $x\mapsto x-UG(x,z)$ is a contraction taking the box into itself, and that both square matrices $U,D_xG$ are invertible. The maximum row bound is below .747. Separate small boxes certify the three table values to $10^{-46}$. The archive gives the unknowns, positive masses, value and derivative at $10^{-14}$ on tubes and $10^{-46}$ at points. Each reported contraction number is rounded down in units $10^{-12}$, so zero means below one such unit.

The resulting scale and representation are intrinsic by the matching bounds. The stationarity equations give
\[
 \lambda'=-\lambda\,F(T')/F(T)<0
\]
by differentiation, evaluating the functional with its current coefficients held fixed. The terms from varying coefficients cancel by the matching moment equations. The derivative is between $-.296$ and $-.293$ throughout the tubes. The local solutions extend across interval ends by invertibility. At a common endpoint the same bounds and positivity apply on a neighborhood, so the resulting scale agrees on that neighborhood.

### Global support proof

Use $w=\sqrt{uv/(1-uv)}$ and $J=u(1-v)+v(1-u)$ at neighboring transformed radii. The two spoke contributions are $w(1-u)$ and $w(1-v)$. The rim is $w(1-u)(1-v)/J$. Summing incident contributions gives the spokes $X,Y$ at low and $A',B'$ at high terminals. After eliminating the hub, the star contribution to $F$ is
\[
 \frac{(X+Y)(A'+B')+kXY+jA'B'}{X+Y+A'+B'}.
\]
Its high partial derivatives are nonnegative. For example the numerator of the $A'$ derivative after squaring the denominator is $(X+Y)^2-kXY+j B'(X+Y+B')$. Each low variable separately gives a fractional linear expression. Use the upper high endpoints and the four low corners for an upper bound, including zero as a limit when necessary. Use the **lower** rim bound for the edge of weight $k$. The remaining bounds and coordinate derivative tests follow [LIII](campaign53_metric.md#a-global-localization-followed-by-a-local-derivative-proof). The new low derivative numerator in $X$ is $(A'-B')^2+(4-j)A'B'+kY(Y+A'+B')$.

There is one joint test near zero. In the adjacent case if all four transformed radii are below or equal to $1/1024$, every spoke contribution is below .001. The star term is below .008 by $\sum_{i<j}s_i s_j\le3(\sum_i s_i)^2/8$ and $j<2.4$. The rim from physical radii $x,y$ is
\[
 \frac{\sqrt{x/y}}{1+x/y}\frac1{\sqrt{1+x+y}} .
\]
If a cross rim is at most .36 or the high rim at most .44 the whole score is below 2.068 by the individual rim bound $1/2$. Otherwise the two cross ratios and their reciprocals are below 6, the high one below 3. Multiplication around the cycle bounds the low ratio in either direction by 108. Its rim exceeds .09 since $x,y\le1/1023$. If any positive-weight rim is at most .45 this gives $F<2.2-.05-.09+.008=2.068$, using $k<-1$. If all exceed .45 the ratio bound improves to 27 and the low rim exceeds .18. Separate edge bounds alone did not settle this corner.

The two subdivisions have 136,882 and 313,383 leaves. In the histogram codes 0 and 6 mean value exclusion, 1 means a retained box, and 2 through 5 mean a strict improving direction in one coordinate. The proof uses the [LIII integer interval primitives](fiftythree/wheel.cpp) at scale $2^{36}$ and the new two-order tests, with $2.39796\le j\le2.39825$ and $-1.0294\le k\le-1.0281$ intersected with the archived binary bounds. Every certified solution lies in the intersection. The cut is the lower binary rounding of 2.07590, below all contact values. At singularities the value bounds hold along sequences from the open cube. A sequence tending to the supremum has a convergent subsequence in one leaf. A strict improving derivative on a continuous coordinate slice there would contradict maximality. This leaves only the boxes around A, B and the reflection of B.

On the retained A box the negative Hessian is positive definite in **four** coordinates by interval elimination on $3^4$ subboxes. Symmetry upgrades the two stationary equations to all four. On B the first derivative toward increasing $u_0$ exceeds .65, and the negative Hessian on the other three coordinates is positive definite on the entire box. Thus the two candidates and the indicated permutations are all the limiting maximizers. Only A is finite. Integrating a strict deficit away from A shows that even an arbitrary probability mixture over finite wheels cannot realize the boundary vector.

### Exact synthesis below the limit

Replace the first coordinate of B by $\tau$ just below one. The nine equations with this substitution have a smooth continuation by the invertible Jacobian. The four labelled cross equations remain invertible and the masses stay positive by continuity. The two internal entries still match because every permuted B has the same internal pair. Differentiating the six-coordinate synthesis at $\tau=1$ against the fixed optimal functional gives
\[
 \frac{d\lambda}{d\tau}\, F(T)=\lambda\sigma\,\partial_\tau F(B)>0.
\]
The derivatives of the masses sum to zero and the remaining derivatives vanish by stationarity. Hence five **finite** wheels suffice on a left neighborhood of the limit. Four cannot suffice arbitrarily near it. Otherwise compactness of the closed single-wheel response set and of the weight simplex would give a boundary representation by at most four vectors.

Finally zero and each half-coordinate vector are limits of ordinary wheels. Send all radii to infinity for zero, or keep just the chosen adjacent pair equal and tending to zero with the others tending to infinity. In the latter limit all spokes vanish, with only the chosen rim surviving. Any positive vector of sum below $1/2$ lies strictly inside the simplex on these seven points. Small approximations of its vertices by finite wheels keep its barycentric weights positive. This covers the small end of the ray, and convexity fills the remaining interval.

## What a lost contact predicts in the two problems

[Joint test](../artifacts/campaign54/slackpaths.json) · [Triangle derivatives](fiftyfour/slackpaths.py) · [Tied readings](fiftyfour/_contact.py) · [Purchased rows](campaign54_fox.md)

A common local calculation distinguishes two isolated optima from a segment of optima. At a candidate use $d+1$ tight inequalities in $d$ free variables. For their row gradients $g_i$ take the alternating maximal minors and normalize to sum one. The resulting weights $\mu_i$ balance $\sum_i\mu_i g_i=0$. If all are positive, no nonzero direction can respect every weak sign. Deleting any one allows a direction strictly improving every remaining sign by solving the square nonsingular system. This argument concerns the displayed active system. It does not authorize an extra physical erasure.

**Triangle.** Use positive feasible slacks $-F_P(x,c), F_R(x,t), F_S(t,c)$ and either $-F_Z(x,c)$ or $F_L(x,t)$. In I the dependence of $v_*$ contributes zero at contact by stationarity. On each branch let $b=-\sum\mu_i\partial_w G_i$ for these slacks $G_i$. The derivative for the active system with slack allowances $\eta_i$ satisfies
\[
 dw=\sum_i\frac{\mu_i}{b}\,(\partial_nG_i\,dn+d\eta_i).
\]
The check finds $\mu_i>0$ and $b>0$ on all 54 samples and both formulas at all seven transitions. The predicted slope agrees with separate implicit differentiation. At the $m=16$ two-triangle event, for example, the last allowances have coefficients about .064605 for Z and .101542 for J. Neither disappears. The two isolated branches exchange optimality with an **upward** jump of slope. At the later J to H transition the common triangle has five tight constraints. Each four-row subsystem still balances. Removing just one of J and H leaves the other obstruction. Their simultaneous requirement produces a **downward** jump. The tangent change keeps all four weights and the same slope.

**Fox-H.** For the six old minima use gradients of the logarithms of the three active ratios. This gives the following normalized weights in the listed order.

| Level | Ties | Weights |
|---:|:---|:---|
|90|−7,4,31|.020012, .105283, .874705|
|91|−7,12,35|.002901, .211418, .785681|
|92|−7,4,35|.000681, .153194, .846125|
|98|−7,18,23|.006087, .103125, .890789|
|99|−7,12,23|.008700, .070729, .920571|
|100|−7,4,23|.008135, .048754, .943111|

Each strictly positive weight is the first-order change of the optimal log value under unit additive change in that log reading in the local three-row minimax problem. The linearized maximum is at least its weighted average. Equalizing the three shifted forms solves a nonsingular system and attains that bound. The exact deletion directions recover all 18 [LIII loss signs](campaign53_metric.md#returning-the-contact-test-to-fox-h).

At a new worst point in the fourth-order calculation there are three mandatory readings strictly above the fourth. Use the logarithmic gradients of the ties divided by the upgraded reading and append outward normals for fixed square boundaries. This again gives three rows. At the winning vertices $x\ne y$ and the ordinary reading is nonzero. As the derivative price varies, all ratio gradients subtract the same logarithmic derivative, a vector of affine fractions with a common positive denominator. In a two-row determinant the term quadratic in that vector vanishes. Endpoint signs and a strict interior sign therefore cover each of the **119** open winning intervals, including the final unbounded ones.

All weights are positive inside these intervals. At the **54 isolated exchanges** both triples still have three positive weights. At each end of the **29 flat exchanges** exactly one weight vanishes. The other two normals oppose each other. A direction perpendicular to them strictly relaxes the third row. The underlying signed comparisons are affine at fixed price, so this gives actual local equality along a ray. Conversely any equality segment forces a missing weight. The separate full-chord test in the purchase calculation agrees in all 83 cases. Among the 58 zero weights, 16 are reading −18, 13 are reading −8, 16 are the $x=1$ boundary and 13 are the $y=0$ boundary. Counting just the readings misses half of these changes. Only the upgrades from the forced pair have the additional purchase optimality interpretation.
