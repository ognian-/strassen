# Two decisions on an entire hidden rectangle

[Prediction before each experiment](sixtyone/issued.md) · [Channels and rates](campaign60_walkcells.md) · [Three-law obstruction](campaign60_walkcellstriple.md) · [Return to actual games](campaign61_issued.md)

**One additional bit is sharp on the family below. Its value has to reach the first movement of u.** Even if we let every other early control vary freely between the two laws, one fixed probability of moving u to the first side is impossible. A separate uniform bound improves from 32 to 28 bits at five warnings and from 16 to 15 at six.

Keep end 3 of the [real release calendar](campaign59_calendar.md), all original shortest physical paths and restrictions, and the exponential rates of LX. Use natural logs. At the terminal corner $L=\ln7$, the informed early base lies between 2.4506 and 2.4507. Write $h$ for unnormalized entropy. Throughout this first experiment masses are in **sevenths** and information costs are multiplied by seven. The five visible labels are ab, c, de, fv and u. Six separates a and b. The common message says something about the empirical law, before any first movements. The second operator then learns the true list and can choose a fresh admissible conditional law at the actual installed first action. This order matters for both directions of the proof.

## The family and its sharp count

For $0\le s\le1$ let the visible five masses be $(2,1,2,1+s,1-s)$. Take all $0\le a\le2$, $b=2-a$, $0\le v\le1+s$, $f=1+s-v$. Plan de evenly, expanding both actual branches as in LX. This includes every split of the lifted terminal-forcing family, including **changes of a and v together**.

* At five, at most **two** cells per visible law serve the whole family. The worst-case number is exactly two already at $s=0$.
* At six, no common message is needed here. Send the first movement prescribed for the visible a. This conclusion includes all refinements on each such fiber, with a genuine common channel.
* These exact worst-case counts persist for a strictly slack version at $s=0$, with c decreased by $\epsilon_0=10^{-24}$ and the de total increased by $\epsilon_0$. There is an **individual strict early and terminal margin everywhere** on that rectangle. Three indistinguishable five-warning laws there still defeat every common channel, although each pair works.

The lower bound at zero uses [the original three laws](campaign60_walkcellstriple.md). The uniform upper and the perturbation argument follow below. The claim does not settle the six-warning question on arbitrary visible laws or other rates.

## Paying to change one first movement

[Directional lower bound](sixtyone/issued_pivot.py) · [Verified constants](../artifacts/campaign61/issued_pivot.json)

On the $s=0$ fiber compare

| Law | a | v | u |
|---|---:|---:|---:|
| A | 1 | $10^{-9}$ | 1 |
| D | 1.1 | .18 | 1 |

