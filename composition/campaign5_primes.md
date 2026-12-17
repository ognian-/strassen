# Campaign V · Prime formulas, overlap geometry and EML

**17 December 2026** · [Protocol](campaign5_plan.md) · [Composition results and reproduction](campaign5.md#6-reproduction) · [Search data](../artifacts/campaign5/primes.json) · [Execution data](../artifacts/campaign5/execution.json) · [Local timing](../artifacts/campaign5/timing.json)

**Decision.** Use individual root counts or bitset unions for the next screening baseline. A complete Gram matrix can fail to determine even a four-test optimum. In a full small residue panel its irreducible penalty was just two extra checks in 18,899. On four held-out polynomial contests, counting individual exclusions gave 660 verified primes summed across contests. Exact union gave 656 at almost the same measured cost per prime. Pure angular steering performed poorly.

This line runs alongside the [matrix experiments](campaign5.md). Three objectives have separate evidence. A prime-rich polynomial aims for many distinct primes in a window. An nth-prime algorithm has a prescribed answer. The Diophantine representation requires finding a satisfying tuple to obtain a positive output. We tested the compiler on supplied tuples. General witness discovery remains open here.

## 1. Ownership and the cost of order

Let $A_i$ be the inputs rejected by test $i$, and $a_i$ its indicator. For a fixed permutation $\pi$, assign a rejected cell to its first failing test,
$$
 b_{\pi(i)}=a_{\pi(i)}\prod_{j<i}(1-a_{\pi(j)}).
$$
These disjoint masks sum to $1-\prod_i(1-a_i)$. A swap of adjacent tests $a,b$ after a prefix $S$ transfers precisely
$$
(A_a\cap A_b)\setminus\bigcup_{j\in S}A_j
$$
from $a$ to $b$. We verified the formula on all 36 edges of the [four-action exchange graph](campaign5.md#5-actual-rewrite-histories-and-work2) for both pilot polynomials. Three edges transfer nothing for the first, two for the second. This gives a concrete disjoint ownership rule. Matrix products also admit signed revisits, which require ordered coefficient replay.

### Two Pascal coordinates

For an input $u$, put $r_u=\sum_i a_i(u)$ and $h_r=\#\{u:r_u=r\}$. Counting labelled subsets of the tests gives
$$
 T_j=\sum_r\binom rj h_r,\qquad
 h_r=\sum_{j\ge r}(-1)^{j-r}\binom jr T_j.
$$
The union size is $|U|-h_0$. The forward Newton coefficients of $[r>0]$ are $0,1,-1,1,\ldots$. The code retains the individual intersection masks long enough to compare the inverted counts with a direct histogram. It also implements the coloured polynomial
$$
 \sum_{u\in U}\prod_i(1+z_i)^{r_{u,i}}.
$$
Group the first two primes as one colour and the last two as another. Summing by total degree recovers all the same $T_j$ in both pilots. These are selections from a finite inventory. [IV-B's ordered slots](campaign4b.md) have different coefficients. Keeping separate simplices for each covered element gives Euler characteristic equal to coverage and no one-cycles. The rewrite graph is where nontrivial histories arise.

On the polynomial side, [prime_search.py](prime_search.py) stores $c_j=\Delta^jf(0)$ with $f(x)=\sum_j c_j\binom{x}{j}$. Translation by $t$ sends
$$
 c_j\mapsto\sum_{k\ge j}c_k\binom{t}{k-j}.
$$
The triangular integer matrix has diagonal one and inverse given by $-t$. We use falling factorials for negative arguments. To group equivalent polynomials, try both directions, choose the overall sign giving $c_d>0$, reduce $c_{d-1}$ modulo $c_d$ by translation and take the lexicographically smaller vector. This removes translation, reflection and overall sign for positive degree. Windows and signed-output objectives must still be transported consistently.

### Exact optimization

Let $R(S)$ be the number of inputs missed by every test in $S$. Let $W_i$ be a bitset of computations required by test $i$, with $W(S)$ their union. In one execution, a computation is memoized on each surviving input. Put
$$
 D(\varnothing)=0,\qquad
 D(S)=\min_{i\in S}\left[D(S-\{i\})+
 R(S-\{i\})\,|W_i\setminus W(S-\{i\})|\right].
$$
The surviving inputs and available nodes depend only on the prefix set. Removing the last test proves the recurrence. [ownership.py](ownership.py) evaluates $m2^{m-1}$ transitions, breaking ties by lexicographic order. Disjoint singleton work sets give the usual count of individual tests. Costs are for one fixed order shared by all inputs, without a final charge per survivor.

**Information theorem.** For arbitrary finite set systems with $m\ge2$ unit tests, labelled intersections through order $m-1$ suffice for an optimal order. Through order $m-2$ they can fail.

The recurrence uses only proper prefixes, whose survivor counts follow from inclusion–exclusion. For necessity, take all $m$-bit membership rows of prescribed parity on the first $m-1$ coordinates. Leave the final bit free. Even and odd populations agree on every selection of at most $m-2$ coordinates. Earlier tests cost the same. If the free bit is last, two rows in the even population reach it, zero in the odd one. If a parity bit is last, exactly one reaches it in either population. The two sets of optimal orders are disjoint. We checked $m=2,\ldots,10$. The theorem concerns arbitrary membership systems. The following four-test example realizes it with actual polynomial divisibility.

### Equal angles, opposite decisions

Use $x^2+x+c$, $40\le x\le103$, and tests $3,5,7,11$ in that label order. For $c=603$ and $813$ the complete Gram matrix of rejection sets is
$$
\begin{pmatrix}
42&17&12&8\\17&26&8&4\\12&8&18&4\\8&4&4&12
\end{pmatrix}.
$$

| $c$ | Triple counts in lexicographic order | Fourfold | Rejected | Unique best order | Checks | Distinct primes |
|---:|---|---:|---:|---|---:|---:|
| 603 | 5, 4, 2, 2 | 2 | 56 | 3, 5, 11, 7 | 108 | 4 |
| 813 | 5, 1, 3, 2 | 1 | 55 | 3, 5, 7, 11 | 109 | 4 |

After 3 and 5, the test for 7 rejects three more in either population. The test for 11 rejects four or one. Changing $c$ by 210 preserves all three earlier masks. The two windows therefore force different choices even with every pairwise distance and angle available.

The odd constants 1 through 2309 cover every residue modulo $3\cdot5\cdot7\cdot11$ exactly once. Of those, 144 have all tests active. We evaluated all 24 orders and compared the minimum with the recurrence. There are 126 distinct labelled Gram matrices. In two classes there is no common optimum. Minimizing the sum within each Gram class gives 18,901 tests against 18,899 with unrestricted information. This is the best possible in-sample lookup table at equal weights. Building it costs considerably more than two checks.

## 2. Polynomial search

### Historical controls

We use the distinction between consecutive runs and density in [Dress and Landreau](https://arxiv.org/abs/1402.7312). Here $E=x^2+x+41$ and
$$
D=\frac{x^6-15x^5-1493x^4+9243x^3+401884x^2-143652x-4128984}{72}.
$$
In this coordinate convention the Newton vectors are $(41,2,2)$ and $(-57347,3694,11638,0,-526,0,10)$. Direct integer evaluation agrees with the recurrence throughout both runs and the next 128 inputs. Euler gives 40 distinct positive primes at $0,\ldots,39$. The sextic gives 58 distinct absolute primes at $-42,\ldots,15$, 22 of them negative before taking absolute values. The next values are 1681 and 521077.

Handle $|f(x)|\le1$ separately and reject by prime $p$ only when $p\mid f(x)$ and $|f(x)|>p$. For $D=N/72$, check $72p\mid N(x)$. The code also verifies the masks using residues modulo $72p$ at 2 and 3, and modulo $p$ elsewhere. This avoids treating a factor of the denominator as an automatic rejection.

| Following inputs | Cutoff | $T_1$ | $T_2$ | Survivors | Verified prime inputs |
|---|---:|---:|---:|---:|---:|
| Euler 40–167 | 97 | 39 | 7 | 96 | 93 |
| Euler 40–167 | 199 | 53 | 18 | 93 | 93 |
| Sextic 16–143 | 97 | 6 | 0 | 122 | 52 |
| Sextic 16–143 | 199 | 13 | 1 | 116 | 52 |

No triple occurs in those four windows. The sextic leaves 64 composite survivors even at 199. Low rejection alone can reflect output size.

### Frozen contests

Use all odd $c=1,3,\ldots,255$ for each of $x^2+x+c$ and $x^3-x+c$. Each family has 128 distinct orbits. Compare candidates **within** a family and window. At any given input their values differ by at most 254. Each contest has 64 input indices. All outputs are positive, odd, distinct within a polynomial, and greater than 31. The development windows start at 512 and 64 respectively. The four reserved starts appear in the table. These intervals are held out, and the same polynomial families are reused. The two degrees have different growth rates.

Rank all candidates before reading prime labels. Select eight, breaking ties toward smaller $c$. The root score maximizes $\prod_{3\le p\le31}(p-\rho_p)$ over primes with $\rho_p$ roots. Over complete joint periods the Chinese remainder theorem gives exactly this number of surviving residues. Short intervals introduce boundary effects. The first three truncations minimize $T_1$, $T_1-T_2$, $T_1-T_2+T_3$. Union minimizes the exact bitset population. For $G$ the unnormalized Gram matrix, the angular score maximizes $\sum_{i<j}G_{ij}^2/(G_{ii}G_{jj})$ over nonempty columns. This is half the off-diagonal contribution to the normalized second spectral moment. The unnormalized control omits the denominator. The constant control takes the first eight constants.

| Selection | Quadratic 1448 | Quadratic 2660 | Cubic 128 | Cubic 192 | Sum | Longest run |
|---|---:|---:|---:|---:|---:|---:|
| Constant order | 61 | 67 | 48 | 49 | 225 | 3 |
| Root count | 171 | 163 | 169 | 151 | 654 | 7 |
| Single exclusions | 172 | 164 | 169 | 155 | **660** | 7 |
| Through pairs | 157 | 164 | 173 | 151 | 645 | 7 |
| Through triples | 172 | 164 | 169 | 151 | 656 | 7 |
| Angular | 36 | 22 | 0 | 0 | 58 | 2 |
| Unnormalized | 29 | 19 | 0 | 0 | 48 | 1 |
| Exact union | 172 | 164 | 169 | 151 | 656 | 7 |

Entries are distinct verified prime values in a contest. The sum adds the four counts. Longest run is the maximum over single selected polynomials in a held-out window. The triple and union selections agree in all six contests. The whole-interval segmented sieve independently labels every candidate. Trial division verifies the selected values, reusing any available masks. For example, single exclusions picked $41,101,107,17,227,221,59,67$ at quadratic start 1448.

The cubic $x^3-x$ vanishes modulo three at every integer. Both alignment scores prefer candidates with a universal small divisor. In a **post hoc** diagnostic we removed $3\mid c$ for the cubics. The angular sum rose from 58 to 163 and the unnormalized one from 48 to 135. They still trail all three truncations. This test penalizes overlap as a standalone predictor. It leaves open a conditional feature that measures extra overlap at fixed marginals.

### Acquisition and verification cost

Local Python 3.14.10 timings are sums of four medians of five runs each, in milliseconds except the final column. Planning builds root tables or all candidate masks and ranks the whole family. Total includes planning, state initialization, generation of the eight selected sequences, preparing trial divisors and exact verification. Reuse masks when available, skipping already rejected inputs and the primes already tested. The interval column uses the same ranking and computes a conventional segmented sieve on the full integer interval spanning the selected values. The division column counts remaining trial remainders only. A single time per prime divides total time by the sum of the four distinct counts. This comparison concerns sparse prescribed outputs. Generating arbitrary primes in a dense range is a different task.

| Selection | Plan ms | Total ms | Interval ms | Trial divisions | µs per verified prime |
|---|---:|---:|---:|---:|---:|
| Constant order | 0.01 | 8.32 | 56.89 | 105,517 | 36.98 |
| Root count | 0.71 | 22.14 | 57.23 | 300,475 | 33.85 |
| Single exclusions | 1.42 | 21.74 | 58.11 | 281,652 | 32.93 |
| Through pairs | 2.53 | 22.91 | 58.85 | 277,102 | 35.52 |
| Through triples | 4.49 | 24.70 | 61.02 | 279,696 | 37.65 |
| Angular | 16.11 | 18.47 | 73.80 | 19,587 | 318.46 |
| Unnormalized | 2.65 | 5.00 | 59.06 | 16,316 | 104.22 |
| Exact union | 1.37 | 21.63 | 58.95 | 279,696 | 32.97 |

The ranking itself is relatively expensive when it computes many exact rational cosines. The single and union results are too close to establish a speed advantage. The [timing file](../artifacts/campaign5/timing.json) also records verification alone for the same selected candidates without masks. Timing is implementation dependent. The small number of windows and reused families limit any predictive claim.

**Order transfer.** For every candidate, train an order on the immediately preceding 64 inputs and test on the current 64. Use the same ten odd primes through 31. Across the four held-out contests increasing prime order takes 156,873 scalar tests. Sorting by descending previous mask size takes **136,946**. Transferring the exact previous optimum takes 137,960. The oracle using the current masks takes 136,503. These figures exclude planning. A ten-test optimization takes 5,120 transitions per candidate. Previous mask sizes transfer better here and the remaining gap to the oracle is small. If the current masks already exist, computing a union directly answers the coverage question.

## 3. Exact execution and EML

[eml.py](eml.py) hash-conses ordered arithmetic nodes and lowers them to $E(a,b)=\exp(a)-\log b$ by the safe macros in [Work 127](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/work-127.md). It shares equal subexpressions within an evaluation. Constants are named loads, including $1/72$ on the sextic. The subtractions internal to those macros have a positive first argument. In particular $G(x)=\exp x-x\ge1$ splits $x$ into two positive terms. Multiplication forms their four positive pair products, then subtracts the cross sum from the diagonal sum. The compiled multiplication reproduces 361 expanded gates and 79 shared gates. Small signed inputs also pass direct exponent/logarithm replay.

The large experiments evaluate the exact source graphs. Expanded counts are calculated recursively without materializing the tree. Large intermediate exponentials can overflow even for small final answers, as in [Theory 306](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/theory306-eml.md). The structural EML counts are separate from integer runtime and from actual numerical accuracy.

### Batch evaluation

The following counts concern the 128 inputs immediately following each control run. Source nodes count arithmetic operations once per evaluation. The batch includes setup. The EML columns concern a single evaluation or one steady-state update. The peak is the maximum source numerator or denominator magnitude in bits, including initialization. Slots count source graph values or persistent difference registers.

| Polynomial and form | Batch source operations | Peak bits | Slots | Shared EML | Expanded EML |
|---|---:|---:|---:|---:|---:|
| Euler direct | 384 | 15 | 5 | 92 | 3,317 |
| Euler Horner | 384 | 15 | 6 | 95 | 2,630 |
| Euler differences | 266 | 15 | 3 | 23 | 34 |
| Sextic direct | 2,176 | 43 | 25 | 771 | 113,623,239,301 |
| Sextic Horner | 1,536 | 43 | 20 | 498 | 5,200,956,303,361 |
| Sextic differences | 867 | 37 | 7 | 67 | 102 |

For the stateful rows [execution.py](execution.py) charges $d+1$ Horner evaluations and $d(d+1)/2$ subtractions to initialize at the first input. Then $v_j\gets v_j+v_{j+1}$ in increasing order costs $d$ additions per step. The two setups cost 12 and 105 operations. The timing experiment uses the equivalent direct translation of the Newton vector as its initializer. The sextic's Horner graph is smaller after sharing despite its much larger expanded EML tree. Verifying the two batches requires 3,012 and 454,167 trial remainders respectively. This illustrates how little generation cost alone can say about total prime-search work.

### The nth prime

For $j\ge2$ compare the Wilson congruence behind [Willans](https://mathworld.wolfram.com/WillansFormula.html) with the squared remainder in [Jones's 1975 note](https://www.cambridge.org/core/journals/canadian-mathematical-bulletin/article/formula-for-the-nth-prime-number/BD8E80119B456117811C431BAB9EFCCD). Both bits agree with a sieve through 1,024, including $j=4$. There are 172 positive cases. With $C_0=C_1=0$ and subsequent prefix counts $C_i$, sum $[C_i<n]$ from $i=0$ through any $B\ge p_n-1$. The scan includes the success itself to check the bound, using $\max(2,n^2)$ for the Jones scan. A transcendental floor at a discontinuity is replaced by the exact divisibility condition.

The first ten answers agree for all implementations. For $n=10$ all return 29.

| Execution | Candidates | Products | Remainders | Peak bits |
|---|---:|---:|---:|---:|
| Wilson through $2^n$ | 1,023 | 523,776 | 1,023 | 8,760 |
| Squared remainder through $n^2$ | 99 | 5,049 | 99 | 1,037 |
| Wilson, early stop | 28 | 406 | 28 | 98 |
| Squared remainder, early stop | 28 | 434 | 28 | 196 |
| Modular factorial, early stop | 28 | 434 | 434 | 10 |
| Shared exact factorial, early stop | 28 | 56 | 28 | 196 |

Charge multiplication by one, the final square when used, one count update per candidate and the loop and stop comparisons. The full-factorial Wilson version follows the [Theory 191 helper](https://github.com/ognian-/poly_complex/blob/b0b5416e2567c51dce4047d60ee34fdc2055e96f/apoly/theory191_certificate_ecology.py#L180). The modular version starts over when the modulus changes. The shared version carries the full integer factorial. These use a constant number of live arithmetic accumulators of very different widths. The ordinary sieve through 100 uses 101 flag bytes, 104 composite writes including repeats, and a scan of the flags. Its prime list, interpreter temporaries and the byte-array slices also consume memory. The counts do not price multiplication and a byte write equally.

**Expressibility boundary.** A fixed finite real EML graph with real constants, positive log arguments and one scalar input has a definable domain and output in the real exponential field. By [Wilkie's Theorem 5.2](https://smf.emath.fr/system/files/2017-08/smf_ast_326_131-142.pdf#page=11), a threshold set is eventually constant on a ray. This excludes the prime bit on all integers. If the graph returned $p_n$, the sign of its second forward difference would also stabilize. Strict positivity eventually forces at least quadratic growth by integrality, contradicting the subquadratic bound used by Jones. Strict negativity eventually forces a negative gap. Identically zero would give an infinite arithmetic progression consisting entirely of primes, impossible by taking a sufficiently late term a multiple of an earlier one. This argument leaves input-dependent circuits, integer control and loops available. Boolean masks can be combined arithmetically once supplied. Generating arbitrary divisibility bits still requires a different step.

## 4. Compiling fourteen simultaneous constraints

[residuals.py](residuals.py) uses the [numbered equations](https://mathworld.wolfram.com/PrimeDiophantineEquations.html) of [Jones, Sato, Wada and Wiens](https://doi.org/10.1080/00029890.1976.11994142), with $Q_3$ the equation involving $f^2$. Over nonnegative integers,
$$
 P=(k+2)\left(1-\sum_{i=1}^{14} Q_i^2\right)>0
 \quad\Longleftrightarrow\quad Q_1=\cdots=Q_{14}=0.
$$
This allows early rejection when only positivity is needed. A request for the value of $P$ still requires full evaluation.

| Graph | Loads | Shared arithmetic | Expanded arithmetic | Shared EML | Expanded EML |
|---|---:|---:|---:|---:|---:|
| Residuals | 30 | 120 | 150 | 4,434 | 9,170,997,928 |
| Full polynomial | 30 | 149 | 330 | 5,639 | 2,142,785,904,936,649,447 |

### Avoiding vacuous populations

One equation already excludes the entire box $[0,16]^{26}$. For $k=0$, $f^2=32(n+1)^2+1$ starts with 33, 129 and 289. For $k\ge1$ the lower bound is 385. Thus $f\ge17$.

We drew 256 tuples in the small box as a control, then 256 with $k=0,n=2,f=17$ and $z,q,e$ solved in that order to satisfy the first four equations. Other starting coordinates in this second sample are drawn from 0 through 3. Both use a single seeded stream. To test later failures, we constructed **two tuples satisfying thirteen equations each**. Set
$$
(e,f,h,j,l,n,p,q,u,w,z)=(32,17,2,5,1,2,3,16,1,1,9)
$$
and take unspecified variables zero.

* Set $a=m=x=1,\ y=5,\ v=2$. Only $Q_5$ fails.
* Write $o+Y\sqrt{e(e+2)}=(e+1+\sqrt{e(e+2)})^e$. The norm is one. The linear radical coefficient in the binomial expansion has factor $e$ and every higher odd term contains $e(e+2)$, so $e\mid Y$. Set $a=m=Y/e-1,\ y=2a,\ v=y-3,\ x=2a^2-1,\ s=1$. The norm gives $Q_5=0$, the identity $(2a^2-1)^2=4a^2(a^2-1)+1$ gives $Q_6=0$, and $16+2a(a-4)+(8a-17)=x$ gives $Q_{13}=0$. Only $Q_{11}$ fails.

Both are verified exactly. The second uses up to 366 bits on input and 1,464 bits in the full graph. The mixture appends the first twenty conditioned examples to the two near solutions. These populations overlap deliberately.

### Conditional costs

Count one per loaded node, arithmetic node and zero check, with sharing per tuple. Evaluating every residual and testing each costs 164 units per tuple. The full polynomial alone costs 179. Printed uses the displayed equation order with early exits. Unit chooses an ordering minimizing the number of tested residuals, then pays the actual node costs. Shared optimizes those costs directly. Previous reuses the preceding population's shared order. A lazy evaluator replays each result and compares against direct integer substitution.

| Population | Tuples | All tests | Printed | Unit | Shared | Previous |
|---|---:|---:|---:|---:|---:|---:|
| Small box sample | 256 | 41,984 | 2,560 | 2,560 | 2,048 | — |
| First four solved | 256 | 41,984 | 15,616 | 4,096 | 2,117 | 2,408 |
| Thirteen solved | 2 | 328 | 182 | 56 | 56 | 205 |
| Mixture | 22 | 3,608 | 1,402 | 376 | 262 | 376 |

On the conditioned sample the shared order starts with $Q_8,Q_{10},Q_9$ and rejects 250, 5 and 1 of the remaining tuples. On the mixture it starts with $Q_8,Q_5,Q_{11}$ and rejects 18, 3 and 1. Zero tuples pass all fourteen in any population, so the number of distinct positive prime outputs is zero as well.

The optimal schedules use complete violation masks from calibration. Each dynamic program evaluates 114,688 transitions and stores $2^{14}$ subset states. This overhead and the cost of obtaining the masks are outside the execution columns. On these small populations the improvement in conditional execution cannot justify solving afresh for every batch. The previous order can even lose to the printed order. A useful next test would amortize planning over genuinely new tuples from one fixed distribution, price variable-width arithmetic, and compare to greedy rejection per additional node.

## 5. Recommendation for reuse

Keep the common Newton operations, ownership masks and cost-aware scheduling in the compiler toolkit. For polynomial search begin with universal-divisor rejection and marginal mask sizes. Price every extra statistic against direct bitset union. For the matrix compiler the analogous first comparison is the cheap incidence score against exact signed circuits. The coverage identity and the execution-cost recurrence transfer between tasks. Their predictive performance must be evaluated separately.
