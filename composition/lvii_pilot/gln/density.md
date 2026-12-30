# Three sharp densities for abelian surfaces

[Langlands review](langlands.md) · [The six-dimensional lift](jacobian.md) · [Which points count?](polar.md) · [Equality after resolution](nodes.md) · [Full rational two-torsion](level_two.md) · [Computation](density.py) · [Checks](../../../artifacts/campaign57_pilot/gln_density.json)

The two marked points in [the six-label calculation](segre.md) suggest a question about missing data. At what fraction of places is the second coefficient alone enough? There are three different answers, **depending on what we want to recover**. In the first row we can even forget a different amount of information at each place.

Let $A,A'$ be abelian surfaces over the same number field $k$. At common good places of odd residue cardinality $q$ write
\[
 P_v(T)=1-a_vT+b_vT^2-qa_vT^3+q^2T^4
\]
for the polynomial on degree-one cohomology. Use geometric Frobenius. Write $f_v$ for the number of rational two-torsion points, including zero. The [count on the singular inversion quotient](jacobian.md) is $1+q^2+b_v$. The count on its smooth Kummer resolution adds $q f_v$.

| Agreement on a set of places | Strictly above | What follows |
|---|---:|---|
| Either $b_v$ or $b_v+q f_v$, with the same convention for both surfaces at that place | $3/4$ | Isogeny over a finite extension |
| $b_v$ | $7/8$ | Isogeny over $k$ after one possibly trivial quadratic twist |
| $a_v$ | $15/16$ | Isogeny over $k$ |

Upper Dirichlet density suffices. The examples below attain each boundary without its conclusion. The second boundary holds even if one requires identical **full** exterior polynomials, or identical degree-four polynomials up to sign at each place. The third holds even for full degree-four polynomials. On the other hand, [agreement of every uncorrected smooth count](nodes.md) can miss the quadratic-twist conclusion altogether. We do not use a Langlands conjecture or a verification of `gln` in these arguments.

