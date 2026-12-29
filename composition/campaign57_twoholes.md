# Two erased coefficients can expose the delayed lift

[Design](fiftyseven/twoholes.md) · [One erasure](campaign56_chaincost.md) · [All chart checks](../artifacts/campaign57/twoholes.json) · [Direct fibre census](../artifacts/campaign57/damaged.json) · [Precision and detection](../artifacts/campaign57/holearrows.json) · [Tests](../test_composition57_twoholes.py)

At full precision on a supplied prime-power chain of height at least two, **the largest hidden two-erasure list occurs at zero with just one exception**. The exception is the ordinary four-point lattice. Its observation $(2,0,0,0)$ is the [marked obstruction from LVI](campaign56_chaincost.md). Exactly seven legal originals can give that observation, or six if both deleted values were nonzero. The all-zero observation gives only five or two. The exception thus supplies a case where **checking more precision first reveals the error on a largest list**.

## Choosing the chart

Put $N=p^h$, $h\ge2$ and $s=p^a$ with $0\le a\le h$. Change the point lattice on the regular translation space to
\[
        L_s=\{v\in\mathbb Z^N:\sum v_j\equiv0\pmod{s}\}.
\]
The legal actions in this experiment are rational translation combinations preserving $L_s$. Keep the power coefficients of the cyclotomic blocks as physical readings. Restricting the *input polynomial coefficients* themselves to $L_s$ would impose a different condition.

A rational convolution kernel $v$ acts integrally precisely for
\[
                        v\in\mathbb Z^N+\frac1s\mathbb Z\,\mathbf1 .
\]
Indeed applying it to every $e_i-e_0$ forces all its fractional parts to agree, and applying it to $s e_0$ makes $s v$ integral. Conversely $\mathbf1/s$ sends $L_s$ into integral constant vectors of sum divisible by $s$ since $s\mid N$. The proper subgroup averages still have their original denominators, by a difference of two points in distinct cosets. The full average has denominator $N/s$.

