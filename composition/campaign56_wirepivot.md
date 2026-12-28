# LVI · Six spares and two changes on the ten-bit service

[Contract](campaign55_forced.md#one-lost-reading-on-the-ten-bit-physical-decoder) · [Prediction](fiftysix/carry_forecasts.md) · [Matching exchange](campaign56_pivots.md) · [Calculation](fiftysix/wirepivot.py) · [Record](../artifacts/campaign56/wirepivot.json) · [Independent test](../test_composition56_wirepivot.py)

With two changes of primary readings the LV physical menu delivers direct service after any single erasure using **six spares**. The lost scalar always needs only one spare, with every multiplier of absolute value at most one. Recovering all sixteen directions needs cap six on this installed frame, even when permitted arbitrary combinations. The [forecast](fiftysix/carry_forecasts.md) underestimated the improvement. The original index-six list needed seven extras for direct recovery, with one combination, and eight to avoid combinations.

## Counting paid changes

Keep the ten-bit last label, all ordinary offers and all alternate divided indicators. Use the original zero-based primary and extra addresses. Every read is a single installed address, including alternate lifts where the actual row is $7g=49(g/7)$. Strip the common 49 for the analysis. There is no prescribed adjacency graph for these measurements. Charge the number of originally primary addresses replaced before installation, the number of extra installed addresses and separately the worst integer multiplier on all surviving inputs. A sequential trial of alternative bases would also need to pay for their temporary changes.

For original basis $B$ and candidate row $v$, replacing row $j$ gives determinant of magnitude $|6(v B^{-1})_j|$. Only nine single exchanges reach index one. Each demoted row returns to the offer pool. Let $C$ denote a new basis and $D$ the offered rows in its coordinates. After any loss of primary $j$ integral reconstruction requires and suffices that the selected entries in column $j$ have gcd one. This single condition now ensures direct recovery of all directions. A single supplier must have entry $\pm1$ in that column. Its restoration multiplier cap is the sup norm of that row of $D$. Surviving primaries count too.

Offers 36 and 37 are the only suppliers at positions 7 and 8. Enumerate these two with up to four others. The first possible size is six in every case. The table counts sets at size six, then those serving every scalar singly. Among the latter minimize first the scalar cap and then the largest resulting direction coefficient. For the latter consider each possible unit supplier under the attained scalar cap and substitute into $C^{-1}$, including the intact inverse for spare losses.

| Promote for demoted position | Intact cap | Sets | All singly | Scalar cap | All directions |
|---|---:|---:|---:|---:|---:|
| 9 for 2, or 16 for 3 |12|26|24|2|12|
| 22 for 4 |12|59|44|5|12|
| 27 or 31 for 2 or 3 |6|58|14|2|12|
| 27 or 31 for 4 |6|57|25|2|12|

## Exact repricing of one installed frame

Take 9 for 2 and install supplements $20,31,36,37,45,46$ at positions 16 through 21. Call the resulting matrix $W$. Write $F$ for those six rows in primary coordinates. The complete integral relation lattice on the installed rows has basis
$$G=(F\mid-I_6).$$
For each choice $S$ of six new spares, the complementary 16 rows are an integral basis precisely when $G_S$ has determinant $\pm1$. Indeed the six coordinates in the quotient by the complementary rows have relation matrix $G_S$. The normalized relations $H=-G_S^{-1}G$ give each spare in the new basis. Apply the same unit-supplier test to these rows. The calculation splits the bipartite graph of nonzero entries of $G$ into four connected components of respective row sizes $2,1,1,2$. Each must supply as many spare columns as its row count. The record includes all 2,112 eligible basis choices. Of them 384 permit cap one with a single supplier for every loss. Four do so with only two changed primary addresses relative to LV.

One joint optimum has spares $S=(2,4,18,19,20,21)$ in the installed coordinates. Equivalently replace old primaries 2 and 4 by offers 20 and 31. Buy 9, old 4, and 36, 37, 45, 46 as spares. For an actual sequential route one can **start** by promoting 31 for 2, a legal index-one first move. Then promote 20 for 4, reaching the reported basis up to order. The intermediate promotion of 9 used in the enumeration can therefore be skipped. All sixteen replacement bases on the winning schedule have integral inverse of cap at most six.

Even independent optimization of all output rows under each loss requires six. With $h=C^{-1}(e_{15}-e_0)$ from the first presentation, $Wh$ vanishes except at positions 0 and 15 and has magnitude one there. Yet $|h_5|=6$. Losing address 0 forces a coefficient of magnitude six on 15 for output 5. The panel also minimizes each output row separately at every loss. Starting with $(C^{-1},0)$ add arbitrary integral combinations of $G$. On each connected component the bound 12 from the first presentation permits searching multipliers from $-12$ through 12 since the spare part of $G$ is negative identity. Require zero on the erased coordinate. The verified products use the actual $49W$ throughout.

## A failed transfer within the same menu

The [matching relation test](campaign56_pivots.md#a-test-independent-of-the-primary-designation) helps choose the installed set **before** choosing its primaries. In the first frame there are 157 nonzero relations up to sign at cap one. Together they can restore any of the 22 addresses. On the rival with 27 for 2 and supplements $0,9,21,36,37,41$, the intact inverse has cap six already. Yet the 22 nonzero relations at cap one miss precisely positions $0,5,6,15,16,21$. These must all be spares under any reassignment achieving cap one. That forces both copies of each duplicated position 7 and 8 among the primaries. This violates independence. The cheap individual inverse selects a frame that cannot attain the better scalar price. In the other direction the active-component decomposition gives an exact way to reprice **all** downstream answers on a matching frame when its relation graph splits, without fixing the scalar restoration first.

The six-extra lower bound is over single-exchange index-one bases. The two-change witness uses those same six extras. Minimum installations over all possible new bases and movement fees remain open.
