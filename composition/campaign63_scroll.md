# One marked vector, all twenty and a singular section in every template

[Forecast](campaign63_product_forecast.md) · [Tube construction](campaign62_scroll_tube.md) · [Rows and coefficients](sixtythree/scroll.py) · [Witnesses](../artifacts/campaign63/scroll.json) · [Tests](../test_composition63_scroll.py)

The **first discrepancy at order one** in this degree range is already 34. A more demanding experiment has a sharp change at **38**. Require two terms, a genuinely active order-one cancellation and passage of every available normal-tube test for some nonzero rational vector of the prescribed exceptional summand. At 38 a rational equation works for a four-dimensional subspace while failing for the full twenty. Degrees through 37 are impossible even with complex equation coefficients in this two-term experiment. These are prices of passing observations. The [six-clock result](campaign62_scroll_binomial.md) rejects the geometric supports of all of these binomials.

The geometric test below also rejects **irreducible sections singular on the dense torus** in all three surviving templates at 34. These examples pass every available normal-tube test for the full summand.

## Holding the equation fixed while changing the vector

Write $v_t=t(19,7,13,10,28,22)\bmod 33$ in least positive residues for each unit $t$. Use the [raw marking](campaign61_orbit_arithmetic.md) $u\in K=\mathbb Q(\zeta_{33})$, with coefficients $c_t$. Within any one sorted label shape the ratios are ratios of $\sigma_t(u)$ since the last slot is fixed. For $f=x^A-x^B$ use

| Degree $k$ | $A$ | $B$ | Paired labels on $A,B$ |
|---|---|---|---|
|34–37|$(2,21,11,0,0,k-34)$|$(11,0,5,3,15,k-34)$|$(1,4),(29,32)$|
|38–50|$(21,6+k-38,0,0,0,11)$|$(0,k-38,3,15,9,11)$|$(2,17)$|

These are all the live pairs. Inside each pair the shapes agree and the relative unit is 4 or 25, each generating the same group of order five. Thus the rational kernel of first order **equals** the fixed field $K^{\langle 4\rangle}$ of dimension four, with no free coefficient choice remaining. The unmarked full twenty fails. The marking $u=1$ passes, while $u=\zeta_{33}$ fails. In particular transporting the very same input by one geometric shift already separates two histories of the same norm.

At 34–37 order two gives the row $h=(8,0,5,18,6,21-2(k-34))$. After removing a common factor it is $4c_{14}+10c_8$, with no mixed term. On the fixed field the two have ratio $R\,\sigma_{14}(u)/\sigma_8(u)$ where $R=6-\sqrt{33}$. Its absolute norm to the power $1/[K:\mathbb Q]$ is $\sqrt3$, excluding the required $5/2$. At 38 there is **no** available term at any order $2,\ldots,12$. For a direct check sum
\[
 \sum_l\left\lfloor \frac{sA_l+(n-s)B_l+(v_t)_l}{33}\right\rfloor,\qquad
 0\le s\le n.
\]
Every such sum reaches at least $n$, while the budget is $n-1$. Increasing degree as in the table cannot remove this obstruction to a reading. The upper endpoint 50 keeps the first row live. The independent test checks all these integer inequalities and also the old positive [degree-51 transpose pair](campaign61_single.md), where both opposite classes have actual support.

## Why 38 is sharp under the stated two-term rule

Normalize to $f=\lambda x^A+x^B$ with $\lambda\ne0$. At degree 37 a certificate begins with a live pair $A+v_i=B+v_j\le32\mathbf1$, so $\lambda=-c_j/c_i$. Enumerate the target as $\max(v_i,v_j)+d$ with $d$ any nonnegative tuple of the required sum. We may swap the two labels and rotate the first five slots, multiplying unit labels by 16. The obstructions below are invariant under these transformations, including variation of the rational vector. Counts include duplicates from different initial rows.

* There are **76,768** such starts modulo these choices. Requiring a mate at every order-one contribution leaves **3,245**. Given a term on $A$ with label $t$ the only possible partner label on $B$ is $t+j-i$ modulo 33 and must be a unit. The converse follows by congruence, the bound 32 on the live sum and equality of total degrees.
* Requiring equal norms of the forced ratios leaves **675** starts. Write $p_t=1$ for squares mod eleven and zero otherwise. Up to one common factor, the sixth power of the geometric mean of the absolute conjugates of $c_t$ is $3^{3p_t}11^{[t\equiv2\bmod3]}$. Indeed [formula (3)](campaign61_orbit_arithmetic.md) uses $R$ or $3/R$, both of geometric norm $\sqrt3$. The grade factor $b^2/3=R\sqrt[3]{11}/\sqrt{33}$ has geometric norm $11^{-1/6}$. The marking contributes the same norm everywhere. One may discard the common transcendental factor before using the norm.

