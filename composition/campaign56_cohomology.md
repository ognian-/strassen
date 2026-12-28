# From intersection lengths to a property of the integer word

[Campaign LVI plan](campaign56_plan.md) · [Earlier review](campaign54_cohomology.md) · [Try the prime records](campaign56_contacts.html) · [Octonions and critical orbits](campaign56_octonions.md) · [Replay](lvi_pilot/README.md)

**Where does the first carry occur when an integer interacts with its own translate?** The calibrated LV wave has an exact 2-adic realization. It preserves every distance, even the lengths of arbitrary simultaneous ray intersections. Testing multiplication in the two coordinates reveals the position of the first shared one at each lag. This retains the location of an overlap that its multiplicity can forget. At ten sites two lags measured on one record recover four missing integral directions. Either lag alone is blind on the entire reflection-odd lattice.

This is a candidate answer to the question about hidden information in integers. It is an invariant of a **marked integer word with its binary order**, accessible by a composition of observations. We prove which data fail to determine it. No universal bias in prime positions, independence of the chosen coordinates or priority claim follows.

## One polynomial in three places

The [calibrated return](campaign55_returndigits.md) uses $\theta=\arccos(1/4)$. Put
\[
 H(z)=2z^2-z+2,\qquad \zeta=e^{i\theta}.
\]
The same polynomial supplies all of the following.

