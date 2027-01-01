# Two damaged orders identify exactly one lost rotation

[Forecast](sixtyone/choices.md) · [Earlier currents and supplier gate](campaign60_choicescurrent.md) · [Direct series test](sixtyone/choicescurrent.py) · [Trees, contacts and physical prices](../artifacts/campaign61/choicescurrent.json)

Use the level-one Heisenberg current on $n\ge4$ sites with $d=n-1$ gaps $x,y,z,\ldots$. The component on the undifferentiated product of $n-2$ currents is
\[
 F=\sum_I s_I^{-2},\qquad s_I=\sum_{i\in I}g_i,
\]
over nonempty consecutive intervals of gaps. In a chamber each term expands about its largest gap. A damaged observation is the *entire expansion* of $M F$ or individual Laurent coefficients thereof. Here $M$ is the product of two interval sums, each containing $y$. As before the activation requests AB and BC mean $x<y$ and $x>y$ respectively. The comparisons refer to expansion order. A **survivor** is a history where the entire observed section still determines that request.

* For known $M=(x+y)^2$ exactly one more integer coefficient is necessary and sufficient on the survivors, after the old scalar. To flag collisions as well requires two. On survivors the sharp parity cost is one at four sites, two thereafter.
* For **hidden hits**, three fixed integer coefficients suffice on every survivor, including separate hits and arbitrary wider contacts. Any fixed list needs three. If the original scalar has already been bought, two additional coefficients are necessary even allowing an adaptive second question.
* If the input can be any chamber, a double hit on $x+y$ leaves a real ambiguity even on the entire marked section. An extra reading of that same section cannot repair it. The supplier still charges 536 in this case.

## Which distinctions really vanished?

The entire expansion determines $M$. Clear all denominators by their product of squares. The result is a nonzero polynomial times $M$ independent of expansion order. The interval sums are distinct monic linear forms on their supports, so this also recovers the unordered hit locations.

With $M$ known, compare two expansions. For any interval $I$ multiply the difference by all squared denominators except its own. Every other difference disappears. If the two choices of largest gap in $I$ differ, select the first dominant gap as indeterminate. The expansion at the other gap has no negative powers of this indeterminate, even after polynomial multiplication. At the first one, the negative part vanishes precisely when $s_I^2$ divides the numerator, by division by the monic quadratic and expansion at infinity. No other interval sum is a multiple of $s_I$. Therefore **the dominant-gap directory is recovered except exactly at a twice-struck interval**. The converse follows by cancellation. This detects a change on the actual Laurent section even when evaluating the rational functions without chamber data would identify all histories.

For an interval of length $r\ge2$ to admit both choices while every proper subinterval agrees, the two greatest gaps must sit at opposite endpoints and exchange order. Otherwise a proper interval already contains both possible winners. The two endpoint winners must beat every interior gap, since each beats the interior on its own proper prefix or suffix. Each immediate outside neighbor, when present, must also be larger than both. Otherwise extending the interval by one detects the change. Conversely these conditions suffice for that swap. The erased comparison is one rotation on an actual subtree, retaining the ordered interior and exterior.

Hence the number of collapsed **pairs of trees** is $C_{r-2}C_{d-r}$, with $C_j$ Catalan. Choose the interior tree and the tree after contracting the interval. If there are $s$ immediate outside neighbors, the number of affected *orders*, counting both sides, is
\[
                 \frac{2d!(r-2)!\,s!}{(r+s)!}.
\]
Only loss of the interval $x+y$ can change this particular customer. For that double loss the ambiguous orders have $z>\max(x,y)$, one third of all orders. Through seven sites the collapsed pair counts are $1,2,5,14$ and the numbers of ambiguous orders $2,8,40,240$. The checker groups all gap orders by their full directories only after validating their trees. It checks every unordered pair of contacts, weighting each directory by its exact number of orders.

## Which coefficient to buy

