# Campaign LIV · When a priority must travel with its path

[Physical instance and preceding result](campaign53_priority.md) · [Withdrawal theorem](campaign54_withdrawals.md) · [Edge conditions](../artifacts/campaign54/priorityclauses.json) · [Exact memory](../artifacts/campaign54/pathmemory.json) · [Individual vertices](../artifacts/campaign54/pathaudit.json)

In the released 287-vertex service graph there are 36 actual shortest free prefixes to the common tail. Each passes through a seed $s$ in word 12, an operand $m$ in word 13 and the same vertex in word 14. There are exactly two seeds, 1 and 9. Both permit all 18 values
$$
m\in\{2,4,5,6,7,8,10,12,13,14,15,16,17,18,21,22,23,53\}.
$$
We [rebuild the free paths](fiftythree/_priority.py) in each of the nine named slots. As in LIII, the path choices are independent of the adjacent swaps in the priority. Order words by the lexicographic priority on the five letters. Within each word, move the listed operands to the front in the stated order if present, retaining smaller labels first for the rest. The first is lowest. A pivot joins two lower neighbors if **one** retained order puts both lower. Iterate from 6,830 undirected edges to the least closed graph. Orders and vertices may repeat in different slots.

## A five-swap pairing effect

Edit the nine priorities to raw indices $96,97,96,97,102,103,104,104,93$ in the sorted list of 120 permutations. The corresponding indices in the 54 sorted word orders are $31,31,31,31,45,45,49,49,52$. Favor the middle operand. Set it to 2 in the first eight slots and 53 in the last. Exchanging the marks of the first and last slots changes **33,106 edges to 33,124**. The orders, the multiset of marks and the price of five swaps all stay fixed. The same counts hold with either two-operand convention when all seeds are 1.

Among the $120^9$ raw endpoint lists, **13,559,080,091,610,540** allow a pairing effect. Exactly six cost five swaps, with six grouped and 600 interleaved shortest swap histories. None is cheaper. Allowing a change of marks without preserving their multiset raises the population to 13,860,261,583,986,870 with eight lists, eight grouped histories and 720 interleavings at five. The seed by itself has $40^9$ sensitive lists, first at 13 swaps, with no pairing effect.

These numbers count lists of priority endpoints admitting some such change. They do not weight a list by its number of successful path assignments.

### A two-mark theorem for every length

Fix any nonempty list of word orders. Ask whether **some** assignment of the permitted marks can be changed to affect the closure. Ask separately whether this can be done by exchanging two marks. For the middle operand, the chronological pair $(s,m)$ and the reverse pair $(m,s)$, the following statements hold on this graph.

* At every length, the two middle operands 2 and 53 with seed fixed to 1 suffice to witness either effect whenever it is possible for the current graph or the state under future additions.
* From length **three** on they also suffice for the current edge count. The lists sensitive for graphs, counts and future additions then agree, separately for changes and for exchanges.
* At length two, 2,486 ordered pairs of the 54 orders admit an exchange changing the graph. For the middle or reverse convention **335 unordered pairs** never change their edge count under any exchange. For the chronological rule there are **178**. The binary choices detect all count-sensitive exchanges at length two. With one order, all 54 can change count using the full set of marks. Seven require more choice than the particular pair 2 and 53. The [exception lists](../artifacts/campaign54/binaryswap.json) distinguish the full and binary alphabets.

Thus the theorem concerns detection of sensitivity, with a choice of witnesses. It does not compress an unknown path into one bit. [The named withdrawal problem](campaign54_withdrawals.md) gives another way to see the distinction.

## Exact closure and minimum memory

Write one letter for a word order with a particular tie rule. Each potential physical edge is a monotone Boolean function of the selected letters. Store a conjunction of positive clauses. A clause is a set of letters, satisfied by selecting at least one of its members. An empty conjunction is true and an empty clause is false. After each operation discard supersets of other clauses. Conjunction concatenates the lists, disjunction takes pairwise unions before minimization. The [symbolic calculation](fiftyfour/priorityclauses.py) uses all five conventions in one alphabet. There are 74 different tie lists after simplifying $(1)$ to the empty list and $(m,1)$ to $(m)$.

Here is why the three fixed points compute the physical graph. Each word is already a clique. If a third word $h$ is higher than both endpoint words for a selected order, any endpoints that touch $h$ acquire a common neighbor there. Each existing neighbor other than the lowest member can serve as pivot to connect its endpoint to that lowest member. The common neighbor now supplies the required pivot.

1. Compute which pairs of word cliques touch. Close under triangles through a common higher word.
2. Compute which individual vertices touch each word. If $a$ touches a higher word which touches the desired word, use the common-neighbor argument. Also transfer contacts from $b$ in the same word as $a$ if $b$ is above $a$ and above the other word **in the same letter**.
3. For each pair of words initialize the base edges and all pairs meeting through a higher word. Close the resulting rectangular incidence matrix under the same transfers at either end.

Each step uses implications valid for the least physical closure. Conversely, project a derivation by individual pivots. A pivot in a third word gives the triangle, contact or common-neighbor rule respectively. A pivot in an endpoint word preserves the word incidence and is covered by the transfer on that side. Induction gives equality. The same-letter test intersects two sets of eligible letters before forming a clause. Independent hits on the two comparison sets would change the rule.

