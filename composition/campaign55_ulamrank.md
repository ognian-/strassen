# Campaign LV · Which moves restore all the matching readings?

[Registration](fiftyfive/ulam_plan.md) · [Earlier six-site measurement](campaign55_waves.md#vary-frequency-with-radius-and-move-one-address) · [Integer certificates](../artifacts/campaign55/ulamrank.json) · [Driver](fiftyfive/ulamrank.py) · [Independent elimination](../test_composition55_ulamrank.py)

On $2m$ consecutive sites, after supplying all $(m-1)$-site marginals, the entire family of limiting oscillatory measurements has rank **$1+\binom m2$**. There are $C_m=\binom{2m}m/(m+1)$ unknown directions. Moving the final site off the progression increases the rank to **$1+(m-1)^2$** when the shift in spacing units is nonintegral. This explains the earlier recovery of all five at six sites. One final-site move leaves at least four of fourteen missing at eight sites and 25 of 42 at ten. The statements concern the measuring instrument for arbitrary populations, including signed differences.

## Criterion on arbitrary sites

Write $d_i$ for the addresses in the limiting chart. At any positive labels $n_i$ one can instead take $d_i=\log n_i$ for the exact, finite wave. Shift and scale all addresses together to change origin or frequency unit. For a table on the $m$-subsets $T$ of the $2m$ slots, the lower incidence $D$ sums entries containing a specified $(m-1)$-subset. Associate each noncrossing perfect matching $M$ with the polynomial
\[
 K_M(X)=\prod_{(a,b)\in M,\ a<b}(X_a-X_b).
\]
Its square-free coefficient column is killed by $D$. On the subset lattice, adding a site by $U=D^\top$ and removing by $D$ gives $DU-UD=(2m-2j)I$ on level $j$, by separating the moves that undo each other. The norm identity makes $U$ injective below the middle, so the kernel at the middle has dimension $C_m$. There are that many noncrossing matchings. The sets of smaller endpoints are distinct, since the noncrossing rule closes the latest available opening. These sets index a triangular minor with diagonal one, since every other term increases a chosen address in slot order. Thus the matching columns give an **integral** basis of $\ker D$.

For each distinct sum $b=\sum_{i\in T}d_i$, add the coefficient rows on all $T$ with that sum to form $V_{b,M}$. Then the full response rank is exactly $\operatorname{rank}V$. Indeed the exponential row is
\[
 F_M(t)=\prod_{a<b\text{ in }M}(e^{itd_a}-e^{itd_b})
        =\sum_b V_{b,M}e^{itb}.
\]
Distinct exponentials are independent by differentiation at zero and the Vandermonde determinant. All entries share the phase $i^m e^{it\sum d_i/2}$ up to a real multiplier. Each frequency gives **one real row**. A full-rank set of frequencies can be chosen successively from any open interval. A given finite panel requires checking its own rows. For integer $d_i$ and a complete period-$M_0$ Fourier grid, just collect sums modulo $M_0$ instead. For actual recovery from these *integer coefficient sums*, the Smith factors quantify which divisions are needed. Obtaining the coefficient sums from complex measurements is a separate inversion problem.

## Consecutive addresses

Take $d_i=i$ from zero, $q=e^{it}$ and $B=\binom m2$. Each column polynomial is
\[
 q^{\sum a}\prod_{(a,b)\in M}(1-q^{b-a})
   =q^B(1-q)^m F(q),\qquad F(q)=q^{2B}F(1/q).
\]
Here and below reciprocity uses the displayed degree even for polynomials with leading zeros. The lower exponent bound is $B$ and the reciprocal symmetry follows by complementing all choices. Thus there are at most $B+1$ directions. To attain them, start with the nested matching and bubble a closing step left across an opening step whenever the resulting word remains Dyck. Equivalently, from the alternating word move each opening left across previous closings to reach the nested word. The latter operation stays Dyck, reducing $\sum a$ by one each time. This visits every value from $2B$ down to $B$. Each first nonzero coefficient is one. Triangular elimination therefore yields **all integral reciprocal polynomials** of degree $2B$ after the common factor is stripped. The image is saturated even before stripping it, by the same unit minor.

On the unit circle $q^{-B}F$ ranges over polynomials in $q+q^{-1}$ of degree at most $B$ by the two-term recurrence for $q^j+q^{-j}$. Discard $q=1$, where the common factor vanishes. The period-$M_0$ grid has $\lfloor M_0/2\rfloor$ distinct remaining arguments in that variable. Hence its exact rank is $\min(B+1,\lfloor M_0/2\rfloor)$.

### A second threshold for integer recovery

Suppose $M_0\ge2(B+1)$. For any characteristic $p$, put
\[
 u=p^{v_p(M_0)},\quad a=\max(0,m-u),\quad b=m^2-M_0-a.
\]
If $b<0$ there is no rank loss. Otherwise the dimension lost on the **integer cyclic sums** modulo $p$ is
\[
 \left\lfloor\frac{b+1}2\right\rfloor+
 [b\text{ even}]\,[p=2\ \text{or}\ m+1+a\text{ even}].
\]

In fact a zero reading after omitting the harmless monomial means $(1-q)^mF=(q^{M_0}-1)H$. The order of $q^{M_0}-1$ at one is $u$ by the characteristic-$p$ power identity. Thus $H=(q-1)^aG$ with degree at most $b$ for $G$. Comparing reciprocal signs imposes $q^bG(1/q)=(-1)^{m+1+a}G(q)$. Conversely every such $G$ gives a valid $F$. Pair the coefficients of $G$ and inspect the centre to obtain the count. The unit triangular minor in the unaliased experiment works in every characteristic.

For instance the first full-rank periods for $m=3,4,5$ are 8, 14 and 22. Their respective nonunit Smith lists are $(16)$, $(56)$ and $(11,176)$. First periods with full integral readback are 10, 17 and 26. At six pairs even period 36 suffices, one below the length 37 that avoids all wraparound. This returns a divisibility test to the [earlier integral wire experiments](campaign54_wirecarry.md) without identifying the two resources.

## One terminal move

Keep $0,\ldots,2m-2$ and let the last address be $a$. Set $N=m-1$ and $B=\binom m2$. For the terms **omitting** the last slot each matching gives $q^B(1-q)^N F(q)$ with $\deg F\le N^2$. The support comes from choosing $m$ among the first $2m-1$ addresses and there are $N$ remaining differences. These polynomials $F$ generate all of $\mathbb Z[q]_{\le N^2}$.

To verify generation put $C=N(N-1)/2$.

* Pair the last slot with 0. What remains is an equally spaced matching on $1,\ldots,2N$. This supplies every reciprocal polynomial of degree $2C$. Pairing the last slot instead with $2N$ supplies those same polynomials multiplied by $q^N$.
* Pair it with $2j$ and make all remaining pairs adjacent. After stripping the common factors this gives $q^{C+j}$ for $0\le j\le N$.
* In the quotient of the monomial lattice by the first two families, writing $e_t$ for $q^t$, we have $e_t=-e_{2C-t}$ on $[0,2C]$ and $e_t=-e_{2C+2N-t}$ on $[N,2C+N]$. The two central terms are zero individually. Starting from the middle interval $[C,C+N]$ killed by the adjacent examples, either reflection propagates these zeros. More explicitly, for $t<C$ reflect across $C$ to $2C-t$. If still outside the middle, reflect across $C+N$ to $t+2N$. This strictly reduces distance to the middle after at most two steps, unless the first image was already inside. Start with the other reflection for $t>C+N$. No division is used.

Complementation fixes the terms **containing** the last slot. When $a$ is nonintegral their exponents are disjoint from the others. We obtain rank $N^2+1$ and integral coefficient readback. For integral $a\ge 2N$ the combined normalized polynomial becomes
\[
 F(q)-q^{N(N-1)+a}F(1/q).
\]
Its rank is $\min(N^2+1,\lfloor(N(N-1)+a+1)/2\rfloor)$ by pairing the exponents and discarding a possible fixed point. Each occupied pair has a unit pivot.

## How many positions must move?

Given a choice of moved sites, supply each a distinct binary weight at a higher scale than the sum of all initial addresses. This separates two subsets exactly when they differ on a moved site or their remaining address sums differ. Every reassignment of those same sites can only coarsen this partition. Thus a failure even with these weights proves an impossibility for arbitrary new addresses there. Reflection reverses the order and permutes matching columns up to signs, so one representative per reflected pair suffices.

| Sites | Unknown directions | No moves | Best single move | Minimum moves | Successful sets at minimum | Example moved positions |
| ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 6 | 5 | 4 | 5 | 1 | 6 of 6 | 0 |
| 8 | 14 | 7 | 12 | 2 | 16 of 28 | 0, 3 |
| 10 | 42 | 11 | 20 | 3 | 20 of 120 | 0, 3, 4 |

For the table the best rank is obtained with unit Smith factors. Exhaustive results by number of moved slots, including deficient cases, are in the archive. To implement $s$ moves at the first qualifying fresh radius let $h=4r/m$ and add $6\lfloor h/2^{s+4}\rfloor\,2^j$ to moved site number $j$ starting at zero. Distinct subsets have distinct increments and all increments together stay below half a step. Thus the original slot order and disjoint first half-intervals survive, and so do all residues modulo six. This construction was derived after the registration. It concerns coefficient readback on a common table, with no frequency fit.

### Sharp threshold when only a final segment may move

A suffix of $2m-5$ independently weighted sites suffices for $m\ge3$. At most five consecutive sites remain. For each fixed subset of the suffix, the wave coefficients give all histogram sums by total position in that prefix. Reconstruct in order of increasing number of occupied prefix sites $j$. For any $(j-1)$-subset of the prefix, its lower marginal with the specified suffix subset counts extensions inside the prefix plus extensions in the suffix, the latter already reconstructed. When $j=0$ the sum is already the answer. For $1\le L\le5$ untouched sites and every $0\le j\le L$, stacking those lower rows with the total-position sums gives a matrix of full column rank with every Smith factor one. The small finite certificate in the archive builds each matrix directly. This proves integral recovery even with the original lower readings supplied without divisions.

Leaving six consecutive sites unchanged cannot suffice. On the first six there is a nonzero primitive difference whose sum polynomial vanishes by the progression rank theorem. Multiply it by one difference of coordinates for each additional disjoint pair of slots. The resulting polynomial still vanishes on the measured family and is primitive since the sum of all partial derivatives annihilates each factor. Its positive and negative parts give two nonnegative populations. This obstruction also applies to six untouched equally spaced slots anywhere, by transport. These are populations in the linear model. Their separate realization on actual primes is a different question.

### Next tests

The finite sparse-move prices happen to be $m-2$ at three through five pairs. The suffix price $2m-5$ grows faster. Test whether a shorter analogue of the five-site induction works on several separated runs, comparing Boolean union readings to the same projections. Conversely, use the cyclic grid's characteristic losses to select a smallest new direct observation in the signed-walk or matching experiments. A full description must keep coefficient readback separate from the conditioning of a trigonometric panel and from the actual support of integer marks.