Let $w$ be the mass of u sent to addresses 4 or 12, the left side in the [projection of all 38 prefixes](campaign60_walkcellstriple.md#all-parents-and-the-exceptional-leaf). On A the possible terminal discount is at most $h(1-w,10^{-9})$. Hence $w\le10^{-9}$. The left side cannot merge u with v.

On D even **$w\le.0015$ is impossible**. Move all left u to W as a relaxation. The terminal price can only improve. The second cost can increase by at most $h(.0015,7-.0015)+.0015\ln5$ by the change flag. Keep the extra R parent for eu, as required by the two actual exceptional prefixes. With $p,q$ the masses of c and de on the left, $z=4-p-q$, send $r$ of u to R and $y$ of v to W. The projected second cost and terminal excess after allowing the movement have lower bounds
\[
\begin{aligned}
 P={}&h(2+p+q,z-y+r,1-r+y)-h(p,1-p)-h(q,2-q)+h(a,q)\\
 &-h(r,1-r)-h(y,v-y)+h(z-y-1+q/2,r),\\
 T={}&h(a,2-a)-2\ln2+h(v,1-v)-h(1-r,y).
\end{aligned}
\]
Indeed the flexible ordinary children on the left can split proportionally to a and $q$, and the available e between Z and R can split proportionally to the other masses at those two parents. This gives the two final parent costs involving $a,q$ and $z-y-1+q/2,r$. It retains the required common allocation on de. On these laws a and b are already on that side by legality even when distinguished in the warning. No reassignment of a first movement of u is hidden in this minimization after the initial change.

Use the supporting plane of $P+\lambda T$ at
\[
 (p,q,r,y)=(.516643,.501593,0,.157985),\qquad \lambda=1.436878.
\]
The two channel costs are convex before partial minimization. The one-sided $r$ derivative is $\ln((1+y)(z-y-1+q/2)/(z-y))+\lambda\ln(1+y)>.049$. The sum of the absolute remaining derivatives weighted by the allowed widths $1,2,.18$ is below $10^{-5}$. The interval checker gives a lower early base exceeding 2.4581 before the movement allowance and 2.452 even after it. This exceeds the informed budget. The gap persists even if all other early controls can be separately optimized. Thus an encoder choosing the right side for u with a fixed probability cannot solve this problem. A transmission useful only for the later split of v would miss the necessary action.

## Constructing the two cells

[All intervals](sixtyone/issued_family.py) · [Endpoint choices](../artifacts/campaign61/issued_family.json)

Use the actual X,Y after 4 and Z,W after 11. Keep $p,q$ as above. Write $d$ here for u mass **sent left**, $x=1-s-d$ and $z=4+s-p-q$. At a known $s$ issue the first program for $a\le A$, the second otherwise. The first uses $p=.545320,q=.635960,d=0$ everywhere. The second uses the last three entries below. Ties at band edges can use either complete pair.

| $s$ | $A$ | $p$ | $q$ | $d$ |
|---|---:|---:|---:|---:|
| 0 to .015 | 1.0135 | .450 | .200 | .01000 |
| .015 to .030 | 1.0155 | .454 | .230 | .00720 |
| .030 to .050 | 1.0170 | .460 | .250 | .00530 |
| .050 to .090 | 1.0190 | .468 | .285 | .00365 |
| .090 to .160 | 1.0220 | .480 | .350 | .00260 |
| .160 to 1 | 1.0250 | .500 | .400 | 0 |

For $0\le y\le v$ the early and terminal inequalities reduce to
\[
\begin{aligned}
 h(7-z-x,z+x)-h(p,1-p)-h(q,2-q)-h(x,d)
 +h(a,q)+h(z-y,x+y)-h(y,v-y)&<7\ln 2.4506,\\
 h(a,2-a)+h(1+s,1-s)-4\ln2+h(v,1+s-v)-h(x,y)&\le0 .
\end{aligned}
\]
The X,Y split of the flexible letters is made **after** disclosure. First actions remain binary. Hence the first base of two is respected. The arguments use real probabilities, with the [existing conditional type construction](campaign59_hiddenfv.md) to pass to rates.

For a band $s_0\le s\le s_1$, write $c=s-s_0$. Start with $s_0,v_0,y_0$. At $s$ take $v=v_0+c$ and $y=y_0+c$. This keeps the parent totals fixed. The early bill rises by at most
\[
     K=h(1-s_0-d,d)-h(1-s_1-d,d).
\]
The terminal excess has derivative
$\ln(y/v)+\ln((1-s)/(1-s-d))$
along this displacement. Its increase is at most the same $K$ by integration. This formula includes the dependence of the visible entropy on $s$. My preliminary trial used an incorrect change to that entropy. Recomputing it exposed a conflict near .04 for a fixed threshold. A separate preliminary grid missed the unshifted $v=0$ endpoint. It ruled out the provisional .05–.09-band second choice, so I included that endpoint and tested the displayed replacement.

For $v<c$ set $y=v$. The early bill then increases up to $c$ since $z-v>x+v$ throughout. On saturated segments $y=v$ the terminal excess is maximized at $v=s+d/2$, by differentiation, hence the $s_0$ saturated check plus $K$ suffices. At $d=0$ the saturated maximum is nonpositive identically. These transfer estimates work through $s=1$ by continuity.

For the first program charge the early entropy at $a=A$ and the late one at $a=1$. The second program divides its interval of a only for the **later** choice of y. On each resulting interval charge the right endpoint in the first inequality and the left endpoint in the second. For each such check add $K$ at $s_0$. The archived pieces start at $v_0=0$ and end at $s_0+1/2$. Each entry gives the right endpoint and the two ordinates for linear interpolation **on that piece**, in billionths. Either eligible value at a joint is valid. Beyond the last point keep the last ordinate. Both inequalities can then only improve.

For a saturated piece check the monotone early endpoint and the global saturated terminal maximum. Otherwise let $[l,r]$ be the interval and $b$ the slope of the proposed ordinate. The early second derivative is at least $-4b^2$, from the binary entropy at the two moving parent masses. The subtracted entropy is convex after negation. The terminal second derivative is at least $-1/l-1/(1+s_0-r)$, since $-h(x,y)$ is convex. Add the respective curvature allowances $(y_r-y_l)^2/2$ and $(r-l)^2(1/l+1/(1+s_0-r))/8$ to the larger endpoint costs. This checks every point and allows the true second control to move. A frozen-control check would lack these terms.

The proposed ordinates may use ordinary logarithms. The verification kernels use integer arithmetic. Reduce each positive log argument by powers of two to $[1,2]$, then use 28 odd terms at $w=(x-1)/(x+1)$ with $|w|\le1/3$. The omitted tail is below $2^{-72}$. At precision $Q=2^{72}$ the argument and square errors are at most one and three last units, each successive odd-power error below five by contraction, and each summand error below six. Even including powers of two the log error is below $12,000/Q$ on this grid. Multiplying by the masses and taking all the sums stays well below the check allowance $10^{18}/(10^9 Q)$. The exceptional equality for saturated $d=0$ was proved exactly.

## A strictly slack three-way obstruction

At $s=0$ move $\epsilon_0$ of c evenly into d,e. For a fixed conditional channel, coupling by this amount changes either mutual information in seventh units by less than $10^{-20}$. The [interval check](sixtyone/issued_pivot.py) uses four change-flag entropies with a conservative alphabet of 10,000 after projection. The enlarged menus, the proportional splits and their converse preserve legality regardless of this marginal change. In the constructive direction keep the conditional first probabilities, resulting in changed masses on c and de. Even if the old second probabilities are kept, the early margins suffice. Terminal entropy falls strictly at every point since three equal ordinary masses become unequal with constant total and unchanged merger. This proves strict slack under both programs. The same argument applies to the actual paired channels of A,B,C from LX.

For necessity take any common strategy back to the old masses with these tiny allowances. On A,
$h(1-\epsilon,\epsilon)-h(1-2\epsilon,\epsilon)>9\cdot10^{-19}$ for $\epsilon=10^{-9}$.
Thus less than $2\epsilon$ can go left. The projection error on B,C for clearing this amount is below $6\cdot10^{-8}$ instead of $3\cdot10^{-8}$. The [old estimates](campaign60_walkcellstriple.md#two-demands-on-q), with lower bases 2.45163 at $q=.1$ for B and 2.47330 at $q\le.1$ for C, retain their strict contradictions. The new pivot lower bound on D likewise tolerates this perturbation. Consequently every pair in the old triple is serviceable, all three together fail, and the visible six-warning channel must retain some sensitivity to a. The proof concerns the terminal and early bounds in the stated fiber. It is not a classification of all perturbed budgets.


## A 28-bit bound on the full five-warning region

[Outward arithmetic](sixtyone/issued_cells.py) · [Slope partitions](../artifacts/campaign61/issued_cells.json) · [Separation and constrained curvature formulas](campaign60_walkcells.md)

Return here to **unit** total masses and let $d$ again denote the total de mass. Put $N=32766$, $\delta=1/N$. Quantize each hidden coordinate **only within its visible range**, namely $a\in[0,a+b]$, $v\in[0,m]$. Since $(a+b)+m\le1$, the two positive numbers of intervals (using one on a singleton) sum to at most $N+1$. The product is at most $16383\cdot16384=268419072<2^{28}$. With a already visible use at most $N<2^{15}$. Each square has coordinate widths at most $\delta$. The public visible type determines the boundaries. As in LX, this counts common cell messages over and above knowledge of the visible type.

Here is the enlarged-domain proof. Apply [the finite-list separation test](campaign60_walkcells.md#separation-across-laws) with law weights $\rho_i$, individual slopes $\theta_i$ and mean slope $\theta$. Under the common trial at the mean slope, changing to the individual slopes costs at most $\theta(1-\theta)\operatorname{osc}\Delta$, with $\Delta=I_3-I_2$. The [original coupling](campaign60_walkcells.md#separation-across-laws) bounds that oscillation by
\[
  2\delta(1-\ln(2\delta)+\ln5)<.0008 .
\]
On $[0,.5]$ the checked slack is at least $.0008\theta$, on $[.5,.6]$ at least $.0005\theta$ and on $[.9,1]$ at least $.0008(1-\theta)$. These use the old allocations and dual budgets and the new endpoint evaluations of the convex log norm on fifteen intervals. They dominate the price change on those ranges.

On the remaining interval the saved average includes at least $\theta D$ where $D$ is the terminal divergence at the mean law from the support trial prior. The arithmetic uses the [same critical prism](campaign60_walkcells.md#concentrating-the-remaining-tests). If $D\ge .00035$ then $.0008(1-\theta)\le D$ already. Otherwise each ordinary mass at the mean is within $\sqrt{.00035/2}$ of critical by Pinsker. Thus a, b and f on the whole square lie in $[.119,.194]$. For $r>.1$ each private star mark gives $v>.036$ from $.078-\sqrt{.00035/.2}-\delta$. Here $r$ denotes the trial private fraction.

Using the [two derivatives](campaign60_walkcells.md#concentrating-the-remaining-tests), the a cost per unit is below 2.4 since $X\ge a$ and $Y\ge(1-k)b>.023$. For v the negative part costs at most $\ln(1/.119)$, the positive part at most $.74\ln(1/(.74\cdot.036))<2.7$ when $r>.1$. For $r\le.1$ integrate the positive part from zero to bound it by $.1\delta(1+\ln(10/\delta))<1.4\delta$. The two terms have opposite signs throughout. Thus $5.2\delta$ bounds the oscillation.

It remains to consider $D<5.2\delta(1-\theta)$. Mean ordinary deviations are then below .0057. Each star binary divergence is below $104\delta$ by the marked experiment since $(1-\theta)/r<20$. At deviation .032 it would be at least $.032^2/(2\cdot.152)>104\delta$. This uses the upper bound .12 on the critical mass and the lower second derivative along the intervening segment. The full segments thus fit within ordinary and star boxes of radii .006 and .033. If $D<10^{-7}$, use the smaller .0021 and .0035 boxes of LX, since adding the new $\delta$ still fits by the same binary bounds. In particular $10^{-7}/r<.00002$, below $.003^2/(2\cdot.123)$.

Keep the common first channel and use the actual implicit second choice along each segment from the mean. As in [the LX derivation](campaign60_walkcells.md#change-the-second-action-to-remove-the-varying-price), set $n=v-y$, $G=\ln((z-y)/n)$ and require $\Delta$ constant. With $\alpha=\ln(b/(a+q))/G$, $\beta=\ln(f/n)/G$ and $\tau=\ln(1+x/y)/G$, the derivative is $dy=\alpha da+\beta dv$. The common constrained second differential includes
\[
 \tau\left[(1/b+1/(a+q))\,da^2+dv^2/f+
            (dv-dy)^2/n-dy^2/(z-y)\right]
\]
in addition to the direct terminal second differential. Omitting that control term would give a different test. The [enclosures](sixtyone/issued_cells.py) verify strict feasibility, $|\alpha|+|\beta-(1-r)|<1$, and the curvature inequalities on 17 medium and 34 local slope intervals. The first-derivative bound ensures continuation inside $|y-(1-r)v|\le\delta$, the initial value at the mean being exactly the trial. The local form is negative definite. In the medium box my attempt to certify the old bound $100\,\mathrm{Id}$ failed near .895646. The check instead gives an upper bound $250\,\mathrm{Id}$.

Since $\Delta$ is constant the varying-price charge vanishes. At the mean, the flexible X,Y reoptimization could only lower the trial bill. Averaging the second-order expansion cancels its linear part. In the medium case use **variance** in each coordinate, at most $\delta^2/4$, in place of the squared diameter. The total remainder is at most $250\delta^2/4<.6\cdot10^{-7}\le\theta D$. In the local box it is nonpositive. This proves all required separation inequalities on the larger cells. Compactness and the old type rounding then give the claimed finite common alphabet. The bounds are sufficient, not claimed minimal.
