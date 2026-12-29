# One geometric cover, eight arithmetic classes and a sharp four-leg test

[Langlands comparison](langlands.md) · [The geometric pair](excursion.md) · [Trace coefficients](isolate.md) · [Finite proof checks](descent.py) · [Archive](../../../artifacts/campaign57_pilot/gln_descent.json)

**Question.** How much of a global parameter can be recovered if a geometric local system is known, but its Frobenius structure is missing? In the [earlier example](excursion.md) arithmetic Frobenius acts trivially on the component group. [Hu II, Lemma 11.6 and Remark 11.7](https://hexagonmath.org/pdf/2611.00399v1#page=75) suggest a stronger test. Make this action nontrivial, retain the curve and the group, and ask what remains invisible even when all individual good places are available.

For the new cover of $\mathbb F_{17}(T)$ the eight inner-conjugacy classes studied below give exactly **three** systems of good classes. Their full global fibres have sizes **two, two and four**. Every rational good place is blind to all eight. One tuple of **four** marked good Frobenii recovers all eight by a single excursion scalar. Three legs cannot do this, even allowing arbitrary Galois elements and every regular invariant on the selected tuple. The least total place degree of a successful tuple is five.

The statements are about continuous Galois parameters with characteristic-zero algebraically closed coefficients of residual characteristic different from 17, finite ramification and reductive identity component of the Zariski closure. They fix the pinned dual group $\mathrm{PSO}_8$ for split $\mathrm{Spin}_8$. The counting, marked measurements and lower bounds do not assume any converse to the global correspondence. See [the comparison of realization statements](realization.md) for conditional consequences.

## 1. Put the two quartics in a Frobenius orbit

Let $\lambda^4=3$, $D_0=\lambda^2$ and $\mu=\lambda^{17}=13\lambda$. Since $13^2=-1$ modulo 17, $\lambda^{17^2}=-\lambda$ and the constant extension has degree four. Take
\[
 s^2=T,\qquad
 u^4=(s-\lambda)/(s+\lambda),\qquad
 v^4=(s-\mu)/(s+\mu).
\]
The two quartics have disjoint simple zero and pole pairs. The successive Eisenstein argument over the algebraic closure of the constants gives geometric degree $32$. Write $\delta(a,b)$ for multiplication of $u,v$ by $4^a,4^b$, and let $\tau$ take $(s,u,v)$ to $(-s,1/u,1/v)$. The geometric group is
$\Gamma=(\mathbb Z/4)^2\rtimes\langle\tau\rangle$ with inversion. The ramified places on the base are $0,\infty$ and the quadratic place $T^2-3$.

There is an arithmetic lift $r$ raising constants to the seventeenth power and taking $(s,u,v)$ to $(s,v,1/u)$. It has order four and acts by
\[
              \theta(a,b,e)=(-b,a,e)
\]
on $\delta(a,b)\tau^e$. These automorphisms give the full quotient $\Gamma\rtimes\langle r\rangle$ of order 128. Our conventions are field automorphisms, with arithmetic Frobenii at the marked places. One can request their inverses under the geometric convention.

Use [the four-plane representation](excursion.md#1-two-representations-of-32-elements) $\rho$ of $\Gamma$, with quarter turn $R$ and reflection $S$. Extend $r$ by the block operation
\[
              W(w_1,w_2,w_3,w_4)=(S w_2,w_1,w_4,S w_3).
\]
It has determinant one, implements $\theta$, and $W^2=\rho(\tau)$. Work in the projective quotient unless a lift is specified. We also take the outer conjugate by a reflection of the first plane, denoted $D$.

## 2. Frobenius structures and the three systems

The centralizer $C$ of the geometric parameter in the adjoint group has order 16 by [the weight calculation](excursion.md#3-checking-the-central-quotient-and-counting-the-fibre). Its elements are all
\[
       c(z,t)=\operatorname{diag}(R^{2z_i+t})_{i=1}^4,
       \qquad z\in\mathbb F_2^4/\langle1111\rangle,\quad t\in\mathbb F_2 .
\]
This is an elementary abelian group. The simultaneous sign disappears projectively. Let $E_i$ denote a block sign at $i$, and $J$ the common quarter turn. Conjugation by $W$ induces
\[
 \alpha(z,t)=((12)(34)z+t(1001),t),\qquad
 B=\operatorname{im}(1+\alpha)=\ker(1+\alpha)
   =\{1,E_1E_2,E_1E_3,E_1E_4\}.
\]
In particular $\alpha^2=1$ on $C$, though $r$ has order four.

Once the geometric homomorphism has been fixed, the image of $r$ is $cW$. Every choice works, since $(cW)^2=c\alpha(c)\rho(\tau)$ and $(cW)^4=1$ projectively. Conjugators preserving the whole geometric map are exactly $C$, so arithmetic structures are indexed by $C/B$. Each arithmetic centralizer has order four. Use the four representatives below. The second row records the extra factor on a degree-two element. The last two rows are squared traces of chosen orthogonal lifts, so they descend through the sign.

| representative $c$ | $1$ | $E_1$ | $J$ | $E_1J$ |
|---|---:|---:|---:|---:|
| $c\alpha(c)$ | 1 | $E_1E_2$ | $E_1E_4$ | $E_2E_4$ |
| $\delta(0,0)\tau r^2$ | 64 | 0 | 0 | 0 |
| $\delta(2,2)\tau r^2$ | 0 | 64 | 0 | 0 |

The table holds in either orientation, giving at least three systems. The following checks give the upper bound.

* For **odd degree**, the two pairs of exchanged planes each have an orientation-reversing return on one plane. The eigenvalues of each four-dimensional operation are $1,-1,i,-i$. All such elements are conjugate.
* At degrees divisible by four we see only $\rho(\Gamma)$ in either orientation. At degrees congruent to two, we see $c\alpha(c)\rho(\Gamma)$. A product with a reflection on each plane has four positive and four negative unit eigenvalues. In the rotation case write $h=(a,b,a+b,a-b)$. There is always a scalar plane. Up to the sign of the whole lift the multiset of eigenvalues is fixed by the number of scalar planes and the absolute trace.
* For the last two columns, their relative change flips both first planes, or equivalently the last two. For opposite parities of $a,b$ there is exactly one scalar plane. For two odd entries the scalar planes are the last two. For two even entries planes three and four have opposite signs after the indicated twist and cancel. Thus the absolute trace is unchanged in every case. The always present $1$ or $-1$ eigenspace supplies a commuting reflection. Orthogonal conjugacy therefore suffices for special orthogonal conjugacy, and the change by $D$ is invisible on every element.

At a single place there are at most two values among the systems. In the even-even rotation case the first two columns may have absolute trace eight or zero, or both have absolute trace four. In the latter case the last columns also have absolute trace four, and in the former both have zero. The other cases are immediate from the same scalar-plane count. Thus the table's two places are optimal for distinguishing the **systems**.

For completeness any parameter with the same almost-everywhere semisimple classes factors through the same quotient of order 128. As in [the first cover](excursion.md#4-a-tame-quotient-with-all-local-restrictions-conjugate), Chebotarev and Brauer–Nesbitt on the faithful adjoint representation give equality of kernels with the selected parameter, which may itself have a kernel on the quotient. Every element class of the quotient occurs away from the finite excluded set. Restricting to $\Gamma$, the two-class theorem there leaves just $\rho$ and $D\rho D^{-1}$. These two are inequivalent, and the $C/B$ calculation exhausts the extensions for each. This proves the claimed fibre sizes. In this example we make **no** inference of common conjugacy on ramified decomposition groups. In fact the group at infinity contains $\tau$ and $r$ at the lift $u=v=1$. The marked Pfaffian in the next section sees an ambiguity there.

## 3. A panel of minimum size

Take based arithmetic Frobenii in order with images
\[
    r,\qquad \tau r,\qquad \delta(1,0)r,\qquad r^2 .
\]
For their parameter values $g_0,g_1,g_2,g_3$ form $X=g_1g_0^{-1}$, $Z=g_2g_0^{-1}$ and $Y=g_3g_0^{-1}$. They are respectively the images of $\tau,\delta(1,0),r$. The ratios are invariant under a common right translation and conjugated by a common left translation. Choose arbitrary special orthogonal lifts. Use three readings
\[
   V=\operatorname{tr}(XY^2)^2,\quad
   H=[u^2v^2]\operatorname{Pf}\big(u(Y-Y^\top)+v(XY-(XY)^\top)\big),
   \quad K=J_{\rm pf}(Z,YZY^{-1}),
\]
where $J_{\rm pf}$ is the [trace-weighted Pfaffian](excursion.md#2-a-three-leg-regular-function). All are regular, with signs of lifts cancelling. Since $C$ centralizes the geometric parameter projectively, $YZY^{-1}$ always gives the second rotation. Evaluation in the displayed orientation gives

| $c$ | $V$ | $H$ | $K$ | $V+H+K$ |
|---|---:|---:|---:|---:|
| $1$ | 64 | 0 | −1536 | −1472 |
| $E_1$ | 0 | 0 | −1536 | −1536 |
| $J$ | 0 | 16 | −1536 | −1520 |
| $E_1J$ | 0 | −16 | −1536 | −1552 |

Reflection by $D$ reverses **both** Pfaffians. The sum takes eight distinct values. The first reading uses $XY^2=c\alpha(c)$. For the middle one the two skew forms have the same four-dimensional support in the first two cases. In the last two they have complementary four-dimensional supports, giving magnitude $2^4$ with opposite orientations. The program expands the Pfaffians directly. Forgetting the common marking can erase this distinction.

The places are $T=1,6,8$ and $T^2-4T+1$, respectively. Here are details independent of the global comparison.

* A rational lift has image $\delta(a,b)\tau^e r$ up to conjugacy. The two labels $e$ and $a+b\bmod2$ determine the geometric conjugacy orbit, since $1-(-1)^e\theta$ on the two rotation coordinates has image the even-sum subgroup. Read them from the square classes of $T,T^2-3$. Indeed $(uv)^2(s+\lambda)(s+\mu)$ squares to $T^2-3$, is fixed by $r,\tau$, and transforms by $(-1)^{a+b}$. At $1,6,8$ the labels are $00,10,01$.
* For $T=x+yD_0$ in the quadratic field with $s$ in that field, write Frobenius as $\delta(a,b)r^2$. Both parities are zero when $T-D_0,T+D_0$ are squares in the quadratic field. For instance $u^{290}=4^{-a}$, and $u^{580}$ is the square character of $s+\lambda$ over the quartic field, hence that of $T-D_0$ over the quadratic field by the norm. At $T=2+D_0$ all three square tests pass. Conjugating adjusts both exponents by arbitrary even amounts.
* For the two degree-two places of the earlier table, take $s=\lambda z$ with $z=D_0$ and $z=1+5D_0$. Then $T=3D_0,13+8D_0$, respectively. Write Frobenius as $\delta(a,b)\tau r^2$. Here $4^a,4^b$ are the 72nd powers of $(z-1)/(z+1)$ and $(z-13)/(z+13)$ in the quadratic field. They give $00$ and $22$. The [test suite](../../../test_composition57_gln_descent.py) instead checks the actions on actual roots in the quartic field.

All-equal-degree tuples, of any length, cannot see the four choices of arithmetic extension with a fixed geometric parameter. All their ratios are geometric. Four different rational good points therefore cannot work. The displayed panel has total degree five.

## 4. Why no three legs suffice

Three legs give only a pair of ratios up to simultaneous conjugation. Replacing the pair by a swap, an inverse at one position, or a product with the other is reversible. Thus reduce the two degrees modulo four to $(0,d)$ with $d=0,1,2$ by these operations. There is no assumption that the two ratios come from unramified elements. Write $X=\rho(a,b,e)$ for the first.

* $d=0$ leaves both ratios geometric.
* For $d=2$ the second is a block sign times another geometric element. If either is a reflection on each plane, the pair generates a group from such a reflection and at most one rotation. That rotation has a scalar plane by the parity test. Reflect on that plane by the reflection's own block to obtain a commuting determinant-minus-one operation. Therefore at least the two orientations at the untwisted choice agree. If both are rotations of dependent parities there is likewise a common scalar plane. With independent parities compare $c=1$ and $E_1$. They agree on $X$ and differ on the second rotation by $E_1E_2=E_3E_4$ projectively. When $a,b$ are both odd, reflect planes three and four. When only $a$ is odd, swap those planes. When only $b$ is odd, swap and reflect both. The operations preserve $X$ and implement exactly the relative sign on the other rotation, each with determinant one.
* For $d=1$ write the second element before the twist as $\rho(c_1,c_2,f)W$. If $X$ is a rotation, conjugate the $J$ choice to the $E_1J$ choice by rotations with exponents $(1,(-1)^f,0,0)$ in quarter turns. It commutes with $X$.

It remains to consider $d=1,e=1$. Rotate the first element to $S$ in every plane by the rotation coordinates of $(-a/2,-b/2)$, where half a quarter turn is permitted. The second element now has the untwisted form $\rho(u/2,v/2,f)W$, with
\[
           u=2c_1-a-(-1)^f b,\qquad v=2c_2-b+(-1)^f a .
\]
They have the same parity. If both are zero modulo four, the two untwisted elements commute. The second has a nonzero $+1$ eigenspace. The first is an involution preserving it, so a common nonisotropic eigenline gives a commuting reflection. Again the two orientations agree.

Otherwise this table conjugates the pair for $J$ to the pair for $E_1J$ in the adjoint group. Interpret a row as a permutation of the input planes, followed by the listed reflections on output planes, then the four rotations in quarter turns. The bit $\epsilon$ denotes $[u\ne v\bmod4]$. In the last row put $\eta=((u-v)/4)\bmod2$. Addition of bits inside exponents may be reduced modulo two before multiplication by two.

| $(u,v)\bmod4$ | permutation | reflections | rotations |
|---|---|---|---|
| both odd | identity | 3, 4 | $(1,1+2f,1,1+2(f+\epsilon))$ |
| $(0,2)$ | identity | 1, 2 | $(0,0,0,0)$ |
| $(2,0)$ | identity | 1, 2 | $(0,2,0,0)$ |
| $(2,2)$ | $(12)(34)$ | 1, 3 | $(1,1+2(f+\eta),1,1+2f)$ |

Each operation has determinant one. To verify the table multiply block rows by $R^j S^i R^{j'} S^{i'}=R^{j+(-1)^i j'}S^{i+i'}$ including the indicated permutation. A simultaneous extra two quarter turns on all four planes is allowed on each ratio separately. [The program](descent.py) checks the table after undoing the basis change, for all 1,024 ordered choices with $d=1$. It finds 64 commuting cases using the orientation argument and 960 simultaneous changes between the last two columns. At $d=2$ there are 768 pairs involving reflections, 160 dependent rotation pairs and 96 independent ones.

This proves the lower bound for **one** common tuple. A family of two different triples suffices by splitting the four-leg calculation into $(X,Y)$ and $(Z,Y)$ in the same marking. This is the operational difference between maximum arity of individual tests and number of marked inputs retained across the tests.
