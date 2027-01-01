# Detecting a rational Hodge class before constructing its carrier

1 January 2027 · [Steering note](steering.md) · [LXI synthesis](../campaign61_algebraic.md) · [LXII plan](../campaign62_plan.md)

**Recommendation.** Add detection as a separate objective within algebraic realization. Keep the existing experiments on exact support, the chosen cycle, integrality, field and continuation. The main reason is the inductive reduction in [Thomas](https://arxiv.org/abs/math/0212216) and [Saito's account of Totaro's observation, introduction and Theorems 1–2](https://arxiv.org/pdf/0806.1461#page=1). The constructive question is how to manufacture one relation with a prescribed nonzero pairing.

This review includes three proposals for mathematical results and finite calculations. They warrant independent review. There is no general proof or claim of novelty.

1. For the degree-33 example the first possible detector degree moves from 9 to **10**. A small-degree equation must encode an arithmetic extension. Through degree 17 every number field defining it must have degree divisible by **12**. At degree 10 its orbit under a projective group of order 81 has at least **27** elements.
2. On the fixed Fermat quartic sixfold the distinction is strict. One singular hyperplane suffices to detect any prescribed nonzero primitive rational Hodge vector after disclosure. Carrying a generic such vector needs at least **five** degrees. Thirteen fixed hyperplanes suffice for all. There is a seven-node ambiguity and a signed pairing formula on the actual nodal branches. See the [quartic argument](../campaign62_quartic.md).
3. At fixed section degree on a fixed smooth projective variety there are only finitely many distinct rational support subspaces. This puts a strong constraint on a proposed geometric search and gives a comparison of the generic and common support degrees below.

## How detection enters the conjecture

Let $X$ have dimension $2p$, let $V$ denote the primitive rational Hodge directions in degree $2p$, and let $i:D\hookrightarrow X$ be a possibly singular ample divisor. Use the polarization on $X$. Set $S_D=\ker[H^{2p}(X)\to H^{2p}(X\setminus D)]$. For a marked $\alpha\in V$, ordinary evaluation and duality on smooth $X$ give
\[
 i^*\alpha\ne0 \quad\Longleftrightarrow\quad
 \exists\beta\in S_D:\ \langle\alpha,\beta\rangle\ne0.
\]
One may demand a rational Hodge witness by splitting the nonzero map to a Tate line on $S_D$. This argument uses the images of rational homology of proper varieties. In a hypersurface one may further remove the ambient multiple of $H^p$ because a degree-$k$ divisor carries $H^p$ over the rationals. A general ambient variety requires its own Lefschetz decomposition and inherited classes.

A useful invariant for a target summand $E\subset V$ is the **linear map** $\pi_E:S_D\to E$. Track its image, its kernel and $S_D\cap E$ separately. For any primitive rational Hodge vector, self-pairing is definite up to sign, so support implies detection. The converse fails even when every Hodge direction is already algebraic. In the full primitive Hodge space of a hypersurface, detecting every vector with the same divisor does imply supporting every vector, since a proper rational subspace has a rational perpendicular. For a smaller $E$ the projected image can be onto while the intersection is smaller.

The [resolution and weight argument](../campaign61_weave_support.md#resolving-and-lifting) lifts a rational Hodge witness to type $(p-1,p-1)$ classes on resolutions of components. On fourfolds Lefschetz $(1,1)$ suffices. In higher dimension induction is needed. The key thought experiment is to choose a nonzero primitive rational Hodge class perpendicular to all classes already shown algebraic. A detector for **every** such residual direction, with the lower-dimensional and Lefschetz reductions in place, precludes a remaining direction. One successful detector on one orbit cannot settle that statement. Saito's vanishing-cycle realization requires the indicated unipotent, weight and Hodge conditions and the actual primitive image of the relation.

## A degree-nine exclusion for the mixed witness

On $F=\sum_{i=0}^5 x_i^{33}=0$ put $a=(19,7,13,10,28,22)$ and $E$ equal to the rational summand of the twenty unit multiples of $a$. The updated bounds are
\[
 10\le k_{\rm det}(E)\le k_{\rm pure}(E)\le 51,\qquad
 34\le k_{\rm pure}(E),\qquad k_{\rm named}=51.
\]
Here $k_{\rm det}(E)$ asks for one nonzero projection onto $E$, and $k_{\rm pure}(E)$ for a nonzero intersection with $E$. The diagonal translates of any nonzero projection span this rational summand by irreducibility of $\Phi_{33}$. A translate of a detector can therefore detect any one specified nonzero vector of $E$. This does not require the same translate to detect all of them. The two lower endpoints have different proofs. Only the prescribed scroll has an equality here. The [LXI common integral upper bound](../campaign61_traces_paired.md) remains 359. Whether detection strictly improves on pure support for this $E$ is open.

Suppose a least-degree detector $f$ has degree $k\le9$. It is irreducible as a polynomial over $\mathbb C$. For a union of proper closed subsets the supported image is the sum of their supported images by strictness of weights in Mayer–Vietoris. A positive-degree factorization would therefore detect on a smaller factor. Multiplicity alone is immaterial.

Choose a primitive rational Hodge witness $\beta$ with nonzero projection to $E$. Use
\[
 R=\mathbb C[x_0,\ldots,x_5]/(x_0^{32},\ldots,x_5^{32}),\qquad
 P=\sum_w (2\pi i)^2c_w x^{w-\mathbf1}\in R_{93}
\]
in [LXI's raw monomial convention](../campaign61_orbit.md#why-the-raw-coefficients-are-the-right-ones). The first variation gives $Pf=0$ in $R$. Every one of the twenty labels $v=ta$ occurs. All other nonzero coefficients have labels in $1,\ldots,32$ with every unit translate of sum 99. There are 557,600 eligible ordered labels, including 2,880 permutations of the exceptional types.

**Step 1. Separate a much smaller part of the unknown vector.** Let $P_{\rm exc}$ be the part on all 2,880 exceptional labels, including all their permutations. It can be larger than the prescribed $E$ part. The [coefficient calculation](grades.md) classifies all 990 sorted types by a signed lattice on a five-cycle. It uses [Gamma reflection and multiplication](https://dlmf.nist.gov/5.5) and the [LXI period computation](../campaign61_orbit_arithmetic.md). Write
\[
 K=\mathbb Q(\zeta_{33}),\qquad \theta=3^{1/11},\quad
 b^2=3(6-\sqrt{33})\sqrt[3]{11}/\sqrt{33},\quad b>0,
\]
where positive real roots are used. Then $P=M+P_++P_-$ with $M$ over $K(\theta)$ and $P_\pm$ over $b^{\pm1}K$ coefficientwise. The sign automorphism $\sigma$ fixing $K(\theta)$ and taking $b$ to $-b$ negates exactly $P_{\rm exc}=P_++P_-$.

A finite-field-extension argument avoids any action on arbitrary complex coefficients of $f$. Solve the linear kernel problem for multiplication by $P$ in degree $k$ over $K(\theta,b)$. There exists a nonzero solution $h$ there because complexification has the solution $f$. Then
\[
 g=f\sigma(h),\qquad Pg=0,\quad \sigma(P)g=0,\quad
                       P_{\rm exc}g=0\text{ in }R.
\]
Here $g$ is nonzero as an ordinary homogeneous polynomial of degree $2k$, also nonzero in $R$ since $2k\le18<32$. In particular the argument allows the original $f$ to have arbitrary complex coefficients.

**Step 2. A forced symmetry at degree 18.** Let $H=\{(\epsilon_i)\in\mu_3^6:\prod_i\epsilon_i=1\}$. A monomial $x^c$ has character $\chi(c)=(c_i-c_5\bmod3)_{i<5}$. Triviality means the six residues agree, allowing all three common values. Every exceptional $w$ has all entries equal modulo three. Hence products in the same output position of $P_{\rm exc}g$ can only involve terms of $g$ with the same character.

In degree 18 partition all $\binom{23}{5}=33,649$ monomials by that character. For every current exponent $u$ and mandatory $v$, if $z=u+v$ lies in the box $z_i\le32$, look for another live exponent $c\ne u$ with $z-c$ among the 2,880 labels. Delete $u$ if any required row lacks a partner. Repeat. Each deletion is necessary since an actual nonzero coefficient at $u$ would otherwise yield a lone nonzero product. The search deliberately ignores all consistency constraints beyond the presence of that partner.

| Character on degree-18 terms | Number of groups | Initial terms per group | Final terms per group |
|---|---:|---:|---:|
| Nontrivial | 30 | 378 | 0 |
| Nontrivial | 50 | 434 | 0 |
| Trivial | 1 | 609 | 604 |

Thus **every** homogeneous degree-18 annihilator of $P_{\rm exc}$ is $H$-invariant, including its interior terms. This is purely a necessary condition. It gives no existence claim for the 604 surviving terms. There can be no nonzero annihilator of smaller degree. Indeed multiplying one by two monomials of complementary degree to 18 differing by a single transfer $x_i\leftrightarrow x_j$ would give two nonzero invariant products with distinct character shifts. This is impossible in ordinary polynomial degree 18, where the quotient is injective.

**Step 3. Descend to the actual section.** This forces $2k=18$. All $H$-translates of $f$ up to scalar are irreducible factors of the invariant $g$. If there were more than one, a group of order a power of three would give at least three, and their product would have degree at least 27. Thus $f$ must lie in a single character. Inside any such character a collision $u+v=c+w$ requires $\chi(w)=0$. This time allow **all** 13,780 eligible labels with $\chi(w)=0$, which includes the all-zero residue as well as both exceptional residues. Apply the same deletion rule at degree nine. All 81 separate lists empty. Even the trivial list goes $62\to27\to0$. This contradicts $Pf=0$, proving the exclusion conditional on the finite checks. No assumption of irreducibility was used for arbitrary solutions of the relaxed linear test.

## A period extension is forced on the equation itself

Suppose now that $f$ detects $E$ at any degree $k\le17$. Write $L$ for the field generated over $\mathbb Q$ by **ratios** of its nonzero coefficients, so arbitrary rescaling costs nothing. Normalize one coefficient to one. The same first-order necessity gives $(M+P_++P_-)f=0$.

I claim
\[
                       b\in K L .
\]
Indeed if $b$ were missing from $K(\theta)L$, the extension obtained by adjoining $b$ would be nontrivial Galois since $b^6\in K$ and $K$ contains $\mu_6$. A nonidentity automorphism sends $b$ to $\xi b$, $\xi\in\mu_6$, fixing the equation and $M$. If $\xi=-1$, subtraction yields $P_{\rm exc}f=0$. Otherwise $1,\xi,\xi^{-1}$ are distinct. The first three powers give a Vandermonde system forcing $Mf=P_+f=P_-f=0$. Both outcomes contradict the absence of exceptional annihilators in degree below 18. Hence $b\in K(\theta)L$. Over $KL$ the degree of $b$ divides six, whereas adjoining $\theta$ has degree dividing eleven. This proves the claim, even with complex equation coefficients.

For a **number field** $L$ the claim forces $12\mid[L:\mathbb Q]$. Here is the group check. The [LXI field calculation](../campaign61_scroll_descent.md) gives $N=K(b)$ normal of degree 120 over $\mathbb Q$. Consider the image $J$ of $\operatorname{Gal}(\overline{\mathbb Q}/L)$ on $N$. It injects into $U=(\mathbb Z/33)^\times$ since an element fixing $K$ and $L$ fixes $b$. The involution $10\bmod33$ fixes the sixth roots of unity and reverses $\sqrt{33}$. A lift sends $b\mapsto\eta^j\alpha b$ with $\eta$ a primitive sixth root and $\alpha=\sqrt{-3}/(6-\sqrt{33})$. Its square multiplies $b$ by $-\eta^{2j}\ne1$. Thus it cannot lie in the image of the injective projection of $J$. Every subgroup of $C_2\times C_{10}$ of order divisible by four contains that involution. Hence $|J|$ divides ten. The fixed field $N^J=N\cap L$ has degree divisible by twelve, as does $L$.

This lower bound concerns the field of the equation. It uses no assumption that a witness cycle descends to that field. In particular a rational-coefficient equation cannot detect this summand through degree 17. This leaves degree 18 over the rationals open. A field satisfying the divisibility test can still fail $b\in KL$.

## How much symmetry must be lost at degree ten?

The note obtains $rk\ge34$ by averaging over the full character kernel. The projective image of $H$ is a much smaller subgroup of that kernel because $a_i\equiv1\bmod3$. It has order 81. Its action on degree-ten **equations up to scalar** only involves differences of characters. For fixed degree $k$, $\sum_{i<5}\chi_i(u)=k$ modulo three, so the first four coordinates of $\chi$ suffice. Let $s$ be the affine dimension of the characters appearing in $f$ within this four-dimensional space. By annihilator duality the projective orbit of $f$ has size $3^s$.

Repeat the **original** mixed test with all 557,600 eligible labels, restricting the unknown equation to each affine subspace in turn. At degree ten [the independent check](ten.py) gives

| Allowed set of characters | Sets tested | Sets with a nonempty relaxed result |
|---|---:|---:|
| Affine plane | 1,170 | 0 |
| Affine hyperplane | 120 | 70 |
| Full space | 1 | 1, with 2,798 of 3,003 terms left |

The 120 hyperplanes are the three translates for each of the 40 normal lines. Pairwise nonempty intersections of distinct nonparallel ones give all 1,170 planes. The counts also follow from $3^2 {4\brack 2}_3=1170$. Smaller supports lie inside a plane. Thus $s\ge3$ is necessary. A degree-ten detector would have $H$-orbit **27 or 81**. It is minimal given the exclusion above, so the same price holds for the underlying divisor. For clarity, two distinct full equations of degree ten cannot differ by a multiple of $F$. A reduced divisor determines its section up to scalar, and a minimum detector is reduced and irreducible by the supported-image sum and the hyperplane Picard theorem on the fourfold.

This gives a concrete test beyond counting. Of the 120 affine hyperplanes, all 45 with normal multiplicities $(4,1,1)$ fail. All 45 with multiplicities $(2,2,2)$ survive. Of the 30 of type $(3,3)$, 25 survive. These are counts of necessary conditions. To go further, enforce one common unknown coefficient on every repeated label, then check the first cycles of incompatible ratios and the complete derivative or transport criterion on any surviving equation.

## What changes outside the original pencil range?

Fix a smooth projective $X$ and a complete linear system $B=|L^k|$. For its universal divisor $q:\mathcal D\to B$, consider
\[
              H^{2p}(X,\mathbb Q)_B\longrightarrow R^{2p}q_*\mathbb Q .
\]
By [constructibility and proper base change, §2.1](https://javier.fresan.perso.math.cnrs.fr/expmot.pdf#page=23) this is a morphism with constructible target, giving restriction on stalks. On each connected stratum of a finite algebraic stratification its kernel is a constant subspace of the fixed domain. Indeed a local subsystem of a constant system embeds by a constant map in each trivialization. At a special point any basis of the kernel has image zero as germs, hence still has image zero nearby. Taking annihilators gives
\[
                       S_{\rm nearby}\subseteq S_{\rm special}.
\]
Thus only finitely many $S_D$ occur at any fixed degree, and both detecting a given class and carrying it are Zariski closed conditions there. Each is constructible and closed in the classical topology. This supplies a test for proposed degenerations above degree 33, with no substitution of negative multiplier degrees into LXI's pencil.

There is a useful quantifier consequence. For a fixed rational vector space $E$, if every rational vector is supported at degree $k$ with a divisor chosen separately, then some **single** divisor of that degree supports all of $E$. Otherwise a finite union of proper rational linear subspaces $E\cap S_D$ would cover $E$. Equivalently, if a finite common support bound is available, the minimum degree for a generic rational vector equals the common support minimum over the rationals. A finite union over the smaller degrees still cannot cover a Zariski open set. This statement concerns rational cohomological support. It gives no integral representative or covering field.

The corresponding inference fails for detection. A finite list of proper subspaces can already span $E$ under projection, so each nonzero target can pair nontrivially with one. The [quartic](../campaign62_quartic.md) exhibits that failure. There is a quantitative converse for the **full** primitive Hodge space $V$ of a hypersurface, of dimension $m>0$. Put
\[
  W_k=\sum_{D\in|\mathcal O_X(k)|}(S_D\cap V).
\]
After-disclosure detection of every nonzero vector at degree $k$ is equivalent to $W_k=V$. If the largest individual image $S_D\cap V$ has dimension $r$, start with one such section, and while the sum is proper choose a rational vector perpendicular to it and a section detecting that vector. Every step raises the dimension. The product of at most $1+m-r$ equations therefore supports all of $V$ in degree at most $k(1+m-r)$. For the quartic and $k=1$ the dimension argument gives 967, compared with thirteen by explicit geometry. For a smaller target summand this procedure with projections alone guarantees universal detection, with no assurance of pure support.

The spaces $W_k$ increase by multiplying equations by a linear form. They eventually stabilize by finite dimension, but equality at two successive degrees does not supply a stopping rule. At a **fixed** degree the residual question is whether the rational span of all images contains a new direction. If the proposed detector has been guessed, the full rank-jump criterion below degree 33 can be restricted to the eligible orbit columns. Their span is the complexification of the rational Hodge subspace by the character projectors. For this simple orbit, even one specified mandatory coordinate suffices to test nonzero projection on a rational subspace. At finite truncation a missing coordinate rejects. Positive certification requires the full test with its proven stopping bound or a geometric argument.

## Proposed addition to LXII

1. **Construct before classifying.** Independently reproduce the quartic calculation with the ruling withheld and reconstruct the global relation on the 128 nodes. Use the actual image $\gamma/2$ and pairing $-128$ with the chosen signs, then test the rank-15 and rank-30 blocks. Keep the seven-node perturbation as a negative control. On another example prescribe a desired pairing before choosing the singularities, verify the entire singular locus, and derive the vanishing relation without using a known cycle to select it.
2. **Seek the first mixed witness.** Begin at ten with the 70 surviving affine hyperplanes in the character space and the full four-dimensional character alternative. Require the period field, the orbit lower bound, a single consistent coefficient law and an actual nonzero exceptional projection. At 18 revisit rational equations. At 33 retain the meridian test. Preserve the separate 34–50 pure search, the 51 transpose and 358–359 common-control problems. Test which proposed smoothings violate the specialization inclusion above.
3. **Target an unproved direction.** On a variety with a partial algebraic span remove that span by the actual polarization. Freeze a residual rational functional. Try to produce a singular section whose vanishing-cycle map has a nonzero row against it. Reject local configurations with no global relation and those whose primitive image lies in the old span. Attempt the resolution and lower-dimensional lift only after that test. Repeat on a variety with inherited ambient classes. The Fermat examples calibrate this procedure and do not by themselves establish new cases of the general conjecture.

## Reproduction and limits

The calculations are confined to this assessment. The campaign repository and its adopted scope are unchanged. The source note's [Python block](note_check.py) is reproduced separately. The [coefficient proof](grades.md) and [quartic proof](../campaign62_quartic.md) use the local LXI equations. A separate C++ calculation used direct tuple differences and a table of eligible orbits. The Python checks here use packed base-128 exponents for degree 18 and bit sets of possible partners at degree ten. The first experimental product restriction to sums of two previous survivors left 544 terms. The final exclusion instead includes **every** degree-18 monomial, leaving 604 in the invariant sector. The weaker restriction suffices and avoids relying on the earlier pruning.

Run from this directory in Python 3.10 or later with assertions enabled.

~~~sh
python3 -B note_check.py
python3 -B verify.py
python3 -B ten.py
python3 -B control.py
~~~

Compare [original counts](replay.txt), [degree-nine proof](degree9.txt), [degree-ten constraints](degree10.txt) and [quartic matrices](control.txt). The last check uses a full-rank minor modulo 17, where 2 has order eight. The rank over the original cyclotomic field is then full. None of these computations formally verifies the geometric arguments. The main open obligation is existence of a suitable global relation for every residual direction on arbitrary smooth projective varieties.
