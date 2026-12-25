# Pricing time cuts and incoming addresses

[Plan](campaign54_plan.md) · [Earlier bit prices](campaign53_collatz.md#keep-the-word-regenerate-or-index) · [Actual minimum](campaign54_levels.md) · [Tree orders](campaign54_trees.md) · [Visit assignments](campaign54_rival.md)

## A smaller store by choosing weight classes

[Pairs of length and odd count](fiftyfour/_pages.py) · [Integer bound](fiftyfour/_slices.py) · [Packing and trajectory checks](fiftyfour/slices.py) · [Results and tariffs](../artifacts/campaign54/slices.json)

Use the same 57,344 queries as LIII. For each of the starts 1–4,096 and each deadline 1–14, return the smallest positive predecessor with the same final state and same odd count. For incoming word length $n$, odd count $s$ and offset residue $r$ modulo $3^s$, maximize the offset $B$. The winning predecessor is obtained by subtracting the offset increase divided by $3^s$ from the reference start. Removing the last letter takes the two [earlier reverse branches](campaign53_collatz.md#keep-the-word-regenerate-or-index). A branch with $s=0$ ends immediately. Test the returned offsets against first occurrence in ascending start order. A common forward walk and witness check are excluded from the comparison.

One page $(n,s)$ has $3^s$ slots of width $\operatorname{bitlen}(3^n)$, storing $1+B_{\max}$ or zero if empty. Its build costs $\binom ns$ words. A hit stops expansion after the current visit. A choice is public, or stored as a 105-bit selection vector rounded to 112 bits. Pack the payload across page boundaries and round once to whole bytes. As before reserve 512 active bits. The primary price is one per visit plus one per build word. The table gives **global minima for these pages at this price**.

| Total bits | LIII complete layers | Best public pages | Data bits | Selected pages | Best with stored selection |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 512 | 2,217,629 | 2,217,629 | 0 | 0 | 2,217,629 using no index |
| 1,024 | 1,629,053 | 1,155,355 | 512 | 8 | 1,213,911 |
| 8,192 | 1,004,702 | 499,910 | 7,680 | 18 | 504,254 |
| 65,536 | 525,747 | 214,262 | 65,024 | 38 | 214,406 |

For example, with 1,024 bits take exactly $(1,1),(2,2),(3,1),(3,2),(5,2),(5,3),(6,1),(6,2)$. The largest public solution spends 2,540 build words and 211,722 visits. The cache in the verifier avoids recomputing identical subtree totals. It charges every physical use with multiplicity. A page address is its base plus the residue times the slot width. Bases can be computed by scanning the public or stored flags. Scans, address arithmetic and the design of the catalogue are outside this visit tariff.

**Optimality.** Aggregate by the 6,103 distinct incoming keys. In an unindexed traversal record the ordered list of positive-weight pages on the **strict ancestors** of each visit. This gives 50,465 distinct lists with total multiplicity 2,217,629. Selecting a page saves exactly the union of visits containing it. In particular two hits on one path do not both earn the same saving. Deduct each selected page's build cost once. The empty ancestor list cannot be saved.

At a branch of the search let $B$ be the remaining bit budget and $t$ the committed gain. Remove unaffordable pages, deduct singleton path weights from residual page costs $c_i$, and discard pages whose incident weight cannot exceed their cost. Repeat to stability. For every remaining path $A$ of weight $h_A$, choose $0\le z_A\le h_A$. For Boolean selections $x_i$,
$$
 h_A[\,\exists i\in A:x_i=1\,]\le h_A-z_A+z_A\sum_{i\in A}x_i .
$$
For any $\lambda\ge0$, with page sizes $d_i$, an upper bound is
$$
 t+\lambda B+\sum_A(h_A-z_A)+\sum_i\max(0,\sigma_i),
 \qquad \sigma_i=\sum_{A\ni i}z_A-c_i-\lambda d_i.
$$
A linear program proposes prices. Round to multiples of $2^{-20}$, clip to the allowed intervals and compute the displayed bound entirely with integers. If it cannot beat the [feasible gain](fiftyfour/_slices.json) by at least one, stop. A selection contrary to the preferred sign of $\sigma_i$ reduces this bound by $|\sigma_i|$, allowing forced decisions. Otherwise branch both ways. Selecting a page removes all its incident paths. This verifies all six optima with no floating feasibility or integrality tolerance in the proof. A separate mixed integer search reproduced the three public prices.

**When a lookup is expensive.** Charge $p$ per address or payload bit transferred, including the initial reads, writes and verification reads. For all subsets of the seven possible **complete** layers the exact envelope is in `tariffs`. Masks use bit $n-1$ for layer $n$. At 65,536 bits the winners in increasing price order are $127,126,124,120,112,0$. The first deletion occurs at $341/6162$. At the same ceiling restrict instead to those 128 masks and the two certified page choices. The public pages win up to $9/710$, the stored-selection layout wins up to $2003223/2524697$, then an empty table wins. The second layout saves 11,360 transferred bits by renouncing 144 visits plus build units of gain. At 1,024 and 8,192 the corresponding page-to-empty prices are $1062274/2790535$ and $1717719/2628611$. The stored-selection comparison bills directory space only, with no transfer fee for scanning flag bits. These are envelopes for the stated alternatives. Optimizing arbitrary pages anew at every bit fee remains open.

## A transfer of the order test in both directions

[Three arithmetic arms](fiftyfour/threearms.py) · [Every length and witness](../artifacts/campaign54/threearms.json) · [Tree calibration](campaign54_trees.md#charges-and-clock-readings)

Split a word into three nonempty consecutive blocks with public lengths and weights. If a block begins after $a$ positions and has $u$ earlier and $v$ later ones, its contribution to the total offset is $2^a3^v B_{\rm block}$. Thus for local weight $h$ it suffices to retain its residue modulo $3^{h+u}$ and the largest offset at that residue. At total weight $s$ all three contributions add modulo $3^s$, with the largest retained separately. The block positions remain fixed even when nonadjacent blocks are combined first. This gives all three legal join orders. The union over weight triples recovers the direct word census at every split tested. By contrast using just $3^h$ first loses a maximum at lengths $(1,1,3)$, weights $(0,1,1)$. This missing exterior information is the arithmetic counterpart of equal prices and multiplicities with distinct [named tree continuations](campaign54_trees.md).

Through length 14 there are 29,939 split and weight cases. Ignoring earlier ones loses at least one maximum on 14,300. Charge $AB+MC$ where $A,B$ are the first two table sizes, $M$ their merged width and $C$ the final one. Even the best tie among minimum widths loses on 316 cases. The first is $(2,5,2)$ with weights $(1,1,1)$. Input sizes are $(2,5,2)$. Combining the outer arms first gives width 4 and costs $4+4\cdot5=24$. Joining the left and middle first gives width 6 and costs $10+6\cdot2=22$.

Repeat the sibling's order predictor on these arithmetic arms. Order arms by length then position. Default to the largest last. Read the three sizes. If any product exceeds 64, sample four evenly spaced pair indices or the entire product when smaller, paying per sample. Estimate merged width by product times the fraction of distinct sample residues. The resulting total is 1,742,882 against 1,593,947 at the default. No individual choice beats the default after payment. The minimum-work and minimum-width totals with free selection are 1,556,723 and 1,563,701. On the other side of the transfer, retaining the whole response vector up to translation in the tree chart separates profiles 748 and 932 with the same price and count on U35. Asking the price of named row 43088 distinguishes them.

### Cost of rotating a longer mark

[Enumeration](fiftyfour/turning.py) · [All cuts through 14](../artifacts/campaign54/turning.json)

Let $B$ be the offset of $PU$, $D$ of $UP$, $s$ the total weight, $n$ total length, $p$ the length of $P$ and $i$ its weight. Concatenation gives
$$
 2^pD=3^i B+(2^n-3^s)B(P).
$$
With $P$ known, the forward residue modulo $3^s$ transports exactly. **The reverse needs up to $i$ extra trits and this is sharp for every $i$.** Sufficiency follows by working modulo $3^{s+i}$ before dividing. For $i>0$ take $P=1^i$ and $U$ of length $2\cdot3^i-1$ with a single one at $2j$ for $0\le j<3^i$. Every rotated residue agrees since $4^j\equiv1\bmod3$. The unrotated residues are distinct since $4$ has order $3^i$ modulo $3^{i+1}$. Indeed cubing $1+3^k a$ with $3\nmid a$ increases the valuation of its difference from one by exactly one. This forces $3^i$ messages even for arbitrary fixed-length encodings. The archive checks the examples through $i=10$.

## Time, width and paid checkpoints

[Named trails](../artifacts/campaign54/incoming.json) · [Checkpoint choices](../artifacts/campaign54/saving.json) · [Incoming code](fiftyfour/incoming.py) · [Tree recurrence](fiftyfour/saving.py)

Use the ordinary path including $3x+1$ before its halving. Encode its letters separately as an odd departure, its compulsory halving, or an even shortcut. At a shortcut cut the two messages are independently decoded pieces of the parity word. At an ordinary cut they are pieces of the marked ordinary word. Encode each block by rank in its observed support, with a publicly fixed cohort and no side information at either reader. A separate raw checkpoint uses the maximum bit length there and one phase bit for an ordinary cut. The table also gives a version paying the rank of the checkpoint. A physical join requires equality of states and phases. A prefix plus a checkpoint identifies its start by inverse substitution. A checkpoint determines its continuation at the common remaining length. Multiplying the two separate support sizes can count impossible pairs.

The [prospective control](fiftyfour/prospective.md) uses all starts through 256 at eight shortcuts and through 4,096 at twelve. Both favor the midpoint for maximum message width. In the new incoming test grow backwards from each root 1–32 by twelve levels. Include $2y$ and the positive odd $(2y-1)/3$ exactly when integral. The entire tree has 4,057 visits across the 32 separate roots, counting repeats by depth. Per-root distinct integer counts sum to 3,840. Enumerating all $2^{12}$ parity words per root independently and requiring $(2^{12}y-B)/3^s$ positive integral gives the same 1,037 leaves. Of these 975 reach their own root for the first time at the final ordinary tick. Early hits at roots 1 and 2 account for all rejections.

* For **16 of the 32 roots** even the best shortcut midpoint loses on message width. Among 118 nonsingleton strata of fixed root and ordinary duration there are 26 losses on the shortcut clock and 19 on the ordinary clock. On 22 roots even the best raw total at a width-minimizing shortcut cut is too large.
* For root 1 the 50 names give 15 left and 14 right words after four shortcuts, width 4. Only 50 of the 210 combinations are possible. At six there are 28 and 8, width 5. The cut minimizing cumulative ordinary time imbalance is six. Charging each ordinary transition the bit length of its input, four minimizes cumulative work imbalance. The smallest total of the two bit lengths and a literal checkpoint is **8** at eleven, compared with **17** at four. Neither checkpoint tariff includes building the ranking dictionaries.
* The event tables read first visits to 1, 4 and 5, first excess over 4,096, first rise and first fall relative to the start, and the incoming root where applicable. A missing time is $-1$. The complete deadline-one-through-fourteen census reproduces all 27 missing first visits to 4, 12,328 missed threshold crossings and 17,836 late ones. Every output uses the ordinary timeline. The endpoint-only comparison assumes even its surviving events have their correct ordinary times.

For each cut the stored columns in order are date, two support sizes, larger message bits, checkpoint count, raw checkpoint bits, raw total, rank total, absolute imbalances in ordinary time and bit work, absent combinations, minimum and maximum ordinary location, and the imbalance in the cut clock. The fixed-duration comparisons exclude singletons. On the separate single-trail test save enough checkpoints to answer a request at **every ordinary tick**, including the initial one, with replay budget one quarter of that trail's total bit work rounded down. Pay for the raw value, fixed-width date and, when interior saves are allowed, a phase bit. A dynamic program over consecutive saved dates charges every unsaved request from the preceding save. Across the 1,037 trails the minimum bit totals are 58,642 allowing all dates, 55,297 restricting saves to marked endpoints. The former pays the phase bit on every save. The archive retains all positions and minimum aggregate replay among cheapest schedules.

### Sharing across visits

In each rooted tree insert the compulsory ordinary intermediates on odd edges as separately marked nodes. There are now 5,062 nodes summed over roots. Name a checkpoint by its preorder index in this expanded tree and charge the fixed address width plus raw value bits and a phase bit in the all-dates policy. A node request can accept any saved descendant replaying to it, or can require such a save **on each originating branch**. The first is a minimum over available paths. The second requires a maximum. Shared references use the exact same named state, phase and remaining shortcut depth. Branch-specific first-hit metadata is a distinct service.

For each subtree retain the least setup bill at each possible closest replay distance to its root. Add the incoming edge cost to each child's reported distance. Combine by minimum or maximum according to the request. Saving the current root resets distance to zero in either case. Discard distances exceeding the budget. A leaf must be saved. All earlier child requests remain satisfied because a later checkpoint cannot serve them. Induction proves optimality. Replay every selected list directly on every originating path.

| Replay budget | All dates, shared | All dates, every branch | Marked only, shared | Marked only, every branch |
| ---: | ---: | ---: | ---: | ---: |
| 8 | 82,671 | 83,554 | 22 roots infeasible | 22 roots infeasible |
| 16 | 46,838 | 51,381 | 45,773 | 48,755 |
| 32 | 32,138 | 38,121 | 31,033 | 36,571 |
| 64 | 24,283 | 26,987 | 23,085 | 25,705 |

Numbers are total setup bits, excluding address lookup work. The ability to save an intermediate becomes necessary at the lowest budget. At 32 the distinction between any path and every originating path saves 5,983 bits with all dates.

### Controls retained

The [LIII minimum program](fiftythree/minimum.py) was rerun to identical bytes, including the three named 94 witnesses, the 120-block counterexample and the 1,056-step certificate. The [cut tests](../test_composition54_cuts.py) independently repeat 227 against 192, where the changed weight permits an offset difference of 80 despite only six steps remaining. They exhaust small checkpoint subtrees and compare the packed prices to the earlier stack-free walk. These finite controls do not replace the [unbounded guard proof](campaign54_guard.md).