For a higher power use each row of
\[
 r=sA+(n-s)B+v_t,\qquad
 h=32\mathbf1-r+33J,\qquad |J|=n-1,\qquad
 m=\binom ns\prod_l\prod_{a=1}^{J_l}(33a-(v_t)_l).
\]
Its term is $m\lambda^s c_t$ up to one nonzero row factor by [pole reduction](campaign61_meridian_higher.md#one-pole-convention-for-all-the-tests). We choose $J=\lfloor r/33\rfloor$ componentwise and put any nonnegative remaining budget on axis zero. This sees a complete equation at each chosen $h$. Indeed for fixed $h$ all contributors have the same residues $r\bmod33$, hence the same total floor and the same slack placement.

Use every marked first row to replace $\lambda c_t$ by $-c_{t+j-i}$ where applicable. Collect equal terms. A single term is impossible. For two remaining terms compare, after clearing the power of $c_i$, the integers
\[
 m^6 3^{3(p_t+s p_j+(n-s)p_i)}
 11^{[t\equiv2]+s[j\equiv2]+(n-s)[i\equiv2]},
\]
where the bracket tests are modulo three and $m$ includes any collected signs and multiplicities. Among 675 starts this rejects 666 by order two and two more by orders three and five. In particular **58** of the order-two rejections use a three-entry row reduced to two terms with the earlier coefficient law.

### The last seven

At a place over three normalize $v(3)=2$. The [two conjugate slopes](campaign61_orbit_arithmetic.md#the-valuation-rule) are $b=1+a_+-a_-$ and $2-b$, where $a_\pm$ are the valuations of $u$ at the two primes. Here the letter $b$ denotes a slope only. The extra grade factor has valuation zero. Thus in a fixed row the valuation up to a common constant is
\[
                      2v_3(m)+b(p_t+s(p_j-p_i)).
\]
One slope is at most one, the other at least one. The [seven recorded rows](../artifacts/campaign63/scroll.json) give these lists in the indicated initial marking. Each has a unique minimum on the entire indicated half-line.

| Initial $(i,j)$ | Count | Order | Valuations | Place |
|---|---:|---:|---|---|
|1,4|2|3|$b,2,2+b$|$b\le1$|
|1,8|1|5|$-b,-2b,-3b,-5b$|$b\ge1$|
|1,16|1|3|$0,2,2,b$|$b\ge1$|
|2,8|2|3|$2+b,2,b$|$b\le1$|
|2,29|1|3|$2,2+b,0$|$b\ge1$|

Every shorter candidate with a live first row could be multiplied by a monomial to degree 37 retaining that row. The total slack of a first row at degree $k$ is $93-k$, enough to place $37-k$ units. Multiplication preserves the higher tests by transferring the added powers into their test multipliers. This proves sharpness. The assumption of a live first-order contribution is essential to this proof. No classification of arbitrary two-term equations beginning at higher orders, or of weighted equations with more terms, follows from it.

## Singular members in the three common templates

The [independent sets of the five-cycle](campaign62_scroll_tube.md#exact-answer-for-all-the-tube-equations-at-degree-34) have three types up to rotation. Use $I=\varnothing,\{0\},\{0,2\}$ respectively. Here is a uniform geometric exclusion, including singular sections with **no dependence on discarding a component**. It persists at every degree $34\le k\le50$ with the corresponding higher powers. Write $d=k-33$ and take
\[
 p=(16,-16,16,16,-(2\cdot16^{33}+1)^{1/33},1),
 \quad B=\sum_{i\in I}x_i^{32}x_{i-1}^{k-32}
\]
with indices modulo five using the positive real 33rd root. Set $\epsilon=16^{-2k}$ and
\[
 f=x_5^k+\sum_{j<5}a_jx_j^k+\epsilon B,\qquad
 a_j=p_j^{-d}-\epsilon\frac{\partial_jB(p)}{k p_j^{k-1}} .
\]
Then $p\in X$ and $\nabla f(p)=(k/33)\nabla F(p)$, so Euler's formula gives $f(p)=0$. These singular points lie in the dense torus. All available common tube tests pass by the disjoint pair floors at 34. Increasing any exponent in the product cannot decrease that floor sum.

For completeness the sections are irreducible and reduced on $X$. Since the pairs are disjoint and $16\le |p_j|<32$ for $j<5$, the correction to each $a_j$ has size at most $2^{k-1}\epsilon$. In particular $2\epsilon<|a_j|<1/15$. The homogeneous gradient $\nabla f$ has no nonzero common zero. At a coordinate of greatest modulus its diagonal derivative has magnitude greater than the possible derivative of the unique cross term there. For a singular point on $X$ the proportionality multiplier of the two gradients is therefore nonzero. Rescale the coordinates to set it to $k/33$, possible since $d>0$. The six affine equations $\partial_i f=kx_i^{32}$ have no solutions at infinity by the homogeneous gradient argument, so their solution scheme is finite by projectivity. The divisor has only isolated singularities. A multiple component or a pair of components would give a positive-dimensional singular locus, since any two projective threefold components in $\mathbb P^5$ intersect in dimension at least one.

On every diagonal translate of the [signed Pham simplex](campaign61_orbit_arithmetic.md#what-is-measured), $|x_5|=1$ and $|x_j|\le1$ for $j<5$. Hence $|f|\ge1-5/15-2\epsilon>0$. These closed cycles avoid the divisor and span primitive homology. In particular **no nonzero primitive class can be supported there**. This last test applies whenever a single coordinate power dominates the sum of all other absolute coefficients in some homogeneous representative. It is an obstruction independent of which class is announced.

In reverse a genuine support of a fixed primitive class must intersect every one of these translated closed cycles having nonzero reading. A common support for the twenty must intersect them all, since each has a nonzero character evaluation. The angular intervention uses actual closed chains. Meeting a few phase points is not a sufficient positive test. I do not have a geometric exclusion for every special singular member of the three patterns, or a new supporting section below 51.

## Related geometric experiments

* [Rational eighteen](campaign63_product.md) and [the degree-ten grid](campaign63_product_grid.md) allow mixed Hodge witnesses. The field acts on the shared coefficients there. Here it controls the nonvanishing of a specific weighted row and the price of reading the same row for a larger space.
* [Shared deletions at 358](campaign63_scroll_thick.md) keep a fixed list of literal surfaces. [The omission at 395](campaign63_scroll_modes.md) also fixes representatives. A three-frequency comparison requires one common restriction, a stronger requirement than independent realizations of all pairs.

The five producers use the same command with NAME equal to `product`, `product_grid`, `scroll`, `scroll_thick` or `scroll_modes`. Use single-threaded BLAS as in the paired runs.

~~~sh
python -B -m composition.sixtythree.NAME --out /tmp/NAME.json
cmp /tmp/NAME.json artifacts/campaign63/NAME.json
python -B -m unittest -v test_composition63_scroll test_composition63_product
~~~

## Research omissions and constraints

### Policy restrictions

None affecting this study.

### Interrupted investigations

The first broad search for unmatched binomial rows was stopped to limit processor use. The two-term proof above replaces it by the degree-37 calculation with exact arithmetic, including the seven higher valuation checks. The receipts use the completed method.

### Mathematical obstacles

Five degree-ten hyperplanes and full affine dimension remain open. The rational threshold is at least 19. There is no proof that an arbitrary proposed higher-degree detector has a geometric lift. At degree 34 the explicit singular exclusions cover examples in every common template. Other singular members and the actual pure one-class price in 34–50 remain open. At 395 the two-omission question no longer imposes proportionality of all modes. Try the common rank-two restriction with the two addresses declared.

### Technical limitations

The deletion bounds use only the stated five windows, coordinate jets through order five and the fixed phase and sign choices. They give no unconditional exclusion at 358. The modular rank comparisons are finite computations with exact reduction, unformalized. We did not compute general intersection ranks for arbitrary groups of frequencies.

### Scope deviations

The degree-ten simultaneous test uses the fifteen products via their inherited cancellation constraints and a rectangle identity, without classifying every higher coefficient cycle on the survivors. The stronger common condition at rational eighteen makes a complete exclusion possible. No lower bound on singular supports follows simply by transferring that rational-equation result to complex sections.
