# From the historical elliptic product to the six labels

[Review](../../campaign57_gln.md) · [Old K3 models](k3graph.md) · [Integral obstruction](k3lattice.md) · [The torus](segre.md) · [Tangent quartic](tangent.md) · [What the Euler factors see](jacobian.md) · [Calculation](gluing.py) · [Checks](../../../artifacts/campaign57_pilot/gln_gluing.json)

Does the genus-two Jacobian found by keeping products on proper faces have a concrete relation to the models in [Work 43901](file:///home/ogi-agent/poly_complex/poly_complex/work-43901.md) and [Work 44201](file:///home/ogi-agent/poly_complex/poly_complex/work-44201.md)? **Yes.** At the old parameter $a=4$ we give a degree-three rational map of Kummer surfaces. We identify the kernel of the underlying isogeny, exhibit the six labels and their lift to the twenty triples, and give both twists needed to compare the original degree-one cohomology. The last twist is invisible even with all six labels.

The framework is the classical gluing of elliptic curves along torsion ([Frey and Kani, §1](https://www.queensu.ca/academia/kani/sites/acadkaniwww/files/uploaded_files/Papers/FreyKani1989.pdf#page=2), [Djukanović on (3,3)-split Jacobians](https://arxiv.org/abs/1811.10075)). We derive and test the formulas here for the old coordinates. No priority claim is intended.

## 1. Two elliptic covers with their signs

In characteristic zero put
\[
 D=a^2-1,\qquad b=4/D,\qquad C=2a^2/D,\qquad K=C-1,\qquad c^3=C.
\]
Use the smooth locus with $a\ne0,\pm1$, $K\ne0$, $C\ne-1$ and geometrically nonisogenous elliptic factors. Write $X=-\xi$ in [the earlier input](k3graph.md#the-input). The original two factors and subgroup are
\[
 E_+:\ y^2=x^3+(-3x+b)^2,\quad P=(0,b),\qquad
 E_-:\ \eta^2=1+X^3,\quad Q=(0,1),\qquad
 A^-=(E_+\times E_-)/\langle(P,Q)\rangle.
\]
At $a=4$ the value $j(E_+)=-27(9a^2-1)^3D/a^2$ is nonintegral. It [excludes complex multiplication](https://math.mit.edu/classes/18.783/2022/LectureNotes20.pdf#page=1), whereas $j(E_-)=0$. This verifies the nonisogeny hypothesis.

Put
\[
\begin{aligned}
 A(r)&=r^3-6r^2+9r-4K^2,& B(r)&=r^3-3r^2-3Kr-K^2,\\
 \mathcal C:\quad V^2&=CK\,A(r)B(r), & \mathcal C_0:\quad v^2&=A(r)B(r).
\end{aligned}
\]
Use $w=1-r$ and
\[
\begin{aligned}
 N&=2C(C-2)-3C(C-2)w-w^3,&M&=4C(2C-1)-3Cw^2-w^3,\\
 R&=C(C-2)+3w^2-2w^3,&S&=8C(C+1)+12Cw-w^3 .
\end{aligned}
\]
The two covers of the old factors from $\mathcal C$ are
\[
        \pi_+=(-N/B,RV/B^2),\qquad
        \pi_-=(-M/(cA),SV/(CA^2)).
\]
Indeed expansion gives
\[
\begin{aligned}
 -N^3+B(3N+bB)^2 &=CK A R^2,& CA^3-M^3&=K B S^2,\\
 NB'-N'B&=3KC R,& MA'-M'A&=3K(1-r) S.
\end{aligned}
\]
The quotient of the pulled back differentials $dx/(2y)$ and $dX/(2\eta)$ is $c/(1-r)$. The abscissa maps have degree three, so the covers have degree three by the two double projections. The [exact polynomial check](gluing.py) includes the discriminants and resultants. Over the ground field itself the second cover goes to the **cubic twist** $E_t:\eta^2=1+(X')^3/C$ by using $X'=cX$.

The induced map
\[
   q=\pi_+^*+\pi_-^*:\quad E_+\times E_-\ \longrightarrow\ J=\operatorname{Jac}(\mathcal C)
\]
has degree nine. Under the principal polarizations the transpose maps are the pushforwards. Over the complex numbers this follows by integrating the intersection pairing against a pulled back class. The cross terms vanish by nonisogeny, and the diagonal terms multiply by three. Thus $q^\dagger q=[3]$ and $\deg(q)^2=3^4$. Equivalently, on the four-dimensional integral cohomology the intersection form pulls back to three times the product form, giving determinant index nine. This argument applies over the algebraic closure by descending the input to a finitely generated field. Replacing $E_-$ by $E_t$ gives the degree-nine isogeny over the initial field.

## 2. Identify the actual cyclic subgroup

Here degree by itself leaves open which old quotient admits the map. Let $\zeta$ be a primitive cube root of unity, $\delta=2\zeta+1$, $\lambda^3=C/2$ and $s^3=4$, with $c=2\lambda/s$. Set
\[
 u_0=-4(1+\lambda+\lambda^2),\qquad R_0=(u_0,\delta\lambda u_0),\qquad S_0=(-s,\delta).
\]
Then
\[
       \ker q=\langle(P,Q),(R_0,S_0)\rangle .                        \tag{1}
\]
In particular the map factors through **the given $A^-$**, with remaining degree three. Taking the two inversion quotients preserves the degree since both vertical maps have degree two. Resolving gives the claimed rational map.

Here is a short proof of (1) with a specialization certificate. The four points are flexes. For $R_0,S_0$ the tangent slopes are $\delta(1+2\lambda),-\delta s^2/2$ with squares $3u_0+9,-3s$. In each factor the two points are independent as their abscissae are distinct. It suffices to check vanishing of the two indicated sections of $J[3]$.

* Use the integral domain $\mathbb Z[1/6,\zeta,s][\lambda]$ with indeterminate $\lambda$, $C=2\lambda^3$ and $b=2C-4$. Invert $C,K,C-2,C+1$ and the discriminants and resultants in §1. The relative smooth projective curves and cover maps exist on this connected base. For the maps, the degree-three abscissa pairs are base-point free, including infinity. The lift to the elliptic double cover extends by normality since that cover is finite over the projective line. In local rings the elements of the lift are integral and already in the fraction field.
* Pullback of line bundles gives the map of [relative Jacobians](https://people.ucsc.edu/~jelkass/files/AbelianSchemes.pdf#page=1). The three-torsion is finite étale, since multiplication by three is proper with invertible differential. The equalizer of any two of its sections is both open and closed. **One specialization suffices** here because we are testing equality of torsion sections on a connected base.
* Reduce at $p=643$, $(\zeta,s,\lambda)=(177,185,53)$. Then $C=32/15$, $c=11$ in that field, all inverted elements are units, and $(R_0,S_0)=((122,563),(458,355))$. The following three inputs have the same image in the Jacobian. The calculation uses the algorithm below, with polynomials written from constant to leading term.

| Translation | First point | Second point | $D_2$ | $V_2$ |
|---|---|---|---|---|
| None | $(3,630)$ | $(2,640)$ | $[11,102,1]$ | $[160,163]$ |
| $(P,Q)$ | $(434,90)$ | $(2,3)$ | $[11,102,1]$ | $[160,163]$ |
| $(R_0,S_0)$ | $(251,104)$ | $(314,198)$ | $[11,102,1]$ | $[160,163]$ |
| $(R_0,-S_0)$ | $(251,104)$ | $(13,474)$ | $[265,46,1]$ | $[324,500]$ |

The first three rows prove the two equalities by subtraction. They identify the full kernel by degree. Reversing the second sign fails as it must by independence. The degree computation on the chosen characteristic-zero fibre uses nonisogeny. Special fibres in the test family may have isogenous elliptic factors. This use of specialization concerns finite étale sections. It would be invalid for arbitrary sections of the Jacobian.

### How to verify each row

At input $((u,y),(X,\eta))$, put $f=CKAB$. Take the monic associate $D_6$ of $(N+uB)(M+cX A)$. Interpolate $V_6$ of degree below six by the residues $yB^2/R$ and $C\eta A^2/S$ on those factors. Starting with $j=6$ and then $j=4$ take
\[
 D_{j-2}=\operatorname{monic}((V_j^2-f)/D_j),\qquad
 V_{j-2}=V_j\bmod D_{j-2}.
\]
The first six points represent the input relative to the six branch points, since the elliptic pole fibres together give exactly these. The divisor of $V$ makes their sum equivalent to three times the hyperelliptic pole pair. The functions $V-V_j$ then give two successive sign reversals. In the first step the pole order is five at both infinities. In the second it is three at both, as the degree checks ensure. Thus the output represents $q$ relative to one pole pair. This is a generic chart. The program checks the coprimality, exact divisions, degrees and residues for the certificate.

## 3. Recover the six labels and the original face products

Order the three roots $u_i$ of the first elliptic cubic and the roots $v_i$ of $X^3+1$ by
\[
 u_i=-3-\frac{3a-1}{a-1}\zeta^i\tau-\frac{3a+1}{(a+1)\zeta^i\tau},\qquad
 v_i=-\zeta^i,\qquad \tau^3=(a-1)/(a+1).
\]
The six branch points on the $r$-line, using the first triple before the second, are
\[
 r_{u_i}=-u_i-5+2b/u_i,\qquad r_{v_i}=1-cv_i+c^2v_i^2.                \tag{2}
\]
Substitute to obtain $A(r_u)=N(r_u)+u B(r_u)=0$ and $B(r_v)=M(r_v)+cv A(r_v)=0$. These equations also recover $u$ and $cv$, proving distinctness. The constant coefficients give $\prod r_i=4K^4$.

Consequently the six labels already supply the multiplicative history
\[
        d=1/(2K^2),\qquad t_T=d\prod_{i\in\Psi(T)} r_i
\]
using the [outer permutation of triples](segre.md). Every proper face product is one. Taking the centered additive readings, squaring and centering again gives the tangent quartic of [the monic curve](tangent.md). Its Kummer model works equally for $\mathcal C$. Indeed put $D_2=r^2+jr+l$, $V_2=m+nr$. The plane and sheet coordinates are
\[
     q_2=D_2,\qquad Z=(m^2-jmn+ln^2)/(CK),\qquad Z^2=\prod_i q_2(r_i).
\]
The numerator is the product of the ordinates at the two points. Reversing both signs has no effect. Use the [projection formula](tangent.md#4-a-rational-map-in-both-directions) with this $Z$ to reach the quartic.

For example, at $p=19$ and $(\zeta,c,\tau)=(7,5,10)$, formula (2) gives $(11,9,5,12,7,3)$. In the [five-parameter chart](unit_torus.md) the history is $(2,18,4,1,17)$, giving $x=(3,14,17,0,8,15)$, $y=(2,18,16,12,0,9)$. The input $((4,10),(2,16))$ gives $D_2=r^2+15r+10$, $V_2=6+7r$, $Z=7$ and the quartic point $[16:1:11:15:14:0]$. At 643 the first three rows in §2 give $Z=482$ and $[99:628:297:574:610:364]$. The [calculation](gluing.py) tests all fifteen projected pair labels in each chart.

## 4. Four different costs for retaining the structure

Use $a=4$ and base field $\mathbb Q$.

| What is retained | Field or degree |
|---|---|
| The equations of $\mathcal C,\mathcal C_0$, the unmarked Kummer double plane, the maps from $\mathcal C$ to $E_+$ and $E_t$ | $\mathbb Q$ |
| The specified gluing kernel with the **original** factors | $\mathbb Q(c)$, degree 3 |
| The ordered projective six labels and indicated torus history | $L=\mathbb Q(\zeta,c,\tau)$, degree 18 |
| An isogeny from $A^-$ to the Jacobian of the **monic** curve after marking over $L$ | A further degree 2 |

For the kernel, replacing $c$ by $\zeta c$ rotates the second abscissa in $\pi_-$ by $\zeta^{-1}$. On three-torsion the rotation fixes $Q$ and moves $S_0$. By (1) the three resulting graphs are distinct. Their conjugates are exactly the graphs so obtained since the formulas for the two maps need only $c$. They give distinct maps even after inversion. Two lifts with the same image in the inversion quotient agree up to a constant sign by irreducibility, so would have the same kernel.

For the labels, $cv_i$ give the roots of $T^3=-C$ and Fourier inversion of the $u_i$ gives $\tau$ over $\mathbb Q(\zeta)$. The two classes $(2/c)^3=15/4$ and $\tau^3=3/5$ are independent modulo cubes in that field, by valuations first at 2 then at 5. This proves the degree of the splitting field. Even the ordered **projective** point has that field. In fact a projective symmetry of the set lifts geometrically to the curve. On the Jacobian it must preserve the two nonisogenous elliptic images. By (1) both are embedded and meet along their entire identified three-torsion. On the first factor the only automorphisms fixing zero are the two signs. On the second only those same signs act as the required scalar on three-torsion. These two factors span the Jacobian, so the induced linear action on the canonical system is scalar and the projective symmetry is trivial. Thus the faithful ordering costs all of $L$, and the displayed history has the same field since it recovers that point.

Finally $CK=544/225$ is in the square class of **34**. The only quadratic subfield of $L$ is $\mathbb Q(\sqrt{-3})$ since $[L:\mathbb Q(\zeta)]=9$. Thus the two curves still differ by this quadratic twist over the labelling field. Their Jacobians cannot be isogenous over $L$. The summand $E_+$ cannot map nontrivially to the second elliptic constituent, and its rational Hom space over the algebraic closure to its own twist is one-dimensional, with the nontrivial quadratic character. There is no invariant generator. Adjoining $\sqrt{34}$ suffices. This proves the last cost even if we allow a different isogeny.

## 5. What can be detected without the markings?

At a common good odd place write $a_i=q+1-\#E_i$ and $f_i=\#E_i[2]\,(\mathbb F_q)$, including zero. The two isogenies of odd degree, one from the old product and one from the twisted product, identify the two-torsions with their respective products. By [the Kummer trace calculation](kummer.md), the smooth counts are
\[
        1+q^2+q(2+f_+ f_i)+a_+a_i,\qquad i=-,\ t.
\]
The trace of $\mathcal C$ is $a_++a_t$. For $\mathcal C_0$ it is multiplied by the character of 34. Here are direct [character sums](../../../artifacts/campaign57_pilot/gln_gluing.json), including the points at infinity.

| $p$ | $a_+,a_-,a_t$ | $\mathcal C$ | $\mathcal C_0$ | $f_+,f_-,f_t$ | Old smooth Kummer | New smooth Kummer |
|---|---|---:|---:|---|---:|---:|
| 7 | $-1,-4,5$ | 4 | −4 | $1,4,1$ | 96 | 66 |
| 13 | $5,2,5$ | 10 | −10 | $1,4,1$ | 258 | 234 |
| 19 | $-4,8,8$ | 4 | −4 | $4,4,4$ | 672 | 672 |
| 643 | $-4,-40,-40$ | −44 | −44 | $4,4,4$ | 425184 | 425184 |

At 7, omitting the cubic twist gives an error of nine in the degree-one trace. The smooth Kummer difference of thirty consists of 21 from the nodes and nine from the mixed term. At 19 the two Kummer counts agree with all nodes rational, while the two curves give opposite signs. The [fixed mark test](polar.md) resolves the sign with a known local normalization.

## 6. A mod-three obstruction survives even the last extension

Over the complex numbers $\operatorname{NS}(A^-)=U(3)$ by [the old lattice computation](k3lattice.md). For $J$ the Gram matrix in the principal class and one elliptic class is instead
\[
                  \begin{pmatrix}2&3\\3&0\end{pmatrix}.
\]
To see saturation, pull back integral classes of type $(1,1)$ along $q$. On the product they are $d_1,d_2$ times the two area forms because the factors are nonisogenous. A lift of either graph generator paired with an old lattice vector forces both $d_i$ divisible by three. Pairing the two new lifts gives $d_1/3\equiv d_2/3\bmod 3$, since the graph is anti-symplectic. Indeed the class $(3,3)$ descends by $q^\dagger q=[3]$, forcing the two nonzero alternating values on those lifts to cancel. The classes $(3,3)$ and $(9,0)$ already generate all such pairs. The latter is the preimage of one elliptic class by (1).

Both discriminants have absolute value nine. The old discriminant group is $(\mathbb Z/3)^2$ and the new one is cyclic. On passing to smooth Kummers the inherited forms scale by two and the sixteen exceptional classes add a nonsingular summand modulo three. The saturation affects only the prime two by pullback and transfer. Therefore the two Néron–Severi forms have **different ranks modulo three, 16 and 17**. The surfaces cannot even be geometrically isomorphic. In particular 19 illustrates a different comparison from [the earlier recognition theorem](recognition.md), which applied to a specified list of models of the old type. The degree-three map here explains how equal rational cohomology over the field of comparison can coexist with a permanent integral distinction.

## 7. Sharp even after forgetting the graph

At $a=4$ set $J_0=\operatorname{Jac}(\mathcal C_0)$ and $k_0=\mathbb Q(\zeta)$. We can remove the condition of a prescribed map. Over any number field $F$, the following are exact tests.

| Existence over $F$ | Necessary and sufficient |
|---|---|
| An isogeny $A^-\sim J$ | Some root of $T^3-C$ lies in $F$ |
| An isogeny $J\sim J_0$ | $\sqrt{34}\in F$ |
| An isogeny $A^-\sim J_0$ | Both |
| A dominant rational map from the old smooth Kummer to the new smooth Kummer | Some root of $T^3-C$ lies in $F$ |

**Isogenies.** The non-CM summand forces the quadratic condition as in §4. On the other summand the comparison of $E_-$ with $E_t$ is $(X,\eta)\mapsto(c X,\eta)$, composed with a nonzero element of the geometric rational endomorphism algebra $k_0$. An $F$-rational comparison is fixed over $F(\zeta)$, where all such endomorphisms are defined. Thus $c\in F(\zeta)$. A cubic irreducible over $F$ cannot have a root in a quadratic extension, proving the test. Conversely use the given formulas with a root in $F$. Without any ordering the least field degree for the monic comparison is **six**. The three conjugate choices of minimal field reflect the three gluing graphs.

**Arbitrary Kummer maps.** For the old and new K3s write $T_X,T_Y$ for the orthogonal complements of the geometric Néron–Severi groups in integral second cohomology. Work over an embedding in $\mathbb C$. Both have rank four. Their Gram determinants have 3-adic valuation two, while their Gram ranks modulo three are two and three respectively. Indeed the integral K3 lattice is unimodular and the two sublattices in either orthogonal pair are primitive. Restriction of the form to the dual of one sublattice is surjective with the other as kernel. This identifies the two discriminant groups with the same finite quotient. Now apply §6.

Resolve a dominant rational map of degree $d$ between these surfaces. On $T$ pullback is integral and multiplies the pairing by $d$ by the projection formula. It has no component on the exceptional curves introduced by resolution since they push to algebraic classes or zero. If $3\nmid d$ the determinant comparison would make this an isomorphism at three up to unit scaling, contradicting the different Gram ranks. Thus **every geometric degree is divisible by three**, including for maps in the reverse direction. The displayed degree is already minimal in the forward direction.

To see the field constraint, the rational Hodge endomorphism algebra of $T_X$ is $k_0$. Use the [product description](kummer.md), so $T_X$ rationally is $V\otimes W$ with $V=H^1(E_+)$ and $W=H^1(E_-)$. Split $W$ over $k_0$ by its two CM eigenlines. An off-diagonal block from the holomorphic to the antiholomorphic line must kill $V^{1,0}$ by Hodge type. A nonzero $k_0$-matrix cannot do so, since a period ratio in this imaginary quadratic field would give $E_+$ complex multiplication. The conjugate block vanishes too. Each diagonal block preserves both Hodge lines of $V$ and so does its conjugate. Taking rational coefficient matrices in the basis $1,\sqrt{-3}$ gives only scalars, as $\operatorname{End}_{\rm Hdg}(V)=\mathbb Q$. This last assertion also follows directly from the complex torus by clearing denominators on its period lattice. Thus the conjugate diagonal scalars give precisely $k_0$.

Choose rational top forms over $\mathbb Q$. The pullback scalar for the given degree-three map lies in $\mathbb Q(c)^\times$. Replacing $c$ by $\zeta c$ postcomposes the second elliptic cover by rotation through $\zeta^{-1}$ and hence precomposes its Picard pullback by rotation through $\zeta$. This rotation fixes $Q$ and multiplies the old top form by $\zeta$. Expansion in $1,c,c^2$ shows the scalar lies in $c\,\mathbb Q^\times$. For any other dominant map, pullback on rational $T$ differs by an invertible Hodge endomorphism. Its scalar is therefore in $c\,k_0^\times$. If defined over $F$, it must be in $F$ as well, giving the same cubic criterion. The two twists of the *receiver* have the same Kummer quotient over $\mathbb Q$, since inversion acts trivially there.

**An extra degree restriction.** The ratio $\alpha$ of the two top-form scalars is an Eisenstein integer. To check integrality identify both rational transcendental spaces on the product using pullback. On a Kummer this identifies the abelian transcendental lattice with its pairing doubled, by [Garbagnati and Sarti, Proposition 2.6 and its proof](https://sarti.pages.math.cnrs.fr/home/GarbagnatiSarti_RMJ.pdf#page=7). Equivalently pullback to the abelian surface gives twice the transcendental lattice, with the same factor on both sides. Choose integral homology bases lifting the two marked generators of each three-torsion group, allowing a minus sign on the second generator to arrange orientation. Write mixed forms on the product as two-by-two matrices. For $A^-$ the first row and first column must be divisible by three. For $J$ the matrix is divisible by three and, after division, the off-diagonal entries agree up to the orientation sign modulo three. Indeed each added rational lattice vector is a pair of basis vectors divided by three. Test against the old lattice and then the two added vectors against each other. In particular the first row on $J$ can be any multiple of three. Under the given map these forms include into the old ones. An arbitrary pullback is this inclusion composed with the rational CM action on the second factor. Testing the first row forces that action to have integral matrix. Thus $\alpha$ or its conjugate acts integrally on the elliptic period lattice, which proves the assertion. Consequently $d=3\,N_{k_0/\mathbb Q}(\alpha)$ by the pairing of the top form with its conjugate. If $F$ has a cube root but lacks $\zeta$, choosing the given map with this root makes $\alpha$ rational, so $d$ is three times an integer square. This is a necessary restriction. We have not classified all higher degrees.

## 8. Exact degrees for maps induced by isogenies

Keeping the abelian varieties gives a sharper question with an asymmetric answer. Still take $a=4$ and a field $F$ containing a chosen $c$. Use $J$ from the indicated twist. Let $\mathcal O_F'$ be $\mathbb Z[\zeta]$ if $\zeta\in F$, and $\mathbb Z$ otherwise. Write $N(\gamma)=\gamma\bar\gamma$ and use the valuation $v$ normalized by $v(1-\zeta)=1$ in the Eisenstein integers even on the rational subring. Allow $\gamma\in\mathcal O_F'\setminus\{0\}$.

| Direction | Exactly the degrees of isogenies over $F$ |
|---|---|
| $A^-\longrightarrow J$ | $3N(\gamma)$ with $v(\gamma)=0$ or $v(\gamma)\ge3$ |
| $J\longrightarrow A^-$ | $27N(\gamma)$ with any $\gamma$ |

Here is a direct proof. In either quotient the restriction of the quotient map to each individual factor is an embedding, since the kernel meets that factor trivially. A homomorphism between the quotients, composed with the source projection from the product, therefore comes from
\[
                     (x,y)\mapsto (n x,\beta y),
         \qquad n\in\mathbb Z,\quad\beta\in\mathcal O_F'.
\]
Indeed each connected image lies in its own elliptic subgroup, by projecting to the quotient by that subgroup and using geometric nonisogeny. The two restrictions then determine the map. Conversely such a pair descends precisely when it takes the source kernel into the target kernel. This can be checked geometrically. The pair is an isogeny when both entries are nonzero.

* Forward, the graph in (1) requires $\beta Q=nQ$. The annihilator of $Q$ is $(1-\zeta)$ since $\zeta Q=Q$ and $Q\ne0$. Thus $n\equiv\beta$ modulo this prime. The degree is $3n^2N(\beta)$. Either both entries are units at this prime or $v(n\beta)\ge3$. Conversely, for $v(\gamma)=0$ choose $n=\pm1$ with $n\equiv\gamma$ and take $\beta=\gamma$. For $v(\gamma)\ge3$ use $n=3$ and $\beta=\gamma/3$. These choices give the required degrees.
* Backward, the image of $(R_0,S_0)$ must have first entry a multiple of $P$. Independence forces $3\mid n$. Then the two generators require $\beta Q=\beta S_0=0$, so $\beta\in3\mathcal O_F'$ by factoring through multiplication by three. Conversely both conditions suffice. The degree is $n^2N(\beta)/3$, giving exactly the second row by taking $n=3$, $\beta=3\gamma$.

Both lists also hold for the resulting maps of Kummers. In particular a kernel which is forgotten in the common rational Hodge structure can cost a further factor nine on reversal. The restriction to maps induced by isogenies matters. Section 7 alone does not exclude every rational surface map of degree nine.
