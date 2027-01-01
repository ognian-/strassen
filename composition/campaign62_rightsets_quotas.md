# Which multiplicities matter?

[Predictions](campaign62_rightsets_predictions.md) · [Attendance and exchanges](sixtytwo/rightsets_quotas.py) · [Populations, perturbations and prices](../artifacts/campaign62/rightsets_quotas.json)

## Prescribed attendance on the 153 clients

Take the [LXI witness problem](campaign61_rightsets_clients.md) on simple unordered pairs of eighteen games. Require each game to occur exactly $d$ times. Keep all three loss horizons, the two answer bits, the injunction against repeating the first command and the old physical domains. A named external exception exempts that physical pair from the common encoder. A projected exception exempts all its representatives. When the client may be disclosed, take the minimum number of exceptions allowing any encoder outside the previously universal list.

**The possible prices are identical for the two exception units and every horizon**, although the universal lists and frequencies differ.

| Attendance | Possible exception prices |
|---|---|
|1|0|
|2,3|0,1|
|4 through 15|0,1,2|
|16|1,2|
|17|2|

At one loss, the universal masks are 887 and 1011 under either site timing. At two and three losses, early client-specific choice leaves 887 alone. A site chosen separately on each first bin restores both. At each eligible mask the universal binnings have labels 13,15,49,51. Each bin can promise the domain of its chosen site as soon as the bin is seen, before any losses. There is no later non-loss information on that client available to change its choice of site before the loss.

The counts refer to **different induced graphs on the six active games**, not to numbers of physical completions. Among 1,858 such graphs attainable at degree two, 119 force 887 under early choice at three losses, but only 92 force the pair of universal masks under per-bin choice. At degree sixteen, 36 of the 76 induced graphs permit a rival with one exception. All 76 rule out every rival without exceptions.

To see completeness, for each of $2^{15}$ graphs let $d_a$ denote its active degrees. Each deficit $d-d_a$ must be between zero and twelve. Their sum $c$ leaves $12d-c$ incidences on the inactive side, necessarily in $[0,132]$ and even. These conditions suffice. Assign the deficits consecutively around the twelve inactive vertices. No active vertex repeats a neighbor. The remaining degrees differ by at most one, are in $[0,11]$ and have even sum. Such a sequence is realizable. Among graphs with the required edge count minimize the squared degree sum. A gap of two permits moving a noncommon neighbor to the lower-degree endpoint, decreasing that sum. Relabel to match the prescribed vertices.

For the price use all complements of rival encoder coverages in [the complete search](../artifacts/campaign61/rightsets_clients.json). Inclusion-minimal complements suffice under nonnegative prices. All of these, seven or nine depending on the horizon and timing, contain only pairs of active games. Such a pair has one physical representative. Thus the price is the minimum number of edges of the induced graph in any minimal complement, simultaneously in both units. This lack of dependence on the twelvefold singleton multiplicities contrasts with the board below.

**Withholding the client** changes the intersection. Every positive regular attendance includes every game. With one domain per bin both masks serve every graph. For 887 with bin 15 use the domains of sites 0 and 6 respectively. For 1011 use domain three on both bins, switching sites 7 and 6. These are simultaneous commands on all games. Requiring one domain before either bin therefore singles out 1011 at three losses. At loss 63 site 6 on the low branch of 887 still separates the conflicting needs 137 and 172 only after disclosure and cannot serve their pair. The old 576 two-contact, no-reserve and site-9 obstructions concern separate restricted encoder sets. The ledger retains their missing sets. For example, on any positive regular population without disclosure a failure on two specified games rules out that policy even if those games never attend together.

## A uniform reserve for 192 physical exceptions on 000

Keep the [board objective 2,645,120 and its fixed marginals](campaign61_rightsets_allowance.md), the eight maximal masks, and all eight competing unions $U$. Prescribe minimum counts by tuple, with total prescribed mass $m\le192$. These may include repeated names on the same tuple. **The minimum number of physical exceptions admitting a different ordinary bit on some completion equals**
$$
\min_U\sum_{t\notin U} m_t .
$$
For the lower bound any competing pair outside this list and its subsets misses at least 2,021 clients by its two separate capacities, except 4,6 which misses the entire 25,048 mass at $j=0$. The pair 2,3 forces the fifth bit on every restriction. The remaining pairs are contained in an old union. The upper bound needs an integral population with the original four marginals.

Here is the certificate for each $U$. For each outsider $t$ find a signed list $a_t$ of inside columns with the same four marginals as one $t$. Start with an inside column on the same first coordinate. Correct each differing binary coordinate by one difference of neighbors inside the union. Record the largest positive debit (floored at one) $s_j$ on each column $j$. Fill the population after reserving $192 s_j$ units on column $j$, still requiring every inside column positive. The ledger gives a population for each union at a reserve multiplier at least 192. Replace $a_t$ by one $t$ as many times as prescribed outside. The remaining inside mass at each column is at least one plus 192 minus the number of outsiders added, so all inside prescriptions still fit. Full support on the union lets the ordinary bit differ from the fifth leg.

For instance prescribing 96 clients each at the two tuples of any old size-two forcing set requires exactly 96 exceptions. The stronger lower bound of 7,737 applies to the **fixed** second seven-type population, attained by excluding the 2,632 and 5,105 clients on types 12 and 14. One whole type also suffices under the other tariff, using 9,059 clients at type 21. The first fixed population still has price zero. The new reserve is sufficient across prescriptions, with no assertion of sharpness for the largest admissible total. It preserves the earlier 240 minimal guarantees at zero exceptions and every subsequent one-client guarantee.

A reverse test for attendance is to require lower bounds on actual pair multiplicities at fixed degrees in the multigraph version. The active degrees alone may then miss a condition on repeated singleton clients. Conversely replace the uniform board reserve by one optimal reserve per pair of marginals and test whether the same signed perturbations can attain the first infeasible outsider count.
