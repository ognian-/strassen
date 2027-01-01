# A sharp reserve and the first repeated clients

[Forecast](campaign63_rightsets_predictions.md) · [Original physical and projected exception tariffs](campaign62_rightsets_quotas.md) · [Checks](sixtythree/rightsets_reserve.py) · [Couplings, margins and attendance](../artifacts/campaign63/rightsets_reserve.json)

## All prescriptions of total at most 2,337

On board 000 retain all 51,768 clients, the [eight maximal masks](campaign61_rightsets_allowance.md), the fixed marginals and the 2,645,120 objective. Number tuples by $8a+4j+2k+l$ as before. Let $A$ denote $a=1$. Given prescribed minimum counts $m_t$ with total $m$, minimize physical exceptions across completing populations to admit a different ordinary bit up to exchange. The old formula
$$
      \min_{U}\sum_{t\notin U}m_t
$$
over the eight losing unions holds **uniformly through 2,337, and fails at 2,338**. Previously 192 were guaranteed.

Read each union as imposing an implication on a single trigger. All required coordinates differ from the trigger and from each other. The difference between the mass available for a required event and the trigger mass is its slack.

| Pair | Trigger | Required | Slacks | Two labels can split or break fifth parity at |
|---|---|---|---|---|
|0,5|$k=0$|$A$|6,976|8 and 2|
|1,3|$l=0$|$j=0$|4,044|1|
|1,4|$j=1$|$k=1$|13,357|0 and 6|
|1,6|$j=1$|$\neg A$|6,381|0 and 4|
|2,5|$l=1$|$\neg A,k=1$|2,337 and 9,313|2|
|3,4|$l=0$|$j=1,k=1$|5,716 and 19,073|7|
|3,5|$l=0$|$\neg A,k=1$|12,097 and 19,073|3|
|3,6|$l=0$|$\neg A,j=1$|12,097 and 5,716|5|

For the lower bound the complements of unions 2,5 and 3,5 are disjoint, so the proposed price is at most $m/2$. By the [prior capacity bounds](campaign62_rightsets_quotas.md#a-uniform-reserve-for-192-physical-exceptions-on-000) every pair outside the eight and their subsets misses at least 2,021 clients, except the pair forcing fifth parity. A union contained in one listed union cannot beat its price.

For attainment remove the prescribed clients from the marginals, leaving the prescribed outsiders as exceptions. Each removed unit decreases any slack by at most one. Reserve the witness clients in the final column as additional ordinary clients. A singleton there lies in both masks, so its assignment may break the fifth bit. Two entries have equal fifth parity on opposite masks. All elementary counts remain positive and the implication slacks remain nonnegative with just one potential exception. For pair 2,5 the first slack can be zero before reserving type 2 only if $m=2337$ entirely on $\neg A,l=0$. In that case pair 1,6 also covers all the prescriptions, so use it instead.

An integral fill now needs no adjustment algorithm. Choose a set of remaining positions of the trigger size. Place each required event on those positions first and distribute the rest independently. Fill all unrelated coordinates freely, distributing the non-$A$ positions among the three actual values in their prescribed numbers. Every new row lies inside the designated union. At least two ordinary clients remain. This proves attainment including equality in the smallest slack.

For sharpness prescribe type 4 with mass 2,337 and type 12 once. Only 2,5 covers both among the eight. Any zero-exception realization must consequently use that union or a subset. Its $l=1$ entries consume 30,764 non-$A$ positions, leaving exactly 2,337 non-$A$ positions at $l=0$. These are all type 4 with $k=0$. Thus masks 2 and 5 have no common occupied type, forcing fifth parity. The other mask pairs outside the eight were already excluded by capacity, and containment here cannot rescue the bit. One exception, type 12, suffices with 1,6 by the same fill argument.

**The whole-type tariff has different minimizers.** Prescribe one of each tuple with $a\ne0$ and one type 7. The eight unions miss at least four distinct prescribed types. Yet pair 0,7 pays one type on an actual completion. Give type 7 all 14,118 clients at $a=0$. Fill the other three groups retaining all 24 tuples as in the ledger. A zero-type solution is impossible by the physical lower bound. This gap of three between the eight-union type prediction and the attained one is largest possible, since 1,6 misses only four types and any prescription fully covered by a listed union in the reserve range has price zero. The fixed seven-type controls still cost $(0,0)$ and $(7737,1)$ under physical and whole-type tariffs.

## Nonuniform attendance and repeated edges

On the eighteen-game problem preserve three horizons, the actual first measurement, the two timing conventions and all physical rival encoders. There is **no** nonuniform simple graph causing different physical and projected prices, even with isolated vertices. The [minimal missed sets](campaign62_rightsets_quotas.md#prescribed-attendance-on-the-153-clients) consist entirely of the fifteen distinct active pairs. This also handles a game with many appearances beside inactive partners. Singleton representatives never enter a minimal missed set.

Allow multiple occurrences of the same physical pair, each paid separately under the physical tariff. A projected payment still exempts every copy of the active pair. The first divergence costs **eight appearances** for projected price one, or **twelve** for projected price two, at every horizon and both timings. The same minima hold with all six active vertices represented. For example take
$$
(22,135)^2,(22,137),(48,137),(48,172),(89,172),(135,172)^2 .
$$
The superscripts denote copies. In sorted game order the degrees are $3,2,1,4,2,4$. Projected price one becomes physical price two. If every active pair is required, the full simple graph has two disjoint tight missed sets, namely the edge pairs meeting 135 from 22,48 and meeting 172 from 135,137. Doubling one edge in each suffices for three rather than two physical exceptions and is necessary.

For the minimal counts enumerate all $2^{15}$ active supports. At positive projected price, each tight missed set must acquire an extra physical occurrence. Find a smallest edge set meeting all those tight sets, allowing just one repetition of each chosen edge, sufficient by definition. Every other missed set was already expensive enough. Inactive edges can be discarded for this minimum. This is a converse use of the compulsory-set test in the [command experiment](campaign63_rightsets_signal.md).

Both examples with full active attendance retain the earlier contrast when the client is hidden. At three losses a common domain selected before seeing either bin singles out 1011. Per-bin selection permits 887 by choosing the two domains of sites 0 and 6, and also 1011 by keeping domain three for sites 7 and 6. The conflict on 137 and 172 at loss 63 survives when multiplicity is hidden. Every active game is present so a hidden common policy faces their whole union, irrespective of how often each is paired. With disclosure these are the two separately tested encoder families above.

A next test would determine the sharp reserve when the joint $(j,l)$ counts are fixed too, and carry the first failed implication to attendance with prescribed partner counts. Conversely require a lower bound on each active edge and charge a repeated exception only up to the number of seats that were actually distinguished at service.
