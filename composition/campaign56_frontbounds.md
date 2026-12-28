# Campaign LVI · Price and length on the two calendars

[Counting proof](fiftysix/frontbounds.py) · [Totals](../artifacts/campaign56/frontbounds.json) · [Cross-checks](../test_composition56_frontbounds.py) · [Previous unrestricted shortest prices](campaign55_peakdates.md)

**At least 27,903,032 of the 28,963,402 physical two-change destinations now have complete price versus distance frontiers under both service rules.** At minimum distance at most five, both questions about the shortest price have been settled on all 28,858,438 destinations. For 90 of them the private-to-public rule precludes any path. It preserves the exact shortest peak on the rest.

Use the same 83-date plans and the same 224 potential owners. Retain all original addresses, unused physical names and end deadlines. At the endpoint-only rule minimize the largest private bill across intermediate states and both endpoints at each allowed number of calendar edits. At the protected rule, if owner 73 receives the public action, that action must stay public at every later state. Count an impossible destination as an empty frontier. Price 95 is the absolute floor since every calendar serves at least 178 owners and there are at most 83 public actions.

| Status | Original | Alternate | Total |
|---|---:|---:|---:|
| Physical destinations | 14,478,307 | 14,485,095 | 28,963,402 |
| Shortest questions settled through five | 14,428,903 | 14,429,535 | 28,858,438 |
| Complete frontier, endpoint-only, at least | 13,961,467 | 13,960,357 | 27,921,824 |
| Complete frontier, protected, at least | 13,952,038 | 13,954,382 | 27,906,420 |
| Both complete, at least | 13,952,037 | 13,950,995 | 27,903,032 |

The last three rows are lower bounds on coverage. In particular at most 1,060,370 destinations lack a joint determination by these arguments. No count in the last three rows assumes that the same optimal path works for both rules.

## Disjoint count

Let $d$ be the minimum distance under the endpoint-only rule, $p$ the terminal bill and $q$ the least peak at length $d$ under that rule. A path at peak $p$ and distance $d$ settles the frontier. If $p=95$, $q=96$ and 95 is impossible, the same is true. When a route at 95 needs a longer detour we need a proof of the first length at which that price can occur.

Start with these families settled under both rules, all at $d\le4$.

* The [two-date](campaign56_carrypair.md) and [one-helper](campaign56_fourcarry.md) arguments cover 27,747,660, including strict improvements that reach the endpoint price after one extra step.
* The [component census](campaign56_transfercuts.md) excludes price 95 on 76,390 original and 77,919 alternate destinations with that endpoint price. Subtract the 3,212 and 4,019 exclusions at $d>4$ from the charged paths table. Also subtract **every** $d\le4$, $p=95$, $q\ge97$ case, 449 on each plan, whether excluded or not. This leaves at least 72,729 and 73,451 with $q=96$ and no cheaper path. They are disjoint from all earlier successes at $p$.
* At [12 and 65](campaign56_gateproof.md) add 13 on each plan. They reach 95 after six or ten edits, so none were excluded or had already improved at four.

This gives the [common base](../artifacts/campaign56/cutwitness.json) of **27,893,866**. For larger distances use the following classes.

| Criterion | Original | Alternate |
|---|---:|---:|
| $d\ge5$, $p=q$ | 9,513 | 12,360 |
| Of those, $d=5$ | 2,841 | 2,872 |
| $d\ge5$, $p=95$, $q=96$, ordinary component excludes 95 | 2,880 | 3,203 |
| Of those, $d=5$ | 122 | 122 |
| Protected impossibility from moving 71, all $d\ge5$ | 0 | 6,639 |
| Of those, $d=5$ and $p=q$ | 0 | 45 |
| Of those, $d>5$ with a settled endpoint-only frontier below | 0 | 3,207 |

Moving the alternate date 71 makes [protected service impossible](campaign56_fivecarry.md). Under endpoint-only service the component of $\{73,119,189\}$ still has a conserved last date at 95. At a terminal bill of 95 moving the unique request carrying all three to a later date increases this maximum. Moving it earlier means the new request on 71 cannot contain any member of the component. Such a request would use only those members, all already served. Therefore at $p=95$ this move always changes the component's last date, and $q=96$ closes the endpoint-only question. The 3,207 count uses precisely $d>5$ and either $p=q$ or that case. The [checks](../test_composition56_frontbounds.py) verify these component and price claims on the actual moved addresses. All 90 such moves at $d=5$ have $p=96$.

Finally each plan supplies [one swap of 59 and 80](campaign56_latepacking.md). It takes eight edits at 96, with $p=95$. The component bound is finite. A packing excludes 95 at every length. On the original plan alone the [swap of 12 and 71](campaign56_transfercuts.md) adds one protected resolution at ten edits. Only the private component certificate is used for that swap.

* For endpoint-only service add the full first and third rows of the criterion table and both 59 and 80 swaps to the base.
* For protected service add the second and fourth rows, removing the 45 lost cases from the second. The [fifth-step argument](campaign56_fivecarry.md) preserves the needed shortest prices. Add all 6,639 impossible cases and the three protected swap resolutions.
* For the joint bound add the second and fourth rows, both 59 and 80 swaps, and the 3,207 further resolutions. The 45 losses are already joint resolutions since the protected frontier is empty.

## What remains

Larger initial peaks can leave more than one price to resolve. A longer protected path can be harder than a shortest comparison. For example the ordinary six-edit improvement at 12 and 65 becomes a ten-edit improvement under the obligation, even though the two shortest prices agree. At 59 and 78 six edits at 96 are optimal through length 100. At 101 the [charged path argument](campaign56_transfercuts.md) ceases to exclude 95. A possible next test is to bound the number of late positions needed **simultaneously** as the transfer passes the unique crossing mask. It would separate a merely connected transfer graph from one supporting a complete physical sequence. In reverse, any legal route must also supply such a sequence at the charged dates.

The proof-based census replaces exploratory length-five enumeration and a six-edit join stopped during thermal throttling. Its all-length exclusions include empty protected frontiers, a case the preliminary enumeration did not accommodate. It neither relies on results from those unfinished runs nor treats an unlocated improvement as impossible.
