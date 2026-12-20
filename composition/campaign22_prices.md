# Campaign XXII · All 98,305 linear price comparisons occur

20 December 2026 · [Campaign](campaign22.md) · [Plan](campaign22_plan.md) · [Prior rank](campaign21.md) · [Scripts](twentytwo) · [Checks](../test_composition22.py)

**The full comparison dimension is attained by actual nonnegative integer inputs, in each of the width and frozen IX calibration models.** A second result is that every subset of the fourteen Jones residuals occurs as its exact failure set. The proofs use different information. Attaining a mask alone need not vary the charges independently.

## Exact simultaneous switches

[Residuals in repository order](residuals.py) · [Formal calculation](twentytwo/all_masks.py) · [16,384 checks](../artifacts/campaign22/all_masks.json)

Write $\delta_i=1$ for a requested failure of equation $i$. Use $k=0,n=2,p=3,q=16,z=9,h=2,j=5,\ell=1$. Put
$$
 e=32+\delta_4,\qquad
 o_0+Y_0\sqrt{e(e+2)}=(e+1+\sqrt{e(e+2)})^{e},\qquad
 a=Y_0/e-1,\qquad o=o_0+\delta_5.
$$
The linear radical coefficient modulo $e$ is $e(e+1)^{e-1}$, since any higher odd power already contributes a factor $e$. Thus $a$ is integral. Both possible $a$ exceed $2^{180}$. The norm identity gives Q5 before its toggle.

Write $D=a^2-1$ and define
$$
 U+Y\sqrt D=(a+\sqrt D)^{16a}.
$$
The fourth power has coordinates $1+8a^2 D$ and $4a(2a^2-1)$. Raise it to $4a$. In the second coordinate the linear term contains $16a^2$, and the terms of degree at least two in the radical coefficient contain the same factor. In the first coordinate $U\equiv1\bmod 4a$. Also $U\ge a^{16a}$. The following assignments are integral.
$$
\begin{aligned}
 y&=2a,&u&=U,&r&=(1-\delta_7)Y/(16a^2),\\
 E&=a+U^2(U^2-a),&d&=(E-1)/(4a),\\
 x&=2a^2-1+\delta_6 U(8a-17),&
 c&=(2E^2-1-x)/U+\delta_{11},\\
 s&=1+\delta_6 U+\delta_{13},&
 v&=2a-3+\delta_8,&i&=\delta_{10},\\
 m&=a+\delta_9(6a-10),&
 b&=\delta_9+\delta_{12},& t&=3\delta_9+\delta_{14},\\
 w&=1+\delta_1,&g&=\delta_2,&f&=17+\delta_3 .
\end{aligned}
$$
Indeed $E\equiv1\bmod 4a$, $E\equiv a\bmod U$, and $x\equiv2a^2-1\bmod U$. For $U>a^8$ the leading term of $2E^2-1-x$ dominates its lower terms. All entries are nonnegative.

* Q6 uses $(a^2-1)(2a)^2+1=(2a^2-1)^2$. When $\delta_6=1$ its right square strictly increases. Q7 is the second norm identity, or has residual $1-U^2$.
* Q11 uses $n+4dy=2E$ and $x+cU=2E^2-1+\delta_{11}U$. It succeeds exactly for $\delta_{11}=0$. Q13 cancels the entire change to $x$ and has residual $\delta_{13}(8a-17)$.
* The remaining residuals in order $1,2,3,4,5,8,9,10,12,14$ are $9\delta_1,14\delta_2,-35\delta_3,-\delta_4,-(2o_0+1)\delta_5,\delta_8,a^2-m^2,(a-1)\delta_{10},(6a-10)\delta_{12},(6a-10)\delta_{14}$.

The script uses the original fourteen equations. It replaces only $r^2$ by its exact norm expression and evaluates the results as polynomials in $U$. For each nonzero polynomial it checks leading-term dominance at $U>2^{1440}$. It also verifies the congruences by pair multiplication. The all-success tuple fixes $k=0$. No efficient method for evaluating the full giant integer tuple is required for these checks.

## Two successive rank certificates

[First matrix](twentytwo/variations.py) · [Second matrix](twentytwo/saturation.py) · [Elimination](twentytwo/rank.cpp) · [First pivots](../artifacts/campaign22/variations.json) · [Second pivots](../artifacts/campaign22/saturation.json)

