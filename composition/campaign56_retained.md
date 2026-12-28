# Twelve active names, one withdrawal and one surviving distinction

**Two is sharp** after either a deletion or a mandatory replacement in each two-order convention. The [prediction](fiftysix/return_predictions.md) of three was false. There is a significant difference between the two contracts. Two can survive a deletion only in a genuinely split family. With all pairs duplicated the deletion leaves just one. In either convention, the sharp initial price of preserving two through a suitable pure deletion is **50 adjacent swaps** over twelve physical slots. At that price the least unavoidable excess above the cheapest extendible prefixes is **one**.

Use the [named profile](campaign55_namepaths.md) with two global withdrawals left. Take each of the nine original slot orders in sequence, then the first three again with fresh names. A replacement has the same name and retains eligibility, so give each name at least two uses initially. Prices count adjacent changes to each raw order at issuance. Every issued item must choose one of the 36 shortest physical prefixes. Only the issued alphabet is restricted in the smaller tests. Future additions keep the full clause observer.

## Why twelve forces six pairs

A name is active when a nonempty revealed clause hits it. With two withdrawals remaining, a clause is revealed exactly when at most two names hit it. A minimal cover of the twelve active names by revealed clauses must have at least six members. Taking a private name from each gives a private family of letters, with that clause witnessing its privacy. The [full LIV census](campaign54_withdrawals.md) bounds this by six. Hence a minimum cover consists of six disjoint pairs, each pair sharing a clause that no other name hits. Every transversal choosing one representative from each pair is a private six. This also shows that a frozen name, which cannot be tested alone by any further withdrawals, precludes twelve active names here.

After a deletion, every active name must have a singleton clause. At most one member of each intact pair can do so. Otherwise those two members together with representatives of the other five pairs, including the survivor of the broken pair, would give a private seven. Include all the active intact names in a transversal $F$, and choose the survivor of the broken pair. Write $U$ for the union of its six letter masks and $P_i$ for the part private to the $i$th. A mask is the set of individual clauses hit.

Any mate $b$ of the $i$th representative must hit at least one clause of $P_i$, leaving some clause of each $P_j$ for $j\ne i$ untouched. Otherwise a private pair would lose its shared witness. If the representative of an intact pair has a singleton after deletion, $b$ must also miss some clause of $P_i$. Call this a split of $P_i$. This test has no assumption that the mate has the same priority order or seed.

## Complete finite obstruction

| Ordered marks | Private sixes | Distinct $(U,\{P_i\})$ | With a split | Split and mate choices |
|---|---:|---:|---:|---:|
| Middle first | 12,500 | 152 | 32 | 74 |
| Seed first | 11,500 | 50 | 32 | 74 |

Two properties hold on the complete [profile list](fiftysix/_privatepanels.txt).

1. At most one of the six parts admits a split. Thus after deletion there are at most two active names, counting the broken-pair survivor.
2. **Every letter outside $U\cup b$ in the sense of adding a new clause hits all of $P_i\setminus b$ for a split mate $b$.** The [replay](fiftysix/retained.py) checks this implication on all 1,188 letters, for each split.

An incoming replacement becomes active only by adding a new clause to the entire eleven-letter union. Consequently it destroys every surviving singleton of an intact pair. If it is inactive the deletion bound still applies. This proves the claimed upper bound under mandatory replacement. The sharp dichotomy concerns individual names. A single scalar count could hide which of two formerly possible hits was lost.

For completeness the replay transposes the original marked edge clauses and selects one six-letter witness per row of the profile list. Number letters by first occurrence as in LIV. For every $P_i$ enumerate all letters contained in $U$ whose intersection with $\bigcup_j P_j$ is exactly $P_i$. Test the Cartesian products for the recorded union and exact private parts. The resulting distinct private sixes attain the full previous upper counts, with every earlier distribution by middle-label count. Thus no other six can be missing unless the earlier census is wrong. The [records](../artifacts/campaign56/retained.json) give the row number within each convention, part, mate, number of private clauses missed, and number of possible letters adding a new clause outside $U\cup b$.

## Exact price and a small physical realization

On every profile admitting a split, the possible agenda sets for the six mates, including the original representatives as options, are in some order
\[
  \{17\},\ \{18\},\ \{19,24\},\ \{20\},\ \{20\},\ \{26\}.
\]
These are the 54 agenda indices computed from 120 raw priorities. In particular a pair giving two active names after deletion forces occupancies $(2,2,2,4,2)$ on the five distinct sets in the display. This is a lower bound before imposing any common realization.

It is attainable in **every order** of those groups. For agendas 17, 18, 19 or 24, and 26 choose seed 1 and middle 2. Either occurrence of the third group can choose 19 or 24 independently. The four agenda-20 positions take the seed and middle pairs
\[
        (9,2),\ (9,2),\ (1,6),\ (1,4).
\]
The two seed-1 positions form the split pair. Withdraw one 17. The remaining 17 and the $(1,6)$ position have singleton clauses. The [independent test](../test_composition56_retained.py) verifies both choices in the third group in all four combinations. It also checks the old duplicate control. For any split and candidate mate in the table, no two middle labels including the mate's suffice to meet all six representative groups of that profile. Thus **three middle labels are necessary** to preserve two names by deletion. With replacement two labels suffice, using duplicate pairs. A sixth private name is already impossible with a single label by the table of private families.

Charge each slot and group its least adjacent-swap cost over raw priorities inducing one of the group's agendas. Keep the cheapest prefix reaching each occupancy vector bounded by the five quotas. Every such prefix can extend. The consecutive minima are
\[
 4,\ 9,\ 12,\ 16,\ 20,\ 24,\ 27,\ 29,\ 32,\ 38,\ 44,\ 50 .
\]
Rejecting entries above these respective prices makes completion impossible. Allowing one extra at any prefix permits a terminal optimum. One sequence of cumulative bills is
\[
 4,\ 10,\ 13,\ 17,\ 21,\ 24,\ 28,\ 30,\ 33,\ 39,\ 45,\ 50 .
\]
Slots counted from zero, delete 1, leaving 9 and 10 active. Replacing it by agenda 18, middle 4 and seed 1 preserves both, at one adjacent swap from the retired priority. Replacing it by agenda 6, middle 2 and seed 9 instead costs four swaps from that priority, activating 1 and 10. The alternative direct charges from slot 1's original order are seven and two respectively. The 50 concerns issuance and deletion alone. We make no minimum-price claim for the broader replacement target.

This sharpens the [length-six prefix experiment](campaign55_namepaths.md#the-stronger-active-count-test). A future erasure can impose a much tighter support restriction than present activity alone. The simultaneous private-part test can also be used on [mixed receipts](campaign56_mixedlegs.md). Check whether a new contributing license necessarily eliminates an incumbent's last unique improvement. A coexisting independent gain is a direct falsifier. The analogous question with arbitrary frozen replacement quotas, or two successive forced replacements from a larger initial family, is open.
