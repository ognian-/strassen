# A change of address in the highest interpolation degree

[Question](campaign60_north.md) · [Receiver prices](campaign60_north_strip.md) · [Nodes and advice](campaign60_north_long.md) · [Constructive verifier](sixty/north_height.py) · [Witnesses](../artifacts/campaign60/north_height.json) · [Exact all-precision extension](campaign60_north_drop.md)

Keep the same requests, cuts and integer polynomials. Let $D_E(p)$ be the largest least degree needed at **any one physical cut** of a request that fits separately at every cut. Let $D_J(p)$ be the largest least degree of a **single polynomial** on any request admitting one across all cuts. Take each maximum over arbitrary finite strip lengths starting at radius five. A shorter strip can always be extended by leaving all new sites unrequested.

For $p\ge1$ put
$$
 N_p=\min\{n: v_5(n!)\ge p\}=5K .
$$
The falling factorial $x(x-1)\cdots(x-N_p+1)$ vanishes modulo $5^p$ at every integer. Monic division bounds both degrees by $N_p-1$.

**The first construction below comes within two degrees of this ceiling at every precision.** The [refined count](campaign60_north_drop.md) determines both maxima exactly and exhibits the first genuine loss at precision 23. Both attain it through $p=16$ and on an infinite subsequence. The number of messages for a [shared witness](campaign60_north_long.md) can still grow exponentially with strip length at fixed precision. A uniform degree bound does not imply a uniform price for knowing which coefficients are needed.

## Exactly when the ceiling first appears

The first five digits admit an exact onset calculation. Count **rings**, starting at radius five. The qualifying request and even the attaining cut may differ between the two contracts.

| $p$ | Degree ceiling | First length for a common polynomial | First length for a physical cut | Common with a unit marker required | Physical with a unit marker required |
|---:|---:|---:|---:|---:|---:|
| 1 | 4 | 2 | 7 | 2 | 7 |
| 2 | 9 | 7 | 17 | 7 | 17 |
| 3 | 14 | 12 | 27 | 12 | 27 |
| 4 | 19 | **9** | **10** | 17 | 37 |
| 5 | 24 | 22 | 47 | 22 | 47 |

At precision four a marker of valuation one first has a visible ordinate. It shortens the onset in the physical experiment by **27 rings**. At the next precision this mechanism stops attaining the ceiling.

### Necessary support and the unit cases

For $1\le p\le5$ the ceiling is $5p-1$. Each residue modulo five must see at least $p$ distinct classes modulo 25 if the ceiling is attained. Otherwise build a monic vanishing polynomial with $p-1$ factors in the deficient residue and $p$ in each of the others. In the deficient residue take a root in each occupied class modulo 25 and fill any extra places with arbitrary representatives. Each required argument thus gains the missing power of five from a factor with the correct class modulo 25. For $p=1$ the deficient residue is empty. Division by this polynomial of degree $5p-1$ lowers the ceiling.

