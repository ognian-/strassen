# LIX · Redundant products with indispensable arithmetic information

[Prediction](fiftynine/participants.md#deletion-after-polarization) · [Branch calculation](fiftynine/branches.py) · [Slopes](fiftynine/slopes.py) · [Branch data](../artifacts/campaign59/branches.json) · [Slope data](../artifacts/campaign59/slopes.json) · [Independent check](../test_composition59_slopes.py) · [Peak price](campaign59_peak.md)

Keep the [active turn basis](campaign59_cyclic.md#the-active-columns). We replace the first active product $p=uv$ using a known old reference $R=xy$. Write
\[
             P_t=(u+tx)(v+s t y)=p+tC+s t^2 R,\qquad
             C=xv+suy,\qquad s=\pm1.
\]
We explicitly check a nonzero exterior image of $C$ for the selected references and require any successive new exterior readings to be independent. The tests use the original 256 monomials. All real gains here are for a prescribed installation.

## Two inclinations, then a tree

For positive integers $m,n$,
\[
                     p=\frac{nP_m+mP_{-n}}{m+n}-s mn R.
\]
Repeat this replacement on any leaf with a new reference chosen among the original 49. Let $\beta_i$ be the product of the successive fractions going to leaf $i$, and suppose the stored product is $D_i$ times the raw leaf with positive integer $D_i$. The minimum turn multiplier is
\[
               d=2\operatorname{lcm}_i\operatorname{den}(\beta_i/D_i).
\]
Indeed each split preserves the real span and adds one independent direction in the quotient by that span. To see the independence test inductively, the new leaf pair recovers the previous leaf and the chosen reference is old. Its first member is independent of every earlier product by the exterior test. Thus all readouts are unique. On some output the coefficient of the original active column is a signed half, giving necessity. Each internal branch weight is the sum of its descendant weights, so paying for the leaves clears all integer reference corrections as well. This also proves sufficiency, which the program checks by direct elimination and substitution.

* One split at $m=n=1$ gives the [earlier four](lix_pilot/tetrahedral.md#4-a-changed-price-on-the-actual-49-product-installation). Even one split on the same address allows arbitrarily high even prices $2(m+1)$ at $n=1$. At ten nested equal splits the actual multiplier is 2,048 and the three extra sensor bills are 2,048, 1,024 and 256.
* Split with $(m,n)=(1,2)$, then bisect the heavier child. The weights become three thirds. Bisecting the lighter child gives $2/3,1/6,1/6$. Both banks cost 79 products and have two independent exterior directions. Their multipliers are **6 and 12**. The first is indistinguishable by rank from the second. Both signs of the input change give these same prices.
* On the lighter-child tree, doubling the stored first product leaves the price at 12. Doubling the stored last product raises it to 24. A stored rescaling changes a column of the lattice. Multiplying the final target acts on the whole demand instead.

## More than two slopes

Buy $D_iP_{t_i}$ on a single reference. In the quotient by $R$, recovering a multiple of $p$ amounts to reaching the horizontal axis using the columns
\[
                         (D_i,D_it_i)^T .
\]
For at least two distinct integer slopes put
\[
       h=\frac{\gcd_{i<j}|D_iD_j(t_i-t_j)|}{\gcd_i |D_i t_i|}.
\]
This is the positive horizontal step. Projecting the column lattice onto the second axis shows that its full index is the horizontal step times the vertical projection step. The numerator is that index by maximal minors. Equivalently, choose a vector reaching the vertical gcd by Bézout. Subtract its multiples from every column to get horizontal generators and take their gcd. This is how the constructive proof checks the price. With the reference paid, the actual turn multiplier is **$2h$**. Uniqueness of the old plus standard active products and independence of $C$ force the two moments. The correction at $R$ is integral once they are met.

Take $s=\pm1$ and the same reference 13 in zero-based product order. Both lists below have three slopes, common real span for a fixed sign, one exterior direction and all three initial sensor bills $(2,1,1)$.

| Purchased slopes | Turn price | Lose the first | Lose the second | Lose the last |
|---|---:|---:|---:|---:|
| $-1,1,2$ | 2 | 2 | 6 | 4 |
| $-1,1,4$ | 2 | 6 | 10 | 4 |

The first allows one free deletion at this price. On the second all three purchases are indispensable, although any two give complete real readout. A future question asking to lose the first purchase at unchanged price requires one early bit to distinguish these two. No sequence of the three pre-loss prices can supply that bit. On the two slopes $2,-3$, storage scales $(1,1),(3,1),(2,1),(2,3),(1,4)$ give respective prices $10,10,20,60,20$.

## Unbounded arity and exact deletion law

Take any length $r\ge3$ of pairwise coprime integers $\alpha_i>1$ starting with 2 and 3. Let $M=\prod\alpha_i$ and use all slopes
\[
                             t_i=1+M/\alpha_i .
\]
Each single slope is nonzero and all are distinct. Their pairwise differences have gcd one. Indeed the first difference is $M/6$ in absolute value, and for each later $i$ the difference with the first is coprime to $\alpha_i$. Thus the full bank costs two. But after losing position $i$ every remaining slope is one modulo $\alpha_i$. A horizontal combination has its first coordinate divisible by $\alpha_i$. **All $r$ products are necessary** for the best integral price. This argument assumes integer coefficients of unbounded magnitude, which we charge separately in the [peak study](campaign59_peak.md).

When the first two positions are retained, put $G$ equal to the product of the lost parameters. Divide all differences by $G$ and apply the same proof to the smaller retained list. The gcd of the differences is exactly $G$. No retained slope shares a divisor with $G$. Therefore
\[
                              d=2G .
\]
For two loss sets the product of the two prices equals the product of the prices at their union and intersection. After taking logs this is ordinary inclusion-exclusion. The price **before** logarithms still tells us exactly which of the pairwise coprime contributions survived.

On the nine labels $2,3,5,7,11,13,17,19,23$ the 128 protected deletion patterns have 128 distinct prices at heights one and three, but only 64 at height seven. The last observation uses $B_7=88$ and loses precisely the presence of the 11 contribution. At that height the missing one bit can be paid by retaining the 11 label or acquired by another measurement. Thus the same deletion law is a complete address code in one arithmetic context and a twofold identification in another. Removing the protected positions lies outside this simple proof. The actual one-loss prices on all nine addresses are $8,6,10,14,22,26,34,38,46$.
