# Campaign LIV · Which distance predicts a change of service?

[Plan](campaign54_plan.md) · [LIII](campaign53_interfaces.md#full-reassignments-of-complete-acquisitions) · [Rebuilt shelves](../artifacts/campaign54/shelves.json) · [All multiplicities](../artifacts/campaign54/reassign.json) · [Checks](../test_composition54_swaps.py)

**Moving one occurrence from a fourfold to a twofold name already reverses the one-swap rule.** On $(3,3,2)$ all 280 equality graphs have another optimum set at distance four under each cap, and every nearest change takes two swaps of named acquisitions. The discrepancy grows without bound on longer calendars. On the other hand a joint decision for two caps becomes cheaper to communicate.

## What changes physically?

Use all four runs. Recompute the fragment sets, gains of all 163 subsets of size at most four, and all old word prices. Each complete acquisition costs 231,040 before reuse. A service uses three writes at consecutive positions in either order. The cap of four also permits one write at a third position. At every reused label earn the current gain before buying. The lifetime cap covers all retained fragments. Gains are strictly increasing on inclusion, verified for every available pair of nested sets differing by one. A fragment costs 16 plus half its bit count rounded up.

A word assignment moves the whole acquisition with its key. All original per-key tables coincide, including the prices of every subset. Thus a named interchange projects to a transposition of positions on the equality graph and every such route lifts from every representative. Recompute the purchase optimum by splitting a dated allocation among its labels. For a single label, recurse on its paid subset and the remaining sequence of write counts. For each date minimize over the two splits, the optional write position and all legal purchases. Keep **all** minimizing dates. See [the implementation](fiftyfour/_equal.py).

Use each restricted-growth word once. Of 4,140 equality graphs on eight positions, 3,687 have legal service. Count changes among feasible endpoints. Distances use breadth-first search both on all reassignments and with legal service required at each intermediate. In the evidence each profile gives minimum changed equalities, best value by one interchange, fewest swaps at the equality minimum, fewest swaps at any distance, and fewest swaps at the equality minimum through serviceable intermediates. Absent distances are $-1$. The order of the four profiles is cap three then four, changing the entire optimum set then forcing disjointness for each cap.

* On $(4,2,2)$ or $(4,4)$ the nearest changed and disjoint sets always have a one-swap representative, reproducing LIII.
* On $(3,3,2)$ at three writes, 213 of 280 graphs have a disjoint switch at distance four, requiring two swaps. At four writes 207 do. In nine of those 207 **no single interchange at any distance** forces disjointness. Another 48 graphs at four writes require three swaps to attain the nearest disjoint switch at distance eight, while some disjoint switch is possible in two.
* On $(3,2,2,1)$ at four writes, seven graphs require three swaps at the minimum distance four for disjointness even though a single swap at six works. Each cited minimum can maintain legal service.

### A theorem for arbitrary length

Keep the same eight-fragment catalogue. For every $m\ge3$ let
\[
 V=0021(012)^{m-2}1 .
\]
Replace the second zero by a two and then exchange names 0 and 2 everywhere, producing $V'$. Both words have counts $(m,m,m-1)$. The unique service optimum moves from date one to date two, with **unchanged bills under both caps**. The resulting equality distance $2(m-1)$ is the least possible positive distance. Every word at that distance needs at least $m-1$ named swaps. This witness attains the bound.

For the metric claim, preserving both large classes as sets would preserve the entire partition. Splitting one large class loses at least $m-1$ equalities. There are equally many gains. Equality requires splitting off one point, leaving the other large class intact and joining that point to the former small class. All $m-1$ positions of the old small class and all $m-1$ positions of its new namesake must change labels. A swap can change two. In the example swap the first zero with the first two, then pair the remaining zeros except the second with the remaining twos. Positions two and three stay equal after the first move and still have a later reuse. This is a physical path of serviceable words.

For the bill claim let $M_j(m)$ be the largest saving on a label of length $m$ with $j$ purchases. For an upper bound move all batches to the earliest successive occurrences, relaxing the requirement that the service pair be adjacent in the calendar. No gain decreases. There is at most one double batch. The [ordered subset calculation](../artifacts/campaign54/farswap.json) gives
\[
 M_1=402+212(m-3),\quad M_2=2M_1,\quad M_3=1236+959(m-3),\quad
 M_4=3485+2272(m-4)\quad(m\ge4\text{ for }M_4).
\]
In each case the largest saving at the starting length also has the largest slope, the final retained gain. At length three the orders $(2,1),(1,2)$ give 1,236 and 981. At length four the orders $(2,1,1),(1,2,1),(1,1,2)$ give 3,485, 3,230 and 2,617. Splitting a double over two separate occurrences can only delay one gain. Ordered lists are enumerated directly. The archive checks both endpoints and all dated assignments through $m=13$ including every selected fragment, payment and gain.

Now $M_3>3M_1$, and $M_4>M_3+M_1$ for $m\ge4$. Each of the two words has just one equal adjacency, at the first two occurrences of a large label. Thus it realizes the single-label upper bound, strictly beating every split. At $m=3$ a fourth purchase must be elsewhere. The same service and a single purchase at the first occurrence of the other large label realize $M_3+M_1$. Any tie using different service labels needs the double purchase at the first occurrence of one large label and a purchase at the first occurrence of the other. Those positions are nonadjacent in both words. This also proves uniqueness at the boundary.

### Keeping the counts and changing the catalogue

[Delete one actual fragment](../artifacts/campaign54/shortshelf.json) from one label only, maintaining all other prices. Run every such deletion on each original count profile. Each row has run, affected key, fragment and either an earlier result index with identical prices or the full hidden-name check, distance profiles and all word results in lexicographic order. This time use the **named** swap graph. Deleting any one of the four entries in the optimal four-term bank of the long key gives 90 baselines out of 420 with no one-swap disjoint switch at cap four. For instance with 14335 deleted from key zero,
\[
 00001122\ \to\ 01000122\ \to\ 11000022
\]
changes date one to date three. Both endpoints cost 1,845,935 at cap four. The nearest disjoint change flips eight equalities and needs both swaps.

On $(4,4)$ the same deletion is more severe. At cap four, 31 of 35 equality graphs have hidden changes of the optimum set, 27 have no common choice and 19 have hidden changes of the bill. For $00001111$ and $11110000$ the optimal dates are five and one. Equality distance is zero, name-interchange distance four. Asking more equality questions cannot restore the missing name.

## A shared message before the limit is known

Keep one public adaptive transcript, followed by disclosure of the write cap. Test three possible requirements. Choose an optimum for either cap, give both complete optimum sets, or give both minimum bills. A reply is one bit. In the noisy experiments at most one is false in the entire transcript. Test both repeated reads and a ban on asking the same pair twice along one path.

| Counts | Task | Fixed honest / noisy | Adaptive honest / noisy | Adaptive noisy with no repeats |
|---|---|---:|---:|---:|
| 4,2,2 | Choose | 11 / 18 | 7 / 12 | 12 |
| 4,2,2 | List | 11 / 19 | 7 / 12 | 13 |
| 4,2,2 | Bill | 11 / 16 | 6 / 11 | 12 |
| 4,4 | Choose | 4 / 8 | 3 / 6 | 6 |
| 4,4 | List | 5 / 9 | 4 / 8 | 8 |
| 4,4 | Bill | 4 / 8 | 4 / 6 | 7 |
| 3,3,2 | Choose | 12 / 21 | 7 / 12 | 13 |

The first six fixed entries are [LIII controls](../artifacts/campaign53/queries.json). See [choose and list](../artifacts/campaign54/timingwords.json), [bill](../artifacts/campaign54/quotedates.json), [one-use upper bounds](../artifacts/campaign54/onceonly.json), [equal counts](../artifacts/campaign54/dualdates.json), [single caps and one name](../artifacts/campaign54/namedcuts.json), [new truthful panel](../artifacts/campaign54/threedates.json), [new lie panel](../artifacts/campaign54/thirdlie.json) and [new fixed and one-use tests](../artifacts/campaign54/shufflecap.json). On $(3,3,2)$ the honest depths for list and bill are nine and eight. The noisy comparison for these counts targets the actual decision. At $(4,4)$ disclosing the first limit in advance lets choice cost two or four with honest or noisy replies, versus three or six for the second alone.

For a proof search use $X$ for all possible graphs and $U\subseteq X$ for those consistent without a lie so far. If $E$ is the support of the reply, go to $((X\cap E)\cup U,U\cap E)$. The honest game starts with $U$ empty. At a terminal test for an answer in the **entire intersection** on $X$. A question constant on $X$ can be skipped because truth preserves the state. Every other legal question needs both children to succeed. Cache failed and successful depths under the two masks and, when needed, the used pair set. A forced answer with an unused lie requires at least $t+1$ leaves after padding to depth $t$, from that one input's $t$ possible false replies and the truthful path. Distinct forced answers require disjoint leaves. This bound only prunes. The [recursion](fiftyfour/askdates.cpp) exhausts all remaining choices, and [replay](fiftyfour/_askdates.py) follows each input with a lie at every reachable position. The first noisy depth tested is one more than the honest optimum since either first reply leaves every input possible. Each archived node gives a zero-based pair number in lexicographic order and the children for false and true, or $-1$ and an answer index at a leaf.

## When only a final word reaches the receiver

Now keep the questions private and send a fixed-width word after interrogation. The receiver knows the task and hears the cap later. Share a single error allowance across the questions and the transmission. Each cell below gives the number of question replies plus the number of transmitted bits. With the asymmetric deletion permit an additional measurement, whether the first acquisition belongs to the affected key. Like the others it can be repeated or answered falsely.

| Instance | Required decisions | Honest | One error anywhere |
|---|---:|---:|---:|
| 4,2,2 | 14 | 7 + 4 | 12 + 7 |
| 3,3,2 | 6 | 7 + 3 | 12 + 6 |
| 4,4 | 4 | 3 + 2 | 6 + 5 |
| 4,4 with deletion | 9 | 5 + 4 | 9 + 7 |

[Complete word books and received intersections](../artifacts/campaign54/latecodes.json) attain all entries. Each listed decision is forced by some physical input. The others can be omitted at optimal depth, including the fifth undominated option on $(4,4)$. On $(3,3,2)$ a single common date always works for both limits, even though there are twenty distinct pairs of complete optimum sets.

Truthful interrogations for distinct forced decisions need output words with disjoint radius-one balls. The volume bound gives the displayed widths except possibly nine words of length six. These would cover 63 of 64 vertices. In one coordinate with $j$ ones among centers, those balls contain $5j+9$ ones. This is neither 31 nor 32. Conversely a lie in interrogation with faithful transmission still needs the full noisy decision depth. These bounds add for fixed-width transmission. Every occupied received word, including outputs with a damaged bit, passes the full intersection test. Variable-length, priced addresses or a channel revealing when the error has already occurred are different experiments.