For every nonempty $T$ choose the largest label as anchor. A charge at failure mask $F$ with consumers $U_0$ contributes to $T=F\cup U_0$ the difference between each membership bit of $U_0$ and the anchor bit. The corresponding charge is incurred exactly when the earliest test in $T$ belongs to $U_0$. Upper Boolean inversion or adjacent swaps recover all these contrasts from order prices, as in [XIX](campaign19_plan.md#what-the-simple-poles-measure). Their ambient dimension is
$$
 \sum_{T\ne\varnothing}(|T|-1)=14\cdot 2^{13}-2^{14}+1=98\,305.
$$

Use [XXI's 89,088 directions](campaign21.md) on supports meeting 4, 5 or 11, and its 7,265 directions in the projection away from them. For the latter the measured dimension equals the dimension even if each consumer class were independently priceable on each of the 1,415 masks. This equality licenses elimination by those independent units. Both the actual and relaxed row spaces lie in the same vector space over the rationals. Containment and equality of dimensions imply equality of the spaces.

Work independently on each remaining support with exact fractions. Before looking for new tuples, reduce every possible unit for each of the 633 missing masks. The `scan` entry gives nonzero unit count and incremental rank if that mask alone were admitted. A zero increment occurs at the empty failure mask. For all masks taken together the upper bound in this projection is 9,217.

| Stage | Additional masks | New measured profiles | Width gain | Calibrated gain | Cumulative dimension in projection |
|---|---:|---:|---:|---:|---:|
| XXI | 1,415 | 21,407 | 7,265 | 7,265 | 7,265 |
| Ordinary integer run | 481 | 4,813 | 1,592 | 1,592 | 8,857 |
| Exact locality | 152 | 1,791 | 360 | 360 | 9,217 |

**First increment.** For Q7 failure use $u=4aL+1$ at small $L$, $r=0$ or 1, and $y=2a$. For Q7 success with Q6 failure use $y=4,5,3$ and a small Pell power for which the second coordinate is divisible by $4y^2$ and $u\equiv1\bmod 2y$. Set $r=Y/(4y^2)$ and $d=(E-1)/(2y)$. Solve
$$
 x=16+y(a-4)+s(8a-17)\equiv 2a^2-1\pmod u
$$
for $s$ before toggling Q13. Check Q6 failure directly. All masks in this stage are tested by direct integer substitution, including every individual large-coordinate perturbation retained. Recompile both charges on every row. Modulo the preceding space both ranks reach the next independent-unit ceiling, allowing a second quotient.

**Last increment.** Here Q6 and Q7 must both succeed. For an input with the desired failures $F$, build a finite proxy with Q7 also failing. Use the Q7-failing formula with $y=2a$, $x=2a^2-1$. Replace $c,d,r,u$ by the large construction above. All 14 equations have the asserted outcome after replacement. Extra changes of $w,g,f,i,b,s,t,v$ are retained only after the finite proxy has been verified. They preserve the large construction since they do not occur in Q6, Q7 or Q11. The script also uses $e$-multiples $2e,3e$ for the first Pell exponent. The divisibility proof still applies.

Every consumer surviving reduction belongs to the following list of decimal masks in zero-based bit notation.

`1 2 3 4 128 256 512 2048 4096 8192 10496 12288 14336`

Each such node and test has identical value and cost in the proxy and the lifted tuple. The script verifies this directly on the dependency graph by excluding all four loads from every surviving consumer root. Form the projected row with the **desired** $F$, using proxy prices only for these surviving entries. The discarded coordinates can be arbitrarily large. This is how the entire remaining block can be measured exactly.

In each archive a row address has the mask, scale and letter index, using −1 for the unchanged tuple. Each modular pivot records a zero-based row index, the actual $16T+i$ column and the nonzero pre-normalization pivot modulo $1\,000\,000\,007$. Reduction by earlier rational rows happens first, and denominators of the resulting entries are checked to be one. The selected square minors are nonzero modulo the prime and therefore over the rationals. The systematic right kernels on the reduced active columns have dimension zero in both stages. Both kernels are checked against the actual rows, with exact lifted checks for any returned vectors. Full dimension also removes the five earlier projected coordinate equalities.

The result concerns the linear span of all comparison vectors. Nonnegative batches need not realize both signs of every price change. A nonlinear decoder for one optimum is a separate question.

## A signed edit in four representations

[Implementation](twentytwo/representations.py) · [Archive](../artifacts/campaign22/representations.json)

On seed 22182 with 16 perturbations replace the first four of 48 records and precompute the arithmetic dependencies of test 11 on reaching test 5. The test itself retains its own address. Group the signed difference by failure and consumer masks. Each model has 398 nonzero charged records, 160 negative.

1. Compute direct prices on every legal prefix of the edited batch. Independently form the upper labelled intersection sums on the signed edit.
2. On each coordinate use Walsh butterflies $(x,y)\mapsto(x+y,y-x)$. Sum the subcharacters and divide by $2^{|D|}$ for the indicator product on $D$.
3. Compute the coefficient of the squarefree marked monomial recursively by removing one of its last factors. Check the coefficient $|D|!$ and divide out that factor after adding charged contributions.
4. Calculate each deepest bracket by multiplying the two actual triangular blocks in each order. Right bracketing the resulting $N$ by another test multiplies it by support membership. Accumulate all adjacent contrasts under this rule.

Every one of 98,305 entries agrees. Invert with [the integral adjacent decoder](chiral_pilot.py). The decreasing-label price fixes the offset. Verify all prefix comparisons after removing their path potential, hence the whole set of minimizing orders, and solve independently for first order and multiplicity. Orders below use zero-based indices.

| Price | Nonzero centred edit | Nonzero currents | Anchor | Optimum | Ties | First order |
|---|---:|---:|---:|---:|---:|---|
| Width | 485 | 82,417 | 994,091 | 289,019 | 5,040 | 3 0 1 13 11 12 4 2 5 6 7 8 9 10 |
| IX | 478 | 77,206 | 393,162 | 243,630 | 362,880 | 0 7 10 3 4 1 2 5 6 8 9 11 12 13 |

Centred differences alone suffice for comparison, including ties. Updating requires the old profile or a way of regenerating it and the support labels. The counterexample in `collision` re-evaluates the two XVIII batches. The unit optima are unique at 828,509 and exchange the last two tests. The joint price is 1,657,019, one above the sum. All proper scalar current orders coincide, while the top difference is −2. The memoized node control has excess 12 and contrast −31. This proves loss under that particular truncation. It gives no general lower bound for choosing one order by arbitrary nonlinear methods.

The [timing ledger](../artifacts/campaign22/representations-seconds.json) separates the transforms, inversion, prefix acquisition and solves. For example the width edit took 0.30 seconds by upper sums, 0.87 by Walsh, 0.31 by Pascal and 0.47 by poles in this run after grouping. Direct prefix acquisition was 0.28 seconds. Concurrent workloads make these illustrative.


## Planner K with consumer edits

[Baseline and update](twentytwo/comparisons.py) · [Intermediate menu](twentytwo/intermediate.py) · [Boundary](twentytwo/boundary.py) · [Frozen choices](twentytwo/protocol.md)

Use three independent seeds 22022 through 22024 and add ten times the number of perturbations to each. In batches of 48, replace 0, 4, 8, 12, 16, 24, 32 or 48 mixed rows by the XVII perturbations. Score the original, the four-row replacement and the added first-consumer prefetch separately, for both prices. All 144 comparisons visit 7,169 to 12,287 live-support states. The frozen rule always selects dense and wins against a cold fold on all 144. Greedy loses on 92.

To challenge this one-sided sample, draw three further seeds per failure weight from 3 to 10 on the XVII one-failure control. Add positive changes to a prefix of `wgfbstirvo`, with a further change on the four replacement rows. Keep the two edits. Finally freeze a two-failure probe with seeds 22240 through 22242 and the same offsets. These narrower menus were added after seeing the one-sided sample. No timing was used to change the decision rule. Each state count in the following table has 18 measurements except the large group.

| States | Build | Choose | Dense | Cold fold | Updated fold | Greedy | Slower choices by frozen rule |
|---|---:|---:|---:|---:|---:|---:|---:|
| 17 | 7.4 | 0.1 | 259.5 | 1.0 | 1.0 | 5.5 | 0 |
| 33 | 7.1 | 0.1 | 262.5 | 2.0 | 2.0 | 5.5 | 0 |
| 65 | 6.9 | 0.2 | 265.1 | 4.3 | 4.0 | 5.6 | 0 |
| 129 | 6.4 | 0.4 | 268.0 | 7.9 | 8.1 | 5.9 | 0 |
| 257 | 6.2 | 0.8 | 268.0 | 16.7 | 16.7 | 6.0 | 18 |
| 513 | 6.1 | 0.7 | 291.2 | 36.0 | 36.3 | 5.9 | 18 |
| 1,025 | 5.6 | 0.7 | 264.4 | 67.3 | 68.7 | 5.8 | 18 |
| 2,049 | 5.5 | 0.7 | 269.7 | 133.3 | 134.6 | 5.8 | 18 |
| 4,097 | 37.9 | 5.9 | 2,690.2 | 1,327.8 | 1,253.4 | 32.9 | 16 |
| Large | 5.8 | 1.4 | 233.5 | 920.7 | 814.1 | 7.0 | 0 of 144 |

Entries are median milliseconds for each component. The separate [boundary run](../artifacts/campaign22/boundary-seconds.json) was under heavier load. Compare paired decisions within a run. The observed median crossover lies between 4,097 and the large group on these families. This interval confounds support geometry and state count. A universal tuned threshold would require more evidence.

The [main](../artifacts/campaign22/comparisons-seconds.json) and [intermediate](../artifacts/campaign22/intermediate-seconds.json) logs include graph compilation, grouping, construction and incremental invalidation. The latter charges withdrawals and deposits for the changed rows or only the nodes gaining a new consumer. Rebuilt and updated maps agree exactly. Warm solve times include dependency invalidation inside the planner. For selection from scratch add build and choose to the individual solve. Compiling and grouping the input is shared. On the homogeneous menus greedy already attains the best price. It makes no claim to enumerate all winners. All 306 dense, cold folded and retained-state solves agree on first order, price and multiplicity. The direct evaluator recomputes which rows survived and which arithmetic nodes each test still needs.

## Two directions of the witness check

[Driver](twentytwo/witness.py) · [Minors, inverses, couplings and intersections](../artifacts/campaign22/witness.json) · [Motivation and limits](campaign22_research.md#4-recovering-a-witness-from-an-order-of-vanishing)

Use actual linear observations. In the edited batch one realization is one tuple, with four rows of price changes for exchanging tests 0, 4, 7 or 10 with each other label at the start. In the largest rectangular panel it is one minimum, with one six-cell companion per term. In the 41 compiler hosts, take the three inner-coordinate rows of the nine matching output coefficients, differentiating product slot $j$ with multiplier $1+(j+1)t$ in zero-based order. This last jet remembers addresses.

| Design | Realizations | Individual ranks | Pooled | Best single rank | Second-moment ratio for first best |
|---|---:|---|---:|---:|---:|
| Jones | 48 | 7 at 2, 12 at 3, 29 at 4 | 14 | 4 | 1.257 |
| Two-leg marks | 696 | all 5 | 6 | 5 | $8/3$ |
| Compiler | 41 | all 3 | 6 | 3 | 1.270 |

For $G=XX^\top$, Cauchy–Schwarz on the nonzero eigenvalues gives $(\operatorname{tr}G)^2/\operatorname{tr}(G^2)\le\operatorname{rank}X$. The archive gives each exact rational value. Record independent rows and columns on a single realization and separate source addresses for a pooled basis. Generate observations on the vector $(1,2,\ldots)$, solve from the observed right hand side setting free coordinates to zero and replay **every** row, including those outside the chosen minor.

Draw the two observations from the same list with offsets zero, one and half the list length rounded down. This preserves both marginals. Polarize squared sums and check every resulting cross inner product directly. For Jones, summing paired rows at offset zero gives 29 full ranks out of 48. At offset 24 all 48 are full. For marks, offset one lowers 242 of the ranks. These sums need two readings. They cannot justify replacing one legal realization by a pooled sample.

Compare the row spaces before and after retention of the first half of the observed coordinates. Pairwise intersection dimensions follow from ranks of the two matrices and their stack. Jones samples 0 and 3 and compiler samples 0 and 8 change from one to two common directions. The truncated jet cannot attribute those responses uniquely. This is a finite test of the two directions of recovery. The number-theoretic hypotheses discussed in the research note play no role in the calculation.
