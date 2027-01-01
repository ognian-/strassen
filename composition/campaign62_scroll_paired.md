# The paired divisor can be chosen over a real degree-sixty field

[Results](campaign62_scroll.md) · [LXI paired construction](campaign61_traces_paired.md) · [Geometric stabilizers](campaign61_scroll_descent_geometry.md) · [New schedules](sixtytwo/scroll_paired.py) · [Exact counts](../artifacts/campaign62/scroll_paired.json)

A single real section of degree 359 supports an integral representative of every integral class of the exceptional summand after base change to $\mathbb C$. One can also choose an unordered integral basis of twenty actual surfaces on it over that same real field. Degree sixty is minimal for an unordered basis chosen from the 132 marked surfaces. This last assertion concerns the marked dictionary, without imposing its price on all possible divisors.

## An extra condition in each matched intersection

Recall the previous construction on the cyclic cubic. There are five paired projection labels. Each matches two projected cubic scrolls $S_+,S_-$ in $\mathbb P^4$, with two of three $w$-graphs retained over each. Let $u,v$ be the two omitted linear forms, nonzero distinct constants times $X$. Reuse the [bundle coordinates](campaign61_scroll_surface.md)
\[
 b=m^2g,\qquad X=mng,\qquad B=n^2g,\qquad a=mz-hB,\qquad A=nz-db .
\]
For the untransposed comparison the projected overlap on $S_+$ is the Cartier divisor $C=3(m=0)+2(g=0)$ of class $2H-f$, with reduced part $E=(m=0)+(g=0)$ of class $H-f$. The algebra of the two retained doubles on this overlap has module basis $1,w+u+v$ subject to $(u-v)(w+u+v)=0$. This follows by reducing the two equations $w^2+uw+u^2,w^2+vw+v^2$. Multiplication by $w$ takes their difference to $v$ times that difference on $C$, since $u^3=v^3$. Thus the second slot lives on
\[
                  Z=(m^3g^2,mng)
\]
locally in the bundle coordinates. LXI used its quotient on $E$.

