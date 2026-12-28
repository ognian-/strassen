# One paid sensor revision after the count arrives

[Predictions](fiftysix/sensor_plan.md) · [Calculation](fiftysix/motionswitch.py) · [Every tariff switch](../artifacts/campaign56/motionswitch.json) · [Tests](../test_composition56_motionswitch.py) · [Whole-cell continuation](campaign56_lagcell.md)

At nine steps, paying for both an early count summary and the *option* to replace the ordered installation can strictly reduce the total price against both fully early and fully deferred provision. For the [LV frontier orders](campaign55_motionsummary.md#finite-price-of-sharing-a-sensor-order) the exact open intervals of revision fee in bits are
$$
 \boxed{6542/371<P<143\quad\text{based},\qquad
 7400/213<P<87\quad\text{free}.}
$$
This compares total traffic across all 1,680 marked inputs. Worst-case price has its own comparison. A late-only installation can still win on that measure.

## Service

Each of the 1,076 directed tables has the same initial message assignment and four initial menus as in LV. A single deployment chooses one of its listed four-order sets. Compare the following policy options.

* Early service uses the assigned menu, stopping at its first sufficient prefix.
* A paid order change can substitute any sufficient subset of the assigned sites, as a prefix after reordering.
* A paid change of bank and order can substitute any sufficient subset of at most twelve sites from the **24 inner cells**. Provision once after seeing the table. The decision must work jointly for every history at that table. There is no second change.
* Late-only skips the early installation message. It pays the revision fee on every nonempty installation after learning the table. No charge is imposed for a table resolved without measurements.

The offered fee $P$ covers installing that ordered list locally under a public rule, including selecting it. Explicitly sending the order instead would need its own alphabet. Charge LV's 11 bits for the full count table, two for the initial message when used, five for copy status, seven per addressed live copy, and the [length and signed-letter tariff](campaign55_motionsummary.md#finite-price-of-sharing-a-sensor-order) on the joint ray word. After the reader selects its panel, a copy can disappear. Every provisioned cell has twins. A reported loss selects the surviving copy at the same address width. Hence **every** loss branch gives the same price and word as the intact branch. The aggregate uses one bill per history with that worst loss. Setup of the original public bank is excluded as in LV. The separate [whole-cell experiment](campaign56_lagcell.md) shows why the loss assumption matters.

The revision is decided before any readings. For every count table regenerate the minimal hitting sets of its [actual face obstructions](campaign55_motionsummary.md#an-exact-test-for-any-size), restricted to the inner inventory. Project the rays directly, reducing up to conjugacy for free observations. Projection cannot increase reduced length, so a nonminimal set cannot improve either tariff. Thus scanning every minimal set suffices for arbitrary revisions. At the early choice try the actual order and use its first sufficient prefix. For each peak allowance combine the least feasible totals across count tables. The calculation records every resulting frontier point on the fee grid starting from the LV order minimizing peak and then total.

| Target and fee | Early peak order | Optional new order | Optional new bank and order | Late only |
|---|---:|---:|---:|---:|
| Based, 16 | 144 / 93,556 | 89 / 72,146 | 89 / 72,126 | 87 / 71,584 |
| Based, 24 | 144 / 93,556 | 97 / 77,154 | 97 / 77,142 | 95 / 79,744 |
| Free, 16 | 144 / 61,642 | 89 / 51,812 | 89 / 51,812 | 87 / 49,236 |
| Free, 48 | 144 / 61,642 | 121 / 59,300 | 121 / 59,300 | 119 / 62,484 |

Each entry gives peak and total bits. At fee 16 the revision from this fixed order is purchased on classes containing 753 based or 352 free histories. At 24 based, the twelve-bit improvement from changing the bank itself survives pricing every address. At 48 free, buying the option improves total even against 61,560, the best original fixed total at peak 147.

## Exact intervals and the display comparison

For one of the recorded initial order sets write $e_i$ for its sum on table $i$ excluding the two-bit message, $z_i$ for the history count, $g_i$ for the corresponding best new installation sum before its fee. The optimal total with an optional revision is
$$
 2\cdot1680+\sum_i\min(e_i,g_i+Pz_i).
$$
Empty panels contribute the same term either way. The slopes decrease at $(e_i-g_i)/z_i$, so sorting these exact rational numbers gives all tariff intervals. Late-only totals are $55,264+1020P$ based and $42,612+414P$ free. They have weakly larger slopes everywhere. The best fixed totals are 89,658 and 61,560. Intersect the strict comparisons for each of the eight based and two free archived order sets and take their union. For the peak-optimal order alone the intervals are $(1194/67,15514/265)$ based and $(7400/213,812/11)$ free. The larger intervals above allow choosing the deployment after the tariff is posted. The calculation establishes no optimum over arbitrary redesigns of the initial bank or its assignment.

This gives a reverse test for [early display service](campaign56_menugame.md). Early information is useful when it preserves a cheap action for some public outcomes and a replacement can still be priced on the others. Requiring one payment on every nonempty installation removes exactly that flexibility. Conversely even genuine extra geometric freedom, changing the bank itself at 16, buys just twenty total bits based and zero free. Scoring only the presence of a new signal would miss the latter failure. Both prices use enforceable offers, with no expiry modeled on the sensor.
