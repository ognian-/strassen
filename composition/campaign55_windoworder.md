# Overlap can require five answers and three execution labels

[Producer 41 and the disjoint calculation](campaign54_blocks.md) · [Prediction](fiftyfive/inventory_plan.md) · [Solver](fiftyfive/_windows.py) · [Census](fiftyfive/windoworder.py) · [Responses and prices](../artifacts/campaign55/windoworder.json)

**Even unit displacement in each window can make the two serial orders admit incomparable deadline requests.** On four adjacent positions all seven possible inclusion patterns already occur. There are two ways to ask what a search must retain.

* If the deadline request is seen first and the rule arrives later, five messages can be necessary and always suffice. At fixed length this takes three bits.
* If the rule is known first and the request arrives later, three labels can be necessary. Two yes/no tests of suitably chosen requests suffice to distinguish three distinct rules and one cannot.

A separate calculation below prices the **fixed interval counts** needed to give the first answer. These results have different units. Even the full deadline function may lose the optimum bill.

## The rules

Specify two windows $A,B$ in jobs 43 through 73 of the original signed program. A window is a closed interval with an integer displacement bound. A move permutes the jobs currently in its positions within this bound. A job stays within the window. Keep all other positions fixed.

* In $S$, test every original job against **each** applicable window at its final position. A job in neither stays fixed.
* In $X$, move in $A$ then in $B$. Each displacement is from the position at the start of **that** move. In $Y$, reverse them.

Check the final program. We also check the variant requiring the middle program to be executable. As in LIV the sixteen producers have service dates one more than the running maximum of their positions. The readings in one service tie can be reassigned. For request bit $i+j$, where $j=i$ or $j=i-1$, the producer assigned to read $j$ must be at least the running maximum at $i$ minus eight. Feasibility means satisfying all requested bits, choosing moves and assignments after the request is known. Each letter also denotes its set of feasible requests.

For **arbitrary widths** $S\subseteq X\cap Y$. If a window contains the other, execute the entire simultaneous change in the larger window and use the identity in the smaller. Otherwise the intersection must permute internally by injectivity and equal cardinalities. The two remaining pieces also permute internally. The moves in these three disjoint consecutive pieces can be divided between the two orders, applying the intersection once. Any dependency between pieces is preserved by their position order. Within a piece the middle program uses either the original or the legal final order. This proves inclusion even with the intermediate dependency check. Disjoint intervals give equality in all three modes.

Consequently only the response words $000,010,001,011,111$ are possible, in $(S,X,Y)$ order. For fixed windows the nonempty response fibres are exactly the minimal information for a later choice of rule. Conversely the equivalence classes of rules with equal feasible sets are the minimal information for a later request. Two separating requests always suffice on three distinct functions. Choose one on which any pair differs, then separate the pair still tied.

## All five words on one four-job example

Take $A=(65,68,1)$ and $B=(66,67,1)$. Here are the exact counts among $2^{31}$ requests with the original literal names. Lists are indices of set bits.

| Response | Requests | Example |
| --- | ---: | --- |
| 000 | 2,045,181,952 | 3 |
| 010 | 26,542,080 | 8, 10, 11, 12, 13, 20, 21 |
| 001 | 13,271,040 | 6, 10, 11, 12, 13, 14, 15 |
| 011 | 22,118,400 | 8, 10, 11, 12, 13 |
| 111 | 40,370,176 | empty |

The two middle one-sided examples also identify which of the three sets is in force. The physical prices are identical, $(141,138)$ for capacities two and three above the background. [An independent replay](../test_composition55_windoworder.py) reconstructs the signed programs and actual service ties for this example.

## What appears first

Take every unordered overlapping pair of nontrivial windows, including repeated windows, whose union has two through seven consecutive positions. Order the two triples lexicographically and call the first $A$. Include every placement and every effective positive radius through length minus one. Zero-radius simultaneous restrictions are a different family, since imposing a fixed subinterval inside a moving one can freeze jobs. They are unnecessary for the upper bound. With one such move the two serial orders coincide, so it cannot produce an earlier example of a distinction between the two serial orders.

| Inclusion pattern | Archive key | Cases |
| --- | --- | ---: |
| $S=X=Y$ | `=` | 15,369 |
| $S=X\subsetneq Y$ | `X` | 44 |
| $S=Y\subsetneq X$ | `Y` | 451 |
| $S\subsetneq X=Y$ | `=+` | 3,844 |
| $S\subsetneq X\subsetneq Y$ | `<` | 213 |
| $S\subsetneq Y\subsetneq X$ | `>` | 3,232 |
| $X,Y$ incomparable | `!` | 199 |

At lengths two and three there are 30 and 232 tests. All the first 30 give equality. At three, seven have a strict chain $S\subsetneq Y\subsetneq X$, five have $S=Y\subsetneq X$ and sixteen have $S\subsetneq X=Y$. All seven patterns occur among the 980 four-position tests, including two incomparable pairs. The counts at lengths five through seven are 2,835, 6,500 and 12,775. This goes through the first case of equal deadline decisions with different bills and then one further width. In all 199 incomparable examples every one of the five words occurs. All decisions and prices survive requiring legal intermediate programs. The full [disjoint proof](campaign54_blocks.md) still applies. As an independent calibration 1,428 disjoint pairs of total span at most seven give identical reachable final layouts under all three rules, with decisions in the old census.