The missing contribution is exactly one embedded point. Away from $n=g=0$ the ideal of $Z$ is that of $E$. There $m$ is a unit and the ideal is $(g^2,ng)$ instead of $(g)$. A section of $(D-1)H$ vanishing on $E$ can still hit that one-dimensional kernel by taking $b$ times a section of $(D-2)H$ nonzero at the point. In the first slot restriction to $C$ has rank $5D$ and in the second restriction to $E$ has rank $2D-1$ by the [ruled-surface calculation](campaign61_traces_paired.md#two-signs-at-one-label). Replacing $E$ by $Z$ gives total rank **$7D$**. In the expression $F+wG$ the two coefficients $F-(u+v)G,G$ can be varied independently. For the transposed minus family interchange $m,n$ and $b,B$.

## A schedule over the fixed field

Let $\xi=e^{2\pi i/33}$, $E=\mathbb Q(\xi)$, $L=E(b_0)$ of degree 120 as in the [marked descent calculation](campaign61_scroll_descent.md). The projection list
\[
                        J=(9,0,2,4,6)\pmod {11}
\]
is the LXI list translated by $-2$. In each list retain two out of three phases, with addresses $3j+11k$. Give the first family its original sign and let $\epsilon$ specify whether to transpose the second. For each of the following involutions $h$ the [new check](sixtytwo/scroll_paired.py) gives
\[
        h\cdot u_+=\epsilon\,\xi^{12}u_-,\qquad h\cdot u_-=\epsilon\,\xi^{12}u_+ .
\]
This action is the semilinear action of LXI including the factor on the period, and agrees with the actual geometric action by [the permutation proof](campaign61_scroll_descent_geometry.md). It takes the first list to the other by $(j,k)\mapsto(4-j,-k)$, reversing $J$.

| Second sign | $h$ | Omitted phases on $+$ | Omitted phases on the other list | Primitive bonus | Absolute determinant |
|---|---|---|---|---:|---:|
| Original | $(32,3)$ | $21022$ | $11021$ |23|1|
| Transpose | $(32,0)$ | $12011$ | $22012$ |23|1|

For each sign the score is maximal among all $3^5$ choices with this reflection. It is the sum of the forty [primitive pairings](campaign61_traces_paired.md#the-primitive-pairing-prices-the-omitted-phases) between omissions at distinct projected labels, including the sign change for transposition. Each determinant is computed on the twenty retained columns in the [trace-dual basis](campaign61_scroll_lattice.md#the-arithmetic-cost-of-one-missing-family). Thus either selection gives an integral basis, allowing signs.

The translated list has exactly the same relative projection labels as in [the LXI finite test](campaign61_traces_paired.md#the-remaining-relations-really-are-independent). All finite intersections away from the matched pairs and all boundary cuts retain their simultaneous interpolation rank 87 in degree seven. Their conditions remain independent after charging the extra embedded points. The previous interpolation used both coefficients divisible by $b^2$ or by $B^2$ in the transposed case, and hence already zero on the full matched intersection. With $H(D)=(3D+2)(D+1)/2$ the new upper bound on restriction rank is
\[
           10(H(D)+H(D-1))-35D-300-480-23 .
\]
Here the 300 is for ten sets of five length-three boundary cuts at the two coefficients, enforced by the same column deletions as in LXI. The 480 is forty times twelve from the unmarked part of the finite intersections. The [counts](../artifacts/campaign62/scroll_paired.json) for the corresponding regularity shifts $v$ give

| Cost | $D$ | $v$ | Kept columns | Upper bound on rank | Difference |
|---:|---:|---|---:|---:|---:|
|359|18|$(31,31,34,31,34)$|8671|8657|14|
|358|18|$(32,32,32,32,32)$|8630|8657|−27|
|358|17|$(34,35,34,34,34)$|7599|7622|−23|

Thus there are at least fourteen independent sections at 359. Both changed signs reach this price with disclosure before committing to the schedule. With the sign withheld, the average over the two signs cancels the mixed score. The [six-unit bound](campaign61_traces_paired.md#what-if-the-relative-orientation-is-hidden) still applies to the worst sign and is below the new threshold ten. The mixed contact at shift one still pays for that bit in the older decision problem. In the new setting the demand of ordinary real descent itself selects the transposed schedule. The changed $D$ and the extra points reduce the 358 deficit from 32 to 23 in these tests. This is neither a lower bound nor a search over all possible representatives.

The section kernel over $L$ is stable under $h$, because monomial support is unchanged and the actual retained surfaces are permuted. It has a nonzero vector over $L^h$. For example take a nonzero vector and add its conjugate, first multiplying by an anti-invariant scalar if this sum would vanish. The second row uses ordinary complex conjugation since $b_0$ is real. Hence one section and the unordered basis both descend over $L\cap\mathbb R$, of degree sixty. The field assertions use the indicated embedding into $\mathbb C$.

For the 359 shift $2v_1+v_0=93\not\equiv0\bmod33$, so the [coordinate correction](campaign61_traces_mixed.md#an-integral-ambient-representative-at-no-extra-degree) puts $X\cap\{x_0=x_1=0\}$ on that same section. Correct every literal surface by $-891$ times this intersection. All integral classes are now represented over $\mathbb C$. More strongly, any integral class fixed by the indicated action of $h$ has such a representative **over the fixed field**. Its unique integral coefficients in the corrected basis are equal in conjugate pairs. Descend each pair by taking its cycle sum and use the same integral ambient correction, without averaging by two.

## Why sixty is necessary for the unordered basis

Let a subgroup of $\operatorname{Gal}(L/\mathbb Q)$ preserve any basis consisting of twenty of the 132 literal lifts, unordered. The kernel of projection to $(\mathbb Z/33)^\times$ acts by sixth roots of unity on the nonzero class labels, freely. Its order must divide twenty and six. Its possible involution $(1,3)$ would require including opposite classes and so is impossible. The subgroup therefore injects into $C_2\times C_{10}$.

An image of order divisible by four includes $10\bmod33$, which has [no lift of order two](campaign61_scroll_descent.md#the-order-120-action). An image of order divisible by five contains the subgroup generated by 16, whose lift of order five is unique. The [stock test](sixtytwo/scroll_paired.py) finds all $5\cdot132=660$ distinct class labels under those five automorphisms. Hence no such set can meet the stock and be preserved by this subgroup. The remaining order is at most two, proving the degree bound by Galois correspondence. A defining field outside $L$ also induces such a stabilizer upon restriction to $L$. This argument limits only the price of retaining this literal basis. [Single classes](campaign61_scroll_descent.md) can descend in degree twelve by changing the representative and the information retained.
## The tangent test on auxiliary cuts

A further attempt thickened one of the five auxiliary cuts $y_i=y_{i-2}=0$ in a single coordinate direction. Killing the corresponding first derivative by deleting columns requires discarding the surviving columns with $(\beta_i,\beta_{i-2})=(1,0)$ or $(0,1)$ according to direction. Each derivative could save at most sixty conditions, by the length-three regular cut on each of ten projections in two slots. This is an upper bound even without checking independence. The [tangent counts](../artifacts/campaign62/scroll_paired.json) give minimum costs 80, 73, 63, 57 respectively in the balanced windows with $D=17,18,19,20$. The forecast failed near the two best certificates. Even the best isolated gain at 20 cannot close that window's starting deficit of 229. This does not exclude combinations of thickenings that share deletions or a different boundary scheme.
