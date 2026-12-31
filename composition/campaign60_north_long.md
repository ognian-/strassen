# The price of a single polynomial on an arbitrarily long strip

[Question and observed cuts](campaign60_north.md) · [Decision prices and the four digits](campaign60_north_strip.md) · [25-ring certificates](sixty/north_long.py) · [Scale checks](sixty/north_scale.py) · [Period and depth evidence](../artifacts/campaign60/north_scale.json)

## The advice rate

Use [the physical nodes](campaign59_renewals.md#a-third-physical-ring-and-the-north-request) at every radius $r=5,\ldots,R$. There are $m=R-4$ rings. Each cut $c_r$ is independently in $\{0,1,2,3,4\}$. Site $i$ has the pair

$$
 x_{ri}=1+4r^2+r(a_i+8[i<c_r]),\qquad
 y_{ri}=r^3[i=2],\qquad a=(-3,-1,0,1,3).
$$

A request names sites, with the **same indices** at every cut. It is eligible if for each physical cut vector there exists an integer polynomial fitting it modulo $5^p$. The sender knows the cuts alone and names a message. Given a message and an eligible request the receiver must supply a **single** polynomial fitting that request at every vector assigned the message. There is no degree cap. Write $L_p(R)$ for the minimum number of messages.

For $1\le p\le3$, one message always suffices. For $p\ge4$ let

$$
 U=\#\{r:r\equiv2,4\pmod5\},\qquad
 A_p=\#\{r:1\le v_5(r)\le p-2\}.
$$

For $j=1,2,3,4$ let $m_j$ count radii $r=5u$ with $u\equiv j\pmod{25}$. Then

$$
 2^U5^{A_p}\prod_{j=1}^4\big(1-(2/5)^{m_j}\big)
 \ \le\ L_p(R)\ \le\ 2^U5^{A_p}.
$$

The relative error from the upper count tends to zero exponentially in strip length, uniformly in $p\ge4$. Hence at fixed $p\ge4$ the fixed-width bits per ring converge to

$$
 \boxed{\frac25+\left(\frac15-5^{1-p}\right)\log_2 5}.
$$

The threshold in precision has a geometric explanation. At valuation $k\ge2$ an entire ring may have zero ordinates for many digits. It can still force five different labels as soon as the precision reaches $k+2$. One digit below, the derivative forced by a single active observation absorbs the motion of the cut.

### Which cuts can be erased?

All fitting can be done separately in the residue classes modulo five. The integral polynomials $1-(x-a)^{4·5^{p-1}}$ are residue indicators modulo $5^p$ by the unit group order and the power on multiples of five. We can combine the separate fits pointwise. Call a radius a unit if $5\nmid r$.

Within a unit ring, equality of residues is equality of $a_i+8[i<c_r]$ modulo five. The pairs of site and shift flag at each such offset are

| Offset | Possible occurrences | Jointly attainable within this ring? |
|---:|---|---|
| 0 | $(0,1),(2,0)$ | Yes |
| 1 | $(3,0)$ | Yes |
| 2 | $(0,0),(1,1)$ | No |
| 3 | $(2,1),(4,0)$ | Yes |
| 4 | $(1,0),(3,1)$ | No |

A requested unit marker at site 2 precludes every zero or multiple-of-five ordinate in that residue, even after the union of variants. Otherwise they would coexist at some physical cut and disagree already modulo five. Within its own ring the table proves co-occurrence, and different rings have independent cuts. A given residue contains at most one variant of each unit marker. Therefore all markers there can be realized together at an actual cut and fitted by eligibility.

Other residues require only zero except possibly residue 1, which contains all nodes of radii divisible by five. At $p\le3$ those ordinates are also zero. This proves the first assertion.

For $p\ge4$ retain every cut at radii contributing to $A_p$. At units contributing to $U$ record just whether $c_r\le1$ or $c_r\ge2$. The offset of residue 1 is $r\bmod5$ at unit rings. Both impossible pairs in the table are separated by this one split. Thus in residue 1 the union of all requested unit zeros under each message is simultaneously realizable. Choose those unit cuts, the named complete cuts, and arbitrary cuts on multiples of $5^{p-1}$. A polynomial fit exists for this physical setting.

Suppose the latter deep radii are requested. Their nodes satisfy $X\equiv1\pmod{5^{p-1}}$ and their ordinates vanish modulo $5^p$. If the whole residue has zero values, use zero. Otherwise some marker $r$ in this residue has $q=v_5(r)\ge1$ with $3q<p$. Its argument $D$ has $v_5(D-1)$ equal to $2q$ before the shift and $q$ after. Both are below $p-1$. The divided difference of the chosen fit between $D$ and $X$ vanishes modulo five since $v_5(D-X)\le2q<3q$. For an integer polynomial that divided difference reduces to $f'(1)$ modulo five. Moving $X$ by any multiple of $5^{p-1}$ now leaves its value unchanged modulo $5^p$ by expansion at $X$. This covers all forgotten variants at once and proves the upper bound.

### Forcing whole cuts with eligible requests

First let $r=5u$ with $5\nmid u$. Any two distinct cuts $c<c'$ force distinct labels. When $c\le2$ use sites $0,1,2$. When $c=3$ use $2,3,4$. At every actual cut the product of the distances from the marker to the two zeros has valuation at most three. A multiple of the product of the two zero factors therefore fits all three values at any precision, by solving for its coefficient modulo $5^p$.

The two settings together already fail modulo 625. For the original radius five the [certificate](sixty/north_long.py) checks all ten cut pairs by Newton interpolation. This is a fixed finite proof for any such $r$. The affine transformation $Z\mapsto1+4r^2+u(Z-101)$ of the radius-five arguments has unit slope modulo 625 and the target scales by the unit $u^3$. Substitution and multiplication by its inverse would give a fit at radius five.

For the product lower bound restrict attention to cuts in which each of the four classes counted by $m_j$ contains at least one unshifted marker, meaning $c_{5u}\le2$. Keep all five choices on every counted multiple of five subject to that restriction, and cuts 0 or 4 at each counted unit. Fix every other cut. If two vectors differ on any valuation-one ring the preceding test separates them. Henceforth their valuation-one coordinates are identical.

Now consider a difference on a ring $r$ with $2\le k=v_5(r)\le p-2$. Some site moves between arguments $X,X'$ with $v_5(X-X')=k$ and constant ordinate $y$. Take one unshifted marker of radius $5u$ in each of the four retained classes. Their arguments $D=1+100u^2$ are pairwise distinct modulo 625 since $1,4,9,16$ are distinct modulo 25. Choose one avoiding $X,X'$ modulo 625. At either placement of that marker its distance to either node has valuation at most three. In the shifted placement it has valuation one. The ordinate difference has valuation three. Thus the two-site request admits a linear polynomial at every cut.

