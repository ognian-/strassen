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
