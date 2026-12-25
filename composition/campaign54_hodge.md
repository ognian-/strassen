# Campaign LIV assessment · Which cycles can read a class back?

[Scope](campaign54_plan.md) · [Integral CM calculation](liv_pilot/cm.py) · [Matching cycles](liv_pilot/cycles.py) · [Digit application](campaign54_digits.md) · [Replay](liv_pilot/README.md) · [Measuring the primitive sector](campaign54_bridge.md)

**Add `hodge` as a recurring question.** The most promising result of checking `hodge-unification.md` is an exact separation on an actual target. On the specified rank-two sector of the product of four CM elliptic curves, integral cycles generate every integral class. Integral algebraic measurements can return those coordinates only in multiples of four. The scalar is sharp. The matching construction in the handoff also extends to the entire loop polynomial by varying coefficients of explicit product cycles.

These are deductions and finite checks for the project. They make no claim to a general solution or to priority.

## What survives the source audit

I checked Chapter 3 of Stephanie L. Onweller's [23 December record](https://zenodo.org/records/25580159), including the deposited TeX. The result to import from [§§3.4–3.6](https://zenodo.org/records/25580159/files/ONE%20~%20Millennium%20(PDF)-9.pdf#page=36) is a particularly explicit reduction. The [classical rational statement](https://www.claymath.org/wp-content/uploads/2022/06/hodge.pdf#page=2) concerns algebraic cycles on the specified target. Algebraic cycles on a reference product alone leave that question open.

