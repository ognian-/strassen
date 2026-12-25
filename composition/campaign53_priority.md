# Campaign LIII · Which priority information survives further additions?

[All physical closures](../artifacts/campaign53/orders.json) · [Prices and witnesses](../artifacts/campaign53/ordercost.json) · [Multiplicity](../artifacts/campaign53/multiplicity.json) · [Independent replay](../artifacts/campaign53/simplicial.json) · [Earlier restrictions](campaign52_interactions.md#order-and-physical-identity)

## An exact path test

Release both alternating positions in the two [coupled operation graphs](thirtyeight/links.py). The graphs coincide including the labels, both seeds, the registered crossing and the absorbing set. The closure calculation uses all 287 vertices, including delivery sites. It starts with 6,830 undirected edges. A vertex consists of a saved operand and a five-letter word, formed by inserting reload symbol 0 into the four-operation order. There are 16 distinct words. Each word class is a clique.

A priority is a permutation of the five letters. It orders words lexicographically by positions in this permutation. Keep [LII's nine active slots](fiftytwo/priority.py), the 16 restrictions of 39,324 input priorities with mask 508 removed. In each slot permit any adjacent priority swaps. If two neighbors of a pivot are both lower under a **single** resulting priority, add their edge. Iterate to the least fixed point. The nine edited slots need not be distinct.

**Path convention.** The problem left the physical path statistic open. Use the [two free prefixes](campaign53_services.md) to the same registered tail, then the common crossing. In each slot remember the saved operand on the first vertex, 1 or 9. On word ties favor this operand and then prefer smaller labels. There are 18 shortest two-step free prefixes per seed. The mark-1 case is precisely the old tie order. The calculation charges swaps separately from those prefixes. The path rule and the [prediction](fiftythree/prospective.md#priority-transport-after-opening-both-slots) were fixed after studying unmarked priorities. The result below is specific to this rule.

**Criterion.** A priority set on words alone fails to determine the physical closure exactly when every priority puts 19 before both 0 and 26. Equivalently, every priority ranks word 12, $(26,0,19,20,24)$, last. In that case the physical closure with only mark 9 has **12 more edges** than with only 1. Using both adds **42** to the old count. Otherwise the path marks have no effect. In particular the set of word orders and the separate set of marks always suffice. The forecast that matching marks to individual orders would still be needed fails.

There are 40 raw priorities out of 120, or 18 induced word orders out of 54, with word 12 last. Exactly $40^9$ named endpoint tuples have the sensitivity. The first such tuple costs **13** adjacent swaps. In each of the first four slots move 19 left twice, in the remaining five move it left once. Each of the 13 required inversions has to be changed. The three resulting edge counts are 26,638, 26,650 and 26,680.

### Where the 12 and 42 come from

Only word 12 contains either remembered operand. When every priority ranks it last, external pivots cannot create an edge incident to this clique. For a fixed outside vertex already touching it, the only enlargement inside the clique is downward closure in the tie orders. Conversely, all outside vertices that touch the clique become mutually adjacent. They share a lowest neighbor for any one retained tie order. The outside closure therefore does not depend on these ties.

Word 13 already touches the whole clique. The only other incident word classes are 2 and 9, joined initially by equal-operand edges where the operand is present on both sides. For each of these two external words, the six relevant saved operands are $2,4,5,6,7,8$. Moving 9 to the lowest rank gives each of them one more neighbor. Using both orders first adds 9, then fills everything up to 9 in the numeric order. The increments per word sum to $6+5+4+3+2+1=21$. Larger saved operands already see the whole changing prefix.

For the converse the complete fixed-point test below checks all word-order sets, including arbitrary sizes. The path statistic factors because **every** set of orders preserving a reachable graph is a Cartesian product of a word-order set and a mark set. Moreover every restriction to just one mark has its word component contained in the 18 special orders. Thus when any chosen priority fails the last-word test the candidates for the least containing graph are identical for every assignment of marks.

## A current closure is insufficient for future priorities

Use the following unmarked priorities. Either pair $A,B$ or $A',B$ gives exactly the same 25,237-edge graph. Appending $C$ gives 26,677 and 26,389 edges respectively.

| Name | Priority in increasing order |
| --- | --- |
| $A$ | 19, 0, 20, 24, 26 |
| $A'$ | 0, 19, 20, 24, 26 |
| $B$ | 20, 0, 19, 24, 26 |
| $C$ | 20, 24, 0, 19, 26 |

This concerns adding a priority while retaining the old ones. Repeating an existing order can fill unused slots. A replacement or removal is a different question.

For a graph $H$ write $M(H)$ for all single marked orders that would leave it unchanged. For a family $S$ write $C(S)$ for the physical closure from the initial graph. Retain the following bit vector, indexed by **reachable graphs** including the initial one,
$$
 P(S)_H=[S\subseteq M(H)] .
$$
Under addition of more orders these vectors intersect. Among the set bits, the unique least graph by inclusion is $C(S)$. Indeed $C(S)$ itself is stable under every order of $S$. Every other such graph contains the entire derivation.

These vectors give the **coarsest exact equivalence for all future additions**, even for an observer asking only for the edge count. If the vectors differ at $H$, append a generating family of $H$. One history then gives exactly $H$. The other gives a strict supergraph because it includes an order violating $H$. Five additional marked orders always suffice for this separation.

| Quantity | Old ties | Path-dependent ties |
| --- | ---: | ---: |
| Input order symbols after comparing words | 54 | 108 |
| Distinct single-symbol behaviors under further additions | 48 | 66 |
| Physical closures from nonempty sets | 692 | 978 |
| Different edge counts from nonempty sets | 650 | 914 |
| Continuation classes including the empty history | 822 | 1,160 |
| New classes first reached at lengths 0,1,2,3,4 | 1,48,474,285,14 | 1,66,694,385,14 |
| Classes of size 1,2,3,4,5,6 when projecting continuation states onto current graphs | 603,63,20,4,1,2 | 855,89,22,8,1,4 |

Thus fixed-length binary names for the current graph need ten bits in both cases. The marked update problem needs eleven. Merely deleting input membership bits cannot accomplish this compression. For each of the 108 symbols $i$, the [ledger](../artifacts/campaign53/ordercost.json) gives a symbol $j$ for which $\{j\}$ and $\{j,i\}$ differ already in edge count. The indistinguishability of some **single** symbols permits taking an OR of their bits.

## Exhausting the fixed points without assuming a small search depth

The [grouped calculation](fiftythree/orders.cpp) stores actual incidence matrices between all word cliques. For three distinct word classes, compose through a pivot class if some retained priority puts both outside words lower. This adds exactly the pairs with a common physical neighbor in that class. If one neighbor shares the pivot word, extend the other vertex's incidence row by a downward prefix in each eligible tie order. The two remaining cases are within a clique and already present. Affected blocks return to the work list until there are no more additions. Comparing full physical matrices distinguishes graphs of the same size.

**Finding a complete catalogue.** Begin with empty, singleton, pair and full inputs. Given a candidate graph $H$ with stable mask $M$, any input picking $H$ as a smallest candidate by edge count must lie within $M$ and hit
$$
 M\setminus M(K)
$$
for every different candidate $K$ with no more edges. Keep only inclusion-minimal nonempty deficits. Enumerate their minimal hitting sets by choosing a hit in a smallest unmet deficit and excluding earlier choices in that branch. When a chosen symbol loses its last private deficit it can never become indispensable further down that branch. At a leaf compute the actual physical closure. It lies inside $H$. If it is smaller, add it to the catalogue and repeat. Once all the minimal hitting sets force $H$, all their supersets in $M$ do so by monotonicity. A later smaller candidate cannot cover any of these verified hitting sets. The catalogue eventually contains a candidate for every input because the complete graph is present. If two minimal edge counts tie for an input, their actual closure is either a smaller candidate or both graphs are equal. The independent verification below also checks the tie case by using a fixed total order of candidates.

**Second proof.** [The verifier](fiftythree/simplicial.py) reconstructs all initial edges and priority rankings on individual physical vertices. For a single strict order process pivots from greatest to least. Among the lower neighbors of a pivot join their greatest member to all the others. Those remaining vertices become a clique by the same argument when this greatest member is processed, inducting on the remaining order. Every added edge is legal. Iterate full sweeps until stable. The [separate implementation](fiftythree/simplicial.cpp) reconstructs each catalogue graph from its named orders and directly checks all 105,732 single-order stability claims.

To verify coverage, extend increasingly numbered sets as long as *each* single deletion changes the vector $P$. If deletion of $i$ preserves $P$, it will still do so after any further additions, by intersection. Thus every set has a checked subset with the same vector. For these checked subsets the individual-vertex calculation verifies the actual graph against the first set bit of $P$. For every omitted superset all added orders preserve that graph, proving equality by monotonicity. This proof uses neither the original deficit recursion nor a conjectured depth cutoff.

| Size | Profile changes on every deletion | Physical closure changes on every deletion |
| ---: | ---: | ---: |
| 1 | 108 | 108 |
| 2 | 5,706 | 5,706 |
| 3 | 86,590 | 85,006 |
| 4 | 42,698 | 37,868 |
| 5 | 1,364 | 1,232 |
| 6 or more | 0 | 0 |

A set of five can therefore require all five if the only permitted simplification is deletion, even though every continuation class has some representative of size at most four. The [archive](../artifacts/campaign53/simplicial.json) records 136,466 nonempty sets checked by the second proof. Finally, [intersect the masks](fiftythree/orders.py) for the all-1 and all-9 choices in parallel. There are 652 unmarked nonempty profiles outside the special case and 169 in it. The special profiles give 143 distinct triples of closures. All other profiles give identical closures across the three path choices.


## Prices and multiplicity

There are three different objects to count. The first is a physical graph. The second is an exact **support**, the set of occupied symbols, after removing duplicates. The third is a nine-tuple of actual edited priorities with one mark per slot in the marked case. For a prescribed graph or support, minimize the total adjacent swaps in the nine slots. The counts in the next table concern minimizing **endpoint tuples**. They count one canonical free prefix per seed.

| Objective or population | Old ties | Path-dependent ties |
| --- | ---: | ---: |
| All named tuples before minimizing | $120^9$ | $240^9$ |
| Sum of minimizing counts over graphs | 18,136 | 9,285,632 |
| Greatest of the graph minimum swap costs | 70 | 70 |
| Exact nonempty supports of size at most nine | 6,564,834,825 | 4,293,335,321,940 |
| Sum of minimizing counts over exact supports | 372,529,011,460 | 315,373,278,935,680 |
| Supports with a unique minimizing tuple | 71,092,451 | 28,622,655,660 |
| Greatest minimizing count on a single support | 134,016 | 362,880 |

**Graph prices.** For each slot and induced word order compute all raw priority distances by counting inversions. Each of the $9\cdot54$ choices has exactly one nearest permutation. Propagate costs and counts on the pair of profiles for marks 1 and 9. On ties sum counts. A larger cost at the same profile cannot help later. At the end take the first bit for all-1, all-9 and their intersection for both. The numbers of mark assignments are $1,1,510$ since paths were chosen independently in the nine slots. Aggregate equal graphs once more by minimum cost. The unedited graph has 38,569 edges. The complete graph first occurs at cost one, in seven unmarked and 3,584 marked tuples.

[The slot calculation](fiftythree/ordercost.py) also counts shortest swap words by recursing on all choices that remove one inversion. One convention executes the slots in order. A second allows arbitrary interleavings. When combining lengths $c,d$ multiply by $\binom{c+d}d$ for the second convention. Neither convention charges additional priority swaps for selecting the path seed. To count all shortest physical prefixes instead of one per mark multiply by $18^9$. Each prefix to $x$ uses two actual free steps. The subsequent registered crossing is a separate service. The [tables](../artifacts/campaign53/ordercost.json) give graph index, minimum swaps, minimizing tuples, shortest grouped and interleaved swap histories at that minimum, all endpoint tuples and all grouped shortest histories to those tuples.

### How to price every exact support

For each of 54 order types subtract the least cost across the nine starting slots from its nine-entry column, retaining that offset. Only **24 normalized columns** remain. The mark duplicates a column. Every order support of size at most nine is feasible. A tuple inducing that exact support is a surjection from named slots to its distinct symbols.

1. For each sorted multiset of nine normalized columns compute the minimum bijection cost and its multiplicity. Give even identical copies distinct positions. To insert a column into a partial multiset, try every destination slot in the current slot subset, looking up the preceding minimum on the subset without that slot. For sorted zero-based types $t_i$, store completed multisets at $\sum_{i=0}^8\binom{t_i+i}{i+1}$. These are the colexicographic ranks of the strictly increasing indices $t_i+i$. There are $\binom{32}9=28,048,800$ entries.
2. For $k$ distinct required symbols, distribute nine copies with $r_i\ge1$ copies of symbol $i$. There are $\binom8{k-1}\le70$ distributions. For each one add $\sum r_i b_i$ to the normalized bijection cost, where $b_i$ are the retained offsets. Divide its minimizing count by $\prod r_i!$. This division identifies the artificial names of copies of the **same required symbol**. It preserves the names of different symbols with identical cost columns. Each surjection occurs for its unique multiplicity vector. Minimize over these vectors and sum counts at the minimum.
3. For each of the 54 orders, request zero, one or both marks. The two ways of requesting one have the same prices and multiplicities. Within a normalized type group together choices giving the same sorted offset list and number of doubled orders. Multiply by their exact counts. When the total support size is $k$ with $d$ orders doubled, the multiplier for the still unnamed single marks is $2^{k-2d}$. The undoubled part without this multiplier gives the old-tie experiment.

[The enumeration](fiftythree/surjections.cpp) gives a histogram indexed by $k,d$ and minimum cost. [The validation](fiftythree/multiplicity.py) checks total counts at every size against $\binom{54}k$ and $\binom{108}k$. It reconstructs a maximizing example in each of the 29 size and doubling cases and checks it by a separate occupied-set recursion in named slot order. For example, taking both marks on orders $0,10,27,30$ costs 33 swaps and admits 362,880 minimizing tuples. All supports of size two also pass an independent direct calculation.

### Evidence conventions

Word and priority numbers are zero-based. The 16 words are sorted lexicographically. Sort the 54 induced permutations of these word numbers lexicographically for the symbol numbers. Add 54 for mark 9. The [catalogue](../artifacts/campaign53/orders.json) rows give the number of missing edges out of 41,041, two 54-bit masks generating the graph, two masks of orders preserving it and six counts of minimal generating sets by size 0 through 5. Word permutations and raw priority assignments are in the [price archive](../artifacts/campaign53/ordercost.json). The support [histogram](../artifacts/campaign53/multiplicity.json) records the pattern count, total minimizing count, number attaining multiplicity one and maximum multiplicity **before** the single-mark multiplier. The by-size totals already include that multiplier.

The continuation proof allows further additions with no cap. The cost and multiplicity experiments hold the nine named slots fixed. A larger history space in which priorities can change at successive pivots, or paths can impose other tie orders, requires a new closure rule.
