# Assessment during LIV · The determinant descends, what happens to the sheaf?

[Scope and sources](campaign54_cohomology.md) · [Finite checks](liv_pilot/descent.py) · [Records](../artifacts/campaign54_pilot/descent.json)

**The strongest test in the handoff comes from varying the marked point.** There is one construction on a product of two elliptic curves that treats a node and its limiting cusp together. Its inverse determinant glues on the whole base. For the elliptic curve in Work 41953 the two natural families of sheaves cannot be glued globally even after changing both by arbitrary line bundles from their parameter spaces. The obstruction has order two. It survives every connected finite étale change of the parameter curve. For the elliptic curve with an automorphism of order three the same obstruction is zero.

These are project deductions for a specified family. The scheme below is a projective candidate built from a presentation of sheaves. Identifying its full moduli functor is a further problem. None of the arguments assumes a comparison to synthetic arithmetic cohomology. There is no priority claim.

## What changes in the question

* [Theory 414](https://raw.githubusercontent.com/ognian-/poly_complex/b0b5416e2567c51dce4047d60ee34fdc2055e96f/campaign-code/theory414/geometry/conductor-determinant-theta-output-v1.json) keeps the inverse determinant and its base factor. [Theory 416](https://raw.githubusercontent.com/ognian-/poly_complex/b0b5416e2567c51dce4047d60ee34fdc2055e96f/campaign-code/theory416/geometry/node-cusp-rigidification-output-v1.json) and [417](https://raw.githubusercontent.com/ognian-/poly_complex/b0b5416e2567c51dce4047d60ee34fdc2055e96f/campaign-code/theory417/geometry/node-cusp-Abel-family-output-v1.json) have a retained smooth marking.
* [Theory 421](https://raw.githubusercontent.com/ognian-/poly_complex/b0b5416e2567c51dce4047d60ee34fdc2055e96f/campaign-code/theory421/geometry/conductor-universal-output-v1.json) already has the rank-two bundle, its universal quotient, the flat kernel family, the translated nodal identification and the doubled cusp boundary. [Theory 423](https://raw.githubusercontent.com/ognian-/poly_complex/b0b5416e2567c51dce4047d60ee34fdc2055e96f/campaign-code/theory423/geometry/nodal-picard-pinch-output-v1.json) constructs the proper polarized pinch at a fixed node and asks for the actual first jet at the cusp.
* Here **the second point runs over the entire elliptic curve**, including the first point. There is no retained smooth marking. There cannot be a section of the normalization avoiding both points throughout. A nonconstant map of complete connected curves onto the elliptic curve hits the origin. A constant different from the origin meets the moving point. Over an open set admitting a marking we recover the expected local behavior.

Use an algebraically closed field of characteristic zero. All tensor equalities of lines are isomorphisms. Fix bases of constant one-dimensional factors when needed. Use the same elliptic curve $E$ with origin $O$ as normalization, parameter curve $S$, and Jacobian $J$. Write $\theta=\mathcal O_E(O)$. Write $x$ for a point on the normalization, $p$ for the varying point and $l$ for a degree-one label, so that its line on the normalization has class $\mathcal O_E(l)$.

## A single map on the whole boundary

Let $D\subset E_x\times S$ be the sum of the sections $x=O$ and $x=p$. It is a relative effective divisor finite flat of degree two. Pinch $D$ to $S$ to obtain $\nu:E\times S\to C$. Near the crossing use a parameter $z$ at $O$ and $s=z(p)$. In the completed ring the ideal of $D$ is $(z(z-s))$. The functions on the pinched curve are the constants from the base plus this ideal. With $X=z(z-s)$ and $Y=zX$, the equation is
\[
Y^2-sXY-X^3=0.
\]
Indeed $z^2=sz+X$, so the ring is generated over the completed base in $X$ by $1,Y$, independent away from the discriminant. This gives exactly the chart of [Work 42561](https://raw.githubusercontent.com/ognian-/poly_complex/b0b5416e2567c51dce4047d60ee34fdc2055e96f/campaign-code/theory420/geometry/conductor-picard-output-v1.json).

On $E_x\times J_l$ take
\[
\mathcal U=\mathcal O(\Delta)\otimes\theta(l)^{-1},
\qquad \mathcal P=\mathcal U\otimes\theta(x)^{-1}.
\]
Thus $\mathcal U$ has degree one in $x$ and is trivialized at $x=O$. The degree-zero bundle $\mathcal P$ is the normalized Poincaré line with our sign convention. Denote by $V$ the pushforward of $\mathcal U$ from $D\times J$ to $J\times S$. Let $\pi:B=\mathbf P_{\rm quot}(V)\to J\times S$.

Use the square
\[
\begin{array}{ccc}
 Z=D\times J & \xrightarrow{\ j\ } & B\\
 f\downarrow && \downarrow n\\
 Y_0=J_m\times S & \longrightarrow & X_0 .
\end{array}
\qquad
j(x,l,p)=\text{evaluation at }x,\quad f(x,l,p)=(l-x,p).
\]

The label $m$ has degree zero. The universal kernel at a boundary quotient is $\nu_*L_l(-x)$, with $L_l$ the normalized degree-one line. This fixes the minus sign. At a node $j(O,l,p)$ is identified with $j(p,l+p,p)$. At a cusp, in an additive formal coordinate, $m=l-x$ **on the doubled point**. Its derivative in the conductor direction is $-1$. In arbitrary coordinates this is negative translation of the tangent vector. Constant projection $m=l$ would lose it.

In a local generator of $\mathcal U$ on the finite algebra, the quotient with coordinates $[a:b]$ takes $r+tq$ to $ar+bq$. On the evaluation locus $a\ne0$, its coordinate $u=b/a$ satisfies $u(u-s)=0$. This proves that $j$ is a closed immersion including the doubled point. The kernel is generated by $b-at$ and is a free generator over the conductor exactly when $b(b-sa)$ is a unit. This is the dual convention to the unit chart with norm $a(a+sb)$. The map $f$ is finite flat of degree two since $(x,l,p)\mapsto(x,l-x,p)$ is an automorphism over $D$.

Take the Ferrand pushout in the square. A finite fibre in the projective $B$ has an affine neighborhood. The existence, finite map $n$, closed lower inclusion and fibre product of structure sheaves follow from [Stacks, Proposition 37.67.3](https://stacks.math.columbia.edu/tag/0ECH). Here $n$ is surjective and is an isomorphism off the boundary. The same argument works for $C$. Both schemes are proper over $S$. For example, universal closedness follows from finite surjectivity and properness upstairs. The inverse image of the diagonal under $n\times n$ is the union, set-theoretically, of the diagonal and the pairs in $Z\times_{Y_0}Z$, hence closed. Since the product map is finite surjective and the scheme diagonal is an immersion locally at every point of its image, this gives separatedness. Finite type follows on the affine charts by the finite algebra lemma.

All three input schemes are flat over $S$. In the structure sheaf sequence
\[
0\longrightarrow\mathcal O_{X_0}\longrightarrow
 n_*\mathcal O_B\oplus\mathcal O_{Y_0}
 \longrightarrow n_*\mathcal O_Z\longrightarrow0
\]
the last map is the difference of restrictions, with closed pushforwards understood. On affine charts the last two terms are flat over the base, so the kernel is flat and the sequence stays exact under arbitrary base change in $S$. This proves the claimed base change for the pushout, without asserting that normalization in general commutes with base change. Here $B$ and its geometric fibres are smooth, finite and birational over the respective pinches. At the cusp the completed surface fibre has ring $k[[m,u^2,u^3]]$ inside $k[[l,u]]$, using $m=l-u$ in formal group coordinates. It comes from the actual infinitesimal translation in $f$.

## The line that glues

Take $H=\mathcal O_B(1)\otimes\theta(l)$. Then on the **whole** of $Z$,
\[
j^*H=\mathcal U(x,l)\otimes\theta(l)=\mathcal O(\Delta)|_Z=f^*\theta(m).
\]
The last equality uses the inverse image of zero under subtraction, including its scheme structure. It gives a line on $X_0$ by [patching invertible modules](https://stacks.math.columbia.edu/tag/0D2K). It is relatively ample. On each geometric fibre $V$ is an extension of degree-zero lines, by restricting first to $x=O$ with the other section as residual divisor. Its pullback to every smooth projective curve over $J$ again has such a filtration. Hence any quotient line has nonnegative degree, by considering which of the two lines maps nontrivially. On the ruled surface $H$ has positive intersection with every curve and square two. Apply the surface criterion for ampleness, then [finite surjective descent of ampleness](https://stacks.math.columbia.edu/tag/0B5V) on the fibres and relative ampleness over $S$. In particular the square constructs a projective family.

This is the actual inverse determinant of the degree-one presentation. On $C\times_S B$ set
\[
\mathcal F=\ker\big(\nu_*\mathcal U_B\longrightarrow i_*\mathcal O_B(1)\big)
\]
where $i$ marks the pinched point. Both terms are flat over $B$ and the map is onto. On the normalization the sections of $\mathcal O(\Delta)$ form the trivial line via the canonical section and $H^1$ vanishes. Thus the inverse determinant for $\mathcal U$ is $\theta(l)$, and for $\mathcal F$ it is $H$. On $Y_0$ take $\mathcal G=\nu_*\mathcal P_m$. The sequence from $\mathcal U(-O)$ to $\mathcal U$ and its value at $O$ gives inverse determinant $\theta(m)$ there. Both families have Euler characteristic zero. Twisting either one by a parameter line leaves its determinant unchanged.

## A different answer for the family of sheaves

Work on $C\times_S Z$. The kernel at evaluation is $\nu_*(\mathcal U_l(-x))$ in families, since the moving graph of $x$ on the normalization is Cartier. The class of the degree-zero line is $l-x$. Its value at the origin of the normalization is $\theta(x)^{-1}$. By the defining rigidification of $\mathcal P$,
\[
j^*\mathcal F \simeq f^*\mathcal G\otimes\theta(x)^{-1}.
\]
This is an equality on the double conductor as well as over distinct points. The constant line from restricting at the origin can be fixed once.

**Question.** Can we tensor $\mathcal F$ by a line $A$ on $B$ and $\mathcal G$ by a line $M$ on $Y_0$ so that the resulting families agree across the boundary?

The exact obstruction in this problem is
\[
 [\theta(x)]\ \in\
 \operatorname{Pic}(Z)\big/\big(j^*\operatorname{Pic}(B)+f^*\operatorname{Pic}(Y_0)\big).
 \tag{1}
\]
Indeed an isomorphism of the two pulled-back pushforwards must come from an isomorphism of the lines on the normalization. Locally it commutes with the normalization algebra off the conductor, hence everywhere since its commutators take values in a line and vanish on a schematically dense open. The conductor is a relative Cartier divisor upstairs. Automorphisms of a normalized line over a parameter scheme come from base units since $E$ has only constant global functions, also after scalar extension. This proves necessity, including on the infinitesimal overlap. Conversely a trivialization of the discrepancy supplies the boundary isomorphism. The flat families then glue by [Stacks, Lemmas 15.7.5 and 15.7.6](https://stacks.math.columbia.edu/tag/0D2K) on affine pieces, applied to the conductor square with the flat curve over $S$. This is descent of these two specified families.

Every point of $S$ has a neighborhood on which (1) vanishes. Trivialize $\theta$ near the two relevant points of $E$, possible over their semilocal ring. Finiteness of $D\to S$ lets us shrink on $S$ so the whole conductor stays in this open set. In particular **every order of infinitesimal testing at each individual point can succeed**.

### Reducing all possible twists to one equation

The projective bundle formula and $j^*H=f^*\theta$ absorb the relative power of $H$ into $M$. Write the remaining twist on $B$ as $\pi^*N$ with $N$ on $J\times S$. At $x=O$ the two twists must agree, up to the fixed line $\theta(O)$. At $x=p$ we need
\[
 N(l,p)\otimes N(l-p,p)^{-1}\ \simeq\ \theta(p)\otimes\theta(O)^{-1}.
 \tag{2}
\]
Here the two sections in $D$ meet transversely at just one point. If (2) holds the two isomorphisms differ on the intersection by a unit on $J$, a constant. Rescale one isomorphism to make them agree. They then glue on the scheme union. With several intersection points the same rescaling must work at all of them.

For fixed $p$ the degree $d$ of $N$ in $l$ is constant. The class in $l$ of the left side of (2) is $-dp$. Hence $d=0$. After absorbing a line from $S$, the normalized Picard property writes $N(l,p)=\mathcal P(l,h(p)+b)$ for an endomorphism $h$ and a constant $b$. We use here that a morphism between elliptic curves taking zero to zero is a homomorphism. The biextension identity turns (2) into an equation of lines on $E$,
\[
 \mathcal P(p,h(p)+b)\simeq\theta(p)\otimes\theta(O)^{-1}.
 \tag{3}
\]
The degree on the left is
\[
 \deg(1-h)-1-\deg h=-\operatorname{Tr}(h)
\]
with $\deg(0)=0$. This follows by pulling back the diagonal expression for $\mathcal P$ and agrees with the trace on the two-dimensional period lattice. A constant translation $b$ changes the left side by $\mathcal P(p,b)$ and therefore permits an arbitrary degree-zero correction.

### Exact order

The order of (1) is the positive generator of
\[
 \operatorname{Tr}(\operatorname{End}(E))\subset\mathbb Z .
\]
Indeed replacing the right side of (2) by its $q$-th power only replaces the required degree by $q$. The identity endomorphism has trace two. Thus the answer is always one or two. This concerns geometric endomorphisms over the specified ground field. A smaller field may disallow a required twist.

* For $E:y^2=x^3-x$ the endomorphism ring over $\mathbb C$ is $\mathbb Z[i]$. The period lattice is stable under $i$ and is a fractional ideal after scaling, hence free of rank one over the Gaussian integers. Every endomorphism acts by a complex scalar preserving this lattice. Traces are even. No line changes solve (2). For $q=2$ choose $h=-1$ and use $[2]^*\theta\simeq\theta^4$. The square of the *line discrepancy* is removable.
* For $E:y^2=x^3+1$ take $h(x,y)=(\omega x,y)$ with $\omega$ a primitive cube root of unity. The preimage of zero under $1-h$ consists of $O,(0,1),(0,-1)$, with multiplicity one. This divisor is linearly equivalent to $3O$ by the divisor of $x$. Equation (3) holds with $b=O$, already for $q=1$.
* For any elliptic curve with endomorphisms only the integers the order is two. These statements also follow by computing the index of the trace lattice. The degree argument itself needs only the Picard description and the degree quadratic form.

For a second computation on the two complex multiplication examples, write $b_0$ for the off-diagonal entry of the Hermitian form of $N$ in the product principal polarization, with first diagonal entry $d$. Subtract the form pulled back by $(l,p)\mapsto(l-p,p)$. The off-diagonal entry becomes $d$ and the second diagonal entry becomes $\operatorname{Tr}(b_0)-d$. In the bases $1,i$ and $1,\omega$ the integer matrices of these two outputs are
\[
 \begin{pmatrix}1&0&0\\-1&2&0\end{pmatrix},
 \qquad
 \begin{pmatrix}1&0&0\\-1&2&-1\end{pmatrix}.
\]
Their Smith factors are $(1,2)$ and $(1,1)$. The target is $(0,1)$. The line argument supplies the degree-zero correction invisible in these matrices. This gives a geometric test for the [integral readback problem](campaign54_cm.md).

## Why an isogeny of the moving base cannot fix this

Let $\phi:F\to E$ be any isogeny of elliptic curves in characteristic zero and set $p=\phi(u)$. A connected finite étale cover of $E$ is of this form after choosing a point over zero. Its two conductor sections now meet over every $T\in K=\ker\phi$.

Suppose twists remove the $q$-th power of (1) on this base. As above, their ratio gives an isomorphism
\[
 w(u):\big(\theta(\phi u)\otimes\theta(O)^{-1}\big)^q
       \longrightarrow \mathcal P(\phi u,h(u)+b),
 \qquad h:F\longrightarrow E .
\]
The rigidification along $\phi u=O$ identifies both sides with the trivial line there. Agreement on the section $x=O$ requires the values $w(T)$ to be the **same scalar for all $T\in K$**, after the canonical identifications. A single nowhere-zero function on $J\times F$ can change only this common scalar.

For $T\in K$, the ratio $w(u+T)/w(u)$ trivializes $\phi^*\mathcal P(-,h(T))$. It equals one at every point of $K$. Translating this section by any element of $K$ multiplies it by a constant, since $F$ is proper and connected. Evaluating at zero makes the constant one. The section descends under the finite étale $K$-torsor $\phi$, so $\mathcal P(-,h(T))$ is trivial on $E$. Hence $h(T)=0$ for all $T$. Factor $h=h_0\phi$. Taking degrees upstairs and dividing by $\deg\phi$ gives $q=-\operatorname{Tr}(h_0)$ again. Conversely a solution on $S$ pulls back. The order is unchanged.

This is why the degree test alone is insufficient on a cover. For $\phi=[2]$ on the square lattice, $h=-1$ has the required degree for $q=1$ upstairs. It fails the agreement test on the four intersection points.

## Two different uses of multiplication by two

The [Work 41953 proof, §G1](https://raw.githubusercontent.com/ognian-/poly_complex/b0b5416e2567c51dce4047d60ee34fdc2055e96f/campaign-code/theory379/geometry/primary-proofs-v1.md) concerns a **fixed** node, with $P=(0,0)$ and $O$ on $E:y^2=x^3-x$. For a gluing map $L_P\to L_O$, its torsor over $J$ is the complement of zero in the Poincaré line of class $O-P$. The extension is nontrivial of order two, since $\operatorname{div}(x)=2P-2O$ and $P\ne O$. Pullback along $[2]$ on the **Jacobian** splits the extension. This is compatible with persistence under changing the moving parameter in the previous proof.

One qualification to the historical statement about a choice is important. A line trivialization admits rescaling. A **group section** after pullback, once it exists, is unique. Two would differ by a homomorphism $E\to\mathbb G_m$, which is constant by properness and one at the identity. Equivalently a line trivialization normalized at the identity respects multiplication, since its multiplicative defect is an invertible function on $E^2$ normalized to one.

The descent information can be read explicitly. Put
\[
 h_P(Q)=\frac{x(Q)^2+1}{2y(Q)}.
\]
The duplication formula gives $h_P^2=x\circ[2]$, so $\operatorname{div}(h_P)=[2]^*(P-O)$. Translation by $P$ sends $(x,y)$ to $(-1/x,y/x^2)$ and fixes $h_P$. Translation by $R=(1,0)$ sends it to $((x+1)/(x-1),-2y/(x-1)^2)$ and negates $h_P$. Hence the four ratios under $O,P,R,(-1,0)$ are $+,+,-,-$. They are independent of scalar trivialization. These are precisely the kinds of characters that the intersection test above requires to vanish. For $h=-1$ and $T=P$ it requires this particular nontrivial character to be trivial.

At the cusp, replacing evaluation by the first jet of the normalized Poincaré line gives a nonzero additive extension. In local frames, the coefficients of $x$ in the transition units after normalization modulo $x^2$ are a Čech representative of the derivative at $O$ of the map $E\to\operatorname{Pic}^0(J)$, which is an isomorphism. Reversing the chosen gluing direction changes the sign. Multiplication by $m$ on $J$ acts by $m$ on $H^1(J,\mathcal O_J)$, so no nonzero $m$ kills this class in characteristic zero. Compare [Brion, §3.1](https://arxiv.org/pdf/1310.0186#page=8) for the infinitesimal pinching construction of vector extensions.

## Limits and a next experiment

The obstruction was computed for presentations with a fixed identification of the conductor and twists by arbitrary parameter lines. It does not assert that a different moduli problem has the same obstruction. A marking on an open base, change of normalization curve, tensor square of the line discrepancy, and pullback of a fixed generalized Jacobian are different operations.

Test a **ramified** finite map $p:S'\to E$ next. On a smooth connected projective $S'$ the same calculation asks for a morphism $a:S'\to E$ with $\mathcal P(p,a)\simeq(\theta(p)\otimes\theta(O)^{-1})^q$ and an isomorphism constant in the induced trivializations on the entire scheme $p^{-1}(O)$. A multiple point requires derivative compatibility. In particular replacing that scheme by its support would remove exactly the check that made the cusp differ from a node. Start with double covers, once unramified over $O$ and once ramified there. Compare the obstruction with the determinant and with a chart carrying a smooth marking. Separately test the completed deformation map of the proposed surface at its nonfree sheaves before claiming any moduli equivalence.
