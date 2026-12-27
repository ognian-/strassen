# Shortest realizations of named withdrawal histories

Use the [36 shortest physical prefixes](campaign54_priority.md) in the released graph. A slot has a public name, a priority permutation and a shortest prefix supplying its seed and middle operand. A changed priority costs one per adjacent swap from that slot's original order. Distinguish two requirements.

1. For the information actually retained by the named observer, every prefix can be realized at minimum cost, even at the sharp bound on active names.
2. If the **only target at each length** is to make as many names active as possible, the shortest realizations need not extend. On the first six register positions, the smallest unavoidable excess over the best price at some prefix is **9** in reverse order and **16** in chronological order.

Both experiments require actual shortest paths to the common tail in every issued slot. The difference arises from what an alternative history has to preserve.

## A public limit on turnover

Let $t$ be the remaining total number of withdrawals. Each name also has a public counter limiting its remaining withdrawals and replacements. A zero counter freezes the current letter. Replacement uses the same public name and decrements that counter. As at issuance, priority and path choices may repeat. A replacement can be mandatory and immediate. Fresh additions are available as in [LIV](campaign54_withdrawals.md). Counters and live domains are side information.

Write $u_I$ for the union of clause hits with the positions in $I$ removed. For any nonempty live domain the exact information about the present letters needed for all future observations is
\[
  (u_I)_{I\subseteq E,\ |I|\le t},
\]
where $E$ is the set of names with positive counters. The current union is included. This also applies if positions can be deleted without replacement.

Indeed the updated union for any further omissions is the old union dropping the affected original positions, plus every newly specified letter still present. A second use of the same name consumes budget but never reveals more of its original letter. Conversely if two entries disagree, take a differing clause $C$. Replace the indicated letters by a common letter outside $C$ and then append the complement of $C$. The letter exists on the tested alphabet. The minimality of the clause on its physical edge forces that edge in the history that hit $C$ and leaves it absent in the other. The latter graph is a subgraph of the former since all its letters are now included. Thus an edge count suffices. For a finite union system with a universal clause, its value on an empty remaining domain is forced and cannot itself cause a difference.

A clause involving any frozen letter is permanently present. Otherwise the profile reveals its exact hitting set if it has at most $t$ hits. The hit set is the unique least omission making it absent. Say a name is active when it occurs in a nonempty revealed hit set. The sharp upper bound is
\[
                  \min(|E|,tD),
\]
with $D$ the maximum size of a family of letters each having a private clause. A minimal cover of the active names by revealed sets has at most $D$ sets, by choosing a private name from each. Each has size at most $t$. To attain the bound use up to $t$ copies in each private group, with only eligible names there. Use a filler avoiding all the chosen private clauses on every remaining position. The five physical alphabets have fillers. With no global limit and at least one remaining replacement per position, every original letter can still be tested in isolation through these omissions when all names are eligible. A cap of one **per name alone** therefore leaves the full individual-letter cost.

## Realizing every prefix at its price

Fix the private clauses in the [witness ledger](../artifacts/campaign54/essentialslots.json) and assign each name either one of these clauses or no hit on any of them. At each position take a cheapest raw priority and any compatible shortest path producing exactly this pattern. There is such a choice for each group by the private family and filler. In each prefix every designated clause has at most $t$ hits and none frozen. The profile therefore identifies the designated group of every issued slot. A cheaper realization would need a cheaper choice at some individual slot with the same pattern. This is excluded by construction. The same proof works with any prescribed order of public slots. The active count can reach its upper bound at every prefix by filling private groups before using eligible fillers.

For comparison optimize the allocation itself to all nine positions, requiring the maximum active count at the end. Use dynamic programming on the vector of group occupancies with a filler option. The following prices are exact **within the indicated private-clause choices**. Every prefix of the resulting allocation is still cheapest for its own full named profile.

| Rule | $D$ | One remaining withdrawal | Two remaining withdrawals |
|---|---:|---:|---:|
| Unmarked | 5 | 27 | 25 |
| Seed | 5 | 27 | 25 |
| Middle | 5 | 31 | 22 |
| Middle first | 6 | 29 | 24 |
| Seed first | 6 | 36 | 32 |

