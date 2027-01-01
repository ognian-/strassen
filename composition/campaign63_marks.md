# Seven readings under anonymous loss

[Forecast](campaign63_forecasts.md) · [Earlier theorem](campaign62_atc_loss.md) · [Generator](sixtythree/markcost.py) · [Ordered check](sixtythree/markcost.cpp) · [Census](../artifacts/campaign63/markcost.json) · [Lean](sixtythree/Marks.lean)

Fix $q=4,j=1,D=2$. Write $X,Y,Z=C_0,C_1,C_2$ in order. Additional marks give $C_{2+k}=2^{-k}Z$ for $k\ge0$. Allow honest direct sums, ordered reports, two unlabelled deletions and exact scalar recovery of all coordinates. The [open trace neighborhood](campaign62_atc_loss.md) justifies linear lower bounds. With freedom to use nine readings, three copies of each cost 18 in total and peak at 3. At the minimum **seven readings the least total is 27 and the least peak is 6**, simultaneously.

| Slot | Report | Dimension |
|---:|---|---:|
| 1 | $X+Z$ | 4 |
| 2 | $4X+Y$ | 6 |
| 3 | $Y$ | 2 |
| 4 | $2X+Z$ | 5 |
| 5 | $Y$ | 2 |
| 6 | $3X+Y$ | 5 |
| 7 | $Z$ | 3 |

The prediction that a higher mark was required fails. The upper construction even works unchanged for every $q,j$. Its optimality proof below concerns the specified $r=1/2$. Try each of the 21 alignments of five values, solve in three variables and discard inconsistencies. The [independent test](../test_composition63_marks.py) checks over the rationals that each pair of explanations gives the same input. It checks every surviving five for rank three, which also proves correction of one arbitrary wrong value when all seven positions are present. Two different inputs cannot agree on five positions. The anonymous model needs the stronger comparison between different alignments.

## Why a global calibration is compulsory

After deleting any one fixed position, compare the two linear maps erasing the first or the last of the remaining six. They both have rank three in dimension five. Their images intersect in a nonzero vector. Anonymous recovery forces the realizing inputs to coincide, so all six outputs on that input are equal. Normalize to one. Inconsistency of the seven equations $M u=\mathbf 1$ would be witnessed by at most four rows, taking a basis and one offending equation. Hence the same calibration serves all seven. This argument works at the minimum $2t+d-1$ with $d\ge1$ unknown deletions and no substitutions, by first retaining any $2t$ rows.

In particular the physical rows lie on an affine plane missing the origin. Any five must span. No point can occur four times, since any fifth row then gives rank at most two. At least four distinct points are needed, since among three types the two most frequent supply at least five.

## Finite lower certificate

1. A point has a cheapest realization by a multiset of mark dimensions. For a cost bound generate the partitions in increasing part order. Parts $k\ge4$ occur at most once, since two identical attenuated marks can be replaced more cheaply by the preceding mark. Scale the last coordinate by $2^{P-3}$ at cap $P$ to work with integers.
2. On any candidate plane take the cheapest point, the cheapest distinct second and the cheapest off their line. Denote the sorted costs by $a,b,c$. At least four purchases differ from the cheapest point, and at least three lie off the line. Thus every viable total is at least $3a+b+3c$. Even after removing its most expensive purchase the cost is at least $3a+b+2c$. These arguments apply also to cheaper points on the plane outside the proposed list. Since there is only one dimension-one mark and only two independent coordinates through dimension two, $a\ge1,b\ge2,c\ge3$. Consequently for a total of 26 it suffices to generate costs through 15. For peak five use total 35. The sorted triple loop encounters a minimum such basis before any other basis of the same plane. Normalize its normal to a primitive vector, then eliminate a coordinate with nonzero normal entry.
3. Enumerate ordered seven-tuples of remaining points within budget, up to reversal. Prune repetitions and five collinear points, including multiplicities. At peak five 50 planes give 282,096 tested lists. Through total 26 the 88 planes give 726,078. Both searches return zero viable panels.
4. For point coordinates $v_i$ on a plane any scalar report is an affine function. For two increasing five-subsets $I,J$ the collision equations have three columns $1,v_I-v_{I_0}$ for the difference between affine functions, and two nuisance columns $v_J-v_I$. The three columns must remain independent modulo the last two. The code eliminates one or two independent difference rows and tests all remaining order-three minors. Rank-zero differences are covered by the five-point test. This accounts for all 210 different alignments and all 21 identical ones. For the arithmetic bounds each projection has one coordinate at most 15 and the other at most 20,480. Pivots are bounded by 614,400. After elimination, the first column has magnitude at most three times that and the two others at most that bound times their coordinate bounds. The products in the first two columns fit signed 64 bits, with final expanded terms computed in signed 128 bits.