## Fixed interval counts

Use [LIV's instrument chosen before four flags](campaign54_blocks.md#what-to-remember-on-this-producer). The word has own bits for slots 2, 3 and 4 followed by occupancy of slots 5 through 15. Its total is free. The public flags are the four cross bits at 1 through 4. A single fixed panel must work for every flag word and every rule. The [prefix-component criterion](campaign54_blocks.md#a-general-criterion-for-fixed-interval-readings) applies to the joint truth vector, and a forward grouping of actual answers independently checks the panel.

| Minimum counts | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Overlapping pairs | 17,779 | 451 | 865 | 1,838 | 1,405 | 790 | 224 |

The three separate minima can all be two while the common minimum is **six**. Take $(66,68,1),(66,71,3)$. The individual panels count slots 4–9 and 5–10 for $S$, 4–12 and 5–13 for $X$, and 4–11 and 5–12 for $Y$. The joint panel counts from slot 4 through each of 4, 9, 10, 11, 12 and 13. The extra four are maximal in this census, attained on 35 pairs. A seven-count example is $(64,65,1),(64,70,3)$.

## Pricing the actual retentions

On 25 overlapping pairs the three complete feasibility decisions are equal and the optimum bills differ. The first seven are at width six. For $A=(55,60,3)$ and $B=(56,60,3)$ the simultaneous test fixes 55. Send jobs 55 through 60 in order to $55,59,60,56,57,58$. The sharp bills are $(78,76)$. Either serial order allows sending them instead to $56,59,60,55,57,58$ by using only $A$. The sharp bills fall to $(77,74)$.

The latter shift matters at the earlier service of position 64. Job 55 is now at 56 and stays fresh at that service. It can expire later without competing for the earlier retained pieces. The archive includes the full signed return paths for both capacities and all three rules. For each of the sixteen dates it reports active retentions, scratch and charged reads from a second forward pass.

## Verification method

For each span enumerate all final permutations as bits of one set. Simultaneous membership uses the two literal position restrictions. For the serial test, process jobs one at a time and keep the set of occupied middle positions. Try every unused middle position reached by the first move and intersect the current bits with the final positions reachable from there by the second. Take unions for identical occupied subsets. This is exact by induction because previously assigned jobs need only be injective in the middle and final injectivity is already built into the bit index. In the tested spans the only possible internal dependencies are $43<45$ and $43<47$ when both names occur. Fix the middle position of 43 in turn and impose the corresponding inequalities. Apply final dependency checks in both versions.

For a fixed final permutation keep the service ties and, in each tie, the multiset of **first service indices of expiry**. Rebuild a signed program and its background trace for each of the 1,206 resulting profiles. Within a tie only its last slot may have a cross deadline at another date. Try each distinct expiry there. On the other slots both payments agree, so choosing the exact stale subset of the required size is sufficient. Combine disjoint ties by products, then take the union over final permutations and keep only minimal failed masks. A request is feasible iff it avoids one of these masks. The solver checks that each minimal mask is unchanged by compressing slots 5–14 to occupancy and expanding back. This certifies the 14-bit instrument and four flags on the **whole** table.

For prices, process the actual slots backwards. When choosing the previous producer, choose its retained count at the same time. It is zero unless the later read expires. Add one scratch for each expired read at the current service, plus all pieces still held including those just chosen. Each expired read costs sixteen minus its own retained amount. On stepping backwards, remove exactly the pieces whose first expiry was now. Before date 50 no changed producer can have expired and from then on the background is constant. Between services live load can only increase as more pieces expire. Consequently the service checks suffice. This calculation preserves repeated reads of the same retention. The old [calendar solver](thirtytwo/returns.py) gave identical census totals and first examples in a separate run. The priced example in the archive reuses that solver and checks scratch again.

The archive groups by the triple of decisions and price pairs and retains the first windows and counts by span. A decision stores its minimal failed masks in compressed four-byte words, its literal success count and its separate panel. Triple rows give the decision indices, inclusion pattern, responses with counts and one request, active cuts and a common panel. Panel indices are zero-based from slot 2. Response codes use weights 1, 2 and 4 on $S,X,Y$.

The five-message and three-label bounds are sharp without a span limit. The seven-count maximum and prevalence data concern only the specified census. Larger spans can include new dependencies. A next test is to let a short hint distinguish two protocols **before** selecting the interval panel, then ask for the remaining label only after the readings. The six-versus-two example tests whether the cost of a late choice behaves like a [reserved compiler route](campaign55_editsquare.md). In reverse test the joint count criterion on the compiler's paid-side decision, where a single cut already predicts the difference. A search using only the cheaper of two panels fails if any same-answer pair demands opposite service.
