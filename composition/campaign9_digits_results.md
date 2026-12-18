# Campaign IX · Which prime digit squares survive a change of base?

**18 December 2026** · [Main report and reproduction](campaign9.md) · [Proposal, pilot and poly_complex references](campaign9_digits.md) · [Isolation certificates](../artifacts/campaign9/isolation.json) · [Geometry](../artifacts/campaign9/geometry.json)

**Retain the geometry and stop the proposed ranking experiment.** On two fresh intervals, increasing numerical order certifies all nine isolated decimal primes within the smallest work budget. None of the four two-position policies finishes scoring by that point. On the geometry side, 4,226 directed changes of base preserve a prime diagonal *and its original square*. A further 1,448 preserve distance two while losing the square. Ordered substitutions carry information beyond endpoint distance.

## 1. Prospective test of decimal isolation

The [frozen program](nine/isolation.cpp) uses seven policies, two screens and six budgets. Its SHA-256 is `c808d5f424ed97c6d9aa10f7914a8d1e9aa782dbbb1d2e216ed0b18fdf1a828e`. There is no fitting stage. The [pilot's](campaign9_digits.md) prime labels, the new labels and their cross-interval neighbours supply no learned parameters. The full six-base analysis follows the ranking test and uses its results descriptively.

Supply every method with the same prime centres in $I=[2^{20},2^{21})$ and $II=[2^{21},2^{22})$. Check those centres by trial division and preload their certificates separately on each run. Keep ordinary numeral length fixed and forbid leading zero. A seven-digit decimal centre has $6\cdot9+8=62$ single edits and $\binom62 9^2+6\cdot9\cdot8=1,647$ pairs of edits on distinct positions. Neighbours may fall outside the interval.

Let $s(u)$ equal one when $n+u$ survives division by primes through $q$, first 31 and then 97. Use $s(0)=1$. No true neighbour labels enter the scores. Natural order does no ranking. Every ranked policy first minimizes the surviving single count. Ties use a decreasing secondary score and then increasing integer order.

| Policy | Secondary score |
|---|---|
| Count | None |
| Positions | Number of positions with no surviving replacement |
| Signed | Sum of $h(u,v)=1-s(u)-s(v)+s(u+v)$ |
| Power | Sum of $h(u,v)^2$ |
| Double | Number of surviving doubles |
| Diagonal | Number of surviving doubles with both singles blocked |

The signed statistic has a direct expression. With $a_i$ alternatives at position $i$ and $m_i$ surviving singles there,
$$
\sum h=1647-\sum_i(62-a_i)m_i+\sum s(u+v).
$$
Each single occurs once for every alternative on another axis. Thus even a successful aggregate signed score could be reproduced from positioned single counts and the direct double count. The [pilot's opposite-sign example](campaign9_digits.md#one-prime-six-geometries) concerns the information in an individual oriented square.

### What gets charged

For each policy, build a small-prime divisor table below $10^7$. At verification reconstruct the single edits, visit survivors first, then blocked points. A verified prime neighbour ends the search for that centre. Otherwise supply a proper divisor of **every** edit. Reuse earlier checks by integer address inside that policy and interval. A screen hit is checked by a division. A miss goes through trial division. An independent full sieve supplies the centre list and checks the answers, including those outside the interval. Its reference work is excluded.

One unit in the ledger is a sieve mark, modulus test, cache probe or fill, table read, chart operation, counted feature operation, merge comparison or emitted merge row. The [source](nine/isolation.cpp) charges 14 digit extractions and 62 edit constructions per chart, 62 reads and 69 accumulations for singles. Ranked methods construct a chart at scoring and again at verification. A double costs one read and three operations for addressing and accumulation, plus three for a signed contrast or four for the squared or diagonal score. Positions adds 14 operations. Verification also pays for the scan of candidate slots. This is a declared work model, with the same unit price for these operations. It omits such costs as allocation and loop control. [Timings](../artifacts/campaign9/isolation-seconds.json) give setup including centre checks, ranking and verification in seconds separately.

Budgets are 700, 1,200, 4,000, 8,000, 16,000 and 24,000 times the number of supplied centres. Count only completed decisions and fully certified successes. The table shows successes at 700. The last columns divide cumulative work by the entire centre count, rounded to the nearest unit.

| Interval | $q$ | Centres | Natural | Count | Positions | Each two-position policy | Natural through last hit | Natural through completion |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| I | 31 | 73,586 | 4 | 3 | 3 | 0 | 664 | 684 |
| I | 97 | 73,586 | 4 | 3 | 0 | 0 | 690 | 710 |
| II | 31 | 140,336 | 5 | 3 | 2 | 0 | 550 | 666 |
| II | 97 | 140,336 | 5 | 4 | 4 | 0 | 563 | 676 |

At 700, natural order finishes every centre except for the last 2,666 in interval I at 97. At 1,200 all three single-edit methods finish. Double needs over 7,200 units per centre just for setup and scoring. Signed needs over 12,100 and power and diagonal over 13,800. All methods finish by 16,000. The full boundary certificates agree on every policy and both screens.

* **I** contains 1,062,599, 1,282,529, 1,524,181 and 2,017,963.
* **II** contains 2,474,431, 2,690,201, 3,070,663, 3,085,553 and 3,326,489.

[Independent reconstruction](nine/isolation.py) checks these nine primes and stores the 558 neighbours with their least divisors. The tests also enumerate replacements directly on decimal strings. At $q=31$ the two full natural runs reuse 301,427 of 482,600 requested neighbour checks, including already certified centres. At 97 the counts are 267,649 of 379,621. The full runs for the other policies have the same counts within each panel. Changing the schedule changes when a certificate is needed. It leaves the final set of requested integers unchanged under this verifier.

The [prospective rule](campaign9_digits.md#suggested-ix-experiment) required beating the strongest direct method on both intervals after costs. Natural order attains the full yield already at the first budget. **Stop this ranking line.** The budgets cannot resolve ties below 700. The comparison covers these particular full-list scores and verifier, and makes no population claim from nine positives.

## 2. Full numerals, oriented faces and carries

Take the nine isolated centres after verification and the pilot centre 294001. Generate all independent substitutions in bases 2, 4, 8, 10, 12 and 16. Each pair uses real legal symbols, including in bases 10 and 12. For the ordered endpoints $(n,n+u,n+v,n+u+v)$ use exact prime indicators $f=(f_{00},f_{10},f_{01},f_{11})$ and the unnormalized four-point Walsh transform. Here a **return** means $f=(1,0,0,1)$, equivalently mixed coefficient $+2$. Reversing either choice negates precisely the coefficients involving that axis. Exchanging axes swaps the two individual coefficients. [The program](nine/geometry.py) checks all three operations on every square.

| Source base | Legal squares | Returns | Diagonal becomes an edge in another base | Returns preserving the full square in another base |
|---|---:|---:|---:|---:|
| 2 | 1,963 | 251 | 99 | 666 |
| 4 | 4,563 | 517 | 82 | 1,062 |
| 8 | 11,550 | 1,147 | 67 | 1,179 |
| 10 | 15,993 | 2,310 | 42 | 2 |
| 12 | 19,745 | 2,143 | 17 | 29 |
| 16 | 31,890 | 2,935 | 41 | 1,288 |
| **Total** | **85,704** | **9,303** | **348** | **4,226** |

The last two columns count directed transports to five other charts per source, so one square may contribute several times. Among $9,303\cdot5=46,515$ transports of returns, the diagonal has distance one in 348, two in 5,674 and greater than two in 31,700. The remaining 8,793 change numeral length and lie outside the fixed-length graph. For equal lengths the shortest path changes each differing position once.

A stronger test asks whether **the same four integers** are still a face. Both increments must be legal single substitutions from $n$ on distinct target positions. Sufficiency follows because substitutions on distinct positions commute. Necessity follows from the prescribed endpoints of the two edges. Equivalently, if $D_b(n)$ is the set of unordered pairs of legal increments at distinct positions, the shared faces are exactly $D_b(n)\cap D_c(n)$. This gives a symmetric test with different source denominators.

| Returns in both charts | 2 | 4 | 8 | 10 | 12 | 16 |
|---|---:|---:|---:|---:|---:|---:|
| 2 | 251 | 237 | 223 | 0 | 0 | 206 |
| 4 | 237 | 517 | 350 | 0 | 5 | 470 |
| 8 | 223 | 350 | 1,147 | 0 | 9 | 597 |
| 10 | 0 | 0 | 0 | 2,310 | 1 | 1 |
| 12 | 0 | 5 | 9 | 1 | 2,143 | 14 |
| 16 | 206 | 470 | 597 | 1 | 14 | 2,935 |

The tests check symmetry for every centre, also on the unlabelled faces. The diagonal counts the source chart once. The off-diagonal entries sum to 4,226. Thus 1,448 distance-two cases retain the distance but lose the actual intermediate vertices as independent substitutions.

### A path invariant and a counterexample for unsigned work

For an edge adding an integer $u$ in base $b$, use the ordinary digits of $|u|$ multiplied by its sign. With input digits $a_j$, output digits $a'_j$ and incoming carry $c_{j-1}$, the outgoing signed carry satisfies
$$
a_j+u_j+c_{j-1}=a'_j+b c_j,\qquad c_{-1}=0.
$$
Add this recurrence along either two-edge path. The endpoint digits and the two increment vectors agree. Induction on $j$ forces the same **sum of signed carries at every position**. This applies to any permutation of fixed increments with valid intermediate numerals under this convention. It need not survive a change of increment representation.

The check passes on $85,704\cdot6=514,224$ comparisons, including the source chart. Counting carry activity without signs gives unequal totals on 65,292, including 8,405 returns. For example, take the binary face
$$
294001,\quad294005,\quad293985,\quad293989.
$$
The increments are $+4,-16$ and the labels are $(1,0,0,1)$. In base 12 the first path has no carry. The other borrows at the units and carries back there. Both signed totals vanish. The diagonal is now a single change by $-12$. This is an explicit cost difference on two paths with equal signed data. Neither carry statistic requires the prime labels.

### Reading the evidence

[The compressed records](../artifacts/campaign9/geometry.json) store axes from the least significant digit up. Each alternative gives the new symbol, signed increment and least divisor of the single neighbour, with zero for prime. Iterate pairs of positions in lexicographic order, then their alternative lists in product order. Bit $i$ of `prime_bits` gives the double endpoint's prime indicator for zero-based face $i$. Together these reproduce the four integers, labels and signed transform. The signed bit mask on an edge sets bit $j$ for a carry out of position $j$, using a negative mask for borrowing. Each `carry_hash` hashes the sequence of six little-endian signed 32-bit words per comparison, in face order then target-base order. The words are target base, face index and four carry masks along the two paths. Zero counts may be absent from the maps.

To expand all 514,224 records into a new file, run the following at repository root.

~~~sh
out=$(mktemp -d)
python -B -m composition.nine.geometry "$out/faces.jsonl"
~~~

The fields are centre, source base, first position and replacement, second position and replacement, integer corners, labels, Walsh vector, target base, diagonal distance (zero for a length change), four carry masks, first path's unsigned activity minus the second's, and whether the same face survives.

## 3. Fixed prefixes and exact changed-position sets

Return to the 192 aligned blocks from the [pilot](campaign9_digits.md#one-transform-for-four-radices) with $N=4096$ suffixes each. For $b=2^k$, group the twelve bits into $d=12/k$ digits. Let $P_S$ sum squared Walsh coefficients over masks touching exactly the digit set $S$, aggregated across the blocks of one interval. For ordered prime pairs differing in exactly positions $R$, the count is
$$
C_R=\frac{1}{N}\sum_S P_S
  \prod_{i\in R}\begin{cases}b-1&i\notin S,\\-1&i\in S.\end{cases}
$$
An unchanged digit contributes one. A changed digit sums its character over all nonzero XOR differences, giving the displayed multiplier. Thus apply $\begin{pmatrix}1&1\\b-1&-1\end{pmatrix}$ once per digit to the support-indexed powers and divide by $N$. The empty set counts primes. Divide other entries by two for unordered pairs. Independent summation of the full inverse Walsh autocorrelation by the support of each difference agrees for every entry. Small tests enumerate pairs directly.

| Base | Single-position pairs in $[2^{18},2^{19})$ | In $[2^{19},2^{20})$ | Most frequent exact two-position set in each interval | Corresponding pair counts |
|---|---:|---:|---|---|
| 2 | 11,494 | 20,636 | $\{1,9\}$ then $\{4,10\}$ | 2,071 and 3,677 |
| 4 | 19,391 | 34,912 | $\{1,5\}$ in both | 15,413 and 27,450 |
| 8 | 32,123 | 57,542 | $\{1,3\}$ in both | 79,533 and 141,991 |
| 16 | 52,467 | 94,208 | $\{1,2\}$ in both | 357,164 and 640,598 |

The singleton sums recover the pilot. The higher-order entries count endpoint pairs regardless of the labels on intermediate vertices. The square analysis supplies those missing labels. Both calculations here start with known primes.
