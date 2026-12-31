# LIX · Which warning has to separate?

[Forecast](fiftynine/sixalarms.md) · [Actual repair prefixes](campaign59_calendar.md) · [Five-warning proof](campaign59_alarms.md) · [Interval calculation](fiftynine/sixalarms.py) · [Results](../artifacts/campaign59/sixalarms.json) · [Independent check](../test_composition59_sixalarms.py)

**If six local warnings suffice without a common message, they must separate $a$ from $b$.** On the eight compulsory end-3 losses the only remaining partition is
\[
                 a,\quad b,\quad c,\quad de,\quad fv,\quad u.
\]
The two letters $a,b$ are the losses of original rows 3 and 6. At their optimum both take the same first movement. The need to know their difference comes from the cost of the **second** movement. With a separate common message even five warnings suffice using arbitrarily slowly growing bit budgets.

Keep the [three dates and the individual optimality requirement](campaign59_alarms.md). The first sender sees the ordered list of deterministic local warnings. All actual losses become known to it between repairs one and two. The warning law is required to preserve the entire informed rate region. A failure at its least terminal base with early base two therefore rules it out.

## Testing both alternative splits on the real movements

Use the supporting slope $\theta$ in $(39/64,41/64)$ and its tight source law from the [equality argument](campaign59_alarms.md#why-fewer-cannot-suffice). Write the probabilities of $a,b,c,d,e,f,u,v$ as $A,B',C,D,E,F,U,V$. Let the first observation be just the side of the movement, with 4 or 12 on the first side and everything else on the second. Its conditional probabilities of the first side are
\[
                  1,1,\tfrac12,j,j,0,r,0
\]
in the same letter order, using the earlier $j,r$. This conclusion needs only the maximizing parent menus. A first address within a side need not be unique. Hence even a six-way warning refines the partition $ab,c,de,fv,u$. If it does not split $ab$, its only extra split can be $de$ or $fv$.

Set
\[
 x=U(1-r),\quad y=(D+E)j,\quad z=E(1-j),\quad
 Z=C/2+(D+E)(1-j)+F+V .
\]
Here $U=V$, $D=E$, $Z=1/2$, $y=A(2^\theta-1)/2$ and $z=A(1+2^\theta)/4$ by substitution in the [rate formula](campaign59_calendar.md#all-exponential-rates). Put $h(p,q)=(p+q)\log_2(p+q)-p\log_2 p-q\log_2 q$, continuously extended at zero.

On the original law write $I_0$ for the information of this first-side bit about the input. Project the first two actions of the tight solution to the four full menus X, Y, Z, W, retaining the side. The information of this projection is exactly one bit. Indeed the supporting test forces equality for both budgets already on the projected menus. Applying the chain rule gives
\[
               1=I_0+h(A,y)+h(Z-x,2x)-h(V-x,x).
\]
On side one, $a$ needs X and $d,e$ need Y. All other letters on that side use the same X to Y ratio $A:y=k:(1-k)$ as the marginal. On side two, W receives mass $x$ each of $u$ and $v$. Only $v$ contributes conditional randomness to the Z versus W decision.

Change the independent input law, moving all $b$ mass to $a$. Also move all $e$ to $d$ if that pair is unsplit, and all $v$ to $f$ if that pair is unsplit. This preserves the complete law of the warning word. With no common message the averaged conditional distribution of the first side given a warning stays unchanged. So does $I_0$, since the channel factors through the warning. As in the original converse, take a converging subsequence of coordinate-averaged channels. The per-board information of the averaged first two actions is bounded above by the limiting second budget by independence and convexity.

The [actual menus](../artifacts/campaign59/calendar.json) show that on side one no second action can serve both $a$ and either of $d,e$. On side two no second action can serve both $u$ and any of $c,d,f$. In particular $11,14$ *can* serve $e,u$ and so excluding $e$ from this last lower test matters. Condition on membership of each displayed separated set. The nonnegative cost of detecting membership itself can be dropped. This gives
\[
        I_2^{\rm changed}\ge I_0+h(A+B',y)+h(Z-\ell,x),
\]
where $\ell=z$ if $de$ was split, $\ell=V$ if $fv$ was split, and $\ell=0$ at five warnings. This argument uses all possible prefixes on the changed law, including nonmaximizing ones.

Subtract the **exact** first-law identity before bounding over the slope interval. The [outward interval checks](../artifacts/campaign59/sixalarms.json) use 512 subintervals of width $1/16384$ and 25 decimal places. They enclose the difference between the lower test and one in the following open intervals.

| Extra distinction | Difference in thousandths of a bit |
|---|---:|
| None | $(10,30)$ |
| $d,e$ | $(1,25)$ |
| $f,v$ | $(1,25)$ |
| $a,b$ | $(-25,-5)$ |

For the last row leave the $b$ mass in place, keep only $a$ against $d,e$ and use $\ell=0$. Both alternative splits therefore fail. The surviving split passes this lower test only. The independent replay reconstructs the original information directly from the four columns of the channel. To return to all 31 losses use the [physical forwarding table](campaign59_calendar.md#physical-order-first) for upper bounds. Necessity already holds on the eight indispensable letters.

## How precisely must a count arrive?

Here is a different result with an extra message. The earlier controller uses exact global counts for the two mixed classes $ab,fv$. At five warnings pick any integer $q=q(n)$ tending to infinity with $q\le n$. Give it the counts of $b,v$ rounded **down** to multiples of $\lceil n/q\rceil$. This costs at most $2\lceil\log_2(q+1)\rceil$ bits. With the surviving six warnings give only the rounded count of $v$.

Plan for a modified input that changes excess $b$ to $a$ and excess $v$ to $f$. The sender has the exact modified counts before the first movement. It can designate which positions changed after receiving the true loss list. Their first movement had no dependence on that choice. Execute the count-based construction through the second movement. Each modified $a$ must have been assigned X, which has a real $b$ continuation under the **same first two actions**. Likewise $f$ must have been assigned Z, which has a real $v$ continuation. Replace just these final children. The surviving initial prefixes and the forwarded physical histories meet the original individual prices.

At most $m=2(\lceil n/q\rceil-1)$ changes were needed. Each terminal word has at most $\sum_{i\le m}\binom ni$ resulting words, since its letter specifies which correction is possible at each position. This factor costs $o(n)$ bits by the entropy bound, preserving all three rates. Thus any diverging common bit budget suffices, for example $O(\log\log n)$ bits by taking $q$ of order $\log n$. The [local curvature proof](campaign59_hiddenfv.md) subsequently reduces even this growth to a fixed finite bound. This conclusion concerns rates and may change exact finite counts.

## A smaller test for the remaining six-warning case

For the four displayed physical parents the following continuous test suffices to attain proposed second and final budgets without a common statistic. Give the six warnings arbitrary probabilities $a,b,c,d,m,u$ in the order at the start of this chapter. Here $d$ now counts both $d,e$ and $m$ counts both $f,v$. Let $v$ vary from zero to $m$ only after the first movement.

Choose first-side masses $p\le c$ and $q\le d$ for the third and fourth warnings, and second-side mass $x\le u$ for the last, all nonnegative. Put
\[
 z=c-p+d-q+m,\qquad
 I_0=h(1-z-x,z+x)-h(p,c-p)-h(q,d-q)-h(x,u-x).
\]
Both $a,b$ take the first side and $f,v$ the second. After disclosure assign mass $y\le v$ of $v$ to W, with the remaining $v$ going to Z. Send $a$ to X and the first-side part of $d,e$ to Y. All other first-side choices split in ratio $a:q$ between X and Y, or use one common choice if both vanish. The two information charges are
\[
\begin{aligned}
 I_2 &= I_0+h(a,q)+h(z-y,x+y)-h(y,v-y),\\
 I_3 &= H(a,b,c,d,m,u)+d+h(v,m-v)-h(x,y).
\end{aligned}
\]
Indeed W is the only shared terminal. The $d$ term buys both actual children at every combined $de$ position. As in the five-warning construction choose first words by covering the warning type. Split $fv$ after the first action, where this whole class had a deterministic side, and combine $de$ until the last expansion. The conditional covering step can use the polynomially many refined types. This proves sufficiency if, at every warning law, one choice of $p,q,x$ works for all $v$ with $y$ chosen subsequently.

There is a scalar simplification. Given a terminal budget, reject an impossible $I_3$ at $y=v$. Otherwise let $y_*$ be the smallest feasible $y$. Then choose
\[
                y=\max\{y_*,vx/(z+x-v)\}
\]
when $z+x>v$, and $y=y_*$ otherwise. The derivative of the variable part of $I_2$ in the interior has the sign of $y(z+x-v)-vx$. Boundary cases follow by continuity, or directly when all second-side letters are $v$.

Two further simplifications apply **before** the unknown split.

* The smallest possible worst terminal rate at fixed $x$, ignoring the second budget, is $H(a,b,c,d,m,u)+d$ plus zero if $x\ge m$, or plus $m+x-h(m,x)$ otherwise. Indeed take $y=v$. The remaining term $h(m-v,v)-h(x,v)$ has derivative $\log_2((m-v)/(x+v))$, so the hardest split is $v=\max(0,(m-x)/2)$.
* Fix $s=p+q$ so that $z$ is fixed. For every $v,y$ simultaneously choose
\[
           p=\min\{s,c(a+s)/(a+c+d)\},\qquad q=s-p .
\]
  Take $p=q=0$ at zero denominator. As a function of $q$ the only variable part of the second bill is $-h(s-q,c-s+q)-h(q,d-q)+h(a,q)$. Its derivative is the increasing function $\log_2((c-p)(a+q)/(p(d-q)))$. The formula solves the stationary equation with clipping to $0\le q\le d$ and $0\le p\le c$. When one of the classes is empty the split is forced.

Thus only two controls $x,s$ and one later scalar $v$ remain in this sufficient test. It keeps six local values and all three dates. Failure of this restricted construction alone would leave other ordered prefixes to check.

The earlier [scale disclosure](campaign59_clock.md#what-counts-as-one-bit) distinguishes a bit per child from a name per node. The same issue arises here in reverse. A coarse shared count can be completed using sparse terminal changes because the earlier purchases physically admit both continuations. For the clock the corresponding test is to withhold address digits until after an initial scan and to price the remaining physically reachable suffix. An address skipped before those digits arrive cannot be treated as a freely correctable terminal label.
