# Campaign XXI · Recovery from partial observations

[Campaign report](campaign21.md) · [Earlier arithmetic results](campaign20_math.md) · [Tests](../test_composition21.py)

## H. No real scalar in the two-reading plane suffices

[Integer verifier](twentyone/fox.py) · [Same-sign predictors](twentyone/fox_path.txt) · [Opposite-sign predictors](twentyone/fox_opposite.txt) · [All interval bounds](../artifacts/campaign21/fox.json)

Use the [six-mode convention](campaign20_plan.md#2-fox-h--two-more-scalars-suffice-on-six-modes). Keep $M_0,M_1$ and write $A,B$ for the scalar readings of $M_2$ with weights $(1,1,1,5,11)$ and $(3,5,6,5,3)$ in radicand order $1,2,3,5,6$.

**For every real pair $(a,b)$ there are two different products, each of two strictly positive linear forms, agreeing on $M_0,M_1$ and $aA+bB$.** Here positivity means that all coefficients of each factor are positive. Since the pilot proved recovery with both readings, the minimum additional dimension **inside this plane** is two.

The two products may depend on the scalar. A single pair colliding on the whole plane would contradict the pilot. The argument leaves open other single readings outside this plane and collisions with unbounded rational factors.

### Reduction to two closed intervals

For a nonzero pair, divide by $|a|+|b|$ and allow a common sign change. It suffices to cover
$$
 (1-s)A+\epsilon s B,\qquad 0\le s\le1,\qquad \epsilon\in\{1,-1\}.
$$
The zero reading follows from either endpoint. Let $F(y)$ be the 21 coefficients of $PQ-RS$ in the six variables, with $y$ the concatenation of the four six-vectors of coefficients. Off-diagonal coefficients include both terms. The first 16 observation rows have rank 13. Select independent rows in order. With both scalar rows the rank is 15. Every point on either interval gives 14 independent linear observations of $F$.

### A rational certificate for a continuum

Use $D=65536$ and $S_0=10^{14}$. A predictor file row stores an integer parameter numerator, 24 integer factor coordinates in units of $1/S_0$, and the 14 coordinate indices allowed to vary on the outgoing interval. A row without indices ends a chain. A new chain may start at the same parameter with different factors. All intervals are closed.

For neighbours $(i,x),(j,y)$ put $u=x+y$, $v=y-x$, and take $-1\le z\le1$. In integer units the predictor is $u+zv$, and
$$
 s=\frac{i+j+(j-i)z}{2D}.
$$
Divide factor coordinates by $2S_0$ when returning to the original units. The observations form a matrix $C+zE$ where only the scalar row, scaled by $2D$, varies. Let $L$ insert corrections at the 14 chosen coordinates. Set $J=F'(u)$ and $H=F'(v)$. Fraction-free elimination supplies an integer matrix $W$ and $d>0$. With $P=WC,Q=WE$ the verifier checks $PJL=dI$ exactly. In particular $W$ is invertible.

For each fixed $z$ solve for a correction $h$ by iterating
$$
 h\longmapsto h-d^{-1}(P+zQ)F(u+zv+Lh).
$$
All bounds use the maximum norm. Let $f_0=F(u)$, $f_1=Jv$, $f_2=F(v)$. The following three integers suffice.

* $\beta$ is the largest row sum of absolute values across the four vectors $Pf_0,Pf_1+Qf_0,Pf_2+Qf_1,Qf_2$. This bounds the residual numerator on the whole interval by the triangle inequality.
* $l$ is the largest row sum of $|(PH+QJ)L|+|QHL|$, with entrywise absolute values. This bounds the linear error left after cancelling the identity.
* $K$ is four times the largest row sum of $|P|+|Q|$. Each component of $F$ has at most four signed bilinear terms, so the quadratic remainder on the cube of radius $r$ costs at most $Kr^2$, and its derivative costs at most $2Kr$.

Set $r=1+\lfloor 2\beta/d\rfloor$. The test $2(l+Kr)<d$ implies both
$$
 (\beta+lr+Kr^2)/d<r,\qquad (l+2Kr)/d<1.
$$
The map is a contraction of the closed cube into itself, uniformly for **every** $z$. Its fixed point cancels all observation differences. For positivity and strict difference compute $l_i'=u_i-|v_i|-r$ and $h_i'=u_i+|v_i|+r$. Check all $l_i'>0$ and $l_{12}'l_{18}'-h_0'h_6'>0$ using zero-based indices. Thus the second product has a strictly larger coefficient of $X_1^2$ even after correction.

| Sign | Intervals | Largest upward-rounded $(l+Kr)/d$ | Lower bound on every coordinate | Lower bound on coefficient gap |
|---|---:|---:|---:|---:|
| $+$ | 1,299 | 0.499989 | 0.163 | 0.235 |
| $-$ | 3,793 | 0.499922 | 0.00031 | 0.934 |

The verifier reads all predictor rows, checks interval continuity in the parameter and records $i,j,r,\lceil 10^6(l+Kr)/d\rceil$, the minimum lower endpoint and the gap numerator. To discover the predictors I used least squares on logarithms of positive factors, fixing the coefficient gap near one, then continued in the parameter by small least-squares corrections and shortened steps until the integer test passed. The negative path uses three chains with joins at $3/8$ and $5/8$. No floating-point solver or choice of stopping tolerance enters verification.

### Gradient observations and perturbations outside the plane

Append the six rows for the gradient at $(1,2,3,4,5,6)$ to the base observations. On a column $X_iX_j$ the row indexed by $k$ equals $[i=k]j+[j=k]i$. The base, base plus $A,B$, base plus gradient, and base plus both have ranks $13,15,15,15$. Thus a scalar of this gradient differs from a linear combination of $A,B$ only by an already measured row. **No single scalar of that gradient suffices.**

The obstruction also persists when the normalized scalar row on the 21 product coefficients is perturbed by an arbitrary real row of entrywise magnitude at most $10^{-14}$. The normalization here is $(1-s)A+\epsilon sB$ in the original coefficient coordinates. This is a sufficient radius, with no optimality claim.

Indeed, put $M=\max_i h_i'$ and $G=2D\max_j |W_{j,14}|$, indexing the last column of $W$ from one. A perturbation bounded by $\eta$ adds at most $84GM^2\eta$ to the numerator of the map and $168GM\eta$ to that of its derivative on the cube. These constants count 21 entries, at most four products per entry, and two derivative terms per product. The verifier records the least nonnegative integer $k$ per interval for which
$$
 84GM^2 < 10^k\{dr-\beta-(l+Kr)r\},\qquad
 168GM < 10^k\{d-2(l+Kr)\}.
$$
The largest $k$ over the two chains gives the stated uniform radius. The strict bounds keep both the self-map and contraction conditions, with the original positivity and coefficient-gap checks unchanged. The last field of each archived interval is $k$.

## G. Equal nullities and a three-position obstruction

[Direction code](twentyone/wires.py) · [Shapes, cells, all ideal prices and witnesses](../artifacts/campaign21/wires.json) · [Ideal formula](campaign17_math.md#g-direction-records)

A staircase on the six-by-six grid gives a distinguished block. Split the complement into blocks strictly smaller than it. For the degree-six evaluation matroid record cyclic size $c$, cyclic rank $r$ and the number $k$ of coloops. The previous menu kept one shape per *total* size and rank. These two numbers can conceal different cyclic parts. Enumerating all weakly decreasing heights in $0,\ldots,6$ and keeping distinct triples gives **45 free types** with $k>0$.

For a fixed background polynomial $P$ and free types $(c_i,r_i,k_i)$, a cell indexed by $J$ has polynomial
$$
 P(z)\prod_{i\in J} k_i z
 \prod_{i\notin J}(1+(r_i-1)z+(c_i-r_i)z^2).
$$
Demand is evaluation at one and capacity is the sum of coefficients through allowance $b$. For each nonempty downward closed set of cells take the ceiling of total demand divided by total capacity. The maximum is the separate wire price. Each trial uses $b=n$. The witnesses also run the max-flow solver, recompute the profiles from the partitions and reprice after grouping equal types.

### Two positions

Use all 1,035 unordered pairs with repetition on each [XVIII background](eighteen/wires.py). Of these, 139 have identical cyclic size and rank, 150 have equal nullity and distinct cyclic ranks, and 746 have unequal nullities. The entries count strict increases above the box price.

| Background | Identical cyclic pair | Equal nullity, different rank | Unequal nullity |
|---|---:|---:|---:|
| 1 | 10 | 9 | 0 |
| 2 | 9 | 8 | 0 |
| 3 | 6 | 0 | 0 |

For example, append $(18,17,4)$ and $(20,19,7)$ to background 1. Their shapes are $(6,6,6,4,0,0)$ and $(6,6,5,5,3,2)$. At thirteen copies the excesses of demand over twice capacity, in binary mask order, are
$$
 -61\,729\,553\,890,\quad22\,490\,652\,000,\quad42\,735\,777\,224,\quad-6\,754\,272\,448.
$$
All four boxes cost at most two. The ideal omitting the double-coloop cell has positive excess $3\,496\,875\,334$ and costs three. Thus the unequal-nullity hypothesis of [XX](campaign20_math.md#g-unequal-cyclic-nullities-force-equality-with-the-box-bound) cannot be weakened to unequal cyclic ranks.

### Three positions

Use twelve fixed blocks with sizes $30,33,34,34,36,36,5,6,8,10,11,12$, rank 24 for size 30 and rank $\min(c,26)$ for the others. I selected this background by searching for negative excess at the origin and positive excess at the three singleton cells. The subsequent census is conditional on that choice.

There are 16,215 unordered free triples. Scan all 19 nonempty ideals in each. Mark each coordinate which is either always zero or may be freely switched in every selected cell. An ideal with a marked coordinate factors as a lower-dimensional ideal times a singleton or a full two-point chain. In the archive each winning triple has four maximum prices indexed by the number of such coordinates. Zero means that class is empty.

Exactly two triples beat the box bound. All three cyclic types are $(18,17)$, with coloop counts $(1,1,3)$ or $(1,2,2)$. For the first triple the only violating ideals have cell masks $\{0,1,2,4\}$ and $\{0,1,2,3,4\}$. Their excesses at two states are $86\,934\,549\,060$ and $42\,783\,279\,812$. Both require three states. **Every ideal factoring off even one coordinate costs at most two.** This is a genuine three-position obstruction. No minimal length claim follows.

## J. Adaptive probes of a signed current coefficient

[Solver and matrix checks](twentyone/chiral.py) · [Depth distributions](../artifacts/campaign21/chiral.json) · [Signed slot convention](campaign20.md)

Give a consumer set $U$ price $\sum_{i\in U}w_i$. Summing the signed coefficient over the same $(T,U)$ records as XX gives, for support $D$ of size $k$ and ordered pair $i,j$,
$$
 v=(w_i-w_j)2^{k-2}3^{m-k}.
$$
Indeed, in the sum of the signed singleton indicators times the price, the terms of every other label cancel in pairs. Equal slots give the zero state. An attachment at $h$ preserves the magnitude if $h\in D$ and multiplies it by $2/3$ otherwise. Left attachment reverses the sign. Thus after the free first reading, a singleton probe answers one membership question. The rule works on fresh copies or sequentially by using the ratio to the preceding nonzero reading. A new label is queried at most once.

For a fixed initial $v\ne0$, the visible states are the distinct supports producing it. Equal supports have the same continuation under any series of these attachments. For a family of candidate supports take one plus the minimum over splitting labels of the maximum of the two child depths, with zero at a singleton. For fixed probes find a smallest mask meeting every pairwise symmetric difference within each fibre simultaneously.

| Weights | Worst adaptive depth | Minimum fixed count | Identifies the ordered pair |
|---|---:|---:|---|
| $2^i$ | $m-2$ for $m\ge3$ | $m$ for $m\ge5$ | Yes |
| $5^i$ | $m-3$ for $m\ge3$ | $m-1$ for $m\ge4$ | Yes |
| $i+1$ | $m$ for $m\ge4$ | $m$ for $m\ge4$ | Can lose it |

### Why these counts hold for all indicated lengths

**Binary weights.** The sign fixes the orientation. For the unsigned pair $(j,j+d)$ the magnitude is $2^{j+k-2}(2^d-1)3^{m-k}$. At a fixed reading, a larger gap $d'$ requires a larger support by $h>0$ and
$$
 (2^{d'}-1)/(2^d-1)=3^h.
$$
Divisibility gives $d\mid d'$ by reducing the exponent modulo $d$. No even $d$ can start such a pair. With $q=2^d\equiv1\bmod3$ the quotient forces $3\mid d'/d$, so it contains $q^2+q+1>3$, congruent to 3 modulo 9. For odd $d$ the larger $d'$ must be even. Thus at most two candidate pairs occur. If $h=1$, the equation forces $d=1,d'=2$ by $2^d(3-2^{d'-d})=2$. The pairs then share their upper label by the power of two in the reading.

With one pair known, the support size is known, so at most $m-3$ probes suffice. For two pairs let $L$ be their union and query its complement. The two possible counts inside $L$ differ by $h\ge |L|-2$ and both are at least two. If both remain possible, the smaller is exactly its pair and the larger is all of $L$, separated by one probe. Otherwise the known size and forced pair need at most $|L|-3$ more probes. This gives $m-2$. Conversely compare the full support at $(0,2)$ with every support missing one label outside $(1,2)$ at pair $(1,2)$. All initial readings agree, forcing all $m-2$ questions on the full-support path. XX gives the fixed-probe lower bound.

**Powers of five.** The valuation at five gives the smaller label $j$. A collision of gaps $d<d'$ requires $(5^{d'}-1)/(5^d-1)=(3/2)^h$ with $h>0$. Taking valuations at two gives $h=v_2(d)-v_2(d')\le\log_2 d$, since $v_2(5^d-1)=2+v_2(d)$ by successive squaring. But $3^h\equiv2^h\bmod 5^d$. For $d=1$ the first bound already rules out $h>0$. For $d\ge2$ the positive difference is less than $5^d$ since $3^h\le d^{\log_2 3}<5^d$. So the reading determines the pair and size. One unknown missing label among $m-2$ possibilities gives the sharp adaptive lower bound $m-3$. Any two labels omitted by fixed probes can be exchanged while keeping a disjoint pair fixed when $m\ge4$. Knowing the size makes $m-1$ fixed probes sufficient.

**Linear weights.** At full support use pair $(0,3)$. For every possible single deletion a gap-two pair survives, since $(0,2)$ and $(1,3)$ are disjoint. The initial reading is unchanged when using that pair and deleting the label. The full-support path needs every probe. Even all probes can leave equal-gap ordered pairs on the same support indistinguishable.

The exact finite solver checks $3\le m\le8$. For each price at five labels the independent matrix replay covers 26,375 records including repetitions, left and right attachments and signed Jacobi sums. The separate Walsh matrix-unit controls check 360 disjoint exchanges, 72 with both contractions nonzero, and 360 overlapping Jacobi triples. These conclusions concern the specified current coefficient and its singleton continuations.