The proof concerns the prefixes of an issuance sequence with the indicated remaining allowance. Using up one withdrawal changes that allowance. For example start with exactly two identical copies of each member of a maximum family and two total withdrawals. After replacing one name, only the survivor of that pair and the incoming name can be active, since every other letter has a duplicate and only one withdrawal remains. To attain two, the incoming letter needs a hit outside the old union and must avoid at least one private clause of the broken pair. The [independent test](../test_composition55_namepaths.py) finds such a replacement for each of the five witness families with at least two uses per name available initially. This gives a sharp fall from $2D$ to two in this construction. Static attainment does not imply preservation through turnover.

## The stronger active-count test

Take one remaining global withdrawal, all names eligible and each prefix on the first $k$ original positions from the nine. Issue once without rewriting an older name. For $k\le6$ in the two ordered conventions the sharp target is $k$ active names. Thus all issued letters must have private clauses. Every subfamily of a private family also has that property.

| Order | Best at $k=1,2,3,4,5,6$ | Smallest first charge on any successful six | One minimizing sequence of cumulative bills |
|---|---|---:|---|
| Middle first | 0, 0, 1, 3, 9, 18 | 2 | 2, 5, 8, 12, 14, 18 |
| Seed first | 0, 0, 1, 3, 8, 28 | 4 | 4, 10, 15, 19, 23, 28 |

Both displayed paths use only middle labels 2 and 4, with both seeds available. The [archive](../artifacts/campaign55/namepaths.json) supplies each adjacent swap word and physical prefix by seed and middle label. Subtract the first column of prices from each cumulative bill and take the maximum. In both paths the fourth slot is decisive. No other assignment to the six positions has smaller maximum excess. In particular with globally shortest bills required at each length, the failure of extendibility is visible already on looking back at the first charge.

[The search](fiftyfive/namepaths.py) projects the full ordered alphabet onto the LIV irredundant edge clauses. To test a restricted set of **issuing** marks retain that same observer and unrestricted future additions. Recomputing a smaller equivalence for all future queries would be another problem. For an issued family keep its union and the union omitting each individual member. On appending a candidate to every union, reject it if its own omission or any earlier omission now has the full union. Further additions cannot repair this failure.

The [enumeration](fiftyfive/_privatepath.cpp) has two passes.

* On labels 2 and 4, price every private set in every assignment to its first $k$ positions. At length six this gives 88 and eight families respectively. With 2 and 53 instead there are 25,976 and 26,442 at length five but none at six. Taking all six eligible middle labels $2,4,5,6,7,8$ recovers 12,500 and 11,500, the entire LIV census of private sixes. The full letter class determines its middle operand. For each family and all $6!$ assignments compute the cumulative prices by taking the cheapest eligible raw priority per slot. This gives the terminal optimum and minimum maximum excess.
* For lengths three through five test the lower prices over the **entire** alphabet of 36 paths. Each distinct additive letter is charged at least its minimum across the positions being priced. Sort by this lower bound. If the accumulated lower bound plus the remaining count times the next minimum reaches the existing upper price, no new first choice from this suffix can improve it. In building the successor pool retain higher-price letters that could still follow a cheaper one. To speed the exact comparison, tabulate for each partial assignment and each position the least cost leaving that position free. Cost vectors of identical letters under the pricing projection share this calculation. Adding a candidate uses the minimum of these values plus its charge at the free position. A candidate already too expensive in this relaxation cannot occur even later. Only when choosing it next apply the additional bound from the remaining count and its minimum price. The middle-first optimum stays at nine for five positions. In seed-first order the larger alphabet reduces the five-position price from nine to eight. This change affects the comparison at that prefix alone. The six-position optimum and the least maximum excess survive.

The five-position improvement in chronological order uses raw priorities 25, 29, 96, 114, 42 with marks $(9,53),(9,53),(1,2),(1,23),(1,53)$. The individual charges are 3, 2, 0, 2, 1. Its use of 53, which cannot occur in a private six, gives a concrete reason why the cheapest shorter history need not be a prefix.

The physical check reconstructs the least closure by repeated individual pivots and also recovers the old five-swap exchange from 33,106 to 33,124 edges. Thus the two-label pairing detector remains insufficient for attaining the six-group price. This transfers the distinction between changing any observation and paying for a particular operational change from [the equality calendar](campaign55_swapcounts.md). In reverse, testing a full sequence of nested optima exposes a price hidden by a final optimum, as in [the common recombination prefix](campaign55_blindwrites.md).
