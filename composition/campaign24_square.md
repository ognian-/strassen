# Three CZ copies cannot supply diagonal dimensions four and five

**Follow-up.** [Campaign XXIV](campaign24_extraction.md) now attains the three-copy upper bound of 16 and determines all maximal pairs. The table below records the starting bounds of the pilot.

20 December 2026 · [Assessment](campaign24_eto.md) · [XXIV scope](campaign24_plan.md) · [Program](eto_pilot.py) · [Evidence](../artifacts/campaign24/eto_pilot.json) · [Independent checks](../test_eto_pilot.py)

**The answer to the exact three-copy question on page 58 of [Eto's preprint][p58] is negative.** The proof below applies to arbitrary rational linear maps at the four original sites. Its key step is that equality in the dimension bound forces those maps to act by grouping on the surviving addresses. The balanced exclusion has a short proof without enumeration. I give an extra finite exclusion at dimensions three and six, and a four-copy bound. These are deductions in this project, open to independent review.

| Number of copies | Attained product | Upper bound from the dimension sum | Upper bound here |
|---|---:|---:|---:|
| 3 | 12 | 20 | **16** |
| 4 | 44, from [Eto, Remark C.10][p60] | 72 | **64** |

The upper bounds are for exact, unassisted restrictions over $\mathbb Q$. No claim of optimality is made for either product shown as attained. In particular these bounds neither determine an asymptotic extraction rate nor change the maximal square value in [Theorem 7.8][p33].

## Equality forces grouping

For an invertible $N\times N$ coefficient matrix $C$, take
$$
T_C=\sum_{x,y} C_{xy}\,e_x\otimes e_x\otimes e_y\otimes e_y,\qquad
X_{r,s}=\sum_{i=1}^r\sum_{j=1}^s e_i\otimes e_i\otimes e_j\otimes e_j.
$$
Write $P_x=(Ae_x)(A'e_x)^t$, $Q_y=(Be_y)(B'e_y)^t$ for the outer products made by any four maps, and $P,Q$ for the matrices with their vectorizations as columns. A restriction to $X_{r,s}$ requires
$$
PCQ^t=\operatorname{vec}(I_r)\operatorname{vec}(I_s)^t.
$$
As in [Eto, Proposition C.3][p57], the column spans contain the respective identities. A basis of rank-one columns spanning a rank-$r$ identity must have at least $r$ members. Sylvester's rank inequality therefore gives
$$
r+s\le \operatorname{rank}P+\operatorname{rank}Q\le N+1.
$$

**Rigidity at the boundary.** If $r+s=N+1$, both ranks are minimal. Choose $r$ independent columns on the first side, viewed as matrices $u_i v_i^t$. Write $I_r=\sum_i d_i u_i v_i^t$. All $d_i$ are nonzero and both lists of vectors are bases. In the corresponding left and right bases the span is diagonal. Its only nonzero rank-one matrices are multiples of individual basis elements. Normalizing the basis to $d_i u_i v_i^t$ makes the identity the sum of those elements. Apply the same argument to the other side. Thus there are disjoint nonempty row supports $A_i$, disjoint nonempty column supports $B_j$ and nonzero rational weights on the retained indices with
$$
\tag{1}
\sum_{x\in A_i,\ y\in B_j} p_x C_{xy} q_y=1\qquad\text{for all }i,j.
$$
Zero columns of $P,Q$ are discarded. Conversely these equations supply the four maps by sending the two copies of each index to its group, weighting one copy. This is the construction of [Lemma C.2][p57]. The necessity just proved is specific to the tight boundary. With slack, assuming both sides grouped could discard a valid solution.

For the CZ tensor $T_{-1}$ the coefficient at $(x,y)$ in $n$ copies is $(-1)^{\#\{i:x_i=y_i=0\}}$. Complementing both words gives the Walsh matrix $H_{xy}=(-1)^{x\cdot y}$ with $N=2^n$. Row and column signs are absorbed in the weights in (1). The dot product here is binary and the weights and rank calculations are rational.

## The balanced pair is impossible

**Claim.** For any real Hadamard matrix of signs of order $N=2r$ with $r\ge4$, (1) is impossible for $(r,r+1)$ even with real weights. This immediately rules out $(4,5)$ and its transpose at three CZ copies.

At least two of the $r+1$ column groups are singletons. Make their columns the all-ones vector and a balanced sign vector $h$ by row sign changes. Scale the row weights together and column weights inversely so that every row group sums to one. The $h$-weighted sum in each row group is a common $t$, the inverse of the second singleton weight. Consequently the weights in each group on the two halves $h=\pm1$ sum to $(1\pm t)/2$.

* If $t\ne\pm1$, each row group contains one index in each half, using all $2r$ indices. The combined weight vector is $(\mathbf1+t h)/2$. It annihilates every other column by orthogonality. Summing (1) over row groups at any third column group instead gives $r$.
* Otherwise flip the second column if necessary so $t=1$. Each row group contains exactly one positive-half index of weight one. Its negative-half indices have sum zero, so a group using that half uses at least two indices there. There are at least $\lceil r/2\rceil$ singleton rows.

In the second case normalize one singleton row to all ones by column sign changes. The two selected columns already have positive entries there. Every column group now sums to one. On a column group of size one or two, every singleton row must see only positive signs. Indeed the weights of negative signs must sum to zero, which a nonempty subset of such a group cannot do.

Let $a$ be the number of singleton rows and $b$ the number of columns positive on all of them. There are at least $\lceil (r+3)/2\rceil$ groups of size at most two, by counting the $2r$ addresses. Thus $b$ is at least this large. Orthogonality gives $ab\le2r$ by squaring the norm of the sum of the $a$ rows. For $r\ge5$ this is impossible, since $b\le4$ and the two lower bounds give $ab>2r$.

For $r=4$ we must have $a=2,b=4$. The four small groups are four singleton columns, each of weight one. The sum of those columns has squared norm $4\cdot8=32$. Its entries on the two singleton rows already account for $2\cdot4^2=32$, so it vanishes on the other rows. Summing (1) over those four columns in any remaining row group gives four, a contradiction. $\square$

The [finite control](eto_pilot.py) uses one discard bin and four group bins for the four negative-half rows. It finds 24 allocations in the balanced-pair case, 45 with too few eligible columns in the second case and 36 in its final orthogonality test. This is a check on the proof, with no numerical search over weights.

## Three copies and four singleton columns

The only remaining product greater than sixteen under $r+s\le9$ is $3\cdot6$, up to exchange. At least four columns must be singleton groups. Let $S$ be any four. For every row group the weighted restriction of its rows to $S$ equals the **same** vector $v=(1/q_y)_{y\in S}$, nonzero at every coordinate.

Add any discarded rows to arbitrary groups with weight zero. This enlarges the row spans. For each of the 966 unordered partitions of eight rows into three nonempty groups, intersect their three row spans in $\mathbb Q^4$. Take the kernel of the stacked annihilators of the spans. Count the coordinates on which any vector in that kernel can be nonzero. A coordinate missing from this union of supports refutes the partition.

Affine transformations on the column words permute the Walsh rows and change row signs, preserving the test. Translating a point to zero and choosing a linear basis gives precisely two types.

| Singleton columns, as three-bit integers | Zero intersection | Only one coordinate possible | All four possible |
|---|---:|---:|---:|
| 0, 1, 2, 3 | 966 | 0 | 0 |
| 0, 1, 2, 4 | 846 | 120 | 0 |

An [alternative test](../test_eto_pilot.py) uses the original CZ signs and all $\binom84\cdot966=67,620$ cases. It forms eight linear constraints on the eight row weights by subtracting the first group's evaluations from the other two. In every case some first-group evaluation belongs to the constraint row span, so it must vanish. Both algorithms use integer elimination over $\mathbb Q$. This rules out $(3,6)$.

**Attainment control.** In Walsh coordinates use row zero alone and the group of rows $1,2,3$ with weights $1,1,-1$. Keep singleton columns $0,1,2,4,5,6$. Both rows of block sums are all ones. This supplies $X_{2,6}$. The checker also recovers the positive $\kappa=3$ control of [Theorem C.4][p57], clearing its maps to produce $132X_{4,5}$. That scalar is removable over $\mathbb Q$. This check guards against incorrectly extending the sign obstruction to every nonzero $\kappa$.

## Four copies

To exceed 64 at $N=16$ the sum must be 17, and the candidates up to exchange are $(8,9),(7,10),(6,11)$. The first is excluded by the balanced proof. For the other two use respectively at least four and six singleton columns. Denote the selected singleton set by $S$.

1. **A plane gives a capacity bound.** If $S$ contains an affine plane of four points, translate that plane to a subspace. Evaluations on its four characters recover the four weight sums in the cosets of its annihilator by Walsh inversion. These sums agree for all row groups, and at least one is nonzero. Every group must therefore use an address in one common coset of size four. This is impossible for six or seven disjoint groups.
2. **Few small groups survive independent columns.** Translate a selected point to zero, scale the row sums to one, and let $d$ be the dimension of the span of the translated column words. The row sign patterns on $S$ have multiplicity $16/2^d$. A common everywhere-nonzero evaluation vector can be obtained from groups of at most two addresses in at most $16/2^d$ disjoint ways. To see this, a signed vertex of the cube can be obtained from two vertices with both coefficients nonzero and sum one only if the two vertices coincide. Otherwise the coordinates differing from $\pm1$ all have a common absolute value different from zero. Their signs determine the two endpoints up to interchange, while the other coordinates fix their common signs. Thus each small group must use one fixed pattern.
3. **Seven rows.** Four points without a plane have affine dimension three, so at most two groups are small. Seven groups using at most sixteen addresses require at least three small groups.
4. **Six rows.** Six points without a plane have fifteen different nonzero pairwise differences. Thus $d=4$. Seven points would require 21 different differences, so exactly six columns are singletons and the other five groups are pairs. At most one row group is small. The only possible row sizes are $1,3,3,3,3,3$.

Translate that singleton row to zero. Normalize the singleton row and column weights to one using (1). For a triple of rows the three weights sum to one. In each selected singleton column the weights on negative entries sum to zero. Every row of the triple is nonzero as a word, so some selected column detects it since $d=4$. The nonempty negative subsets must be pairs, and they cover all three indices. Two distinct zero-sum pairs force the weights $1,1,-1$ up to order. The sign of the third row must be the product of those of the first two on the selected columns, hence on every column by spanning. The triple therefore evaluates to one or $-3$. It takes the value $-3$ somewhere, since its two positive-weight words are distinct and nonzero. This is impossible. A remaining column pair has nonzero weights summing to one and cannot average a $-3$ with either one or $-3$ to obtain one.

This proves the upper bound 64. The pilot counts 140, 7,560 and 11,440 sets containing a plane among the four-, six- and seven-column sets respectively. Direct rational elimination on all 455 triples for one affine basis recovers 25 feasible triples, each with four exceptional columns.

## What this leaves for the next campaign

The dimension-sum argument loses its rigidity at $(4,4)$ on three copies. There is still a useful reduction. The two matrix spans have dimensions at least four each and sum at most nine. Thus one side is forced to group. The other may have dimension five. Use that extra dimension explicitly and check all output coefficients. Keep $(3,5)$ as a second target. At four copies the analogous first target is $(8,8)$. Restricting both sides to grouping is a valid construction search and an incomplete exclusion strategy with one unit of slack.

[p33]: https://hexagonmath.org/pdf/2612.04265v1#page=33
[p57]: https://hexagonmath.org/pdf/2612.04265v1#page=57
[p58]: https://hexagonmath.org/pdf/2612.04265v1#page=58
[p60]: https://hexagonmath.org/pdf/2612.04265v1#page=60