These are deductions in the course of the review. The underlying method is the component argument of [Rajan, §4, especially (4.3)](https://arxiv.org/pdf/math/0410387#page=15). We specialize it to the weights and small dimensions in this problem. A closely related recent manuscript, [Wenxuan Chen, Theorem 1.2](https://hexagonmath.org/pdf/2612.04878v1#page=2), studies equality of **abelian-variety** counts over *some* extension at each prime, including the $3/4$ bound in dimension two. Its [entry](https://hexagonmath.org/2612.04878v1) labels it primarily AI-generated. The observation here is a specified coefficient or a Kummer count over the residue field itself. No priority claim is intended.

## 1. Which part of the representation is moving?

Fix an odd auxiliary prime $\ell$. Over an algebraic closure of $\mathbb Q_\ell$, let $V,V'$ be the two degree-one representations, with common symplectic multiplier $m$. At good places away from $\ell$, $m(\mathrm{Frob}_v)=q$. Write
\[
                  m^{-1}\wedge^2V=1\oplus W .
\]
The alternating pairing gives the line. The primitive summand $W$ is orthogonal of dimension five and determinant one. Indeed exterior multiplication is a perfect symmetric pairing with values in $\det V=m^2$, the invariant line has nonzero square, and $\det(\wedge^2 V)=(\det V)^3$. The recorded trace on $W$ is $b_v/q-1$.

Let $G$ be the joint algebraic monodromy group of $V,V'$, including the two permutation representations on two-torsion. Write $H=G^\circ$ and $\Gamma=G/H$. The two permutations factor through $\Gamma$. By [Faltings' semisimplicity and endomorphism theorems](https://www.jmilne.org/math/CourseNotes/AV110.pdf#page=109) the connected group is reductive. More explicitly, the direct sum with the permutation modules is faithful and semisimple, and the unipotent radical acts trivially on every simple constituent. Isomorphism of the two degree-one representations gives isogeny, by applying the endomorphism theorem to the product. The same applies after finite extension.

For a character equality the algebraic Chebotarev theorem gives the fraction of components on which it is an identity. A finite union of tests still has this interpretation, since each component is irreducible. This applies to the two trace tests in row one. The two fixed-point counts are constant on any component.

We use one prime to control multiplicities. Choose a rational prime $p\ne2,\ell$ split completely in the normal closure over $\mathbb Q$ of the field killing $\Gamma$, both $\ell$-torsion actions and the $\ell$th roots of unity. Avoid the finitely many bad primes. There is such a prime by Chebotarev. At a place above it, $q=p$, Frobenius belongs to $H$ and its degree-four polynomial in the eigenvalue variable is $(X-1)^4\bmod\ell$.

* On $V|_H$ each simple type occurs at most twice. A type repeated three times would be a character. A different partner under the symplectic pairing would need the same multiplicity. A self-partner needs even multiplicity. The only remaining case is one character four times, impossible since the trace at the chosen prime would be $\pm4\sqrt p$.
* On $W|_H$ every **nontrivial** simple type occurs once if present. Also $r=\dim W^H\le3$. To see this, a repeated nontrivial character requires its distinct inverse with the same multiplicity, since $H$ is connected. A repeated type of dimension at least two must be a double copy of a two-dimensional type. In either case the remaining line is trivial. Thus the characteristic polynomial on $W$ with one factor $X-1$ removed would be a square. So would it if all of $W$ were trivial. Four trivial dimensions would force the fifth by determinant.

Here is why that square is impossible. The four degree-one roots are $\sqrt p$ times $x,x^{-1},y,y^{-1}$. On $W$ after removing a unit root the four eigenvalues are $xy,x/y$ and their inverses. None is $-1$, by the choice modulo $\ell$. For a square the reciprocal pairs must coincide, including the case when both pairs are $1,1$. This forces $x^2=1$ or $y^2=1$. The degree-four characteristic polynomial over $\mathbb Q$ would then be $(X^2-p)^2$, by conjugacy of $\sqrt p$ and $-\sqrt p$. This contradicts the reduction at odd $\ell$.

## 2. What one component detects

We give details to separate the visible operation from a stronger assumption about the existence of a single global matching. Work with the finite set of simple $H$-types in the two representations being compared. For one type $U$, let $t$ be its orbit size under $\Gamma$.

* On a component moving $U$, its diagonal block contributes zero to the trace.
* On a component stabilizing $U$, write the action of a representative $g$ on the $U$-isotypic block as $S_g\otimes T_g$. Here $S_g$ intertwines the action on $U$ with its conjugate, and $T_g$ acts on the multiplicity space. The contribution at $gh$ is $\operatorname{tr}(S_g U(h))\operatorname{tr} T_g$. Use the same $S_g$ on both sides. The displayed function of $h\in H$ is nonzero and is linearly independent of the coefficient spaces of all other types. Indeed the span of $H$ on a direct sum of inequivalent simples is the product of their matrix algebras, by semisimplicity and the double centralizer theorem. In particular a discrepancy on a nontrivial type cannot be cancelled by adding constants.
* If the type occurs once on each side, the two nonzero scalars $T_g$ have ratio a character of the stabilizer in $\Gamma$. To check this choose lifts of the stabilizer and multiply two intertwiners. The discrepancy from the lift of the product is the same scalar and $H$-action on both sides. Thus the ratio is multiplicative. A nontrivial ratio differs from one on at least half the stabilizer. If the scalars agree, an intertwiner on the chosen block extends to its whole orbit by translation. The stabilizer condition makes the extension well defined.

The moving part of $W$ means the sum of its nontrivial $H$-types. It is $G$-stable. There are at most four distinct moving types. Five would have to be five characters, which pair with their distinct inverses. The same argument applies to $W'$.

If any moving type is missing on one side, **every** component in its stabilizer detects the discrepancy even after either choice of correction. They have proportion $1/t\ge1/4$. Thus above $3/4$ the restrictions to $H$ agree, including the dimension of the constant part. On any group element write $a=\operatorname{tr}V$, $b=\operatorname{tr}\wedge^2V$. The reciprocal pairs give
\[
             b(g^2)=b(g)^2-2m(g)a(g)^2+2m(g)^2 .                       \tag{1}
\]
It follows that $a^2=(a')^2$ on $H$. This is an identity of regular functions on an irreducible variety. At identity both traces are four, so $a=a'$ there and on all of $H$. The preimage of $H$ is open of finite index. Faltings gives the first conclusion.

For the corrected test, if the moving parts differ as $G$-representations after all types match, at least one of the ratios just constructed is nontrivial. Thus disagreement has proportion at least $1/(2t)\ge1/8$. If the moving parts agree, the remaining representations of $\Gamma$ have the same dimension $r\le3$ and the same determinant. On complexifying finite-group characters their trace difference has absolute value at most four. For $r=3$ this follows by removing the common determinant eigenvalue and keeping a reciprocal pair. For smaller $r$ the triangle inequality suffices. Distinct characters of the same dimension have squared norm of their difference at least two by character orthogonality. Consequently their disagreement also has proportion at least $2/4^2$.

Above $7/8$ the $W$ characters thus agree everywhere. Equation (1) now gives the same $a^2$ on every component. Since $a,b$ determine the degree-four polynomial, the local polynomials at almost all places agree up to $T\mapsto -T$. [Fité, Theorem 1.1 with the definitions on page one](https://arxiv.org/pdf/2108.11555#page=1) gives **one** quadratic character over $k$ and isogeny after that twist. Conversely twisting fixes the whole exterior square.

**A large-image improvement.** If one primitive $W$ is irreducible on $H$, even positive upper density of agreement in the first row forces the quadratic-twist conclusion. The one type must occur on both sides and exhausts dimension five. The ratio character preserves an orthogonal form up to the unique scalar, so its square is trivial. Its fifth power is trivial by determinant. Thus it is trivial. This argument only needs that stated irreducibility condition.

## 3. Restoring the degree-one representation

Apply the same component test directly to $V,V'$. Choose an orbit where the two sums of isotypic blocks are inequivalent. For its representative $U$ write $d=\dim U$ and $l,l'$ for the two multiplicities, each at most two.

If both multiplicities are at most one, the test in §2 detects disagreement on at least $1/(2t)\ge1/8$ of components. Otherwise $2td\le4$ and $t\le2$. Now the $T_g$ for the stabilizer form a projective representation with a common scalar multiplier on both sides. One can work with an ordinary finite group. Rescale on each component to make the determinant of the two-dimensional $T_g$ one. Then the common scalar multiplier is in $\{\pm1\}$. The finite central extension obtained by adjoining those two signs acts linearly. This also covers a missing block, with zero trace. The disagreement proportion is unchanged upon passing to that group.

Let $\Delta$ be the resulting trace difference on the multiplicity spaces. It is not identically zero. Equality of the two finite characters would give a compatible intertwiner on one block, hence on the orbit. If $\|\Delta\|_2^2\ge2$ in normalized counting measure, then $|\Delta|\le4$ forces disagreement on at least $1/8$ of the stabilizer. If the norm squared is one, cancellation leaves a single irreducible of dimension at most two with sign, giving at least $1/4$. Thus at least $1/(8t)\ge1/16$ of all components disagree. The last row follows. This argument also explains a difference in the two tests. Degree one can carry a two-dimensional multiplicity space on which the component group still acts, whereas every moving type of the primitive exterior square has multiplicity one.

## 4. Sharpness at three quarters

Let $k=\mathbb Q(\sqrt2)$ and set
\[
 E_1:\ y^2=x^3-x,\qquad
 E_2:\ y^2=x^3+4x^2+2x,\qquad
 D:\ y^2=x^3+1.
\]
Compare $E_1\times D$ with $E_2\times D$. Both $E_i[2]$ are rational over $k$, so the exceptional corrections agree. Their traces vanish at the same inert places of $k(i)/k$. For $E_1$ use $x\mapsto -x$. For $E_2$ quotient by $(0,0)$ via
\[
                 (x,y)\mapsto \big(x+4+2/x,\ y(1-2/x^2)\big).
\]
The target has equation $Y^2=X^3-8X^2+8X$, the $-2$ twist. The composite with the twist identification over $k(i)$ gives a geometric endomorphism whose square is $[-2]$. Indeed it acts on the invariant differential by $\sqrt{-2}$ up to sign, and the differential is faithful in characteristic zero. Thus $E_1,E_2$ have distinct geometric CM fields and are not geometrically isogenous. This remains a difference after adding $D$ on both sides.

At inert places of $k(\sqrt{-3})/k$ the trace of $D$ vanishes by the cube bijection. On either inert set both second coefficients agree, since for a product of elliptic curves $b=2q+a_1a_2$. The quadratic extensions are independent. This gives agreement on at least three quarters of places. Section 2 bounds it from above by the same number.

## 5. Sharpness at seven eighths, already for genus-two curves over $\mathbb Q$

For $d=1,5$ take
\[
             C_d:\quad y^2=(d x^2-1)((d x^2-1)^2+3).
\]
These are smooth after projective completion. The two maps
\[
 (X,Y)=(d x^2-1,y),\qquad
 (Z,V)=\left(1-\frac2{d x^2},\frac{x y}{(d x^2)^2}\right)
\]
have targets $Y^2=X^3+3X$ and $2dV^2=1+Z^3$. Substitution verifies both. Their pullbacks of invariant differentials are proportional respectively to $x\,dx/y$ and $dx/y$. Thus the Jacobian is isogenous over $\mathbb Q$ to the product. Only the second factor changes, by the character of 5.

Write $\chi_c$ for the quadratic character of $c$. The first elliptic trace is zero when $\chi_{-1}(p)=-1$. The second is zero when $\chi_{-3}(p)=-1$. In the simultaneous split case both are nonzero. The first curve has all two-torsion rational modulo $p$ there, whereas $p+1\equiv2\bmod4$. For the second, its untwisted model has a flex $(0,1)$ of order three and $3\nmid p+1$. The possible quadratic twist does not affect nonvanishing. Outside the finitely many bad primes, disagreement of $b$ is therefore **exactly**
\[
                  \chi_{-1}(p)=\chi_{-3}(p)=1,\qquad \chi_5(p)=-1 .
\]
This has density $1/8$ by independence. On the agreement set either the twist is locally trivial or one elliptic trace is zero. In both cases the two local degree-four polynomials agree up to replacement of $T$ by $-T$. Their entire exterior squares agree. On the complement different $b$'s rule out any global quadratic twist up to isogeny.

## 6. Sharpness at fifteen sixteenths, also for genus-two curves over $\mathbb Q$

Use the smooth models of
\[
                 C:\quad y^2=-3x^5-20x^3-12x,\qquad
                 C':\quad 5y^2=-3x^5-20x^3-12x .
\]
Here is an explicit descent calculation. Take $\alpha^4=2$, $L=\mathbb Q(\alpha,i)$ with $\alpha$ real. Substitute
\[
          X=i\alpha u+i\alpha^3 v,\qquad Z=-\alpha u+\alpha^3 v.
\]
Then $X^6+Z^6=16(-3u^5v-20u^3v^3-12uv^5)$. A generator $\alpha\mapsto i\alpha$ fixing $i$ sends $(X,Z)$ to $(Z,-X)$, and conjugation sends the pair to $(-X,Z)$. The right side at infinity is included in this binary sextic. The coordinate of weight three scales by four. Thus $C$ is a twist of $y^2=X^6+Z^6$ by the signed permutation group of order eight.

On the last curve consider the two maps to $E:Y^2=w^3+1$ using
$(w,Y)=((X/Z)^2,y/Z^3)$ and $((Z/X)^2,y/X^3)$. Their differential lines are independent. Changing a coordinate sign changes one $Y$ sign, and swapping the coordinates swaps the two maps. This realizes the degree-one representation as $H^1(E)$ tensored with the two-dimensional signed permutation representation, up to a change of basis. The latter has nonzero trace just on the two central elements. Equivalently $p$ splits completely in $\mathbb Q(i,\sqrt2)$. The trace on $E$ is nonzero exactly when $\chi_{-3}=1$, as in §5. Thus the two degree-one traces differ exactly when
\[
                 \chi_{-1}=\chi_2=\chi_{-3}=1,\qquad \chi_5=-1 .
\]
The four independent signs give density $1/16$. The curves are quadratic twists, so $b$ always agrees. Thus the full polynomials have the same disagreement set. In particular these are distinct isogeny classes over $\mathbb Q$ even though the entire singular Kummer and its resolution are unchanged by this twist.

The [computation](density.py) tests the three pairs and the [exceptional corrections](nodes.md) using finite fields. Density and the global conclusions come from the arguments above.