A joint polynomial is impossible. Indeed $v_5(D-X),v_5(D-X')\ge2$ for the unshifted marker. Division by monic factors gives
$$
 f(Z)=f(X)+a(Z-X)+(Z-X)(Z-X')g(Z)
$$
over the integers. Since $f(X')\equiv f(X)$, $5^{p-k}$ divides $a$. Evaluation at $D$ forces $f(D)-f(X)\equiv0\pmod{625}$, contrary to its valuation three. This also proves the local threshold $k+2$.

### Forcing the unit splits

For a difference between cuts 0 and 4 at a counted unit $r$, take sites $0,1$ if $r\equiv2$ and $1,3$ if $r\equiv4$. Let $Z,W$ be the unshifted first and shifted second arguments. They cannot coexist and are the only two variants in residue 1 of these sites. Their reduced residues $z=(Z-1)/5$ and $w=(W-1)/5$ differ modulo five because $W-Z=10r$.

Use one of our unshifted markers and one helper zero. Choose the marker class $u$ so that $3u\not\equiv z,w\pmod5$. If one of $z,w$ is zero modulo five, with corresponding argument $J$, also require $4u^2\not\equiv (J-1)/25\pmod5$. Such a choice exists among the four classes. The first test then excludes only one, the second at most two.

* If $z,w$ are both nonzero, take site 4 of radius 25 for the helper. Its argument is 2576 and $(2576-1)/25\equiv3\pmod5$, different from either possible $4u^2$.
* Otherwise take site 4 of the marker ring. Its reduced residue is $3u$.

In both cases the three zeros together have distinct reduced residues. Their distances to the unshifted marker have valuations $2,1,1$ in some order. At a physical cut at most one of $Z,W$ occurs, so the distance product to the three physical zeros has valuation at most three. This remains true if the marker shifts. The helper is then at distance of valuation one in the first case or two in the second, and any present $Z$ or $W$ has distance of valuation one. Hence a multiple of the three zero factors always fits.

For the joint request divide by the monic product of the three factors at the helper, $Z,W$. The remainder has degree at most two. Upon substituting $x=1+5t$, its values at three points with distinct residues of $t$ vanish modulo 625. The Vandermonde determinant is a unit. The remainder therefore vanishes throughout the residue, while the product at the unshifted marker has valuation four. The ordinate has valuation three, a contradiction.

All lower witnesses work regardless of unrelated cut differences. Counting the restricted cut vectors gives exactly the stated lower bound. The [scale panel](sixty/north_scale.py) checks all 50 relevant unit classes modulo 125, all 20 valuation-two classes modulo 625 at each of four moving sites, and the change of precision at valuations $3,4,5,8,16,32$ on four unit multiples each. It verifies both the merger one digit earlier and the obstruction, and checks individual eligibility at still higher precision. A small transfer already works at radius seven. Sites 0 and 1 there, together with sites 2 and 4 of radius five, are eligible at all precisions, yet cuts 0 and 4 on seven require distinct labels even if the radius-five cut is already known. The latter stronger statement for this particular pair is checked directly in the [25-ring panel](sixty/north_long.py). Thus the first two, three and four rings need respectively 5, 10 and 10 labels from precision four onward. One ring already needs five.

## The exact 25-ring answer at four digits

On $5\le r\le29$ let the four active radii be $5,10,15,20$. Radius 25 is inactive. The upper count above is $5^5·2^{10}$. Exactly $2^4·2^{10}$ can be saved, giving

$$
 \boxed{L_4(29)=(5^5-16)2^{10}=3,183,616}.
$$

This costs 22 fixed-width bits. The [finite checks](../artifacts/campaign60/north.json) in `long` give the following refinement of the lower witnesses, without restricting any active cuts.

1. For each of the ten unit splits there is a request with one active marker, one helper zero and the two incompatible unit zero variants. The verifier enumerates **all** physical placements of the requested rings. Every actual placement fits. The union of the two unit zeros with the marker and helper at any actual placement fails. Keep cuts 0 and 4 on these ten units. Distinct choices require distinct labels, independently of everything else.
2. With any active marker unshifted, distinct cuts at 25 require distinct labels. For each changed site the same two-node test as above works with **any** of those unshifted markers. The verifier checks all four moving sites and all active radii.
3. When all four markers have shifted, any difference at 25 moving site 0, 1 or 2 is forced by adding sites 2 and 4 of radius ten. The verifier checks all 25 cut pairs on those two rings. This leaves only the possible merger of cuts 3 and 4 at 25.

To prove this remaining merger, take the upper construction and group those two cuts at 25 only when all active markers have shifted. It suffices to check a request containing site 3 there. The arguments 2526 and 2726 both have reduced residue $t=(x-1)/5\equiv0\pmod5$. Under the active shifts all nonzero ordinates in residue 1 occur at distinct nonzero reduced residues $3u$ for $r=5u$.

**No zero can occupy such a marker's reduced residue** in a universally eligible request containing that site of radius 25. Suppose one does. Return the marker alone to its unshifted argument $D=1+100u^2$. The competing zero can be kept. If from the marker's own ring, it can only be the fixed site 4. Choose the cut at 25 so its site 3 argument $X$ equals $D$ modulo 125. This is possible since $4u^2$ is 1 or 4 modulo five. The competing zero $Z$ differs from $X$ by valuation one. Dividing by $(x-X)(x-Z)$ leaves a linear remainder whose slope vanishes modulo 125 because both values are zero modulo 625. Evaluation at $D$ kills that remainder modulo 625, and the product has valuation at least $3+1=4$. This contradicts the marker value.

Consequently the targets agree within every reduced class. On at most four reduced classes interpolate the values divided by 125 modulo five by a cubic in $t$. Multiplication by 125 gives an integral polynomial in $x$. For five classes take an existing fit before merging the last two variants. Modulo 625 it has the form
$$
 f(1+5t)=b_0+5b_1t+25b_2t^2+125b_3t^3.
$$
Since all ordinates are divisible by 125, three distinct reduced classes force the first three coefficients in this display, including their powers of five, to be divisible by 125. Thus the value modulo 625 depends only on the reduced residue. It is unchanged at the other variant too. This proves sufficiency and the exact count.

## Back to the observer

The rate is controlled by how close one marker is to a **moving zero**, even when the latter's own ordinate stays fixed. On the [radial seam](campaign60_north.md#every-gap-can-force-a-cut), a future word can likewise remain individually possible for every seam while requiring a different witness in each neighboring class. The certificates differ. There the old path is cut by disjoint windows. Here three distinct reduced zeros force a low-degree remainder to vanish. A useful next test is to charge the degree of the polynomial that attains the upper advice rate. In reverse, require the radial observer to retain a bounded set of actual starting trajectories and price how many labels that stronger realization needs.

For the additional scale checks run `python -B -m composition.sixty.north_scale --out north_scale.json`. The finite 25-ring checks use [the main entry point](sixty/north.py). The [joint report](campaign60_north.md#research-omissions-and-constraints) records limits and deferrals.
