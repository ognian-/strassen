# Campaign LV · The global clock stops before the old rank change

[Original 134 jobs and nominal optima](campaign54_clocks.md) · [Prediction](fiftyfive/disclosure_protocol.md) · [Height proof](fiftyfive/_driftwall.py) · [Message prices](fiftyfive/clockwall.py) · [Brackets](../artifacts/campaign55/clockwall.json) · [Literal checks](../test_composition55_clockwall.py)

**The guarantee is already zero at drift $0.2920041341\ldots$.** The anticipated early rank change at about $0.49087$ is real at its specified tie, but another family has already ended the global problem. With an unknown pair of rows and one enlarged calibration range, the one-bit advice goes through an interval where **no binary question suffices**. Three symbols are necessary and sufficient on both sides of the old denominator switch.

## Common changes on the two nonidentical positions

Use the identical clock task and indexing as [LIV](campaign54_clocks.md#error-and-information-model). For job rows $x_i,y_i,z_i$ write
$$
 B_i=x_i+h y_i,\qquad A_i=B_i+qh z_i(1+\delta_i).
$$
A single reduced rational $q\in[0,1]$ of denominator at most $N$ must strictly lower the fifth to first ratio of magnitudes at every job for every height $0<h<r$. First let positions 20 and 21 move independently through $[-s,s]$, with each multiplier shared across all jobs. The following applies to every $N\ge4979$ and **every $s\ge0$**.

Continue to buy the nominal strict left neighbor $q$ of the early tie root. It always attains the optimum, possibly with other purchases. The original radius $H_0(q)$ is the late root from [the nine jobs](campaign54_clocks.md#the-two-adverse-events). Keep the budget functions
$$
 P_j(q,h)=\frac{A_8 B_1/B_9-A_{20}}{-qh z_{20}}
 \quad(j=6,18),\qquad
 S(h)=1-\frac{z_9 B_{20}}{z_{20} B_9}\quad(j=58).
$$
Evaluate $P_j$ at zero private drift. First retain $H_0$ up to $s=P_{18}(q,H_0)$. Next use $P_{18}(q,h)=s$ until the unique meeting of $P_{18}(q,h)$ with $S(h)$. Thereafter use $S(h)=s$ until $S(0)$ and give radius zero for larger budgets. All adjacent formulas agree at the ends. In particular **the last positive branch is independent of every denominator cap in this range.**

| Cap | Nominal quote | First drop | Second switch | Height at second switch |
| ---: | --- | ---: | ---: | ---: |
| 4,979 | 2402/4979 | .25985051860101 | .27652408132730 | .03840698773129 |
| 473,859 | 228602/473859 | .25985025600681 | .27652408030812 | .03840699043740 |
| 532,468 | 251222/520747 | .25985025575573 | .27652408030714 | .03840699043999 |
| 532,469 | 256877/532469 | .25985025569987 | .27652408030692 | .03840699044056 |

The late change first binds on jobs 18 and 22, with 6 and 10 strictly behind. The next eight jobs are **58, 62, 74, 78, 90, 93, 102, 105**. Their rows 9 and 20 coincide literally across jobs. At $s=.277,.28,.29$ the exact rational heights from $S$ are approximately .03714606425748, .02932100772592, .00468611642132.

### Where every quote fails

On these eight jobs $B_9$ and $B_{20}$ are negative and supply the first and fifth magnitudes. For any positive slope $q$ take $\delta_{20}=-s$. At $s\le.293$ the negative copy of row 9 is still top and three other readings 1,10,12 exceed the magnitude of 20. The fifth is at least $-A_{20}$. The comparison
$$
 A_{20} B_9-A_9 B_{20}\ge0
$$
reduces exactly to $s\ge S(h)$ after cancelling $qh>0$. This cancellation is the reason a new quote cannot repair the violation. The function decreases strictly with derivative between $-1$ and zero. At $S(0)$ every sufficiently small positive height fails. Larger budgets include that same drift, and slope zero never meets strictness. This proves zero guarantee through and beyond the first extra position at the [old early tie](campaign54_clocks.md#a-new-name-at-the-tie-need-not-change-its-value).

## A second experiment with row names

Choose any two positions out of 22 as in LIV. All named positions have calibration radius $\epsilon=10^{-11}$ **except** 20, whose radius when named is now $s$. This is a different error set from always allowing positions 20 and 21. Ask how many messages about the pair are required before buying a quote, to attain the same guaranteed score as knowing the pair. All row changes remain independent and may be common across jobs.

For any named pair $G$ keep the old adverse early root for its members of $\{8,9,10\}$ and the old late root $H_G(q)$ for members of $\{8,12\}$. Without 20 that suffices. With 20 also impose $P_{18}$ evaluated with $\delta_8=-\epsilon$ if 8 is present, and
$$
 S_G(h)=1-\frac{(1+\epsilon[9\in G])z_9B_{20}}{z_{20} B_9}.
$$
Use the same clipped inverse rule. In a class of pairs choose the smallest of their best early quotes. Evaluate the worst score among them at that quote. The proof below also justifies this strategy when the quote-independent obstruction already binds. Taking each pair's endpoint errors suffices, even if the adversary may use different changes in different jobs. The **same** adverse signs realize the three bounds for a fixed pair, so revealing the errors as well as names would not improve the worst guarantee.

At the old small scale the first cap needing a bit is still 473,859 by the [complete earlier census](campaign54_clocks.md). At this cap and $s=.264$ ask about **20**. Row 12 no longer suffices. Below this cap at 473,858 silence still suffices in the tests. At caps 532,468 and 532,469 the answers are sharper.

### Entire advice interval at both neighboring caps

Let $x=222947/462137$, $y=234257/485581$, $z=239912/497303$. Write $P(u,e)$ for $P_{18}$ at slope $u$ with $\delta_8=-e\epsilon$. On $.0381\le h\le .0390419$ the five functions in the table are in strictly increasing order. Index them from 1. Put $B=H_{\{8,9\}}(x)=.03904175820705628\ldots$. Let $l_i=P_i(B)$ and $r_i$ be the budget at the intersection of $P_i$ with $S_{\{9,20\}}$.

| $i$ | Budget function | $l_i$ | $r_i$ |
| ---: | --- | ---: | ---: |
| 1 | $P(x,1)$ | .259850256088808 | .276524080301238 |
| 2 | $P(x,0)$ | .259850256101840 | .276524080301051 |
| 3 | $P(y,1)$ | .259850256126558 | .276524080300702 |
| 4 | $P(y,0)$ | .259850256139590 | .276524080300515 |
| 5 | $P(z,1)$ | .259850256144098 | .276524080300453 |

* The number of messages is **three on $(l_3,r_3)$**, one on $[r_1,\infty)$ and two everywhere else.
* Row 12 membership suffices exactly outside $(l_1,r_1)$. Thus there are also intervals when two symbols suffice but this particular question fails.

For the proof, pair 8,9 forces $x$ as the largest common early quote. Pair 9,20 has maximum $y$. Pair 8,20 admits at least $z$. Every pair with 12 or 20 admits at least $y$. The old late bound with both 8 and 12 at $y$ exceeds $B$ and at $x$ is strictly less than $B$. The full-information guarantee is therefore the least of $B$, the height bound from $P_4$, and that from $S_{\{9,20\}}$. Assign $x$ to pairs with neither 12 nor 20, $y$ to all other pairs except 8,20 and $z$ to that last pair. These quotes attain all three bounds, since $P_5>P_4$.

Outside $(l_3,r_3)$ one may replace $z$ by $y$. Inside, pair 8,20 needs strictly more than $y$, pair 9,20 cannot exceed $y$ and needs strictly more than $x$ by $P_2<P_3$, and pair 8,9 cannot exceed $x$. These three disjoint requirements prove necessity against any binary question. Asking about 12 puts 8,20 with 8,9, forcing $x$ or less and failing exactly on $(l_1,r_1)$. Silence fails before that interval by the old bound on 8,12. Starting at $r_1$ every pair meets the quote-independent bound at $x$. This argument includes ties at the endpoints. The [archive](../artifacts/campaign55/clockwall.json) keeps enclosing integers at scale $10^{28}$ and also enumerates optimal menus at six budgets on each of five caps.

## Certification and global exclusion

The proof uses the [earlier small-error envelopes](campaign54_clocks.md#certifying-every-job) plus the following expanded checks on all 134 jobs.

1. For the purchased slab $.48242613\le q\le.48242625$, allow all small errors and enlarge both 20 and 21 to .277 through height $.0390419$, then to .293 through $.0372$. At the latter endpoint $S(.0372)<.277$. Form upper signed affine rows for the fifth and lower ones for the top from the extrema of $q(1+\delta_i)$. Partition at all potentially active crossings. The [verifier](fiftyfive/_driftwall.py) checks quadratic endpoint and middle controls on 9,823 and 9,556 height intervals. Possible failures occur only in the two old families and the two groups represented by 40 and 58.
2. On the old early window the two large-error rows stay below both tied magnitudes. Thus the original adverse early restriction is unchanged. For the final window $.0381\le h\le .0390419$ check corners down to $q=.481$. The fixed comparison is $B_1/B_9$ and the new maximum $A_8$. Row 21 and the negative copy of 20 stay below $A_{12}$. The positive copy can enter only in 6,10,18,22, where the three other leaders and 8 exceed it. The comparison at row 20 therefore supplies the $P_j$ test wherever needed. On the purchased slab $P_6>P_{18}$ by direct interval bounds in 32 height strips. Both budget functions increase in slope and have height derivative below $-10$ even over the wider slab. In particular the height equation has a single crossing with $S_G$. The five ordering checks above use positive quadratic controls after multiplying differences by $h B_9$.
3. For the two new families the only extra risk in the signed envelope is the negative copy of 20. The actual row 9 stays top, 21 stays below 20 and the reference keeps the named pair on $0\le q\le1$. All order guards use endpoints of multiaffine comparisons. The competing group 40,45,50,54 has the same formula as $S$ with its own entries. Clearing denominators and checking the three quadratic controls shows even its smallest budget exceeds the largest corresponding $S$ throughout the height window. In these comparisons the old small-error estimate already bounds every previously safe fifth reading. Raising another magnitude can cause a failure only when that reading itself crosses the threshold.
4. To beat a proposed radius above $.0381$ the original necessary tests, with the last height reduced to $.0381$, confine a quote to $(.481,.48242625)$. The upper endpoint and early tie exclude all quotes at or above the adverse early root. This leaves its strict rational neighbor as largest possibility. On the wider slab the late comparison worsens strictly as slope falls, since the late cross difference is affine in slope. The [old slope derivative](campaign54_clocks.md) thus applies down to .481 and the job 18 checks give its four leaders. For the extended late range one only needs the original late comparison near its root. The private $P_{18}$ bound worsens under decreasing slope throughout. When the chosen radius is at most $.0381$, the quote-independent bound already proves exclusion for **every** slope.

The answer about names follows from a joint interval test on legal purchases. In reverse, three disjoint purchase intervals produce the analogue of three [private witnesses](campaign55_twosums.md) without any assumption of independent row payments. Reproduce with `python -B -m composition.campaign55 clockwall` and `python -B -m unittest test_composition55_clockwall`. The large-error formulas start at cap 4,979. The original smaller-cap results are unchanged for the old error set.
