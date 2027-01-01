# LX · The same site can be a damaged input or an expensive support

[Real chart and error law](campaign60_polelimit.md) · [Prediction](sixty/polelimit.md) · [Endpoint checks](sixty/polelimit_phase.py) · [Exact enclosures](../artifacts/campaign60/polelimit_phase.json) · [Physical readings](../artifacts/campaign60/polelimit_fault.json)

The contact at $e$ imposes the largest cost in the old bank. A common optimal library puts the third phase at $225^\circ$. If each site can choose its own phase, **every** optimal one-error library instead puts the third phase at $e$ at $45^\circ$. On its own this choice gives the largest of the four quadrant minima for interpolation. It becomes optimal because $e$ also has to survive damage.

## What is optimized

Keep the storage normalization of [LIX](campaign59_gain.md). Phases $1,i$ are installed everywhere. Buy one helper on every selected site, plus one fourth phase on each vulnerable site in the two-loss experiment. A bank fixes these phases before the vulnerability and the omissions are chosen. Use the same first three phases in the one-loss restriction. Any surviving pair must be real-linearly independent.

For each bank take the worst leading coefficient of $1/|\varepsilon|$ over all rank-valid placements and all allowed erasures, using an optimal direct linear readout after the surviving positions are known. Compare one bounded error, two errors constrained to a single site, and two errors anywhere. A choice of *one* cheap placement is a different optimization. In particular, extra distinct helpers can remove every pole.

| Bank | One error | Same site twice | Two anywhere |
|---|---:|---:|---:|
| Original third, one loss | 328.130913 | 590.635644 | 656.261827 |
| Original four, two losses | 413.381172 | 744.086109 | 826.762344 |
| Rational common bank below | 108.901258 | 186.227596 | 217.802517 |
| Best common bank | **108.195110** | **184.700606** | **216.390220** |
| Common with all projection lines $45^\circ$ apart at least | 129.088757 | 220.368293 | 258.177515 |
| Best site-dependent bank | **80.301088** | **137.082532** | **149.837242** |

Each optimum in the last three rows is attained under two losses. Removing the fourth phases gives the same respective values for one loss, where the $45^\circ$ row refers to banks chosen to satisfy the four-line condition. Optimizing three projection lines alone has a different constraint.

## Why only a small envelope is needed

Write $u=\tan(\theta/2)$ for the third phase. Its real product uses the factors multiplied by $1+iu$ and its reciprocal, so the desired component has phase $(1+iu)/(1-iu)$ and the unwanted component has phase one. Exclude $0,\pm1,\infty$ by the pair condition. Write $w$ for the fourth parameter and require $w\ne u$, $uw\ne-1$ as well. If the forced sum at a damaged site is $rX+sY$ for $X+iY=\Gamma$, the six survivor pairs in order $01,02,12,03,13,23$ give the normals
\[
 (1,1),\ (1,u),\ (V(u),1),\ (1,w),\ (V(w),1),\
 \left(\frac{1-uw}{1+uw},\frac{u+w}{1+uw}\right),
 \qquad V(t)=\frac{1-t}{1+t}.
\]
This follows by taking dot product one with each surviving phase. The first three pairs suffice under one loss.