Write $j$ for the number of initial intervals dominated by $x$. Then AB means $j=1$. The old scalar $P=[x^{-2}y^2]MF$ equals $j,2-j,1$ as the number of factors containing $x$ is $0,1,2$. On a double $x+y$, $P=1$ throughout. Now
\[
 [x^{-2}z^2]MF=3(j-2)_+,\qquad
 [y^{-2}z^2]MF=3\#\{I:\ y\text{ dominates } I,\ z\in I\}.
\]
Only the corresponding squared gap in the multiplier contributes. On survivors the first reading alone detects BC. Both vanish exactly on the collision. No one coefficient can give all three answers. A negative power can occur on just one gap. For a negative $x$, take AB with $x$ smallest and compare to the ambiguous $x<y<z$. Both have only the singleton dominated by $x$. A negative $y$ fails by comparing BC with $y$ smallest to $y<x<z$. For negative $z$ or later gaps, take $z$ smallest and compare the two other possible winners. The same pair has equal constant coefficients, since the total number of intervals won by $x,y$ is unchanged. For all these tests append still larger gaps if necessary.

At four sites the first coefficient parity works on survivors. With a fourth gap $w$ add $[x^{-2}w^2]MF=3(j-3)_+$. At least one parity is odd exactly when $j\ge3$. No single parity works. A negative $x$ or $y$ coefficient involving $w$ or later gaps misses the two opposite survivors with $z$ smallest and all subsequent gaps larger than the first three. Without such support compare $x,y$ both larger than $z,w$ and exchange their order. The $x+y$ term is cancelled. Only the two intervals from $x$ to $z$ or to $w$ can now change. On setting the nonnegative $w$ exponent to zero the two changes are identical and cancel modulo two. For a negative power elsewhere or the constant use the preceding obstruction.

## Two extra readings under hidden damage

Take $P$ together with
\[
 U=[x^{-3}y^2z]MF,\qquad V=[x^{-3}yz^2]MF .
\]
On every survivor AB is exactly $(P,U,V)=(1,0,0)$. For AB, $x$ dominates only the singleton, which cannot contribute to either new coefficient. Under BC the old scalar detects anything with fewer than two hits touching $x$. Otherwise let $\nu$ count hits also spanning $z$ and $\beta=[\nu=2]$. Restrict to the displayed three gaps. For $j\ge2$ the contribution beyond the singleton comes from
\[
 \big((x+y)^2+\nu(x+y)z+\beta z^2\big)
 \left((x+y)^{-2}+(j-2)(x+y+z)^{-2}\right)
\]
expanded about $x$. Thus
\[
 U=\nu+(\nu-2)(j-2),\qquad
 V=-2\big(\beta+(\beta-2\nu+3)(j-2)\big).
\]
Simultaneous zeros are possible only for $\nu=0,j=2$, precisely an excluded collision.

For necessity take three pairs of histories. The gaps beyond $z$ are all larger and in fixed order.

1. With multiplier $y^2$, switch $x<y<z$ and $y<x<z$. The difference has only $z$-degree zero.
2. With $(x+y)(x+y+z)$ switch the same two orders. Only the $x+y$ term differs, and the difference now has exactly $z$-degree one.
3. With the second multiplier keep $z$ smallest and switch the other two. Now both $x+y$ and $x+y+z$ change dominant gap. Together their damaged terms are
\[
 2+\frac{z^2}{(x+y)(x+y+z)}.
\]
Every difference has $z$-degree at least two.

The three required coefficient supports are disjoint, and the old scalar is constant one throughout the last two pairs. The code checks the displayed readings directly by the original multinomial expansion. A rival two-extra panel using $[x^{-1}z]$ and $[x^{-2}z^2]$ instead fails. On $x<y<z$ with hits $x+y+z,y+z$ these both equal one. On $z<y<x$ with hits $x+y,x+y+z$ they also equal one, with $P=1$ in both.

## Return to node 66

The original request 107/60/01, reduction 12, has one activation or none on the **same delivered tree**. The checker recomputes all candidates. On the promised survivors, hidden damage and the three readings before activation give 524. With the adjacent double known the additional single reading gives 524. Postponing either to after activation gives 536. Restoring even one of the ambiguous opposite pairs to the input population gives 536 despite any number of extra coefficient reads. One extra independent order bit on such a pair would recover 524 if supplied early. No intrinsic tariff on coefficients, or automatic supplier semantics of a collision, is inferred.
