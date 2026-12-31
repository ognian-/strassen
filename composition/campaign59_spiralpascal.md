# The optimum after the two Pascal triangles merge

[Forecast](fiftynine/spiralpascal.md) · [Outward interval checks](fiftynine/spiralpascal.py) · [Certificate](../artifacts/campaign59/spiralpascal.json) · [Independent substitutions](../test_composition59_spiralpascal.py) · [Old graph and isolations](campaign58_movement.md#the-replacement-support-and-the-collision)

Write $m_0=30.729865251648\ldots$ for the coalescence. Keep $n(m)$ on the **formal** LVIII graph and let $w(m)$ denote the width proposed by that graph. Immediately to its right the true optimal width $u$ starts **decreasing**. The first loss is linear,
\[
            w(m)-u(m)=0.19369545249866\ldots(m-m_0)+O((m-m_0)^2).
\]
The two fresh isolated sections are

| $m$ | $n$ | Formal | Achievable maximum | Lost |
|---|---:|---:|---:|---:|
|30.73|33.344889381677|5.908255544348|5.908229444293|0.000026100055|
|30.75|33.354129071783|5.909867792856|5.905969754743|0.003898038113|

## A different active set

All supports below use the proposed **actual** width $u$. Take the lower edge through $Z,P$, giving vertices $x,c$. Set $t=(5+2\sqrt6)x$ and solve $F_S(t,c)=0$. This puts the first side on the interior tangent to $X^2+3Y^2=1$ at $L=W(v,0)$ where
\[
           v=\tfrac12\left[\left(\frac{3(1-xt)}{x+t}\right)^2-1\right].
\]
The old $R$ contact is released. The forecast was prompted by interchanging two competing endpoint tests. Before the collision the middle interval was constrained by $R,P$ together. After the order reverses, the active side for $x$ small is the ellipse and the limiting protection for $x$ large comes from $Z$. Their crossing with the remaining $P,S$ supports retains a sharp optimizer.

At the event itself these equations are exact by the coincidence of the two triangles. Differentiate the two [old graph equations](fiftyeight/movement_pascal.py) for $n',w'$ and the new equation $g(m,n,u)=F_S(t,c)=0$ for $u'=-(g_m+g_n n')/g_u$. Outward bounds give $n'=0.4620475559065\ldots$, $w'=0.0806287936539\ldots$, $g_u=-0.0005741747462\ldots$, $u'=-0.1130666588447\ldots$. The new $R$ slack has derivative $0.0004769958341\ldots>0$ along this branch. Thus the implicit solution exists and this slack is positive just to the right. Every other strict guard persists by continuity. The [ten-arc tests](campaign54_metric.md#why-these-triangles-enclose-the-entire-family) are checked with the new triangle in both slots, including the location $m<v<m+u$. The separate strict $R$ check now replaces the old incidence equation.

## Why nothing larger fits

Keep the [global lens](campaign54_metric.md#global-exclusion-without-bins) with the actual $R,S$ still among the required points. For a competing middle vertex $y$ the lens forces $r<y<s$, with $r=\alpha_R,s=\alpha_S$. For a first upper witness $V=L,R$ and a lower witness $U=P,Z$ the necessary inequality is
\[
          (y-\alpha_V)(s-y) F_U(f_V(y),f_S(y))\le0 .
\]
This quadratic has leading coefficient $-F_U(\alpha_V,s)$, strictly negative for the three comparisons here. Split at the actual $t$ and at $a=323/1000$. On $(r,t)$ use $L,P$. At the left endpoint the polynomial is positive, at the right it vanishes by incidence. On $(t,a]$ use $L,Z$ with zero at $t$ and positive value at $a$. On $[a,s)$ use $R,Z$ with positive limits at both ends. These signs force $y=t$. Equality then fixes the other two vertices. Every side has a contact in its relative interior so enlargement to the boundary also proves uniqueness before enlargement. A larger width must contain the old support set. The same triangle cannot enclose it, since $P=W(m,n+u)$ moves strictly across the lower side by the strict derivative guard in the original lens. Nestedness proves maximality.

The calculation uses the [same outward arithmetic](fiftyfive/_proofbox.py). It rechecks all three preceding isolations and the archived control chain through $m=16$. The three-variable contractions for each new section simultaneously enclose $n,w,u$. Report scales are $10^{12}$ for contractions, $10^{14}$ for strict guards, $10^{16}$ for derivatives and $10^{20}$ for widths, contacts and the separate slack. A zero lower integer report for a contraction means the upper estimate is below $10^{-12}$. The formal graph remains excluded throughout its previously certified post-collision interval.

## Research omissions and constraints

### Policy restrictions

None here.

### Interrupted investigations

None.

### Mathematical obstacles

The implicit proof gives an open right neighbourhood plus two isolated sections. Determine the first subsequent change of support with $n$ varied independently of the formal graph.

### Technical limitations

The sections do not certify every intervening width. Continue by slabs before asserting a uniform interval.

### Scope deviations

None.
