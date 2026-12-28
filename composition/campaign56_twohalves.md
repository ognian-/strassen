# LVI · A third singleton at product 49 is impossible

[Question](campaign56_plan.md) · [Prediction](fiftysix/wire_forecasts.md) · [Exact panel](fiftysix/twohalves.py) · [Data](../artifacts/campaign56/twohalves.json) · [Direct contractions](../test_composition56_twohalves.py)

**Any exact rational solution at $7\times7$ has at most two singleton readings on either side.** If two have equal magnitude, there must be exactly two on each side. In that case this paper excludes scalar grouping on both sides. A partial solution shows why retaining the linear incidence decision alone can be unsafe. Two partial matchings with identical accepted continuations after lifting to linear space need different continuations once we restore the actual scalar.

## The four sites

For $x,y\in\mathbb F_2^4$ let $H_{xy}=(-1)^{x\cdot y}$. The maps at the two row sites supply the factors of $P_x$, and those at the two column sites the factors of $Q_y$, each matrix of rank at most one. Require exactly
$$
 \sum_{x,y}H_{xy}P_x\otimes Q_y=I_7\otimes I_7 .
$$
A marked column has a functional supported on that single address with nonzero value on the identity. Its row reading $\sum_x H_{xy}P_x$ must be a nonzero scalar multiple of the identity. Also useful is the converse observation about any functional $f$ on the $P$ side with $f(I_7)\ne0$. The transform of $x\mapsto f(P_x)$ must have at least seven nonzero positions by rank on the $Q$ side.

### The three-mark argument

Translate the first of three marks to zero and normalize its reading to the identity, absorbing signs in the row factors. The two other marks are independent. Split the rows into four quarters by their two signs. Each quarter sum has rank at most four. If the readings are $I_7,tI_7,sI_7$ and the negative-negative quarter sums to $W$, the other sums are
$$
 (1-t)I_7/2-W,\quad (1-s)I_7/2-W,\quad W+(t+s)I_7/2 .
$$
Thus the numbers $0,(1-t)/2,(1-s)/2,-(t+s)/2$ are eigenvalues of $W$, each with geometric multiplicity at least three. There are at most two distinct values. Since $t,s$ are nonzero this forces $t,s=\pm1$ individually. Indeed if neither equals one they must be equal, and then $-t$ is zero or $(1-t)/2$. If one equals one the other must be $\pm1$. Translate the rows to make both readings positive, absorbing column signs. The sums are now $J,-W,-W,W$ with $J-W=I_7$.

If the ranks are three and four, the two image spaces are complementary, as are the row spaces. Choose bases putting the two sums in separate blocks. A quarter representing the rank-four block uses four terms with both factor lists independent, all supported in that block. In each other quarter representing the rank-three block **at least one** factor list spans just the corresponding three-space. Indeed both lists have rank at least three and if both have rank four the product has rank four. Double projection onto the four-block therefore kills every term in every three-quarter block. On the four-block use the trace in coordinates in which its sum is identity. Each of its four terms has trace one, up to the quarter sign. This gives a functional nonzero on the target, constant by quarters, with Walsh support at most four. Contradiction.

Suppose both ranks are four. In coordinates in which $W$ is the four-block identity, trace assigns $1$ to every term in the $W$ quarter and $-1$ to every term on the two $-W$ quarters. Extend this functional constantly across the four terms in $J$. To justify the extension, the ambient spaces of matrices supported on $J$ and on $W$ meet in dimension at most one, since each corresponding pair of four-dimensional factor spaces sums to dimension seven. A nonzero intersection has rank-one matrices only. In the span of the four $J$ terms, every rank-one element is proportional to a term, by independence of both lists. Thus at most one term $X$ dictates the common value $c$ of the extension. Without a restriction take $c=0$. Otherwise $c\ne1$, since trace one on $X$ would give $\operatorname{rk}(W-X)=3$ by rank-one subtraction in that block. Also $\operatorname{rk}(J-X)=3$, impossible for their rank-seven difference. Our extended functional reads $4(c-1)$ on the identity, with Walsh support again at most four. This proves the claim without any scalar grouping requirement.

### Two equal readings

