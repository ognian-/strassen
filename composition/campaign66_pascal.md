# The eighth Pascal visit is forced by either low moment

[Forecast](campaign66_pascal_forecast.md) · [Clean reader](campaign63_pascal.md) · [Seven or eight](campaign65_pascal.md) · [Positive laws](sixtysix/pascal.py) · [Replay](../artifacts/campaign66/pascal.json)

On **every interior equal-noise blend** of the [Pascal staircase](campaign62_pi.md), allow one arbitrary visit. The exact adaptive price of the clean minimax guarantee is

| Honest readings permitted to change | Visits |
|---|---:|
|Neither low, even if all highs change|7|
|Only index 0|8|
|Only index 1|8|
|Any indices|8|

The lower bound of eight still holds if the variable low is named in advance and its honest movement is bounded by an arbitrarily small positive cap. A single physical measure underlies all honest visits in each explanation. Maximum required physical height stays $2k+1$. The adversary below constructs two different positive laws that need incompatible decisions. A missing formal polynomial coefficient or an unfavorable gate table would not establish the lower bound.

## Setup and upper bounds

Write $m_i=\int t^i\,d\mu$, $L=\int(1+t)^{-1}d\mu>0$ on $[0,1]$. An honest reading satisfies $|w_i-m_i|\le\delta L$. The acceptable answers for $\mu$ form $[(1-V)L,(1+V)L]$. Call two explanations conflicting if these intervals are disjoint. Let $U=k-1,\ W=k$, and use $x,y,\alpha,V$ from the [three-visit theorem](campaign63_pascal.md#the-rule). In the oriented lows
\[
             X_0=\alpha w_0,\qquad X_1=-w_1
\]
choose $U$ at $X_0+X_1\le0$, $W$ at $X_0+X_1\ge0$. At a tie either works. With $P_j,B_j$ as there put
\[
 D_j=j-1+jy,\quad C_j=y^{2-j}/D_j,\quad A_j=1+y(1-(1+y)/D_j),\quad
 N_j=A_j-\delta(A_j+1+C_j),\quad \lambda_j=(1-V)/N_j .
\]
Then
\[
 \begin{split}
 P_j\cdot w&=(A_j/\alpha) X_0+X_1+C_j w_j,\\
 B_j\cdot w&=P_j\cdot w-d_j(X_0+X_1),\qquad d_U>0>d_W,\\
 (1-V)L&\le\lambda_j P_j\cdot w,\qquad (1+V)L\ge\lambda_j B_j\cdot w .
 \end{split}                                                    \tag{1}
\]
Both polynomials increase in both oriented lows. The chosen high gives $P_j\cdot w\le B_j\cdot w$. Thus common honest readings there certify compatibility.

When both lows have fixed honest answers, repeat each twice. If a pair disagrees, buy that low again. The error has then been spent and subsequent indices need just one visit. If both pairs agree, buy the selected high three times and use its median. Convexity of the honest interval suffices on that high. The [six-visit obstruction](campaign64_clock.md#pascal-with-one-corrupted-visit) proves sharpness.

For drifting lows start with two visits to each low. There is a sharper seven-visit branch than the [previous case split](campaign65_pascal.md#two-purchases-at-each-low). Form the rectangle of the two answers on each axis. If the **two crossed corners** $(\min X_0,\max X_1)$ and $(\max X_0,\min X_1)$ permit the same high, buy it twice. Two explanations excusing different addresses are always compatible:

* A low and a high excuse share a high and a low pair selecting it. Each row or column contains a crossed corner.
* For different low excuses, take the larger target's upper numerator $P$ at its maximum on the excused axis and minimum on the other. The actual honest value on the excused axis can only decrease this upper bound. The smaller target's lower numerator $B$ can be read at the same crossed corner by monotonicity on its own excused axis. There is a common high. Equation (1) gives overlap.

Consequently at most one address type has an internal conflict. An interval meeting two disjoint intervals contains the gap between them. Buy that address a third time. The median resolves the conflict since a low median lies between its two original answers and the other low can still be chosen to keep the gate. If only the last answer is excused, the earlier transcript had no error and can be assigned an artificial earlier excuse. Once there are no pairwise conflicts the whole family of closed answer intervals has a common point, as in LXV.

Otherwise one low indexes opposite constant lines. The [eight-visit procedure](campaign65_pascal.md#two-purchases-at-each-low) buys both highs once and that low a third time. Explanations excusing the other low are compatible with all other types. If they conflict internally, buy that low again. Otherwise use the median of the first low and one answer on the other to select the high to repeat. The only possible lack of a common answer there is when both excuses fall on that high, in which case both original lines of lows are honest and can select the opposite high. This proves the upper bound. The physical height is unchanged since these visits use just $0,1,U,W$ and even the full horizon ending at $U$ has strictly worse minimax error on an interior blend by the [unique linear optimum and opposing laws](campaign62_pi.md).

## Two records separated only on one low

Fix the variable low, index 0 or 1. Start at the common tight record $w^*$ of the two opposing laws $\mu_+,\mu_-$. Its oriented low sum is zero. Keep the other low fixed, and on the variable low use the two answers for which
\[
                   s=X_0+X_1=\pm\varepsilon .
\]
Thus the corresponding physical changes are $\pm\varepsilon/\alpha$ at zero, or $\mp\varepsilon$ at one. Use the midpoint of the two opposing moments' **honest overlap** at each slack index. The overlap is strict away from the four contacts and uniform for any fixed blend, even if any larger index is offered, since both sequences tend to zero. We work with sufficiently small $\varepsilon>0$.

Here is the key local construction. When the **first** high visited is $j$, let $i$ be the other high. Choose the wrong corner for $j$:
\[
                 s=+\varepsilon\text{ for }j=U,\qquad
                 s=-\varepsilon\text{ for }j=W.
\]
We construct a large law $M$ and a small law $m$ fitting the two lows at $s$ and the same report at $j$, with
\[
                   (1-V)L(M)>(1+V)L(m).                    \tag{2}
\]
They will be the laws we need if the variable low is bought three times. If bought only twice, a small move of **one** law will fit the other high too while keeping (2).

To construct $m$ use one atom near $x$ and saturate the small-law bounds
$w_0=m_0+\delta L,\ w_1=m_1-\delta L$. Its position $t$ is uniquely determined nearby since
\[
       w_1/w_0=t-\delta+\delta^2/(1+t+\delta)
\]
is strictly increasing. At each high write $h_\ell^-=m_\ell(m)+\delta L(m)$ and issue $h_j^-$ at the first one.

For $M$ vary both masses at $0,t$ and the position $t$ near $y$. Saturate the large-law bounds
\[
 w_0=m_0-\delta L,\qquad w_1=m_1+\delta L,\qquad h_j^-=m_j-\delta L .
\]
These are smooth coordinates at $\mu_+$. Indeed $P_j$ has contact for $(1+t)P_j$ at 0 and stationary contact at $y$. Thus the differential of its reading on these three boundary values equals $N_j\,dL$. A kernel variation fixes $L$ and then all three moments $0,1,j$. Those moments have invertible differential on this family, since the ratio of the last two is $t^{j-1}$ and both masses are positive. Apply the inverse function theorem. All atoms and masses stay legal.

Put $h_\ell^+=m_\ell(M)-\delta L(M)$. At either high, using its own boundary value on each law, (1) is exact to first order since the large contacts at $y$ and the small contact at $x$ are stationary. At zero the large atom stays fixed. Therefore
\[
 \begin{split}
 (1-V)L(M)-(1+V)L(m)
 &=\lambda_j d_j s+O(\varepsilon^2)\\
 &=\lambda_i\big(d_i s+C_i(h_i^+-h_i^-)\big)+O(\varepsilon^2).
 \end{split}                                                    \tag{3}
\]
The first line proves (2). The second tells us exactly what must be moved. The unused high has a **positive** gap
\[
       h_i^+-h_i^-=
 \frac{(\lambda_j/\lambda_i)|d_j|+|d_i|}{C_i}\,\varepsilon+
 O(\varepsilon^2).                                               \tag{4}
\]
The first high must be known before choosing which law will absorb this gap.

## How much movement is needed?

Uniformly in the interior, the linear coefficient in (4) is at most $625/452<1.383$ for $i=W$ and at most $(625/636)y^{k-2}$ for $i=U$. Here are details so that the comparison remains valid far up the staircase.

From the [switch estimates](campaign62_pi.md#bounds-making-the-continuation-uniform) we have $y>.84$, $1/3<u=x/y<1/2$, $x>.28$, $\alpha<x$. The noise formula with $h=x-ry$ there gives $h<x/2$ and
\[
 c^{-1}=1+1/(1+x)+h-(x-h)/(1+y).
\]
Since $\delta=ch$ increases in $h$ at fixed $x,y$, it follows that $\delta<.3x<.15$. Also $y^{k-2}>1/2$. For $k=4,5$ use $.84^3$, and for $k\ge6$ use $1-y\le .72\cdot 2^{3-k}$ from the switch equation and Bernoulli's inequality. Thus $C_j\le 2/4.52$, $A_j\ge 1+.84(1-1.84/4.52)$ and $1<N_j<2$.

Now
\[
 |d_U|+|d_W|=\frac{y(F'_k(u)-F'_{k-1}(u))}{1+2x-\alpha}
 \le\frac{y(1+y)^2}{(1+x)D_UD_W}.
\]
Indeed the positive term $u^{j-1}(j+(j+1)x)/D_j$ in $F'_j$ decreases with $j$, so one can use just the difference of the constant terms. Use $\lambda_j/\lambda_i<2$ in (4). For $i=W$ the coefficient is at most $8/(1.28\cdot4.52)$. For $i=U$ divide it by $y^{k-2}$ to get at most $8/(1.28\cdot6.36)$. These are the displayed fractions.

## The second pair of physical laws

In the orientation $(\alpha w_0,-w_1,w_U,w_W)$ the large law supplies **lower** endpoints of the honest intervals at the contacts and the small law supplies **upper** endpoints. Every change below is small. Only those near endpoints need checking since the opposite ends have a fixed positive margin.

**First $U$.** Issue $h_W^+$ at $W$. The original large law $M$ accepts both highs and the positive corner. The small law $m$ accepts both corners, but only the first high. Move $m$ towards a point mass at one scaled to preserve the unchanged low's small-law boundary. This decreases its target since at fixed $w_0$ or $w_1$ the corresponding boundary per unit target increases with $t$. Spend $1.95\varepsilon$ of the $2\varepsilon$ available in the variable low, leaving its negative corner honest. The $U$ ceiling increases too since the endpoint mass gives a higher ceiling than the original atom.

For variable low 1, every unit of oriented low spent gains at least one unit of ceiling at both highs. In fact at $t=1$ the ordinary high and first moments coincide, while at the original atom the former is smaller and the target decreases in the move.

For variable low 0 the gain per oriented unit at high $\ell$ tends to
\[
 \frac{g-h_\ell}{1-\alpha g},\qquad
 g=\frac{1+\delta/2}{1-\delta/2},\qquad
 h_\ell=\frac{(1+x)x^\ell+\delta}{(1+x)x-\delta}.
\]
The denominator is positive since $\alpha<1/2$ and $\delta<.15$. At $W$ this ratio exceeds $.73$. Indeed $\alpha>.7x$ and
$h_W\le((1+x)x^3+.3)/(1+x-.3)$. For $x\le.4$ use $h_W<.40$ and $\alpha>.196$, and for $x>.4$ use $h_W<.47$ and $\alpha>.28$. At $U$, $x^{U-1}\le1/4$ in the same bound gives $h_U<1$. Thus in both low experiments the $W$ ceiling gains more than $1.95\cdot.73\,\varepsilon$ to first order, enough by (4). The moved small law and the original large law conflict and share both highs, needing opposite low corners.

**First $W$.** Issue $h_U^-$ at $U$. The original small law $m$ accepts both highs and the negative corner. The large law $M$ accepts both corners and the first high. Move $M$ to use the positive corner and lower its $U$ floor.

* For variable low 1 move $1.5\varepsilon/t$ mass from the positive atom at $t$ to zero. The target increases and the oriented floor rises by at most $1.5\varepsilon$. The $U$ floor drops by at least $1.5t^{k-2}\varepsilon$.
* For variable low 0 increase the mass of the positive atom by $\varepsilon/\alpha$ and decrease its position so that its first moment stays fixed. Again the target increases. Its oriented floor at zero rises by at most $\varepsilon$ and the unchanged first-moment reading becomes easier. At $U$ the ordinary moment drops to first order by $(U-1)y^U\varepsilon/\alpha$, since with its first moment fixed the atom's $U$-th moment scales as its mass to power $1-U$. This exceeds $y^{k-2}\varepsilon$ to first order.

Either move lowers the $W$ floor too. By (4) the moved large law and the original small law conflict and share both highs. This proves both physical continuations with positive measures. Only the law used for one side of the final indistinguishable pair changes between the two budget cases. No law changes during an explanation.

## An online adversary against every seven-visit policy

Call the fixed low $A$, the variable low $X$ and the high group $\{U,W\}$. Three preliminary facts prevent an adaptive choice of the last address from escaping the construction.

1. If any of these groups gets at most one visit, **every** sufficiently small neighborhood of the common tight history contains a smaller neighborhood on which that deficiency is fatal. Indeed [perturb the larger law](campaign63_pascal.md#which-visits-really-are-forced) missing that group. Add mass at zero for missing index zero, shift some mass from $y$ to zero for missing index one, or move $y$ upwards at fixed first and zeroth moments for missing highs. Each strictly increases the target and puts the retained tight readings in the interior by the increased allowance or by moving the high moments downwards. Mix a sufficiently small amount of the perturbed larger law into the old smaller one. This makes all retained inequalities strict on the smaller side too, keeping the decisions disjoint. Both can excuse the sole visit to the missing group.
2. With two high visits one can also **split the high visits** if the first high has yet to be issued. Take the strict pair just obtained when both highs were missing. Respond to the first high with a nearby honest value of one and to the second with one of the other. Each excuses the other's visit. Even for a repeated high, all honest high reports of each explanation are fixed.
3. Choose the neighborhood for fact 1 first, then choose the perturbation and mixture in fact 2 small enough that their high answers can lie in it. Finally take $\varepsilon$ small enough for all the preceding arguments and the slack of both pairs. This order also covers a policy that changes its mind about the eventual counts. Slack addresses always get the same interior replies. Uniformity follows by the exponential tails at atoms below one and the $O(\varepsilon)$ mass added at one.

Now answer the first two $X$ visits at the two opposite corners in a fixed order. Answer $A$ at its common value. If a high comes before the third $X$, commit to the pair of high answers just constructed for that first high. At the third $X$ repeat its wrong corner. If the third $X$ comes first, repeat either corner and split the future highs as in fact 2. Further repetitions can keep earlier values once a deficient group is forced. Pad shorter policies to seven visits.

When there is no deficiency, there are only the following cases.

* **Two visits to $X$.** Use the moved pair. Each law excuses the other corner and is honest at every other visit, including up to three visits in the high group.
* **Three visits to $X$, with a high before its third visit.** There are exactly two high visits. Use the original pair in (2). On first $U$ the large law excuses the negative corner and the small law can excuse $W$. On first $W$ the small law excuses the positive corner and the large law can excuse $U$. If the same high repeats, no high excuse is needed.
* **Three visits to $X$ before any high.** There are again only two high visits. The split in fact 2 works.

These are identical histories with incompatible targets, so seven visits fail. The [replay](../artifacts/campaign66/pascal.json) partitions all $5^7$ address words, grouping slack addresses under one letter. It also constructs the original and moved measures at seven midpoint blends and both choices of the first high and variable low. These numerical examples check the strict signs and derivative predictions. The inequalities above give the all-blend proof even when the necessary displacement is too small for floating-point tests.

## What changes on the return to a fixed record?

Only the named low needs honest variation. Every other index has a fixed honest response on the realized history. At the variable low all honest reports differ by at most $2\varepsilon$ in its oriented units and can change only a bounded number of times. Thus even a positive bound on their *total* variation can be respected. At zero movement on both lows the direct seven-visit procedure applies. This singles out uncertainty **before** the branch choice. A drift allowance solely on the readings reached after the choice has a different cost.

The numerical idea of using the same displaced smaller atom for both possible first-high decisions failed. Different powers change at different rates on that atom. The repair pairs one law saturating the wrong gate with a second law reached by moving a small amount of mass. It is the same loss of information as in a continuation test with an undisclosed future address. Which explanation survives depends on the date of the third low. In the reverse direction, the proof predicts that a small drift budget can change an exact minimax price discontinuously even with smooth contact branches. On a pure step the single fixed high needs no gate and seven drifting visits suffice by the constant-gate case. No such discontinuity follows just from having three contacts.

The result concerns exact minimax error over arbitrary positive measures. Evaluating one known Pascal law is a separate numerical problem. Strict margins depend on the interior point. They give no uniform precision bound near a pure-step endpoint and no lower bound for a positive relaxation of the target error.
