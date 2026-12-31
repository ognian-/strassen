# LIX · One integer decoder minimizes every increasing price

[Forecast](fiftynine/addresses.md) · [Physical instrument](campaign58_calibrations.md#the-cost-of-the-missing-pivot) · [Lifts](fiftynine/_binprices.py) · [Extrema](fiftynine/_binpeak.py) · [All prices](../artifacts/campaign59/binprices.json) · [Dominance test](fiftynine/dominance.py) · [Margins and envelopes](../artifacts/campaign59/dominance.json)

For each of 989 unobstructed single erasures we find the least absolute value **simultaneously in every coordinate of the population inverse**. The same property holds in reconstructing the lost physical bin. This solves every price monotone in absolute coefficients for that deletion, including asymmetric positive fees unknown when the decoder was chosen. The identity of the best deletion can still change with the fee. We do not optimize shared arithmetic circuits here.

## The measured bills

Use the same signed noncrossing chord populations, marked spiral representatives and physical sums $x+y,x-y$ and, at 1,430, $x+2y$. Append the two old entrants to the binary-selected square $A$. All positions below are zero-based **installed slots**, before deletion. The archive maps these to actual bin identifiers. For each deletion we compute the largest absolute integer $M$, absolute sum $S$ and support of the **entire** inverse, as well as the analogous physical prices $m,s$ for just one lost reading. Use bits of the magnitude, without a sign bit, in the display.

| States | Eligible losses | Best $M$ by slot, bits | Best $S$ by slot, bits | Best $m$ by slot, bits | Best $s$ by slot, bits |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 132 | 78 | 40, 147 | 99, 158 | 43, 143 | 43, 147 |
| 429 | 255 | 387, 773 | 387, 787 | 337, 770 | 337, 777 |
| 1,430 | 656 | 479, 3,262 | 479, 3,279 | 1,360, 3,254 | 1,360, 3,262 |

The largest board illustrates how misleading a single client is. When slot 395 is lost the previous client was 502, but **631** is the most expensive row for the peak, attained on slot 28. With loss 479 it is 1,014 on slot 1,431. Over the 656 deletions **530 different clients** produce a maximum, on only **five** different active slots. On the smaller boards the corresponding counts are 62 on five and 185 on four. At 429 the old pivot 266 itself requires an [additional bin](campaign59_binkit.md). It cannot be included in this price comparison.

Changing the target rather than the implementation reshapes the decision. For $M+\lambda m$ with $\lambda\ge0$, the ordered exposed slots are 40, 61, 34, 43 at 132, then 387, 337 at 429, and 479, 1,335, 1,360 at 1,430. For $S+\lambda s$ the first list becomes 99, 61, 43. The other two lists stay the same. For $M+\lambda S$ the first frontier has three Pareto points but slot 61 is never exposed. The break from 40 to 99 occurs at
$$
 \lambda=\frac{30480194201141039009042959278591591785798090}
 {43561858605055129055626069044872109018466006647}.
$$
All crossings are computed as rational numbers and checked against every deletion at the breakpoints. The last supporting line has smallest slope.

## One integer parameter per output

Keep $d=|\det A|$ and append bins $u,v$. Write
$$
 G=(duA^{-1},-d,0),\quad H=(dvA^{-1},0,-d),\qquad C_{ik}=(G_i H_k-H_i G_k)/d .
$$
These are relations and signed complementary minors. Choose the [old pivot](../artifacts/campaign57/binthree.json) $z$ with $G_z$ coprime to $d$. As in LVIII the index at a lost $i$ is $g_i=\gcd(G_i,H_i,C_{zi})$. Assume here $g_i=1$. Then $K=C_{i,*}$ is the primitive relation left after deletion. It spans all differences of integer solutions.

Let $T_j$ be row $j$ of $A^{-1}$ extended by zeros. Put $r_j\equiv dT_{jz}/G_z\bmod d$ in $[0,d)$. Then $Y_j=T_j-r_j G/d$ is integral by the two-row minor identity. Choose $P=G$ or $H$ making $b=|\beta|=|P_i|$ larger, breaking ties in favor of $G$. On these boards $b>0$. Use Bézout on $G_i,H_i,C_{zi}$ to form a relation $V$ with $V_i=1$. We have
$$
                  \beta V=P+cK,\qquad c\in\mathbb Z .
$$
Indeed the left side minus $P$ is integral, is a relation and is zero at $i$. Center $c\bmod b$ by changing $V$ along $K$.

All row solutions are $X=Y_j-Y_{ji}V+lK$ for integer $l$. Equivalently
$$
 \beta X=\beta T_j-T_{ji}P+R_jK,\qquad R_j\equiv
 {\bf1}_{P=H}r_j-cY_{ji}\pmod b .
$$
Take the centered residue. This candidate uses only the one coordinate $Y_{ji}$, the old $r_j$ and the common relation data before evaluating individual coefficients. For the physical row take $e_i-V$, with residue $-c$ on the surviving coordinates.

## A uniform certificate

Suppose the first two terms have absolute entries at most $E$. Use $E=h(b+\|P\|_\infty)$ for the population with $h$ bounding entries of $T$, or $E=\|P\|_\infty$ for the physical row. Let $K_+$ and $K_-$ be the largest and smallest **nonzero** absolute entries in $K$. Write $R_*=\max_j|R_j|$.

* If $(b-2R_*)K_+>2E$, changing any row increases its row peak, by looking at a largest coordinate of $K$. To find the total peak it suffices to inspect pairs with $(K_+-|K_k|)R_*\le2E$ and $(R_*-|R_j|)K_+\le2E$. One slot sufficed on **every** deletion, and only one deletion on all boards required a second client.
* The analogous test with **$K_-$** proves strict growth on every coordinate where changing the solution can have any effect. For an independent check from the candidate peak $M$, substitute the upper bound $\lfloor(bM+E)/K_+\rfloor$ for $R_*$. The minimum floors of the ratios of the two sides have bit lengths 107, 727 and 3,207 respectively over all deletions for population recovery. For the physical row they have 128, 752 and 3,234 bits. These are large strict margins, established after checking the original integer rows. We do not assume the smaller-coordinate test works for other instruments.

To evaluate the absolute sum, if $|R_j|K_->E$ the signs are forced by $R_j K/\beta$ off the zero slots. Only a signed projection and direct checks at zeros remain. Otherwise evaluate the full row. There were 48, 184 and 555 such exceptions. There were no remaining zero coordinates of $K$ itself. The population inverse is usually dense. At 1,430, 101 deletions use all 2,046,330 possible positions, the rest use 2,045,151. Recovering a single missing physical bin uses **every** surviving bin in all 989 cases. Eligibility and a cheap integral request are different properties.

## Why approximate numerical work can be certified once

Form a proposed integer matrix $Q$ near $ZA^{-1}$ for dyadic scale $Z$. With the larger of maximum column and row absolute sums as matrix norm put $h_0=\|Q\|$, $f=\|A Q-ZI\|$. Check the latter by split integer multiplication. Require
$$
             f< Z,\qquad 2h_0 f<Z(Z-f).
$$
Indeed $A^{-1}=Q(ZI+(AQ-ZI))^{-1}$. The geometric series bounds the norm of the difference from $Q/Z$ by $h_0 f/(Z(Z-f))<1/2$. This supplies $h=\lceil h_0/(Z-f)\rceil$ and an exact rounding procedure for **integer** rows or their signed projections after subtracting the known rational correction $r_j G/d$. It also supplies all the quotient characters used for replacements. Floating-point work proposes $Q$. Only exact tests give authority to its rounded consequences. A first version bounded one norm. The retained check uses both, including the direction needed for projections.

The archive row order is $i,M,S,$ support, extremal client and slot, then numbers of candidate slots, clients, zero slots and exceptional rows. The next list contains the extremal and previously tested client prices. The final three entries are physical peak, absolute sum and support. The [implementation](fiftynine/binprices.py) compares every historical selected bill and the complete 132-state baselines. [Independent tests](../test_composition59_bins.py) return the certificate to integer decoding.