The archive contains all 38,592 cross-word pairs, 1,447 distinct functions and 3,158 clauses. Pairs are in increasing word-pair order, then Cartesian order of their sorted vertex lists. A clause consists of pairs of masks $(v,r)$. For every order bit in $r$ the row of tie choices is $v$. Restrict the alphabet and **minimize each edge again**. Keeping the newly redundant clauses would give 828 states for the unmarked control instead of 822.

For each selected letter retain the set of clauses it hits. The union $u$ is an additive state. Distinct states of this form are always distinguishable even by edge count. Suppose $u$ misses a clause $D$ which $v$ hits. Append every letter outside $D$. One history gives the closure of that complement, since it was already confined to it. The other gives a supergraph. On a physical edge using $D$ every other minimal clause is incomparable with $D$, hence hit by the complement. This edge witnesses strict growth. This proves minimality for arbitrary additions.

| Favored operands | Distinct letters after quotient | Nonempty graphs | Nonempty edge counts | Additive states including empty | Most classes sharing one current count |
| --- | ---: | ---: | ---: | ---: | ---: |
| None | 48 | 692 | 650 | 822 | 7 |
| Seed | 66 | 978 | 914 | 1,160 | 7 |
| Middle | 864 | 19,456 | 8,447 | 22,383 | 74 |
| Middle then seed | 1,188 | 25,691 | 9,112 | 29,748 | 110 |
| Seed then middle | 1,188 | 27,105 | 9,408 | 31,308 | 110 |

**One more priority suffices.** Refine the partition by the current answer and the vector of answers after every single addition. For all five rules this already gives singleton blocks on the additive states, for graphs and for counts. With middle marks the histories $((0,4),(0,53))$ and $((0,4),(1,53))$ have the same current graph. Appending $(16,2)$ gives 26,389 and 26,677 edges. Order indices here are zero based. All states have representatives of length at most four, so all nonempty states also occur with nine slots by duplication.

**Independent check.** The [vertex sweep](fiftyfour/pathvertices.cpp) uses the original unsimplified marks. In decreasing pivot order it connects the greatest lower neighbor to every other lower neighbor. The later sweep of that greatest neighbor finishes their clique by induction. Repeat until fixed. The [control](fiftyfour/pathaudit.py) checks every cross-word pair in one representative of every state and every raw marked order's stability on every distinct graph. With middle marks alone this compares 863,804,736 individual edges and 18,912,204 stability decisions. It checks representatives, while the monotone derivation and the union recurrence cover all histories.

## Why the two marks work

For a minimal clause $D$ let $A_k$ be the marks that avoid it at order $k$. A list can change its hit on $D$ exactly when all its $A_k$ are nonempty and at least one admits less than the full choice. An exchange can do so exactly when all are nonempty and two differ. Indeed put a mark from the set difference at the slot allowing it, choose any avoiding marks elsewhere, then exchange it with the other slot. Conversely, any change in the additive state changes some such hit.

For a nonempty order support $S$, write $I_U=[S\subseteq U]$. A change test is $I_U-I_V$ for orders with any avoiding mark and those with every mark allowed. An exchange test is $I_U-\sum I_{U_j}$ for the cells of equal nonempty $A_k$. Take unions of these tests by inclusion–exclusion with multiplication $I_U I_V=I_{U\cap V}$. The [calculation](fiftyfour/pairaccess.py) reduces 279 change tests and 219 exchange tests to 440 and 457 signed terms. Restricting the choices to 2 and 53 gives exactly the same signed dictionaries in all three rules. We retain the original clauses for this comparison so a difference can still be tested by any future letter. Each term counts $r(U)^n$ raw lists of length $n$, where $r$ counts the raw permutations inducing orders in $U$. The [ledger](../artifacts/campaign54/pairaccess.json) also evaluates the product of the nine slot-specific swap polynomials on each term.

To pass to current observations, the [second calculation](fiftyfour/binaryswap.py) stores three finite sets for the order list seen so far. Store all states $O$ obtained by assigning the binary marks, all ordered pairs $P$ differing at one position with 2 on the left and 53 on the right, and all unequal unordered pairs $B$ related by one exchange. A new order acts on both endpoints with either common mark. It can also create a fresh pair from $O$ by using different marks, or complete an exchange from $P$ by using opposite marks. Equal pairs in $P$ are needed. Equal endpoints in $B$ remain equal forever under common extensions. This is exhaustive by considering whether the last slot is involved. In each rule the resulting machine has 3,719 reachable triples. The set reachable at exactly seven slots equals the one at eight, with 2,754 elements. Direct comparison in every layer starting at three proves the current-count assertion for all larger lengths. One and two slots are also checked directly over all original marks.

## Pricing the complete input

The [price calculation](fiftyfour/swaphistories.py) takes the minimum adjacent-swap cost to each letter in each named slot. Sum ties for endpoints and shortest reduced swap words. When extending a path of cost $c$ with one of cost $d$, the additional interleaving factor is $\binom{c+d}{d}$. A dynamic program on the unions keeps each minimum and its three multiplicities. [Exact ledgers](../artifacts/campaign54/swaphistories.json) include the spectra, totals and representative raw priorities for extreme prices. For full physical prefixes multiply the counts by $(36/k)^9$ where $k$ is the number of mark choices used per slot, respectively $1,2,18,36,36$. No swap is charged for choosing a free path.

Under every rule the most expensive reachable graph costs 70 swaps. The old controls have one such graph each. Each middle-dependent rule has 46. Collapsing to edge counts leaves 17, 15 and 14 most expensive targets for middle, reverse and chronological order respectively. The old graph prices and all three shortest-history totals agree exactly with LIII.