On $A=(\mathbb P^1)^M$ write $h_i$ for a point pullback, $Y_S=h_S=\prod_{i\in S}h_i$ for a $p$-subset and $D_S=h_{S^c}$. The squarefree product rule $h_i^2=0$ gives $\int Y_TD_S=\delta_{TS}$. In the middle, the unpermuted intersection matrix exchanges complements. For a rational Hodge subspace $H$ in codimension $p$ on $X$, take a surjective rational map $R$ from the reference slots to $H$. Its kernel **as a correspondence** is
\[
             \Theta_R=\sum_S [D_S]\boxtimes R([Y_S]).
\]
It is algebraic if the images have rational cycle representatives, by exterior products. Conversely an algebraic realization gives those representatives by intersection against each $Y_S$ and pushforward to $X$. Surjectivity then realizes every class of $H$. Thus the algebraicity condition is equivalent to the target assertion on that sector. A linear section of $R$ is cheap once the spaces are specified. The cycle section used in [Theorem 3.16(ii)](https://zenodo.org/records/25580159/files/ONE%20~%20Millennium%20(PDF)-9.pdf#page=41) already supplies the substantive lifting step.

A square matrix $G$ on the slots acts by $\sum G_{TS}D_S\times Y_T$. Composition is multiplication. At fixed degree the identity is the degree projector $\pi_p$. For an invertible operation on all degrees add $\Delta_A-\pi_p$. Integral invertibility on the chosen summand still requires a unimodular matrix. Different projectors must be tracked when changing degree.

## A sharp algebraic readback price on the actual CM target

Use [Theory 347's normalization](../../../poly_complex/poly_complex/theory347-hodge.md) over $\mathbb C$. Let $C$ be $y^2=x^3-x$, with oriented integral cohomology basis $a,b$ such that $\omega_+=a+ib$ is holomorphic, $\omega_-=a-ib$, and $\int ab=1$. The algebraic automorphism $(x,y)\mapsto(-x,iy)$ realizes multiplication by $i$. Use **ordered** products throughout. On successive pairs let
\[
 R_{12}=a_1a_2+b_1b_2,\qquad T_{12}=b_1a_2-a_1b_2.
\]
These are the cross components of the $i$-graph and the diagonal, respectively, after subtracting the two coordinate faces. They are integral divisor classes. Keep the signs from the source. Its surface has type signs $(+,-,-,+)$ and labels $(+,+,-,-)$, so the target has eigenforms $(-,+,-,+)$.

### Proposition

For $p\ge1$ put $X=C^{2p}$, and
\[
 \beta=\prod_{j=1}^p \omega_{2j-1,-}\omega_{2j,+}
      =\prod_{j=1}^p(R_{2j-1,2j}-iT_{2j-1,2j})=U+iV .
\]
Then $U,V$ generate the entire integral lattice of their rational span. The set of pairs
\[
 \left(\int_X ZU,\int_X ZV\right)
\]
for integral algebraic codimension-$p$ cycles $Z$ is exactly $2^p\mathbb Z^2$. The same is true if one allows every integral Hodge class as probe.

**Generation.** Expansion of the divisor products gives integral algebraic representatives of $U,V$. In the integral Künneth basis the all-$a$ coefficient and the coefficient with only the first $b$ read $(1,0)$ and $(0,-1)$ respectively. This unit minor proves saturation, even inside ambient integral cohomology.

**Divisibility.** In each of the $p$ negative slots replace $\omega_-$ by $\omega_+-2ib$. A term using fewer than $p$ copies of $b$ has at least $p+1$ holomorphic factors. It pairs to zero with $Z$ of type $(p,p)$ by degree. The only possible contribution is
\[
       \int_X Z\beta=(-2i)^p\int_X Z\prod_{j=1}^p b_{2j-1}\omega_{2j,+}.
\]
The remaining integral belongs to $\mathbb Z[i]$. This proves both divisibilities including probes with other Künneth components.

**Attainment.** On each factor pair $\int R^2=\int T^2=-2$ and $\int RT=0$ by the exterior signs. Take $\prod R$ and $-T_{12}\prod_{j>1}R_{2j-1,2j}$. Their readback is $(-2)^p I_2$. Reversing signs where necessary attains the claimed positive scalar. Restricting the probes to $U,V$ themselves gives the larger Gram matrix $(-1)^p2^{2p-1}I_2$. The [product checks](../artifacts/campaign54_pilot/cm.json) go through $p=6$.

### Why the distinction matters for correspondences

Choose enough degree-$p$ reference slots to hold $U,V$. Send two to the actual cycles above and all others to zero. This supplies an **integral algebraic** map from the reference summand. Any integral algebraic map back to that summand reads each slot by pairing with an integral algebraic cycle on $X$. Intersect its correspondence with the pullback of the dual slot and push back to $X$ to see this. Consequently the least positive scalar for a round trip on the two-dimensional sector through these Tate slots is **$2^p$**, allowing arbitrary integral algebraic correspondences in both directions. The displayed probes attain it. Ordinary integral cohomological coordinates admit scalar one, and rational algebraic probes can divide by $2^p$. Ordinary postprocessing of exact integers known to lie in $2^p\mathbb Z$ can also divide. The proposition prices a specific type of geometric map.

At $p=2$ use $Y_{12},Y_{13},Y_{23}$ on three projective lines. The map $R$ has columns $U,V,0$. The Betti section sends $xU+yV$ to $(x,y,0)$, while the algebraic probes send it to $(4x,4y,0)$. The original surface pushforward has factor $-4$, direct products factor one, and self-intersection probes factor eight. The [pinned source replay](../artifacts/campaign54_pilot/theory347.json) agrees on all eight nonzero coefficients of each class and on the surface period. This checks equality of Betti classes. Rational equivalence, descent to a number field and an algebraic family all require further evidence.

**Test in LIV.** Change the permitted product probes, give them a common installation budget and require transport around a specified base path. Test whether a cheaper reading survives the change of basis and whether the least multiplier survives the change of generator family. Keep the source's nonsquare CM negative case, which has a nonzero complex period with no required rational source maps. Swap one eigenlabel, reverse an orientation and omit one divisor as separate controls. For a constant reference and a flat injective section $E$, intertwining requires $ET=E$ and hence $T=I$ on the transported sector. Compare moving labels, a fixed subspace and base change before claiming extension.

## Correcting the primitive identification

The zero-sum subspace in [Theorem 3.17](https://zenodo.org/records/25580159/files/ONE%20~%20Millennium%20(PDF)-9.pdf#page=42) makes sense as a separate combinatorial definition. It does not generally give the classical Lefschetz primitive space. For $L=\sum h_i$, the latter is $\ker L^{M-2p+1}$ when $2p\le M$. At $(M,p)=(4,2)$ its dimension is two, while zero-sum has dimension five. For instance $h_1h_2-h_1h_3$ has sum zero but multiplying by $L$ gives $h_1h_2h_4-h_1h_3h_4$. In any specified metric $G$, the perpendicular to $v$ is $v^\top Gc=0$. Unequal areas also change the actual polarization.

For equal areas, let $U_+$ add one unused label and $D$ remove one. Counting the two-step paths gives $DU_+-U_+D=(M-2p)I$ in degree $p$. As $D=U_+^\top$, $U_+$ is injective below the middle, by the difference of the two squared norms. At the middle their kernels agree. On $2p$ factors the primitive rank is therefore $\binom{2p}p-\binom{2p}{p-1}=C_p$.

A noncrossing perfect matching $P$ yields $\prod(h_i-h_j)$, orienting each chord from odd to even for one-based labels. The sum of the variables on a pair kills its difference. These cycles lie in the primitive kernel. Their leading monomials select the smaller endpoints and determine the Dyck words. Ordering by these monomials gives a triangular unit minor. Together with the rank count this proves an integral basis. The [code](liv_pilot/cycles.py) shifts labels down by one, so its positive endpoint is even. For context compare the [two-row web basis](https://arxiv.org/abs/1808.00445) and [Künzer and Nebe on Specht Gram matrices](https://arxiv.org/abs/math/0203129).

## A product-cycle formula for the whole loop polynomial

There is a way past the handoff's single value $\delta=2$. Keep the variety fixed and vary the **coefficients**. Write $q$ for an invertible formal variable and $\delta=q+q^{-1}$. On one-based labels replace the matching product by
\[
  Z_P(q)=\prod_{(i,j)\in P,\ i<j}(-1)^{i-1}(q h_i-h_j).
\]
At $q=1$ the previous orientation is recovered. If $\ell(P,Q)$ counts components in the union, with a doubled chord counted once, then
\[
          (-1)^p\int_A Z_P(q) Z_Q(q^{-1})=\delta^{\ell(P,Q)} .
\]

**Proof.** In a dot product a contributing subset selects one endpoint of every edge of both matchings. Its sign for either product is determined by the number of even labels selected. Complementing the second selection for the intersection changes the sign by $(-1)^p$ and its power of $q$ by the overall normalization $q^{-p}$ relative to the dot product at $q,q$.

On a component of $2m$ vertices there are two alternating selections. Draw the first matching above a line, the second below, using semicircles. Traverse an upper arc from selected to unselected and a lower arc from unselected to selected. The arcs meet with matching tangents. Selecting the smaller label contributes a clockwise half-turn on either kind of arc. The opposite choice contributes a counterclockwise half-turn. The curve is simple, so the two counts differ by two. Thus the two selections use $m+1$ and $m-1$ smaller endpoints. The normalized contribution is $q+q^{-1}$, independently on each component.

**Integral version through the branch points.** In $\mathbb Z[\delta,q]/(q^2-\delta q+1)$ write $Z_P(q)=a_P+q b_P$. Introduce two further projective lines with point classes $u,v$. The constant coefficient in the basis $1,q$ is obtained by the following ordinary complementary intersection on $A\times(\mathbb P^1)^2$.
\[
 \int (a_Pu+b_Pv)\big(b_Qu+(a_Q+\delta b_Q)v\big)
       =(-1)^p\delta^{\ell(P,Q)}.
\]
Indeed the coefficient is $\int a_Pa_Q+b_Pb_Q+\delta a_Pb_Q$, using $q^{-1}=\delta-q$. This uses different left and right cycles and requires no division, even at $\delta=\pm2$. Subtract the same reference on both sides and take the coefficient of $\delta-1$ to get [XXVI's centered derivative](campaign26_knots.md#5-the-integral-closure-derivative-at-every-size) up to sign. This is a polynomial identity for coefficients of cycles. It neither moves the supporting varieties nor supplies a flat variation of primitive Hodge classes.

There are two useful failure tests.

* Positive polarization $L=\sum w_i h_i$ kills one deformed product in the middle precisely when $w_i=q w_j$ on each chord $i<j$. Terms with one doubled pair have disjoint support, so cancellation between different pairs cannot help. Across all matchings on four or more labels, use $(1,2),(2,3),(3,4),(1,4)$. A common positive choice forces $q=1$. The extended formula thus has a genuine geometric limitation.
* Modulo three at $q=-1$, $\delta-1=(q+1)^2/q$. A first derivative in $q$ misses the first derivative in $\delta$. The second Hasse coefficient recovers its negative. Equivalently, if $G(\delta)_{PQ}=\delta^{\ell(P,Q)}$ and $C$ denotes centering against a reference, then $C(G(-2))\equiv-3C(G'(1))\pmod9$. The signed matrix at $-2$ is obtained from $G(2)$ by multiplying by $(-1)^p$ and conjugating by the signs of the permutations matching odd to even labels. The sign of the relative permutation is $(-1)^{p-\ell}$. This ties the two measured forms to a concrete change in derivative order.

### Integral arithmetic of the matching form

At six pairs, independent unit elimination at 2, 3, 5 and 7, with exact integer determinants as a completeness check, gives the following [profiles](../artifacts/campaign54_pilot/cycles.json).

| Form | Dimension | Positive Smith factors with multiplicities |
| --- | ---: | --- |
| Primitive intersection up to sign, $G(2)$ | 132 | $2^{[1]},6^{[31]},12^{[57]},60^{[42]},420^{[1]}$ |
| Centered first derivative at one | 131 | $2^{[121]},4^{[10]}$ |

One can also derive the first profile in every size by adapting the [XXVI height argument](campaign26_knots.md#5-the-integral-closure-derivative-at-every-size). A path of maximum height $H$ contributes $\operatorname{lcm}(1,\ldots,H+1)$ at two. Here are the details to make clear which input changes.

For a prime $r$, put $h=r^a-1$ with $a\ge1$. On $h$ strands of the two-dimensional tensor representation the full symmetrizer has matrix entries zero between different weights and $1/\binom hk$ within weight $k$. These lie in $\mathbb Z_{(r)}$ since $(1+X)^h$ has coefficients $(-1)^k$ modulo $r$. The symmetrizer is a rational combination of planar diagrams by expanding adjacent swaps as $1-e_i$, with $e_i=1-\tau_i$ the antisymmetric contraction. Its diagram coefficients are also integral at $r$. Indeed bending the output legs using the unimodular alternating tensor turns the planar diagrams into the matching products above up to signs. The unit minor recovers their coefficients without division. In this identification a cup or cap is the alternating tensor, a closed circle evaluates to two and $e_i^2=2e_i$.

The identity coefficient is one, since every term containing an $e_i$ has fewer through strands. The symmetrizer kills turnbacks and has full trace $h+1$. For each path take the largest such $h$ it reaches, leaving it unchanged if none, and insert this projector at its first visit. Any nonidentity diagram pairs some left endpoints together across that cut and likewise on the right. It lowers the path at the cut without ever raising it, so the change of basis is unitriangular in area order. On closure with another matching there is either a turnback, giving zero, or the full trace times other loops. This proves row divisibility by $r^a$.

For completeness let $b_j=\binom{2p}{p-j}$ with zero outside range, $A_i=b_{i-1}-2b_i+b_{i+1}$. At two the [meander determinant](https://arxiv.org/abs/hep-th/9612026) is $\prod_{i=2}^{p+1}i^{A_i}$. The strip reflection count in XXVI gives $\sum_{k\ge1}A_{mk}$ paths reaching $m-1$ for $m\ge3$. At $m=2$ this counts every path by the alternating binomial sum. Summing at $m=r^a$ exhausts the determinant valuation. After the row divisions the matrix is therefore invertible locally. Ordering by height works for every prime, proving the formula. Illustratively, at three the valuations of $G(2)$ are a zero followed by the valuations of the centered derivative each raised by one, using XXVI's thresholds $3^{a+1}-1$. This relates the profiles without identifying the two forms.

## A distance and a directional obstruction

Use [Theory 201's identification](../../../poly_complex/poly_complex/theory-201.md) as implemented in [the planar checker](planar_pilot.py). Map a binary tree $(a,b)$ to the Dyck word `(` followed by the word of $a$, then `)` and the word of $b$. Omit both seams between top and bottom from the adjacent Temperley–Lieb generators. Distinguish three actions.

1. Permuting two factors of the same parity preserves the primitive lattice and intersection form. It can take one specified basis product to another even when it fails to permute the **whole** matching basis.
2. On adjacent factors the correspondence $e_i=1-\tau_i$, diagonal minus swap graph, sends a paired product to twice itself. Otherwise it reconnects the adjacent endpoints with coefficient one by expansion of the two differences. This operation preserves the primitive lattice. It is not an isometry, and reversing an edge of the undirected graph need not be a legal generator.
3. A transposition of two **basis elements alone**, fixing all others, preserves the Gram matrix only if their two rows agree outside the pair. None of the 596 edges of the union passes that test.

**Exact same-parity swap distance.** For two matchings the relative permutation on $p$ labels has $\ell$ cycles. Each transposition changes that count by one. The distance $p-\ell$ is attainable even when every intermediate matching has to be noncrossing. Choose an adjacent chord of the target. If absent from the source, reconnect the two source chords there by exchanging their same-parity endpoints. This keeps planarity and splits off a doubled chord in the superposition. Remove that common chord and iterate. Insertions in reverse restore the fixed chords without crossings. In particular the shortest distance is read from the exponent of the geometric pairing.

**Rotation prices at all sizes.** For the move $((a,b),c)\leftrightarrow(a,(b,c))$ let $a$ have $k$ internal nodes. The unchanged subtrees $b,c$ and the surrounding context contribute common chords. After deleting them the matching on $2k+4$ labels shifts cyclically by one. To see the single shift, the old local word is `((`, the word of $a$, then `))`. The new one is `(`, the word of $a$, then `)()`. A noncrossing matching and its cyclic shift by one have connected superposition. Indeed remove an adjacent pair $i,i+1$ from the first matching. The shifted pair $i-1,i$ and the shifted edge out of $i+1$ splice across the removed pair to give the shifted smaller matching. This suppresses a three-edge path and preserves connectivity, down to one doubled chord. The rotation therefore costs $k+1$ swaps.

**The seam does not raise undirected cost.** Number the local labels $0,\ldots,2k+3$ temporarily. Positions $1,\ldots,2k+2$ form a complete inner matching of the source and are contiguous in the true diagram. The deleted $b$-gap lies just after them. In increasing order, for each opening at position $j$ of this inner word apply $e_{j-1}$, between $j-1$ and $j$. This shifts that inner matching one place to the left and moves the external attachment from 0 to $2k+2$.

For a proof take any matched word preceded by a strand attached outside. In its first component, reconnect the external position to the first opening. The opening's former partner now carries the external attachment. Apply the same rule recursively inside the component with the old opening as the preceding position. The interior slides left and its left attachment now completes the shifted outer chord. Continue with the remaining components. The empty word makes no move. This proves the claimed sweep by induction, including the absence of scalar loops.

Reversing the picture gives a sweep from target to source at the positions $j-1$ for precisely the **closings** of the same inner word, in decreasing order. Each list has $k+1$ entries. They are disjoint, neither uses the wrap edge or the deleted gap, and at most one uses the omitted middle seam. One whole sweep is therefore legal in one direction. For the undirected graph this attains the lower bound. The [checks](liv_pilot/cycles.py) replay both formal sweeps and the allowed choice for every rotation through nine pairs.

The number at that price on $p$ pairs is
\[
                        C_k\binom{2(p-k-1)}{p-k-2}.
\]
For a marked rotation there are $C_k$ choices inside $a$ and two free subtrees $b,c$. The surrounding context is a full tree with a distinguished leaf. If $C(x)=1+xC(x)^2$, the generating function after removing the two marked vertices and $a$ is $C(x)^2/(1-2xC(x))=C'(x)$. Extract its coefficient of $x^{p-k-2}$. The case $k=0$ has at least one of its two consecutive generator positions available despite the seam, so it is exactly the shared edge class. Larger $k$ cannot be a single generator.

| Six pairs | Edges | Swap cost and multiplicity | Directed at that cost | Directed detours | Blocked directions |
| --- | ---: | --- | ---: | ---: | ---: |
| Shared | 210 | $1:210$ | 392 | 5 | 23 |
| Rotation only | 120 | $2:56,\ 3:30,\ 4:20,\ 5:14$ | 180 | 5 | 55 |
| Generator only | 266 | $1:266$ | 336 | 77 | 119 |

The last three columns count **both directions**. Exact graph search on 132 vertices finds an undirected generator path at the swap price on every displayed edge. Of all 17,424 ordered vertex pairs including identities, exactly 12,618 admit directed generator paths. This agrees on every pair with nonincrease of the number of chords crossing the top/bottom cut. That count cannot increase under left or right multiplication. The sufficiency test here is finite. For example in zero-based [tree order](planar_pilot.py), $0\to5$ would have to raise the count from zero to two. The shared edge $12\to10$ preserves two, yet its shortest directed path uses generators $7,9,8$. The [table of witnesses](../artifacts/campaign54_pilot/cycles.json) also tests the more restrictive global dihedral relabellings.

**Return to the main question.** Classify shortest paths when the desired sweep hits the seam. Give a directed distance formula or a growing detour family at fixed propagation. Return the first detour to the paid inventory problem and test the converse with a prescribed read between two payments. Keep the two actions and raw multiplicities visible when translating a legal swap to a diagram.

## What is still gated by source material

The local [440](../../../poly_complex/poly_complex/theory440-synthesis-v1.md), [441](../../../poly_complex/poly_complex/theory441-synthesis-v1.md) and [442](../../../poly_complex/poly_complex/theory442-synthesis-v1.md) syntheses are accessible. Their cited `campaign-code/` operands were absent. The [source inventory](liv_pilot/README.md) records the manifest checks. The following are planned tests against reported results. There is no replay of those receivers in this pilot.

* **442, rank 37.** Obtain the actual basis, normalized Pham periods, degree-one plane and approved receiver. Replay both $b_{000}/2$ and $h^2/2$ and retain exact multiplier and cycle recipes. Use 37 active degree-two slots on ten lines, with eight spare. Nine lines have only 36. Compare direct, binomial and power observations, then omit readings and give two explicit inputs requiring different decisions. A rational length-45 polynomial evaluation code of dimension 37 has distance nine at distinct points. Test integral and reduced recovery independently.
* **441, fixed lattices.** Reconstruct the two rank-344 presentations with reported fixed ranks 35 and 43 and orbit quotients $0$ and $\mathbb Z/2\oplus\mathbb Z/8$. Test the order-eight hyperplane-square class and produce a functional detecting the remaining index two. Verify the class and field of an additional generator before reducing the obstruction. A defect of the stated generators does not exclude other cycles.
* **440, continuation.** Check the two factors 64 separately in the pointwise 4096 bound, the smaller continuing sector's 128 recipe and the two opposing path controls. Keep the rank-24 pointwise result, the rank-16 local order-four sector and actual extension over a base on separate domains. Neither bound is a minimum without a lower certificate.

## Unconditional work alongside the replays

For consecutive addresses $j=0,\ldots,d-1$, put $B_{kj}=\binom jk$. The power observation matrix is $S\operatorname{diag}(k!)B$ with $S$ unitriangular Stirling numbers of the second kind. For $a+hj$ replace powers by the monic falling products with spacing $h$. This gives Smith factors $|h|^kk!$ for $h\ne0$. At 37 consecutive slots the [checked index](../artifacts/campaign54_pilot/cycles.json) has 643 digits and valuations 576, 278, 131 and 80 at 2, 3, 5 and 7. These describe the observation alone.

For a cycle presentation $C$ into a fixed ambient lattice and injective observations $O$, record both bases and change matrices. The cokernel of $OC$ is an extension of $\operatorname{coker} O$ by $\operatorname{coker} C$. Indices multiply in full rank, Smith lists need not. With $O=\operatorname{diag}(1,2)$ the choices $C=O$ and $C=\operatorname{diag}(2,1)$ give $(1,4)$ and $(2,2)$. Keep torsion, field, chosen generator and observation losses separate. A statistic on presentations descends to classes exactly when it is constant on every fibre, or annihilates $\ker C$ in the linear case.

In LIV verify all degrees on 2–12 lines, the two boundary degrees, real metric and rational lattice effects of unequal areas, projector composition and tensor products before and after forgetting a label. Compare $d$ known-support linear readings to $2K$ exact moments for at most $K$ distinct nonzero atoms by Hankel recurrence, including reciprocal grids, coincident addresses and confluent jets. Price reading the jets. Compare least-cost representatives in one class with recovery of marked coefficients. Return a shortest failed merge and a whole-intersection obligation to `fold`, `rdic` and `search`. Link the first visible order under spacing changes to the [actual digit decision](campaign54_digits.md). Keep the non-permutation higher-CM switch as an independent geometric challenge.
