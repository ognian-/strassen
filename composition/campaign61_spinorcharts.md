# Recovering an actual chart from its ruling class on one Fermat sixfold

[Forecast](sixtyone/spinor.md#beyond-the-orthogonal-orbit-on-one-sixfold) · [Graph comparison](campaign61_spinorgraph.md#all-relations-in-a-finite-family-from-unsigned-intersection-counts) · [Linear relations](campaign61_spinorswitch.md) · [Meridians](campaign61_meridian.md) · [Exact verifier](sixtyone/spinorcharts.py) · [Evidence](../artifacts/campaign61/spinorcharts.json)

Fix a single
\[
          X=\left\{\sum_{i=0}^7 x_i^d=0\right\},
                   \qquad d=2m .
\]
There are many more genuine maps from this $X$ to the quadric than the diagonal powers reordered. The construction below gives an exact comparison on the same underlying space. It also distinguishes three demands. A signed class can determine a partial matching, an individual support can require additional choices, and an entire algebra still needs information such as the [normal derivative](campaign61_spinorplanes.md).

**Results.** A fixed pairing gives $(d-1)^4$ independent primitive directions as the charts vary. On different pairings, the primitive class up to sign remembers exactly the pairs with a nonalternating split and their root partitions up to exchange. It forgets how the other coordinates were paired. Equalities of two chart classes here hold already in integral Chow. On the quartic this gives 5,937 distinct classes up to sign, spanning 1,107 dimensions. The [four-coordinate switch](campaign61_spinorswitch.md) handles general rational relations and gives the limits at higher degrees.

## A family over a fixed polynomial

Choose a perfect matching of the eight coordinates, each pair ordered by increasing coordinate. Put $\eta_a=\exp((2a+1)\pi i/d)$ for $a\in\mathbb Z/d$. At each edge $e=(i,j)$ choose a subset $S_e$ of $m$ labels and set
\[
 f_e=\prod_{a\in S_e}(x_i-\eta_a x_j),\qquad
 g_e=\prod_{a\notin S_e}(x_i-\eta_a x_j).
\]
Use the two output coordinates $(f_e+g_e)/2,(f_e-g_e)/(2i)$, where the $i$ in the denominator is the imaginary unit. Their squared sum is $x_i^d+x_j^d$. Both vanish only at the origin of the pair, so this is a genuine [degree-$m$ finite flat chart](campaign61_spinorsigns.md#the-particular-chow-lift). Swapping the pair order of two output blocks is even. Swapping the two root colors at **one** edge reverses orientation.

Write $\sigma_e(a)=1$ on $S_e$, $-1$ on its complement. The positive cycle $Z_+$ on $X$ is a union of $m^4$ linear three-planes $\Pi(a)$ using one chosen slope at each edge. Each has multiplicity one, seen at a general point with no zero coordinates. Changing one edge to its complement gives $Z_-$. Every even number of changes gives the same positive class and every odd number the same negative class, by ruling equivalence on the quadric. Thus in integral Chow
\[
             8\alpha=\sum_a \left(\prod_e\sigma_e(a_e)\right)[\Pi(a)],
                   \qquad \alpha=[Z_+]-[Z_-].
\]
The right side comes from all sixteen choices on the sign cube. Each plane occurs once. The identity before division matters in an integral comparison.

## Count the actual plane intersections

Two paired linear planes meet in a projective $(r-1)$-space, with $r=0$ denoting empty intersection. The intersection number is
\[
               K_r=\frac{1-(1-d)^r}{d}.
\]
Indeed the clean intersection has excess bundle $T_X/(T_{\Pi_1}+T_{\Pi_2})$ on the intersection. Its Chern polynomial is $(1+h)^r/(1+dh)$ by the tangent exact sequences, with the tangent of the intersection restored once. The degree $r-1$ coefficient gives the expression. This includes coincident planes. See the [excess intersection formula](https://web.math.ucsb.edu/~drm/conferences/PCMI2001/Stacks.pdf#page=68). The same formula holds for lines on the four-coordinate Fermat surface by the same rank calculation.

First keep the matching fixed and let $k_e=|S_e\cap T_e|$. The dimension count $r$ is the number of coincident slopes. In the product of the two positive cycles each edge gives $k_e$ ways to agree, $m^2-k_e$ to disagree. Summing $K_r$ gives
\[
   N_{ST}=\int_X Z_{+,S}Z_{+,T}
       =\frac{m^7-m^3\prod_e(m-2k_e)}2.
\]
The [primitive Gram rule](campaign61_spinorgraph.md#all-relations-in-a-finite-family-from-unsigned-intersection-counts) becomes
\[
     \boxed{\frac{-\int_X\alpha_S\alpha_T}{2m^7}
          =\prod_e\left(\frac1d\sum_a\sigma_e(a)\tau_e(a)\right).}
\]
Thus the normalized primitive vectors have precisely the Gram of fourfold products of unit balanced sign vectors. The sign vectors span the whole sum-zero hyperplane. Exchanging a chosen root for an unchosen one produces twice the difference of two coordinate vectors. Hence the rank for this matching is $(d-1)^4$. Up to global sign the primitive class recovers each of the four unordered root partitions, since each factor has absolute value at most one with equality only at equal or opposite signs.

For a **single** plane $P=\Pi(b)$, each edge now gives just $[\sigma_e(b_e)=1]$ ways to agree and $m-[\sigma_e(b_e)=1]$ to disagree. The same calculation gives
\[
                    \int_X \alpha_S P=-m^3\prod_e\sigma_e(b_e).
\]
This is a receiver for the hidden context. Fix one tuple of slopes, read its intersection and change only one edge at a time. The ratio gives exactly the relative sign at that edge. Even the last label in each edge can be inferred from balance. No independent sign is needed at every slope.

### The sharp number of these plane readings

On this fixed matching the unknown is the signed chart class. Only the single-plane probes just displayed are available. Regard a signed comparison as a binary linear equation in the four indicator vectors. The difference of two weight-$m$ vectors ranges over **every even-weight vector** on $d$ coordinates. For a prescribed support of size $2r$, place $r$ of the ones in each half of it and share $m-r$ ones outside. Thus linear separation is required on a space of dimension $4(d-1)$, modulo the three-dimensional space of constant flips on an even number of edges. A fixed purchase needs at least $4d-7$ readings. The base tuple and $d-2$ changes per edge above attain it. On the quartic this is nine exact binary readings. The [adaptive tree](campaign61_spinortiming.md) saves one of them.

## Integral calibration without keeping the power chart

There is still an integral test of value $\pm2$ on $\alpha$. Here is a direct local construction, independent of the connected-family argument. Work in $x_0=1$, renumbering pairs so the first coordinate in the first pair is fixed. Start with a real simplex $t_j\ge0$, $\sum_{j=1}^7 t_j^d=1$, with $x_j=\eta_{b_j}t_j$. In each position take the difference between this ray and the ray with index $b_j+1$. The product of the seven differences is a closed integral chain, since every zero face cancels with its equal translate. This is the [signed affine detector](campaign61_spinorsigns.md#an-integral-detector-in-an-affine-chart) with separately chosen initial rays.

For the first pair $1=\eta_a x_1$ requires $t_1=1$ and $a=-b_1-1$ or $-b_1-2$ for the two rays. Choose the adjacent indices across a color change. Exactly one ray then contributes to $Z_+$. All other $t_j$ vanish. At that pole $x_2,\ldots,x_7$ are complex local coordinates. The chain is locally a product of six oriented broken paths from one ray to the next through zero, up to one overall sign. A component plane imposes one equation $x_i=\eta_a x_j$ per remaining pair.

For each such pair take the first path on rays 0 and 1, the other on $b$ and $b+1$. Intersect the first path in the complex line with the second path rotated by $\eta_a$. This computes the local intersection with the graph of that rotation, up to the fixed product orientation. The local number has magnitude one exactly for interlacing endpoints on a small circle, and otherwise is zero. Indeed the paths can be perturbed to the straight chords with endpoints fixed. Originally the only possible contact is at zero, since odd and even angular labels are disjoint. In units of $\pi/d$ the first sector runs from 1 to 3 and the rotated endpoints are $2a+2b+2$ and $2a+2b+4$. Interlacing occurs exactly at $a=-b$ and $-b-1$, with opposite signs. Choose $b$ across a color change again. Exactly one selected slope in each pair has nonzero local number.

The full product pairs to $\pm1$ with $Z_+$. The hyperplane term vanishes in this affine chart, hence the pairing with $\alpha=2[Z_+]-m^3 h^3$ is $\pm2$. Together with the single-plane reading this gives the same divisor $\gcd(2,m^3)$ as for powers. The same explicit even half works by using a containing degree-$m$ divisor. The [verifier](../artifacts/campaign61/spinorcharts.json) tests every balanced split of one pair in degrees 2,4,6,8, the reciprocal first-pair rule and all slope overlaps.

## Different matchings and the first unrecoverable choice

Superpose two perfect matchings. Their union consists of alternating cycles, allowing a repeated edge as a cycle of length two. For two linear planes the coordinate ratio equations leave one free coordinate on a cycle if their product around it is one, and force all its coordinates to vanish otherwise. Thus $r$ counts the consistent cycles, an interaction invisible to one edge alone.

Traverse each cycle $C$ and set $\epsilon_e=1$ for an edge used in its labelled direction, $-1$ in the other direction. Give the first matching signs $\sigma_e$, the second its own signs $\tau_e$, collectively $s_e$. Write
\[
       B_C=\sum_{\sum_{e\in C}\epsilon_e(2a_e+1)=0\bmod 2d}
                            \ \prod_{e\in C}s_e(a_e).
\]
In the two signed cubes above the constant term of $K_r$ vanishes by balance. In $(1-d)^r=\prod_C(1-d[\text{consistent on }C])$ only the term containing **all** cycles survives. Consequently
\[
               \int_X\alpha\beta
                   =-\frac{(-d)^{\# C}}{64d}\prod_C B_C.
\]
This is an exact signed count. The [calculation](sixtyone/spinorcharts.py) compares the formula to four separate ruling intersections of actual planes on all 105 matching choices against a fixed quartic matching, varying the root partitions as well.

To see equality conditions, put $\widehat s_e(t)=d^{-1}\sum_a s_e(a)\exp(\pi i\,t(2a+1)/d)$. Since each cycle has even length, its constraint is a single residue condition modulo $d$ after dividing the angular sum by two. Orthogonality gives
\[
           d^{1-|C|} B_C=\sum_{t=0}^{d-1}\prod_{e\in C}\widehat s_e(\epsilon_e t).
\]
Each Fourier list has squared norm one. The normalized absolute Gram is the product of the absolute values on the right, since $2m^7=d^7/64$. On a common edge equality means equal root signs up to exchange. On a longer cycle, bound two factors by Cauchy–Schwarz and every other factor by its maximum magnitude. Equality requires each such maximum to equal one. Any edge may be placed among those other factors. Thus every Fourier list on a changed cycle is supported at a single frequency. Reality and balance force precisely $t=m$, equivalent to alternating root colors. Conversely alternating signs on that whole cycle give absolute value one. This proves the claimed reconstruction of exactly the nonalternating partial matching.

For equality of signed classes the lift is stronger than the Gram alone. Realign common unordered partitions by exchanging colors where needed. On the residual alternating coordinates the chart is just the coordinate powers up to signs and a permutation. Consequently the two maps then differ by an orthogonal transformation of the target. Its determinant gives the relative sign and its action on the rulings gives the equality already in integral Chow. In particular any equality between two individual signed chart classes in rational Betti cohomology lifts here.

With $b=\binom{d}{m}/2-1$ possible nonalternating partitions up to reversal, the exact number of classes up to sign over all matchings is
\[
         \sum_{j=0}^4\frac{8!}{(8-2j)!\,2^j j!}b^j .
\]
For the quartic there are 8,505 projective choices before identification. Exactly 5,040 classes have one matching description, 840 have three, 56 have fifteen and one has all 105. The count 5,937 concerns elements in a 1,107-dimensional span. Independence is a different question.

## A meridian test that changes with the chart

In the [diagonal pencil](campaign61_meridian.md#rulings-on-the-sixfold) a loop rotates all coordinates of a coefficient block one step. A root partition shifts by one label in one of the two directions precisely when its edge crosses the block. The normalized Gram with the transported class is the product of the corresponding cyclic correlations. A crossed partition is unchanged up to sign only for an alternating partition, then with sign minus. Indeed a one-step eigenvector with entries $\pm1$ has successive ratio $+1$ or $-1$ and balance excludes the former. It follows that for each block

* every nonalternating pair must remain together,
* the number of crossed alternating pairs must be even.

This refines the even-block rule on the power chart. It is also sufficient for an actual carrying cycle on the diagonal section. Keep each nonalternating pair and repartner the alternating coordinates **within** blocks. There are an even number in each block. This preserves the class up to the known orientation and all resulting linear planes satisfy the diagonal section equation because the two powers cancel inside each pair. A block which originally split two edges was accepted on the power chart. Changing just one of these to nonalternating loses the support test, with no change to the hypersurface or the pencil.

For quartic degree take a single reference pairing and the 127 nontrivial unordered bipartitions into coefficient blocks. With zero through four nonalternating edges the exact numbers passing are **63,31,15,7,7**. The first is the previously obtained count with two blocks. The last two coincide because three mandatory pairs and even parity already force the fourth pair. Thus this entire family of support observations can forget a distinction still visible in the primitive Gram. In reverse a linear-plane sign probe distinguishes a changed root partition even when every one of these supports agrees.

## What was counted

These are comparisons of explicit classes in the supplied family. The [switch proof](campaign61_spinorswitch.md) determines the larger linear span and its relation to the rational Hodge count. A next test is to recover unknown matchings by the cheapest queries allowed to change the pairing edge set, with the scalar classes of the intermediate cycles recorded. Return a proposed equivalence of two measurements to an explicit carried representative before identifying their costs.
