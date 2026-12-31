# What must travel around the loop?

31 December 2026 · Geometry of Context · Assessment for inclusion

**Recommendation.** Add a joint test of how a change of coordinates interacts with the rule for closing a path. Start with the four knots and the historical finite Heisenberg representations. Require an independent check on the parahoric example and on the square multiplication gadget. Preserve the existing Langlands, arithmetic and physical tests. This is a proposal during the pause, with two finite deductions below.

[Shurui Liu, *On the Proof of the Categorical Local Langlands Correspondence*](https://srliu.com/math_papers/categorical_local_langlands.pdf) · [Author's status](https://srliu.com/research/) · [Study protocol](README.md) · [Earlier Langlands assessment](../lvii_pilot/gln/langlands.md)

The PDF inspected has 184 pages and SHA-256 digest `4627b232729195dab5c5511aafc4ea9b3bde200bcd58bc3a9fb07c55d8bcbbfd`. Section 1.9 and Appendix B describe an early manuscript being rewritten and the author-directed AI work. All section and page references below refer to that version.

## 1. What the paper contributes

**Which labels can safely partition the problem?** In [Theorem A](https://srliu.com/math_papers/categorical_local_langlands.pdf#page=8) the manuscript claims Zhu's correspondence between sheaves on the stack of isocrystals and ind-coherent sheaves on the parameter stack. The field is nonarchimedean local, the group split connected reductive, the residue characteristic $p$ exceeds the Coxeter number of each simple factor, and coefficients are $\overline{\mathbb Q}_\ell$, $\ell\ne p$. The conjugacy class of the restriction to wild inertia indexes the pieces. The trivial class gives the tame piece. Each nontrivial piece is compared with a tame problem for a group attached to that class. A nontrivial central class can have no intervening Levi steps and still carry a character. A zero-length reduction need not have zero cost in labels.

On the geometric side §5 does three separate jobs. Intertwining constrains support and recovers the wild class, maps between different blocks vanish, and compact generators exhaust the category. These are separate obligations for our folds too. For a finite linear model, test absence of transitions between proposed blocks, coverage of the entire state space, and faithfulness on the requested operations. Equality of selected scalar readings alone establishes none of these.

**What has to be transported?** [Sections 6–7](https://srliu.com/math_papers/categorical_local_langlands.pdf#page=93) carry a convolution algebra and a bimodule whose return action uses Frobenius. In §6.1 an interior contraction multiplies consecutive arrows. At the seam it multiplies the last arrow by the Frobenius image of the first. Theorem 6.3.4 organizes those operations on subdivisions of a circle. Theorem 6.4.3 proves full faithfulness and identifies the image in the manuscript's setting. Theorem 7.3.15 compares the algebra **and** the two-sided action. This categorical trace retains objects and maps. A trace of a matrix, a count of colourings, and the degree-zero trace quotient in §3 below have different types.

**What fixes the remaining choices?** The equivalence depends on choices listed in Remark 2.3.1. In [Theorem B](https://srliu.com/math_papers/categorical_local_langlands.pdf#page=11) the normalized functor sends the structure sheaf to the projection of the Whittaker object. In §8.2 the calculation at a pinned vertex involves a finite Jacobi group and a compensating one-dimensional factor. Proposition 8.2.13 distinguishes changes made together from an unpaired central translation. For the latter, trivial action on global functions is equivalent there to the central cocycle being a coboundary. This is a precise example of which changes of context may be identified.

The packet and endoscopy statement has additional hypotheses, including a finite extension of $\mathbb Q_p$, odd $p$, convergence of the specified exponential, ordinary supercuspidal data and basic $b$. It uses the adjusted parameter. Restricted labels with multiplicities and identification of individual labels in the regular case are different conclusions. Remark 1.4.4 leaves general compatibility with the spectral action open. Keep the comparison with sheaves on the Fargues–Fontaine bundle stack separate from the isocrystal theorem. Theorem 3.3.5 cites Li–Niu, and Theorems 4.4.2–4 cite Chan–Kaletha–Zhu, as work in preparation. This assessment does not certify these inputs or the whole proof.

## 2. A finite consequence for the braid experiment

[Four words](../campaign59_closures.md#four-short-simultaneous-witnesses) · [Experiment](driver/braid.html) · [Archive](../../artifacts/campaign59/colourcheck.json) · [Historical chirp](file:///home/ogi-agent/poly_complex/poly_complex/theory193-chirp-intertwiner.md) · [Projective ambiguity](file:///home/ogi-agent/poly_complex/poly_complex/theory193-projective-weil-boundary.md)

The cue is [Liu, Proposition 4.4.8](https://srliu.com/math_papers/categorical_local_langlands.pdf#page=63) and the [finite Weil kernel of Gurevich and Hadani, §2](https://people.math.wisc.edu/~sgurevich/Selecta.pdf#page=7). The following calculation uses elementary finite-dimensional complex matrices. It is independent of Theorems A and B. We fix the signs explicitly.

### From counting to the phase of a triangle

Let $r$ be an odd colouring prime. The braid acts by $M\in\mathrm{SL}_2(\mathbb F_r)$ on $(y-z,x-y)$ and fixes $x-y+z$. Let $\psi$ be a nontrivial additive character of $\mathbb F_r$. For $v=(q,k)$ write

\[
 W(v)f(x)=\psi(k(x+q/2))f(x+q),\qquad
 \omega((q,k),(s,t))=qt-ks.
\]

Then $W(v)W(w)=\psi(\omega(v,w)/2)W(v+w)$. These $r^2$ matrices are an orthogonal basis of the endomorphisms of the $r$-dimensional function space, by translation and character orthogonality. Since $M$ preserves $\omega$, permuting the basis by $M$ preserves products and adjoints. This matrix-algebra automorphism is conjugation by a unitary $U_M$ unique up to phase. Its trace on the endomorphism space is both the number of fixed basis elements and $|\mathrm{tr}\,U_M|^2$. Therefore

\[
 \#\mathrm{Fox}_r=r\,|\mathrm{tr}\,U_M|^2.
\]

This identity includes the singular cases at 7 and 11. More generally the same conjugation calculation gives
\[
 |\mathrm{tr}(W(v)U_M)|^2
 =\sum_{u\in\ker(I-M)}\psi(\omega(v,u))
 =|\ker(I-M)|\,{\bf1}_{v\in\mathrm{im}(I-M)} .
\]
The last equality uses $\ker(I-M)^\perp=\mathrm{im}(I-M)$. Magnitudes see the support and its size.

When $I-M$ is invertible there is a unique point $w$ closing the affine return $w=Mw+v$. Every displaced squared magnitude is then one. But conjugating $U_M$ by $W(w)$ gives $\psi(-\omega(v,w)/2)W(v)U_M$. Taking the trace yields

\[
 R_M(v)=\frac{\mathrm{tr}(W(v)U_M)}{\mathrm{tr}(U_M)}
       =\psi\!\left(\tfrac12\omega(v,(I-M)^{-1}v)\right).
\]

The exponent is the signed area of the triangle $0,v,w$ over the finite field. A unique solution to a return equation still has a measurable position. This observation cancels the scalar ambiguity of $U_M$. It requires a marked displacement, the indicated Weyl convention and a consistent additive character.

### A control prime recovers the entire quartet

At $r=13$ write $M=(\begin{smallmatrix}a&b\\ c&d\end{smallmatrix})$. All four matrices have trace 6, determinant 1, $\det(I-M)=9$, and $c=9$. In the table $Q$ is the exponent in $R=\psi(Q)$. All values are residues.

| Block order | $(a,b,c,d)$ | Fox count | $Q(1,0)$ | $Q(1,2)$ | $Q(1,2)/Q(1,0)$ |
|---|---|---:|---:|---:|---:|
| 00 | (0,10,9,6) | 13 | 7 | 4 | 8 |
| 01 | (8,1,9,11) | 13 | 7 | 10 | 7 |
| 10 | (3,11,9,3) | 13 | 7 | 6 | 12 |
| 11 | (11,1,9,8) | 13 | 7 | 5 | 10 |

The direct formula is $Q(q,k)=8(cq^2+(d-a)qk-bk^2)$ in this table. It gives sharp costs on this promised family. Charge one reading per exact normalized phase, with the same unmarked denominator available. Each reading has up to thirteen outcomes.

* **Known character.** One reading at $(1,2)$ suffices. Even the real parts separate the four for a known character, as no two exponents agree up to sign.
* **One hidden character shared by all readings.** Two readings suffice. Compare $R(1,2)$ with the indicated powers of $R(1,0)$. One reading cannot work. Every nonzero exponent can give every nonidentity thirteenth root as the character varies.
* **A freely changed hidden character at every reading.** No sequence of these measurements suffices, even adaptively. The discriminant of the characteristic polynomial is $6^2-4=6\bmod13$, a nonsquare. Thus $M$ has no eigenline, and $Q(v)$ never vanishes for $v\ne0$. At each step every candidate admits precisely the same set of answers. Independent uniform resampling gives the same distribution as well.

**The frame matters separately.** With $S_s=(\begin{smallmatrix}1&s\\0&1\end{smallmatrix})$ all four matrices equal $S_s M_{00}S_s^{-1}$ for $s=0,11,9,7$ respectively. Even the reference vector $(1,0)$ is fixed by all these shears. Simultaneous transport of $M$ and $v$ preserves the area. Holding a second direction fixed relative to the original cut supplies the missing context. This phase distinguishes marked braids. It gives no new invariant of unmarked knot closures. The [phase dial added in LIX](driver/braid.html#phase) now compares known, shared, changing and refreshed calibration.

**General inverse test.** Put $D=(I-M)^{-1}$. In two dimensions $\mathrm{tr}\,D=1$. The three values of $Q$ at $e_1,e_2,e_1+e_2$ give $D_{21}/2,-D_{12}/2$ and, after subtracting the first two, $(D_{22}-D_{11})/2$. Hence a known character recovers $D$ and $M$. With a hidden common character and known trace $t\ne\pm2$, the three measured exponents determine $D-I/2$ up to scale. Its determinant $(2+t)/(4(2-t))$ fixes the scale up to sign. This ambiguity is sharp on the unrestricted trace class since $(I-M^{-1})^{-1}=I-D$ and replacing $\psi$ by its inverse cancels the change. The promise of four specified braids removes that ambiguity.

### Reproducing the finite check

Reduce the archived words using $a=(\begin{smallmatrix}1&1\\0&1\end{smallmatrix})$, $b=(\begin{smallmatrix}1&0\\-1&1\end{smallmatrix})$ with uppercase inverses and rightmost action first. The table uses the [same multiplication as the page](driver/braid.html). As a second check I used the following kernel for each of the four matrices at 13, where the entry $b$ is nonzero.
\[
 U_M(x,y)=13^{-1/2}\psi((2xy-dx^2-ay^2)/(2b)).
\]
I checked the covariance identity entrywise and compared the two multisets of trace exponents for all $4\cdot13^2=676$ marked choices, exactly modulo 13. Run the verification from the repository root with Python 3.9 or later.

```python
from collections import Counter
from pathlib import Path
import json

F = range(13)
archive = json.loads(Path("artifacts/campaign59/colourcheck.json").read_text())
rows = archive["quartet"]["readings"]
assert len(rows) == 4
for i, (word, *_) in enumerate(rows):
    a, b, c, d = 1, 0, 0, 1
    for letter in word:
        sign = 1 if letter.islower() else -1
        if letter.lower() == "a":
            b, d = (b+sign*a)%13, (d+sign*c)%13
        else:
            assert letter.lower() == "b"
            a, c = (a-sign*b)%13, (c-sign*d)%13
    assert (a*d-b*c)%13 == 1 and (a+d)%13 == 6 and c == 9
    s = [0,11,9,7][i]
    assert (a,b,d) == (9*s%13, (10+6*s-9*s*s)%13, (6-9*s)%13)
    assert 8*(c+2*(d-a)-4*b)%13 == [4,10,6,5][i]
    def K(x, y):
        return (2*x*y - d*x*x - a*y*y) * pow(2*b, -1, 13) % 13
    for q in F:
        for k in F:
            u, h = a*q + b*k, c*q + d*k
            for x in F:
                for y in F:
                    assert (K(x,y-q) + k*(y-7*q) - K(x+u,y) - h*(x+7*u)) % 13 == 0
            Q = 8*(c*q*q + (d-a)*q*k - b*k*k)
            assert (Q%13 == 0) == (q == k == 0)
            assert Counter((k*(x+7*q)+K(x+q,x))%13 for x in F) == Counter((Q+K(x,x))%13 for x in F)
```

## 3. A return can erase the rational trace and retain integral information

[Theory 232 record](file:///home/ogi-agent/poly_complex/poly_complex/theory232-parahoric-shadow.json) · [Construction](file:///home/ogi-agent/poly_complex/poly_complex/apoly/theory232_parahoric_shadow.py#L134) · [Local lattice comparison](../campaign59_edge.md)

The historical groupoid has eight objects in one orbit, with stabilizer $C_2$. Choosing one connecting arrow to each object identifies its integral groupoid algebra with
\[
 A=M_8(B),\qquad B=\mathbb Z[h]/(h^2-1).
\]
The two rational summands in the record arise by setting $h=\pm1$. As a new experiment apply the algebra automorphism $\sigma(h)=-h$ entrywise, leaving matrix units fixed. It exchanges these summands. This is an imposed return rule. Its identification with geometric Frobenius is neither assumed nor required.

The degree-zero twisted trace is the additive quotient
\[
 T_\sigma=A/\langle ab-b\sigma(a):a,b\in A\rangle_{\mathbb Z}.
\]
Using matrix units kills off-diagonal entries and identifies all diagonal positions. Matrix trace modulo the ideal generated by $x-\sigma(x)$ in $B$ gives the inverse to putting a scalar in the first position. Thus the ordinary quotient is $B$ and the twisted one is $B/(2h)=B/(2)$. The free rank falls from two to zero, **leaving two independent order-two classes**. The same calculation works over the historical $\mathbb Z[1/3]$.

Over the rationals the twisted trace vanishes. At characteristic two the twist is the identity but the isotropy algebra still has dimension two, with $(h-1)^2=0$. Forgetting isotropy by $h\mapsto1$ does not even commute with the twisted return over $\mathbb Z$. The two orders send $h$ to opposite signs. Modulo two the fold commutes but loses the nilpotent direction. Recording the two ordinary rational characters integrally has matrix $\left(\begin{smallmatrix}1&1\\1&-1\end{smallmatrix}\right)$ and Smith factors $1,2$. This index and the two torsion generators of the twisted quotient measure different losses.

**Next test.** Reconstruct the quotient directly in the 128-arrow basis from the historical data. Repeat for the identity and the sign twist, before and after the fold wherever it descends. Predict the missing order-two direction from the fold, then use an isotropy loop to recover the lost distinction. Explicitly charge the stabilizer label and coefficient precision. The calculation concerns degree-zero algebra. The full categorical trace and the original geometric interfaces remain open.

## 4. Recommended extensions in order

### A. Transport the phase back to the signed loop

The [eight-site law](../campaign59_edge.md) reduces a cycle to $P-I$. With one inhomogeneous boundary term, compare the number of solutions of $(I-P)w=v$ with the oriented area of the marked solution when unique. Test subdivision, cyclic change of cut and a simultaneous change of input frame. A change of basis $S$ multiplies the area by $\det S$, so a non-symplectic coordinate change requires transporting the character or the area form as well.

The [positive braid construction](../campaign59_colourbits.md) identifies products at its specified primes after normalization. An arbitrary signed loop can have determinant different from one. Verify the determinant before claiming symplectic covariance. At the assigned bit primes the final identity or shear is singular for this inverse problem. Use the fixed-space formula there. For a held-out regular comparison use a prime and a symplectic family chosen before checking phases. Compare the minimum measurements for known, common hidden and freshly sampled characters with the [two acquisition laws](../campaign58_acquisition.md). Then ask whether any retained mark can be supplied by a legal physical edge.

### B. Close the exact normalization gap in the historical finite model

[Theory 194's projective intertwiners](file:///home/ogi-agent/poly_complex/poly_complex/theory194-polarization-intertwiner-port.md) cover [forty Lagrangians](file:///home/ogi-agent/poly_complex/poly_complex/theory194-higher-jacobi-induction-panel.json) in dimension four over $\mathbb F_3$. [Claim 194.243](file:///home/ogi-agent/poly_complex/poly_complex/theory194-higher-jacobi-residuals.md) explicitly leaves exact scalar normalization open. [Theory 196](file:///home/ogi-agent/poly_complex/poly_complex/theory196-sp4-determinant-character.md) already supplies the stabilizer character needed to test an otherwise easy-to-miss sign.

[Liu §4.4](https://srliu.com/math_papers/categorical_local_langlands.pdf#page=60) separates two corrections. Triple composition of polarization changes has a Maslov line, the one-dimensional factor associated with a quadratic form. Oriented pair lines compensate for it. In Lemma 4.4.9 reduction by an isotropic subspace $U$ retains a quadratic character of $\det(g|_U)$ and is compatible with reducing along a flag. These give distinct tests.

* Compute the projective scalar for all $40^3$ ordered triples by exact finite sums. Include coincident and nontransverse cases. Compare two paths after inserting the predicted pair factors and then check equivariance under generators. Arbitrary choices through a base object can force path agreement while failing equivariance.
* Compare direct reduction at $L=\langle e_1,e_2\rangle$ with reduction via the line $\langle e_1\rangle$. In coordinates $(e_1,e_2,f_1,f_2)$, the symplectic stabilizer $\mathrm{diag}(-1,1,-1,1)$ has determinant $-1$ on $L$, giving quadratic sign $-1$ over $\mathbb F_3$. Deliberately omit the factor and use this loop to detect the error. Conversely, determine which stabilizer readings force the correction.

This tests a finite layer. The prime 3 is below the hypothesis $p>4$ for the split group of type $C_2$ in Theorem A.

### C. Ask whether a change of normalization preserves multiplication

The proof of [Theorem 7.3.10, pp. 129–130](https://srliu.com/math_papers/categorical_local_langlands.pdf#page=129) compares two routes. Once the discrepancy is a character $\epsilon$ of a finitely generated abelian component group $\Omega$, its triviality on the fixed subgroup lets one define a character on $(\sigma-1)\Omega$. Extending it to $\Omega$ uses the coefficient field. This is a useful stress test for the [square representation](harmonics/square.md) and [priced orientation data](../campaign59_orientations.md).

For $R_x=J^x$, $x\in C_4$, write $\sigma x=-x$. Reflection sends $R_x$ to $R_{-x}=(-1)^x R_x$. Both fixed elements pass the discrepancy test. To make the two values at opposite inputs agree by multiplicative rephasing requires $\zeta(-x)/\zeta(x)=(-1)^x$. No real character works. Over the complex numbers $\zeta(x)=i^x$ works, but the marked half-turn changes from $-I$ to $I$. Neither complex choice extends to a scalar character of the whole square group, since reflection conjugates the rotation to its inverse.

On the installed products test all sixteen ordered rotation pairs. Reserve the half-turn output and the reflection relation as independent tests. Compare signs chosen separately, a character on rotations, and a character of the entire group. Keep reflection linear in this test. Return the smallest failed relation to the gadget compiler and ask how many extra coefficients must be retained for that client. The marked output and the law of multiplication impose separate constraints.

### D. Compare path coherence, periods and exchange signs

[Proposition 7.2.11](https://srliu.com/math_papers/categorical_local_langlands.pdf#page=115) uses subdivisions, squares comparing paths and cubes comparing those comparisons in a convex setting. Lemma 7.2.15 and Proposition 7.2.17 require generation and mapping-complex hypotheses for detection and rigidity. They give a reason to look for small tests, with a burden of proof that those tests suffice.

* Try the [bounded building](file:///home/ogi-agent/poly_complex/poly_complex/theory168-affine-ball-synthesis.md) and [parahoric truncation](file:///home/ogi-agent/poly_complex/poly_complex/theory169-parahoric-Satake-synthesis.md). Track exactly which comparison squares leave the ball. A failure caused by the boundary calls for a larger chart or explicit boundary data. Contrast the [parallel-edge fold](file:///home/ogi-agent/poly_complex/poly_complex/theory319-fold.md), where a genuine period survives. Require a filling before declaring a loop invisible.
* [Theory 315](file:///home/ogi-agent/poly_complex/poly_complex/theory315-rdic.md) records the signed multiplication table $\alpha(x,y)$ on three binary grades. Multiply it by $c(x,y)=(-1)^{x_1y_2}$. The bilinearity of the exponent gives $\delta c=1$, so every **relative reassociation sign** and pentagon stays fixed. Yet $c(e_1,e_2)/c(e_2,e_1)=-1$. An ordered binary test sees a change that even all pentagons miss. This is a control on graded products. The changed product need not remain octonionic, and the vector-valued associator need not stay fixed. Return the failed multiplication test to the [frame reconstruction](../campaign59_frameangle.md).
* Compare [Theory 156's Koszul swap](file:///home/ogi-agent/poly_complex/poly_complex/theory156-iterated-cone-swap.md) and [157's relative half-braiding](file:///home/ogi-agent/poly_complex/poly_complex/theory157-relative-categorical-theorem.md) with Liu's ordered graded lines in §7.3 and the change of central action in §8.3. Test an inflated object first, then an object outside the relative domain. Record the first interchange square that fails. Keep chiral factorization as a further obligation involving actual collision and gluing maps.

### E. Use one genuinely local arithmetic example

Start with $F=\mathbb Q_p$ for odd $p$ and a split one-dimensional torus. Fix a nontrivial character of $(1+p\mathbb Z_p)/(1+p^2\mathbb Z_p)$ and fix its extension to the unit group. Vary only the scalar on a uniformizer by an unramified twist. Wild restriction agrees while the marked uniformizer value separates the extensions. Change the uniformizer by a unit and predict exactly the compensating factor. Reverse the test by hiding the unit and determining which additional character reading recovers the first scalar. Fix the reciprocity direction before saying which Frobenius is being measured.

Return this calculation to [Theory 152](file:///home/ogi-agent/poly_complex/poly_complex/theory152-Satake-corridor-theorem.md), [Theory 160's intertwiners](file:///home/ogi-agent/poly_complex/poly_complex/theory160-wd-small-category.md) and the [local normalization check](../lvii_pilot/gln/normalization.md). In the latter, equal traces of every Frobenius power coexist with different nilpotent operators. Which further operator must the proposed transport preserve?

Our [24 everywhere-unramified parameters](../lvii_pilot/gln/unramified.md) on the genus-five curve in characteristic 17 have trivial wild restriction. The new partition cannot split them. Keep the four-leg test and global occurrence hypotheses. [Jihao Liu's global input](../lvii_pilot/gln/whittaker.md) is a different manuscript by a different author. Shurui Liu's Theorem B(2) has a mixed-characteristic assumption. It discharges neither those global hypotheses nor a Lean proof obligation in the [GLₙ review](../campaign57_gln.md).

## 5. Decision for Geometry of Context

In each experiment inventory the allowed frame, legal compositions, closing rule, coefficient system and reference measurement. Vary one, transport all compatible data, then repeat with just one item left behind. Hide the changed item and price the cheapest way to recover the decision by its deadline. Record the first failed test even when the final scalar agrees. These additions work within the existing protocol without assuming a universal categorical model.

The finite deductions and phase verification above belong to this assessment. The original assessment preceded resumption. See the [finite calibration results](../campaign59_jacobi.md) and [interactive example](driver/braid.html#phase) for subsequent work.
