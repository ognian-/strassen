# Campaign LVI · Enlarging the second clock error can remove the third message

[Old interval](campaign55_clockwall.md) · [Prediction](fiftysix/decision_protocol.md) · [Certificate](fiftysix/twoscales.py) · [Prices and every silent interval](../artifacts/campaign56/twoscales.json) · [Tests](../test_composition56_twoscales.py)

The [forecast](fiftysix/decision_protocol.md) of four messages fails throughout two independent calibration ranges. The sharp answer can repeatedly fall to one. **At caps 532,468 and 532,469 the last three-message interval ends at $2.0922206406759\ldots$ times the original error** when row 8 is enlarged. Enlarging 12 instead preserves the three-message price even across a change in which late job reading matters.

Use the [original experiment](campaign54_clocks.md) on 134 jobs with readings $B_i=x_i+h y_i$ and $A_i=B_i+qh z_i(1+\delta_i)$. A reduced rational $q\in[0,1]$ of denominator at most $N$ must strictly lower the fifth-to-first magnitude ratio for every positive height below the promised radius. Any of the 231 unordered pairs may be named. Only those two positions can move. Each can vary independently through its symmetric relative error interval. Keep $\epsilon=10^{-11}$, set 20 to $0.264$ when named, and enlarge one further position when named.

| Enlarged position | Proved range | $N=473859$ | $N=532468,532469$ |
|---|---|---|---|
| 8 | $2\epsilon$ through $5000\epsilon$ | 2 except 322 silent intervals | 3 up to the strict switch, then 2 except 237 silent intervals per cap |
| 12 | $2\epsilon$ through .003 | 2 throughout | 3 throughout |

Silent means one common purchase attains even the full-information guarantee. The result also applies if the two signs must agree with the adverse corner specified below. The earlier uniform small independent and common controls are retained via the identical strict neighbor rule. No extrapolation is made after the purchased slopes or promised heights leave the certified interval. In particular these ranges include a transition of the controlling fifth observation, thousands of changes of the optimal quote, and errors on row 12 up to three hundred million times its original size.

## Three explicit candidate purchases

