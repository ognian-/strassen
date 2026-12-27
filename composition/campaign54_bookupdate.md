# LIV · Which pilot directories survive an append?

[Precommitment](campaign54_bookupdateplan.md) · [Reduced pilot](campaign54_bytebook.md#a-second-proof-through-unions) · [Evidence](../artifacts/campaign54/bookupdate.json) · [Sweep](fiftyfour/_bookupdate.py) · [Files and certificates](fiftyfour/bookupdate.py) · [Checks](../test_composition54_bookupdate.py)

**Six old optima suffice to offer a survivor for any single serviceable request. Preserving all jointly serviceable sets of requests takes 143 fixed selector bits. Identifying the actual optimum by its future answers takes 146.** Measuring whole bytes collapses all three distinctions for one append.

## Contract

Use only the pilot's 3,405 active entries $A$ in the two-byte range. Give twelve bits to a chosen subset $T$ and thirteen to $L=A\setminus J$, where $J$ is the integer union of the radius-one intervals around $T$. Use canonical addresses and the pilot's tagged literal and signed gamma. Keep the **reduced** problem before upgrades, at fixed Kraft load $S=4|T|+2|L|=12,418$ in units of $2^{-14}$. Both the installed code and all challengers obey this rule.

Start from the entire ordered two-byte census, optimally encoded. Append one more copy of a disclosed word $x$ from that same census. Keep the old directory and every old body bit, reopen final padding and emit the cheapest next record. The directory **survives** if this is as short in bits as a complete re-encoding under any allowed directory. We compare storage with what a rewrite could achieve. No rewrite time or choice of a new directory is hidden inside that append. The framing supplies the operation and record count.

| Possible update words | Every optimum survives | Some but not all | No optimum survives |
| --- | ---: | ---: | ---: |
| Active entries | 2,959 | 347 | 99 |
| All two-byte words | 64,873 | 564 | 99 |

For each partially surviving word `partial` gives the exact number of surviving old directories. The keys of `changes` are precisely the 99 failures. Every remaining word keeps all directories. The number of failed requests per individual directory ranges from 280 to 288 on the active entries and 387 to 395 overall. The archive gives the complete distributions.

## Why the count is exact

Against a 17-bit tagged literal the saving $g(x)$ is 3 on $T$, 2 on $L$, 1 on $J\setminus T$ and 0 elsewhere. Write $G=\sum_xg(x)$. The unconstrained maximum of $U=6G-5S$ is 29,512. All its maximizers have the required load, hence $G=15,267$. At that load every other directory has an integral old loss of at least one bit.

Split the active entries across gaps of at least three. Their intervals cannot overlap across these cuts. Within a group, append successive binary choices of membership in $T$, forcing zeros outside the active set. The latest three bits determine the middle position's saving and load contribution. Add six times the former less five times the latter and keep every maximizing history per last pair. With zero boundary bits this yields the following distribution. Direct union counts verify every local maximizer and the unique local load in each group.

| Local optima | 1 | 2 | 3 | 120 | 21,840 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Groups | 2,572 | 116 | 5 | 1 | 1 |

The product of local counts is the pilot's $Q=52,907,793,607,425,320,455,539,393,943,162,667,296,358,400$. For a request, first maximize $g(x)$ **among those old ties**. If $x$ is inactive, even a new directory can gain at most one, so it cannot strictly improve. If $x$ is active and the old best is at least two, the same argument applies because three is the ceiling. Count local winners and multiply by the other groups' counts. Multiplying the local polynomials with one monomial per directory, its degree the number of local misses, gives the individual-directory distribution after adding the 99 unavoidable misses.

The only remaining case is an active word with old best one. A strict improvement requires selecting it at twelve bits and losing exactly one old bit, equivalently six units of $U$ at unchanged total load. Repeat the sweep by load with this selection forced, keeping a best witness per load. Combine groups by adding load changes and score deficits. Local deficits are nonnegative, so discarding totals above six is exact. All 99 eligible words admit a strict improvement, each by one bit. The stored replacement subsets can be checked directly.

**Ten repairs necessarily touch a second group.** For example 142 lies in the group starting at 141. Replacing $\{141,145,148\}$ by $\{142,145,148\}$ changes load and score by $(-2,-2)$. The only other load change possible with 142 selected and deficit at most six is $+2$. Zero is impossible. A single alternate subset in the group starting at 2 contributes $(+2,-4)$ and compensates *all ten* such requests. The others admit one-group changes. These are counts of changed subsets. Canonical code assignments elsewhere can move during a rewrite.

For a physical example, append 3. An old optimum needs 16 new bits. Starting from byte 137,355, zero-based, replace the terminal `f8` by `fc0018`. The original five high bits remain. The challenger loses one old bit and needs only fourteen new bits, giving 1,098,860 against 1,098,861. Both occupy **137,358 bytes**. Indeed the old bit price is 1,098,845 and every appended record uses 14 through 17 bits. Even a rewrite cannot go below the old optimum plus 14. The whole interval rounds to those same bytes. Thus all old directories survive every one-word update under byte accounting.

## Three different prices for future decisions

1. **One disclosed request.** No old optimum can serve two of $4,7,10,13,29,30$. Among the first group's 21,840 possibilities each of the first four requests has 2,520 survivors and each of the last two has 1,680. Their six sets are disjoint. Conversely, for each group choose local optima successively covering as many uncovered serviceable requests as possible. The actual lists take six slots in the first group, four in the second, two in 121 groups and one elsewhere. Cycle each list to six and concatenate corresponding local choices across groups. These six global witnesses prove the upper bound. The replay emits and independently reads a full census and the corresponding append for each. The same lower and upper bounds hold for active requests alone.

2. **All disclosed sets of alternatives.** Call a set serviceable if one old directory survives every alternative separately from the original start. Each inclusion-maximal serviceable set needs a separate representative, and choosing one per maximal set suffices. Groups are independent. In each domain the number of such representatives is exactly
$$
       9680\cdot88\cdot 2^{118}\cdot3^3
       =7,642,954,637,523,603,475,927,058,292,047,158,884,433,920.
$$
This takes 143 fixed bits. The [tests](../test_composition54_bookupdate.py) count undominated response sets by intersecting the columns of all requests an optimum serves.

3. **Exact answers for a particular old directory.** Any two different $T$ differ at an active request. The one containing it achieves three, hence survives, and the other does strictly worse. All $Q$ answer patterns differ. Naming one costs 146 fixed bits.

These selector lengths assume the receiver knows the menus. Selection before encoding is possible. Selection after an append request without rewriting requires already having the corresponding old stream too. Six replicated census bodies alone occupy 824,136 bytes. Three bits naming an option cannot transform an already encoded history.

## Precisely where pairwise decisions stop working

Discard the 99 impossible singletons. Among active requests, 441 pairs fail. Every larger obstruction contains such a pair. With the full word alphabet, there are 759 failing pairs and **twelve additional minimal triples**. For example, on the group $(258,259,261,262)$ the three optimal subsets have the following answers.

| Twelve-bit names | 257 | 260 | 262 |
| --- | --- | --- | --- |
| 258, 261 | Yes | Yes | No |
| 258, 262 | Yes | No | Yes |
| 259, 262 | No | Yes | Yes |

For the two largest families build the graph connecting two requests when their survivor sets intersect. Enumerate maximal cliques by branching on candidates outside a pivot's open neighbourhood, moving each tried vertex to the excluded list to avoid repetition. Any maximal extension contains the pivot or a non-neighbour. Every maximal clique has nonempty total intersection, giving 9,680 and 88 maximal serviceable sets. In every remaining group there are at most three optima. A minimal failure of size $k$ needs $k$ distinct witnesses for the subfamilies omitting one member. Thus exhaustive pair and triple intersections settle every remaining case. A minimal obstruction cannot cross groups.

This is a transfer from [counted histories](campaign54_trees.md) to [union decisions](campaign53_decisions.md) and back. A count of maximizing prefixes can retain vastly more distinctions than a single disclosed decision requires. Enlarging only the observation domain raises the exact obstruction size from two to three while preserving both the six-slot and 143-bit prices. Next test an irrevocable **second** append, with the old padding residue and the physically available histories both retained. Today's sets of alternatives always start afresh.

Replay with `python -B -m composition.campaign54 bookupdate` and `python -B -m unittest test_composition54_bookupdate`. The [archive](../artifacts/campaign54/bookupdate.json) includes a full six-slot prescription, the exceptional requests, compensation certificates, recording boundaries and stream digests. The measured question uses an installed public directory, no additional entries and the fixed reduced capacity. Other grammars and variable capacities need separate calculations.
