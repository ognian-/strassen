# Campaign LIV · Which clock rows must be named?

[Moving tie](campaign52_boundaries.md#a-supremum-cut-off-by-a-moving-tie) · [Single coefficient control](campaign53_boundaries.md#a-common-perturbation-through-all-9088-height-intervals) · [Signed envelopes](../artifacts/campaign54/independent.json) · [Small caps](../artifacts/campaign54/clocklow.json) · [All pairs](../artifacts/campaign54/clockcaps.json) · [Information](../artifacts/campaign54/clockflags.json) · [First split](../artifacts/campaign54/clockprivate.json)

**One bit becomes valuable precisely at denominator cap 473,859.** Ask whether row 12 can drift. That bit gives the same worst-case radius as learning both names and both errors. At caps 532,468 and 532,469 the old best fractions differ. Both now require the same purchase if made before any information. The price of silence is about $2.73972\,10^{-12}$ in radius at either cap.

## Error and information model

Use the [134 jobs in file order](fiftyone/clocks.py). Row $i$ has signed value
\[
 A_i(h)=x_i+h\bigl(y_i+q z_i(1+\delta_i)\bigr),\qquad B_i(h)=x_i+h y_i .
\]
Each index starts at zero. Write $M,F$ for the largest and fifth largest absolute values with multiplicity. Require $F(A)/M(A)<F(B)/M(B)$ on every job and every $0<h<r$. Buy a single rational $q\in[0,1]$ in lowest terms with denominator at most $N$. The score is the largest guaranteed $r$.

For the main experiment any **two** row positions can drift independently, $|\delta_i|\le\epsilon=10^{-11}$. The pair, chosen from 231 possibilities, is shared across jobs. A row multiplier is common across jobs unless stated otherwise. The adversary can spend less. A disclosure can precede the purchase. All guarantees below compare the same worst-case task, including when both names and exact changes are public.

Two additional experiments separate different meanings of splitting the nine jobs. We permit job-specific calibration at the same small scale. We also increase the common error box on the two positions that actually differ across jobs. The latter resolves a first split in the full height test.

## The two adverse events

| Uncertainty before the purchase | Limiting slope | Supremal radius for real slopes |
|---|---:|---:|
| None | .482426206984112046 | .039041758236080781 |
| Row 8 alone | .482426206972751892 | .039041758226476269 |
| Any two indices | .482426206948083528 | .039041758204921404 |
| All 22 indices | .482426206939599580 | .039041758198450498 |

The limiting slope is excluded by strictness. To interpret these bounds write
\[
 h_c=\frac{x_{10}-x_9}{y_9-y_{10}+q(z_9(1+\delta_9)-z_{10}(1+\delta_{10}))}.
\]
In the **early** family $1,3,6,10,42,60,64,68,72$ evaluate
\[
 E=(-A_9)B_9-A_8B_1
\]
at $h_c$. Clearing its positive squared denominator gives a quadratic in $q$. In the **late** family $13,15,18,22,47,76,80,84,88$ use
\[
 W=A_{12}B_9-A_8B_1 .
\]
For fixed errors this is quadratic in $h$, affine in $q$. [Exact coefficients](fiftyfour/_clockopt.py) are reconstructed directly from the jobs. The early event requires $E<0$, and the late event supplies the first failing height for the chosen slope. Denote the latter root by $H(q)$ with the errors indicated by a subscript when needed.

For $E$ the adverse directions are $8-$, $9+$, $10-$. The three partial derivative magnitudes in the indicated order, after normalizing the input by $x_0$, lie in $(5.91,5.93),(12.85,12.86),(4.41,4.43)$. Thus the worst two are **9 and 8** throughout. Use the fundamental theorem of calculus to compare the cost of spending the same drift on a different row. For $W$ the directions are $8-$ and $12-$, with magnitudes in $(12.13,12.15)$ and $(35.38,35.40)$. In both cases the worst corner of a specified pair uses all its active coordinates in these directions. The three common row-8 brackets agree with [LIII](../artifacts/campaign53/perturb.json).

The two-row result uses **different admissible pairs** for the slope restriction and the price. One purchase has to survive both. There is no need to change three rows in a single realization. If names are known, keep only the allowed changes in each expression. There are eleven different projected pairs when intersecting the 231 pairs with $\{8,9,10,12\}$. In particular 153 actual pairs leave this set untouched.

### Certifying every job

The [independent bound](fiftyfour/_drift.py) works even with changes on every row in every job. Put $H_0=.0390417$, $J=.0390419$. To pass $H_0$ strictly, 68 [LI height tests](campaign51_proofs.md) require
\[
 .48242613 < q < .48242625.
\]
At each height grant any signed denominator row its largest allowed value and each signed competitor its smallest. To bound one absolute competitor from below require both signed lower bounds below the reference multiple of the proposed denominator. Count at least 18 successes out of 22. These are affine comparisons in $q$ because $q\ge0$. Take the union over possible denominators before intersecting across heights. The use of closures is safe because strict success at finitely many heights is open.

In the resulting slope slab bound every signed moving line from both sides with the extreme values of $q(1+\delta_i)$. Upper signed lines bound the fifth from above, lower lines bound the top from below. Compare to the actual reference. Sorting signed copies is valid for the original absolute values and coordinate monotonicity justifies the two relaxations. Split at every potentially active crossing and the edges of the exceptional windows. On an interval $[l,r]$ the upper cross difference $a+bh+ch^2$ has endpoint controls and doubled middle control $2a+b(l+r)+2clr$. The [9,850-cell audit](fiftyfour/independent.py) proves strict decrease except for the following windows, allowing equality at zero.

* For the early nine, $.028884\le h\le .028886$. Three signed rows are above both $-A_9,-A_{10}$. Their minimum is the fifth. The cross difference increases on the $-A_{10}$ leg and decreases on the $-A_9$ leg. The maximum is at the moving tie.
* For the late nine, $.0390415\le h\le J$. Four signed rows are above $A_{12}$. Here $W_h>0$ and $W_q<0$.

The moving top is $A_8$ throughout both windows. The reference fifth and top are $B_1,B_9$. The signed ranks and strict derivative tests, including $E_q>0$, use outward rounding over the boxes. The two equations use exactly the same rows within each family. Exact root signs at both extreme error corners confine the early root to the slab above $2402/4979$ and the late root to its stated window. In particular at $2402/4979$ the height exceeds $H_0$ even under all 22 errors. Larger slopes below the early root improve the late guarantee strictly.

## The complete rational frontier

At $N=1$ the guarantee is zero. At $q=0$ strictness is impossible. At $q=1$ already the unperturbed job 40 has a positive first derivative of the cross difference at zero. For $2\le N\le18$ the optimum is $1/2$. For **every** $N\ge19$ buy the strict left Farey neighbor of the adverse early root at order $N$. This includes the case where a critical rational equals an allowed quote. In that case the quote fails.

| First cap | Last cap | Best purchase | Radius at full two-row uncertainty |
|---:|---:|---:|---:|
|2|18|1/2|.032253039201|
|19|20|9/19|.033282010436|
|21|22|10/21|.034766978974|
|23|24|11/23|.036087235769|
|25|26|12/25|.037269055773|
|27|55|13/27|.038333313227|
|56|84|27/56|.038826744214|
|85|198|41/85|.038985950749|
|199|511|96/199|.039030970989|
|512|824|247/512|.039038454385|
|825|1,137|398/825|.039040259870|
|1,138|1,450|549/1,138|.039041072229|
|1,451|3,214|700/1,451|.039041534130|
|3,215|4,978|1,551/3,215|.039041697629|

For each row [the small-cap check](fiftyfour/clocklow.py) computes the first possible failure. The [fixed-slope envelope](fiftyfour/_clocklow.py) allows all 22 changes when bounding from below. It checks endpoints and any interior concave maximum of the cross difference. In job 13 only **two real changes** suffice for the matching upper bound. The selected rows persist over a bracket of length at most $10^{-30}$. At $1/2$ use $10-,8-$ with fifth $-A_{10}$. For the other thirteen use $12-,8-$ with fifth $A_{12}$. All possible earlier envelope crossings have been excluded. To exclude other purchases, apply the favorable necessary height tests up to the lower bracket endpoint, including job 13 there. For each denominator, ceiling the left endpoints of the remaining slope intervals verifies the first possible entry of a competing fraction. This grants competitors the most favorable drift at each height while the displayed purchase faces every drift at once.

For caps from 4,979 on the two roots alone suffice. At order 4,978 the whole necessary slab lies between $1551/3215$ and $851/1764$. Their mediant is $2402/4979$. The [fraction search](fiftyfour/_clockopt.py) certifies $a/b<q_*\le c/d$ by polynomial signs, $bc-ad=1$, and $\max(b,d)\le N<b+d$. All smaller candidates in the slab lose by the strict slope derivative of $W$. Every candidate at or above the root fails the early test. The 4,979 cutoff for this proof replaces the much narrower sufficient slab that LIII entered at 532,469.

## A single membership bit

For a fixed pair the worst signs simultaneously hurt both constraints. Even an observer of the values must handle this corner, so naming the pair attains the full-information minimax price. That conclusion concerns the worst case over pairs and errors. The slope preferred after a favorable realization may differ.

Through $N=4,978$ the favorable exclusion in the preceding proof shows that a single purchase costs no information. For $4,979\le N\le473,858$ the [disclosure audit](fiftyfour/clockflags.py) finds the same left neighbor for every pair. In particular at the final cap the endpoints $222947/462137$ and $5655/11722$ already contain all eleven adverse roots. No earlier order can have inserted a fraction between them.

At 473,859 the mediant enters. Write $q_A$ for the left neighbor under the adverse pair $(8,9)$. The following argument persists at **every** larger cap.

* When 12 is absent, use $q_A$. The worst slope restriction comes from $(8,9)$ and the worst remaining late perturbation from row 8. This attains $H_{8-}(q_A)$, which is an upper bound even for a fully informed controller by considering that pair.
* When 12 is present, $228602/473859$ suffices. It passes the tightest remaining early test, from row 9 alone. Even under the late combination $8-,12-$ it gives more than the **real-slope supremum** under $(8,9)$. The comparison uses disjoint rational intervals.
* Without a bit, $q_A$ is forced as the largest safe choice and $H_{8-,12-}(q_A)<H_{8-}(q_A)$. Asking about 8 leaves $(8,9),(8,12)$ together. Asking about 9 leaves $(8,9),(9,12)$ together, and row 12 hurts the late bound more than row 8. Every other individual question besides 12 also groups $(8,9)$ with $(8,12)$.

This is a [search and retention](campaign54_plan.md) instance with an interval of acceptable actions for each group at a given score. Replace a choice by the largest common feasible quote in its group. The resulting finite menu need only consider the eleven individual best quotes. Greedily stabbing the first ending remaining interval gives both a menu and disjoint intervals certifying its minimum size. The archive verifies the 41 distinct cap ranges through the persistent change.

| Cap | Nominal | Buy before disclosure | Best pre-disclosure radius | With the membership bit |
|---:|---|---|---:|---:|
|532,468|251222/520747|222947/462137|.039041758204316560|.039041758207056283|
|532,469|256877/532469|222947/462137|.039041758204316560|.039041758207056283|

For $N=532469$ the [signed switch ledger](fiftyfour/clockcaps.py) follows **every** error budget from zero to $10^{-11}$. The six successive drops of the best unannounced slope occur at about $.345243,.445342,.550052,.659698,.774638,.895265$ times that budget. The first is absent at $N=532468$. The purchased fractions at these events are the successive strict predecessors, ending at $222947/462137$. The early sign at a fixed quote increases strictly with budget. Each bracket uses opposite signs and the exact neighboring determinant. At equality the former quote already fails, and the late price has a downward jump.

## When do the nine actually split?

With common row calibration, **they do not split at the small error scale**, for any choice of names. The first 20 rows agree exactly within each family, and rows 20 and 21 have five variants apiece. The rank guards above remove both from the two comparisons. If a named row can instead drift by a different amount on each job, the infimum for a split is **zero**. Row 9 shifts the early root strictly and row 12 shifts the late root strictly. Assign the corresponding independent errors in any orders to realize both desired rankings, including partitions into equal groups. The early and late jobs are disjoint. The worst-case guarantee is unchanged because the uniform proofs already bound this stronger adversary and the shared examples still attain the bounds.

### Common changes to the two differing rows

Now let just $\delta_{20},\delta_{21}$ vary independently in $[-s,s]$ with $0\le s\le.26325$. The first departure from the nominal optimal radius occurs at a strictly positive threshold. For $N\ge4979$ take $q$ to be the **nominal** strict left neighbor, and let $H=H_{\varnothing}(q)$. For real slopes use the left limit at the nominal early root. Write the following expression using unperturbed quantities of job $i$.
\[
 P_i(q,h)=\frac{A_8 B_1/B_9-A_{20}}{qh(-z_{20})}.
\]
It is the budget needed for $\delta_{20}=-s$ to put the positive reading at the comparison threshold.

* Up to and including $s=P_{18}(q,H)$ the original radius is exact. At the endpoint row 20 in jobs **18 and 22** just ties. Increasing $s$ further makes only those two jobs bind first. The new guaranteed height is the solution of $P_{18}(q,h)=s$. The selected nominal slope remains optimal on this whole experiment.
* Within the early nine, jobs **6 and 10** would lose their own guarantee to height $H$ first at $P_6(q,H)$, also at the late end. By then the full problem is already limited by 18 and 22. The distinction between testing a group at the old price and repricing the full task matters.

| Nominal quote | First late-group loss threshold | First early-group loss threshold at the old height | Full radius at .26325 |
|---|---:|---:|---:|
|2402/4979|.25985051860101|.26319119441182|.03891071104259|
|251222/520747|.25985025575573|.26319093039838|.03891071379938|
|256877/532469|.25985025569987|.26319093034227|.03891071379997|
|Real left limit|.25985025550722|.26319093014875|.03891071380199|

The [large-box proof](fiftyfour/clockprivate.py) repeats the height envelope with these errors on the last two positions, yielding 9,824 intervals. The only possible failures remain in the early tie window and the enlarged last window $[.03889,J]$ in the two families. In the first window [corner comparisons](fiftyfour/_private.py) keep the same tie. In the last window the common top four stay ahead of the other rows. The fifth is $A_{12}$ except that in 6, 10, 18 and 22 it can be $\max(A_{12},A_{20})$ with the changed row. The negative copy remains lower. The threshold $P_6$ exceeds $P_{18}$ throughout the purchased range. Both increase in slope and decrease in height. At $.03889$ even $P_{18}$ exceeds .26325 for the smallest purchased slope.

For global optimality allow the nominal case among the errors. The necessary tests for exceeding $.03889$ now confine the slope to $(.482226,.48242625)$. At and above the nominal early root the original obstruction still applies. At smaller slopes than the proposed purchase, use the proposed height in the enlarged last window. Both the unmodified late comparison and the adverse private comparison worsen strictly as slope decreases. The [wider derivative and order bounds](../artifacts/campaign54/clockprivate.json) cover even the part outside the first slab. This proves exclusion while permitting the loss of height below $H_0$.

### A new name at the tie need not change its value

At the original early tie $h_c$ there are three higher positions and two tied ones. Along the positive drift of row 20 in jobs 6 and 10 the first extra position enters at
\[
 s=\frac{-A_9-|A_{20}|}{q h_c |z_{20}|}\simeq .49087257
\]
in the real left limit. One more position above the pair leaves the fifth magnitude unchanged. The earliest change of the numerical ratio **at this tie** comes when the new row passes the top,
\[
 s=\frac{A_8-|A_{20}|}{q h_c |z_{20}|}\simeq2.16076602.
\]
At equality the ratio still agrees. Row 21 needs more than four units to reach even the fifth in this family. The archive checks both thresholds against all nine jobs. These are pointwise rank and value tests with common multipliers continuing beyond the earlier error box. The global optimality calculation stops at .26325.
