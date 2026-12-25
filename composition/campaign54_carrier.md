# Campaign LIV · Geometry and damage on a reference product

[Assessment](campaign54_hodge.md) · [Actual CM targets](campaign54_cm.md) · [Product checker](fiftyfour/areas.py) · [Moment checker](fiftyfour/readings.py) · [Integer redundancy](fiftyfour/spares.py) · [Paid restoration](fiftyfour/restore.cpp)

The [440–442 receivers](campaign54_hodge.md#what-is-still-gated-by-source-material) are still missing their computational operands. All results below are unconditional on the specified reference geometry. None tests an octic input or implies the reported cycle multipliers. The new [CM example](campaign54_cm.md) is a separate calculation on a named target.

## Moving one area turns every moving direction by the same angle

On $M$ projective lines write $V_p(M)$ for the ordinary primitive part in degree $2p$, $0\le 2p\le M$, represented in the squarefree point basis. Take it to be zero above the middle. At equal areas it is the kernel of deletion $D$, the transpose of insertion $U$. In fact $V_p=\ker U^{M-2p+1}$ in this range. Here is a direct proof. From $DU-UD=(M-2p)I$ one obtains
\[
           DU^jv=j(M-2p-j+1)U^{j-1}v\quad (Dv=0).
\]
Taking inner products gives the stated vanishing and no earlier one. Splitting each degree into $\ker D$ and the image of $U$ yields an orthogonal decomposition into these strings by the same formula. All strings started earlier still survive at this power. Below the middle $U$ is injective by the squared norm identity.

A basis of $V_p$ over the integers is indexed by words with $p$ closings and nonnegative prefix heights. Pair each closing with the last unused opening. Use the product of the closing class minus the opening class over all the pairs. It is killed by $D$ and has a unit leading coefficient at the set of closing indices, using binary mask order. The count by first bad prefix reflection is $\binom Mp-\binom M{p-1}$, the required rank. This proves an integral basis at *every* such degree, including the empty product. The zero-sum subspace has dimension $\binom Mp-1$ and already differs at $(4,2)$. The [all-degree check](../artifacts/campaign54/areas.json) verifies all 2–12 line carriers, the two endpoints, multiplication counts, complement duality, the commutator and all projectors. Its tuples give the primitive and zero-sum ranks followed, where applicable, by the fixed and moving dimensions and $k$ below. It also checks a cyclic slot correspondence and the failure to commute with a specified doubled matrix unit.

For areas $A_i>0$ the polarization is $\sum A_i h_i$. The new primitive space is obtained by multiplying each row $S$ by $A_S=\prod_{i\in S}A_i$, a diagonal conjugacy of insertion. The product metric on the normalized cohomology basis is diagonal with entries $\prod_i A_i/A_S^2$, by taking products of the norms of the constant and normalized volume forms. In particular orthogonality to the polarization power uses weights proportional to $1/A_S$. Fix the original unit metric when measuring the angle of motion. In the varying product metric the row scaling is a similarity.

Let just the last area change to $q$. Put $n=M-1$, $k=M-2p+1$ for $p>0$. There is an orthogonal splitting into
\[
         V_p(n),\qquad \{U y-k q h_M y:y\in V_{p-1}(n)\}.
\]
Indeed $DUy=k y$ on the first $n$ lines. The two parts are orthogonal and have the right total dimension. Since $\langle Uy,Uz\rangle=k\langle y,z\rangle$, every principal cosine on the moving summand, relative to area one, is
\[
                  \frac{1+kq}{\sqrt{(1+k)(1+kq^2)}}.
\]
At twelve lines and degree six all 132 move with $k=1$. At degree five, 132 stay and 165 move with $k=3$. The [evidence](../artifacts/campaign54/areas.json) checks exact Gram identities at $3/2$ and real singular values at $3/2,\sqrt2,7$ through eight lines.

**The integral change differs from the real motion.** For $x+h_M z$ the equations are $Dx=-z/q$, $Dz=0$. Projection onto $z$ at $q=1$ surjects integrally onto $V_{p-1}(n)$, since each partial matching there has an unmatched label to pair with $M$. Its kernel is the first summand. Choose these integral lifts $x_y+h_M y$. For $q=a/b$ reduced positive the saturated moving lifts are $b x_y+a h_M y$, along with the unchanged integer kernel. Indeed an integral solution must have $a\mid z$ coordinatewise and the divided vector stays primitive. Simply clearing $b$ on *all* columns loses index $b^{\dim V_p(n)}$. In the middle that loss disappears and the intersection form scales by $ab$, since each complementary monomial uses the last label once. For irrational $q$, rational solutions force $z=0$. In the middle no nonzero rational primitive survives, even for arbitrarily small irrational perturbations.

## Moments, labels and actual derivatives

[Exact matrices and recovery witnesses](../artifacts/campaign54/readings.json) preserve the domain lattice. The falling products at spacing $h$ give the [unit transformations](campaign54_hodge.md#unconditional-work-alongside-the-replays) with diagonal $h^k k!$. The checker computes the two inverses and both products through $d=37$. A tensor on grids $(3+2j)_{j<4}$ and $(-5+3j)_{j<3}$ has the Smith factors
\[
       1,1,2,6,6,12,24,72,144,144,144,864.
\]
Take the products of the diagonal entries, then sort valuations separately. On two identical grids symmetric invariants and symmetric coinvariants inherit integral unit transformations on their own bases. Both yield the products indexed by $i\le j$. The canonical map between those two bases doubles off-diagonal orbit sums. Averaging cannot be used integrally there.

For additive forgetting $F(e_i\otimes e_j)=e_{i+j}$, the binomial transformations satisfy $B_7 F=F(B_4\otimes B_4)$ by Vandermonde convolution. This preserves the sum chart and loses $e_0\otimes e_1-e_1\otimes e_0$ forever. A single named coefficient read separates those two tensors. On the reciprocal grid $2+1/t$, $t=3,5,7,9,11$, translate back first. Restricting input weights to multiples of $t^4$ reverses the ordinary five power rows and gives $1,2,8,48,384$. Keeping the inputs and clearing the output of order $k$ by $3465^k$ gives $1,2,9240,64033200,5325000912000$. These are different maps. The conditioning column is numerical only. On the separate eight-point example rescaling the reciprocal coordinates changes the indicated condition number from about $7.4\cdot10^{15}$ to $2.4\cdot10^5$. No rational assertion uses logarithmic or floating-point nodes.

**Sparse measurements.** With at most $K$ distinct unknown addresses and nonzero weights, $2K$ exact moments suffice and the uniform bound is sharp. The Hankel rank gives $d\le K$ since the Vandermonde matrix has full column rank and its transpose is onto. The leading $d$ square is invertible. Solve its recurrence, recover the distinct roots and invert the evaluation matrix. The alternating weights $(-1)^j\binom{2K-1}j$ at $j=0,\ldots,2K-1$ give two positive $K$-atom measures agreeing through degree $2K-2$, first differing by $-(2K-1)!$. Known support of size $d$ needs just $d$ independent linear readings for arbitrary weights.

For prescribed Hasse functionals of orders $0,\ldots,m_i-1$ at each node, the same argument works with total order $d=\sum m_i$ and top coefficients nonzero. The Hankel matrix factors through the confluent Vandermonde and blocks with entry $a_{i,r+s}$, zero past the last degree. These blocks have a nonzero antidiagonal and are invertible. The determinant of the square evaluation matrix is $\prod_{i<j}(t_j-t_i)^{m_i m_j}$, also obtained by successive monic interpolation products with the required earlier zeros. The recurrence polynomial is $\prod (X-t_i)^{m_i}$. The checker recovers the orders $2,1,3$ at $-2,0,5$ from twelve moments and checks another four. If two ordinary labels coincide, weights $(2,3)$ and $(1,4)$ at that node agree at all orders. Their difference is not a jet supplied by the observation.

**Pricing a legal extra measurement.** Let cluster $i$ have $m_i$ named labels moving to $i+v\epsilon$ at distinct known integer velocities $v=0,\ldots,m_i-1$. Charge $1+k$ for one scalar coefficient of $\epsilon^k$ of any chosen power moment. At order $k$ a row is proportional within a cluster to $(v^k)_v$. Through order $k$ the total span has dimension at most $\sum_i\min(m_i,k+1)$. Hence the minimum price is at least
\[
             \sum_{k\ge0}(1+k)n_k,\qquad n_k=\#\{i:m_i>k\}.
\]
It is attained. At order $k$ use degrees $k,\ldots,k+n_k-1$. Subtract the now determined smaller clusters. The residual system has entries $\binom{k+j}k i^j$ with one unknown velocity moment per active cluster. Vandermonde inversion and then within-cluster inversion recover everything. The determinant is the product of the velocity Vandermondes, the active address Vandermondes and the binomial row factors. The rank profile proves optimality also for every nondecreasing order tariff.

At multiplicities $5,4,4,3,2,2$ exactly $6,6,4,3,1$ readings cost **47**. The displayed power scheme has largest Smith entry 1440. In a separate model, read $\binom ij\binom vk$ at the same prices. With the clusters ordered by decreasing size each active prefix and each velocity set is consecutive from zero. The same proof now gives a unit determinant. This requires actual access to both positional coefficients. A change of basis on the previously measured scalar values cannot make their nonunit Smith entries disappear.

## Nine missing answers, three missing answers, or just one

Take the ten-line degree-two carrier with 45 slots, choosing 37 coordinates and eight spares. Price exact linear left inverses **over the declared ring**. All schedules concern this reference product. We do not know the lattice or the integrality decisions of the reported octic receiver.

**Consecutive polynomial readings.** Evaluate $\binom{x}{j}$, $0\le j<37$, at $0,\ldots,44$. This gives rational distance nine by the root bound, attained by the last basis vector. The first 37 rows are unitriangular. Eight shifted 37th differences are a full parity check $H$ with a unit last block. For an erased set $E$ the surviving rows admit an integral left inverse exactly when $H_E$ has one. The latter suffices by recovering the erased coordinates. Conversely a left inverse gives a linear completion from surviving symbols, hence a check identifying each erased symbol with a combination of survivors. Every check is an integral combination of these eight rows by the unit block.

Modulo 37 the only nonzero check columns are opposite pairs at $j,j+37$, $j<8$. No internal row can be lost. In particular the [single-loss vector](../artifacts/campaign54/spares.json) leaves only row eight nonzero modulo 37. After division by 37 its surviving values are integral even though its input is not. Rational reconstruction still distinguishes this input from other rational inputs. The checker exhausts the remaining $3^8$ erasure sets via Smith forms.

| Missing | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A consecutive 37 survive | 16 | 84 | 224 | 350 | 336 | 196 | 64 | 9 |
| Integral decoder | 16 | 86 | 228 | 352 | 336 | 196 | 64 | 9 |

The eight extra sets are $\{7,42\}$ with any subset of $\{1,3\}$, and their reflections. Erasing $7,43$ passes the test at 37 and fails at three. For an unprotected square panel each individual omission really loses a direction over the rationals. A primitive integer multiple of the corresponding inverse column, divided by two, agrees with zero on all remaining readings while requiring a different denominator. The [37 tests per chart](../artifacts/campaign54/spares.json) check this for direct, binomial and power readings.

**One design attains both optimum distances.** Take the [eight by 45 check matrix](../artifacts/campaign54/spares.json) in column order. The first eight columns are the identity. Store the 37 input slots unchanged at addresses 8 through 44, and store the negative of their weighted sums in the first eight. Every entry has magnitude at most 26. The 296 installed nonzero coefficients have total absolute value 3,429. At two just 111 survive, the least possible in a systematic realization protecting all triples. Each data column must have weight at least three since otherwise it is dependent with at most two unit columns.

* Modulo 47 column $j\ge8$ has entries $s_j/(j-i)$ for $0\le i<8$ and $s_j\ne0$. All square minors of this rectangular block are nonzero by the Cauchy determinant, or by clearing denominators in a rational function with more distinct zeros than its degree. Thus any eight columns are independent over the rationals. A single unit input has weight nine. Distance nine is maximum by puncturing.
* Over the integers the maximal minors have gcd one for each of the 14,190 triples. The [verifier](fiftyfour/spares.py) constructs a signed combination of adjugates and multiplies each left inverse back. At two every data column has weight three, so four erasures can fail. The first witness is $1,3,4,8$. No other 37-to-45 integral linear scheme can protect all four erasures. Reduction at two would give binary distance at least five, but radius-two balls already require $1+45+\binom{45}2=1036>2^8$ syndromes. Thus **any eight rational and any three integral erasures** is simultaneously sharp. Exact values known to come from an integer input can still be recovered by rational arithmetic on eight losses.

### Why these two requirements can coexist

Here is a general existence argument for prescribed local checks. With $r$ rows, ask that every $s<r$ columns be primitive (independent at every prime), and every $r$ be rationally independent. Prescribe compatible matrices at finitely many primes, meaning that all subsets of at most $s$ columns are independent there. Include all sufficiently small primes, with such a matrix at each. A sufficient cutoff is the number of subsets of up to $s-1$ columns. An initial systematic block may be fixed whenever it has the required ranks and agrees with the prescriptions.

Construct columns inductively. Take a lift $a$ of the next prescribed residues. For each earlier set $F$ of at most $s-1$ columns project onto the free quotient by its span. Each projection of $a$ is nonzero and the quotient has dimension at least two. There are finitely many extra primes where some projection vanishes modulo that prime. At each choose $b$ avoiding every such vanishing subspace. The union bound suffices by the cutoff. Lift $b$ simultaneously, avoiding each rational span of up to $r-1$ previous columns and ensuring the projections of $a,b$ are independent for every $F$. This avoids a finite union of proper rational subspaces inside a full rank residue class.

Use $a+t b$. For each $F$ only primes dividing one nonzero two-minor of the projected pair can be bad. At any extra prime each $F$ forbids at most one residue of $t$, since the two projections cannot both vanish there. The cutoff again leaves a choice. Take $t=0$ at the prescribed primes and meet all the extra residue conditions. Finitely many further values are forbidden over the rationals. This constructs the next column. In our case the elementary binary cap $(1,x)$ with distinct zero-one $x$ already works at every prime for triples. Two coordinate differences from any base point give a unit two-minor for two other distinct cube vertices, by reflecting to the zero vertex. A basis of eight affine simplex columns is unimodular. The small coefficients in the archived design come from the separate deterministic lift search.

### Short integer decoders

For an erased triple fix one of its members. A signed combination $u$ of the eight checks must give $H_E^\top u=e_j$. Two prices matter. The first is $\|u\|_1$ when the checks are already available on the live inputs. The second is $\|H^\top u\|_1-1$, the exact worst amplification for independently bounded errors on those live inputs. The systematic block ensures these are all possible integral linear recovery rows. The [first inverse construction](../artifacts/campaign54/spares.json) can spend **9,702,648,393,192** at the first price.

The [complete search](../artifacts/campaign54/restore.json) instead obtains the following.

* The largest minimum first price is **76**. Among choices minimizing that price, the worst best amplification is 12,425. Optimizing the latter directly gives **10,040** in the worst case.
* 12,144 of the 42,570 tasks gain from spending more on checks. For $0,1,10$, reconstructing 1, the frontier is $(3,755),(4,615)$. At $22,27,28$ reconstructing 22 the price moves from $(41,10782)$ through four intermediate winners to $(50,6528)$.
* The sharp worst first and second prices are both witnessed by $23,29,30$ reconstructing 23. Its six choices begin at $(76,11533)$ and end at $(81,10040)$.

**Completeness.** For each sign vector $a$ in eight coordinates the [dual verification](fiftyfour/restore.py) constructs an integer $y$ with $\|y\|_\infty\le10^6$ and $Hy=95\cdot10^6 a$. A numerical proposal is rounded and corrected on the unit block, then checked as integers. Thus $\|H^\top u\|_1\ge95\|u\|_1$. Any initial amplification $P$ bounds the needed radius by $\lfloor(P+1)/95\rfloor$. A provisional search with expanding radii first finds a feasible row for every task. A second search takes the certified radius, prices all ties and retains every strict improvement.

The enumerator chooses an invertible three-row subsystem of $H_E^\top$ in the sense of three pivot unknowns. The other five signed coefficients split into a triple and a pair. It buckets the pair by a necessary congruence on the three Cramer numerators, tries every triple within the remaining norm budget, and verifies all three divisions. No solution is excluded by a bucket collision. Every reported row is checked on the original columns. The archive gives histograms, extremes, representative frontiers and the full generating matrix. Replay regenerates all rows. These error prices refer to the chosen code and the stated linear decoder, with no claim of optimal amplification over all codes.