For a helper at $h$ with only three phases, realizing unit sum and zero desired component forces weights proportional to $(-\cos\theta_h,-\sin\theta_h,1)$. Their largest magnitude and the sum of their two largest magnitudes are
\[
 K(u_h)=\frac{1+u_h^2}{2|u_h(1-u_h)|},\qquad
 J(u_h)=K(u_h)(1+\max\{|\sin\theta_h|,|\cos\theta_h|\}).
\]
Use the [cofactor split](campaign60_polelimit.md#factor-the-leading-obstruction) $R_h=\alpha_h\rho$. Fix a line and a contact on it. The largest $|\rho|$ over outputs and allowed pairs is a maximum of absolute affine functions of $(r,s)$. For one error multiply by the largest $|\alpha_h|K(u_h)$ off the line. For two errors at one site use $J$ in place of $K$. For two anywhere take the larger of that last price and the sum of the two largest distinct-site one-error prices for this contact. The same maximizing output and damaged pair work at all recipient sites.

These formulas are exact for the uniform problem. Concentrate all damage on the contact, make it the *only* vulnerable site, and omit the other two sites on its line. Every helper off the line then has just three phases and its weights are forced. Any larger vulnerable set can ignore extra fourth phases off the line. Split losses and stable placements contribute zero. The normal $(1,1)$ includes the undamaged test. This argument also explains why optimizing the fourth phase exclusively for interpolation at healthy recipients would miss the worst deletion.

## Common library and the full angular price curve

Let $q=1+\sqrt2$, $k=1/q$, $R=1+1/\sqrt2$. Then $K(u)\ge k$ with equality only at $u=-q$ by the sum of the two phase coordinates. Also $J(u)\ge R K(u)$. Consider line $def$, contact $e$, and either recipient $c$ or $i$. They are reflections in the line, so their absolute cofactors agree. The two diagonal outputs numbered $4,13$ from zero give the following absolute affine contributions **before** the recipient factor,
\[
 |A+Br|,\qquad |A+Bs|.
\]
For contact $f$ on the same line the corresponding contributions are $|C-Dr|,|C-Ds|$. To specify the constants exactly, put $m_j=|\alpha_c|\beta_j\Gamma_{j,4}(0)$ using the cofactor convention of the [real chart](campaign60_polelimit.md). On $def$ the four constants are $A=-m_d-m_f$, $B=-m_e$, $C=-m_d-m_e$, $D=m_f$. On line $bdi$ put
\[
 E=|\alpha_e|\left|\sum_{j\in bdi}\beta_j\Gamma_{j,8}(0)\right|,\qquad
 F=|\alpha_f|\left|\sum_{j\in bdi}\beta_j\Gamma_{j,8}(0)\right|.
\]
The [enclosures](../artifacts/campaign60/polelimit_phase.json) in units $10^{-8}$ give
\[
 (A,B,C,D,E,F)\simeq(25.220863,118.641934,169.634393,25.771596,33.261800,73.156302).
\]

Put $M=Bq-A$. If $u<-1$, then $\max(-u,-V(u))\ge q$, with equality only at $-q$. Thus even one loss forces $kM$. For $0<u<1$ we have $K(u)\ge q$ and the normal $(1,1)$ gives $A+B>143$. In the two remaining intervals $x=\max(u,V(u))>1$ and $K(u)=K(x)$ decreases to $1/2$. For $x\le2$ use $K(x)\ge5/4$ and the same base normal. For $x\ge2$ use $(A+2B)/2>kM$. This proves the matching lower bound and uniqueness of $u$ once attainment is checked. Multiplying the lower bound by $R$ or by two gives the other two lower bounds, since the reflected recipients can be hit together.

**Exactly which fourth phases work?** Put $H=q-2A/B=1.989054\ldots$ and $L=V(H)=-0.330892\ldots$. The entire optimal set is
\[
       u=-q,\qquad w\in [L,0)\ \cup\ (1,H].
\]
Indeed each component of every surviving normal must lie in $[-q,H]$ by the two diagonal tests. On $w<-1$ this forces $w=-q$, which repeats the third phase. On $w>-1$ the first two new normals force $L\le w\le H$. If $0<w<1/q$, the last normal has $s<-q$. If $1/q<w<1$ it has $r<-q$. At $1/q$ the two helpers are opposite.

For sufficiency, each new normal lies on a straight line as $w$ varies over either proposed interval, with monotone coordinates. The limiting normals at $0,1$ are among the three original ones. By convexity of the affine envelope it suffices to check these and both outer endpoints $L,H$. The [enumeration](sixty/polelimit_phase.py) evaluates every line, contact, pair and output at these three designs. The only possible maximizers are the listed diagonal tests at $e$ with recipients $c,i$. Their equality follows from the definition of $M,H$ and reflection. In particular the fourth phase need not coalesce with another one. The rational design in the table takes $u=-12/5,\ w=-1/4$.

**Return test.** Require the acute angle between any two projection lines, modulo $\pi$, to be at least $\zeta$. Up to $\pi/4$ the exact one-error optimum for two losses is
\[
 k\max\left\{M,\ A+B\tan\left(\frac{\pi}{4}+\frac{\zeta}{2}\right)\right\}.
\]
The two other optima again multiply this expression by $R$ and two. Larger separations cannot fit four lines. To prove the formula, the plateau extends to $\zeta_0=-2\arctan L=36.617936\ldots^\circ$ using $w=L$. Above that point the two added lines cannot both occupy the same gap between the primaries. Each gap has usable width $\pi/2-2\zeta<\zeta$. Thus one of the phases lies in quadrant II or IV. Its parameter $t$ obeys $\max(t,V(t))\ge\tan(\pi/4+\zeta/2)$, forcing the second lower bound. Take $u=-q$ and $w=-\tan(\zeta/2)$. The rights to use the normals $(1,w)$ and the helper pair follow by the same segment check between $L$ and $-1/q$. At the latter endpoint the check gives the upper bound $M$ for these two normals alone as well, as verified in the endpoint code. The remaining variable normal $(V(w),1)$ is affine in $V(w)$. Its upper allowance $A+B V(w)$ is affine too, so checking both endpoints proves the claim. As $w$ approaches a forbidden primary from the optimal set, the inverse of that surviving pair diverges. This controls the leading term for each fixed library without giving a uniform finite radius over all optimal libraries.

Changing just **one** of the two worst off-line helpers in the prior library cannot lower the uniform one-error price. The other reflected site still pays the original amount. Changing a damaged contact and changing an output helper have different effects.

## The exact improvement from naming the sites

For one error the new optimum is $qE$. Write $u_e$ for the third parameter at $e$. On $(0,1)$ the undamaged $bdi$ obstruction costs at least $qE$ since $K(u_e)\ge q$. For $u_e<-1$ the $def$ obstruction costs at least $kM>qE$. In the remaining intervals put $x=\max(u_e,V(u_e))$. For $x\le1.43$ use $E K(1.43)>qE$, and for $x\ge1.43$ use $k(A+1.43B)>qE$. Consequently equality forces $u_e=1/q$. The same-site lower bound is $RqE$.

For two errors on arbitrary products let $x_*$ solve
\[
           qE+F K(x_*)=2k(C-DV(x_*)),\qquad x_*>1 .
\]
The left side strictly decreases and the right side strictly increases. The bracket $(2.545792427,2.545792429)$ has opposite signs, giving a common value below $150$.

* Any bill below $150$ forces $0<u_e<1$. The case $u_e<-1$ fails on the two reflected recipients of the $e$ contact. For the other intervals split at $x=1.32$, using $RE K(1.32)>150$ on the left and $2k(A+1.32B)>150$ on the right.
* For $0<u_f<1$, even $F K(u_f)>150$. For $u_f<-1$ use the two reflected recipients with contact $f$, giving $2k(C+Dq)>150$. Otherwise set $x=\max(u_f,V(u_f))>1$. The two largest-site bill on $bdi$ is at least $qE+FK(x)$ by hitting $e,f$ together. The $def$ bill is at least $2k(C-DV(x))$ by hitting $c,i$ together. Taking their maximum gives the claimed lower bound.

All three bounds are attained simultaneously, for one or two deletions, by the following fixed choices.

| Sites | Third $u$ | Fourth $w$ |
|---|---:|---:|
| $d,e$ | $1/q$ | $1/4$ |
| $f$ | $x_*$ | $1/4$ |
| Other six | $-q$ | $-2$ |

The endpoint enumeration retains every still-possible maximizing term. For $bdi$ the surviving normals attaining the bound have a component equal to one on the selected diagonal. The four equal absolute values follow from $\Gamma_4+\Gamma_8=2$ and $\sum\beta_j=0$. The other two-error maximizer is exactly the $def$ term at $f$ in the balancing equation. Hence the enclosures certify inequalities for all losing terms, with exact identities for the active ones.

The [product replay](sixty/polelimit_fault.py) changes the two real input factors themselves. With $\varepsilon=10^{-6}$ and the displayed $x_*$ rounded to nine decimal places, two errors cost $149.837374$ in scaled units on $bdi$ with $b$ hit, and $149.838176$ on $def$ with $f$ hit. At $-10^{-6}$ the order reverses. These numerical comparisons concern the nominated placements and check the approach to a shared leading price. Optimizing the bounded term of the new libraries is still open.