Normalize both readings to the identity. The eight positive slots sum to the identity and the eight negative slots to zero. The negative span consists of matrices of rank at most four since the two factor ranks sum to at most eight. If the positive matrix span has dimension seven, use rank-one projector coordinates as in [XXIV](campaign24_square.md). At most one axis repeats. The intersection with the negative span uses at most four diagonal coordinates by taking a generic element. At least two unrepeated coordinate functionals extend by zero on the negative span. In dimension eight the positive terms are independent and any combination with $k$ nonzero coefficients has rank at least $k-2$ by the two factor ranks. A generic intersection element uses at most six terms. Again two coordinate functionals extend by zero. These give two opposite marks, necessarily exactly two by the previous argument. Their magnitudes agree by evaluating with either original singleton.

Translate one row and one column mark to zero. The two marked pairs can be normalized to weights one, and their addresses are orthogonal. Use row marks $0,1$ and column marks $0,8$ in binary integer notation. Positive row addresses are $0,\ldots,7$ and positive column addresses are even.

## The fully grouped case

Suppose both spans have dimension seven. The two lists then each consist of seven disjoint weighted groups on diagonal axes. For every group the positive weights sum to one and the negative weights sum to zero. A group using negative addresses needs at least two there. Among the five nonsingleton groups at most four can do so. The remaining group requires two positives. Consequently there is one pair on the positives and four triples with weights $(1,w,-w)$ on one positive and two negatives, using every address.

Project the positive rows modulo the row mark 1 and positive columns modulo the column mark 8. The nonmark points give the three nonzero words of $\mathbb F_2^2$ with two lifts each. The two-by-two matrix $D$ of dot products on the selected row and column pairs has to satisfy
$$
 (\lambda,1-\lambda)D(\mu,1-\mu)^\top=0,\qquad
 \lambda,\mu\ne0,1 .
$$
If one pair repeats a projected point then both repeat points and these are orthogonal. For distinct projections the defect matrix is a permutation or has three ones. Normalize by linear changes of basis on the middle two bits, with the inverse transpose opposite, and by shearing the outer bits. To see the independent freedom of these shears, write the row change in blocks of sizes $1,2,1$ as an upper triangular block matrix with diagonal $1,M,1$. Its first off-diagonal block prescribes the row lifts, and the second independently prescribes the column lifts under inverse transpose. The three resulting cases are

| Defect | Row addresses | Column addresses | Column weights |
|---|---|---|---|
| Zero | $2,3$ | $4,12$ | $(\mu,1-\mu)$ |
| Identity | $2,4$ | $2,4$ | $(\lambda-1,\lambda)/(2\lambda-1)$ |
| Three ones | $2,4$ | $2,6$ | $(1,-\lambda)/(1-\lambda)$ |

### Repeated projections also fail with coupled residual blocks

