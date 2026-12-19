# Campaign XIII · What a direction costs when the sites stay separate

19 December 2026 · [Campaign results and reproduction](campaign13.md) · [Definition of the tensors and the original note](campaign13_labels.md) · [Tests](../test_composition13.py)

**One state after fusion, two before fusion.** Keeping the level site separate imposes a restriction that the Smith factors of the measured matrix miss. This occurs for a balanced partition of the 36 directions in Theory 150. It persists under joint maps on arbitrarily many copies of a specified product. The proof uses local linear algebra. It does not depend on evaluating a three-site ATG functional.

## G. Fused and separate maps

Use the [pilot conventions](campaign13_labels.md#2-theory-150-checked-at-two-and-three-sites). Write $R=\mathbb Z_{(7)}$, $Y=R^{36}$ for directions $(a,b)$ and $Z=R^6$ for levels. A partition $h$ retains a group at $X$, the full direction at $Y$, and the level at $Z$. The target retains the full direction at $X$ as well. Allow a size-$s$ identity wire on $XY$ and one integral local map per site. The target is $7^d U$, with a single scalar on the output. Equivalently, allow a denominator $7^d$ at $X$. Changing $d$ changes the task.

[Reconstruction and decoders](thirteen/wires.py) · [Certificates](../artifacts/campaign13/wires.json)

| Retained group | Packet counts at $1,7,49$ | Scaled slope from unmarked | Fused minima for $d=0,1,2$ | Separate minima |
|---|---|---:|---|---|
| $a$ | 6, 150, 60 | 90 | 6, 1, 1 | 6, 1, 1 |
| $b/a^2$ in the field | 6, 186, 24 | 126 | 6, 1, 1 | 6, 1, 1 |
| Parity of $a+b$ | 2, 138, 76 | 70 | 18, 1, 1 | 18, 1, 1 |
| Two strips of three consecutive $a$ values | 2, 122, 92 | 54 | 18, 1, 1 | **18, 2, 1** |
| Three pairs of consecutive $a$ values | 3, 138, 75 | 72 | 12, 1, 1 | 12, 1, 1 |

Use representatives 1 through 6. Every row has rank 216 and zero factors at 343. For $P_h(t)=\sum n_jt^j$, the two-site gap from the unmarked matrix is $\log(P_h/P_T)$, where $t=7^{-\lambda}$. Multiplying its initial derivative by $216/\log 7$ gives $360-\sum j n_j$. At infinity it is $\log n_0$. For the fully marked control $P_U=36+180t$, giving 180 and $\log36$. These derivative and endpoint checks use the two-site rule. The [three-site finite-scale inequalities](campaign13_labels.md#three-sites-at-unit-equilateral-separation) remain bounds.

At $d=0$ the mod-seven rank ratio is the group size, attained by sending the within-group position. At $d=2$ the pilot level sums work on every group. For fusion and $d=1$ there are at least 36 source factors of valuation at most one, and all 216 valuations are at most two. Match the factors in increasing order to the 36 sevens and 180 forty-nines of the target. Integral multipliers suffice.

### Why the strip needs a bit

In the pilot notation let $M=7I_6-J_6$. In each direction the packet columns are $D_k M$ with $D_{kr}=\mathbf1_{k\cdot I=r}-\mathbf1_{k\cdot I=6}$. Work in rational level coordinates after removing $M$. **Keep the lattice condition on the original level map.** The source row lattice in normalized coordinates is $L\subset Y\otimes Z$, the direct sum over retained groups of the row lattices of the concatenations $D_C$. The target has the full row lattice because each single-direction matrix contains an identity minor. For a strip the computed factors of $D_C$ are $1^{46},7^{61},49^1$. In particular $7(Y\otimes Z)\not\subset L$.

For two distinct $a$ values in a strip, contract directions with the row $h$ that has weights $b$ on the first, $-b$ on the second and zero elsewhere. This is primitive. It maps $L$ into $7Z$. Indeed modulo seven each normalized row is a difference of sixth powers in $x+ay+bz$, hence has total degree at most five in $a,b$. Subtracting the two $a$ slices leaves degree at most four in $b$. The sums of powers of $b$ of degrees one to five vanish. The implementation also checks every coordinate on all 343 points. This works unchanged on a pair of lines.

Suppose one state works. In normalized coordinates write the two remaining local maps as $B,C$ acting on the direction and level factors of row vectors, respectively. Both are rationally invertible by full target rank. The first is integral, while the second is conjugate by $M$ to an integral map. Its determinant has nonnegative seven-adic valuation. Since the $X$ map can only take integral combinations of rows, applying the inverse maps to the target gives
$$
 7(Y\otimes N)\ \subseteq\ L,\qquad N=C^{-1}Z .
$$
Here we used $B^{-1}Y\supseteq Y$. Contract with $h$ to get $7N\subseteq 7Z$. Hence $N\subseteq Z$. Its determinant valuation is nonpositive, forcing equality. The displayed inclusion now contradicts the factor 49.

For attainment split **each** retained strip by parity of $a+b$. Each piece admits the [integer decoder](label_pilot.py) $L_C D_C=7I$. At $Y$ select the matching bit, at $X$ use the bit and retained strip to apply the piece decoder and put the output in the appropriate direction blocks. The level map is the identity. All other partitions in the table admit such a decoder on their intact groups.

### Products with arbitrary mixing inside sites

Take one strip instance and $n-1$ pair instances. Allow arbitrary joint maps at $X^n,Y^n,Z^n$. The three exact values are
$$
 s(0)=18\cdot12^{n-1},\qquad s(n)=2,\qquad s(n+1)=1.
$$
For the middle lower bound the inverse argument gives $7^n(Y^{\otimes n}\otimes N)\subseteq L_{\rm prod}$ with one joint level lattice $N$. Contract all direction factors by their primitive rows. The right side maps into $7^n Z^{\otimes n}$, forcing $N=Z^{\otimes n}$ again. The largest valuation in the normalized product is $2+(n-1)$ by tensoring Smith bases. This gives the contradiction. Tensor the one-copy constructions for the upper bounds and use the unit counts at zero.

The fused minimum at $d=n$ is one for every $n$ by tensoring fused maps. At two copies the fused minima at $d=0,1,2,3$ are $216,2,1,1$. We checked the convolutions through six copies. The proof does not settle every intermediate allowance. For two **unmarked** copies the corresponding lower bounds are $1296,9,2,2,1$ and product upper bounds $1296,72,4,2,1$. The middle two gaps remain open.

## F. Localizing the modulus-sixteen test

[Rebased routes](thirteen/digits.py) · [Marked rows and endpoint controls](../artifacts/campaign13/digits.json)

At centre 3,085,553 the eight pairs from [XII](campaign12_math.md#f-route-components) form two families. Choose one of 14 and 15 or one of 70 and 71, then one of 78 and 79. Indices start at zero. Inside each family the rebased loops coincide. In both, the dual flag dimensions at moduli 2, 4, 8 and 16 are $23,23,23,24$.

Delete rows greedily in both orders, testing whether the fourth layer still adds a functional outside the **original complete** third layer. Keep the smaller result and retest every one-row deletion. The resulting supports have ten and nine rows. These are inclusion-minimal. The archive gives each base and zero-based nonzero-row index, integer coefficients, parity functional and separating direction. The combinations are divisible by eight and yield binary functional masks 2066 and 3 after division. Endpoint-near and endpoint-far selections of fourteen letters have fourteen nonzero images in each case and kill ranks ten and fourteen. Reordered primitive kernel controls have zero images and leave six kernel generators.

Each of the eight pairs admits 84 further deletions. The 672 paths yield 99 distinct rebased loop lists. Exact Smith factors and independent ranks modulo 2, 3 and 5 give the following path counts.

| Remaining nonunit factors | 8 | 4 | 2 | None |
|---|---:|---:|---:|---:|
| Paths | 512 | 80 | 48 | 32 |

The exponent never rises in this family. This experiment starts from the specified pairs and makes no global claim about triples.

## G. Predicting a four-way lift failure

[Library and audit](thirteen/rdic.py) · [All trials](../artifacts/campaign13/rdic.json)

Freeze the seven distinct minimal four-chart supports in XII at each of moduli four and eight. For each, construct a small integer combination that detects a direction outside the separate flag span. The marked row indices refer to the nonzero observations in increasing digit position. Greedy deletion in both orders gives the same support sizes at both levels. At query time require all marked rows to survive and the functional to remain outside the recomputed separate span. This certifies a gap by the integer identity. A failed test gives no converse.

Use every subset containing the extra chart, of size at least four, with no known smaller conflict. Keep it unchanged, drop each nonzero observation in turn, or add one of twelve new bases $17,19,21,22,23,24,26,27,28,30,32,36$. Compare to fresh stacked elimination in every case. A perturbation can introduce a smaller conflict, so the outcome being predicted is any positive joint gap on that query.

| Centre and extra base | Rows per certificate | Hits after each prefix, mod 4 | Hits after each prefix, mod 8 | True failures at 4 and 8 |
|---|---|---|---|---|
| 294001, 13 | 4, 6, 4 | 130, 184, 214 | 130, 184, 214 | 259, 271 |
| 1062599, 6 | 15 | 124 | 124 | 201, 201 |
| 2474431, 5 | 15 | 284 | 284 | 345, 353 |
| 3070663, 3 | 7, 7 | 460, 648 | 460, 648 | 724, 724 |

Across 14,704 queries the certificates catch 2,540 of 3,078 failures with zero false positives. They miss 246 after deletion and 292 after adding a base. All 62 unperturbed failures are detected. Use full elimination on undecided queries when exactness is required. [Measured times](../artifacts/campaign13/rdic-seconds.json) for zero through three certificates, using all available if fewer, sum to about 11, 35, 44 and 49 ms across groups. These are median scan times with the separate spans supplied. Fitting took 0.38 s. Constructing the queries, including separate spans and full checks, took 13.33 s. The scan comparison cannot by itself establish an end-to-end speedup.

## H. Two half orders recover every product weight

[Calculation](thirteen/fox.py) · [Enumeration and schedules](../artifacts/campaign13/fox.json) · [Observation matrix](../artifacts/campaign12/fox.json)

**There is no first collision between distinct product weight vectors in four positive modes.** This statement concerns the unordered pair weights. The two individual profiles can still have multiplicative rescalings, and zero modes are invisible to the gap.

Use [XII's two half-order observations](campaign12_math.md#h-partly-shared-clocks), retaining the six square-free radical coefficients at each order. For nonnegative profiles $u,v$ the ten weights are the coefficients of $(u\cdot x)(v\cdot x)$ in lexicographic order $11,12,13,14,22,23,24,33,34,44$. The twelve observation rows have rank nine. Their primitive kernel vector and the Hessian of its quadratic are
$$
 k=(1,-2,-2,2,3,-2,-1,1,0,0),\qquad
 G=\begin{pmatrix}
 2&-2&-2&2\\
 -2&6&-2&-1\\
 -2&-2&2&0\\
 2&-1&0&0
 \end{pmatrix}.
$$
The leading three-by-three minor is $-32$, and $Gz=0$ at $z=(1,2,3,4)^\top$. Thus $G$ has rank three.

Two colliding quadratics would differ by a multiple of this kernel. They have the same value $c$ and gradient at $z$. If $c=0$ each product vanishes identically by nonnegativity. Otherwise divide each linear factor by its value at $z$. The normalized factors have coefficient vectors $a,b$ with common sum $a+b=\nabla Q(z)/c$ for the two products. But
$$
 Q(x)=\tfrac c4\left(((a+b)\cdot x)^2-((a-b)\cdot x)^2\right).
$$
Subtracting leaves a difference of two squares, whose Hessian has rank at most two. This forces the kernel multiple to vanish. For unrestricted nonnegative weights the positive and negative parts of $k$ give a genuine collision, separated at the third order.

As a finite control, increase the mode bounds from $(4,6,4,1)$ to $(5,7,5,2)$. Excluding the all-zero profile leaves 863 profiles. The 372,816 unordered pairs give 370,133 distinct weights and no further collision. Signed integer packing uses a radix larger than twice the coordinate bound.

### Which correlations survive a common clock?

In the [sixty-history control](campaign13_labels.md#1-the-control-where-the-price-misses-a-label) assign **unit exponents** to each selected prime and sum their valuations within each fibre. This is a common formal variable. Physical clocks weighted by $\log p$ need a separate comparison. The four single-prime histograms agree. Of the six two-prime clocks exactly $(2,3),(2,11),(3,11)$ distinguish the two systems. All four triples and the four-prime clock distinguish them. For $(2,11)$ the sorted exponent lists are $(0,1,1,1)$ and $(0,0,1,2)$. The first moments agree, the second are three and five. The difference is twice the difference in the mixed divisibility count. The record stores all fifteen subsets with their first three moments.

### Jet order under a live-slot cap

For each of 16 fixed subsets of repeated prefixes, optimize over all orders of the eleven [regular Gamma cases](eleven/fox.py). After completing a set of cases, every selected prefix of a completed case has been built. Among those, retain exactly the longest usable prefix of each pending case. A shorter discarded prefix can never become the longest again. This makes the live set a function of the completed subset. Charge the next convolution result **before** releasing its last-use parent. Minimize work by dynamic programming over the subset, keeping the smaller peak on a tie. Replay the selected schedules on exact rational jets and compare every output to direct expansion. The ledger counts coefficient slots and arithmetic, excluding emitted output storage.

| Slot cap | Work | Peak | Convolutions |
|---:|---:|---:|---:|
| 202 | 5,663 | 202 | 31 |
| 232 | 3,927 | 232 | 24 |
| 256 or 320 | 3,927 | 232 | 24 |

The 179,124 reachable transitions confirm XII's prices at these caps throughout this fixed-prefix policy family. The 232 plan visits cases in order $0,1,6,7,2,8,9,3,4,5,10$. More general eviction and recomputation policies are outside this optimization.

## I. When the diagonal cancels by itself

[Intersection audit and small example](../artifacts/campaign13/union.json) · [Code](thirteen/rdic.py)

For a collection $S$ let $g_S$ be the number of parity classes lifting separately minus the number with a common lift. The error of substituting stacked counts into inclusion–exclusion is
$$
 E(x)=\sum_{S\ne\emptyset}(-1)^{|S|}g_S\prod_{i\in S}x_i.
$$
The labelled factor $1-x_i$ is present exactly when toggling $i$ preserves every gap. It forces the value at all ones to vanish. A diagonal zero alone does not establish that identity.

For the 120 seven-chart configurations at levels two and three, 166 of 240 polynomials vanish identically. Among the remaining 74, all 30 zeros at one have a unit toggle and the other 44 have nonzero error. To price the genuine union, remove contained parity kernels using the individual flag spans, keeping the first of equal sets. Checking the resulting sums against full inclusion–exclusion reduces the nonempty intersection count from 30,480 to **7,440**. This counts intersection requests after computing singleton flags. It is not a timing ratio.

A four-chart counterexample uses modulus four in width four. Each displayed group is one integer matrix.
$$
 A=\begin{pmatrix}0&3&0&1\\0&3&3&2\end{pmatrix},
 \quad B=(0,2,1,0),
 \quad C=\begin{pmatrix}2&3&0&1\\3&0&0&3\end{pmatrix},
 \quad D=\begin{pmatrix}2&3&1&1\\3&2&3&1\end{pmatrix}.
$$
Exhaust all 256 lifts and retain their reductions modulo two. No separate set contains another. The only defects are $g_{AC}=g_{BCD}=1$. Thus $E=x_Ax_C-x_Bx_Cx_D$. Its diagonal is $t^2-t^3$ and the full union has size 13. Omitting $B$ gives error $+1$, omitting $A$ gives $-1$. There is no single labelled toggle. Retain the two marked terms for restricted queries even though the full-set answer is correct.

The computational version of this distinction appears in [the compiler](campaign13.md#a-compiler-and-coverage). Summing intersections by order loses the identities needed to select the cheapest program.
