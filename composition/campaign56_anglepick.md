# When the order signal itself must earn its fee

[Protocol](fiftysix/observer_contract.md) · [Physical population](campaign56_angleseries.md) · [Decision driver](fiftysix/anglepick.py) · [Prices and risks](../artifacts/campaign56/anglepick.json) · [Checks](../test_composition56_anglepick.py)

**The full count vector beats a conditional second sign by 113 fifths when both pay to identify the order. Charge that signal only to the count and it loses by 15.** This uses the primary fee of one fifth on every service and an abstention rent of seven fifths. The result holds also for rent five and ten. Neither strategy pays against the pooled baseline. At rent three even the first comparison changes sign.

## Who pays when

Read each training and held chart in both orders. The first pilot in each bin is common. A full count vector, when purchased, precedes all pilots. Optional calls for a second sign, including blanks, depend only on the overlap, first sign and local count if purchased. A prior signal, priced once per chart exposure, identifies the order before any purchases and permits separate fits. Without it pool the training data across exposures, using the same menu and fit for both.

On each permitted training cell use the modal held sign, resolving ties in the order minus, zero, plus. Predict that sign unless charging the rent for every held row costs strictly less than ten fifths per error. On empty cells drop count, second sign and first sign in order, finally predicting minus. For each optional call compare the **sum** of those training losses on its decision cell before and after the further partition by second sign. Buy only if the drop exceeds the fee times the number of exposures in that cell. Thus even a blank is charged. Training decisions are frozen before transferring to the 128 fresh exposures. Outcomes aggregate charts with equal weight on every held row, with all sensor fees added. Use B for first only, S for optional second, F for count, FS for count with optional second.

| Rent | Order | Training B,S,F,FS | Fresh B,S,F,FS |
| ---: | --- | --- | --- |
| 3 | pooled | 2718,2713,2703,2619 | 3361,3329,3646,3814 |
| 3 | paid | 2843,2816,2707,2602 | 3483,3505,3644,3744 |
| 7 | pooled | 3330,3201,3238,3115 | 4090,4381,4288,4688 |
| 7 | paid | 3438,3329,3336,3187 | 4218,4509,4396,4649 |

At seven the paid S rule buys 46 and 45 secondary pilots by order. Its mistakes are 211 and 216 against 201 and 213 with F. In the supplied order all ten extra mistakes are in overlap 3. In the reversal the S rule has four fewer mistakes in bin 1 but six more in bin 2 and one more in bin 3. Thus buying counts costs 37 more pilot units on the paired sample and saves 150 in mistakes. The paid F gross error bill is 4,140. Against pooled S at 4,381, and after 128 for the counts, the order fee must lie **below $113/128$ fifths per exposure** for a strict gain. This varies only the order fee with both fitted strategies held fixed. The same F comparison within paid order becomes a loss of 64 at a common price of two and rent seven. At rent three and the primary fee, F loses 176 in the supplied order and saves 37 in reverse.

The training selection is FS with paid order at rent three. It loses 383 against the pooled baseline on the fresh exposures. At seven the training selection is pooled FS and loses 598. Both forecasts in the protocol therefore hold for the common paid-order comparison. The count forecast fails if only F pays for the order. Pooled S saves 32 at rent three, a conditional policy with free pooling and abstention outside the fixed LV purchase menu. These results concern the specified paired sample.

## Returning the actual decisions to inspection

Take a frozen pair of policies on one exposure. Supply the entire frequency vector and pilot outcomes to a separate inspector, leave the held signs unknown, and keep both policies' actual fee commitments in the bill difference. This inspector solves a conditional question. It has more information than either original buying policy.

For definite conflicting predictions a row contributes $-10,0,10$. For abstention against a prediction it contributes $r-10,r$, centred at $r-5$ with radius five. Reverse signs when reversing the policies. Agreements cancel. Write $a,b$ for the numbers of differing rows of these two kinds and $d$ for the fees plus the centres. For $j$ inspections the largest removable radius is $w=10\min(a,j)+5\max(0,j-a)$. At these radii the inspected deviations realize the entire grid from $-w$ to $w$ in steps of ten. Apply the [LIV nearest-distance formula](campaign54_angles.md#exact-worst-case-value-of-signs-once-frequencies-are-available) to obtain the residual worst regret

$$\max(0,10a+5b-w-\min_{0\le l\le w/5}|d-w+10l|).$$

Minimize this plus the inspection charge over $0\le j\le a+b$. A separate dynamic program may stop or inspect **either** kind and then branch on its actual sign. It agrees throughout at zero and five fifths. For paid F against paid S the total worst regret before inspection falls from 1,718 at rent seven to 865 with 173 five-fifth inspections. At rent three it falls from 819 to 813 with just two. Rent changes the actions themselves. Reusing the old counts of disputed rows would miss the difference.

For fees 0,1,2,5 and rents 3,5,7,10 the archive gives rows by pooled or paid, supplied or reversed, B through FS, then training or held. Each entry gives bill and per-bin [rows, abstentions, errors, purchases, gross]. Selections give menu indices, training and fresh totals. Risk comparisons in order are paid F−S, B−FS, B−F, B−S, paid versus pooled training winner, overall winner versus pooled B, and paid F versus pooled S. Each order records realized difference, realized regret choosing by centre with ties to the first, radius, initial worst regret, then [bill, reads] at each inspection fee. Reproduce with `python -B -m composition.campaign56 anglepick` after the population panel.
