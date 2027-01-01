# The two scroll projections can be bought for one quarter of their diagonal denominator

[The regulators](campaign63_strata_regulators.md) · [Earlier signed Gram calculation](campaign61_scroll_lattice.md) · [Actual rows](../artifacts/campaign61/scroll_normal.json) · [Check](sixtythree/strata.py)

Keep $A,B$ in that order. A measurement is contraction with the primitive part of one actual translated surface of either family. Each phase is used once per installed copy. Write $\delta=33^4$. After dividing the answer by $\delta$ its row on the two axes is
$$
     (g_h,g_{h-2})\quad\text{for plus},\qquad
     (c_{-h},c_{2-h})\quad\text{for minus}
$$
where $g,c$ are the self and cross arrays in the ledger. Indices are modulo 33. A transpose negates the row. These measurements are dual on this specified plane. They need not equal the original projectors on other inputs.

The plus shifts $32,3,1$ are $(1,0),(0,1),(1,1)$, respectively. Thus $\delta$ is sufficient, and necessary since every pairing in the menu is divisible by $\delta$. Using just the two original marked cycles in both roles instead needs $4\delta$. The difference at two is real even on these algebraic axes. The inverse factor acts on the rational measurement. It does not divide arbitrary integral charges for free.

**A single common measurement with lost names.** In the two-model valuation test above 5 and 7 take a coefficient prime different from both and normalize valuation multiplicities. Allow a simultaneous swap of axis names, and a common nonzero gain on the two returned numbers. The same-axis case gives equal readings, the different-axis case gives the two entries of the installed row, up to scale and exchange. One plus probe at shift 12 with row $(-2,1)$ decides the question. Shift 1 fails, despite reading both sites nontrivially. If reducing after unit gain modulo three, 12 also fails since both entries are one. One further ternary digit restores separation. A different first decision fixes this even modulo three when zeros are reported because shift 32 has row $(1,0)$. Independent gains instead of a common one defeat the nonzero two-entry test in exact arithmetic. The zero pattern still works.

## A sharp calendar for every reported erasure count

Require an integer-linear inverse on the normalized plane after the loss of any $e$ reported purchases. One installation must cover every such event. Introduce the following counts per original copy.

| Family | $u$ unit singleton rows on each axis | $w$ mixed rows of type $(\pm1,\pm2)$ or the swap, per mod-two axis | $z$ diagonal rows $(\pm1,\pm1)$ | Largest $d$ per copy |
|---|---:|---:|---:|---:|
| Plus | 2 | 1 | 1 | 4 |
| Minus | 7 | 2 | 3 | 12 |
| Both | 9 | 3 | 4 | 16 |

All other rows vanish modulo two. For $r$ physically available copies of each chosen stock, including $r=2$ if both transposes at every label are separately vulnerable, put $d=e+1$. The **minimum number of purchases** is
$$
 \boxed{\quad\max\{\lceil 3d/2\rceil,\ 2d-rz\}\quad}
          \quad\text{for }d\le r(u+w+z).
$$
Beyond this bound no number of purchases works from this stock. In particular with one copy of both families exactly fifteen erasures are tolerable. With both transposes the maximum is 31.

**Necessity.** Modulo two there are three nonzero row directions. At least $d$ selected rows must lie outside each of the three lines. Adding the three inequalities gives the first lower bound. Adding the two axis inequalities counts the diagonals twice, of which only $rz$ are available, giving the second. Counting the whole stock outside an axis gives the feasibility limit.

**Attainment.** Start by cycling through the two singleton types and a diagonal, one unit row of each type per round. Either diagonal sign works. For $d\le2rz$ use the prefix of length $\lceil3d/2\rceil$. It has at least $d$ rows outside any line over any prime, since the three mod-two types remain distinct over every other prime, with the diagonal possibly splitting. Thereafter keep all $rz$ diagonals, alternating the two mod-two axes up to $t=d-rz$ rows each. Take unit singletons first, then the mixed rows. The prescribed count is $2t+rz$. Over two the largest line count is $t$. Over an odd prime the mixed rows are off the axes. Each axis contains at most $t$ rows and every non-axis line contains at most
$$
              rz+2\max(0,t-ru)\ \le\ t.
$$
Indeed $t\ge rz$ here and $t\le r(u+w)\le r(2u-z)$ in all three stocks. This proves full rank modulo every prime after the allowed losses. The remaining two-column matrix therefore has minors of gcd one. Combining the two-row adjugate inverses by Bézout coefficients gives the required integer-linear decoder. A single nested list serves every feasible $e$.

The [check](sixtythree/strata.py) uses the marked 66 rows directly and both transpose signs. It tests linear independence against every possible residual prime line for the chosen prefixes. Since each nonzero two-row determinant in these lists has absolute value at most eight, it suffices to check 2,3,5,7 and ordinary rational directions. The construction proves the general multiplicity formula.

These calendars solve a two-axis projection task. The [full lattice service](campaign61_orbit_symmetry.md#sharp-phase-calendars-and-the-price-of-disclosure) on all twenty charges has different obligations. Recovering a pair of unit symbols also cannot restore a lost two-torsion label after rationalization.
