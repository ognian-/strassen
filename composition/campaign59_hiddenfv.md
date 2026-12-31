# Five warnings and a bounded common message

[Physical histories](campaign59_calendar.md) · [The five classes](campaign59_alarms.md) · [Reduction with six](campaign59_sixalarms.md) · [Prediction](fiftynine/hiddenfv.md) · [Arithmetic](fiftynine/hiddenfv.py) · [Certificates](../artifacts/campaign59/hiddenfv.json) · [Checks](../test_composition59_hiddenfv.py)

**A constant number of common bits suffices with five local warning values, on the whole informed rate region.** The same bound on bits works for all block lengths and all feasible rates. Five is minimal even with sublinear common advice. With five, zero common bits fail at the early-base-two corner. The [six-way question without any common message](campaign59_sixalarms.md) remains open.

The message need only identify a cell in a fixed finite partition of the two missing empirical frequencies. Its sender sees all losses before the first move. The first operator already sees every warning. The second operator sees the losses. The decisions may depend on the requested rates. A common message of bounded length affects none of the exponential rates. The proof does not provide a small numerical bound on its length or sharp finite-block overhead.

## Which law has to be anticipated?

Use the physical end-3 experiment, with the [forwarding rule on all 31 losses](campaign59_calendar.md#physical-order-first). Keep just the warning classes
\[
                        ab,\qquad c,\qquad de,\qquad fv,\qquad u .
\]
Use lower-case letters for probabilities and write $b$ for the mass of letter b, $d$ for the **total** of d and e, $m=f+v$. The visible law is $P=(a+b,c,d,m,u)$. The hidden coordinates are $A=(a,v)$. Give the two members of de equal masses for planning and expand to both actual terminal children. Their hidden split never needs to be communicated.

Let $E,L$ be the allowed information in bits per board at swaps two and five respectively. The first swap can use just 4 and 11. We will give a neighbourhood of each feasible tuple $(P,A,E,L)$ where for each **visible** $(P,E,L)$ one first channel works throughout the hidden part of the neighbourhood. Take $E,L$ in a compact box by clipping redundant budgets at three bits. A first channel here specifies masses $C=(p,q,x)$, sending $p$ of c and $q$ of de to 4, and $x$ of u to 11. Send all ab to 4 and all fv to 11. All choices of masses lie between zero and the respective class totals.

The remaining minimization is exactly the [two information formulas](campaign59_sixalarms.md#a-smaller-test-for-the-remaining-six-warning-case). Write $h$ for binary entropy multiplied by total mass and $H$ for entropy, both in bits. With $z=c-p+d-q+m$, put
\[
\begin{aligned}
 I_0&=h(1-z-x,z+x)-h(p,c-p)-h(q,d-q)-h(x,u-x),\\
 I_2&=I_0+h(a,q)+h(z-y,x+y)-h(y,v-y),\\
 I_3&=H(a,b,c,d,m,u)+d+h(v,m-v)-h(x,y).
\end{aligned}
\]
The decision $0\le y\le v$ sends $y$ of v to W after disclosure. Among the two parents starting in 4, a requires X and the $q$ group requires Y. Every flexible position on that side can use the marginal ratio $a:q$, giving cost $h(a,q)$. This minimizes the second information because simply conditioning on the inflexible positions already gives this lower bound. On the other side the only joint leaf is W. These formulas apply equally to the five-way first channel since the remaining split between a and b is known by the second date. For fixed source law, the minimum second information at a prescribed first channel under the terminal budget is convex in the first channel. Indeed mutual information is convex in the full channel by the log-sum inequality. Mixing two channels preserves all these linear eligibility conditions, and reoptimizing the flexible positions can only help.

## The corners where one constraint alone is tight

For each source law there exists a channel satisfying both bounds from the [informed construction](campaign59_calendar.md#all-exponential-rates). Its mixtures are eligible here for that law. If both inequalities can be strict, retain the conditional probabilities in a neighbourhood. This also handles zero source masses by assigning some eligible probabilities to unused letters. Otherwise separate the convex upper image of the two informations from the open lower rectangle at the budgets. Some weight $0\le\theta\le1$ supports equality for the minimum of $(1-\theta)I_2+\theta I_3$.

* At zero, $E=1$ since X and Z alone suffice. We must have $c=0$, since splitting a positive c equally would reduce that information to at most $1-c$. The X,Z solution takes ab to X, de and fv to Z, u to X and c to either. It works throughout a neighbourhood because the terminal entropy allowing both d and e is then close to at most $\log_2 7$. Every feasible budget near this corner has $L>\log_2 7$ by the strict corner exclusion.
* At one, $L=\log_2 7$. Put all u and v on W. The other six letters have distinct leaves. Equality requires the merged seven-letter law to be uniform. Use the fixed [merged construction](campaign59_calendar.md#the-first-excess-in-exponential-scale) with X,Y,Z proportions $2:1:3$ conditioned on eligibility on the six ordinary letters. This respects the warning classes. Its second information there is $\log_2(2.41319\ldots)$, strictly less than the allowed $\log_2(2.4506)$ or more. The terminal cost is always at most $\log_2 7$, so the construction works in a neighbourhood.

Neighbourhoods here and below are relative to the feasible budgets and probability simplex.

## Where an interior constraint is tight

Let $w=1-\theta$. For a positive interior slope, the weighted cost of the trial channel is at most $\log_2 B(\theta)$ on **every** law. Thus equality requires $wE+\theta L=\log_2 B(\theta)$ and equality in the trial channel bound.

The two [excluded corners](../artifacts/campaign59/support.json) confine such a slope to $[3/5,9/10]$.

* On the low side, the dual at $22/35$ gives a strict inequality over the budget pair $(1,\log_2 7.4969)$. Interpolating with the bound $E\ge1$ forces the strict inequality at each positive smaller slope. Up to $39/64$ that pair already bounds $\log_2 B$ from above by the [earlier interpolation](../artifacts/campaign59/alarms.json).
* On the high side, the dual at $109/125$ and $L\ge\log_2 7$ give strict inequality over $(\log_2 2.4506,\log_2 7)$ for each larger slope below one. The [new interpolation](../artifacts/campaign59/hiddenfv.json) verifies the upper comparison from $9/10$ to one by the same rational allocation and integer-power method.

Use $k,r,t,G$ from the rate calculation. Throughout the retained interval $t=2^{-1/w}$ and $0<r<1$. The trial output must equal its prescribed distribution. Indeed the relative entropy bound there drops the divergence of the marginal parents and $\theta$ times the average divergence of the conditional children. Both must vanish. All eight letters have a positive private output in the displayed allocation, including u on X and v on Z. Thus this condition fixes the full source law. It is the normalized vector of eight dual weights from the rate proof, as is also seen by multiplying that allocation by the weights. In particular
\[
 b=f,\qquad v=u=1/(2B),\qquad p=c/2,\qquad
 q=a(2^\theta-1)/2,\qquad x=y=v(1-r),\qquad z=1/2.
\]
The displayed $q$ is a mass. It follows by multiplying the two d,e weights by $(1-k)/(2-k)$. The value of $z$ follows by substitution or by the Z parent mass plus $y$.

On this law every channel attaining both budgets has this same first allocation. The [posterior equality test](campaign59_alarms.md#why-fewer-cannot-suffice) applies throughout the interval. Each ordinary parent must use its whole positive posterior, the W parent must split evenly, and the masses of a, f, b successively fix the X, Z and Y parent weights. W gets the remainder. Thus equality in the four-parent model determines the whole channel, hence $C$. Both rate bounds are tight.

## The local calculation

Near this point hold the first allocation fixed. The terminal constraint $I_3=L$ solves uniquely for $y$ near $x$ because $(I_3)_y=-1$ there. It gives the smallest feasible $y$. Also $w(I_2)_y=\theta$ by the interior optimum of the weighted sum, so this $y$ minimizes $I_2$ under the terminal budget in a neighbourhood. In fact $I_2$ is convex in $y$. Denote the resulting second information by $J(C,A)$ with $P,L$ held fixed.

For changes in $(a,v)$ preserving $P$, the gradient of $y$ at the reference point is
\[
      (\alpha,\beta)=(\log_2(b/a),\log_2(f/v)).
\]
To take two derivatives of $J$, differentiate the weighted expression with $I_3=L$. The term containing the second derivative of $y$ vanishes because the weighted derivative in $y$ is zero. In increments $(da,dv)$ put $dy=\alpha\,da+\beta\,dv$. Then
\[
\begin{aligned}
 w\ln(2)\,d^2J={}&
 \left[-\frac{wq}{a(a+q)}-\theta(1/a+1/b)\right] da^2
 +(-1/v-\theta/f)dv^2\\
 &+\left(\frac1{2x}-\frac w{z-x}\right)dy^2
 +\frac w{vr}(dv-dy)^2 .
\end{aligned}
\]
Keeping the last square intact avoids subtracting two large nearly equal terms at the high slopes. The [outward interval checks](fiftynine/hiddenfv.py) enclose both diagonal entries below $-6$ and the determinant above 50 over the whole retained interval. In particular the predicted local failure near the terminal corner did not occur on the relevant slopes. By continuity $J$ is strictly concave in the two hidden frequencies on a sufficiently small product of closed boxes around the reference data. In the first allocation it is convex by the mixing argument above. Choose the boxes inside the strict feasibility bounds on $p,q,x,y$ and their complementary masses.

## A single first channel before the split

Shrink the boxes in the source and budget variables, keeping a fixed closed convex box around the reference first channel. For every nearby law and feasible budget, some eligible channel with $C$ in that box satisfies both bounds. Otherwise take a sequence converging to the reference, choosing informed channels from the rate construction. A converging subsequence gives a feasible limit by continuity. The unique first allocation at the limit is interior to the box, a contradiction. This argument allows the informed channel to vary arbitrarily with both hidden frequencies.

Now fix just $P,E,L$. Each hidden pair $A$ in the small box has a choice of $C$ with $J(C,A)\le E$. In fact one $C$ works for **every** $A$ there. For any finite list $A_1,\ldots,A_k$ the upper image of the vectors $(J(C,A_i))_i$ is convex and closed by convexity, continuity and compactness. If it misses $(E,\ldots,E)$, strict separation gives nonnegative weights $\rho_i$ summing to one with
\[
             \min_C\sum_i \rho_i J(C,A_i)>E .
\]
But concavity bounds each sum above by $J(C,\sum_i\rho_i A_i)$, and the averaged hidden pair was included in the box. This contradicts its own feasible channel. Compactness of the first box then gives the simultaneous claim for all hidden pairs by finite intersection. A test at each hidden law alone would have skipped this step.

## A finite message, independent of the number of boards

The relative open interiors of the working neighbourhoods just constructed cover the compact set of feasible source and budget tuples. Take a positive Lebesgue number for this cover. Partition the two hidden frequencies $(a,v)$ into a fixed rectangular grid of smaller diameter. Given the public budgets, the visible empirical law and its grid message, the **entire** set of remaining possibilities fits in a single working neighbourhood. Select the same first allocation there for all of them. A deterministic table can settle ties in this choice. The geometric argument proves existence of a single finite grid, even when the requested rate point varies.

Use the [conditional covering construction](campaign59_alarms.md#why-these-five-suffice-if-the-counts-arrive) on warning types with this extra finite index. Round the first allocation within c, de, u before any further disclosure. The two hidden splits have deterministic sides, so their counts with the chosen first word are fixed once the splits become known. Treat d,e jointly until the last expansion. After disclosure round each remaining allocation inside the already rounded cells. All errors are bounded in counts, uniformly over the finite alphabets, with entropy losses $O(\log n/n)$. Taking the union over the polynomially many types and the fixed grid does not change the limiting rates. Every parent and terminal child has its actual legal movement on every board.

This argument transfers a distinction from the [directory question](campaign59_clock.md). One shared finite index can replace a growing precision budget if the second operator can still repair the whole uncertainty cell. On the [measurement problem](campaign59_shortbands.md), the corresponding test is to withhold the gain until after acquiring a common pair of bands. An independently varying gain can destroy the common inverse. Here the same obstacle appears when the first two actions cannot supply the compensating child. That is why the Hessian is taken **after** solving the terminal obligation, with actual legal choices of $y$.