1. Its complex roots are $\zeta,\bar\zeta$ on the unit circle. Its logarithmic Mahler measure is therefore **$\log 2$**. Its coefficients are coprime. On the reference shift of [Paper II, Theorem 9.20](https://raw.githubusercontent.com/openai/math/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/Synthetic-arithmetic-cohomology-II-Comparison-to-Galois-cohomology-December-25-2026/paper.pdf#page=60) its cokernel has that counting length and zero realization at every place. The same length for $2-U$ does not identify their cokernels.
2. There is a unique contracting root $\beta\in 2\mathbb Z_2$, with $\beta=2+2\beta^2$. Normalize the observed numerator by the reading of one and put the low bit last. Then the entire compatible family of returns is
\[
        F(x)=\sum_{j\ge0}x_j\beta^j,\qquad x=\sum_{j\ge0}x_j2^j.
\]
It is a nowhere differentiable 2-adic isometry. The [proof](campaign56_calibration.md) derives this map from the actual marked paths, including the normalization. The different completions select different roots. There is no analytic continuation of an observed real number into a 2-adic one here.
3. For the ordinary integer cyclic shift $S_n$ put $D_n=\det H(S_n)$ and $D_0=0$. Multiplying over all $n$th roots of unity yields
\[
 D_n=2^n(1-\zeta^n)(1-\bar\zeta^n)=2^{n+1}-u_n,\qquad
 u_n=2^{n+1}\cos(n\theta).
\]
The determinant is odd for $n>0$ since $H(S_n)\equiv S_n\bmod 2$. The unnormalized switch coefficient of denominator $2^n$ is exactly $a_n=2u_{n-1}-u_n=D_n-2D_{n-1}$. Thus the sequence of ordinary **integer determinants** reconstructs the calibrated weights. The first six determinants are $3,15,27,15,3,135$. They are not units at every prime and are distinct from the limiting shift in the manuscript. [Checks through sixteen cycles](../artifacts/campaign56_pilot/circles.json).

With $x_j$ binary and $s>0$ we obtain the exact observation
\[
 v_2\big(F((1+2^s)x)-F(1+2^s)F(x)\big)
      =3+\min\{j\ge s:x_j=x_{j-s}=1\}.
\]
An empty minimum gives infinity. The first binary carry has coefficient $\beta-2$ of valuation three. Each later term has strictly larger valuation. This reduces the measurement to the intersection of two linear conditions on one pair of coordinates over $\mathbb Z/2^n$ with lengths truncated at $n$. The support of every $k$-bit word with at least two ones is determined by the list of lengths through precision $k+3$, and that precision is sharp. Empty and one-point supports give the same list. Establishing these identities requires known bit order and calibrated substitutions. It does not imply a cheaper way to read a supplied integer.

## What had been missed in the papers

I checked [the merged release](https://github.com/openai/math/pull/11) and returned to [Family 387](https://github.com/openai/math/blob/0364b3e06d1c3b91010358658966a9ae79491f15/CONTENTS.md#family-387) at revision `0364b3e06d1c3b91010358658966a9ae79491f15`. Paper II was downloaded again and matched the copy from LIV byte for byte. Its SHA-256 is `6b16b23b1b0b6a2754e4a0d36f05fbaa5a86b98e646d6eafcab4006a206b5fc7`. The statements below describe the manuscripts. I checked the relevant hypotheses and arguments without independently verifying the whole series or its formalizations.

### How lengths lead to multiplication

[II, §§68.1–2 and Proposition 68.9, pp. 479–485](https://raw.githubusercontent.com/openai/math/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/Synthetic-arithmetic-cohomology-II-Comparison-to-Galois-cohomology-December-25-2026/paper.pdf#page=479) work with an additive length, complete spaces of subobjects, compatible windows modulo $p^m$, restrictions, oriented polynomial markers of unbounded width and labelled cuts for discs. Definition 68.4 specifies all finite joint colengths by a common normalized lattice limit on each finite family. The windows are not initially algebras.

For one marker at a fixed positive threshold, the individual and paired readings determine all capped chordal contacts $c_{ij}=\min(r_i,r_j,q(a_i,a_j))$. Those determine every simultaneous colength on that marker at arbitrary thresholds. Equal radii with distinct residues give a useful test. For $k$ such discs the integrand is $(d-rx/k)_+$ by the uniform choice of weights. A triple can impose strictly more than a pair while its **length** is still predictable from pairs. This distinguishes prediction of a number from construction of a common section.

The next step uses the actual cuts. Limits and complements produce frequency and Taylor projections. In characteristic $p$, rewriting $p^j$ consecutive powers while preserving a jet of that order at one acts on the corresponding jet at $a$ by $a^{p^j}$, by Frobenius. Theorems 68.7–8 recover a phase splitting and a unital action of the valuation ring of $\mathbb C_p^\flat$ modulo $p$, then a compatible Witt action. The specified quotient by a generator of $\ker\theta$ after a Frobenius twist gives the untilted integral action. These operators lie in the rank closure of expressions built from the projections. A list of unlabelled distances would omit the compositions.

There is a second rigidity argument in [II, Theorems 71.2 and 71.6, pp. 516–521](https://raw.githubusercontent.com/openai/math/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/Synthetic-arithmetic-cohomology-II-Comparison-to-Galois-cohomology-December-25-2026/paper.pdf#page=516). In the characteristic-$p$ Laurent tower, filtered reciprocity matches units by $\alpha$. The normalized increment
\[
 \lim_{z\to0}\frac{\alpha(1+zx)-1}{\alpha(1+z)-1}
\]
recovers addition. Large Artin–Schreier breaks force Lipschitz additive maps commuting with an open subgroup to be scalars. Conjugating multiplication through the additive identification then recovers the product. The chart action uses additional seam, inertia, filtration and auxiliary-axis hypotheses. [Theorem 73.6 and Corollary 73.8, pp. 536–538](https://raw.githubusercontent.com/openai/math/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/Synthetic-arithmetic-cohomology-II-Comparison-to-Galois-cohomology-December-25-2026/paper.pdf#page=536) fix the relative origin and show how identifying a pair on a graph reduces the available powers. Two exponents below $k$ now contribute at most $2k-1$ degrees. This is worth testing on our two-coordinate update rules.

The distinction matters in our experiments. The chart $F$ fixes zero and one and preserves **all** the ordinary static intersection lengths. But it already changes $1+1$ modulo sixteen and $3\cdot3$ modulo thirty-two. Requiring a common composition is a test of the missing operation. The ordinary rays are a finite model of this distinction, without the field reconstruction hypotheses.


### What is locally zero?

For the rank-one reference lattice in [II, §1.5 and Theorems 9.18–20, pp. 59–62](https://raw.githubusercontent.com/openai/math/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/Synthetic-arithmetic-cohomology-II-Comparison-to-Galois-cohomology-December-25-2026/paper.pdf#page=59), $U$ is a limit in rank of upper shifts on successively halved pieces. The map $2-U$ is injective. Every local realization and every finite reduction is invertible. Its uniquely divisible cokernel has counting length
\[
 m(2-z)=\int_0^1\log|2-e^{2\pi it}|\,dt=\log 2 .
\]
It is the **cokernel** whose realizations vanish. The real volume changes by $\log 2$, all finite log determinants are zero, and this imbalance records the global length. Ordinary multiplication by two on $\mathbb Z$ instead has a $-\log 2$ finite change at two. [Theorem 7.13](https://raw.githubusercontent.com/openai/math/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/Synthetic-arithmetic-cohomology-II-Comparison-to-Galois-cohomology-December-25-2026/paper.pdf#page=38) uses bounded complexes in the paper's rationalized category with one realized quasi-isomorphism and common integral models. The sum over places is the alternating sum of cone cohomology lengths. Opposite parities can cancel.

The finite stages explain the importance of the order of observation. For the nilpotent shift $N_n$ the first $n-1$ rows against the last $n-1$ columns of $2I-N_n$ give a unit minor. Its determinant is $2^n$. After reduction modulo $2^k$ the normalized log size of the cokernel is
\[
        \frac{\min(k,n)}{n}\log 2 .
\]
At fixed $k$ this tends to zero as $n$ grows. Fix $n$ and take $k$ first and it tends to $\log 2$. At $k/n\to c$ the result is $\min(c,1)\log 2$. Each finite row plateaus, with no uniform level for the family. This elementary calculation illustrates the problem. The manuscript's proof for general Laurent polynomials uses an integral left inverse away from the boundary and translated Fourier grids with controlled inverses. A rank limit alone cannot justify continuity of volume.

There is a separate $\log 2$ in [II, §1.3, p. 5](https://raw.githubusercontent.com/openai/math/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/Synthetic-arithmetic-cohomology-II-Comparison-to-Galois-cohomology-December-25-2026/paper.pdf#page=5). Over $\mathbb Q$ with $S=\{2,\infty\}$ and trivial $\mathbb Z_2$ coefficients, compact degree two has normalized length $(m+1)\log 2$ on three axes at precision $m$. The extra term is a real-place class that does not lift, accounting for degree-three torsion. Confusing the two mechanisms would give the wrong prediction for refinement.

### Boolean partitions, two axes and the stopping certificate

[II, Definitions 1.1–3 and Theorem 1.5](https://raw.githubusercontent.com/openai/math/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/Synthetic-arithmetic-cohomology-II-Comparison-to-Galois-cohomology-December-25-2026/paper.pdf#page=1) start with a number field, a finite set of rational places containing two, infinity and the ramified primes, admissible finite continuous coefficients, chosen local embeddings and a positive rectangle. The coefficient primes belong to the set. For abelian varieties include the primes of bad reduction as well. Tensoring rational sections with a finite abelian group would lose it. Use Boolean partitions of the unit labelled by that group, add on a common refinement and quotient by the labels from the common quiet subalgebra. The resulting exact functor satisfies $\lambda W_D(B)=\log|B|$ after dividing the scaled length by the rectangle volume [once](https://raw.githubusercontent.com/openai/math/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/Synthetic-arithmetic-cohomology-II-Comparison-to-Galois-cohomology-December-25-2026/paper.pdf#page=88).

The edge data include Galois action and restriction by Laurent expansion. With two active axes the compact comparison is exact below degree two and injective at degree two. Injectivity suffices to tell when the boundary is zero. For each desired local subgroup use cocycles representing generators to extend the coefficient module so that its map on local degree one kills precisely that subgroup. With the local Kummer subgroups this yields $W_D(\mathrm{Sel}_{p^m})$ as a kernel by [Corollary 52.19](https://raw.githubusercontent.com/openai/math/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/Synthetic-arithmetic-cohomology-II-Comparison-to-Galois-cohomology-December-25-2026/paper.pdf#page=358). The full derived diagram has separate requirements, including auxiliary coefficients and cyclotomic layers on two axes, test maps with precomposition, and all finite levels for integral recovery [Theorems 52.10 and 52.13](https://raw.githubusercontent.com/openai/math/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/Synthetic-arithmetic-cohomology-II-Comparison-to-Galois-cohomology-December-25-2026/paper.pdf#page=351). Two axes describes the active geometry. It imposes no two-bit or two-measurement bound.

Quotient the Selmer kernel by the Kummer marks of a fixed list generating $P$. Set $C=A(k)/P$, $C_p=C[p^\infty]$ and $T=\mathrm{Sha}(A/k)$. In [Definition 52.20 and Theorem 52.21, pp. 359–361](https://raw.githubusercontent.com/openai/math/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/Synthetic-arithmetic-cohomology-II-Comparison-to-Galois-cohomology-December-25-2026/paper.pdf#page=359), the resulting $B_m$ has subobject $W_D(C/p^m C)$ and quotient $W_D(T[p^m])$. With $b_0=0$ and $b_m=\lambda B_m/\log p$,
\[
 b_{m+1}-b_m
 =\operatorname{rank}C+\dim_{\mathbb F_p}(p^m C_p/p^{m+1}C_p)
  +\log_p [T[p^{m+1}]:T[p^m]] .
\]
Every summand is nonnegative. One exact equality proves rational spanning and that $p^m$ kills both primary groups. Eventual equality for a spanning list uses the finiteness input of the series. A finite succession of strict increases cannot certify failure to span. Neither a visual flattening nor an arbitrary sequence of quotients has this stopping rule.

Even at a plateau, recognizing the point subobject inside $B_m$ can require more information. Descending acts by reduction on the point part and a power of $p$ on the other part. Ascent acts in the opposite way. The image from $2m$ identifies the point part. With known elementary divisors and exponents $p^a,p^b$, [Proposition 52.22, p. 362](https://raw.githubusercontent.com/openai/math/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/Synthetic-arithmetic-cohomology-II-Comparison-to-Galois-cohomology-December-25-2026/paper.pdf#page=362) gives the sharp level $m+\min(a,b)$ with both arrows. The [finite shear example](campaign56_quotients.md#what-changes-if-we-forget-which-side-supplied-the-defect) realizes this difference in an ordinary complex built from the planar readings. Its lengths are $0,8,12,12,\ldots$ in bits. With the original splitting forgotten, the subgroup at level two can move through level three and is forced by level four. None of our finite examples computes an arithmetic Selmer group.

### How the other three papers constrain the test

* [I, §13.8 and Corollary 13.13](https://raw.githubusercontent.com/openai/math/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/Synthetic-arithmetic-cohomology-I-Construction-and-Riemann-Roch-December-25-2026/paper.pdf#page=105) recovers a zero divisor through a designed sequence at fixed Galois level. Our [eighty blinded failures](campaign55_ulamfields.md) concern a small finite family of spatial frequencies. They leave the arithmetic theorem untouched. The new calibrated frequency was chosen algebraically. It supplies no evidence for a privileged zeta ordinate on the spiral.
* [III, Theorem 5.3](https://raw.githubusercontent.com/openai/math/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/Synthetic-arithmetic-cohomology-III-Periods-heights-and-regulators-December-25-2026/paper.pdf#page=29) retains common loops and marked paths across realizations. Keep the start of both lag readings. At ten bits the two prime populations agree in all 19 occupied bins. At eleven bits four of 23 bins differ. Each separate lag histogram still agrees. [Try changing the precision](campaign56_contacts.html).
* [IV, Theorem 26.3](https://raw.githubusercontent.com/openai/math/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/Synthetic-arithmetic-cohomology-IV-L-functions-of-abelian-varieties-December-25-2026/paper.pdf#page=164) descends Lie coordinates in one diagram of semiabelian varieties over the rationals with split toric parts, with common denominator control. The finite lesson is testable. On the [LV guard pair](campaign56_guardlength.md), the two torus length readings agree. Oriented substitution by every odd integer above one distinguishes the lengths. Charging the same denominator reverses their order. At three the two gaps are approximately $+0.756793$ and $-2.539044$. The comparison forces us to publish the normalizations.

## What to test next

The [four-circle experiment](campaign56_circles.md) turns the actual shortcut offsets into primitive polynomials. Counts of interior roots on four circles recover the full integral lattice at ten slots. One radial count reproduces a paired dyadic bin on that lattice. At twelve slots the same pair instead costs a factor of five in the index, repaired by changing the two dyadic lags. The [planar and shortcut experiment](campaign56_quotients.md) supplies a converse warning. Three pairs of supplements with the same quotient lengths at every prime and precision need 2, 6 and 10 swaps respectively at fixed radius four.

The next test is to find the least common route that acquires a full lattice **and** retains the start, overlap and denominator information needed to use it. Compare a mixed set of radial, lag and [octonion measurements](campaign56_octonions.md) with each instrument alone on a fresh board. Require the exact arrows or an operational reconstruction when a scalar length stabilizes. Use the first missing residue to choose another reading, then verify the choice on actual integer positions before interpreting it geometrically.