Write $B=\bigoplus_{i=0}^h\mathbb Z[t]/\Phi_{p^i}$ and $Q_1$ for its quotient by the ordinary polynomial image. The extra allowed kernel adds just $(N/s)e_0$ to that image. Hence
\[
 Q_s=Q_1/\langle(N/s)e_0\rangle \cong
 \mathbb Z/(N/s)\oplus\bigoplus_{i=1}^h(\mathbb Z/p^{h-i})^{(p-1)p^{i-1}}.
\]
Only the first exponent changes in the [unit-triangular splitting](campaign56_chaincost.md#what-is-actually-being-filtered). The marked class $(N/p)e_0$ survives only at $s=1$, and only at precision at least $h$. Keeping every proper denominator does not decide the integral action.

## The exact pair law

At full precision coefficients live modulo $N$. An address is the origin or $(i,r)$, $1\le i\le h$, $0\le r<(p-1)p^{i-1}$. Write $g_x$ for the image of its unit vector, $C_x=\langle g_x\rangle$ and $K_x=N/|C_x|$. Then
\[
 K_0=s,\qquad K_{1,r}=p^{[a>0]},\qquad K_{i,r}=p^{i-1}\quad(i\ge2).
\]
For distinct addresses $x,y$ with the lost locations disclosed, the number of legal completions of any possible damaged observation is
\[
              W_{xy}=K_xK_y\,|C_x\cap C_y|.
\]
This follows by taking the kernel of the two-coordinate map to the quotient. The intersection has size $p$ exactly in the following cases. Everywhere else it has size one.

* Both addresses belong to the origin and first-block collection and $a=0$.
* They belong to the same block $i\ge2$ and have the same residue modulo $p^{i-1}$.
* Both belong to block two at $p=2$ and $a\ge1$.
* The addresses are $(1,r),(2,t)$ with $a\ge2$ and either $t\equiv r\bmod p$ or $p=2$.

For example, on nine points with the ordinary lattice, entries 0 and 3 of the last block have 27 completions. Entries 0 and 1 of that **same block** have nine. The sizes of the two blocks alone cannot price the loss.

### Proof of the exceptions

Represent $Q_s$ by inverse kernel columns modulo integral vectors and constant multiples of $\mathbf1/s$. The origin gives $\mathbf1/N$. Address $(i,r)$ gives the column
\[
      \frac{p^{i-1}}{N}\Big(p\,\mathbf1_{j\equiv r\bmod p^i}
                   -\mathbf1_{j\equiv r\bmod p^{i-1}}\Big)_j .
\]
To see this take two successive uniform progressions. A normalized progression restricts to its starting monomial on blocks whose order divides its modulus and vanishes on the remaining blocks. The difference selects the desired layer.

The column lives on the parent residue class, with unit numerator there over $p^{h-i+1}$. A proper parent leaves a zero outside, so constant shifts cannot change its order. For level one the difference of the exceptional child and the other entries has order $N/p$, and its last order-$p$ multiple is constant. This gives the displayed single prices.

Before quotienting by the extra constants, common order-$p$ elements require the same parent. On one parent the last multiples agree. Comparing a distinguished child with an unused child forces any shared value to have order at most $p$. There is an unused child since one residue per parent is omitted from the power basis. The origin behaves the same way with first-level columns. This also handles two proper parents after changing the chart whenever their union misses any point.

Two distinct proper parents covering everything require the two binary half-sets at level two. Equality up to constants forces each multiple to be constant on its own half, hence of order at most two. Their last nonzero multiples then agree precisely when the constant half-vector shift is allowed. At level one after the chart change, comparison between distinct first-level columns forces each multiple constant and hence zero in the new quotient. The same holds for a first-level column against the origin.

It remains to compare a first-level column with a proper parent. To mask the exceptional first-level child, the other parent must be that entire child, or its complement at two. Otherwise the complement of the parent forces the first-level multiple constant. The level-two multiple must be constant within the parent. Its nonzero possible shared values therefore come from order-$p$ multiples. Matching such a jump requires multiplying the level-one column by a unit times $N/p^2$ modulo $N/p$. The remaining common constant has denominator exactly $p^2$, which is allowed precisely for $a\ge2$. This proves necessity and sufficiency.

### If both deleted values were nonzero

Put $u=\min(K_x,K_y)$, $v=\max(K_x,K_y)$, $b=|C_x\cap C_y|$. The sharp maximum for this named pair under the promise is
\[
 \begin{cases}
 W_{xy}&bv<N,\\
 W_{xy}-u&bv=N,\ u<v,\\
 W_{xy}-u-v+1&bv=N,\ u=v .
 \end{cases}
\]
Indeed for a requested correction syndrome $\sigma\in C_x+C_y$, inclusion and exclusion remove $K_x$ if $\sigma\in C_x$ and $K_y$ if $\sigma\in C_y$, restoring one at zero. Incomparable cyclic groups allow the sum of their generators, outside both. In the strict nesting case use a generator of the larger one. For equal groups use zero.

These values are attainable on legal records. The projection of the original polynomial image onto any two scalar addresses is surjective modulo $N$ except at the binary origin and first level together. The two reduction rows of the monomial matrix are independent modulo $p$ whenever their supports differ. Each positive-level row has support of size $2p^{h-i}$, and different addresses within a block have different distinguished children. Only the stated binary pair shares a full support. On that pair the two values have matching parity in the ordinary image and every such pair occurs by adding and subtracting the even and odd coefficient sums. For $s<N$ their groups are incomparable and the two ones are legal. For $s=N$ the extra generator releases the parity condition.

## Hidden locations at full precision

A correction is a change on the zero positions of the observation. Count distinct original records once even if they can be obtained by more than one declaration of the two locations. Over a legal observation, zero has the largest set of available positions, so the two maxima among legal observations are
\[
 Z_+=\sum_{x<y}(W_{xy}-K_x-K_y+1),\qquad
 Z=Z_++1+\sum_x(K_x-1).
\]
Here $Z_+$ requires both deleted values nonzero. We show these are the global maxima except for $(p,h,a)=(2,2,0)$, where they must be replaced by 6 and 7 respectively.

Suppose the required syndrome $\sigma$ is nonzero. Every distinct possible correction is counted at least once by
\[
                        \sum_{x<y:\ \sigma\in C_x+C_y} W_{xy}.
\]
Single-coordinate corrections can always be extended by a zero. To show this bound is below $Z_+$ it suffices to exclude a total weight greater than $(N-1)\sum K_x-\binom N2$.

Put $m=N/p$ and suppose first $m\ge5$. The bottom block has $m$ parents with $p-1$ addresses each. Their order-$p$ lines are supported on the disjoint parents. In the new chart at most one relation is introduced, the sum of all lines with compatible signs. Therefore any nonzero vector supported on at most two of these lines has a unique such support, since four is less than $m$. If the syndrome uses one line, all pairs away from that parent fail. If it uses two, only pairs between those two parents can work within this block. A syndrome using neither type has no such pair. The following weight is excluded in all cases:
\[
      m^2\left[\binom{m-1}{2}(p-1)^2+(m-1)\binom{p-1}{2}p\right].
\]
Since $\sum K_x\le N+(p-1)^2+(N^2-1)/(p+1)$, dividing the required weight by $m^3(p-1)^2$ gives an upper bound
\[
 \frac{p^2}{m(p-1)^2}+\frac{p}{m^2}+\frac{p^3}{(p+1)(p-1)^2}.
\]
For $p\ge3,\ m\ge7$ this is at most $9/28+1/7+27/16$, whereas the excluded ratio is at least $15/7+9/14$. For $m=p=5$ direct substitution gives $871/480$ as an upper bound and $2.7$ excluded. For $p=2,\ m\ge16$ the first term of the excluded ratio alone is at least $105/16$ and the required ratio is at most $1/4+1/16+8/3$.

The remaining cases are $N=4,8,9,16$. [The small calculation](fiftyseven/twoholes.py) enumerates all one- and two-coordinate nonzero corrections and adds their multiplicities by syndrome **before** imposing available zero positions. On 8, 9 and 16 this relaxation still lies below $Z_+$ for every chart. On 4 it overestimates because the nonzero observation consumes a position. [Direct enumeration](fiftyseven/_damaged.cpp) and [independent support counts](fiftyseven/damaged.py) give the first three rows of this table. In particular at the exception, the all-zero observation is beaten by $(2,0,0,0)$.

| $N$ | $s$ | Named | Named, both nonzero | Hidden | Hidden, both nonzero | Address pairs leaving the old marked class visible |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 1 | 4 | 4 | 7 | 6 | 0 |
| 4 | 2 | 8 | 5 | 15 | 10 | 0 |
| 4 | 4 | 8 | 6 | 31 | 24 | 0 |
| 8 | 1 | 16 | 16 | 95 | 80 | 14 |
| 8 | 2 | 16 | 16 | 129 | 112 | 0 |
| 8 | 4 | 16 | 16 | 169 | 150 | 0 |
| 8 | 8 | 32 | 28 | 233 | 210 | 0 |
| 9 | 1 | 27 | 22 | 133 | 120 | 15 |
| 32 | 1 | 256 | 256 | 46,347 | 46,036 | 434 |

The two censuses agree on every named maximum and the **whole histogram** of hidden fibre sizes at both overwrite conventions on all 18 combinations of binary heights two and three, lattice and positive precision through the height. The direct calculation forms legal records by adding ordinary monomials and the allowed constant kernel. The independent computation convolves nonzero coefficient contributions on an exact support, then uses only zero positions to build admissible corrections. A nonzero syndrome of a sparse vector need not have an observation attaining the sparse-vector count.

## Detection before the end

Write $Q(t)=Q_s/p^tQ_s$ and $H(t)$ for the subgroup generated there by the lost columns. Record $Q(t)$ for complete measurements and $R(t)=Q(t)/H(t)$ for the partial list. Both are reductions of fixed groups. In particular forgetting the two columns kills the old marked obstruction at $s=1$ exactly when the pair includes the origin or a first-level address, or consists of the two binary block-two entries. These span the order-$p$ constant vector. In all other cases two proper parents leave a point uncovered. At $s>1$ it is already zero before any erasure.

Use quotient reduction downwards and multiplication by $p$ upwards. For either $D=Q$ or $R$ the image sizes from level $t+1$ down and from $t$ up are respectively $|D(t)|$ and $|D(t+1)|/|D(1)|$. On the corresponding torsion groups these maps dualize to inclusion up and multiplication by $p$ down. At $N=8,s=1$, the complete sizes from level zero through three are $1,16,64,128$. After the two erasures they can be $1,4,4,4$ or $1,4,8,8$ with the mark lost, or $1,4,8,16$, $1,4,16,32$ or $1,8,16,32$ with the mark first visible at level three. A stopped marked sequence at level two is insufficient.

To test a damaged record *as though it were complete*, check its syndrome in $Q(t)$. For fixed addresses $x,y$ let $W(t)=p^{2t}/|H(t)|$ and let $K_x(t)$ be the singleton kernel sizes at that precision. Put $q=p^{h-t}$. For $1\le t\le h$ exactly
\[
             q^2 W(t),\qquad q^2 W(t)-q(K_x(t)+K_y(t))+1
\]
full-precision ordered pairs of deleted values still pass the test, first for unrestricted values and then for two nonzero values. Each low-precision vector in the kernel lifts to $q^2$ choices. On either zero coordinate exclude its unique zero lift. The binary root parity constraint is automatic once the low-precision kernel condition is imposed, since such a kernel vector itself comes from a legal record supported on the pair. Start the count at level zero with all legal pair values, accounting for that parity constraint. Subtract successive counts to locate the first rejection. [All paired dates and arrows](../artifacts/campaign57/holearrows.json) are retained through 32 points on the test family.

For the ordinary eight-point chain there are **510,432, 89,676 and 17,374 distinct damaged observations** first rejected at levels one, two and three. Another 34,153 remain legal. These are counts of observations, distinct from counts of pairs of deleted values or erasure events. The directly counted price at precision two is only 18 hidden, or 16 with the nonzero promise. A low price at this stage does not certify the full repair alphabet.
