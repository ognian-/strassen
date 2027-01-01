# LXI · The first physical equation is unique and forgets the sign

[Forecast](sixtyone/single.md) · [Graph](campaign61_scroll_graph.md) · [Scroll](campaign61_scroll_surface.md) · [Search](sixtyone/single.py) · [Rank certificates](../artifacts/campaign61/single.json)

Take either smooth cubic scroll $S_\epsilon$ with a fixed choice of roots in the [two constructions](campaign61_scroll_period.md). Let $T_\epsilon$ consist of the full lifted surface on the Fermat fourfold, with all components taken as in the graph argument. The least degree of a nonzero section containing it is **51**. At that degree the equation in the homogeneous coordinate ring is unique up to scalar. This holds for arbitrary complex coefficients.

There are three different questions here.

* The least section degree supporting **some** nonzero rational class confined to the exceptional orbit lies in **34–51**. The [lower bound](campaign61_meridian_higher.md) is a cohomological one. The upper bound works for the concrete nonzero class $\beta_\epsilon=[T_\epsilon]-891H_X^2$. The ambient class $H_X^2$ is rationally supported on any positive-degree divisor, by intersection with a hyperplane followed by division by the degree.
* For **these representatives** a second distinct phase of the same scroll already requires degree at least 52. Requiring [all 33 physical translates](campaign61_scroll_support.md) costs exactly 396. Even requiring a support for every rational vector is a different demand from containing all the physical translates.
* The same unique equation supports the opposite primitive sign as well. A measurement that sees only this minimum equation can lose a bit, even on a prescribed choice between the two geometric lifts.

## Lower bound on the torus

Write $W$ and $B=33W^{-1}$ as in the graph calculation. Use row exponent vectors. Let $\xi$ be a primitive 33rd root and $H$ the kernel of the label $a=(19,7,13,10,28,22)$ on projective diagonal rotations. Use a homogeneous representative of degree $k\le51$ reduced in $x_5$ to exponent at most 32 by the Fermat equation. This normal form is unique by monic division. Since the entire lift is invariant under $H$, project to any nonempty block of common character. Homogeneous terms of fixed degree can be compared on the diagonal lift of $H$, with differences of exponents trivial on simultaneous scaling. Each block must vanish separately. This projection is important when an equation itself may break symmetry.

