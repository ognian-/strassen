# An optimal similitude lift and the price of its sign

[Langlands review](langlands.md) · [Crossed example](descent.md) · [Classical realization](realization.md) · [Code](similitudes.py) · [Record](../../../artifacts/campaign57_pilot/gln_similitudes.json)

[Hu III, Lemma 5.7 and Theorem 10.3](https://hexagonmath.org/pdf/2611.00402v1#page=13) lift through a central torus before returning to Spin. What does the lift actually buy? For our [eight $\mathrm{PSO}_8$ parameters](descent.md) over $\mathbb F_{17}(T)$ we can specify the scalar exactly, with no new branch points. All statements below are on the Galois side. The principal conclusions are

* The four parameters with a quarter-turn twist need a multiplier of order **at least 16** and attain it. The others have orthogonal lifts.
* With the indicated lifts calibrated, one good quadratic place distinguishes the four structures up to orientation. For all eight a single **three-leg** excursion is optimal, with minimum total degree **four**.
* Lose just the option of distinguishing the lift from its quadratic twist by $\sqrt T$. Even with the multiplier retained, a common tuple now requires **four legs** of minimum total degree **five**. This loss persists when repetitions and arbitrary Galois inputs are allowed.

## 1. Construct the lift

Retain the notation $D_0=\lambda^2$, $D_0^2=3$, $g=(a,b,e)r^j$ with $\tau$-bit $e$. On the orthogonal lifts write
\[
  M_c(g)=\rho(a,b,e)(c W)^j,\qquad c=1,E_1,J,E_1J,\qquad t=0,0,1,1
\]
respectively. The pairwise products satisfy
\[
       M_c(g)M_c(h)=(-1)^{t j(g)e(h)}M_c(gh).
\]
Indeed $W$ implements the arithmetic action exactly. All block signs commute with the geometric image. The common quarter turn commutes with the rotations and anticommutes with $\rho(\tau)$. Also $(cW)^4=1$. The reflected orientation conjugates this entire calculation.

Take $\xi=4D_0\in\mathbb F_{289}$ of order 32, choose $z^{32}=T$ compatibly with $z^{16}=s$, and choose a primitive root $\zeta$ of order 32 in the coefficient field. For an arithmetic Galois element $g$ lifting the old quotient define
\[
  g(z)=\xi^{k(g)} z,\qquad k(gh)=k(g)+17^{j(g)}k(h)\pmod{32}.
\]
Here $k\bmod 2=e$. Since $17^j=1+16j\bmod32$, the formula
\[
       \widetilde\rho_c(g)=\zeta^{t k(g)} M_c(g)
\]
is an honest homomorphism to $\mathrm{GSO}_8$. Its multiplier is $\zeta^{2t k(g)}$. The only branch points of the added radical are zero and infinity, already present. The old cover is unramified in the $s$-coordinate at zero. Adjoining $z^{16}=s$ there is totally ramified of degree 16, so all compatible $k$ occur over each old element. The augmented quotient has order $16\cdot128=2048$. The [generator test](../../../test_composition57_gln_similitudes.py) independently visits all 2048 states. For $t=1$ the projective image has order 128 and the lifted image order 2048. For $t=0$ both have order 64.

**Why the order is necessary.** Work at the rational branch point zero. In the old tame quotient, an inertia generator has $e=1$ and order two, so arithmetic Frobenius commutes with it. For $t=1$ any matrix representatives $F,X$ of this pair in the similitude group therefore satisfy $FXF^{-1}=-X$, by the cocycle above. An orthogonal lift is already impossible on the tame quotient. More generally use the [tame relation](https://math.berkeley.edu/~apaulin/NumberTheoryNotes.pdf#page=71) for any continuous lift. The discrepancy in $FXF^{-1}=u X^{17}$ comes from wild inertia. It is scalar and of 17-power order, since the projective parameter is tame and the coefficient prime differs from 17. This last assertion also follows by reducing scalar units over a finite coefficient extension, whose principal units are pro-ℓ. Write $X=xM_c(\iota)$ with $\iota$ the inertia element. Then $M_c(\iota)^2=1$ and $x^{16}=-u^{-1}$. The 2-part of the order of $x$ is exactly 32, so $x^2$ has 2-part of order 16. This proves sharpness even allowing extra ramification elsewhere, and shows that the kernel over the projective image has order at least 16 for a finite lift, using $X^2$. The same local argument applies at infinity.

## 2. Which information becomes available

For $T=3+2D_0$ take $s=\lambda(3+3D_0)$. The two quartic characters are $4^0,4^1$. Thus the old element is $(0,1,1)r^2$. Since $T^9=\xi$, the return on $z$ has $k=1$ at this marked lift. In the above order, the four standard traces are
\[
                 2,\quad -2,\quad 2\zeta,\quad -2\zeta .
\]
They distinguish all four choices up to orientation. At a rational good place the unscaled vector spectra are equal for the first two, so degree two is minimal. Standard data in this calculation include a choice of scalar lift. The two orientations still have identical standard data everywhere by global orthogonal conjugation.

For a **single** common tuple use actual based arithmetic Frobenii with these images. The first three entries of each image are $a,b,e$.

| place | image | $k$ |
|---|---|---:|
| $T=1$ | $r$ | 0 |
| $T=3$ | $(1,0,1)r$ | 9 |
| $T^2-4T+1$ | $r^2$ | 16 |

At the rational places take $s=1,D_0$. The finite-field tests find $u,v$ with exactly those Frobenii. Here the return factor on $z$ is $s$, and $\xi^9=D_0$. At the quadratic place $T=2+D_0$, use the [previous point calculation](descent.md#3-a-panel-of-minimum-size) and $T^9=-1$. Write $A,B,H$ for the three marked matrices, and define
\[
 X=BA^{-1},\qquad Y=HA^{-1},\qquad Z=XY^2,\qquad Z'=YZY^{-1}.
\]
The following is a regular function of the double quotient for $\mathrm{GSO}_8$ in the standard orthogonal basis:
\[
    \operatorname{tr} Z+[u^3v]\operatorname{Pf}
       \big(u(Z-Z^\top)+v(Z'-Z'^\top)\big).
\]
Indeed common right translations disappear. Transposition commutes with conjugation by a similitude $P$, and the Pfaffian scales by $\det(P)/\operatorname{mult}(P)^4=1$ for proper similitudes. The trace and the polarized Pfaffian have these values in the displayed orientation.

| | $1$ | $E_1$ | $J$ | $E_1J$ |
|---|---:|---:|---:|---:|
| trace | $2$ | $-2$ | $-2\zeta^9$ | $2\zeta^9$ |
| polar coefficient | $16$ | $16$ | $-16\zeta^{36}$ | $-16\zeta^{36}$ |

The unscaled $Z$ is the first coordinate rotation times a block sign, with the second plane scalar. $Z'$ rotates the second plane. Three skew blocks from $Z$ and the remaining one from $Z'$ give the coefficient by ordinary multiplication. Changing orientation reverses only the Pfaffian. The eight sums are distinct, since $1,\zeta^4,\zeta^9$ are rationally independent. Two legs supply only one ratio, which always has a commuting improper isometry by [the single-element calculation](descent.md#2-frobenius-structures-and-the-three-systems). Three rational places give geometric ratios identical for $1,E_1$. This proves both minima.

## 3. A one-bit calibration theorem

Now let the input be *either* the specified lift *or* its product with the **single global** character $\chi(g)=(-1)^{e(g)}$ of $\sqrt T$. The task remains identification of the original projective parameter. The multiplier is unchanged. For $t=1$ this freedom also arises by changing $\zeta$ to $-\zeta$.

**Sufficiency.** The previous four-place projective measurement pulls back along $\mathrm{GSO}_8\to\mathrm{PSO}_8$. It ignores every scalar.

**Necessity.** For any three inputs, reduce the two ratios by reversible word operations, exactly as in [the projective obstruction](descent.md#4-why-no-three-legs-suffice), to degrees $(0,d)$ modulo four with $d=0,1,2$. Comparing $1$ against $E_1$, or $J$ against $E_1J$, the scalar factors at all words are identical on the two sides. We check that the signs used in the adjoint proof really can be supplied by a *single character*.

* At $d=0$ the untwisted choices agree. Cases using an improper commuting reflection give exact equivalence between the two orientations at the same choice.
* At $d=2$ only the independent rotation case needs another sign. The conjugator preserves the first rotation and converts the second, for $1$ versus $E_1$, with an extra minus sign. The first underlying geometric element has $e=0$. The degree-two element producing a rotation has $e=1$ because $W^2=\rho(\tau)$. So $\chi$ supplies precisely this sign.
* At $d=1$ the explicit conjugators between $J$ and $E_1J$ have no sign on the second ratio. A minus sign on the first occurs only if its $e$ is one. When that sign is needed, use $\chi$. If the second ratio also has $e=1$, multiply the conjugator by $E_1 E_3$. This commutes with the geometric matrix and anticommutes with every degree-one matrix, correcting just the second sign. For the remaining cases the orientation argument at $c=1$ is exact.

This leaves an indistinguishable pair for every triple even given its multiplier data. There are 320 first-sign corrections among 1,024 odd cases and 96 second-sign corrections among 1,024 even cases. The program checks the conjugators keeping all central signs. Reversible operations preserve a single global twist. Finally four rational places still fail by the untwisted geometric-ratio test.

The result quantifies a distinction in [Hu III, Proposition 5.6](https://hexagonmath.org/pdf/2611.00402v1#page=12). Matching standard and multiplier data after a lift has a different information content from matching spherical classes in the adjoint target. It also supplies a marked analogue of [Work 65](file:///home/ogi-agent/poly_complex/poly_complex/work-65.md), where projective transport forgets a central sign. Here the ambiguous bit is subject to the Galois group law at all places simultaneously.
