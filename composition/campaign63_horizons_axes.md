# LXIII · Three missing switches, a plane of surviving directions

[Predictions](campaign63_horizons_predictions.md) · [Earlier contraction](campaign62_horizons.md#how-far-does-contraction-go-without-the-old-threshold) · [Programs](sixtythree/horizons_axes.py) · [Checks](../artifacts/campaign63/horizons_axes.json)

Use the same supplied anonymous additive axes. In a connected signed bipartite minor delete all unusable edges as before. Let the cycle dimension be $b=m+3$ and suppose one matching has $m$ disjoint alternating cycle switches. All signs are allowed. We obtain the following implication for **odd** primes $p$ dividing the nonzero determinant.

* At ten and eleven cycles a signed straight program at budget $b$ always marks that axis. There is **no size threshold** for these two budgets.
* For every $b\ge12$ this holds for $p>7\cdot2^{b-5}$. This includes the upper quarter of the preceding open dyadic interval. For any size at most four nonzero exterior contributions including the base also suffice.

There is a new obstruction in this experiment. At eleven the five supplied primes
\[
                      461,463,467,491,499
\]
cannot be marked by signed programs of length eleven. None can divide such a minor with eight disjoint switches. Whether less packed matchings can mark them at this budget is a separate question.

## The incidence bound before taking absolute values

If $m+1$ disjoint switches are available use the [two-missing proof](campaign62_horizons.md#how-far-does-contraction-go-without-the-old-threshold). Assume otherwise. Contract each chosen alternating cycle and each remaining fixed pair to a piece. The exterior binary cycle space has dimension three by contraction. Every matching projects to an even selection there. At a fixed piece touched by this selection both endpoints must be matched externally. At a switch the deletion of all externally matched vertices leaves paths with at most one completion. An untouched switch contributes a factor two or gives cancellation. Thus for each binary direction $v$ the term is zero or $\pm2^{e(v)}$, where $e(v)$ counts untouched switches. Denote $L=2^m$. At zero the term is zero or $\pm L$.

For a fixed switch, projecting the selection to its incident exterior edges is linear and nonzero. Indeed each edge outside the chosen matching is on an alternating cycle since it occurs in another matching. All switches have exterior incidence by connectedness. Thus the switch is untouched by at most three nonzero directions. Also, a live nonzero selection avoiding every switch would change only fixed pairs, giving at least one more disjoint switch. Write live for a term with nonzero contribution. Therefore
\[
  e(v)\le m-1\quad(v\ne0\text{ live}),\qquad
  \sum_{v\ne0\text{ live}} e(v)\le3m.
\]
The four-term case just uses powers through $L$ and at most three sums or differences, ignoring zero intermediate totals or starting again when one occurs.

For $m\ge9$ take $p>7L/4$. For $m=8$ take $p\ge461$. Sorting the exponents and filling the largest permissible positions first bounds the sum of absolute values by convexity. Pad by exponent zeros when needed. The seven nonbase terms contribute at most $3L/2+11$, from three exponents $m-1$, one 3 and three zeros. Thus the base is live and after orienting it positively the determinant equals **exactly $p$**. Its oddness forces a live unit term.

Take $x,y$ the two live nonzero selections with the fewest touched switches, with counts $d\le f$. There must be at least two by size. Then $d+f\le4$. Indeed otherwise use caps $m-1,m-4,\ldots,m-4,0$ or $m-2,m-3,\ldots,m-3,0$, with five middle entries, total exponent at most $3m$ and the last zero forced by the unit. This gives the following upper bounds on the **nonbase** sum.

| $m$ | First | Second |
|---:|---:|---:|
|8|195|170|
|9|370|326|
|10|714|644|
|11|1,414|1,283|
|12|2,820|2,307|

From thirteen up these bounds are $5L/8+515$ and $L/2+259$. All are too small.

## A switch forced by connectivity

Take the plane $P=\langle x,y\rangle$. Let $r$ count switches touched by some member. Thus $1\le r\le4$. Each of these switches is untouched by at most one nonzero plane direction. Every unit lies outside $P$, so the other $m-r$ switches are touched by every member of the other coset. Their exterior bits agree throughout that coset.

Consequently
\[
          p=A\,2^{m-r}+B,\qquad
          A=2^r+\alpha2^i+\beta2^j+\gamma2^k,
\]
where $0\le i,j,k<r$, $i+j+k\le r$, $\alpha,\beta=\pm1$, $\gamma=0,\pm1$. A dead third direction uses $k=0$. The signed integer $B$ is odd. With at most two live outsiders, $|B|\le 1+2^r$.

**This last bound persists with three or four live outsiders.** Separate exterior edges used by the plane from edges it never uses. At least one edge of each type exists, since a unit touches the other $m-r$ switches. By connectedness some piece meets edges of both types. The edge outside the plane support is on in the entire other coset, since some direction uses it. At a fixed pair the plane has an edge at the very endpoint of this edge. Indeed one of $x,y$ touches the pair and is realized by a matching. This plane edge is on at two of the four outsider directions. Both would then be impossible, contrary to at least three live outsiders. Thus some **switch** touched by the plane stays touched by all four outsiders.

Each of the remaining $r-1$ switches can be untouched on at most two outsiders by linearity. Therefore the four residual exponents are at most $r-1$ each with sum at most $2(r-1)$. Their powers sum to at most $2^r+2$, and the signed odd residual has absolute value at most $2^r+1$. The argument uses the physical support of the plane. Just bounding the exponents one at a time would allow several larger adjustments.

## A small common computation before doubling

The last bound forces $4A\ge7\cdot 2^r$. For $m\ge9$ the scale $2^{m-r}$ exceeds 17, and at eight even the largest adjustment cannot reach 461 from any smaller coefficient. Trying the three exponents with the preceding incidence restriction gives just these possibilities. Each listed program begins with the supplied unit and computes both $A$ and the required odd $|B|$ in at most $r+2$ gates. Use any matching list in the last column.

| $r$ | $A$ | Allowed magnitudes up to | Lists |
|---:|---:|---:|---|
|1|4 or 5|3|$1,2,3,A$|
|2|7 or 8|5|$1,2,3,4,A$ or $1,2,3,5,A$|
|2|9|5|$1,2,3,6,9$ or $1,2,4,5,9$|
|3|14|9|$1,2,3,4,7,14$ or $1,2,3,5,7,14$ or $1,2,4,5,9,14$|
|3|15|9|$1,2,3,5,10,15$ or $1,2,4,8,7,15$ or $1,2,3,6,9,15$|
|4|None|||

Double $A$ exactly $m-r$ times and apply the final signed adjustment. This is at most $m+3$ gates. Stop at the first positive-index value vanishing on the supplied axis after discarding integer zeros. Earlier values are nonzero there, and every nominal value is nonzero at a sufficiently large generic prime. The comparison keeps the simultaneous nonzero test.

## Returning to the two finite budgets

The [small receipts](../artifacts/campaign63/horizons_axes.json) give an actual signed program for every odd prime below 256 at ten, and below 512 at eleven except for the five displayed. Each intermediate is checked. Above these intervals we retain the [upper-quarter theorem and its constructions](campaign61_horizons_sections.md). This includes 281 at ten and leaves 277 outside at ten. The new proof excludes the remaining five from the class of minors at eleven. The separate search below verifies that their absence from the program list is genuine.

Start at magnitude one. At each step try every distinct positive magnitude obtained by adding or subtracting any two earlier ones, allowing repeats of an operand. Remove already present results since they can be reused with either sign. Integer zero cannot occur before the final test and cannot distinguish two axes at the end. There is **no increasing-order or most-recent-operand restriction**. If the largest magnitude so far multiplied by two for every remaining step is less than 461, prune. Otherwise continue and test every produced multiple, including those above the listed primes. This visits 292,395 prefixes. None hits a missing prime. In reverse the determinant computation excludes a physical origin for these five failures even with arbitrary cancellations and no prescribed common sign. The result does not yet extend to the lower part of the window in arbitrary dimension.