Write $a,b$ for the current error allowances at 8,12, respectively, whether or not they are named. For $(\alpha,\beta,\gamma)$ at 8,9,10 use adverse errors $(-\alpha,\beta,-\gamma)$. In job 1 write
\[
 h_c=\frac{x_{10}-x_9}{y_9-y_{10}+q(z_9(1+\beta)-z_{10}(1-\gamma))}.
\]
As in [LIV](campaign54_clocks.md#the-two-adverse-events), require $(-A_9)B_9-A_8 B_1<0$ at $h_c$. Let $Q(\alpha,\beta,\gamma)$ be the largest allowed rational strictly below the resulting early root. Use
\[
 x=Q(a,\epsilon,0),\qquad y=Q(0,\epsilon,0),\qquad z=Q(a,0,0).
\]
In job 18 let $W_\alpha(q)$ be the earlier of the roots of $A_iB_9-A_8 B_1=0$ for $i=12,20$ using errors $-b,-.264$ respectively and $-\alpha$ at 8. This notation takes a minimum of two separate restrictions. No three simultaneous errors are needed.

* With neither 12 nor 20 named, use $x$. Even the late restriction on 12 with zero error remains slack. Pair 8,9 forces $x$ or less.
* With 12 or 20 and without 8, use $y$. The worse of pairs 9,12 and 9,20 forces $y$ or less with height at most $W_0(y)$.
* For 8,12 and 8,20 use $z$. The worse pair forces $z$ or less with height at most $W_a(z)$.

Indeed $x\le y,z$. The comparison with a possible 10 uses the early order at the original small errors and monotonic worsening in $\alpha$. Every early pair passes its assigned purchase, since neither 12 nor 20 affects that test. All late quantities increase strictly with the purchase. Moreover $W_a(q)<W_0(q)$. The blind radius is $W_a(x)$, and the full radius is $\min(W_0(y),W_a(z))$. The late root with $i=20$ alone keeps these promises below .03895. The extremal signs are consistent for each named pair. Revealing their exact values gives the same worst guarantee.

## Exact signal count

When 8 moves and $b=\epsilon$, 20 controls. At $a=2\epsilon$ the three early purchases are

| $N$ | $x$ | $y$ | $z$ |
|---|---|---|---|
| 473859 | $205982/426971$ | $228602/473859$ | $228602/473859$ |
| 532468,532469 | $205982/426971$ | $234257/485581$ | $239912/497303$ |

The full winner is $W_a(z)$, since it is lower at the starting price and only decreases. At either higher cap the initial $z$ falls directly to $y$ when the early equation hits equality there. Solving this linear equation in $a$ gives the switch in the headline. Throughout the preceding interval $W_0(x)<W_a(z)$. This is checked even with starting $x$ and the ending error on that same $z$. Thus pair 8,9 needs at most $x$, pair 9,20 needs strictly above $x$ through $y$, and pair 8,20 needs strictly above $y$. No two quotes, however assigned, can serve the three. Once $z\le y$, $z$ serves both late groups. Silence is optimal exactly for $x=z$.

For a rational $u$ let $T_\beta(u)$ solve the early equality for $\alpha$ with $\gamma=0$. If $u^+$ is its next allowed rational, the coincidence interval for $u$ is exactly
\[
 [T_0(u^+),T_\epsilon(u))\ \cap\ [2\epsilon,5000\epsilon].
\]
The right end is excluded by strictness before clipping to the experimental range. Enumerate the descending neighbors from the initial $z$. For $u=m/n$ the predecessor $r/s$ has $ms-nr=1$ and the largest $s\le N$ in that residue class. The next mediant exceeds the cap. This tests 3,893 and 4,907 plateaux respectively. The [archive](../artifacts/campaign56/twoscales.json) gives every nonempty coincidence interval with its exact quote. Endpoint brackets and promised heights are outward rounded in units $10^{-24}$.

When 12 moves, $x=222947/462137$ at all caps, $y$ is unchanged, and the three values of $z$ in cap order are $228602/473859$, $251222/520747$, $256877/532469$. At the first cap $z=y>x$ so two signals are exact. At the higher caps $W_a(z)>W_0(y)>W_0(x)$ throughout. To certify the strict comparison even across changes of the active reading, solve each late equality at fixed height for the permitted error in that reading. Subtract the two error budgets and multiply by $h B_9$. The three quadratic Bernstein controls are positive for both readings. Thus 8,9 needs at most $x$, the binding pair on $y$ needs exactly $y$, and at least one pair on $z$ needs above $y$. The change from 20 to 12 in the blind guarantee occurs at $b=0.00058560866415694148\ldots$. The new limiting job on a pair with 12 can be 13 or 18. The switch is found by taking the height controlled by 20 and solving the equality on 12 there. The archive gives the switches on each of $x,y,z$.

## Why these are legal strict quotes and global upper bounds

The [verifier](fiftysix/twoscales.py) expands the [LV signed envelopes](campaign55_clockwall.md#certification-and-global-exclusion) on the entire purchased slab $L=.48242613$ through $R=.48242625$. For each of 134 jobs, allow **every** row its error independently at the largest experimental values, even both enlarged rows together. Keep the two signs of every magnitude. Compare the upper fifth to the lower first against the reference by quadratic controls on the intervals between line crossings. Only 54 cells require refinement. Eighteen are in the early tie window $.028884$ through $.028886$ and 36 in the late window $H=.0381$ through $.03895$. The adverse endpoints in each named pair use the allowances of that pair only.

In the early cells the original ratio is $B_1/B_9$ and the new maximum $A_8$. The fifth is the smaller of $-A_9,-A_{10}$. Order checks at interval corners suffice by multiaffinity. The crossed products for 10 and 9 are increasing and decreasing in height respectively, by testing their linear derivatives at the corners. The largest of the smaller products is at the tie. Clearing the positive squared denominator at the tie gives a quadratic strictly increasing through zero on $[L,R]$. The checks on all endpoint allowances extend to the box since 8 enters linearly and each of 9 and 10 only has the two specified choices. All nine early jobs have the same relevant rows.

In the late cells $B_1/B_9$ is unchanged as a reference and $A_8$ stays largest. Three other entries exceed both candidate readings. Every other possible fifth is strictly safe on $[L,R]$ by signed quadratic comparisons. With the named adverse changes on 12 or 20 the relevant products increase with height and decrease with slope even on $[.481,R]$. Rows before 20 agree within each of the two job families. Job 6 or 18 dominates the corresponding row-20 comparisons. Comparing the permitted budgets between these two jobs after clearing $h B_9^{(6)}B_9^{(18)}$ uses four cubic Bernstein controls in height at parameter endpoints. Job 18 gives the smaller budget for each reading. All promised radii exceed $H$. At both error extremes we also take the actual 22 perturbed readings at the two enclosing heights of the predicted failure. The ordered fifth is exactly the predicted far-side reading, and the strict ratio inequality changes truth.

To improve a promise one must pass the unperturbed [LV necessary tests](fiftyfive/_driftwall.py) through $H$, forcing $.481<q<R$. On the upper side any larger quote than the relevant strict neighbor fails the early comparison. On the lower side the late ratio at the limiting height cannot improve as $q$ decreases. The tested order conditions for the maximum and the three leading competitors hold down to .481, so this is a failure of the physical fifth. The next open case is a large displacement of row 8 that forces the early purchase past $L$, or a displacement of 12 forcing a new late interval below $H$. The present three-class argument would fail if another early tie supplied a genuinely fourth purchase restriction.
