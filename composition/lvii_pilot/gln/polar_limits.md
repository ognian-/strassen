# What the two boundary fibres remember

[The fixed-scale equation](polar.md) · [Integral cycles](polar_graph.md) · [Reading monodromy](monodromy.md) · [Local normalization](normalization.md) · [Index](../../campaign57_gln.md)

**A local test.** At one end of the pencil the ordered and unordered curves have completely split toric reduction. At the other their Euler polynomials are both 1, but only the unordered Jacobian has potentially good reduction. We can predict exactly what appears after each of six tame extensions. The calculation goes from a specific degeneration to Weil–Deligne data, the direction needed to use a local comparison theorem.

Use a non-Archimedean local field $K$ with finite residue field $k$ of characteristic $p>3$ and uniformizer $\pi$. Choose a monic integral sextic $f$ with six integral roots $r_i$ distinct modulo $\pi$. Write $F$ for the homogenization. For $\ell\ne p$ take first étale cohomology of the smooth projective normalizations of the two curves
\[
           F(u)F(v)=\kappa [u,v]^6
\]
on the ordered and unordered pairs of points of the line. In the plane of unordered pairs write $G=F(u)F(v)$ and $\Delta=[u,v]^2$. The ordered cohomology has dimension 38. Its invariant summand $+$ has dimension 20 and is the unordered cohomology by trace and pullback. The other summand $-$ has dimension 18. Denote the local polynomials by
$P(T)=\det(1-T\Phi\mid(\ker N)^I)$, using geometric Frobenius and finite inertia in the Weil–Deligne pair. We will use the [semistable description of Dokchitser, Dokchitser and Morgan, Corollary 1.6](https://arxiv.org/pdf/1809.10208#page=2). Each cycle of the dual graph contributes a length-two block, with finite action from the cycle. The normalized components contribute their ordinary $H^1$.

## 1. At $\kappa=\pi$

Downstairs $G=0$ gives six lines, with fifteen ordinary crossings off the conic. At each crossing two independent local coordinates multiply to $\pi$ times a unit. The model is regular and split semistable. Its graph is $K_6$, with $15-6+1=10$ cycles. Upstairs there are the six rows $u=r_i$ and the six columns $v=r_j$. The six diagonal intersections are the persistent nodes of the original equation. Normalize there, separating the branches. For example, with $x=(u+v)/2-r_i$, $a=u-v$, write
\[
       G=(x^2-a^2/4)H(x,a^2),\qquad H(0,0)=f'(r_i)^2\in\mathcal O_K^\times .
\]
The two branches of $(x/a)^2=1/4+\pi a^4/H$ are separated at $a=0$. All other crossings have the previous split local form. The graph is the complete bipartite graph minus a perfect matching, with $30-12+1=19$ cycles. All components are rational. The local polynomials are therefore
\[
            P^+=(1-T)^{10},\qquad P^-=(1-T)^9.
\]
The ranks of $N$ and the conductor exponents are $10$ and $9$ respectively. For $\kappa=\pi^h$, $h>0$, the same argument gives the same answer with each remaining graph edge subdivided into $h$ edges. The subdivision affects integral measurements.

## 2. At $\kappa=\pi^{-1}$

Put $t^{12}=\pi$ and resolve over $K(t)$. To discuss the inertia action we may also add unramified roots of unity. We describe the special fibre over $k$ and use the same letters for reductions.

**Unordered curve.** Use the equations $\Delta=t^4w,\ G=w^3$. Here $w$ transforms as a section of $\mathcal O(2)$ on the plane. The construction is proper since adjoining $w$ is finite and the generic curve is unchanged. Along the conic the initial equation becomes $w^3=F^2$. Away from the contacts this is smooth. The normalized main component is
\[
                    M:\ z^3=F,\qquad z=F/w,\qquad w=z^2.
\]
It has genus four by the six totally ramified points of this cubic cover. At a contact use the above local $x,H$ with $\Delta$ in place of $a^2$. The weights $(3,2,1)$ on $(x,w,t)$ give the chart $x=t^3X,w=t^2U$ with special fibre
\[
                 E_i:\quad X^2=U^3/H_i+U/4,\qquad H_i=f'(r_i)^2 .
\]
Each gives a smooth elliptic tail of $j=1728$. At its point at infinity use $x=s^3V,w=s^2V,t=sT$. The residual equation is $V^2=T^4 V/4+V^3/H$, simple at $V=H_i,T=0$. Thus $t=sT$ gives one node. These charts of the proper weighted blowup cover the new fibre, since the only exceptional direction with vanishing $t$-coordinate has both $x,w$ nonzero. Its graph is a tree, with total genus $4+6=10$.

**Ordered curve.** Write $[u,v]=t^2a,\ G=a^6$ with $a$ of bidegree $(1,1)$. Again this is finite over the initial model. The two main components are $a^3=\pm F$ on the diagonal, each isomorphic to $M$. At each contact separate the persistent node by $x=ay$. The equation is
\[
                   y^2=t^4/4+a^4/H(ay,t^4a^2).
\]
The new coordinate $y$ is integral there. Use weights $(1,2,1)$ on $(a,y,t)$. In the chart $a=tA,y=t^2Y$ the exceptional curve is
\[
                       B_i:\quad Y^2=1/4+A^4/H_i.
\]
In the chart $t=aT,y=a^2V$ the two values $V=\pm1/f'(r_i)$ at $T=0$ are simple. This gives two rational attachments with $t=aT$. They complete the cover since the exceptional direction with both $a,t$ zero is impossible. The six genus-one bridges connect the two main components. The graph has rank five, so the genus is $8+6+5=19$.

The swap exchanges the main components and sends $(A,Y)$ to $(-A,-Y)$. Its quotient on the bridge gives the elliptic tail by $(U,X)=(A^2,AY)$. The morphism is defined over $k$ and induces an isomorphism on rational first cohomology of the two genus-one curves. In particular **all** the bridge cohomology is in the invariant summand. All five graph cycles are in the other summand.

## 3. The data after each base change

For $d\mid12$ take $K_d=K(t^{12/d})$. Write $P_M$ and $P_{E_i}$ for the degree-eight and degree-two numerator polynomials over $k$. With Boolean exponents,
\[
 \boxed{\quad P^+_d=P_M^{[3\mid d]}\left(\prod_i P_{E_i}\right)^{[4\mid d]},
 \qquad P^-_d=P_M^{[6\mid d]}(1-T)^{5[2\mid d]}.\quad}               \tag{1}
\]
The ranks of $N$ are zero and five, respectively, throughout. The conductor exponent is the dimension minus the degree in (1), since the required semistable extension is tame.

| Ramification $d$ | Degree $+$ | Degree $-$ | Conductor $+$ | Conductor $-$ |
|---:|---:|---:|---:|---:|
| 1 | 0 | 0 | 20 | 18 |
| 2 | 0 | 5 | 20 | 13 |
| 3 | 8 | 0 | 12 | 18 |
| 4 | 12 | 5 | 8 | 13 |
| 6 | 8 | 13 | 12 | 5 |
| 12 | 20 | 13 | 0 | 5 |

To prove this choose a generator $t\mapsto\zeta_{12}t$ in tame inertia. On the main component downstairs $w$ has multiplier $\zeta_{12}^{-4}$, hence $z$ has multiplier $\zeta_{12}^4$. Its order-three quotient is a projective line, leaving no fixed first cohomology until $3\mid d$. On the tails $X$ has multiplier $\zeta_{12}^{-3}$ and $U$ changes sign. Even the square acts as elliptic negation, so the whole space returns exactly when $4\mid d$.

On the main pair upstairs $a$ has multiplier $\zeta_{12}^{-2}$, interchanging the components. The square acts on each by an order-three deck transformation. If $3\nmid d$, the square of the remaining generator leaves no invariants there. For $d=3$ the generator swaps via $a\mapsto-a$, giving only the invariant copy. For $6\mid d$ both copies contribute. The graph action exchanges the two endpoints of every bridge, negating all cycles. Hence their five invariant lines in $\ker N$ return at even $d$. For Frobenius choose a lift fixing $t$ in the extension with unramified constants. The main components, their identifications via sign, the bridges and the attaching points are defined over $k$. The stated polynomials follow, even when $\zeta_{12}\notin k$.

**Which experiment uses which parameter?** The original scale is $\kappa=\tau^{-2}$. Valuation one of either sign tests the descended pencil. A uniformizer in the scale variable at $\tau=0$ gives the **second** row of (1). At $\tau=\infty$ it gives §1 with edge length two. This distinction matters for both the rank of the observable graph and its integral pairing.

In reverse, taking divisor differences of the two degree columns recovers the dimensions first seen at exact orders. For $+$ they are 8 at three and 12 at four. For $-$ they are 5 at two and 8 at six. Those are ranks of the finite-inertia pieces of $\ker N$. They need not be multiples of the corresponding order, as would be required for a literal permutation of interchanged objects with that cycle length. This is a geometric source of [the distinction between permutations and linear actions](monodromy.md).

## 4. A single exceptional unit

At a unit $\kappa$ assume the generic fibres are smooth after separating the persistent nodes. Suppose exactly one geometric unordered two-cycle $P=\{u,v\}$ of [the polar map](polar.md#2-all-nonzero-finite-exceptional-values) gives the residue value $\bar\kappa$ and its multiplier $\mu=N'(u)N'(v)$ is different from one. Here $N(z)$ denotes the rational map, distinct from the monodromy operator above. The unordered pair is then rational. Write
\[
             h=\chi(\Delta(P)),\qquad e=\chi(1-\mu)
\]
for the quadratic residue character. Let $\widetilde X,\widetilde Y$ be the normalizations of the ordered and unordered special fibres. Their genera are 17 and 9 by the same intersection argument as in the smooth case, since eight ordinary nodes still cannot account for ten intersections. Then
\[
  P^+(T)=P_{\widetilde Y}(T)(1-heT),\qquad
  P^-(T)=\frac{P_{\widetilde X}(T)}{P_{\widetilde Y}(T)}(1-eT).
\]
Each summand has monodromy rank one and conductor exponent one.

Indeed choose an affine chart containing both points. At this critical point the Hessian of $G/\Delta^3$, in ordered coordinates, equals
\[
 \frac{6\bar\kappa}{\Delta}
 \begin{pmatrix} N'(u)&-1\\-1&N'(v)\end{pmatrix}.
\]
Passing to $s=u+v,t=uv$ divides its determinant by $\Delta$. The tangent lines of the node therefore have permutation sign $\chi(-\det\operatorname{Hess})=he$. The two étale lifts have pair permutation sign $h$, leaving $e$ on the anti-invariant loop. For the model, lift the simple critical point by Hensel's lemma and call its value $\kappa_*$. Over the strict henselization the two distinct tangent directions split. Completing the square successively in the complete local ring reduces the equation to $xy=\kappa-\kappa_*$ up to units. Indeed any term of order at least three can be removed at its order by adding higher-order terms to the two factors of $xy$. Resolving gives a chain of length $v(\kappa-\kappa_*)$, preserving the loop sign. At noncritical unit reductions the normalized model is smooth.

[One test](../../../test_composition57_gln_polar.py) uses the sextic with roots $(1,24,-24,12,-4,3)$ at 59. All ten critical values in the algebraic closure are distinct. At residue value 25 the pair has $(s,t)=(28,9)$ and $\mu=29$. Both $h$ and $e$ equal $-1$. The unordered loop contributes $1-T$ and the anti-invariant loop $1+T$. When several critical pairs share a value the one-node hypothesis has to be replaced.
