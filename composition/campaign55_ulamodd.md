# Reversing ten occupied and empty slots

[LV plan](campaign55_plan.md) · [Frozen tests](fiftyfive/ulam_plan.md) · [Late-bit prediction](campaign55_ulamsplit_plan.md) · [Six slots](campaign55_ulam.md)

**Ordinary digits miss a direction at every bit depth that the fifth shortcut step after splitting can supply.** This statement concerns the support of a reflected population. At ten sites, four independent differences can survive every four-site marginal and every cyclic shortcut offset. Primes supply all four in each fresh band. A single binary digit along **any** arithmetic progression can supply at most three, even allowing mixtures of starts, steps and bit positions. The shortcut marks reach all four on the same integer addresses. This distinction survives shifting the centre.

## A physical witness

Take radius $r$ divisible by five, step $h=4r/5$, and centre 1. For the start $j$ put a mark in slot $i$ if $(2r-1)^2+j+ih$ is prime. Each of the following six records has five marks. Include all ten choices of starting slot for each record, retaining the orientation.

| First population $(r,j)$ | Slots | Second population $(r,j)$ | Slots |
|---|---|---|---|
| 2050, 562 | 13679 | 2070, 1506 | 12579 |
| 2055, 438 | 01368 | 2050, 1548 | 03568 |
| 2060, 1480 | 01467 | 2055, 1356 | 03469 |

Each population has thirty records. The two sides agree on how often **each of the 210 four-subsets** is contained in the marks. They also agree on each of ten total affine offsets after transporting the masks to the positive parity representatives for the shortcut map. Yet the number hitting at least one of slots **24689** is 29 on the left and 30 on the right. Only the exact set 01357 misses. The sum of products of the occupied slot numbers is smaller by 8 on the left. This is the shortest possible nonzero reflection-odd example with equal four-point marginals in units of single full orbits.

## Why all cyclic shortcut offsets fail

For a length $n$ word with $w$ marked sites $j_1<\cdots<j_w$, the shortcut uses $T(z)=z/2$ on the even branch and $(3z+1)/2$ on the odd branch. Its affine offset after $n$ steps is
\[
  2^n T^n(z)-3^w z=\sum_{a=1}^w 2^{j_a}3^{w-a}.
\]
The computation checks this formula by running the positive representatives $1,\ldots,2^n$. This transport of a whole word to one starting value differs from taking one parity at each spatial address.

**For every length and weight, the sum of offsets over the $n$ starts is unchanged by reversal.** To see it fix a position $u$ in the linear reading. Each marked site occupies it once. Its exponent of 3 counts marks among the next $n-1-u$ slots. For each threshold $d$ between 1 and $w-1$, the number of such exponents at least $d$ counts strings of $d$ consecutive cyclic gaps whose total length is at most $n-1-u$. Reversing the circle bijects these strings. Thus the whole exponent distribution at that position survives reversal. Summing with weights $2^u$ proves the assertion. Repetitions within an orbit multiply both sides by the same stabilizer size. In fact **any** additive reading depending only on the position and the number of following marks has this defect.

## Classifying the odd lattice

For $n=2m$ use the weight-$m$ subsets $S$. Write $D_{R,S}=1_{R\subset S}$ for $|R|=m-1$. Differences in its kernel vanish at all smaller orders by summing over extensions. A cyclically invariant, reflection-odd integral vector is a combination of $H_i$, with $+1$ on an orbit and $-1$ on its distinct reflected orbit. Choose the lexicographically earlier representative first and sort the pairs. The required lattice is $H\ker_{\mathbb Z}(DH)$.

| Slots | Cyclic classes | Odd pairs | Nonzero Smith entries of $DH$ | Remaining rank | Smith entries of planar tests on what remains |
|---:|---:|---:|---|---:|---|
| 6 | 4 | 1 | none | 1 | 6 |
| 8 | 10 | 2 | 1, 2 | 0 | none |
| 10 | 26 | 10 | 1, 1, 1, 1, 2, 2 | 4 | 6, 6, 12, 60 |