If the request includes a unit marker, its two possible residues can be occupied only by unit markers from the same radius class modulo five. Indeed by [co-occurrence](campaign60_north_long.md#which-cuts-can-be-erased) all other values there must agree modulo five and cubing permutes the four units. A unit ring of this class supplies a single point at a physical cut or two points, one per residue, in the union. At least $2p$ such rings are needed physically and $p$ jointly. The earliest possible class is $r\equiv1$, giving the stated lengths $10p-3$ and $5p-3$.

The lower bounds are attained. Write $r_j(a)=5j+a$ for $j\ge1$. For the common case take sites 1, 2 and 3 of $r_j(1)$ for $j\le p$, site 0 of $r_j(2)$ for $j<p$, and site 4 of radius nine when $p>1$. For the physical case take the first chart below at $K=p$. All entries of the finite table were tested by actual Newton elimination, verifying also the whole union on each physical witness. Through three digits a nonzero ordinate requires a unit marker.

### The nonunit exception

Without unit markers all nonzero ordinates are in residue 1. When there are at least three distinct classes of $t=(x-1)/5$ modulo five there, all values modulo 625 depend only on $t\bmod5$. Indeed the first three coefficients in $f(1+5t)$ are divisible by 125 by the three-point Vandermonde test. Consequently $f(1+5t)/125$ reduces to a cubic in $t$ modulo five.

At the fourth digit and up to eight rings, zeros in residue 2 have only the classes $2,7,12,22$ modulo 25. A common fit at the ceiling would need 7, which occurs only at shifted site 0 of radius seven. Its other placement is 176, giving $t=0\bmod5$. Every possible nonzero marker in these rings has the unshifted placement at the same reduced class. This contradicts the preceding test. At nine rings a joint witness uses sites 1 and 2 of radius five and all zero sites of unit rings whose variants both avoid residue 1. Its least degree is 19.

For a **physical** cut through nine rings, the four available zero classes in residue 0 are $0,10,15,20$ modulo 25 and those in residue 3 are $8,13,18,23$. Both 20 and 23 require site 0 at radius nine at opposite cuts. At ten rings the following witness has exactly twenty sites.

| Radius | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 |
|---|---|---|---|---|---|---|---|---|---|
| Cut | 1 | 2 | 0 | 0 | 4 | 2 | 4 | 4 | 1 |
| Sites | 014 | 0134 | 013 | 04 | 23 | 1 | 13 | 03 | 0 |

Its least degree is 19. Only the placements on radii 7, 10 and 12 can affect residue 1. All 125 such cut triples admit fits. All other residues have zero targets, completing the universal test. The evidence records the complete lists used in the three short-strip exclusions.

At the fifth digit, without unit markers, all five reduced classes of residue 1 would be needed. Only radii $5u$ with $u$ a unit can have nonzero targets. Each unshifted marker there is in reduced class 0, each shifted one in $3u$. A shifted marker must have the **same** value modulo 625 as the existing occupant of class 0. For a common polynomial both variants are already present. For the physical experiment move its cut to 2. At most two sites change, the marker and possibly site 3 whose former reduced class was $4u$. The old class-0 occupant is retained and at least three classes survive. Apply the three-point test to that eligible cut.

It follows that the nonzero values divided by 125 all agree modulo five, so their $u$ agree by cubing. They occupy just one or two of the five reduced classes. The sum of those five readings modulo five is therefore nonzero. But a cubic over $\mathbb F_5$ sums to zero over the field. This rules out the fifth-digit exception.

## Two unit charts and where they fail

The following two physical constructions use $K=N_p/5$.

* On chart 1 use site 2 of $r_j(1)$, $1\le j\le2K$, unshifted for the first half and shifted for the second half. For $1\le j\le K$ add sites 1 and 3 of $r_j(1)$ unshifted and site 0 of $r_j(2)$ shifted.
* On chart 3 use site 2 of $r_j(3)$ with the same range and split. For $1\le j\le K$ add site 4 of $r_j(1)$, site 3 of $r_j(2)$ unshifted and site 0 of $r_j(4)$ shifted.

These charts fit jointly at every precision. In each, the two marker placements occupy separate residues. The maps $r\mapsto1+4r^2$ and $r\mapsto1+4r^2+8r$ have unit derivatives in the indicated radius class. Around a representative, substitution determines the coefficients of their inverse series successively by division by the derivative. The coefficients are integral at five. Truncating at order $p$ on the residue class, cubing and reducing coefficients modulo $5^p$ gives the target by integer polynomials. All zero sites in the chart avoid those two residues under both placements. Combine the fits by the residue projectors.

The verifier computes the least degrees on both the physical list and its union of variants. The two degrees agree for each of these charts through precision fifteen. Chart 1 attains the ceiling except at $p=7,10,13$, where chart 3 gives respectively $29,44,53$. The ceiling at 13 is 54, and **both** charts miss by one. This is a failure of these constructions. The next one recovers the missing direction.

## A marker at just one ring

Take $p\ge16$, and also the isolated case $p=13$. Set
$$
 q=\lfloor (p-1)/3\rfloor,\qquad s(h)=h-1+v_5((h-1)!)=v_5((5h-1)!).
$$
Use $h$ maximal with $s(h)\le3q$. Since $s(K)\le p-1<s(K+1)$ and each increment is at least one, $K-2\le h\le K$. Write $w=3q-s(h)$, so $0\le w\le v_5(h)$.

Use $4K+h$ target positions, given initially as integer representatives. In residue $a\ne1$ take $a+5j$ for $0\le j<K$. In residue 1 use $1+5j$ for $0\le j<h$. The position 1 is the marker. Choose a positive index $j_*$ of maximal valuation there and replace it by $j_*5^w$.

For each point $x_i$ let $D_i=\prod_{j\ne i}(x_i-x_j)$. Before the move its valuation in a list of length $l$ is bounded by $s(l)$ by the binomial coefficient identity for $j!(l-1-j)!$. At the marker the valuation is exactly $s(h)$. The move increases that to $3q$. If $w>0$ the moved point now has the same distances in valuation to every other non-marker point as the marker does. The valuations of those other points' distances to the moved point cannot increase, by maximality of $v_5(j_*)$. Thus **every** $v_5(D_i)<p$ and the marker achieves $3q$.

### Realizing the positions on the physical strip

The marker is site 2 at radius $5^q$. Its two abscissae are congruent to 1 modulo $5^q$ and its ordinate is $5^{3q}$. Let $B$ be the largest valuation of a difference between two representative positions. Then
$$
 B\le1+\lfloor\log_5 K\rfloor+w,\qquad q-B\ge p-3q.
$$
For $q=4$ we use only $p=13$, $h=11,w=0$. At $q=5,6,7$ one has $h=14,16,19$, respectively, all with $w=0$. For $q\ge8$ use $K\le p\le3q+3$ and $1+2\lfloor\log_5(3q+3)\rfloor\le q-3$. The latter holds directly at eight and even without rounding from nine onward.

Lift each other position to an actual zero site agreeing modulo $5^{B+1}$. These five choices give the required residues, with nonzero derivatives in the radius.

| Position residue | Radius modulo 5 | Site | Cut |
|---:|---:|---:|---:|
| 0 | 1 | 0 | 4 |
| 1 | 1 | 3 | 0 |
| 2 | 3 | 0 | 4 |
| 3 | 1 | 4 | 0 |
| 4 | 1 | 1 | 0 |

Indeed changing the radius by $u5^j$ changes the abscissa in digit $j$ by $u$ times that derivative, so successive lifts exist. Add multiples of the modulus to avoid repeated rings. Only the intended placements in residue 1 can ever be in that residue. All valuation statements survive these lifts.

On the displayed physical cut, a polynomial of degree less than $4K+h-1$ would give $\sum_i f(x_i)/D_i=0$ by Lagrange interpolation. Each error term of size divisible by $5^p$ contributes zero modulo five since $v_5(D_i)<p$. The only nonzero prescribed term is a unit after division. This contradiction proves the lower bound.

For **joint** feasibility in residue 1 use the product of the linear factors at all the indicated zeros of that residue. Its valuation at the marker is $3q$. Multiply by a unit to fit the unshifted ordinate. Moving the marker changes every factor by a multiple of $5^q$ and its relative value by a multiple of $5^{q-B}$. The ordinate remains correct because $q-B\ge p-3q$. All other residues require only zero, so this is a common fit. This proves both lower bounds since $4K+h-1\ge N_p-3$.

### An infinite family at the ceiling

For $q=5^a$, $a\ge1$, take $p=3q+1$ and $m=12·5^{a-1}+1$. The sum of base-five digits of $m$ is five. Hence
$$
 s(m+1)=m+\frac{m-5}{4}=3q.
$$
Thus $K=h=m+1$ and both minima on this example attain $N_p-1=4p+5$. Here the base-five digit sum controls how far a witness with a **single nonzero ring** extends the degree. Only the requested nodes need to be constructed, regardless of the unrequested gap to that ring.

| Precision | Marker radius | Extra shift exponent $w$ | Witness degree on both lists | Ceiling |
|---:|---:|---:|---:|---:|
| 13 | 625 | 0 | 54 | 54 |
| 16 | 3,125 | 0 | 69 | 69 |
| 21 | 15,625 | 0 | 87 | 89 |
| 37 | 244,140,625 | 1 | 149 | 149 |
| 76 | $5^{25}$ | 0 | 309 | 309 |

The [executable](sixty/north_height.py) verifies the denominator valuations independently of the Newton degree computation. Deleting the marker, or reducing precision to $3q$, gives a zero response on every listed zero. At $p=21$ the two missing degrees concern this witness only. Both unit charts restore them. The [full test](campaign60_north_drop.md) shows where this repair fails.

## A return test for the searches

The exact onset is nonmonotone in precision although eligibility for a fixed request is monotone. The change comes from the arrival of a new source of nonzero values. Thus a search retaining only old obstructions can miss the first full-degree object. In the reverse direction, the advice calculation predicts that changing a deep zero's cut can be harmless even when its presence affects degree. At the next precision where the budget $K-h$ is positive, ask whether replacing one of the zero positions by such a movable zero closes a missing degree. Check the derivative congruence before and after the edit, and test the actual polynomial on both placements.

Reproduce with `python -B -m composition.sixty.north_height --out north_height.json`. The [main chapter](campaign60_north.md#research-omissions-and-constraints) records limits.
