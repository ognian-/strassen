# Three indistinguishable laws and the terminal face

[The fixed grid](campaign60_walkcells.md) · [Actual LIX menus](../artifacts/campaign59/calendar.json) · [Proof arithmetic](sixty/walkcellstriple.py) · [Witnesses](../artifacts/campaign60/walkcellstriple.json) · [All active slopes](campaign60_walkcellscontacts.md)

At the informed terminal optimum, $L=\ln7$ and $2.4506<\exp E\le2.4507$. Use units of **one seventh** for masses and multiply all information bills by seven. The warnings $ab,c,de,fv,u$ have totals $2,1,2,1,1$. Take $\epsilon=10^{-9}$.

| Law | a | b | c | d | e | f | u | v |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 1 | 1 | 1 | 1 | 1 | $1-\epsilon$ | 1 | $\epsilon$ |
| B | 2 | 0 | 1 | 2 | 0 | 1 | 1 | 0 |
| C | 1 | 1 | 1 | 1 | 1 | .8 | 1 | .2 |

Each pair works with one first channel. The [four-parent formulas](campaign60_walkcells.md#the-contract) verify both bounds using the following choices, with $y$ in the order of the named laws. For B one can even pay for d and e evenly.

| Pair | $p$ | $q$ | $x$ | $y$ | Upper bounds on the early bases |
|---|---:|---:|---:|---|---|
| A,B | .4 | 0 | 1 | $\epsilon,0$ | 2.43718, 2.43718 |
| A,C | .5 | .5 | 1 | $\epsilon,.1782$ | 2.41320, 2.45018 |
| B,C | .5 | .5 | .95 | $0,.183$ | 2.42741, 2.37043 |

**No common first action law works for all three**, even using every other legal physical path. So this family needs two cells. The conclusion concerns first-channel compatibility. For the zero-message converse on all words, take each of the three independent sources on the boards. The distribution of the warning word is identical, so the coordinate-averaged first channel is common. It factors through the warning even conditional on the coordinate's real letter. Independence gives the sum of the coordinate informations as a lower bound on the information conveyed by the histories, and convexity gives the averaged-channel bound. A common convergent subsequence would therefore supply the prohibited first channel. No assumption of blockwise independence of the controller is made.

## All parents and the exceptional leaf

On the eight critical rows the [archived ordered paths](campaign59_calendar.md#physical-order-first) have 38 distinct two-swap prefixes. The only possible merged terminal serves u and v. Only first actions $6,10,11,13$ can lead to this merger. On A the unmerged entropy exceeds $7\ln7$ by $h(1-\epsilon,\epsilon)$. If mass $w$ of u can reach the merger, the possible discount is at most $h(w,\epsilon)$ even allowing merging across all its prefixes. Thus $w\ge1-\epsilon$. **At exactly zero v this argument would fail.**

Group 4 and 12 on the first side. Enlarge each prefix on that side to X or Y. Every other prefix can be enlarged on the opposite side to Z, W, or a further parent R with two distinct children e and u. The latter is necessary in this side-preserving test for $(11,14)$ and $(14,11)$. The certificate lists the entire projection. An $ab$ warning must take 4, and $fv$ must take 5 or 11. When a and b are separately signalled b can take 12 as well, still on the same side. The first-side mass $p$ of c and $q$ of de in B and C is common and in C the de allocation is split equally. These statements follow directly from the first actions shared by all letters receiving a given warning.

Move any first-side u to W. This changes mass at most $\epsilon$ and can only increase the potential discount on the terminal bill. It can raise the projected second bill by at most
\[
             \eta=h(\epsilon,7-\epsilon)+\epsilon\ln5<3\cdot10^{-8}.
\]
Indeed the new parent is determined by the old parent plus a change flag and, if needed, a new label. The new history need not be physically legal for this relaxation. All the upper constructions use actual legal paths.

## Two demands on $q$

On B combine all u at W, since e and v are absent. First-side a and d require distinct parents. With $z=4-p-q$ the lower price is
\[
 h(2+p+q,z,1)-h(p,1-p)-h(q,2-q)+h(2,q).
\]
Minimizing over $p$ puts c in the relative proportions of the other masses, $p=(2+q)/5$. This leaves
\[
 h(1,6)+h(2+q,3-q)-h(q,2-q)+h(2,q).
\]
Its derivative is $\ln((3-q)/(2-q))>0$. At $q=.1$, after subtracting $\eta$, the corresponding base exceeds 2.45163. Hence $q<.1$.

For C allow v mass $v$ and f mass $1-v$ for reuse below. Let W get $1-r$ of u and $y$ of v. Then R gets the other $r$ of u. On Z and R the only flexible letter is e of available mass $1-q/2$. Minimize over its allocation just as for X and Y. With the projection error already allowed, lower bounds on the scaled second cost and terminal excess are
\[
\begin{aligned}
 P={}&h(2+p+q,z-y+r,1-r+y)-h(p,1-p)-h(q,2-q)+h(1,q)\\
    &-h(r,1-r)-h(y,v-y)+h(z-y-1+q/2,r),\\
 T={}&h(v,1-v)-h(1-r,y).
\end{aligned}
\]
Here $7I_2\ge P-\eta$ and $7(I_3-\ln7)\ge T$. The flexible minima are simultaneously attainable in the enlargement by proportional randomization. Thus $P+\lambda T$ is convex in $(p,q,r,y)$ for $\lambda\ge0$ by partial minimization of the convex channel bills. At $r=0$ the two singular $r\ln r$ terms cancel.

For $v=.2$ take $\lambda=1.7$ and the tangent at $(105/241,.1,0,.18)$. The derivatives are
\[
\left(
\ln\frac{(z-y)p}{(2+p+q)(1-p)},
\ln\frac{(z-y)(1+q)}{(2+p+q)(2-q)},
\ln\frac{(1+y)(z-y-1+q/2)}{z-y}+\lambda\ln(1+y),
\ln\frac{(z-y)y}{(1+y)(v-y)}-\lambda\ln\frac{1+y}{y}
\right).
\]
Their signs are zero, negative, positive, positive. Under $q\le.1$ the only possible decrease from the tangent value is at most .18 times the last derivative. Subtracting this and $\eta$, dividing by seven and exponentiating gives **more than 2.47330**. Since $T\le0$ is required, C fails. Including R mattered. Its positive one-sided derivative proves that this extra freedom cannot repair the conflict.

## Six warnings on the entire terminal-forcing family

Call a visible six-way law terminal-forcing when some refinement has minimum possible terminal cost $\ln7$. With unlimited early budget one can always use W on all u,v. The unavoidable statistic then consists of six individual letters and one star. Its entropy equals $\ln7$ only at uniformity. Consequently the whole family in seventh units is
\[
 a=b=c=d=e=1,\quad u=1-s,\quad m=1+s,\quad 0\le s\le1
\]
where the displayed d,e are individual masses for planning. Forcing occurs at $v=s$. On this **whole** collection the threshold for no message, allowing the first choice to depend on the visible law, lies in
\[
                            (2.44822,\ 2.44823).
\]
For the lower bound take $s=0$ with A and the law $v=.184123$ in place of C. Redo the same tangent with $(p,q,r,y)=(.545320,.635960,0,.166214)$ and $\lambda=1.565377$. The $r$ derivative exceeds .07. Subtract the absolute errors of the other three derivatives times $1,2,v$ respectively and $\eta$. This gives the lower number with no restriction on $q$. Both laws have the same visible six-way probabilities.

For the upper bound first take $s=0$. Fix $p=.545320$, $q=.635960$ and $x=1$ before disclosure, then use X,Y,Z,W. Put $z=4-p-q$. With $t=v$ and $Y=y$ we need
\[
\begin{aligned}
 h(t,1-t)-h(1,Y)&\le0,\\
 h(2+p+q,z+1)-h(p,1-p)-h(q,2-q)+h(1,q)
   +h(z-Y,1+Y)-h(Y,t-Y)&<7\ln2.44823.
\end{aligned}
\]
Up to $1/16$ use $Y=t$ and bound at $1/16$. From $1/2$ use a constant feasible choice at $1/2$. The remaining [15 intervals](../artifacts/campaign60/walkcellstriple.json) use a rational ordinate $Y_0$ at the midpoint $t_0$ and slope
\[
           b=\ln((1-t_0)/t_0)/\ln(1+1/Y_0).
\]
The first bill has derivative zero at the midpoint and is negative there. Throughout each interval $0<b<1$ and $Y>t(1-t)$, so its second derivative is negative. The latter condition follows by expanding the quadratic around the midpoint. The second bill has second derivative at least $-2$, since $z-Y>1$, $1+Y>1$ and the subtracted entropy is concave. Its maximum is bounded by the larger endpoint plus one quarter the squared width. The checker uses floating point only to **propose** each ordinate.

**Transfer by moving u to v.** For $s>0$ use the same $p,q$, with $x=1-s$. If $v<s$ take all v to W. The terminal price is automatic and the second cost is at most the $t=0$ value since $h(z+s-v,1-s+v)$ increases up to $v=s$. Otherwise put $t=v-s$ and $y=s+Y(t)$. The parent masses stay fixed, and the second cost decreases by $h(s+Y,t-Y)-h(Y,t-Y)$. The terminal excess is now
\[
 h(1-t,s+t)-h(1,s)-h(1-s,s+Y)+h(1-s,s).
\]
Its derivative in $s$ is $\ln((s+Y)/(s+t))\le0$. Continuity includes the endpoints. This proves the family result without interpolating independently chosen first decisions.

The distinction for the [retirement return](campaign60_walkcellsseats.md) is whether a disclosed refinement reuses a decision or forces a different split of that decision. Here two changes in hidden marginals demand opposite movements of $q$ only once the third law has forced u to the second side. A controller observing a separately can use the A,C rule on their fiber and a separate choice on B. Merely checking all pairs could never establish the need for that disclosure.