In the first case suppose only that the singleton and pair components are scalar on both sides, with the remaining four ranks separated as a block as in [LIV](campaign54_wires.md#a-minimal-solution-and-its-complementary-pairing). They occupy at most four positive row positions, hence exactly four. Their sum is the four-block identity. By the column pair reading, on all those positives the character combination is $-1$ and on negative rows it is $(2\mu-1)\chi_4$. Therefore $2\mu-1\ne0$ and the two sets of four negatives on which $\chi_4$ is constant must sum to $\pm I_4/(2\mu-1)$, respectively. Their terms have trace equal to that common scalar. Taking trace on the residual row block supplies the function equal to one on the four defective positives, zero elsewhere on the positives and $\chi_4/(2\mu-1)$ on the negatives. Its transform is supported inside $0,8,4,12$. This is impossible by rank.

As a check, the scalar calculation tests $576^2$ layouts on this case. Lift the triple equations to linear equations in $1,\lambda,\mu,\lambda\mu$. The 3,776 surviving linear systems give nine reduced forms. In each, imposing the actual product forces a forbidden value $0,1,1/2$ in at least one pair. Both half values are forbidden by the preceding argument and its transpose.

### Distinct projections

For a fixed column pair let $F(x)$ be its reading on a row address. A row triple $(x,a,b)$ has to use
$$
 w=\frac{1-F(x)}{F(a)-F(b)}.
$$
Every remaining positive has $F(x)\ne1$ since the projected column pair is a basis. Apply the same rule on the other side. Reject all undefined and zero weights. For row weights $(1,A/B,-A/B)$ and column weights $(1,C/D,-C/D)$ on triples $(x,a,b),(y,c,d)$, the remaining equation is
$$
 (H_{xy}-1)BD+(H_{ay}-H_{by})AD+(H_{xc}-H_{xd})BC+
 (H_{ac}-H_{bc}-H_{ad}+H_{bd})AC=0.
$$
The four letters $A,B,C,D$ here are affine in $\lambda$ after clearing the pair denominator. Test the first three positive slots on each side in increasing order. The row assignments retained must extend to disjoint placements on four slots with no identically zero denominator. This is a necessary structural condition. For columns the last slot is left entirely free. Intersect the linear constraints in $(1,\lambda,z)$, excluding every forbidden parameter. A finite union of proper hyperplanes cannot cover an affine solution space over the rationals. A lifted intersection therefore exists precisely when none of the forbidden equalities is forced. Finally impose $z=\lambda^2$ by finding the rational roots of one nonzero quadratic and checking every equation there. If all polynomials vanish identically, only finitely many values are excluded.

The identity case leaves 2,300 assignments of three triples against three in linear space. Three ones leave 1,892. **None survives the scalar test** in either case. Consequently no two-equal-mark solution with both lists scalar exists. This deduction uses exact finite checks. The case of coupled residual blocks with distinct projections needs more work.

## Which partial matchings can be merged?

Freeze the first one, two or three row triples of a structurally extendible placement. Choose the first two column triples in order, then ask for the set of allowable third column triples. The table counts only prefixes with an accepted suffix, in each version separately. The fixed row choice stays public and separates counts.

| Defect | Rows | Lifted assignments | Lifted prefixes | Used sets | Lifted suffix classes | Scalar assignments | Scalar prefixes | Used sets | Scalar suffix classes |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Identity | 1 | 7,928 | 2,092 | 996 | 1,108 | 696 | 216 | 156 | 156 |
| Identity | 2 | 7,116 | 4,132 | 3,040 | 3,172 | 192 | 136 | 104 | 104 |
| Identity | 3 | 2,300 | 1,518 | 1,382 | 1,382 | 0 | 0 | 0 | 0 |
| Three ones | 1 | 9,136 | 3,012 | 1,224 | 1,812 | 1,168 | 520 | 372 | 388 |
| Three ones | 2 | 11,864 | 6,580 | 4,512 | 5,244 | 256 | 188 | 152 | 152 |
| Three ones | 3 | 1,892 | 1,534 | 1,292 | 1,378 | 0 | 0 | 0 | 0 |

Keeping the used set, intersection of linear equations and excluded parameter values suffices for both suffix decisions. Each new column adds equations and exclusions. This was checked on every lifted prefix with a completion. Merging instead by *the lifted suffix set itself* loses information. There are sixteen ordered separations of live scalar prefixes with identical used sets and identical lifted continuations. All occur on the three-ones case with one row triple.

Use the row triple $3,8,10$ with weights $1,1,-1$. Compare the following choices. Each entry gives the triple and its $w$ in $(1,w,-w)$.

| Prefix | First | Second | Scalar forced by second triple |
|---|---|---|---|
| A | $(4,1,15)$, $1-\lambda$ | $(10,3,5)$, $\lambda/(1-2\lambda)$ | $1-4\lambda+3\lambda^2=0$ |
| B | $(4,1,5)$, $1$ | $(10,3,15)$, $\lambda/(1-\lambda)$ | $1-3\lambda+2\lambda^2=0$ |

The admissible parameters are $1/3$ and $1/2$ respectively. The third triple $(12,11,13)$ needs $(1-\lambda)/(1-2\lambda)$ and works only for A. Triple $(12,9,11)$ takes $(1-\lambda)/\lambda$ and works for both. In the lift the two quadratics become lines with free $\lambda$ and the displayed third triples impose no further equation. The panel compares all third triples. The [independent tests](../test_composition56_twohalves.py) contract the partial $X_{4,6}$ maps on all 576 entries, including the 552 zero cells, and perturb one weight. This gives an actual partial tensor, without any inference that the remaining groups extend.

### Controls

Regenerate LV panels [wirecheck](campaign55_wirecheck.md), [fiveaxes](campaign55_fiveaxes.md), [sevenaxes](campaign55_sevenaxes.md), [lastmarks](campaign55_lastmarks.md) and [incidencecost](campaign55_incidencecost.md) with assertions enabled. All five outputs reproduced byte for byte in LVI. These include the 44 construction, the finite part of the $6\times9$ exclusion, the $5\times10$ tests and their continuation check. They retain the earlier mathematical reductions. The panel here reads none of those results and uses no bound on rational height.
