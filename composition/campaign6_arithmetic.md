# Campaign VI · What to precompute and when to reuse it

**18 December 2026** · [Main results and reproduction](campaign6.md#7-reproduction) · [Campaign V controls](campaign5_primes.md) · [Polynomial tables](../artifacts/campaign6/polynomials.json) · [Constraint schedules](../artifacts/campaign6/transfer.json)

Three kinds of reuse produced different results. A fixed divisor removed 119 of 256 quintics before interval evaluation. Sharing the varying part of a polynomial across constants made direct arithmetic cheaper than keeping differences, while differences used fewer gates after EML lowering. An order trained to avoid wide multiplications transferred across four disjoint batches, but its planning cost exceeded the cost of checking those batches.

## 1. Two new polynomial families

[The experiment](six/yields.py) fixes the families $x^4+x+c$ and $x^5-x+c$, all 256 odd $c$ from 1 through 511, and three intervals of 32 consecutive integers starting at 16, 48 and 80. The budget is 16 polynomials per interval. A hit is an actual prime value. Within one contest the different positions are disjoint in value because even the smallest step in the base polynomial exceeds 510. Totals add counts across contests. There is no fitted parameter or claim about the infinite prime yield of either family.

The setup uses Newton coefficients from $d+1$ consecutive values for degree $d$. Canonicalization under integer translations, reflection and overall sign gives 256 distinct classes per family. The gcd of the forward differences equals the fixed divisor. Each coefficient is an integer combination of values, and every value is an integer combination of the coefficients using binomial polynomials. Here all values are positive and greater than both the fixed divisor and every screening prime, excluding the exceptional case where the value equals the divisor.

For the quartics the gcd is one throughout. For quintics the counts at gcd $1,3,5,15$ are respectively $137,68,34,17$. Indeed $x^5-x$ is divisible by 30 on every integer and equals 30 at two. Since $c$ is odd, the fixed divisor is $\gcd(15,c)$.

For each prime through 31 and each $x$ tabulate the forbidden constant residue. A lookup gives the position mask $M_p(c)$. Write $T_1=\sum_p|M_p|$, $T_2=\sum_{p<q}|M_p\cap M_q|$. The marginal method minimizes $T_1$, the pair method maximizes $T_2-T_1$, and the union method minimizes $|\bigcup_p M_p|$. The spectral statistic is the sum of squared cosines of nonempty mask pairs, ranked high first as in V. All four methods apply the fixed-divisor filter first and break ties by smaller constant. Raw and fixed take the first 16 constants before and after that filter. The oracle uses the full labels and supplies an upper bound.

| Family | Start | Raw | Fixed | Marginal | Pair | Spectral | Union | Previous union | Oracle |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Quartic | 16 | 85 | 85 | 176 | 159 | 39 | 178 | — | 187 |
| Quartic | 48 | 64 | 64 | 146 | 134 | 31 | 144 | 130 | 163 |
| Quartic | 80 | 55 | 55 | 120 | 114 | 28 | 117 | 106 | 140 |
| Quintic | 16 | 64 | 121 | 162 | 166 | 90 | 166 | — | 204 |
| Quintic | 48 | 55 | 97 | 129 | 129 | 69 | 129 | 125 | 168 |
| Quintic | 80 | 43 | 77 | 118 | 114 | 86 | 114 | 119 | 152 |
| **Sum** | | **366** | **499** | **851** | **816** | **343** | **848** | **480 on four** | **1,014** |

For the four transfer contests, fresh union choices give 504 hits against 480 by keeping the previous interval's choices. The first interval of each family has no predecessor. The three-hit aggregate difference between marginal and union is too small to support a general ordering of the methods.

**Independent checks and costs.** Compute all values by a difference walk and compare with direct powers. Label every position with a segmented sieve over the short interval of constants at fixed $x$. Independently run trial division through the square root with a complete prime list. All 49,152 positions agree, giving 5,560 prime occurrences with 14,377,760 trial divisions. Repeat verification on each shortlist, reusing guards for the four mask methods. A survivor mask is only a sieve through 31.

The marginal and union choices require 2,305,184 and 2,281,450 divisions. Raw takes 901,673 but finds many fewer primes. In [one instrumented run](../artifacts/campaign6/polynomials-seconds.json) cumulative mask construction took 5.65 ms, followed by 3.82 ms for marginal scoring and sorting, 9.69 ms for pair, 99.45 ms for spectral or 3.61 ms for union. Verification took 733 ms for marginal and 752 ms for union with values already available. These times separate table construction, ranking, full evaluation and checking. They exclude the independent labelling oracle from deployable work. This comparison shares the mask builder even with the marginal method.

## 2. Do intersections help at fixed margins?

Within each interval and family keep admissible pairs with unequal verified yields and equal $T_1$. Score a win if the method prefers the higher yield. These dependent pair comparisons are descriptive. No independence-based significance test is used.

| Method | Wins | Losses | Score ties |
|---|---:|---:|---:|
| Pair | 1,407 | 832 | 434 |
| Spectral | 1,502 | 1,075 | 96 |
| Union | 1,350 | 758 | 565 |

Conditioning on the **whole labelled vector** $(|M_p|)_p$ through 31 leaves just one unequal-yield comparison. In a post hoc sensitivity check we used only primes through 13 for both matching and scoring. That gives 1,106 comparisons. Pair wins 57 and loses 56 with 993 ties. Spectral wins 58 and loses 61 with 987 ties. Union wins 56 and loses 53 with 997 ties. The result at fixed total incidence does not establish a useful effect after fixing each marginal. In the [matrix-box comparison](campaign6_walsh.md#4-what-overlap-predicts) all six schedules process the very same requests and the outcome is arithmetic reuse, so pair counts have a direct cost interpretation there.

## 3. Arithmetic and EML give different prices

We use the existing [safe-real lowering](eml.py) of arithmetic graphs to $E(a,b)=\exp(a)-\log b$ from [Work 127](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-127.md). Equal ordered subexpressions within one graph are shared. Constants are named loads. Only the arithmetic sources are executed on integer or dyadic data. The EML counts describe exact formal identities. Nested exponentials can overflow in numerical evaluation. Residues, loops, comparisons, memory updates and primality tests stay on the host.

Take the 16 constants selected by union on each interval. For every $x$ the shared direct graph computes $b(x)=x^4+x$ or $x^5-x$ once by repeated squaring and emits all 16 offsets. The stateful version initializes only the differences of $b$. It evaluates $d+1$ seeds and forms their triangular table. Each ordinary step emits the offsets and advances the first $d$ registers. The final step only reads. Test each output against both the direct graph and integer evaluation.

| Family and gate model | Direct per position | Setup | Step with outputs | Final | Direct total | Stateful total |
|---|---:|---:|---:|---:|---:|---:|
| Quartic arithmetic | 19 | 25 | 20 | 16 | 608 | 661 |
| Quintic arithmetic | 20 | 39 | 21 | 16 | 640 | 706 |
| Quartic EML | 221 | 917 | 109 | 72 | 7,072 | 4,368 |
| Quintic EML | 293 | 1,576 | 120 | 72 | 9,376 | 5,368 |

Each interval has 512 outputs. The stateful program uses five or six registers, with 129 or 161 writes including setup and 31 advances. The direct evaluator receives 32 positions. These host costs and the verification divisions above are outside the gate counts. In this example direct arithmetic already uses fewer operations per position than the recurrence with updates. The relative cost of multiplication in the EML lowering changes the decision. For variable run length $n$ at the same batch width, state wins in the EML ledger when $917+109(n-1)+72<221n$ or $1576+120(n-1)+72<293n$, respectively. The first integer break-even lengths are 8 and 9.

**Transfer to Walsh compilation.** We lowered five exact eight-point programs and replayed the arithmetic graphs on all basis vectors. Propagate signs through gates using subtraction and charge each remaining negative output explicitly as $0-x$. This differs from the free signed wiring used for the [linear-circuit comparison](campaign6_walsh.md#2-which-savings-survive-scaling).

| $H_8$ program | Scales | Explicit output negations | Source gates | EML gates | EML depth |
|---|---:|---:|---:|---:|---:|
| Butterfly | 0 | 0 | 24 | 300 | 39 |
| Alman–Rao | 8 | 0 | 30 | 754 | 130 |
| Published half block | 9 | 0 | 28 | 857 | 134 |
| Searched half block | 9 | 6 | 34 | 945 | 143 |
| Searched integer tree | 12 | 6 | 37 | 1,115 | 81 |

The half blocks have the same counts with free signs. Their output orientations and internal expression sharing matter in the new ledger. These are costs of the literal lowering. A sign-aware search or a special macro for multiplying by a known power of two might change them.

## 4. Transfer of the fourteen-constraint schedule

[The scheduler](six/transfer.py) uses the [same fourteen Jones–Sato–Wada–Wiens residuals](residuals.py) as V. It evaluates a conjunction on supplied nonnegative tuples, stopping at the first failure. All 640 points fail at least one test. This experiment measures rejection cost and supplies no positive Diophantine witness.

Each batch contains 128 distinct tuples. One quarter are box samples and one quarter satisfy the first four equations by construction. Each of the remaining two quarters perturbs a single coordinate of one of V's two 13-equation controls. Use the same generator throughout, redrawing duplicates against every earlier batch. The width parameter sets the number of random bits for a coordinate or the perturbation before adding one. The large control already contains a 366-bit value. Seeds 601 through 605 fix the batches. Train on 601 with four random bits, then keep those orders unchanged for evaluation on the other four batches. Separately fit each evaluated batch to obtain a lower benchmark for that population.

**Costs.** The unit model counts checks. The node model charges one for each check and each distinct loaded or computed node per tuple. For the width proxy put $b(x)=\max(1,\operatorname{bitlength}(|x|))$. Charge a load or check its value's width, an addition or subtraction the larger input width, and a multiplication the product of the two operand widths. This estimates a schoolbook bit cost without modeling carries, machine thresholds or interpreter overhead.

Let $P$ be the set of preceding tests, $U_P$ their joint work nodes including distinct check nodes, and $L_P$ the surviving tuples. The transition cost for appending $j$ is
$$
\Delta(P,j)=\sum_{x\in L_P}\sum_{v\in U_j\setminus U_P} c_x(v).
$$
All survivors paid for the whole prefix, so this depends only on the subset. The exact minimum over static permutations follows by subset dynamic programming with 114,688 transitions. A greedy comparison maximizes remaining rejections per new width charge. A separate lazy interpreter recomputes actual values on demand and validates every reported cost, including the node count against V's interpreter.

All table entries are **width charges** even when the order was trained in a different model. The final column optimizes the width proxy on the test data and is unavailable without profiling them.

| Seed | Random bits | Printed | Trained checks | Trained nodes | Trained width | Trained greedy | Same-batch optimum |
|---|---:|---:|---:|---:|---:|---:|---:|
| 602 | 4 | 6,079,439 | 4,490,098 | 5,519,228 | 460,907 | 614,315 | 378,006 |
| 603 | 4 | 12,072,230 | 4,529,553 | 5,200,178 | 1,707,089 | 1,674,163 | 1,518,494 |
| 604 | 16 | 9,744,538 | 5,445,748 | 5,949,047 | 1,542,673 | 1,692,237 | 1,453,555 |
| 605 | 64 | 22,137,220 | 20,926,881 | 6,529,481 | 2,370,716 | 2,679,461 | 1,824,941 |
| **Sum** | | **50,033,427** | **35,392,280** | **23,197,934** | **6,081,385** | **6,660,176** | **5,174,996** |

The trained width order starts with tests $(9,0,1,2,7)$ in zero-based indexing. It postpones equation 10, which contains repeated squaring. It beats the printed, unit and node orders on this proxy in all four batches. Greedy wins one of the four against trained width.

**Planning can outweigh execution.** Training used 8,633,138 terms in cached width-cost sums against 81,038 for the greedy comparison. The [measured profile](../artifacts/campaign6/transfer-seconds.json) took 0.101 s on the training batch, then 2.109 s for width optimization or 0.027 s for greedy. Total instrumented evaluation across all four new batches took about 0.060 s for trained width, 0.058 s printed and 0.037 s for trained nodes. These Python measurements include tracking widths for every strategy. The bit-price gain does not establish a runtime gain. On this implementation the exact planner cannot amortize against the faster measured node schedule on these four runs. For repeated workloads, retain the cheaper greedy and node plans as controls, charge profiling and compare uninstrumented execution separately.
