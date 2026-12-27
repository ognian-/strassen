# Campaign LIV · Counting coupled lists over finite fields

[Four-point classification](campaign54_involutions.md) · [Direct prime-field census](../artifacts/campaign54/framepairs.json) · [Extension fields](../artifacts/campaign54/extensionframes.json) · [Constructive check](../artifacts/campaign54/involutions.json) · [Integral example](campaign54_integerfour.md)

Keep the first invertible label normalized to the identity and run the second through $\mathrm{PGL}_2(\mathbb F_q)$. Use one fixed representative per projective matrix and the two ordered coordinate pairs from the [inverse construction](campaign54_veronese.md). Count **pairs of frames**, each consisting of actual subspaces. This counts grouped solutions in these coordinates. Their subspaces are recovered from the long row spaces, and once the subspaces are given the inverse fixes the grouped solution. We count neither choices of bases of these spaces nor individual decompositions within a short group. We do retain changes to the subspaces by a common basis change. A solution is called coupled if it cannot be split into two seven-product calculations even after grouping and a common block change.

Put $N=q-1$, $n=\binom{q+1}{3}$, $D=q(q-1)^2(q+1)$. The number of split solutions is
$$
          q(q^2-1)n^2+n(n-1)\left(\binom{q+1}{2}-1\right).
$$
There are $n^2$ coordinate solutions per relative label. At the identity replace this by $n+n(n-1)\binom{q+1}{2}$, by choosing two distinct triples and the two complementary lines to which they belong, or just a repeated triple.

**Numbers of coupled solutions, divided by $D$.** In odd characteristic let $\varepsilon$ be the quadratic character of $-1$.

| Pattern | Odd $q$ | Even $q$ |
|---|---:|---:|
| `axis2` | $(q-2)(2q-5)$ | $(q-2)(2q-5)$ |
| `axis1` | $(q-4)(q-3)(q-2)/2$ | $(q-4)(q-3)(q-2)/2$ |
| `mixed2` | $((q-4)(q-3)^2-(1+\varepsilon)/2)/4$ | $(q-4)^2(q-2)/4$ |
| `mixed1` | $(q-5)(q-3)(q^2-8q+13)/24$ | $(q-6)(q-4)^2(q-2)/24$ |

Thus the coupling proportion is asymptotic to $3/(2q)$ in this sampling model. Only one of the four counts retains the sign of the quadratic character. The binary field has no coupled exact frame pair. Removing a product has a [different effect](campaign54_projection.md).

## Proof of the counts

