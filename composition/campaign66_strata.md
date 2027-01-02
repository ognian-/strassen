# What a two-sheet transfer, a local regulator and a signed graph actually recover

[Plan](campaign66_plan.md) · [Prediction before testing](campaign66_quartic_forecast.md) · [Sixfold](campaign66_quartic.md) · [Finite controls](../test_composition66_quartic.py)

## A larger descent test over the imaginary fields

Use the paired [even-power family and normalization](campaign65_strata_powers.md). First take two quartic K3 slots. Keep the **unsplit** parameter $t$ in the target. For a test enlarge the individual ingredients of the old full trace construction. Take **any integral cycle on the square cover** $t=z^2$, even an arbitrary signed sum there, and trace it down the last two sheets. Can this return an odd multiple of the pure signed product $U=u\boxtimes u$?

* Over $K'=\mathbf Q(\sqrt{-7})$ the minimum positive multiplier by this transfer is **two or four**. The exclusion of one also holds over every odd-degree extension of $K'$.
* Over $K=\mathbf Q(\sqrt{-2})$ a necessary condition on any successful preimage is a nonzero component mixing two specific, different types of divisor characters. No preimage made just of ambient classes, graphs of monomial automorphisms, and tensors preserving the two types can work, even allowing **integral** classes in their **rational** span.
* Without the constant descent constraint the integer clock equations themselves admit a half transfer. Thus ordinary synchronized motion and integrality do not give this test.

