# Campaign XXIV · The exact three-copy CZ frontier

20 December 2026 · [Campaign](campaign24.md) · [Earlier upper bounds](campaign24_square.md) · [Eto assessment](campaign24_eto.md) · [Reproduction](campaign24.py)

## Pure extraction over the rationals

**Theorem.** With arbitrary rational maps on the four original sites and no auxiliary resource, the maximal attainable diagonal pairs from three CZ copies, up to exchange, are
\[
(1,8),\quad (2,7),\quad (3,5),\quad (4,4).
\]
In particular the maximum product is **16**. These are deductions and constructions in this project. The question and conventions come from [Eto, Appendix C, pp. 57–58](https://hexagonmath.org/pdf/2612.04265v1#page=57). No priority claim is intended.

The [tight-rank proof](campaign24_square.md) gives $r+s\le9$ for all four maps and excludes $(3,6)$ and $(4,5)$. This leaves precisely the four corners above. Projecting output coordinates gives every smaller pair. It remains to construct all four.

Write $H_{xy}=(-1)^{x\cdot y}$ for three-bit words in integer order. Complement the input words on all four sites to convert the original zero-zero sign to this form. In Walsh coordinates the source is
\[
\sum_{x,y}H_{xy}\,e_x\otimes e_x\otimes e_y\otimes e_y .
\]
Our maps send the first two copies of $x$ to $p_x e_{a_x},e_{a_x}$ and the last two copies of $y$ to $q_y e_{b_y},e_{b_y}$. A zero weight can discard both copies. Swapping the weighted leg in either pair gives the same answer. The coefficient on $(i,i,j,j)$ is
\[
\sum_{a_x=i,\ b_y=j}p_x H_{xy} q_y.
\]
Every other coefficient vanishes. [Balanced maps in original order](../artifacts/campaign24/square.json) · [Other three pairs in original order](../artifacts/campaign24/family.json) · [Dense replay](twentyfour/family.py)

* For $(1,8)$ retain row zero and all eight columns.
* For $(2,7)$ retain row zero, sum the other rows with weight $-1$, and retain all nonzero columns separately. Each nonconstant Walsh column sums to zero, so both rows evaluate to one.
* For $(4,4)$ the following lists give **integer maps with multiplier one**.

| Word | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| $a$ | 0 | 1 | 0 | 1 | 0 | 1 | 2 | 3 |
| $p$ | 1 | 1 | 1 | −1 | 1 | −1 | −1 | −1 |
| $b$ | 2 | 2 | 0 | 2 | 1 | 3 | 3 | 3 |
| $q$ | −1 | 1 | 1 | 1 | 1 | −1 | −1 | −1 |

For a hand check, let $f_y$ denote the four grouped row sums before the column operation. Then
\[
(f_0,\dots,f_7)=
\begin{pmatrix}
3&3&1&1&1&1&-1&-1\\
-1&1&1&-1&1&-1&3&-3\\
-1&-1&1&1&1&1&-1&-1\\
-1&1&1&-1&1&-1&-1&1
\end{pmatrix}.
\]
Each of $f_2,f_4,-f_0+f_1+f_3,-f_5-f_6-f_7$ is the vector of ones. The program checks all 256 entries.

### A rational curve for the asymmetric corner

For $(3,5)$ take labels $a=(0,0,0,0,0,1,1,2)$ and $b=(0,0,1,2,1,3,3,4)$. For any rational $t\notin\{-1,0,1\}$ set
\[
\begin{aligned}
p&=(-1/t,\ t-1/t,\ 0,\ t,\ 1,\ -t/(t+1),\ -1/(t+1),\ 1),\\
q&=(-t,\ -1-t,\ -(1+t)/t,\ 1,\ 1/t,\ 1/(1-t),\ -t/(1-t),\ -1).
\end{aligned}
\]
The two singleton column groups force the three rows to agree there. For each of the other three pairs, the determinant of their two contrasts against the third row must vanish. Writing the first weights as $(u-v,u,0,v,1,-w-1,w,1)$, the remaining equations reduce to $u(w+1)-v+1=0$ and $w(v+1)+1=0$. Choosing $v=t$ gives the displayed solution after the column equations are solved. The pair weights additionally require $t\ne1$.

Here is a short independent proof valid for the whole family. Multiply $p$ by $t(t+1)$ and $q$ by $t(1-t)$. The fifteen identities now have degree at most six. At the seven integers from $-3$ through $3$ the cleared products have all fifteen entries equal respectively to $-72,-12,0,0,0,-12,-72$, the corresponding values of $t^2(1-t^2)$. This proves the identities by interpolation. The zero samples are evaluations of the cleared polynomials only. At $t=-2$ one integer realization has
\[
p=(1,-3,0,-4,2,-4,2,2),\qquad q=(12,6,-3,6,-3,2,4,-6).
\]
It gives $12 X_{3,5}$, checked at all 225 coordinates. Dividing one map by twelve gives the rational unit target. We have no minimality claim for this integer multiplier.

## What the extra dimension allows

[One-side search](twentyfour/slack.py) · [Search results](../artifacts/campaign24/square.json) · [Positive conic control](../artifacts/campaign24/family.json)

The asymmetric witness emerged after the small-coefficient search failed. Here is why that failure is meaningful. For $r+s=8$ one side must group by the tight-rank argument on the side of minimal span. Fix its $r$ weighted groups, with Walsh sums $F_i\in\mathbb Q^8$. On the other side allow arbitrary rank-at-most-one matrices $Q_y$ with $\sum_y F_{iy}Q_y=I_s$ for every $i$. The $r-1$ contrasts $F_i-F_0$ are independent. Their common kernel $W$ has dimension $s+1$. Every entry of the matrix-valued function $y\mapsto Q_y$ belongs to $W$. Write $B_y$ for the eight evaluation columns in a kernel basis and $h=\sum_y F_{0y}B_y$. Use the free coordinates in elimination, so $s+1$ of the $B_y$ give the coordinate axes up to scale.

1. **Grouped right side.** Seek $s$ linear functionals on $W^*$ with pairwise disjoint evaluation supports and nonzero value at $h$. On the coordinate axes all but at most one functional must be single coordinates. Try each pair of remaining axes. Any other column hitting two of the singleton coordinates rules that choice out. On columns hitting one singleton, the new functional on the pair must vanish. It can still see $h$ exactly when the paired component of $h$ lies outside the span of those restrictions. This includes discarding one axis. A span of dimension $s$ containing the identity is grouped by the earlier proof.
2. **Full span $s+1$.** The evaluations map injectively to matrices. Write the images of the basis axes as $u_i v_i^t$. Both factor lists have rank $s$ since the span contains $I_s$. Each list therefore has one relation, with supports $A,B$. A combination with support $J$ has rank at least $|J|-[A\subseteq J]-[B\subseteq J]$ by the rank inequality. A nontrivial rank-one combination must use a pair containing one whole relation or a triple containing both. The two supports cannot be disjoint. Otherwise the span splits over their disjoint index sets and the sum of the rank bounds on the separate blocks is at most $s-1$. Nor can both relations use the same pair, by independence of the basis products.
3. **Exceptional plane.** If the only mixed support is a single pair, it shares one factor. Its contribution to the identity has rank one and can be replaced by one scalar functional seeing that contribution. All other axes supply singletons. Otherwise all mixed columns lie inside a single triple containing both relations. The images there lie in a two-by-two matrix space. Outside it every coordinate of $h$ must be nonzero, and the contribution from the triple must have rank two. Its determinant is a quadratic form vanishing on the three axes, hence only mixed terms occur. The three pairwise products at $h$ must lie outside the span of the corresponding products at the evaluations. Failure excludes the exceptional case. We use this only as a necessary condition.

The control has five evaluations $(1,t,t^2,0)$ for $t=-2,\dots,2$, one fourth axis and two zeros. The matrices on the first five are outer squares of $(1,t,0)$. Together with the last diagonal unit they produce $2I_3$. The triple determinant passes. Grouping fails because any nonzero quadratic on those five positions is nonzero at least three times. This checks that the implementation really permits an extra dimension.

Enumerate padded row partitions modulo affine word permutations and normalize signs on affinely independent nonzero positions by a common sign and a column translation. Those operations preserve the full right-side problem. The table counts the resulting tests, with possible duplication under stabilizers.

| Fixed groups | Weight range | Partition representatives | Grouped witnesses | Rejected by support | Rejected by determinant |
|---|---|---:|---:|---:|---:|
| 4 | −1 through 1 | 10 | 3 | 1,928 | 59 |
| 3 | −2 through 2 | 8 | 0 | 165,140 | 268 |
| 5 | −2 through 2 | 7 | 0 | 84,404 | 844 |

Thus either grouped side of a $(3,5)$ realization needs weights outside that last menu after any common rescaling to integers. This finite exclusion and the rational curve are compatible. No unproved completeness of a numerical search enters the frontier theorem.

## Consuming or returning an edge

[Criterion and lower bounds](campaign24_eto.md) · [Maps and alphabets](../artifacts/campaign24/square.json) · [Edited sign menus](campaign24_digits.md)

The pure maps for $(4,4)$ can carry a spectator pair unchanged. The replay tensors both assisted legs with the identity on the pair, checking 1,024 entries. This is a trivial return. For the full $(8,8)$ target the source and target both have full local ranks, including the assisted legs after adding a returned pair of dimension $w$. All four maps would have to be invertible. Across $aa'|bb'$ the ranks are $8w$ and $w$, which excludes this conversion for **every** $w$. Consuming the pair permits it at exactly eight labels by the reciprocal criterion.

For each of the following arrays use identity maps at $a,b$, send $(x,j)$ to $L_{xj}e_x$ at $a'$, and send $(y,j)$ to $[j=\sigma(y)]e_y$ at $b'$. Here $L$ lists the distinct columns of $d/C$ in first-occurrence order and $\sigma$ is stored. The program checks $C_{xy} L_{x,\sigma(y)}=d$ at every input and the index maps force all off-diagonal zeros.

| Array | Integer multiplier | Consumed unit labels | Lower check |
|---|---:|---:|---|
| Theory 150, full $343\times216$ | 6 | 216 | Rank of $6/A$ by the local filtration |
| Two labelled quartic signs | 9 | 4 | Four independent reciprocal columns |
| Agreeing signs only | 9 | 2 | Two independent reciprocal columns |
| Three-copy sign square | 1 | 8 | Walsh orthogonality |

These are coefficient erasures at unchanged dimensions. The three-site operation copying a direction has a different target and different prices.

## A paid degeneration, then a signed implementation

[Table 4 and Theorem C.8](https://hexagonmath.org/pdf/2612.04265v1#page=59) · [Polynomial computation](twentyfour/square.py) · [Dyadic replay](twentyfour/signed.py) · [All seeds and bills](../artifacts/campaign24/signed.json)

Use the printed maps on two copies and a consumed two-state edge, with word order $00,10,01,11$ and the auxiliary index last. The four factors of one half give denominator 16. Direct polynomial multiplication on all 32 input addresses and 144 outputs gives
\[
 P(\epsilon)=\epsilon X_{3,4}+\epsilon^2 D+\epsilon^3 E .
\]
The support counts in degrees zero through four are $0,12,12,4,0$. With either $\kappa=1$ or $3$ the constant term already has two nonzero entries. The CZ polynomial cannot be made an exact extraction by dropping the higher coefficients. A position with a nonzero quadratic and zero cubic term retains an error at every nonzero specialization.

We test a finite instance of [Eto, Theorem 4.3](https://hexagonmath.org/pdf/2612.04265v1#page=16). A block now means the **two-copy assisted source** above. Use $n$ such blocks, $e=cn$, $h=e+8$, and $\epsilon=2^{-h}$. The first shared unit label evaluates $(P(\epsilon)/\epsilon)^{\otimes n}$ by absorbing $2^h$ on the first leg of each block. A second label selects the all-zero input, of coefficient one, and emits $2^e$ at the all-zero output. Hence the high correction is $-2^e$ there. Every entry of the remaining low correction is archived. The entry height bound is $H=n(h+2)$.

Split each leg into signed planes, keeping the seed exponents even for cancellations. Of 64 one-block combinations 28 vanish. Retain all products of surviving seed indices in lexicographic order and the spike. For $\theta=5/3$, truncate the fractional part at $e$ bits. Expand each retained bit against the seed list. Move the terms of nonnegative exponent into the integer array only after checking integrality. The error is exactly the truncated fraction times the low correction plus the truncation remainder times the target. It is at most $2^{1-e}$ entrywise.

| $n,c$ | Low norm | Sign terms before multiplier | Terms for $5/3$ | Coefficient emissions | Nonzero address and exponent pairs after adding |
|---|---:|---:|---:|---:|---:|
| 1,4 | $3/512$ | 37 | 74 | 134 | 98 |
| 1,8 | $3/8192$ | 37 | 148 | 268 | 180 |
| 2,4 | $49143/67108864$ | 1,297 | 5,188 | 17,428 | 5,146 |

All term counts respect $2e(2H+1)^4$ in these instances. For the reverse conversion take $\theta=2^{-e}$, rescale by $2^e$ and discard exponents below $-h-2$ after rescaling. The reverse residuals are $3/512,3/8192,3/4096$ respectively, including the discarded terms. The scalar guard uses source $1/2$ and target one. Moving an undiscounted term to the integer part already fails because its magnitude is $2^{-n}$. The finite checks carry no asymptotic threshold claim.

The issue order holds the partial coefficient, one input coefficient and the four local signs. Destructive signed multiplication releases each sign and the addition consumes the term. A single block costs 300 sign loads, 300 signed products and 75 additions, with six live scalar slots. Tensor products of the block outputs and the final address-ordered sums fit that same cap by streaming to external arrays. The seed lists, sorted addresses and stored outputs are separate storage. Counts for coefficient accumulation, shifts and result support are recorded separately. This scalar model does not certify the [fixed inverse services](campaign24_history.md) or an unrestricted blocked equivalence.

## A shared boundary test

[Contraction](twentyfour/grid.py) · [All boundary words](../artifacts/campaign24/grid.json) · [Observed walk costs](campaign24_digits.md)

Seat the two diagonal pairs across opposite ports of a cell. In order north, east, south, west, give coefficient one to simultaneous straight transmission, two to simultaneous bit flips on a perturbed cell and zero otherwise. Use two such perturbations among NW, NE, SE, SW numbered 0 through 3. Read the eight exposed letters clockwise starting with the north port of NW, most significant first. Directly sum all sixteen internal assignments. Independently choose a subset of the two available flips, multiply by two per flip, and check the parity of the two endpoints of each row and column. The computations agree on all 1,536 entries.

A clockwise quarter turn adds two to the boundary index and one to the cell index. Reflection takes $i$ to $7-i$ on the boundary and $j$ to $-j\bmod4$ on cells. All 48 transports commute with contraction. All six arrays have the same histogram and four successive half-boundary ranks $16,4,16,4$. Every pair of labelled arrays differs. On the [actual walks](../artifacts/campaign24/paths.json) the six costs in order 01, 02, 03, 12, 13, 23 are 108, 146, 96, 96, 146, 108. A label-sensitive experiment is needed even at equal counts and ranks. This is a finite counterexample to merging these implementations by counts alone.