An unknown nonzero gain makes absolute recovery impossible even with more rows. Add a known nonzero pilot of the same gain at a separate protected address to remove this ambiguity. If even the pilot can disappear, one such purchase cannot suffice. Three identical leading unit pilots suffice even when the surviving pilot count is hidden. The first survivor is a pilot and the final five survivors are all data, which the panel decodes as a subsequence. Hence with a pilot prefix and the fewest slots the sharp price is 10 slots and total 30. Deleting only pilots requires three pilots and deleting only data requires the seven-report panel. At free length repeat each of the pilot and $X,Y,Z$ three times. Surviving positions 1,4,7,10 still identify the four blocks. This costs 21. Two losses require three touches of each coordinate, and if the only calibration allowed is a separate unit reading it too must occur three times. Thus 21 is sharp for this alphabet.

## Precision and the timing of the mark

With one named lost vertex on a tree of marks, root the tree at the lost vertex. An edge value is the alternating sum over the opposite component. If each surviving report has independent absolute error at most $\eta$, the sharp worst error in the vector of $C$ coordinates is $\eta$ times the size of the largest branch off the root. This is both a triangle bound and a lower bound from opposite alternating perturbations, since the surviving square map is invertible and small changes are realizable near zero. For a path with $t$ edges and loss at vertex $i$ this multiplier is $\max(i,t-i)$. For a star it is one for center loss, $t$ for leaf loss. Both have worst case $t$ if the erasure is adversarial. Under uniform loss the star averages $(1+t^2)/(t+1)$ and the path averages $\sum_{i=0}^t\max(i,t-i)/(t+1)$. Their peak dimensions are $t(t+1)/2$ for the star and $t+1$ for the alternating path when $t\ge2$. The [tridiagonal correction](campaign62_atc.md) can separately amplify error when the actual decision requires $h$.

## One global clock

Use only the global time characters in the [conditional realization](campaign62_atc.md). A phase at a place of norm $p^f$ is $z_p^f$ with $z_p=\exp(is\log p)$ and a **single** real $s$ for all places. The following restrictions do not rely on the global marking theorem once this clock is fixed.

* For a given rational prime take the gcd $d$ of the residue degrees. Form $w=\prod_v u_v^{a_v}$ for the requested phases, with $\sum a_v f_v=d$. There exists a common $z_p$ precisely when $u_v=w^{f_v/d}$ for every place. Any $d$th root of $w$ then works. This tests higher compatibility without choosing roots independently.
* Across rational primes exact realization requires the arithmetic progressions $(\arg w_p+2\pi\mathbb Z)/(d_p\log p)$ to intersect. In particular at norms 2 and 3 the tuple $(1,-1)$ is impossible by unique factorization. Two distinct primes fix at most one common time, by the same argument. An a priori upper bound on the time makes this a finite comparison.
* Approximate realization has **only** the within-prime constraints. For distinct primes the long-time mean of every nonconstant monomial in $\exp(is\log p)$ and their conjugates vanishes by integrating a single exponential with nonzero frequency $\log\prod p^{m_p}$. To see why this gives density, around a proposed tuple take the product of $((1+\cos(\theta-\theta_0))/2)^N$ in each coordinate. Its mean is the constant coefficient, at least $(2N+1)^{-k}$ in $k$ coordinates by the central binomial bound. If a box around the tuple were missed this mean would be exponentially small. Power maps are continuous, proving the assertion. Positive times suffice.

These claims separate time characters from compact factors and one fixed time from a collection of independently timed probes. They establish no global motivic or automorphic realization.

## What Lean checked

[Marks.lean](sixtythree/Marks.lean) treats the finite triangular transform as the two successive recurrences on a list, proving both compositions are identities over any field. For the hidden bound the kernel of $(x,y)\mapsto(Ax-By,Mx(0))$ vanishes for first and last deletions $A,B$ of the full map $M$. A common output forces $x=y$ and the remaining constant word vanishes at its first slot. Hence $2t\le L$ for one hidden deletion. The named lemma bounds rank by surviving dimension. The reductions from multiple losses, identifying the character Gram matrix with the recurrences, the tariffs and existence constructions remain written arguments. The [LVII kernel](lvii_pilot/gln/Chain.lean) concerns a different linear map. We use arithmetic Frobenius, bounded Weil multiplicities, inertia projection and indexing from $S_0$ as in [LXII](campaign62_atc.md), with no scalar dualization hidden in the recurrence.

Checked with Lean 4.34.1 and the existing LVII Mathlib environment. Run `lake env lean /absolute/path/to/composition/sixtythree/Marks.lean` from that Mathlib checkout or use its built library paths. The file prints its axiom dependencies. The inverses use propositional extensionality and quotient soundness. The two dimension results also use classical choice.
