# Parallel-edge periods in a Langlands smoothing

[Langlands review](langlands.md) · [Crossed cover](descent.md) · [Realization statements](realization.md) · [Checks](smoothing.py) · [Record](../../../artifacts/campaign57_pilot/gln_smoothing.json)

How much of a parameter and its integral geometry survive the passage through a nodal curve? We can run the part of [Hu II §7](https://hexagonmath.org/pdf/2611.00399v1#page=25) that chooses the auxiliary curve, matches inertia and counts sheets on **the actual 32-sheeted example**. This gives a two-vertex graph of precisely the form in [Theory 319](file:///home/ogi-agent/poly_complex/poly_complex/theory319-fold.md), now with forced edge lengths, deck transformations and Frobenius. The graph and lattice results below are direct calculations. Passage to an étale parameter on the generic fibre uses the extension theorem of the cited preprint. No eigensheaf comparison is proved here.

## A minimal cyclic degree and six seams

Use $X=\mathbb P^1$ over $\mathbb Z_{17}$. The tame [equations](descent.md#1-put-the-two-quartics-in-a-frobenius-orbit) lift over the unramified extension of degree four. Take $\lambda^4=3$, $i^2=-1$ with $i\equiv4$ and $\mu=-i\lambda$. Unramified Frobenius takes $\lambda$ to $\mu$ by uniqueness of the root with specified residue. The value 13 is used *only in the residue field*. Use $i$ for the deck quarter turns. Away from the horizontal branch divisor the equations adjoin roots of units of degrees invertible at 17, and the same arithmetic lift $r$ descends them. The simple zero and pole pairs still give the full geometric group over an algebraic closure. In particular there is no wild lifting problem here.

The list of inertia orders on the base, including two extra good points, is
\[
  (h_i)=(2,2,4,4,1,1)
  \quad\text{at}\quad 0,\infty,D_0,-D_0,2,3,\qquad D_0=\lambda^2.
\]
We have finite monodromy and the logarithmic nilpotent part is zero. Consequently [Lemma 7.6](https://hexagonmath.org/pdf/2611.00399v1#page=30) needs just $h_i\mid d+1$ to use identity gluing. The least degree $d>1$ is three. This verifies the conclusion directly, without the extra simultaneous congruences used in the proof for nonzero nilpotent parts. In the control $d=5$ the inverse-inertia condition with identity gluing fails at both quartic nodes.

Take $A=\mathcal O(2)$, $L=\omega_X\otimes A^2=\mathcal O(2)$. In the affine chart put
\[
 S=T(T^2-3)(T-2)(T-3)\in H^0(L^3),\qquad b=(T-4)^2\in H^0(L).
\]
There is a sixth simple zero of $S$ at infinity. Its whole zero divisor is étale, and $b$ is a frame there. In the total space of $L$, with coordinate $w$, use
\[
 C_2:\ w^3=S,\qquad \mathcal C:\ w(w^3-S)=-\epsilon^4 b^4 .
\]
This choice meets the positivity and smoothing requirements of [Proposition 7.7 and Remark 7.8](https://hexagonmath.org/pdf/2611.00399v1#page=31). The monic equation gives a finite flat family, with direct image $\bigoplus_{j=0}^3L^{-j}$ and hence connected geometric fibres. Adjunction gives relative dualizing line $\pi^*(\omega_X\otimes L^3)=\pi^*\mathcal O(4)$ with square root $\pi^*\mathcal O(2)$. Away from $b=0$ write $W=w/b$ and $U=S/b^3$. The equation is $W^4-UW+\epsilon^4=0$. Locally at a node use
\[
  x=W,\qquad y=U-W^3,\qquad xy=\epsilon^4.
\]
On the zero section $y=U$, and its pullback by $C_2\to X$ is exactly $x^3$. Thus the tangent identification respects Frobenius. Multiplying the right side by 3 changes the tangent ratio to $1/3$. Its quadratic character at a rational branch node is $-1$, so the same identification of square roots fails. This tests the normalization [in (7.4)–(7.6)](https://hexagonmath.org/pdf/2611.00399v1#page=33).

Generic smoothness also follows immediately from these charts and properness, since a singularity would have to specialize to a node. Alternatively on $b\ne0$ the discriminant is $256\epsilon^{12}-27 U^4$. Its zeros are simple for transcendental $\epsilon$ since the critical values of $U$ are constant. At the zero of $b$ the original quartic has distinct roots. The homogeneous discriminant has degree 24, giving genus nine, as does the nodal calculation below. The independent residue-field specializations in the record are checks of the equation only.

## Gluing the sheets

At every node, the pullback inertia on the cubic branch is cubed and hence inverse. For each of the eight parameters take $P_x=1$. The geometric image of the new parameter is exactly the original $\rho(\Gamma)$ or its reflected copy, using both inclusions in [Proposition 7.9](https://hexagonmath.org/pdf/2611.00399v1#page=34). The upper bound there adds only the gluing elements. The action of the lifted Frobenius on the original component is unchanged. The component group of order 16 and its nontrivial action $\alpha$ in [the coefficient problem](isolate.md) therefore really do occur at this step, conditional on that extension. Equivalently first glue the underlying $\Gamma$-cover geometrically, keeping its semilinear action, then apply the parameter. Locally with inertia $h$ the chart upstairs is $XY=\epsilon^{4/h}$, mapping by $(x,y)=(X^h,Y^h)$. This is the coarse chart obtained from the fourth-root stack by the kernel of its inertia action.

The two components lift to two connected curves. For the cubic component use coprimality with 32. Riemann–Hurwitz gives the following consistency check, with no change of inertia orders under cubic pullback.

| curve | genera of normalizations | geometric nodes | independent cycles | genus |
|---|---:|---:|---:|---:|
| base | $0,4$ | 6 | 5 | 9 |
| cover | $9,137$ | 112 | 111 | 257 |

There are $k_i=32/h_i$ nodes over the $i$-th node. Thus $9+137+111=1+32(9-1)$. Every edge is oriented from the first to the second component. Frobenius on the geometric nodes has these cycle counts.

| place | width $4/h_i$ | fixed | length 2 | length 4 |
|---|---:|---:|---:|---:|
| 0 | 2 | 0 | 0 | 4 |
| $\infty$ | 2 | 2 | 1 | 3 |
| $T^2-3$ | 1 | 0 | 0 | 4 |
| 2 | 4 | 4 | 2 | 6 |
| 3 | 4 | 0 | 0 | 8 |

At zero and infinity act on the two fourth roots of $-1$ or $1$ by $(u,v)\mapsto(1/v,u)$. At the quadratic place $s$ moves through four values and the other quartic ratio at $s=\lambda$ is 4, with all four roots in the residue field of constants of the lift. Over 2 and 3 use the affine actions $z\mapsto g\theta(z)$ on $\Gamma$, up to labelling, for $g=1,\delta(1,0)\tau$ respectively. The [independent test](../../../test_composition57_gln_smoothing.py) normalizes the points in $\mathbb F_{17^4}$ and applies $(s,u,v)\mapsto(s^{17},v^{-17},u^{17})$ including poles. After removing the constant edge direction, the traces on periods for powers $1,2,4$ are $5,11,111$.

## Exact integral cost of the fold

For $m$ parallel edges of positive integral widths $l_i$, write $L_c=\ker(\mathbf Z^m\xrightarrow{\sum}\mathbf Z)$ and use the length pairing $\sum l_i x_i y_i$. This pairing records the effect of replacing each thick node by a path of $l_i$ unit edges. A cycle has the same coordinate along the path. Cochains modulo constants form $L_c^*$, with the addressed differences of Theory 319. In particular **the difference coordinates are integral**. The nontrivial invariant factors here measure the image of the cycle pairing inside that dual. We use only this graph version of the [monodromy pairing](https://api.repository.cam.ac.uk/server/api/core/bitstreams/248a4592-1f2d-4aa3-b0e3-54d725f7e6eb/content#page=17).

**Divisible widths.** Suppose $l_1\mid\cdots\mid l_m$. The first $m-2$ Smith factors are $l_1,\ldots,l_{m-2}$ and the last is $l_{m-1}l_m\sum 1/l_i$. Indeed every $r$-minor of the restricted form is divisible by the product of the $r$ smallest lengths by Cauchy–Binet. Pair $e_i-e_a$ with $e_j-e_b$ for $i,j\le r$ and distinct outside indices $a,b$ to realize that product for $r\le m-2$. In a difference basis the full determinant is $(\prod l_i)\sum 1/l_i$ by the rank-one determinant formula. Thus the base pairing has profile $4^{[4]},24$ and upstairs it is
\[
  1^{[16]},\quad 2^{[32]},\quad 4^{[62]},\quad 768.
\]

For a group $K$ permuting edges and preserving widths, define $\mathcal D=L_c^*/Q L_c$ for this pairing $Q$. The perfect discriminant pairing identifies $(\mathcal D^K)^\vee$ with the coinvariants $\mathcal D_K$. If orbit $j$ has length $k_j$ and width $l_j$, the latter have presentation
\[
 \langle e_j,v\ :\ l_j e_j=v,\quad \sum_j k_j e_j=0\rangle .
\]
Indeed the zero-sum generators before taking coinvariants identify the weighted edges, and the diagonal cochain gives the last relation. Its order is $(\prod_j l_j)(\sum_j k_j/l_j)$. Orbit sizes remain necessary even though all representatives in each orbit have been identified.

| fixed subgroup upstairs | nonunit Smith factors | order |
|---|---|---:|
| $F$ | $2^{[10]},4^{[18]},768$ | $3\cdot 2^{54}$ |
| $F^2$ | $2^{[18]},4^{[34]},768$ | $3\cdot 2^{94}$ |
| $F^4$ | $2^{[32]},4^{[62]},768$ | $3\cdot 2^{164}$ |
| $\Gamma$ | $2^{[2]},4,192$ | 3072 |
| $\langle\Gamma,F\rangle$ | $2^{[2]},4,192$ | 3072 |

To see the factors directly, select a width-four edge $j_0$ and use generators $e_j-(4/l_j)e_{j_0}$ for the others. They have relations $l_j$ and $v=4e_{j_0}$. For a power of $F$ select a different fixed width-four edge to eliminate by the last relation, which then forces $192v=0$ since $\sum k_j/l_j=48$. The last factor is 768. For the last two rows each $k_j$ is a multiple of $l_j$, so the sum relation immediately gives $48v=0$. In particular $F$ fixes the entire deck-invariant discriminant.

## What descends, and what cannot

Write $p_*$ for summing the edge coordinates over each fibre and $p^*$ on cycles for repeating $h_i x_i$ over that fibre. Then $p_*p^*=32$, and the two maps are adjoint for the length pairings. Pullback multiplies cycle energy by 32. The index obstruction on deck-invariant cycles is
\[
 \widetilde L_c^\Gamma/p^*L_c
  \simeq\ker\left(\bigoplus_i\mathbf Z/h_i\to\mathbf Q/\mathbf Z,\quad
          (z_i)\mapsto\sum_i z_i/h_i\right)
  \simeq C_2^2\oplus C_4.
\]
Use the common edge value in each fibre modulo $h_i$. The sum condition allows a zero-sum lift by adjusting one good node. For $F$-invariants the two quartic residues coincide, and an invariant lift exists by the same adjustment. The kernel now has order eight and structure $C_2\oplus C_4$.

The induced pullback on discriminants repeats a cochain **without** the $h_i$ factor. A class dies precisely when that repetition is a length-weighted cycle up to a constant. The cycle must be deck invariant, giving exactly the same obstruction group as kernel. This remains true on fixed parts. If the class is fixed by Frobenius then the cycle giving the repetition is fixed too, by injectivity of the length pairing. The resulting exact costs are

| map | kernel | image order | cokernel |
|---|---|---:|---|
| $\mathcal D_{\rm base}\to\widetilde{\mathcal D}^{\Gamma}$ | $C_2^2\oplus C_4$ | 384 | $C_8$ |
| $\mathcal D_{\rm base}^F\to\widetilde{\mathcal D}^{\Gamma,F}$ | $C_2\oplus C_4$ | 192 | $C_{16}$ |

For the cokernel, dualize using the presentations. The adjoint sends a representative $e_i$ to $h_i e_i$. Without $F$ the kernel is generated by $\sum l_i e_i=6v$, of order eight, since $v$ has order 48. With $F$, let $d_i$ count the base edges grouped into orbit $i$. They are $1,1,2,1,1$. Now $\sum (d_i l_i/2)e_i$ is integral, goes to twice the base diagonal, and doubles to $6v$. It has order 16. The displayed cardinalities show these are full kernels. The [matrix tests](../../../test_composition57_gln_smoothing.py) also check them without a basis change.

Thus imposing arithmetic symmetry **halves the missing cycle index while doubling the cokernel on discriminants**, even though the target discriminant group stays fixed. A weighted real mean and a rational dimension count both miss the effect. This is a joint test for cohomological folds, incidence, local arithmetic and the order of projection and taking invariants. It concerns a graph attached to the degeneration. It does not compute the cuspidal multiplicity or assert invariance under changing the smoothing thickness.