For every monomial $x^b$ in one block take the integer and fractional parts
\[
 b W/33=\lambda_b+z .
\]
The vector $z$ is constant because differences of exponents are multiples of $a$ modulo 33 and $aW=0\bmod33$. Conversely the Laurent ratios of the monomials are exactly $y^{\lambda_b-\lambda_{b'}}$ by $y=x^B$. Distinct terms remain distinct. All $\lambda_b$ are nonnegative, of common total degree $n\le\lfloor k/11\rfloor\le4$ since $W$ has row sum three. Their last exponent is at most two. The resulting polynomial must vanish on the scroll, by surjectivity of the finite torus cover. A lone term cannot vanish there.

Remove any common monomial from the $y$ terms, so that each $\lambda$ coordinate has minimum zero. This can only decrease $n$. We have
\[
 b=\lambda B+r',\qquad
 r_i=\max_{\lambda}(-(\lambda B)_i)\le r'_i,\qquad
        11 n+\sum_i r_i\le k .
\]

Here $r_5=0$ since $\min\lambda_5=0$, so we work on the first five slots. We have $rW\ge0$. Indeed $\lambda B+r$ is nonnegative for each term, so $33\lambda+rW\ge0$, with some $\lambda_i=0$ for every $i$. It would be unsafe to keep an upper bound of 32 on $(rW)_i$ after dividing out the common monomial. The pilot used both an unnecessary upper cutoff and the wrong cyclic neighbor. Removing only the upper bound did not repair the latter error. For example $(1,16,-8,4,-2)W$ on the first five entries is $(0,33,0,0,0)$ and using the next instead of previous coordinate would incorrectly drop this offset. The [regression test](../test_composition61_single.py) multiplies the actual matrix. The final search omits both filters entirely. It checks $2r_j+r_{j-1}\ge0$ only as a consequence after retaining a family.

## A finite search with a characteristic-zero conclusion

Take all monomials of degree $n$ and last exponent at most two. Associate to each the first five entries of $-\lambda B$. Generate the closure under coordinatewise maximum by traversing the list once, retaining past maxima, adjoining the new vector and taking its maximum with each past maximum. Discard a maximum permanently if its sum exceeds $51-11n$, since further joins can only increase the sum. Use no sign pruning. At each retained $r$ test the entire family with $-\lambda B\le r$. Drop singleton families and those with a common variable. If there was an actual common-free support in the family, the full family is common-free as well.

| Degree on the cubic | Maxima under cost cap | Families tested | Largest tested family | Dependent families per sign |
|---|---:|---:|---:|---:|
| 1 | 52 | 46 | 6 | 1 |
| 2 | 1,537 | 1,286 | 8 | 0 |
| 3 | 10,586 | 3,701 | 11 | 0 |
| 4 | 38,421 | 550 | 9 | 0 |

Use the parametrization in the [scroll calculation](campaign61_scroll_surface.md). Set the first ruling coordinate and $g$ to one, let the other ruling coordinate run through $0,\ldots,8$, and $z$ through $0,\ldots,4$. Evaluate the listed monomials at all 45 points and reduce at $\xi\mapsto79$ in $\mathbf F_{331}$ and $C\mapsto80$. We divide the last coordinate by $\theta$ before evaluation. Column scaling cannot change rank. The [field calculation](campaign61_scroll_period.md) gives $C$ of degree two over the cyclotomic field, so the checked equation for its chosen reduction suffices. All denominators in the evaluation are units at this place. A full-column minor modulo 331 remains nonzero in characteristic zero and after any complex specialization by a field embedding. Thus these tests exclude **complex** relations, without inferring an exact dependence from a deficient modular rank. The lone exception is the six linear terms. Here the exact hyperplane $w=\theta x$ supplies the relation and the nonzero minor proves uniqueness. This test is performed separately at both values of $\epsilon$.

All six coefficients are nonzero. The offset is $(8,8,8,8,8,0)$ and costs $11+40=51$, leaving no slack for any monomial. In detail the offset $r'$ already includes the common monomial removed above. At equality $r'=r$, so the original $x$ monomials are exactly $\lambda B+r$ regardless of that normalization. The section is obtained by clearing the linear form by $\prod_{i=0}^4 x_i^8$. Its terms have distinct exponents and last coordinate at most 11, hence it remains nonzero on $X$. Since the only contributing block has exactly these terms, combining different deck characters cannot lower the degree or introduce a second equation.

## The mark that survives, and the one that fails

Among the first exponents of these six terms are 8 and 9. On rotating $x_0$ their coefficient ratio acquires a primitive 33rd root. Thus all 33 minimal equations are distinct projectively and that ratio alone reads back the phase against a fixed base equation. A second phase of the same scroll cannot share the equation. In contrast changing $C,D$ to $-C,-D$ preserves $\theta$ and the containing hyperplane. The [signed period](campaign61_scroll_period.md) changes sign. Within this two-choice menu, a single nonzero oriented pairing resolves the ambiguity. If all 66 choices must be served, an observer holding just the minimum equation can name the phase and still needs one extra bit to recover the class. Buying the bit without the equation leaves 33 phases, since all primitive character coefficients are nonzero. This is a geometric instance of a marker cost after the cheapest support has been identified.

The calculation uses the full lifted surface, not an arbitrary selected subset of components or a cohomologous replacement. The sharp degree for two distinct phases, the cheapest cohomological support anywhere in 34–51 and the field of a cheapest unmarked representative remain open.
