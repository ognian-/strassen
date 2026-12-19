# Campaign XX · Arithmetic and continuation tests

[Campaign and reproduction](campaign20.md) · [Assessment](campaign20_plan.md) · [Archive](../artifacts/campaign20) · [Checks](../test_composition20.py)

## H. Three orders are sharp for seven Fox H modes

[Clock convention](campaign19_math.md#which-mode-operations-preserve-the-data) · [Computation](twenty/fox.py) · [Certificates](../artifacts/campaign20/fox.json)

**For products of two nonnegative real linear forms in seven modes, the first three full formal radical orders determine the product. Two can fail.** As in XIX, the object recovered is the quadratic polynomial. Factor rescaling and exchange remain invisible.

Use the coefficient of each square-free radical in
$$
 M_k(Q)=\sum_{1\le i\le j\le 7}[X_iX_j]Q\,(i+j)^k(\sqrt i+\sqrt j-\sqrt{i+j}).
$$
The ten channels are indexed by $1,2,3,5,6,7,10,11,13,14$. For the 28 ordinary quadratic coefficients the cumulative ranks starting at order zero are $10,16,22,25,27,28,28$. The observation kernel maps under $Q\mapsto\nabla Q(z)$, $z=(1,\ldots,7)$, to a space of dimension two after two orders and zero after three. These are rational elimination results.

Take a basis of the six-dimensional kernel after three orders and write the Hessian of its general member as $G(a)$, linear in six parameters. The following table gives **evaluation ranks modulo 1009**. The cubic generators are three-by-three minors on the first six coordinates, using all row and column triples up to transposition. Retain the 50 independent columns when forming their multiples.

| Degree | Evaluation columns | Rank | Dimension of all forms |
|---:|---|---:|---:|
| 3 | Minors | 50 | 56 |
| 4 | Minors times variables | 125 | 126 |
| 5 | Minors times quadratic monomials | **252** | **252** |

For degree $d$ evaluate at all nonnegative integral six-tuples of sum $d$. Each selected column is indexed in the order of the [generator](twenty/fox.py), with the monomial as outer index. A nonsingular evaluation matrix modulo a prime proves rational linear independence. The quintic columns therefore span all homogeneous quintics, including every pure fifth power. If the minors vanish, $a=0$. Thus every nonzero kernel member has Hessian rank at least three. The two lower modular ranks alone would give no upper bound in characteristic zero. An [independent check](../test_composition20.py) forms the archived quintics again using explicit three-by-three determinant expansions. It evaluates them at 255 new points with seed 2020 and obtains rank 252 modulo 1013 as well.

Two colliding products have equal gradient at $z$ and the same value there. Value zero forces both products to vanish by nonnegativity. Otherwise divide each factor by its value there. After removing the common scalar the two sums of normalized factors coincide by the gradient equality. The identity $4AB=(A+B)^2-(A-B)^2$ gives a difference of Hessian rank at most two. The quintic certificate forces equality. Conversely a six-mode positive collision from XIX, padded by zeros, is a seven-mode nonnegative collision through two orders. The extra channels vanish on that embedding.

### A single additional reading on six modes

The [pilot](campaign20_plan.md#2-fox-h--two-more-scalars-suffice-on-six-modes) recovered the product from $M_0,M_1$ and two scalars of $M_2$. Keep the same five entries in radicand order $1,2,3,5,6$. **Each of those two scalar readings used alone fails, as does each of the five individual entries.** Every tested map has linear rank 14, and every collision has four strictly positive factors. Whether some other single linear combination works on the product locus remains open.

The seven [numerical starting points](twenty/fox_seeds.txt) came from nonlinear least squares in logarithmic coordinates with the second product's $X_1^2$ coefficient larger by one. The proof uses the saved decimals as rational numbers. For each reading choose the independent observation equations for equality of the two products. Use 14 variable columns from pivoting and hold the other ten fixed. Five rational Newton corrections with rounding give a centre $c$. The archive gives each centre and column selection. Recompute the exact inverse $B$ of this square Jacobian and verify its matrix product.

In the maximum norm, put $\beta=\|BF(c)\|$, $K=\|B\|$, and let $L$ be four times the largest absolute observation row sum. Each coefficient of the difference of products contributes at most four products of displacements, so the quadratic remainder is bounded by $Lr^2$ on the radius-$r$ cube. Its derivative has norm at most $2Lr$. At $r=10^{-18}$ all seven checks give
$$
 \beta+KLr^2<r,\qquad 2KLr<1.
$$
Thus the fixed-Jacobian Newton map is a contraction of the closed cube into itself. Each cube lies in the positive orthant and has a strictly positive lower bound for the difference of the two $X_1^2$ coefficients. The exact zero in each cube is a real existence certificate. The rounded centre itself is only an approximation.

### Two orders with a bounded factor

The [height-five scan](twenty/pencil.cpp) runs over 45,801 primitive nonnegative integer vectors in six dimensions with entries at most five. For each $u$ let $A_u$ take a variable partner to the 13 independent two-order observations of their product. Every $A_u$ has rank six modulo 10007. Among 1,048,842,900 distinct unordered pairs, 1,048,842,899 reach rank eleven modulo that prime. **One modular rank drop disappears over the rationals.** The [exception](../artifacts/campaign20/pencil.json) has little-endian base-six codes 194 and 51. The exact rational check on all observation rows also gives rank eleven.

Commutativity gives the relation $(v,-u)$ on $[A_u,A_v]$ and hence exhausts its kernel. If $A_u x=A_v y$ then $x=av,y=au$. Equal fixed factors use injectivity. This proves product recovery with one bounded primitive factor per side, allowing arbitrary real partners and rescaling. Unbounded rational factors on both sides are still open.

## G. Unequal cyclic nullities force equality with the box bound

[Ideal formula](campaign17_math.md#g-direction-records) · [Search](twenty/wires.cpp) · [Future prices](twenty/wires.py) · [Records](../artifacts/campaign20/wires.json)

Keep two positions with coloops as in [XIX](campaign19_math.md#g-shortest-example-in-a-two-position-family). All remaining positions have zero coloops. Write $c_i,r_i$ for the cyclic size and rank at free position $i$, $d_i=c_i-r_i$ for its nullity, and $g_i=1+(r_i-1)z+d_i z^2$. The new finite panel keeps $(18,17)$ with one through nine coloops and varies the other cyclic pair over $(23,21),(24,21),(28,24),(29,24),(30,24)$ with its available positive coloop counts. The 35 background types give $\binom{n+32}{n-2}$ multisets at length $n$. Screening every length 2 through 12 found no gap.

**The absence of a gap holds at all lengths when $1\le d_1<d_2$ and $r_1-1\ge d_1$, for any background with log-concave coefficients and no internal zeros.** This includes every unequal pair among these six cyclic types. The earlier separation with equal nullities survives.

Let $P$ denote the background polynomial, $L=P(1)$ and $p_j=[z^j]P$ with zero extension. For one allowance $b$ write $A,B,C,D$ for the coefficient sums through $b$ of $Pg_1g_2,zPg_2,zPg_1,z^2P$. With $x,y$ coloops the four cell demands and dimensions are
$$
 (c_1c_2L,A),\quad (xc_2 L,xB),\quad (yc_1L,yC),\quad (xyL,xyD).
$$
At the rounded box price $s$ subtract $s$ times dimension from each demand. If the only nonrectangular ideal (all except the last cell) violates the price, both single-cell excesses are strictly positive and the final one strictly negative, while the first is nonpositive. In particular $C<c_1D$ and $A>c_2C$. The first inequality gives
$$
 p_{b-1}<d_1p_{b-2}.
$$
Hence $p_{b-2}>0$, and log-concavity implies $p_b\le d_1p_{b-1}$. Let $q_j=[z^j]Pg_1$. With $a=r_1-1$,
$$
 q_b=p_b+a p_{b-1}+d_1 p_{b-2}
 \le d_1(p_{b-1}+a p_{b-2})+a p_{b-2}
 \le (d_1+1)q_{b-1}.
$$
Yet $A-c_2C=q_b-d_2q_{b-1}$ must be positive, impossible for integer $d_2>d_1$. Every background factor has $(r-1)^2\ge c-r$. Convolution preserves this form of log-concavity because the nonnegative Toeplitz matrices have nonnegative two-row minors (successive nonzero coefficient ratios decrease weakly), and Cauchy–Binet preserves the minor signs under multiplication. Their supports are intervals. This proof uses only the four cells of the stated two-position problem.

### How much profile information to keep

For nonnegative degree profiles and future allowances $0\le b\le B$, keep each cell's total demand and coefficients through degree $B$. Totals multiply, and coefficients of a product through degree $B$ use only these prefixes. This supplies every cell capacity for any future product and hence every ideal price in range. The order and identities of the cells still matter.

On the 630 unordered pairs of fixed types, append each of the 35 fixed types separately. The table counts distinct summaries, and distinct vectors of future prices across all those append operations.

| $B$ | Current prices | Total and coefficient prefix | Future prices |
|---:|---:|---:|---:|
| 0 | 343 | 343 | 343 |
| 1 | 483 | 601 | 601 |
| 2 | 546 | 630 | 629 |
| 3 | 558 | 630 | 629 |
| 4 | 558 | 630 | 630 |

The histories $(2,2),(6,6)$ and $(3,3),(4,4)$ both cost $12,2,1,1,1$. Appending $(2,2)$ makes the allowance-one prices 3 and 4. The prefix is sufficient. Minimality depends on which futures are allowed.

## F. Five added digit bases and the base-48 identity

[Search](twenty/digits.cpp) · [Control replay](twenty/digits.py) · [Weighted counts](../artifacts/campaign20/digits.json) · [RDIC](twenty/rdic.py) · [Deletion results](../artifacts/campaign20/rdic.json)

### A staged census

Use the [XVII quotient](seventeen/digits.py) on the two original witnesses. Arrival is the first of the three lifted flag levels containing the specified functional. Code 4 means absent through level three. A strict improvement requires smaller arrival than **every** four-element subset. Repeating a row-module class cannot improve its four-subset with that repetition removed.

The 428 classes of bases from 2 through 13,631,488 give 116,910,840,760 distinct-class quintuples. Retrieve pair arrivals, form triple and quadruple tables, and index decreasing quadruples by $\binom i4+\binom j3+\binom k2+l$. For each descending triple store a bit for each smaller fourth index whose arrival exceeds one. A fifth index survives precisely when the original quadruple and the four other quadruples all exceed one. Intersect the four bitsets to get the candidates. Of 8,346,743,779 survivors, 117,795,125 require the full lift. If a subset arrives at two, a binary span check suffices. For higher thresholds use unit elimination modulo eight followed by division of even residuals. The weighted count at 1 to 1 is recovered by subtracting the other cases from the elementary symmetric polynomial of degree five in the class sizes.

| Best four | Five | Weighted strict gains | One example |
|---:|---:|---:|---|
| 2 | 1 | 12,042,578,401 | 21, 24, 25, 45, 47 |
| 3 | 1 | 13,092,875 | 79, 84, 133, 156, 172 |
| 3 | 2 | 7,479,675 | 25, 68, 70, 201, 214 |
| 4 | 1 | 8,898,640 | 25, 70, 84, 157, 190 |
| 4 | 2 | 4,700,411 | 84, 133, 178, 190, 402 |
| 4 | 3 | 2,131,248 | 133, 153, 178, 190, 402 |

The total **12,078,881,250** counts unordered choices of distinct actual bases. Each example and all its four-subsets were checked on the original observations of both witnesses. The screen uses about 2.2 GB for tables.

### Addressed deletion

At centre 3,085,553 use the [XVIII certificate](../artifacts/campaign18/rdic.json) with zero-based row indices. The functional has binary mask 20. The combination $-3R_{10,3}-R_{12,3}+R_{48,1}$ equals twice this functional modulo four.

Each row has 46 columns. For each reflected column pair $(a,b)$ retain $a+b,a-b$ modulo eight and the high bit of $a\bmod 8$. Their sum determines $2a$ modulo eight, hence the low two bits of $a$. Restore the high bit and subtract from the sum to get $b$. This costs seven bits per pair in that representation. Without the high bit $(0,0)$ and $(4,4)$ collide. The two residues have equal parity, so one parity bit of the second can be omitted. This gives six bits, exactly the raw information cost. Keep the individual base and row addresses throughout.

Append 48 to each nonempty selection of the six old axes. Delete zero, one or two distinct addressed rows. Recompute separate and joint flags after decoding. The two levels share literal proof counts. An alternate recovery means the target still belongs to the joint flag after the literal proof ceases to apply. No separate flag recovered it.

| Deleted | Cases per level | Literal | Other at level 2 | Other at level 3 |
|---:|---:|---:|---:|---:|
| 0 | 63 | 16 | 0 | 0 |
| 1 | 1,693 | 456 | 8 | 24 |
| 2 | 25,677 | 7,180 | 276 | 796 |

## I. Changing the union panel

[Decoder and acquisition](twenty/union.py) · [Splitting pairs](../artifacts/campaign20/union.json) · [Measurements](../artifacts/campaign20/union-seconds.json)

Use the [complement-support theorem](campaign20_plan.md#3-a-common-calculation-for-arriving-unions-and-jones-prices) for each fixed function. For insertions the state is the union of the unhit supports. For insertions and clears keep membership of every essential variable. The decoder constructs each insertion transition from a representative and verifies it on every member of its class. It checks every single clear and runs 61,440 arbitrary mask queries, including the empty mask. The 240 panels have 3,951 insertion states and 11,474 editable states in total.

Acquire the actual lifted flags jointly on 23,670 ordered axis tuples within centres and form all panel tables by subset summation. For each key sort the first arrival of every client by round, then by panel index. Removing owners successively gives 37,530 reassignments before the last uses expire. Recomputing minima after each removal checks the successor. This list is needed to charge the right client even when scalar answers stay fixed.

Switching depth 2 and 3 changed 26 tables, requiring zero new lifted keys. In eight panels equal insertion states split on the new value. The same count applies to equal editable states. Replacing the final axis by one above the largest extra base at that centre added 8,320 keys, changed 109 tables, and split 68 insertion and 63 editable summaries. For example, on panel 24, masks 128 and 137 are equivalent for both tasks. Replacing 43 by 56 sends the shared zero to 0 and $-256$. For these transfers one can retain the original mask and use the new table built from the lifted data.

One run spent 6.37 seconds acquiring and verifying the original tables, 0.77 tracking owners, 0.34 constructing and checking transitions and 0.15 replaying edits. Rebuilding for depth changes took 0.29 seconds and for axis changes 1.85 seconds. These timings include Python checks and depend on the machine.
