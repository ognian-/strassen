# Even thirty-two literal translates still cost 396

[Forecast](campaign63_product_forecast.md) · [Physical omission experiment](campaign62_scroll_omission.md) · [All translates](campaign61_scroll_support.md) · [Restrictions](sixtythree/scroll_modes.py) · [Rank and coverage](../artifacts/campaign63/scroll_modes.json)

For either of the two signed LXI families, omit **any one** of the 33 full lifted surfaces. The minimum degree of a nonzero equation through the remaining 32 is still **396**, with arbitrary complex coefficients. The number of omissions needed to reach 395 is therefore between **two and nine** for the original plus stock. The upper bound is the [eight-triple construction](campaign62_scroll_omission.md#twenty-four-addresses). Here the literal surfaces are fixed before finding the equation. Different representatives of classes in the same lattice lead to a different price.

The obstruction is simultaneous across three frequency slots even on the earlier block where **all 528 pairs** have nonzero intersection.

## The assumption to test

It suffices to rule out degree 395, since we could multiply any shorter equation by a monomial. Project under the kernel of $a=(19,7,13,10,28,22)$ in the diagonal group, which preserves each of the full lifts. Pick a nonzero homogeneous eigencomponent. In the monic remainder at $x_5$ it has at most 33 terms of the form
\[
        x^b P_b(x_0^{33},\ldots,x_4^{33}),\qquad
 b=(b_*+ta)\bmod33,\quad m_b=\deg P_b=(395-|b|)/33 .
\]
Here $0\le b_i\le32$ and each $P_b$ is a whole polynomial. Roll the 33 translates back to the same original lift. Removing the phase on $b_*$ gives a vector-valued Fourier sequence. It cannot vanish everywhere by [the LXI lower bound](campaign61_scroll_support.md#why-a-noninvariant-section-cannot-do-better). Since only one position may be nonzero, every one of the 33 terms occurs and their restrictions to the lift are proportional and nonzero. This is the [omission argument](campaign62_scroll_omission.md#the-first-missing-address-has-two-further-prices).

## A universal three-mode test

On the cyclic cubic put $W_j=y_j^2y_{j+1}$ for $j\bmod5$. Use the [Laurent substitution](campaign61_scroll_graph.md), with row exponent matrix $B$ whose first row is $(16,-8,4,-2,1,0)$, cyclic on the first five slots, and $B_{55}=11$ on the last coordinate $w$. Thus $y^\delta=x^{\delta B}$ and $W_j=x_j^{33}$ on the corresponding affine cones over the torus. Put
\[
 q_1=y_1y_2y_3,\quad q_2=y_0y_1w,\qquad
 r_1=(3,15,9,12,-6,0),\quad r_2=(17,8,-4,2,-1,11).
\]
Here $r_i$ are the pulled-back exponents. Each has sum 33 and is a multiple of $a$ modulo 33. A second pair uses
\[
 q_3=y_0y_1y_4,\quad q_4=y_0y_1y_2,\qquad
 r_3=(9,12,-6,3,15,0),\quad r_4=(15,9,12,-6,3,0).
\]
Both differences again have total 33 and reduce to multiples of $a$. We use either pair, or its simultaneous cyclic rotation on the first five slots.

Suppose for one such pair and some frequency $b$ that $|b|\ge131$ and
\[
                 0\le b-r_i\le32\mathbf 1
              \quad\text{for both members of the pair.}
\]
Then $m=m_b\le8$ and $b-r_i$ is exactly a second frequency representative with degree $m+1$. The upper bound matters. Exceeding 32 would introduce denominators in the argument that follows. Proportionality of the three modes and division on the torus now give
\[
                   q_i P_b(W)\in\mathbb C[W]_{m+1}\big|_S
                   \quad\text{for each member}
\]
on the original graph scroll $S$. We have used dominance over the dense torus and absorbed scalar factors. Multiplying $P_b$ by any nonzero monomial of degree $8-m$ in the $W$'s reduces the test to $m=8$. Here and below a lifted polynomial identity on $S$ means equality of the restricted sections.

## The rank obstruction

The two requirements at degree eight have zero joint kernel. Evaluate at 1,180 points on the [same chart as the rank at eleven](campaign61_scroll_support.md#the-actual-rank-at-eleven), reducing at 331 with the same specialization $\xi=79,C=80$. The ordered points $(z,t)$ come from distinct pairs modulo 331 by the specified fixed seed in the checker. The $w$ factor in the second multiplier can be replaced by $t/c$, since this just divides that comparison by the nonzero scalar $\theta$. Let $E$ be the degree-nine evaluation in the $W$'s and $B_i$ the evaluation of $q_i$ times the degree-eight basis. The matrix of the two requirements is
\[
                         \begin{pmatrix}B_1&E&0\\ B_2&0&E\end{pmatrix}.
\]
The two $E$ blocks have column rank 715 each. Quotienting each of the two evaluation spaces by its own copy of $E$ leaves rank **495** jointly. This holds for both choices of pair. This is full column rank $2\cdot715+495$ on the displayed matrix, on each sign. Hence a nonzero minor lifts to characteristic zero. The two multipliers must use the same coefficient column of length 495.

The elimination uses binary64 only for exact small-integer arithmetic. Each panel has at most 32 pivots with multipliers in $0,\ldots,330$. The panel accumulates at most $330+32\cdot330^2$ before reducing, and the same bound holds for the trailing matrix update. All integer products and partial sums fit exactly. Taking floors after division by 331 is safe at this bound since a nonintegral quotient is separated from integers by at least $1/331$. The [tests](../test_composition63_scroll.py) include known dependent columns and a changed last row. No generic interpolation assumption on the points is needed to certify full rank.

In the earlier block $b_*=32e_4$, choose $t=22$. The other two modes are $1,2$ with the first pair and $25,16$ with the second. Hence the 33-fold intersection fails already on these three. In contrast for just the first multiplier the two spaces of dimensions 495 and 715 lie in degree 27 on $S$, of dimension 1,162. They have at least 48 dimensions in common, by injectivity at these degrees. The earlier order-independent tests certified intersections on every pair in the block.

## Rotating the test

Cyclically rotating all the first five entries of the two multipliers preserves the obstruction on the *same* scroll. We give details, since a coordinate relabelling alone would change the surface.

Use [the eigenbasis construction](campaign61_scroll_surface.md#changing-the-order-of-the-symmetry). Under $\sigma_{16}(\xi)=\xi^{16}$ the entries $T^{U_iU_j}$ and $T^{3U_j^2}$ advance both indices by four because $3^4=4\bmod 11$ and $4^2=16\bmod 11$. The constants $G,\eta$ stay fixed. Thus $\sigma_{16}(R)=\Pi R\Pi^{-1}$ for the corresponding cyclic permutation. The five distinct eigenlines give $\sigma_{16}(M)=\Pi M\,\operatorname{diag}(d_0,\dots,d_4)$ for some nonzero scalars. Rotating preserves the cubic form $K(y)$.

The induced change on the coefficients of $K$ simply multiplies each by its diagonal weight. In [the two-row scroll matrix](campaign61_scroll_surface.md#the-two-sections) choose the extension of $\sigma_{16}$ taking $C$ to $(d_4/d_1)C$. This is allowed by $C^2=-q/s$ and the earlier quadratic-degree verification. Then $D$ goes to $(d_3/d_2)D$ and $\theta$ to $d_0\theta$ up to a cube root. In the original unnormalized coordinates the first two rows of the transformed matrix are those at the diagonally changed arguments with row factors $d_2,d_1$ and column factors $d_2,d_1,1/(d_1d_2)$. These preserve the minors' zero set. Thus the conjugated projection is exactly the cyclically permuted projection. Scaling $w$ by a cube root does not affect membership in the tested subspaces. Applying the same argument repeatedly gives all rotations. This analysis does not assume the marked surface is fixed under the bare permutation.


## Why every block activates a test

There are $33^4=1{,}185{,}921$ possible blocks. Normalize the zeroth residue of $b_*$ to zero by subtracting a multiple of $a$, using $7\cdot19\equiv1$. The next four residues are free and the last is fixed by the total degree modulo 33. At each of the 33 frequencies in turn, use least residues in all slots and require $|b|\ge131$. For each pair require its box in the table or one of its four cyclic rotations.

| Pair | Least allowed | Greatest allowed | Uncovered after all rotations |
|---|---|---|---:|
|1, 2|$(17,15,9,12,0,11)$|$(32,32,28,32,26,32)$|1,166|
|3, 4|$(15,12,12,3,15,0)$|$(32,32,26,26,32,32)$|0|

For the first box the checker tests the four free slots by broadcasting individual coordinates. It substitutes $-256$ at any failure so the sum of the first five slots misses the threshold. For that sum $s$ the test $s\ge99$ is equivalent to $s+[(395-s)\bmod33]\ge131$. All other boxes use six direct comparisons. An earlier low-bound-only screen overestimated coverage. Keeping both sides of each interval requires the second pair.

This proves impossibility at 395. At 396 the [actual powered equation](campaign61_scroll_support.md#three-upper-bounds-and-two-failed-counts) follows from 1,110 monomials against 1,080 dimensions on the scroll, retaining all translates. Thus in reverse the triple obstruction recovers the first attainable degree for the damaged list. With two omitted addresses the Fourier coefficients can occupy a two-dimensional space. The single proportionality argument does not apply. This leaves the threshold from two to nine omissions open.