Use the [classification](campaign54_involutions.md#four-coupled-cases). A nonidentity projectivity $\sigma$ has $L=0,1,2$ fixed points. Its invariant sets $F$ of two points consist of the two fixed points if present and its $z$ cycles of size two. Such a cycle forces an involution by writing the exchanged points as zero and infinity. Use the formulas below for each allowable choice of $F$. All the following counts suppress a factor $N$ for reciprocal rescaling of the mixed slopes. Normalize the first mixed slope on the first side to one. For the two axis cases multiply also by two for the choice of pure axis. Inverting the relative projectivity for the other orientation preserves the counts.

### One pure and one mixed point outside two full points

For `axis2` choose the first mixed point outside $F$ and then the pure one. It must avoid this point and its image, which rules out one fewer choice for a fixed point. The mixed zero determines the other slope uniquely after normalization. The count is $N(q-3)$ plus the number of fixed points outside $F$.

### Two mixed zeros per row with one full point and a pure axis

With a fixed full point at infinity, write $\sigma x=r x$ with $r\ne1$, or $\sigma x=x+1$. Choose the mixed pair $a,b$ on the first side and $c,d$ on the second. They must avoid all coincidences $y=x,\sigma x$ across the pairs. The four mixed zeros require the two-by-two table of nonzero products to have rank one. Cancelling differences of distinct points gives respectively
$$
                  cd=rab,\qquad c+d=a+b+1.                         \tag{1}
$$
In the multiplicative case zero cannot occur. Let $G$ count the choices in that case, and $H$ in the translation case.

For $G$, after choosing $a,b$ in the nonzero elements, $c,d$ form a two-cycle of $y\mapsto rab/y$. Remove the cycles containing $a,b$, normally two. A fixed endpoint is possible exactly when $a=rb$ or $b=ra$, saving one removal per such equality, $N$ in total over unordered pairs. In odd characteristic the number of unordered pairs with $rab$ square is $N(N-1-\chi(r))/4$, by separating the two square classes. This gives
$$
 G=\frac{N(N-1)(N-4)}4-\frac{N(N-1-\chi(r))}4+N.
$$
In even characteristic there is always one square root, giving $G=\binom N2((N-1)/2-2)+N$.

For $H$, use $y\mapsto a+b+1-y$. In odd characteristic it has one fixed point, and the $q$ pairs differing by one save one removal each. In characteristic two the $q/2$ pairs with sum one give the identity, with no possible pair, and all other choices remove two cycles from $q/2$. Consequently
$$
 H=\binom q2((q-1)/2-2)+q\quad(q\ \text{odd}),\qquad
 H=(\binom q2-q/2)(q/2-2)\quad(q\ \text{even}).
$$

### Two full points and no pure axes

For `mixed2`, if $F$ consists of fixed points take them to zero and infinity. The same count $G$ works by (1). Both sets of slopes are distinct since the ratio of the two coefficients in a row or column is a nonconstant fractional linear function.

If the two full points are exchanged, write $\sigma x=r/x$. The other points are nonzero. Put $s=N-L$ where $L$ is the number of square roots of $r$. First choose the unordered first-side pair $a,b$ of nonfixed points. The rank-one test for the ratios $(xy-r)/(y-x)$ now gives
$$
            (ab+r)(cd+r)=r(a+b)(c+d).
$$
Thus the second pair is a two-cycle of
$$
              c\longmapsto
          \frac{r((a+b)c-(ab+r))}{(ab+r)c-r(a+b)}.                    \tag{2}
$$
This map is invertible since $a,b$ are nonfixed. Exclude cycles meeting $0,\infty$, the fixed points of $\sigma$, or $a,b,\sigma a,\sigma b$. This is sufficient as well as necessary. At nonfixed points the row and column ratios are nonconstant, so the slopes are distinct. A fixed point on the second side alone would force equal first-side slopes.

For odd $q$ put $\eta=\chi(-r)=\varepsilon(L-1)$. The number of cycles before exclusions is $(q-\eta\chi(a^2-r)\chi(b^2-r))/2$ by the discriminant of (2). The sum of $\chi(a^2-r)\chi(b^2-r)$ over the unordered pairs here is $((1+\eta)^2-s)/2$. Indeed $\sum_a\chi(a^2-r)=-1$ over the whole field by counting $(a-v)(a+v)=r$. Remove $a=0$ and use the square of the remaining sum.

The fixed points of $\sigma$ cost $L/2$ cycles. The points $a,b$ cost two except when $ab=r$, when both are fixed in (2). The points $0,\infty$ cost two except when $a+b=0$ (one cycle) or $ab=-r$ (both fixed). The three exception counts are $s/2,s/2,(s-1-\eta)/2$, respectively. These cycle losses concern disjoint sets. Summing gives
$$
 B_0=\frac{\binom s2(q-L-8)-\eta((1+\eta)^2-s)/2+5s-2(1+\eta)}2.
$$
In characteristic two $L=1$. The $s/2$ pairs with $ab=r$ make (2) the identity. Otherwise it has the single fixed point of $\sigma$, and four cycles are excluded, giving $B_0=(\binom s2-s/2)(q/2-4)$.

A fixed first-side point must also occur on the second side, since otherwise the entire row ratio would be constant and the two second-side slopes equal. The converse holds too. For exactly one such point there are $Ls(s-2)$ choices. The remaining nonfixed points must avoid equality and exchange. The three prescribed slope products then fix the normalized assignment and force distinct slopes. If there are two fixed points on each side, only the two off-diagonal products are prescribed. This requires odd characteristic. Two values of the free nonzero ratio give coinciding first or second slopes, leaving $q-3$. Therefore the total per exchanged $F$ is
$$
                 B=B_0+Ls(s-2)+[L=2]\,(q-3).
$$

### Four-point involutions

For `mixed1` use the [four-point equations](campaign54_involutions.md#four-nonzero-entries-force-an-involution). Call the normalized numbers per full point $V$ for a dilation and $U$ for translation.

In the dilation case form
$$
 A=x_1x_2/c,\quad B=x_1x_3/c,\quad C=x_1x_4/c.
$$
These three values must be in distinct orbits of $v\mapsto1/(rv)$ and avoid the orbit $\{1,1/r\}$. These conditions express distinctness and the excluded off-diagonal coincidences exactly. Conversely choose any nonzero $x_1$ and set $c=x_1^2/(rABC)$ to recover all four points. Let
$$
 T(n,k)=\sum_{j=0}^3\binom kj\binom n{3-j}2^{3-j},
$$
the number of unordered selections from three distinct orbits given $k$ fixed points and $n$ pairs. Here $k=1+\chi(r)$ for odd $q$ and $k=1$ for even $q$. Counting the orders of the three orbit choices and dividing by $4!$ yields
$$
                          V= N\,T((q-3-k)/2,k)/4.
$$

For odd $q$ under translation use the sum and three complementary differences $x_1+x_j-x_k-x_l$, $j=2,3,4$. This is a Hadamard matrix of order four, invertible since two is a unit. The sum fixes the intercept, and the three differences must belong to distinct sign orbits avoiding $\{1,-1\}$. Thus $U=q\,T((q-3)/2,1)/4$. For even $q$, require sum one. Choose $x_1$ arbitrarily, then $x_1+x_2$ outside $\{0,1\}$, then $x_1+x_3$ outside $\{0,1,x_1+x_2,1+x_1+x_2\}$. The fourth point is determined. The six pair sums are distinct and excluded as intercepts. This gives $U=q(q-2)(q-4)(q-6)/24$ for $q\ge8$ and zero for $q=2,4$.

### Adding the relative labels

The following totals per nonidentity $\sigma$ restore the suppressed factors. For $L=2$ use $G,V$ at either ratio, which have the same counts under inversion. Terms involving an absent fixed point or cycle are zero.

| Pattern | Count |
|---|---|
| `axis2` | $2N([L=2]N(q-3)+z(N(q-3)+L))$ |
| `axis1` | $2N(2[L=2]G+[L=1]H)$ |
| `mixed2` | $N([L=2]G+zB)$ |
| `mixed1` | $N(2[L=2]V+[L=1]U)$ |

For each unordered pair of fixed points there is one map per ratio $r\ne0,1$, after ordering the pair once. There are $q^2-1$ nonidentity maps with just one fixed point by the translation chart. Among involutions in odd characteristic one per fixed pair has $L=2$ and $z=N/2$. There are $qN/2$ with $L=0$ and $z=(q+1)/2$, by counting exchanged pairs, each admitting $N/2$ nonsquare choices of $r$ in (2)'s coordinates. In even characteristic the involutions are exactly the nonzero translations in their fixed-point charts, with $L=1,z=q/2$. Other maps without fixed points contribute no coupled solutions. Substitution gives the stated table.

## Independent tests

The [direct program](fiftyfour/framepairs.cpp) enumerates quadratic frames on the first side. It tries every dimension and line on the second side against the necessary rank sum for its own column. It tests the whole resulting second family for independence. A whole plane can reach its rank allowance while **no** line in that plane reaches its own. A pilot that assumed the opposite failed at five. The full census includes those planes.

Conjugation of the relative projectivity relabels both sets of points and changes the quadratic bases invertibly. A change of scale of its representative rescales one anchor coordinate. We use one representative per conjugacy class with the computed class size and normalize the first mixed slope on the first side to one. With coordinates only, there is no such scaling multiplier. The [prime-field driver](fiftyfour/framepairs.py) and [extension-field driver](fiftyfour/extensionframes.py) restore all counts. The latter uses polynomial bases with relations $t^2+t+1$, $t^3+t+1$, $t^2+1$ at sizes 4, 8, 9 respectively.

| $q$ | First frames tested after normalization and independence | Split | Coupled |
|---:|---:|---:|---:|
| 2 | 1 | 6 | 0 |
| 3 | 46 | 444 | 48 |
| 4 | 1,070 | 6,810 | 1,080 |
| 5 | 18,230 | 53,320 | 9,000 |
| 7 | 1,221,220 | 1,136,856 | 179,424 |
| 8 | 6,117,132 | 3,800,244 | 557,424 |
| 9 | 24,776,340 | 10,996,320 | 1,513,440 |

At 3, 5 and 7 the [point generator](fiftyfour/_fourpoints.py) recovers exactly the coupled frame sets from the independent search. At 7, among the chosen representatives, $\sigma x=2x$ gives 36 and $\sigma x=x+1$ gives 42 cases of `mixed1` before the common scale is removed. No smaller field in the census gave that pattern. At 11, 13, 17 and 19 the [structured generator](fiftyfour/involutions.py) checks all four formulas by constructing the choices for each relative class. There was no exhaustive unrestricted frame census at those larger sizes.
