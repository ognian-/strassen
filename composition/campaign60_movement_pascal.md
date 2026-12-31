# The decreasing Pascal width runs across a ridge

[Movement](campaign60_movement.md) · [Prediction](sixty/movement.md) · [LIX contact](campaign59_spiralpascal.md) · [Isolations](sixty/movement_pascal.py) · [Slabs and two-dimensional verifier](sixty/movement_pascal.cpp) · [Record](../artifacts/campaign60/movement_pascal.json) · [Independent substitutions](../test_composition60_movement_pascal.py)

**The first support change after the merge occurs at $m=39.56462286682888\ldots$. The width never becomes stationary on the way.** The same is true all the way to $41.125$ on either smooth piece of the later corner switch. But with $n$ fixed in a certified interval, **the corner switch is a strict maximum**. The path in LIX and the section at fixed $n$ were asking different questions about the same surface.

## The two releases

Use the [LIV family, projective coordinates and ten arcs](campaign54_metric.md#four-rules-suffice) and the [formal T graph](fiftyeight/movement_pascal.py) for $(n(m),w(m))$. The actual width is $u$. Put $Q=m+u$ and use
\[
 Z=W(Q+n+u,0),\quad P=W(m,n+u),\quad R=W(Q+n,n),\quad
 S=W(Q,n),\quad B=W(m+n+u,n+u).
\]
Write $F_V(a,b)=(a-\alpha_V)(b-\alpha_V)+\rho_V$ and $f_V(a)=\alpha_V+\rho_V/(\alpha_V-a)$. In each solution $x,c$ are the roots of the line through $Z,P$ on the parabola. Put $t_*=(5+2\sqrt6)x$ and
\[
 v=\tfrac12\left(\left(\frac{3(1-xt_*)}{x+t_*}\right)^2-1\right).
\]

| Stage | First contact $L$ | $t$ | Second contact $U$ |
|---|---|---|---|
| 0 | $W(v,0)$ | $t_*$ | $S$ |
| 1 | $W(m,0)$ | $f_L(x)$ | $S$ |
| 2 | $W(m,0)$ | $f_L(x)$ | $B$ |

In each case solve $g=F_U(t,c)=0$. Stage 0 starts at the old collision $m_0=30.72986525164789\ldots$. The table below lists the two changes on the graph. The additional sections are independent of its formal width. Derivatives follow the displayed varying coordinate.

| Path and event | $m$ | $n$ | Actual maximum $u$ | Left derivative | Right derivative |
|---|---:|---:|---:|---:|---:|
| Graph, $v=m$ |39.564622867|37.212703787|5.141039796|−0.067530912|−0.067530912|
| Graph, $S$ and $B$ |40.724121249|37.692577188|5.065955421|−0.062101524|−0.310825854|
| $n$ varies, $S$ and $B$ |40|37.897650826|4.946379080|−0.317948841|−0.688504477|
| $m$ varies, $S$ and $B$ |40.343478460|37.8|5.002738674|+0.073213684|−0.030224661|

At the first change the second derivative jumps **up** by $0.00176329190395587\ldots$. Indeed $t-t_*=F_L(x,t_*)/(\alpha_L-x)$ on the endpoint branch. With $x$ fixed the numerator is stationary at $a=v$ for $L=W(a,0)$. Parametrize the ellipse by $X=\cos\theta$, $\sqrt3Y=\sin\theta$. The second derivative in $a$ of this normalized slack at the contact is
\[
 H=\frac{(1+xt_*)3}{(1+X)(2v+1)(2v+4)^2}.
\]
This follows from $(1+X)F=1+xt_*-(1-xt_*)X-(x+t_*)Y$ and $\tan\theta=\sqrt{3/(2a+1)}$. Thus both formulas have the same first derivatives at contact. Implicit differentiation gives the jump
\[
 -\frac{(c-\alpha_S)H(1-v')^2}{(\alpha_L-x)g_u}>0.
\]
Here $v'$ follows the original tangent solution. The second switch instead has nonzero first-order drift of the other slack.

## An exclusion test surviving the old lens failure

Write $l,z,p,r,s,b$ for the abscissae of $L,Z,P,R,S,B$. The [LIV boundary argument](campaign54_metric.md#global-exclusion-without-bins) through the straight-side exclusions still gives parabola vertices, with middle parameter $y$ satisfying
\[
 l<\mathrm{lo}=f_S(p)\le y\le\mathrm{hi}=f_R(z)<0.34<s .
\]
In particular $\mathrm{lo}\,z>\beta_Z$ and $p+\mathrm{hi}(p-1)>\beta_P$. This part of the proof uses the necessary points $S$ and $R$ even after they cease to be contacts. The old strengthening to $r<y$ fails along this path. One can discard it entirely.

For $V=S$ or $B$ and $y<\alpha_V$, the competitor must pass
\[
 G_{V,D}(y)=(y-l)(\alpha_V-y)F_D(f_L(y),f_V(y))\le0,
 \qquad D=P\text{ or }Z.
\]
Indeed its first vertex must be at least $f_L(y)$ and its third at most $f_V(y)$. Relaxing to these endpoints only decreases $F_D$. Each displayed quadratic used below has strictly negative leading coefficient $-F_D(l,\alpha_V)$.

* On $[\mathrm{lo},t]$ use $V=U,D=P$. At $\mathrm{lo}$, $f_S=p$ and in stage 2 also $f_B(\mathrm{lo})<p$. The first relaxed endpoint is below $p$ throughout this test, so the value is positive there. At $t$ it vanishes by incidence.
* On $[t,0.34]$ in stages 0 and 1 use $V=S,D=Z$. The left value vanishes, and the right is strictly positive.
* In stage 2 put $a=t+1/1000<b$. Use $B,Z$ on $[t,a]$ then $S,Z$ on $[a,0.34]$. Both tests are positive at $a$, and the $S$ test stays positive at the right endpoint. To certify even the smaller margin write $d=a-t$, $A=(l-x)/(a-l)$ and $C=(c-b)/(b-a)$. Then $f_L(a)=x+dA$, $f_B(a)=c+dC$, so the $B$ test before multiplying by the positive denominators and after division by $d$ is
  $A(c-z)+C(x-z)+dAC$. For the $S$ test replace $dC$ by $[d(c-s)+F_S(t,c)]/(s-a)$.

Strict concavity forces $y=t$. Equality fixes $x,c$ too. Each side has a contact in its relative interior. Boundary enlargement thus cannot hide a different solution. The lower-side crossing derivative at $P$ stays strict. Increasing width immediately loses $P$ in this triangle. Nestedness excludes every larger width.

For feasibility the [ten-arc tests](campaign54_metric.md#why-these-triangles-enclose-the-entire-family) use the actual $u$, with all fourteen nonincident lower corners strict. On the first ellipse arc, $m\le v<Q$ gives the tangent until release. Once $m>v$, $t=f_L(x)\ge t_*$ because the full ellipse passes the tangent. Thus $(x+t)/(3(1-xt))>1/\sqrt{2m+1}$ and $m$ is the maximizing endpoint. The diagonal upper arc at positive second coordinate has its second-edge maximum at $B$ and the ordinary upper arc at $S$. The tests require the *unused* one to pass too. On stage 0 the $R$ slack increases from zero and $v-m$ decreases to zero. On stage 1 $m-v$ increases and the $B$ slack decreases to zero. On stage 2 the $S$ slack increases from zero. Other guards are strict. No earlier change is hidden by the order of the abscissae.

## A whole interval of peaks

On the entire rectangle
\[
 39.75\le m\le41.125,\qquad 37.6875\le n\le37.90625,
\]
the stage 1 and stage 2 equations have smooth continuations $u_S,u_B$ with $4.8<u_S,u_B<5.3$. Both equations decrease strictly in $u$ throughout this last interval. Hence the smaller root passes both corner checks, and the preceding proof at that root gives
\[
                    u=\min(u_S,u_B).
\]
The certified derivatives satisfy
\[
 .0608<(u_S)_m<.0865,\quad -.0577<(u_B)_m<-.0033,
 \qquad -.352<(u_S)_n<-.300,\quad -.723<(u_B)_n<-.657.
\]
The $S$ root is lower on the left boundary and the $B$ root on the right. Every fixed $n$ therefore has a **unique strict maximum on this window**, on a smooth curve $m=M(n)$ with
\[
 M'(n)=\frac{(u_B)_n-(u_S)_n}{(u_S)_m-(u_B)_m}<0.
\]
The maximal value decreases with $n$ as well. In contrast, the prescribed $n(m)$ increases quickly enough to keep the true width decreasing even on the $S$ side. The formal width $w$ increases from equality at the original merge. It remains infeasible.

## Certificate boundaries

The three old isolations, both LIX sections and the old $m=16$ control are retained. The [event solver](sixty/movement_pascal.py) uses the prior integer interval arithmetic and isolated fixed-point boxes of radius $10^{-27}$ for the new contacts. Graph coordinates are $m,n,w,u$ and the independent sections record $m,n,u$. Coordinates use scale $10^{20}$, derivatives and jumps $10^{17}$. At the first event the last entry is the second derivative jump. Each event box meets both adjoining slab systems in their interiors. At the tangent event incidence and stationarity identify the two roots. The second event solves both competing equations.

The [native cover](sixty/movement_pascal.cpp) uses IEEE binary64 intervals with one outward step after each basic operation and square root, without contraction or fast math. Approximate Newton centers and preconditioners are only proposals. For the graph and fixed-$m$ section it proves the three-equation system contracts on each common box of half-width $h$. For each row, bound the preconditioned center residual divided by $h$, the preconditioned parameter derivative and the row norm of $I-CJ$ on the box. Their sum is below one. Endpoint contractions into common radius $2^{-22}$ boxes identify adjacent roots. For fixed $m=40$ the parameter is $2n-37$ with a constant dummy third coordinate. This section covers $37\le n\le38.0625$. The graph uses 1,455 slabs, this section 278. Slab endpoints are in units of $1/128$. Bounds on contractions and rates use $10^8$, guard reports $10^{10}$. The first three rates give derivatives of $n,w,u$ with respect to the slab parameter. The last two bound the signed event tests, or their strictly positive drifts when so used.

The rectangle uses 4,928 boxes. For each scalar root take the same half-width $h=1/256$ in $m,n,u$. The certified inequality
\[
  |g(\text{center})|/h+\sup|g_m|+\sup|g_n|<\inf(-g_u)
\]
puts a root on every fiber. Separate tests in ten width bands prove strict decrease across the entire range, identifying all neighboring solutions. Centered derivative bounds tighten the active coordinates before the quadratic tests. The four partials and the peak slope use scale $10^8$. Isolations and numerical inequalities concern these windows only.

A return to [continuation](campaign60_movement_return.md) is to target opposing active constraints whose minimum is monotone along a posted route. Releasing just one coordinate can create a true optimum without changing either constraint. In reverse test the peak against a common perturbation of both origins, then against independent shifts with the same marginal bounds. The measured difference would price the information that the two shifts are coupled.
