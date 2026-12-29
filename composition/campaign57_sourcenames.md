# Can an unnamed scalar be as useful as a dated one?

[Question](fiftyseven/sourcenames.md) · [Planar menus](campaign56_plateaux.md) · [Calculation](fiftyseven/sourcenames.py) · [All trips](../artifacts/campaign57/sourcenames.json) · [Direct tests](../test_composition57_sourcenames.py)

Keep the planar answers fixed and subtract one known solution. In the torsion model the remaining input is any character of the residual group $P$ with values in $\mathbb Q/\mathbb Z$. The price here is the **largest list of inputs giving a report**, not the size of the list of damage scenarios. Buying two readings and retaining the name of the surviving one is an operationally different experiment from retaining one of them with no reliable name. With an ordered schedule and all other dates intact, a single blank reveals its own name. To test genuine loss of metadata, suppress that location as well.

## Price for any finite abelian group

Write $M=|P|$, $H=\langle x,y\rangle$, $d=|H|$, $a=o(x)$, $b=o(y)$. The ordered answers form the embedded dual $E$ of $H$, each with $M/d$ preimages. Indeed one can extend a character by one generator at a time by taking a root in the divisible circle. The equal-answer diagonal in $E$ has size $c=d/o(x-y)$, since it is dual to $H/\langle x-y\rangle$. Put $g=\gcd(a,b)$.

* Both names retained costs $M/d$. Losing $x$ while retaining the named $y$ costs $M/b$.
* Retaining just one value with its name missing has price
  \[
      M/a+M/b-\mathbf1_{c=g}\,M/d.
  \]
  The two individual response groups intersect in the cyclic group of order $g$. Their lists at a common response overlap in $M/d$ originals if the response belongs to the diagonal, and are disjoint otherwise. Zero is worst exactly when $c=g$. If $c<g$, the response $1/g$ beats zero. No response supported on just one side can do better.
* Both values unordered cost $(1+\mathbf1_{|E\cap\tau E|>c})M/d$ for the swap $\tau$. The two assignments yield disjoint lists exactly when both are possible and the coordinates differ.

To compute the tests let $t$ solve $(d/a)y=tx$. The relation lattice of the pair has basis $(a,0),(-t,d/a)$ by index. The diagonal has size $\gcd(a,d/a-t)$. The swap intersection is the character group annihilating the sum of the lattice and its coordinate swap. Its size is the gcd of their combined two-row minors. Thus the abstract subgroup size alone does not price loss of the name.

## The actual signs at first exposure

The census uses every pair on the widest previously priced menu at each size. Keep the same open and closed words. Each row of `source` has two one-based class names, a Smith profile index, two price indices for like and opposite sign, then both itineraries' dated first exposures with the relative sign bit. The two orientations together determine both possible price profiles, since negating both readings preserves all list sizes. `prices` holds the ordered price, price retaining the second or first alone, zero list and maximum list for one unnamed scalar, unordered price, diagonal size and swap-intersection size. Smith coordinates in `rows` are reduced modulo the displayed factors.

| Sites | Pairs | Zero beaten after sign normalization | Zero beaten on the open trip | On the closed trip | Unordered price doubles on the open trip |
|---:|---:|---:|---:|---:|---:|
|10|28|23|22|22|28|
|12|10|1|1|1|9|
|14|1,596|1,158|1,143|1,143|1,596|

Every pair here costs more for an unnamed scalar than for the worse named loss. At fourteen sites the two trips differ in relative sign on 13 pairs. Equality of the aggregate counts does not certify agreement of dated signs.

At twelve sites classes 3 and 4 are $(0,-1),(0,2)$ in the chosen coordinates modulo 12. Both named cost 12. One unnamed costs 36 against 24 at zero. Keeping the two unordered costs 12 on both physical trips. Changing just the second sign would raise this last price to 24. At binary precision one, two the maximum for one unnamed scalar is 4, 12 and the zero list is 4, 8. The failure first appears at the second step. In contrast on the two generators 1 and 2, the successive unnamed prices 3 and 7 are already attained at zero. Direct enumeration covers both relative signs for all ten pairs at both precisions and over the full group.

For each residual quotient $R$ and displayed prime the archive gives the sequence $q_j=|R/p^jR|=|R[p^j]|$ from level zero through stabilization. In cyclic coordinates use reduction and multiplication by $p$ for the down and up maps on ordinary quotients, multiplication by $p$ and inclusion on torsion. The two recorded image sizes across the step are $q_j,q_{j+1}/q_1$, reversed on torsion. Retain the actual cyclic factors and the marked rows if a decision depends on position.

## One final answer remains named

Suppose $f$ is still known, and an earlier value came from $g$ or $t$. Write $a,b,c$ now for the orders of $\langle f,g\rangle,\langle f,t\rangle,\langle f,g,t\rangle$. Let $B$ be the intersection size of the first two ordered response groups in the same pair of output coordinates. Its subgroup of simultaneous responses has size $c/o(g-t)$. The zero list has size $M/a+M/b-M/c$. Add $M/c$ for the worst list exactly when the subgroup is proper in the intersection. This extends the two-scalar result to a comparison conditional on an extra reading.

Two examples per size use distinct earlier classes on actual open trips. On `ghaba` at twelve slots (letters from zero) keep the last $+2$ and let the earlier class be $-1$ or $-4$. In the displayed coordinates $(u,v)$, the last answer is $-u$, and the two earlier possibilities are $-u+v$ and $-2v$ in twelfths. At $(0,0)$ the two possibilities give two originals together. At report $(0,2)$ the possible $v$ are $2,5,11$. The price rises to three, exactly as the intersection $72$ versus simultaneous size $12$ predicts. The second trip `cdabci` has the same prices. At ten and fourteen slots both sampled runs attain the maximum at zero. These examples condition on the final answer and deliberately release just one earlier value. They do not model deleting an identifiable timestamp from a full transcript.

The common mechanism with the [exceptional four-clock report](campaign57_twoholes.md) is loss of overlap among compatible original lists. The legal sets and the erasure operations differ, so the exceptional clock size is not a prediction of these planar counts.