The six-slot convention orders the two signs opposite to the [diameter polynomial](campaign55_ulam.md#a-third-ring-discovery). At ten slots the positive representatives, in order from $i=0$, are

    01235  01236  01245  01246  01247  01256  01346  01357  01358  01367

Each of the twenty orbits here has full period. A basis of $\ker_{\mathbb Z}(DH)$ is
\[
 e_7-e_8-e_9,\quad e_0-e_3-e_5,\quad
 e_3-e_4-e_5-e_6-e_8+e_9,\quad
 e_0-e_1-e_2+e_5-e_7-e_8 .
\]
Call its column matrix $K$. Multiplication by $DH$ gives zero. Rows $0,1,3,7$ give a unit determinant. Together with the rank this proves saturation. A vector costing at most six orbits on one side has each of these four entries in $[-6,6]$, so checking that box exhausts the possibilities. Up to sign there are two vectors of cost three, six of cost six and none at other costs through six. The two shortest span rank two. The witness above is the first column.

There is also a formula at **any size**. Let $F_j(g)=[x^j]\prod_C(1+x^{|C|})$ over cycles of a dihedral permutation on $2m$ slots, and $\chi(g)$ be $+1$ on rotations and $-1$ on reflections. Then
\[
 \operatorname{rank}\ker(DH)=\frac{1}{4m}\sum_g \chi(g)(F_m(g)-F_{m-1}(g)).
\]
Indeed on level $r$ the Boolean up and down operators satisfy $DU-UD=(2m-2r)I$ by counting one-step extensions and deletions. Since $U$ is the transpose of $D$, taking the inner product on level $m-1$ proves injectivity there of $U$. Hence $D$ from level $m$ is onto over the rationals. Taking the trace of the signed dihedral average on its kernel gives the formula. For $m=3,\ldots,8$ the ranks are $1,0,4,2,22,30$.

### Returning the obstruction to other observations

* On a **signed walk**, replace each occupancy $x_i$ by $2x_i-1$. All products of fewer than five step signs have identical sums on the two witnesses, even with arbitrary lags and cyclic pooling. The product at 01357 changes by $2^5$ since every lower term cancels. Its cyclic sum changes by $10\cdot2^5$. Conversely these lag products convert back to exact occupancy differences by dividing by $2^5$.
* On **unions** the four complements 46789, 45789, 35789, 24689 read the negatives of rows $0,1,3,7$ on the difference. Their unit minor recovers all four integer coordinates. Fewer scalar linear readings cannot achieve rank four. Every union on fewer than five slots is blind by inclusion–exclusion.
* For **planar matchings** use $\prod_{(a,b)}(x_a-x_b)$, $a<b$, on each mask. The 42 noncrossing diagrams give the last column of the table by applying the coefficient rows to $HK$. They separate all four directions over the rationals. Their common divisibility destroys the entire reading modulo 2 or 3. Multiplication by 60 is the least uniform price for integer linear recovery of the four coordinates after these tests, by Smith reduction. Conversely the four unions avoid this price on the odd kernel. These are difference tests on the specified subspace, without claiming to reconstruct unrelated populations.
* A **line** with the same labels retains the ambiguity and the product test. The product at slot values $0,\ldots,9$ reads $(-8,-756,36,-552)$ on the four columns. Replacing those values by $a+ih$ multiplies the responses by $h^5$ because the lower terms vanish. This statement transports a fixed coefficient table. Different physical groups can have different $a,h$.

## What actually occurs

Use all starts on qualifying radii in $2048$–$2303$ and $3072$–$3327$. Count every mask before selecting the middle weight. For each paired orbit record the counts on the two sides. Their difference vector $v$ gives the odd signal. The following last column reports $v^\top K$, a set of test values, without interpreting them as coordinates.

| Sites | Weight-$m$ prime records by band | Test values by band |
|---:|---|---|
| 6 | 3374, 4370 | $0$ and $-5$ |
| 8 | 793, 1017 | No surviving kernel. Raw odd differences $(-5,7)$ and $(13,5)$ |
| 10 | 200, 256 | $(8,-4,-17,-7)$ and $(0,-6,9,-11)$ |

Each ten-slot prime population contains both orientations of every active orbit pair. Each basis witness can therefore be selected from actual records. A zero test value, as on the second band's first column, can coexist with both sides of the short witness. The two centres give identical prime histograms. Incrementing the centre shifts the start by one and exchanges two all-even boundary records. Physical reversal from the same first label reverses each group's slots up to rotation and permutes starts. It negates every odd test. Reversing marks alone at fixed slots also negates them. Transporting both the label of the test and the marks preserves the result. The driver checks these identities for every population. No asymptotic preference follows.

## A permanent obstruction for digits

An ordinary bit on an arithmetic progression has the form $1_{\{\beta+j\alpha\}\ge1/2}$ with fractional part in $[0,1)$. For any real $\alpha$ the possible words can be found by testing each start $\beta=-j\alpha$ or $1/2-j\alpha$ modulo one. On each interval the word is constant and right-continuous. Their circular order changes only at $\alpha=l/(2d)$ for $1\le d\le9$. Testing these slopes and one midpoint between each adjacent pair gives an exhaustive rational certificate, including ties. Even allowing **all** real slopes and intercepts yields only 21 cyclic classes of weight five. Among odd pairs only pair 3 is missing. In particular no cyclic shift of 01246 or its reflection 01268 occurs. This forces row 3 of $K$ to vanish on any supported ambiguity and leaves rank at most three. More generally the same arrangement gives $O(n^3)$ possible words of length $n$ before cyclic pooling, since there are $O(n^2)$ slopes to check and at most $2n$ starts per slope.

The shortcut has a different support. For $q=v_2(h)$ the first $q$ shortcut parities coincide at all ten sites. At step $q$ the values form an arithmetic progression with odd step $3^t h/2^q$, where $t$ counts common odd steps. The first splitting bit alternates. At step $q+s$ it suffices to enumerate all first values and odd steps modulo $2^{s+1}$ and take $s$ further shortcuts. Ordinary bits use the analogous shifted progression with odd step $h/2^q$. Intersecting the orbit pairs that occur with the rows of $K$ gives the following ranks. To compute each entry, subtract from four the rank of the rows of $K$ missing either orientation.

| Offset $s$ from split | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Digit | 0 | 0 | 0 | 0 | 2 | 3 | 3 |
| Shortcut | 0 | 0 | 0 | 0 | 1 | 4 | 4 |

The ideal enumeration gives upper bounds. **Each band and each centre realizes the ranks in the table separately.** The third binary digit and the third parity bit are either constant or alternating within each group. Later bits can have nonzero signed counts even at supported rank zero. For instance at $s=1$ the first-band centre-1 digit imbalance in pair 9 is 502, versus 43 for shortcut. An imbalance can already be determined by lower marginals.

At radius 2050, centre 1, $h=1640$ and $q=3$. The shortcut after eight steps gives slots **04568** at start 471, a rotation of 01246, and **01268** at start 209. Thus there are legal representatives of both orientations of the exact pair forbidden to ordinary digits. These are also a reverse test from the missing direction to the integer dynamics. The rank bounds for $s<5$ are exhaustive, so five is the first single later offset permitting rank four in this comparison. At $s=5$ there are 25 cyclic classes for shortcut and at $s=6$ all 26. The [late-bit tests](campaign55_ulamsplit_plan.md) were frozen after the ideal enumeration and before reading those physical positions.

## Evidence and limits

[Odd matrices and full census](../artifacts/campaign55/ulamodd.json) · [Circular cuts and late witnesses](../artifacts/campaign55/ulamsplit.json) · [Odd panel](fiftyfive/ulamodd.py) · [Split panel](fiftyfive/ulamsplit.py) · [Independent checks](../test_composition55_ulamodd.py). The tests replay every late example from its physical labels, compare the arrangement with a separate dyadic grid, and check the two thirty-record populations directly. The short witnesses use cyclic pooling. They make no assertion about single anchored records, arbitrary reordering, or general integer trajectories.

An open reverse test is to classify the missing orbit pairs at twelve and fourteen sites by the circular cuts, then predict the least later shortcut bit realizing the full odd rank. A physical deficit relative to the residue upper bound would disprove automatic transfer from ideal progressions. A failure at all later bits would call for a dynamical obstruction in addition to the affine one.
