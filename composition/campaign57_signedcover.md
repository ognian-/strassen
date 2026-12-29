# LVII · An exact price for five simultaneous signed lifts

[Question](fiftyseven/aheadreach.md) · [LVI trade](campaign56_ahead.md) · [This campaign's single-pair gain](campaign57_aheadsplit.md)

The [92-letter board](campaign55_turnboard.md) has immediate alphabet base $189/5$. Waiting one centre permits the smaller base
$$
 a_1\le \sqrt{(189/5)^2-1/2000}.
$$
The improvement in the **squared** bound is $105/4$ times the LVI saving. The best common multiplier in the auxiliary lifting problem is exactly **16** with the inherited columns and **4** with all saturated columns. Neither calculation gives an exact value for $a_1$.

## What coverage must support the five observations?

Use indices within the 92 sites. As in LVI take
$$
 A_0=\{5,35\},\quad A_1=\{39\},\quad A_2=\{15,78\},\quad
 A_3=\{37\},\quad A_4=\{70\}.
$$
Each adjacent union is independent. With $\pi(i)=2i+3\bmod 5$ the union $J=\bigcup_i A_i\times A_{\pi(i)}$ therefore gives a legal simultaneous message. Its product weight is 26. Any independent rectangle has at most 25.

Let $M$ have incidence columns of independent weight-five sets. The common multiplier $r$ asks for nonnegative masses $n$ and five signed lifts $b_i$ satisfying
$$
 Mn=K\mathbf1,\qquad Mb_i=k\mathbf1_{A_i},\qquad
 |b_i|\le n,\qquad r=K/k.
$$
Ratios refer to positive $k$. The inequality is componentwise, so a single purchase covers all five signed vectors. The optimum is unchanged whether one allows real weights or scales rational witnesses to integers. Here are the two certificates.

| Available columns | Used | $k$ | $K$ | $r$ | Obstruction | Sum on all sites | Sum on indicated set |
|---|---:|---:|---:|---:|---|---:|---:|
| LVI 77 | 75 | 10 | 160 | 16 | $A_0$ | 2 | 32 |
| All 1,246 | 159 | 20 | 80 | 4 | $A_3$ | 2 | 8 |

For each row the [witness file](fiftyseven/_signedcover.json) gives an integer functional $y$ with $y^tM\ge0$. Every candidate obeys
$$
 K y^t\mathbf1-k y^t\mathbf1_{A_i}=y^tM(n-b_i)\ge0.
$$
The last two columns give the lower bounds, allowing arbitrary signs in $y$. For attainment each record contains a set, its nonnegative mass and its five signed coefficients. The [checker](fiftyseven/signedcover.py) rebuilds the column families, verifies the dual on every available column including all zero-weight extensions and verifies all six integer images. The 77 columns are the original 65 followed by both outputs of the six LVI exchanges.

The first row also has a genuine scale obstruction. Taking the dual weight on $A_1$ forces $5\mid k$ in either family. In the 77-column family each set meets the check `ODD` evenly, whereas $A_1$ and $A_2$ meet it oddly. Thus $10\mid k$, attained in the first row. No such conclusion for the second family follows from this check.

## Converting these equalities into a cheaper code

Set $B=\sum_i b_i b_{\pi(i)}^t$. Entrywise $|B|\le5nn^t$. Choose the least positive integer $R$ with $Rnn^t\ge B$. Then take $R n_s n_t-B_{st}$ copies of each rectangle $(s,t)$ and add $k^2$ copies of $J$. Indeed $MBM^t=k^2\mathbf1_J$, so every word still appears exactly $RK^2$ times. Weighting gives $\sum B_{st}=26k^2/25$ and $\sum n_s=189K/5$. The price per unit of demand is
$$
 (189/5)^2-\frac1{25Rr^2}.
$$

| Available columns | $R$ | Demand | Names | Saving per demand |
|---|---:|---:|---:|---:|
| LVI original construction | 525 | 210,000 | 300,056,396 | $1/52500$ |
| Rebalanced inherited family | 3 | 76,800 | 109,734,908 | $1/19200$ |
| Expanded family | 5 | 32,000 | 45,722,864 | $1/2000$ |

In the last row the column $\{2,37,74\}$ paired with $\{6,17,24,80,83\}$ has mass $12\cdot9$ and a required withdrawal of $540=5\cdot12\cdot9$. Thus the five copies pay a real simultaneous demand for this particular witness. The [archive](../artifacts/campaign57/signedcover.json) records the limiting rectangles. Minimizing $r$ leaves open whether a different choice improves the actual product allocation.

Order the occurrences of each word. With $m$ names needed for the suffix take enough complete tables to cover $m$ occurrences. Choose the occurrence indexed by the suffix name. When the second centre arrives the first two letters and their occurrence number are determined. Recursing on the remaining letters gives a two-step recurrence with the displayed multiplier and a bounded additive term. One final unpaired letter costs 38. This proves the claimed base. The procedure uses counted multiplicities. The expanded witness saves 16 names per complete table and needs fewer copies of each word than either inherited construction.

For provenance, minimizing the total of five separate weighted absolute values first reduced the old factor 525 to 305 with the old coverage. Minimizing the **common** coverage changed the problem. A preliminary linear separation removed unsupported columns, leaving 885 candidates for the search. Independent numerical rounding on the resulting support failed the exact equations. I fixed the tight signs, solved 458 pivots over the rationals, and varied the common denominator for the remaining 99 free coordinates. A first exact solution had an unnecessarily large denominator. A grid of 250,000 reached the target ratio at demand five trillion on 213 columns. Retaining those columns and freeing the tight signs, a further integer feasibility search reached the same ratio with only 159 columns at demand **32,000**, a reduction by 156,250,000. Smaller grids remain open. On the fixed tight-sign pattern the scale-five pilot reported infeasibility and the 10, 20 and 50 trials stopped at the solver time budget. Without fixed signs the scale-five and ten pilots likewise stopped. These solver outcomes give no general scale lower bound. The lower bound tests all 1,246 sets, independently of these exploratory eliminations.

## Returning the late observation to the whole board

[Full replay](fiftyseven/aheadreach.py) · [Counts](../artifacts/campaign57/aheadreach.json) · [Separate checks](../test_composition57_late.py)

Use the original zero-based 625-site chronology. All 609 reachable destinations are present in each position. Start the new name with the ten physical words of $J$. After inserting $(x,y)$ remove the closed neighbourhood of $y$ from every row touching the closed neighbourhood of $x$. Traversing rows and then available columns in increasing order gives an inclusion-maximal name of **714** words, 704 with at least one endpoint outside the original 92 sites. Its mass is still 26. Reversing row order gives 367. Restricting to the original sites gives 12. The checker verifies that every excluded word clashes with a member, and a separate test reconstructs disjointness using the original sets of centres.

Give all other pairs their two ordinary 42-colour labels. Every one of the 1,764 old labels is still in use, so this prescription pays **1,765 on 370,881 words** with the marked extra class. The unconstrained product still costs 1,764. Trying to fit the ten mandatory words inside selected subpalettes with 7, 16 and 36 labels left 31, 32 and 27 conflicting edges in the best exploratory trials. Thus the marked extension is a feasibility result with an open one-name question.

The coincidence of 714 and 704 with the historical path prices has no role in the calculation. The archive independently rebuilds the [increasing path table](campaign56_stepshift.md), including the 28 repairs after dropping ten names. The origin admits 704 such paths and the path decoder attains 704.
