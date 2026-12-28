# Ten slots reveal a matching at the second binary precision

[LVI plan](campaign56_plan.md) · [Odd lattice](campaign55_oddmotion.md) · [Physical populations](campaign55_ulamodd.md) · [Calculation](lvi_pilot/quotients.py) · [Checks](../test_lvi_quotients.py)

Supply all 42 planar products and choose two distinct nonzero normalized shortcut classes up to sign on the ten-slot experiment. **All pairs leave four indistinguishable coordinate vectors modulo two. Modulo four, exactly three pairs inside radius four leave eight instead of four.** These three pairs form a perfect matching. They agree in the size of the ambiguity at every prime and every precision. Nevertheless, their cheapest journeys inside radius four take **2, 6 and 10 swaps**.

## The physical rows

Use the [LV conventions](campaign55_oddmotion.md#integral-coordinates-for-the-odd-part). Take differences of rotation-invariant populations of five occupied sites among ten, odd under reflection with all four-site marginals fixed. Use the four oriented orbit sums from [oddmotion](fiftyfive/oddmotion.py) as columns of $X$. In the [earlier notation](campaign55_ulamodd.md#classifying-the-odd-lattice), $X=HKU$, where
\[
 U=\begin{pmatrix}2&0&2&-1\\0&1&0&0\\-1&-1&1&0\\-1&-1&0&0\end{pmatrix},
 \qquad
 M=\begin{pmatrix}48&24&12&-12\\24&30&-12&0\\12&-12&36&-12\\-60&0&-60&30\end{pmatrix}.
\]
Thus a difference $Xv$ has earlier coordinates $Uv$. The checker uses the unit minor on orbit pairs 0, 1, 3, 7 to solve for $U$, then checks all 252 rows and $|\det U|=1$. The rows of $M$ are planar products 4, 6, 1, 0 in the zero-based [diagram enumeration](fiftyfive/ulamrank.py), applied to $X$. The other products vanish or repeat a signed row. The Smith factors are $6,6,12,60$.

Start in identity order. Swap adjacent positions on the line. At each order any cyclic cut is available. The final five sites $S$ read row $X_S$ by taking the aggregate shortcut offset difference **divided by 256**, using positive parity representatives. Divide over the integers before reducing. The corresponding unscaled offsets vanish modulo four. Complementing $S$ reverses the sign. We allow two readings at one order and free retention along a path. No other shortcut answers enter the pair quotient.

Here are all nonzero rows up to sign. Each representative has minimum movement from identity. For a nonwrapping window $i_0<\cdots<i_4$ this costs $\min_{0\le a\le5}\sum_j |i_j-a-j|$ by stable merging. A wrapping window has a nonwrapping complement. Minimize over all 252 windows of the given signed class.

| Class | Window | Row | Swaps | Coordinates 1 and 3 modulo two |
|---|---|---|---:|---|
| A | 01235 | $(-1,0,0,0)$ | 1 | 10 |
| B | 01236 | $(1,1,0,0)$ | 2 | 10 |
| C | 01246 | $(-1,-2,1,0)$ | 3 | 11 |
| D | 01346 | $(1,1,-1,0)$ | 3 | 11 |
| E | 01256 | $(0,-1,-1,0)$ | 4 | 01 |
| F | 02357 | $(0,2,-3,1)$ | 4 | 01 |
| G | 01357 | $(3,1,2,-1)$ | 5 | 10 |
| H | 01457 | $(-3,-1,-1,1)$ | 5 | 11 |

Every individual supplement gives Smith factors $1,6,6,12$. Yet for the [six prime records](campaign55_ulamodd.md#a-physical-witness), whose earlier coordinates are $e_1$ in one-based notation, $U^{-1}e_1=-e_4$. Within radius four only F among the shortcut classes sees that difference. E and F have the same swap price and the same last column of the table.

## The first plateau detects three blocks

For a pair of rows $Q$, let $L$ be the lattice spanned by the rows of $M$ and $Q$, and $C_Q=\mathbb Z^4/L$. Write $b_j=\log_2|C_Q/2^j C_Q|$ starting at zero. This also counts the bits in the kernel of the combined observations modulo $2^j$ by Smith reduction. We use one ordinary integer quotient. The [Selmer length comparison in II, §§52.10–12](https://raw.githubusercontent.com/openai/math/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/Synthetic-arithmetic-cohomology-II-Comparison-to-Galois-cohomology-December-25-2026/paper.pdf#page=358) motivates the choice of observations.

| Last-column values of the pair | Smith factors | $b_0,b_1,b_2,b_3,\ldots$ |
|---|---|---|
| Equal | $1,1,6,12$ | $0,2,3,3,\ldots$ |
| Distinct | $1,1,6,6$ | $0,2,2,2,\ldots$ |

Indeed the rows of $M/6$ modulo two span the second and fourth coordinate lines. Projecting each supplement modulo that plane gives exactly the last column. A determinant with both supplements and two rows of $M/6$ can be odd precisely when their projections differ. For each of the 28 pairs the following small integer checks finish the argument. The two-row minors of $Q$ have gcd one. The six determinants obtained by adding two rows of $M/6$ have gcd $g=2$ for equal projections and $g=1$ otherwise. Restoring the sixes, the full minors have gcd $36g$ since all other full minors are multiples of $216$. Every three-row minor is divisible by six. Divisibility of successive Smith factors forces the displayed lists.

Thus the partition of the whole menu is ABG, CDH, EF. Restricting to the first radius at which the shortcut instrument can attain full rank gives the matching AB, CD, EF. No readout of the scalar sizes modulo two distinguishes these pairs from the others. The labelled rows themselves can do so once we know the plane from the divided products.

## The price of reaching a plateau

At radius four the exact costs are as follows. Orders may pass other readings without collecting them. A closed trip starts and ends at identity.

| Two requested rows | Open | Closed |
|---|---:|---:|
| AB | 2 | 4 |
| CD | 6 | 10 |
| EF | 10 | 14 |
| Cheapest with $b_2=b_1$ | 3 | 6 |

The cheapest distinct pair, AB, is reached by swaps at zero-based left positions 0, 1. To avoid the additional bit modulo four take 0, 2, 1 for AC. Any such pair needs a row outside AB and therefore an excursion to distance at least three. Reverse the path to close. For EF at caps $4,5,6,7$, the open costs are $10,9,8,7$, and the closed cost stays 14. Even unrestricted travel cannot improve the two costs reached at cap seven. A shorter open trip would remain inside radius six. A closed trip shorter than fourteen would also stay inside six.

For the finite proof search states consisting of the current order and the first requested class retained, initially empty. Recording a visible first class costs zero, a swap costs one. A visible second class completes the task. These states determine every possible continuation. Inversion count $d$ is the exact distance home by removing adjacent inversions, so closing always respects the current cap. Compute shortest paths by processing zero-cost transitions at the front of a deque and unit transitions at the back. A prefix of length $t$ with $t+d>14$ cannot help any closed optimum found. This pruning preserves each open optimum too, since every reported open cost plus its cap is at most 14. The tests replay the words with actual shortcut coefficients at all ten cuts. They also count kernel vectors directly modulo 2, 4, 8, 3 and 5.

## What changes if we forget which side supplied the defect?

An optional control uses two copies of $M$ in the ordinary integral complex
\[
 \mathbb Z^4\xrightarrow{x\mapsto(Mx,0)}\mathbb Z^4\oplus\mathbb Z^4
 \xrightarrow{(y,z)\mapsto Mz}\mathbb Z^4.
\]
Write $P=\operatorname{coker}M$. The middle cohomology after reduction modulo $2^j$ is
$B_j=P/2^jP\oplus P[2^j]$. For the second summand take $z$ with $Mz=2^j w$ and record $[w]$. This is an isomorphism by injectivity of $M$ over the integers. Downward reduction acts by reduction and doubling, upward doubling by doubling and inclusion. Each side alone has the same length at every level. The total binary lengths are $0,8,12,12,\ldots$.

Retain both arrows and the two abstract group types, forgetting the coordinates and splitting. Even though the sizes have stopped growing, the first subgroup in $B_2$ needs level four to locate intrinsically. On one order-four cyclic block on each side, levels $1\le j\le3$ admit the shear $(x,y)\mapsto(x,y+2^{3-j}x)$, acting identically elsewhere. This commutes with both arrows and moves $(1,0)$ at level two to $(1,2)$. At level four the image of descent to level two and the kernel of ascent from level two both identify the first subgroup. This illustrates the mechanism of Proposition 52.22 of II on finite modules. Keeping the original labelled chain already identifies the subgroup. No arithmetic Selmer group is computed here.

**For LVI**, price a route that kills the longest remaining cyclic block at twelve and fourteen sites. Predict the required pair or larger set from the projected rows before a search. In reverse compare the shortest actual journeys for supplements with identical Smith factors and test whether a lost read changes the first plateau. The ten-slot matching supplies a positive test for the arithmetic prediction and a counterexample to inferring motion prices from the entire length tower.
