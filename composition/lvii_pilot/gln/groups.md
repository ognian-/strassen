# Two lifts of the same isogeny class

[Filtered example](crystal.md) · [Which subspaces separate the lifts?](crystal_arity.md) · [Local Langlands](langlands.md#what-remains-invisible-even-when-the-weildeligne-parameter-is-known)

For **every prime**, the [twenty-coordinate construction](crystal.md#3-use-exactly-the-old-interaction) yields two $p$-divisible groups $G_+,G_-$ over $\mathbb Z_p$ of height 320 and dimension 80 with the following properties.

* Their special fibres are isogenous **over $\mathbb F_p$**.
* After every finite extension $H/\mathbb Q_p$ their base changes to $\mathcal O_H$ remain **nonisogenous**, even if the coefficient field action is forgotten.

Here a $p$-divisible group is a compatible system of finite flat group schemes of growing $p$-power order. We use the word lift at the level of isogeny classes. We have no assertion that the integral special fibres are isomorphic. Both the height and dimension change in the larger middle slices. The isogeny distinction persists.

## The variance matters

Let $W_\pm$ denote the representations from (2) of [the filtered construction](crystal.md) after restriction of scalars from $E$ to $\mathbb Q_p$. Use the unit tags $1+pb$ there. Write $e=[E:\mathbb Q_p]=(m+1)L$, $n=\binom{2m}m$, $k=n/(m+1)$. The graded indices on $D_{\rm dR}(W_\pm)$ are zero and one with multiplicities $e(n-k),ek$.

Apply [Kisin, *Crystalline representations and F-crystals*, Corollary 2.2.6](https://doi.org/10.1007/978-0-8176-4532-8_7) to $V=W_\pm^\vee$. The proof on p. 26 of [the author's text in DVI](https://people.math.harvard.edu/~kisin/dvifiles/wam.dvi) uses $\operatorname{Hom}_{G_{\mathbb Q_p}}(V,B_{\rm cris}^+)$. Taking the ordinary dual here gives the same convention as the tensor invariants on $W_\pm$. The resulting rational Tate module satisfies
\[
 V_p(G_\pm)^\vee\simeq W_\pm .
\]
There is no Tate twist in this equality. The check is $\mu_{p^\infty}$, whose Tate module is $\mathbb Z_p(1)$ and whose contravariant crystal has grade one. The argument includes $p=2$. In particular the discrepancy killed by $p$ in Kisin's Lemma 2.2.4 disappears upon passage to the isogeny category. See also Theorem 2.2.7 and Appendix A.

The height is the Tate rank $en$ and the dimension is the rank $ek$ of the first step of the contravariant Hodge filtration. At $m=3,L=4$ one gets $16\cdot20$ and $16\cdot5$. The comparison and the rational endomorphism action of $E$ use [Tate, §§4.1–4.2](https://math.bu.edu/people/jsweinst/AWS/Files/TatePDivisibleGroups.pdf#page=12). Neither side of the isogeny test below needs an integral action of $\mathcal O_E$.

## What reduction remembers

The contravariant rational Dieudonné module of the special fibre is $D_{\rm cris}(W_\pm)$ with its Frobenius, forgetting the filtration. In the proof just cited, the crystal evaluated over the Breuil ring, after inverting $p$, is the extension of this module. Specialize the parameter to zero and use Appendix A. Over the residue field $\mathbb F_p$ the coefficient Frobenius on the Witt vectors is the identity. For comparison see [Anschütz and Le Bras, Lemma 5.2.10 and Proposition 5.2.11](https://arxiv.org/pdf/1907.10525#page=85) and [Corollary 4.3.7 and Proposition 4.3.9](https://arxiv.org/pdf/1907.10525#page=50).

The permutation $w$ already intertwines the rational operators over the ground field. Thus the rational Dieudonné modules agree. Clearing denominators in the perfect-field anti-equivalence gives an isogeny over $\mathbb F_p$. Equality of slope lists alone would have given only a geometric comparison.

## Why no isogeny can lift

Let $H/\mathbb Q_p$ be finite of residue degree $f$ with maximal unramified subfield $H_0$. The crystalline comparison gives $D_{{\rm cris},H}=H_0\otimes_{\mathbb Q_p}D_{\rm cris}$ for each $W$. Indeed one can take $G_H$-invariants after applying the comparison over $\mathbb Q_p$. The de Rham filtration base changes to $H$. See [Fontaine, Exposé III, §§5.1.6–7, 5.3.5 and 5.5.1](https://www.numdam.org/item/AST_1994__223__113_0.pdf#page=45).

After extension to a common splitting field the linear operator $\varphi^f$ has eigenvalues $\sigma(\lambda_T^\pm)^f$ for the embeddings $\sigma$ of $E$. Equal values force equal exponents of $\pi$ by valuation. The ratio of the two remaining unit tags must then be a root of unity, since the conjugates of $\pi$ differ by roots of unity. Both tags are positive rationals. Thus they are equal and the only possible match of **coordinates** is $T$ with $wT$. For the same reason two different indices on the same side cannot merge. This permits repetition among embeddings at one coordinate.

Choose the [transversal support $B$](crystal_arity.md#4-a-common-sharp-lower-example) which ceases to be a matching support under $w$. Select the set of all conjugate $f$th powers for $T\in B$ on the plus side. The entire spectral space so selected intersects the first step in dimension $e$ on that side and zero on the other. The reason is that the two support dimensions before restriction of coefficients are one and zero. Any isogeny would induce a rational Tate isomorphism, hence a filtered intertwiner. This is impossible even with arbitrary mixing among coefficient embeddings.

The ground ring in the assertion matters. Over an algebraically closed characteristic-zero field the underlying groups are étale. Height alone would determine them. The conclusion concerns finite extensions and their rings of integers. It gives no global automorphic realization and constructs no abelian variety with the prescribed reduction.
