# LVI · A sixth installed question buys the fourth read

[Choices before replay](fiftysix/buy_plan.md) · [Window certificates](../artifacts/campaign56/beforerate.json) · [Complete obstruction and a tree](../artifacts/campaign56/ratebank.json) · [Independent checks](../test_composition56_beforerate.py)

The sender sees one of the sixteen [LV rotation windows](campaign55_gradechanges.md). Only after sending the description does the service hear which of six grades and two tariffs apply. For every historically admissible starting mask it must give a cheapest legal reply or report infeasibility. One interrogation chooses any grade, tariff and historically eligible mask, then learns whether that mask remains eligible.

**Four bits of arbitrary description and four adaptive interrogations suffice. The latter require at least six distinct tests installed. Five fixed interrogations suffice with only five tests installed.** For these inputs a sixth test can be valuable even though it discloses nothing new given the other five.

## Exact distinctions

Retain the fifteen orders, degrees four and five, 512 starts apiece, 56 historical paired windows and sixteen disjoint later windows. Use the same Boolean labels and the two archived service tariffs, frozen by position or conditional on the answer. Preserve the normalized area and the uniform lottery on the selected mask, checking each rotation separately. All service calculations here operate on given observations.

For each choice of tariff and grade take the full set of historically admissible masks which also meet the new limit. The resulting tuple of twelve sets suffices for every starting position. A difference at one coordinate forces a distinction. Start at a mask in that symmetric difference and disclose the differing coordinate. Retaining costs zero on just one of the two windows. This applies also to histories containing only the original obligations, which every proposed description must handle. The [exact price calculation](fiftysix/beforerate.py) carries all six original loss limits and independently replays the prior thresholds and certificates.

| Limit | Old eligible masks | Different windows, frozen tariff | Adaptive | Fixed |
|---|---:|---:|---:|---:|
| .90 | 26 | 13 | 4 | 7 |
| .91 | 175 | 15 | 4 | 6 |
| .92 | 385 | 15 | 4 | 7 |
| .95 | 1,311 | 16 | 5 | 7 |
| .98 | 2,785 | 9 | 4 | 5 |
| .99 | 2,961 | 9 | 4 | 5 |
| .90 and .91 jointly | | 15 | 4 | 6 |
| All grades jointly | | 16 | 4 | 5 |

At each grade the conditional tariff has a single response class across all sixteen windows. Adding those six contracts preserves the joint count. The improvement over .95 comes from buying tests at other grades. Of the 144 distinct nonconstant dichotomies up to complement, exactly three split the windows eight against eight. Their masks of positive windows are 18154, 50300 and 50778. Only the first uses grade .92. The other two use .95. Four fixed tests identifying all sixteen windows would need four balanced columns. The archive gives five sufficient, with support masks 29156 and 30820 at .90, 22642 and 32234 at .95, and 31334 at .91 under the frozen tariff.

## Exact joint installation and response cost

A four-question tree on sixteen states must split every surviving group exactly in half. Its root must be one of the three balanced tests. No pair of those three has overlap four. Thus its children require two different tests, since a common one would be balanced on both halves. Under each root there are respectively $3\cdot30$, $5\cdot27$ and $4\cdot29$ choices of these two children.

For [each choice](fiftysix/ratebank.py) take the pairs of windows still agreeing on all three tests. Append two tests separating all of these pairs. Both must separate some outstanding pair, since four fixed tests never suffice. Exactly 32 root, children and unordered extension choices remain. Each fails on a group of four produced by the first two levels. No installed column splits that group in half. The archive lists the four-element obstructions as masks, independently verified against the actual responses.

A sixth installation suffices. Use .90 at 29028 and 30830, .91 at 29036, and .95 at 22642, 29028 and 30971. Each combination of grade and support is a separately priced test. The stored tree has exactly four readings on every path. This determines the full frontier in this model. If the purchase price per installed test is $s$ and the fee per reply is $r$, the optimum for one window is $\min(5s+5r,6s+4r)$ at nonnegative prices. With exact reuse over $m$ windows, the extra installation wins strictly when $mr>s$.

This also gives a reverse test for [the rooted-triple bank](campaign56_batchtriples.md). A common bank of seventeen identifies the correct label there. Under five adaptive readings it fails on three pilot receipts. Here all minimal five-test banks fail at the four-read lower bound, even without any erroneous replies. Merely storing enough questions for exact classification can lose the ability to reach the best response time.

## Maintenance and simultaneous prices

Start from 29486. Pay one per added or removed order. Also examine a first-tick delay by the same number of units. All sixteen delays zero through fifteen leave every eligibility entry unchanged, separately checked against each active mask, on each tariff and grade. The proof is by direct cross multiplication of the adverse area ratios after recomputing each timed readout. A tenable maintenance action can therefore be selected from the four-bit description alone. At .90 this includes detecting the empty intersection. At .91 under the frozen tariff adding order four once at the first violation stays optimal at every stop in any ordering.

Now allow the adversary to change contract at each arrival, keeping every earlier obligation including the initial grade and requiring historical eligibility under the newly arrived grade. Use the [LV recursion](campaign55_gradechanges.md#the-premium-at-an-unknown-stop) on strict nonempty intersections. The two initial grades .90 and .91 produce respectively 18 and 45 new mask sets and 94 and 1,355 reachable intersections. Against the optimal clairvoyant change charge at the chosen feasible stopping time, **both premiums are four**, compared with two and zero for the two individual frozen grades. The tie-breaking nearest-mask rule can spend 11 and 12 total units. This game permits repeated windows at different contracts. These prices concern feasible prefixes, since empty intersections cannot be repaired.

Requiring one installation for every old and later rotation under both tariffs gives the unique uniform minimizer 29502 with worst loss $8647004/9586605$. For arbitrary probability weights the exact simultaneous price is approximately 0.8811324662. The archive stores the rational distribution and a matching distribution on fourteen adverse rotations, six historical and eight later frozen. Every rotation satisfies the upper inequality, including every conditional rotation. Each pure order satisfies the lower inequality against the adverse distribution. Independent tests use direct completion times to reconstruct all fourteen tight rows. The continuous price measures a different action space with no conversion charge.

This study reuses the supplied Boolean windows. It measures service and decision costs, with no inference about arithmetic running times. A useful next test would restrict the hardware to one grade per installed support and charge its reconfiguration midway through the decision tree.
