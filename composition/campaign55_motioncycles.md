# Conditional information on complete trails

[Registration](fiftyfive/motion_plan.md) · [LIV forecast](campaign54_motion.md) · [Pair-preserving reversals](campaign54_fileturns.md) · [Panel](fiftyfive/motioncycles.py) · [Evidence](../artifacts/campaign55/motioncycles.json)

**The correction to one forecast cell is exactly linear in the overlap of two sets of path ends.** That fact lets us compute a nonlinear information statistic under the uniform distribution on complete legal histories. Both generating forecasts retain a gain on both original traces. The old within-pair permutation and the new legal trail comparison answer different conditional questions.

## The local law

Keep endpoints and every ordered transition count. Collapse consecutive repeats to one name per visit. Add a sentinel with one edge to the start and one from the end. Temporarily distinguish parallel edges. Every unlabelled trail admits the same number of labellings. Freeze a complete system of successor choices away from one centre $b$ with $d$ visits. Cutting at $b$ leaves $d$ paths from $b$ back to $b$, one through the sentinel. Label a path by its outgoing edge at $b$. Choosing the successor of each incoming path is a permutation of paths. **Exactly the single cycles are legal**, equally likely.

Let $I$ be the set of paths whose incoming edge produces a chosen forecast, $J$ the set starting with a chosen outcome. Write $r=|I|,u=|J|,h=|I\cap J|$. If $K$ counts the links from $I$ into $J$, then for $1\le j\le\min(r,u,d-1)$,
\[
 \mathbb E\binom Kj =
 \frac{\binom rj\binom uj}{\binom{d-1}j}
 \left(1-\frac{jh}{ru}\right).
\]
Choose $j$ tails, $j$ heads and a bijection. A partial cycle of length less than $d$ is forbidden. Inclusion–exclusion over closed cycles reduces the total $\binom rj\binom uj j!$ by precisely $h\binom{r-1}{j-1}\binom{u-1}{j-1}(j-1)!$. Indeed on any specified set of $a$ vertices participating in the selected closed cycles the sign is $(-1)^{\#\text{cycles}}$, equal to $(-1)^a$ times the permutation sign. Its sum vanishes for $a\ge2$. The remaining acyclic partial maps have $(d-1-j)!$ completions by contracting their chains. Divide by $(d-1)!$.

Write $H(N,r,u)$ for the count of marked items in a uniform sample of $u$ from $N$ with $r$ marked. The moments identify the full distribution as
\[
  (1-h/u)H(d-1,r,u)+(h/u)H(d-1,r-1,u).
\]
This denotes mixture. If either set is empty or full the count is constant. The short check enumerates every possible size and overlap through $d=6$, comparing the formula with actual cycles.

## Removing the freeze

Let $m_{ac}$ be run multiplicities including sentinel edges. Delete the sentinel row and column of the outgoing Laplacian and call the result $M$. Its diagonal is visits, off-diagonal entries $-m_{ac}$. Write $A=M^{-1}$ and set missing sentinel entries of $A$ to zero. For $d>1$ a marked turn $a,b,c$ has expected count
\[
 \frac{m_{ab}m_{bc}}{d-1}(1+A_{ba}-A_{bb}-A_{ca}+A_{cb}).
\]
This follows from the [last-exit count](campaign54_fileturns.md#uniform-moments-from-marked-turns) by contracting two distinguished arrows to one. The factorial contributes $1/(d-1)$ and the tree determinant receives the rank-one update $(e_a-e_b)(e_b-e_c)^\top$. For a forecast $q$, sum over incoming $a$ giving $q$ from that move. Use the actual public initial state when $a$ is the sentinel. The result is $\mu=\mathbb E K$. The first moment now gives **$\mathbb E h=ru-(d-1)\mu$**. Substitute this mean overlap into the mixture. Linearity suffices for the distribution of an individual cell, even though several cells need not be independent.

## Restoring repeats and scoring the information

The retained forecast is already determined by a previous pair of unequal names. Thus only contexts $b,b$ contribute. Let $n$ be the number of loops removed at $b$. Every collapsed trail has exactly $\binom{n+d-1}{n}$ expansions here. Put its loops back by a uniform weak composition into $d$ boxes. This is independent of the run trail. A visit with $t>0$ loops contributes $t-1$ observations with outcome $b$ and one with its departure outcome unless that departure is to the sentinel.

Write $f(x)=x\log_2 x$, $f(0)=0$. Empirical saving for this context is $f(N)-\sum f(\text{row})-\sum f(\text{column})+\sum f(\text{cell})$. Evaluate all four expectations before subtracting.

* Among any $v$ given visits the number with a nonempty box has law $H(n+d-1,v,n)$. Its binomial moments follow by first reserving one loop in each specified box. Use this law for each nonloop column, and mix it over $v=K$ for a forecast and nonloop outcome. Total loops minus the number of nonempty boxes gives the repeated outcome column.
* A row of size $r$ visits contributes its sum $T$ of boxes, before the final correction. The number of compositions with $T=t$ and exactly $j$ of its boxes nonempty is $\binom rj C(j,t-j)C(d-r,n-t)$ with $C(v,m)$ the count of weak compositions. Its repeated outcome cell is $t-j$.
* A nonempty terminal box reduces the total from $n$ to $n-1$. Its row is given by the forecast of the sentinel departure, with probabilities $\mu$ from the marked-turn formula. Reserve one terminal loop and sum the corresponding differences $f(T)-f(T+1)$ under compositions of $n-1$.

The calculation retains rational coefficients of each $f(j)$ to the end and records a digest of their canonical common-denominator form. Numerical values are rounded to millionths of a bit only after evaluating the logarithms. We compare exact coefficients against the direct average over every ternary string through length seven, with additional independently generated trail populations in the [tests](../test_composition55_motioncycles.py). Computing the information of an expected table would give a different statistic.

## Both original named sources

The old comparison permutes outcomes independently inside each observed previous-pair group. It fixes observed margins even when a permutation would be illegal. The legal expectation fixes endpoints and all directed pair counts. It lets the forecast margins fluctuate as those constraints permit.

| Split and family | Predictor | Observed bits | Permuted expectation | Legal expectation | Excess over legal | Euler excess | Shuffled excess |
|---|---|---:|---:|---:|---:|---:|---:|
| 2, 10 | Square | 58.69 | 24.76 | 24.38 | 34.31 | −5.85 | −8.52 |
| 3, 10 | Square | 65.52 | 24.96 | 25.45 | 40.07 | −2.91 | 2.94 |
| 2, 11 | Line | 48.61 | 11.49 | 12.08 | 36.53 | 8.03 | 12.36 |
| 3, 11 | Line | 52.79 | 8.53 | 12.29 | 40.50 | −0.45 | 3.08 |

The archive includes the cross-predictors. On family 11 the square also has large excesses, 34.52 and 37.83 bits. Euler and original refer to exactly the same legal distribution. Shuffling changes its conditioning data. Positive controls on these planted histories do not imply a storage gain, a significance test or prediction on unrelated sequences.

## Returning legal exchanges to the signed experiment

At one vertex with two cut paths, joining each back to itself gives two cycles. Unrestricted matching would allow it with probability one half. Already on $(2,3,2)$ this would close the sentinel separately. At three path ends a legal change can instead rotate three links, interchanging two complete adjacent excursions. More generally **with all other pairings fixed**, one path through the sentinel fixes a linear order on the others. Adjacent transpositions of this order connect all permitted histories. One transposition of successor links always splits a cycle. Swapping two excursions changes three successor links together. It preserves endpoints and the full directed pair table.

The first ternary table where the information itself varies occurs at length six. On the square, in one-based name indices, $111121$ and $112111$ have identical directed counts. Three loops at 1 are distributed between two visits. The four possible placements give savings $0,0,0,2$ bits in some order. The mean is $1/2$. On $112111$ the old permutation always yields two. The first distinction is realized by moving the excursion $121$ past repeated unit loops. With signed order coordinates “loops completed” and “excursion completed”, each such adjacent interchange crosses one unit cell. On the actual original split 3 family 10, swapping the excursions cut at positions 132, 134, 135 at name 6 raises square information by two bits with **every directed count unchanged**. Positions start at zero. All source rows retain a comparable witness when one is found.

In reverse replay the ten [physical loan competitions](campaign54_signedorder.md) on words 508, 509, 539 and 565. Project their two named open debts to a mask. The two complete orders trace $0,1,0,2,0$ and $0,2,0,1,0$. They give the same four directed pairs and differ by exactly the legal whole-excursion interchange just described. Replaying the occurrence names, the common prefix and the live terms checks both endpoints on every competition. The three intermediate schedules along the four adjacent swaps all visit mask 3, change the pair table, and hit a mandatory read just after the second instruction. Allowing one immediate payment before the read makes this route feasible. Thus legality for whole excursions does not certify adjacency in the finer physical graph. This also supplies a direct test of the changed guard in the [new signed order calculation](campaign55_loanorder.md).

The one-cell law is exact for additive sums of cell functions. A joint tail probability, dependence between two centres and connectivity when additional temporal cuts are frozen remain separate problems.
