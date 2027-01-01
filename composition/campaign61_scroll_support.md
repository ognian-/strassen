# Exact section degree for all 33 physical translates

[Results](campaign61_scroll.md) · [Graph and closure](campaign61_scroll_graph.md) · [Quota counts](../artifacts/campaign61/scroll_support.json) · [Restriction pivots](../artifacts/campaign61/scroll_restrict.json)

Fix either of the two constructed surfaces and its marked lifts. A nonzero section of $\mathcal O_X(d)$ containing all 33 physical translates $(\tau^j)^*T_\epsilon$ has **minimum $d=396$**. Its coefficients may be complex. The statement applies to each signed family separately. There is no imposed invariance of the section. A common support for arbitrary rational classes has a weaker requirement, since we may select representatives. In particular its minimum need not equal 396.

## Three upper bounds and two failed counts

The hyperplane on the cubic clears with $\prod_{i<5}x_i^8$ to degree $11+40=51$. All its five coefficients occur by the [dual row calculation](../artifacts/campaign61/scroll_surface.json), so no coordinate saving of the predicted kind occurs. Twenty such equations multiplied together would cost 1020. Simultaneous restriction at degree fourteen on $Y$ uses
\[
 {19\choose 5}-{16\choose5}=7260 >20\cdot330 .
\]
Indeed the scroll has
\[
 h^0(S,lH)=\sum_{j=0}^l(2l-j+1)=(l+1)(3l+2)/2
\]
by its two summands. Thus a nonzero section on $Y$ through twenty translates exists. On pulling back the cleared degree is at most 714, and nonvanishing is preserved by dominance. Both counts are superseded.

Write $W_i=y_i^2 y_{i+1}$, $i\bmod 5$. On the correspondence $[W_i]=[x_i^{33}]_{i<5}$. Restrict monomials $W^\alpha$ with $|\alpha|=n$ to one scroll. Without removing common coordinate zeros the forecast for $n=13$ just misses, since $\binom{17}{4}=h^0(S,39H)=2380$. But at $n=12$ restrict first to
\[
      2\alpha_i+\alpha_{i-1}\ge2\quad\text{for all }i.
\]
There are 1110 such monomials. Divide on the scroll by the common $(\prod_{i<5}y_i)^2$. The remaining sections are of degree $36-10=26$, with dimension 1080. Hence at least thirty independent combinations vanish. The [counting code](sixtyone/scroll_support.py) also tests all nonnegative asymmetric lower quotas at $n=11$. None gives a strict dimension surplus. This second failure alone would give no lower bound.

A nonzero relation $Q(W)$ of degree twelve gives
\[
 Q(x_0^{33},\ldots,x_4^{33})=0
\]
on every translate, since each is carried to the same image. This is a genuine degree-396 equation on $X$ since it omits $x_5$ and the Fermat equation is monic in that variable. If desired the coefficients can be selected by exact elimination on the explicit parametrization, for example setting the first free variable to one and the others to zero in lexicographic order. The dimension argument does not require making that choice.

## The actual rank at eleven

Use the dense chart $m=g=1$ of the [surface](campaign61_scroll_surface.md). Reduce at $331$ by $\xi\mapsto79,\ C\mapsto80$. The first element has order 33 and $80^2$ is the image of $-q/s$. This specialization is lawful by the [degree-two extension for $C$](campaign61_scroll_period.md). The five projected coordinates use no cube root, and all denominators here are units at this place. Evaluate
\[
 y=M(t/c,\ C(z-ht^2),\ C(tz-d),\ 1/r,\ t^2/s)^{\mathsf T}
\]
at $z=0,\ldots,33,\ t=0,\ldots,66-z$. Each row satisfies $K(y)+\theta^3(t/c)^3=0$ in the residue field. On these 1717 points evaluate all 1365 monomials $W^\alpha$, $|\alpha|=11$. Their order is increasing lexicographic. The [specialization](sixtyone/scroll_restrict.py) and [Gaussian elimination](sixtyone/scroll_restrict.cpp) give the recorded ranks.

| Sign of $CD$ in the formula | Intervention | Rank mod 331 |
|---|---|---:|
| $+$ | Original | 1365 |
| $-$ | Original | 1365 |
| $+$ | Set $y_0=0$ after evaluation | 78 |

The control leaves at most three active $W_i$. In the genuine tests the nonzero minors lift in characteristic zero. The [pivot lists](../artifacts/campaign61/scroll_restrict.json) identify square witnesses. The elimination normalizes each pivot mod 331 and adds nonnegative multiples of it to later entries. The largest possible temporary integer is $330+1365\cdot330^2<2^{31}$. Full rank is sufficient regardless of unisolvence of the chosen triangular grid. Every lower-degree relation is excluded too, by multiplying by a suitable power of $W_0$.

## Why a noninvariant section cannot do better

The physical union is stable under every diagonal rotation. Indeed the lift includes all components of the finite inverse image, hence is $H$-invariant, and the 33 translates exhaust $D/H$. The ideal of the union in the homogeneous coordinate ring is stable under the full six-coordinate diagonal group, before quotienting out scalars. Each section of degree $d$ on $X$ is represented by a homogeneous polynomial by the hypersurface sequence. Some nonzero diagonal eigencomponent of any proposed section must itself vanish on the union. Reduce it to $x_5$-degree below 33 by the Fermat equation. The remainder is nonzero and preserves the eigencharacter since all terms in that equation have the same weight. It has form
\[
  x^\nu Q(x_0^{33},\ldots,x_4^{33}),\qquad 0\le \nu_i<33,\qquad
  \deg Q=(d-|\nu|)/33 .
\]
On the dense torus this forces $Q(W)=0$ on the scroll. The restriction test excludes $\deg Q\le11$. This proves $d\ge396$, and at equality every component has $\nu=0$. Thus every minimum section has the powered form even though symmetry was not required.

Taking a hyperplane intersection with such a section and dividing by 396 supplies $H_X^2$ over $\mathbb Q$ on the same support. Consequently the [rational recipes](campaign61_scroll_lattice.md) can all use one such support. This last assertion does not bound the integral price of placing an ambient correction there. The exact lower bound here uses every physical translate. Dropping thirteen of them or taking an alternative representative removes its diagonal-invariance hypothesis on the union.