Use the [oriented simplex](campaign64_strata_powers.md#a-single-congruence-for-the-sum-of-three-different-constructions) $\eta$ at $t=1$ reading one on $u$. Let $T_1,T_2$ be quarter turns of the initial coordinate of each slot, with $T=T_1 T_2$ simultaneous. For a putative preimage $P$ at $z=1$ put
$$
          a_{ij}=\langle P,T_1^i\eta\boxtimes T_2^j\eta\rangle,\qquad
          b_j=a_{0j}\qquad(i,j\bmod 4).
$$
A cycle given only generically can be closed up over the smooth punctured family and restricted to a fiber by refined pullback. Its Betti class continues under transport, since it is the restriction of the class of the closure. A loop on the square base acts by $T^2$, and the other sheet of the trace comes by $T$ or $T^{-1}$, equivalent here. The simplex orbit sums are zero and $u$ changes sign at every quarter turn. Thus if the requested multiplier is $m$ then
$$
       a_{ij}+a_{i+1,j+1}=m(-1)^{i+j},\qquad
       \sum_i a_{ij}=\sum_j a_{ij}=0.
$$
Even rows are shifts of the first row. The first column sum gives $b_0+b_2-b_1-b_3=2m$. Consequently
$$
                 b_0+b_2=m,\quad b_1+b_3=-m.
$$
So $b_1-b_3$ must be **odd** for odd $m$. For a control $b=(1,-1,0,0)$ and the displayed recursion satisfy all the equations at one. This is only an array.

Here is why conjugation on the quartic K3 pair can be tested using a **finite** field of definition. Primitive middle characters have four entries from $1,2,3$ with sum zero modulo four. The Hodge divisor characters are exactly those with sum eight, by the residue description. Each has a pairing into complementary letters. The paired lines give every such character by varying their two phases independently and applying Fourier inversion, as in the [matching-plane calculation](campaign62_quartic.md#why-the-whole-hodge-space-is-available-to-the-tests), now with two pairs. The remaining characters are the two constant words with letters one and three. Their tensor has a two-dimensional Hodge part, the two opposite combinations, spanned there by the diagonal and the graph of a quarter turn on one coordinate. Indeed their multipliers on those two components are $1,1$ and $i,-i$. All other Künneth types needed in degree four are products of ordinary classes. Thus all rational Hodge classes are spanned rationally by cycles over $F=\mathbf Q(\zeta_8)$. Rational spanning follows from complex spanning and rationality of the cycle classes. One can use points from intersections of a line with a coordinate hyperplane.

On cycle classes this gives an action of the Galois group of $F$ by conjugating the equations. To see the assertion independently of any coordinates on periods, pass to rational étale cohomology with the cycle twist, use the cycle class comparison with Betti cohomology and the stated rational spanning. In particular any class represented over a field disjoint from $F$ is fixed by the element inverting $\zeta_8$. On this span the element has the same action as actual complex conjugation on cycles. The two middle factors together have even codimension, and complex conjugation sends $\eta$ to $-T_j^2\eta$ in each, by the simplex difference calculation. It inverts the quarter turns. Hence on such a preimage $b_1=b_3$, because the two negatives cancel and $T^2$ fixes $P$. The field $K'$ is disjoint from $F$ and $FK'/K'$ is a 2-extension, so the argument survives odd-degree extensions. Four is attained by pulling back the [old realization of two](campaign63_strata_real.md) and pushing down the two sheets. Thus the subgroup of achievable pure coefficients has positive generator two or four. The availability of a ruling class over a field does not imply a line over it. In particular the [four-square obstruction](campaign64_strata_powers.md#a-direct-field-change) precludes using such a line on the intermediate quadric over $K'$.

For $K$ the surviving involution on $F$ is instead exponent three. It equals conjugation times exponent five. The latter fixes $i$ and sends each root of unity of the form $\zeta_8 i^r$ to its negative (these are **fourth roots of $-1$**). On the paired lines this acts by a sign reflection in one coordinate in each pair. A Fourier character $a$ of a divisor therefore has eigenvalue $(-1)^{o(a)/2}$ with $o(a)$ the number of its odd letters. To check this as an assertion on the linear action on cycle classes, in each of the three line panels take the Fourier sums on the two phase orders. The exponent-five action shifts both orders by two, hence acts by exactly that sign on every such sum after linear extension. The diagonal and quarter-turn graphs themselves are fixed.

The reading $b_1-b_3$ annihilates the exponent-five invariant part of a candidate fixed by exponent three. Indeed that part is then fixed by conjugation and $T^2$ as above. Exponent five commutes with the rotations, whose definitions use only $i$. The reading also selects odd first letter on slot two by the difference of the turns, hence odd first letter on slot one by simultaneous $T^2$. Both divisor types therefore have two or four odd letters. The only possible contributions to the required odd reading have **two on one side and four on the other**. The transcendental pair is fixed by exponent five because it is obtained from the two fixed graphs after projection away from divisors, a Galois invariant summand. This proves the claimed constraint. For instance a monomial graph commuting with the marked double turn and defined by permutations and fourth-root phases is fixed by exponent five. Products of such comparisons preserving the two types cannot generate the missing mixed entry.

These statements are about the last two-sheet trace at the quartic K3 pair. They leave the unrestricted unsplit-base multiplier over both fields at one or two. Over $K$ on the square cover a direct preimage of $U$ is available there from the split quadrics, returning two. For both fields the negative square cover instead has an actual one-copy realization already for every indicated even power and both dimensions by [LXV](campaign65_strata_powers.md). This realizes $U$ **upstairs**, and tracing it back also returns two. None of the exclusions in the new K3 test are transported through an even-degree power map by simply dividing its degree.

## A quotient of the actual coefficient-place class

Retain the [fixed non-CM Kummer test](campaign65_strata_kummer.md), $a=-(32-i)/(32+i)$, cycle $Z_a$, first étale edge projected to $V=\mathrm{Sym}^2 H^1(E_a)(2)$ with $\mathbf Q_p$ coefficients. At **each** potentially multiplicative coefficient place ($p=2,5,41$) its image in the trivial Tate quotient vanishes, and that single quotient test cuts out the entire finite subspace of the full local group. This detects a restriction on the actual class at primes where the full local group does exist.

Here is the arithmetic input. By [Nekovář–Nizioł, Theorem B](https://arxiv.org/pdf/1309.7620#page=7), the local étale regulator lands in the potentially semistable subgroup. Use $r=i=2$ in their indices. Rationally the level-one codimension-two class is the weight-two summand of $K_1$ on this smooth K3, with étale edge given by the corresponding Chern regulator up to a nonzero normalization. The geometric $H^3$ is zero, so the kernel condition in that theorem is automatic. Projection and finite restriction preserve the de Rham property. The [old calculation of $H^1_g=H^1_f$](campaign65_strata_kummer.md#what-changes-at-the-coefficient-place) now puts the actual class in that space.

Write $L$ for the coefficient field locally, $d=[L:\mathbf Q_p]$. Remove the quadratic splitting twist of the Tate representation $W$ before taking its symmetric square. This makes no change to $V$ and gives the usual extension by $\mathbf Q_p(1)$ classified by the Kummer class of $q_E$ with positive valuation. Let $D=\ker(V\to\mathbf Q_p)$. Then $D=W(1)$ by multiplication by the distinguished line. Thus $H^0(D)=0$ and $H^2(D)$ has dimension one by local duality, since $W^\vee$ contains the dual trivial quotient of $W$ as its only invariant line. The resulting exact sequence is
$$
 0\longrightarrow H^1(L,D)/\mathbf Q_p\partial 1
   \longrightarrow H^1(L,V)\longrightarrow
           H^1(L,\mathbf Q_p)\longrightarrow H^2(L,D)\longrightarrow0 .
$$
The final character map is cup product with $2[q_E]$, by passing to $V/\mathbf Q_p(2)$ and applying duality.

By local reciprocity the image of $H^1(L,V)$ on characters is precisely the $d$-space of continuous additive characters killing $q_E$. A finite class on the trivial character is unramified and no nonzero such character kills a positive valuation. Thus the finite subspace maps to zero. Since it has dimension $2d$ and the whole group has dimension $3d$, this is exactly the kernel. A converse control is any nonzero character on the units extended to kill $q_E$ by choosing the value on a uniformizer. It lifts, yet no lift is the given regulator or even any finite class. The remaining unknowns fit in
$$
 0\to H^1(L,\mathbf Q_p(2))
    \to H^1_f(L,V)
    \to (L^\times\widehat\otimes\mathbf Q_p)/\mathbf Q_p q_E\to0,
$$
where the last space uses pro-$p$ completion followed by tensoring. Indeed $H^2(L,\mathbf Q_p(2))=0$ and $H^0(L,\mathbf Q_p(1))=0$, so apply the upper two steps of the filtration and use $\partial 1\mapsto2[q_E]$. At 41 these are two one-dimensional spaces. Neither remaining coordinate is evaluated by this argument. At auxiliary coefficients above the same bad place even the full rational local group is absent.

## A derivative with an absolute lower bound

On the original [period arc](campaign62_strata_kummer.md#the-two-independent-readings-both-move-strictly), keep its notation $d=2\sin(\theta/2)$, $a=-e^{-i\theta}$, $A,C,L,\phi$ and $q(d)=K_d\tan(\pi/4+\phi/2)$. The Wronskian $AC'-CA'$ at $-1$ is $2\pi$ with derivatives in $a$. Thus it is $-4\pi/(a(1-a))$ by the period equation. Logarithmically differentiating $A/C=e^{i\phi}$, using $(1-a)AC=2\cos(\theta/2)L$, gives
$$
       \phi'(d)=\frac{-2\pi}{(1-d^2/4)L},\qquad
       -q'(d)\ge\frac{2\pi q(d)}{(1-d^2/4)L\cos\phi}.
$$
Indeed $K_d$ is decreasing and differentiable at every positive $d$ by dominated differentiation of its two integrals. The logarithmic derivative of its unnormalized density is bounded by $1/d$ in absolute value. The derivative of the logarithm of the tangent factor in $\phi$ is $1/\cos\phi$. At the [old algebraic endpoint](campaign65_strata_kummer.md#the-distance-to-the-holomorphic-periods-can-have-no-minimizer), $q>0.95$ and $L\le64$. The slope in absolute value therefore exceeds **0.093** per copy.

An integral period flatly transported with the marked arcs has normalized first coordinate an integer, hence constant. Subtracting any such period has no effect on the derivative. This gives one scalar distinguishing **all nonzero multiples** from the zero period to first order at this same algebraic point even if the value alone is unidentified. It does not settle exact horizontal equality at order zero. The charge is a derivative along the marked family, unavailable on a single unmarked fiber.

## Missing addresses and signs on the actual graph

Use the [degree-seven graph](campaign65_strata_graph.md), detector $P/6$, and the allowed integral settings $cP+dG$ on one side. The row on scalar inputs $x,y$ is $(c,7d)$. First lose **each reported sign**, retaining only its square, and erase one reported address with its value (surviving labels still known). Recover the two inputs up to common negation over a field of characteristic zero. The sharp number of settings is **four**, achieved by
$$
                         P,\quad G,\quad P+G,\quad P-G.
$$
Any three have distinct projective directions. Their squares interpolate the three quadratic coordinates $x^2,xy,y^2$, which determine the specified orbit. Conversely two surviving scalars cannot do this for arbitrary inputs. For independent rows prescribe $1,1$ versus $1,-1$, and dependent rows already have a kernel. The four settings with the original signed outputs were redundant for the old erasure contract.

The determinant of three quadratic rows $(c_i^2,14c_i d_i,49d_i^2)$ is, up to sign, $2\cdot7^3$ times the product of their three pair minors in $c,d$, by Vandermonde. The displayed four incur worst absolute determinant $4\cdot7^3$ and no other primes. This is optimal for the simultaneous worst **linear interpolation index on the three-coordinate lattice**. Among four rows two lie in the same projective direction modulo two, or a zero row occurs, forcing some triple to pay another two. This linear index is distinct from cost on the nonlinear cone of actual squares. At seven the unscaled second input is invisible modulo seven even with all signs. In characteristic two the common sign question itself degenerates.

Now lose even the **addresses of the survivors**. Restrict to the two candidate orientations of the [actual descended class](campaign64_strata_graph.md#change-the-coefficient-place-then-erase-its-orientation) at 709, with the settings fixed externally. The normalized first digits are $(180,563)$ and $(180,146)$. With signed readings, three settings $P,G,P+G$ give sets meeting in exactly the value 180. Hence any two unlabelled survivors identify the orientation. With unsigned readings the two axis values agree up to sign, and the two mixed values from the previous four **exchange**. Thus even the complete unordered four cannot decide. Replace the settings by just $P+G,P+2G$. The four squared readings at 709 are distinct, so either single surviving value, without address or sign, gives the orientation. Two is sharp under this promise with one erasure. In the reverse experiment conjugating the settings together with the unknown frame preserves every scalar. In that case even many settings cannot replace the external orientation. These conclusions concern a fixed pair of arithmetic inputs, not arbitrary local classes at a single completion.

## Research omissions and constraints

No policy exclusions or interrupted computations here. Unrestricted descent over the unsplit line, sufficiency of mixed divisor characters, the remaining finite coefficient-place class, and the zeroth-order holomorphic period test for unrestricted multipliers remain open. The graph comparison changes the promise explicitly between arbitrary coordinates and a two-element orbit. No integral Chow projector is claimed.
