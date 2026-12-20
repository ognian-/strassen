# Digit harmonics, joint errors and the price of forgetting an address

20 December 2026 · [Program](frontier_pilot.py) · [Evidence](../artifacts/campaign22/frontier_pilot.json) · [Tests](../test_frontier_pilot.py) · [December papers](campaign22_research.md) · [Scope](campaign22_plan.md)

**One frequency per axis suffices on the previously frozen panels. Changing the legal routes breaks this rule. Even all frequencies through degree two can fail on full observation charts.** Separately, a shared Fox H clock exposes a nonrectangular direction optimum that every deterministic geometric cutoff misses. These are assessment results for selecting experiments. Campaign XXII remains to be run.

## 1. The minimum positive distance occurs on an insertion edge

Let $E$ be an arbitrary vector of observations on subsets of a finite label set $D$, with $N=2^{|D|}$. In the pilot the entries are errors in algebraic set-union cardinality. A state after insertions $m$ answers every future $S$ by $H_m(S)=E(m\cup S)$. Write $L(m)$ for the set of essential variables of this function. For a finite vector of integer observations set
$$
 W_m(T)=\sum_{S\subseteq D}(-1)^{|S\cap T|} H_m(S).
$$

**Exact state.** By invertibility over the rationals, $L(m)$ is the union of the supports $T$ of all nonzero modes over all components. A bit outside $L(m)$ can be changed anywhere without effect. If $L(m)=L(n)$, every bit of $n$ is inessential to $H_m$ and conversely. Both therefore equal $H_{m\cup n}$. The converse is immediate. This gives another derivation of the [XXI minimum insertion state](campaign21.md#i-one-union-decoder-for-a-menu-of-changes). Clearing labels changes the problem.

The unnormalized update on inserting $i$ is zero for $i\in T$ and otherwise $W_m(T)-W_m(T\cup\{i\})$. Pair the two futures differing at $i$ to see this. Classifying states from low orders does not supply an update of those coefficients by truncation. For fast detection of the singleton at $i\notin m$, use $2^{|m|}(Z(m)-2Z(m\cup\{i\}))$ with $Z(m)=\sum_{S\supseteq m}E(S)$.

**Distance lemma.** Give two tables distance equal to the number of futures on which *any* component differs, divided by $N$. This is the normalized rank of the vertical stack of the diagonal differences, one diagonal per component. It also equals the squared distance between the coordinate flags of the graphs of the two tables up to a fixed normalization. Indeed, put a unit step on the span of $(S,H_m(S))$ basis vectors in a space of dimension $N|\operatorname{im}E|$. The squared distance of these $0,1$ flags is $2d/|\operatorname{im}E|$ by the pair law of [§2 of the reading note](campaign22_research.md).

For nonconstant $E$, the minimum positive distance between any two states is
$$
 \min_{m,\ i\in L(m)} d(H_m,H_{m\cup\{i\}}).
$$
Take unequal states, swap them if needed and choose $i\in L(m)\setminus L(n)$. Pair futures on bit $i$. Wherever the two $H_m$ answers differ, $H_n$ is constant on the pair, hence disagrees at least once. The insertion edge at $m$ disagrees exactly once on such a pair and nowhere else. This proves both inequalities. The proof uses idempotent insertions and uniform future weights.

Compute all numerators with superset sums of $1_{E(S)\ne E(S\cup\{i\})}$, multiplied by $2^{|m|}$. This gives a second decoder independent of Walsh and Boolean polynomial inversion. Fewer than half the minimum distance in corrupted futures guarantees a unique nearest state by the triangle inequality. If two states attain the minimum, $r$ independent uniform probes miss that particular pair with probability $(1-d_{\min})^r$. Repeating the same probe has miss probability $1-d_{\min}$. This precisely distinguishes repetition with new resources from reuse. The tests enumerate every Boolean function on three labels and every pair of residual tables.

## 2. Two different ways to change digit geometry

For rows of the signed carry observations on $w$ independent loops, let $K_k(A)$ consist of parity vectors that admit **one** lift annihilating the rows of all charts in $A$ modulo $2^k$. For each $A$ subtract the cardinality of $K_k(A)$ from that of $\bigcap_{i\in A}K_k(\{i\})$. Call this gap $g(A)$. Our signed table is
$$
 E(m)=\sum_{A\subseteq m}(-1)^{|A|}g(A).
$$
This fixes the sign convention regardless of which union is subtracted. All parity counts are exact powers of two before subtraction. Use [XII's elimination](twelve/union.py) on actual rows.

**Fixed geometry.** Reacquire the [XV clients](../artifacts/campaign15/union.json) and [XXI options](twentyone/union.py). In each of 240 clients the eight slot names stay put. Four choices of last chart and two depths form the vector observation. Reproduce the original scalar tables and both archived state counts before testing spectra. Counts below sum the number of classes within each panel, including one for each constant panel.

| Geometry and observer | Panels | Nonconstant | States | Singleton support misses a live bit in this many panels | Least positive distance across panels |
|---|---:|---:|---:|---:|---:|
| Fixed, original client | 240 | 86 | 3,951 | 0 | 1/256 |
| Fixed, joint menu | 240 | 174 | 9,618 | 0 | 2/256 |
| Rebuilt, mod 4 | 640 | 140 | 2,068 | 11 | 1/64 |
| Rebuilt, mod 8 | 640 | 149 | 2,145 | 11 | 1/64 |

**Rebuilt geometry.** Start from the 7,944 distinct [IX legal return squares](campaign9_digits_results.md). For each of ten centres and each of 64 source masks keep a square if a selected source chart realizes all four vertices. Keep only the routes incident to these faces, per [XI](eleven/digits.py). At each endpoint use the least route in each component against the first representative. Then vary a second mask independently over the six observation bases $(2,4,8,10,12,16)$, low bit first. These are the surviving graph and digit-face relations, before extra Work2 markings.

In both rebuilt censuses degree at most two recovers $L(m)$ on every mask. At either depth 50 starting masks miss at least one essential bit with singleton support. On five panels even the current answer, mean and all **signed** singleton values together fail to classify the states. Keeping current answer and total squared Walsh coefficients by degree fails on 128 of the 140 nonconstant panels at depth two and 137 of 149 at depth three. A missing bit in a support and a collision between complete observation vectors are different tests. The census is descriptive and uses no prime predictor.

### A ten-loop witness with a direct lift check

At 1,282,529 use source bases 10 and 16, mask 40. At depth two the only nonzero entries are $E(25)=-1$ and $E(30)=E(31)=1$. For $m=9,17$ the current answer and the constant coefficient vanish. Both singleton vectors are $-8$ at the positions for bases 4 and 8 and zero elsewhere. The mixed coefficient at mask 18 is 8 versus 0. Inserting mask 16, base 12, gives $-1$ versus 0. Interchanging the slots for bases 10 and 12 takes one residual table to the other, so even the entire list of powers by order loses the distinction. The [test](../test_frontier_pilot.py) recomputes carries along both routes and enumerates all $4^{10}$ lifts without row elimination.

### A degree-three obstruction on sixteen complete charts

Use the original 37 loops at the same centre. The following **observation** bases were selected for their block structure. The original six source bases formed the loops. They are outside this sixteen-slot menu.

| Block | A | B | C | D |
|---|---:|---:|---:|---:|
| 0 | 898 | 7047 | 904 | 922 |
| 1 | 1037 | 7282 | 1291 | 1071 |
| 2 | 1038 | 19419 | 1288 | 1068 |
| 3 | 1124 | 7215 | 1127 | 1136 |

Each chart has exactly one nonzero row. In every block $D=A+2B\bmod4$, and $G=(C-A-B)/2$ is integral. The twelve rows $A,B,G$ are independent modulo two. A unit minor therefore gives twelve independent coordinates over $\mathbb Z/4$ with 25 unused coordinates. On one block the rows become $(100),(010),(112),(120)$ in digit notation. Enumerating its 64 lifts gives the alternating parity counts including the empty term.

| Insertions | Separate lifts | Common lift |
|---|---:|---:|
| ABC | 0 | 1 |
| ABCD | 0 | −1 |

Each column multiplies separately on direct sums. The difference is taken **after** multiplication. With ABC already inserted in each block, the error is $-2^{25}\prod_{i=0}^3(1-2d_i)$ where $d_i$ records insertion of the fourth slot. Preinsert one of these four slots. The only remaining Walsh coefficient has degree three. The full replay computes all 65,536 subset errors and both transforms from the original rows.

| Initial mask | Current answer | Sole nonzero mode | Coefficient | After inserting `0x8` |
|---|---:|---|---:|---:|
| `0x777f` | $2^{25}$ | `0x8880` | $2^{41}$ | $2^{25}$ |
| `0x77f7` | $2^{25}$ | `0x8808` | $2^{41}$ | $-2^{25}$ |

Thus **all** coefficients through degree two agree. The addressed rows $(2,15),(5,7),(10,4),(3,9)$ at 3,070,663 give a second one-block realization with zero-based nonzero-row indices. Independent labelled direct sums of $q$ such blocks give arbitrarily high necessary order $q-1$ for these two histories. That extension uses separately addressable copies. The table above proves the finite result for a single real complex.

## 3. Deleting a proof address

At 3,085,553 keep [XXI's missing-literal cases for functional 20](twentyone/rdic.py) after two deletions. The observation is Boolean membership. The state is the family of still-available minimal proofs. Delete an address by removing proofs that contain it. An absent address does nothing. Completeness persists because all future row sets are subsets. If two families differ on proof $P$, delete everything outside $P$. No different minimal proof can be contained in $P$. This distinguishes the two, proving minimality. Insertions or changes to the functional need a separate analysis.

| Depth | Initial positive cases | Minimal proofs in archive | Distinct initial classes by lookahead starting at zero | Reachable states including failure | Losses on one more deletion |
|---|---:|---:|---|---:|---:|
| 2 | 276 | 4 | 1, 3, 8, 12 | 16 | 1,384 |
| 3 | 796 | 44 | 1, 9, 36, 88, 124 | 946 | 5,032 |

The pilot closes the family under all singleton deletions, then refines current truth by the ordered list of successor classes. A case loses exactly when the deleted address lies in every surviving proof. Count case–address incidences with multiplicities. At depth three each of $(2,15),(2,16),(10,4)$ kills all 796 cases, each of $(12,3),(48,1)$ kills 536, three others kill 520 each and two kill six each. The report uses only the archived families for these counts. Direct checks on fresh combinations of available rows, restorations and proof acquisition costs remain in scope.

## 4. A shared clock changes which direction ideal wins

Use [XXI's cell polynomial](campaign21_math.md#g-equal-nullities-and-a-three-position-obstruction). For an ideal $I$ sum its polynomials into $P_I$. Demand is $P_I(1)$. A fixed hard allowance $b$ gives cumulative coefficient capacity through $b$. With a random global allowance whose tail at $j$ is $q^j$, expected capacity is $P_I(q)$. Compare **demand divided by expected capacity** throughout this section. It differs from both the expectation of the hard price and the cost of guaranteeing every realization.

### A product rule

For $0<q\le1$ the largest demand/capacity ratio over nonempty lower ideals is attained by a box. For each free coordinate the two factors are $F=1+(r-1)q+(c-r)q^2$ and $G=kq$. Fix all other bits. Every section of the ideal is empty, the first cell, or both. Thus one can replace the demand factor in the sum by the capacity factor times
$$
 M_i=\max\{c/F,\ (c+k)/(F+G)\}.
$$
The other factors are nonnegative and fixed in this section. Repeat coordinate by coordinate. Equality holds on the product of the maximizing prefixes, with the background ratio as a common multiplier. The same proof works with independent draws in each coordinate using their expected local capacities.

For one fixed $q$ the full prefix wins exactly when $F-cq=(1-q)(1-(c-r)q)\ge0$. Every free nullity is one on XXI's named 13- and 15-copy witnesses. The full box wins pointwise, hence also for every common positive mixture with positive finite capacities by integrating the cross-multiplied inequalities. Yet at hard $b=n$ both examples require three wire states against a box bound of two. A scalar averaged ratio can miss the whole hard obstruction.

### The original XI clock breaks the product rule in another type

Choose two copies of the valid shape $(6,6,6,6,4,1)$ of type $(28,24,1)$. Write $F=1+23q+4q^2$, $G=q$. The union of the two one-arm boxes has polynomial $F^2+2FG$ by **subtracting their intersection** $F^2$. All five nonempty ideals are covered below, with the two symmetric boxes sharing a row.

Use [XI's actual positive clock](campaign11_rdic_fox.md) with $u=1$, $t=28381/1000$ and $q=\exp(-tT_1)$. Replace $q^j$ by $L_1(jt)$ once for the whole polynomial. The search for $t$ was targeted. These outward rational intervals certify the selected value.

| Polynomial | Enclosure of demand / expected capacity | Ceiling |
|---|---:|---:|
| $F^2$ | [11.999633, 11.999636] | 12 |
| $F(F+G)$ | [11.999887, 11.999890] | 12 |
| $(F+G)^2$ | [11.999965, 11.999968] | 12 |
| $F^2+2FG$ | [12.000123, 12.000127] | **13** |

An independent rational control uses $q=1/8,1/2$ with probabilities $720/901,181/901$. In the table order $901(16\,\mathbb E P_I(q)-P_I(1))$ is $17,7,0,-3$. Every deterministic component has a box maximizer. A single shared draw couples the factors. One cannot maximize separately before taking the expectation.

**Certificate for the integral.** Set $A=3jt/4$, $j=1,\ldots,4$. Integrating XI's logarithmic kernel by parts with primitive $1-e^{-x}$ gives
$$
 -\log L_1(jt)=\int_0^\infty \frac{1-e^{-x}}x\,\frac A{x^2+A}\,dx .
$$
The boundary products vanish. On $[0,20]$ the first factor is $\int_0^1e^{-sx}ds$, so each derivative through order four has magnitude at most one. For the second use $\int_0^\infty e^{-v}\cos(xv/\sqrt A)\,dv$. Its $k$th derivative is bounded by $k!/4^k$ since $\sqrt A>4$. Leibniz gives a fourth derivative bound below four for the product. Composite Simpson at spacing $h=1/100$ integrates the cubic at each pair's midpoint exactly. The remainder is at most $4h^4/24$ both under averaging and under the normalized positive rule. Thus the total error is at most $40\cdot4h^4/24<10^{-7}$.

Beyond 20 bound the first numerator between $1-e^{-20}$ and 1. The remaining integral is $\tfrac12\log(1+A/400)$, enclosed between the partial sums through terms 16 and 17. The program encloses $e^{-h}$ with Taylor degrees 9 and 10, propagates integer lower and upper bounds in units of $10^{-18}$, and rounds each integrand outwards. Taylor degrees 39 and 40 enclose the final exponential. Round the moments out to $10^{-9}$ and the ratios to $10^{-6}$. The test uses the endpoints, with no floating-point comparison at the threshold.

## 5. Smaller prices and the value of resetting a current

Here is a further proof proposal for [XXI's signed current](campaign21_math.md#j-adaptive-probes-of-a-signed-current-coefficient). It uses the packing question suggested by [the new papers](campaign22_research.md) in a discrete setting. It does not invoke their theorem about flags.

For $m\ge2$ choose $m$ positive integer weights at most $N=64m^3$ so no two distinct positive differences between labelled pairs are equal up to a power of $3/2$. Such weights exist. In $[1,N]$ orient any bad pair of distinct intervals with lengths $2^h q,3^h q$, $h\ge0$, $q\ge1$ integral. There are at most $\sum_{h\ge0} N/3^h=3N/2$ possible length pairs. Two starts give at most $3N^3/2$ bad pairs on four endpoints. Choosing which endpoints coincide and the common point gives at most $6N^2$ on three endpoints. Select points independently with probability $2m/N$. Expected size minus expected surviving bad pairs is at least
$$
 2m-(24m^4+48m^3)/N>m.
$$
Delete one endpoint from each surviving bad pair, then retain any $m$ points. Conditional expectations can fix the include/exclude choices one at a time. At full support distinct differences already require span at least $\binom m2$.

Now the nonzero initial value $(w_i-w_j)2^{k-2}3^{m-k}$ determines the ordered pair and support size. This achieves the same identification as powers of five with $O(\log m)$ bits per input weight. The returned value can still have linearly many bits.

A right attachment block $S$ multiplies the value by $(2/3)^{|S\setminus D|}$ where $D$ is the support before that block. On a single evolving copy only the first appearance of a label gives information. With a known pair and one unknown missing label, testing two still-possible candidates together merges those alternatives forever if either one is missing. Thus adaptive block probes still need $m-3$ in the worst case for $m\ge4$. For a fixed schedule, two labels of the same first appearance, including never seen, can be exchanged while keeping a disjoint initial pair fixed. At least $m-1$ blocks are required. Singletons attain both bounds. Independent resets allow binary search on this one-missing-label family. The general reset problem and the cost of all attachments are open experiments.

## Reproduction and record layout

From the repository root with Python 3.11 or later, using only existing archives and local modules, run

```sh
python -B -m composition.frontier_pilot > /tmp/strassen-frontier.json
cmp /tmp/strassen-frontier.json artifacts/campaign22/frontier_pilot.json
python -B -m unittest -v test_frontier_pilot
```

In `fixed` each row gives client index, original summary and joint summary. In `changed.records` each row gives centre, source mask, number of loops and summaries for depths two and three. A summary contains the class count, maximum order needed to cover live bits, minimum positive edge numerator (null for constant), and masks with missed singleton support. Rebuilt summaries append two collision flags for signed singles plus mean and for power by order, both with current output. `block`, `large`, `rdic`, `directions` and `clock` carry the other finite controls. The general deductions in §§1, 3–5 are arguments in this note, separate from the finite checks.
