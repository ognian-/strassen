# Campaign LIV · What does one public bit cost?

[Sender and measurement prices](campaign54_sender.md) · [LIII tariff-free baselines](campaign53_information.md#digits-the-table-and-the-circuit) · [Operating tariff fixed before scoring](fiftyfour/prospective.md#sender-probes-and-errors--extension-after-the-full-support-census) · [Replay tests](../test_composition54_sensor.py)

The sensor sees a nine-bit receipt $v$ and exposes **one common bit**. The receiver still knows $v$ exactly. A sensor fault affects only the computation of the extra bit. In a separate sender experiment a source read can be wrong while computing the supplement. No fault changes the eleven scheduled bits in either experiment. Prices below exclude those eleven. Codebook and decoder charges are specified below.

## A persistent fault costs more than a transient one

[Menu search](fiftyfour/_receivers.py) · [Witnesses and projected tables](../artifacts/campaign54/public.json)

Each public bit value selects its own prefix-free address book. A coordinate query needs one reliable answer. A stop needs none. Permit unnecessary questions. At most two bits of additional communication permit just the following undominated books.

* Stop for free, only where the origin is known.
* Always ask one specified coordinate, at cost one.
* Choose between two coordinates with a one-bit address, at cost two.

A stop paired with one coordinate costs at least one on the stop and two on the query. The single coordinate dominates the pair. Three actions including two queries and a stop cannot meet the cap. Two expensive roots always cost two, already attainable without public information. This proves the reduction used below for the **frontier over schedules**. The search is over all 112 two-origin schedules and all choices of the inspected positions.

Let $F$ be the set of receipts incompatible with the cheaper root. A double origin $u,u'$ accepts just the coordinates in $u\oplus u'$. Every projection of $F$ onto the chosen $k$ positions is forced to take the other root. Under a persistent fault the sensor can report any projection at Hamming distance at most one from truth, including truth itself. Label precisely the radius-one neighborhood of the projected $F$ expensive. Every receipt within distance two of the projected $F$ can thus be forced to pay the high rate. All must admit the same high book. No smaller set is possible by intersection of the error balls. Adding expensive labels only increases its obligations. At zero errors use radius zero for both sets. This also handles two equally cheap books.

Count the worst sensor event **per physical history** and then take its weighted sum. Weights for deletions $0\le i<j\le10$ are $1$, $1+9[j=i+1]$ and $(11-i)(11-j)$. Rows below give the least numerator for a two-query high book. At a cap of two take the minimum with the one-query high book wherever available.

| Error and law | $k=0,1$ | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Reliable, 1,100 | 2,200 | 1,540 | 1,360 | 1,296 | 1,260 | 1,152 | 972 | 840 | 784 |
| Reliable, 2,900 | 5,800 | 4,060 | 3,340 | 3,216 | 3,192 | 3,052 | 2,696 | 2,208 | 2,044 |
| Reliable, 38,500 | 77,000 | 53,900 | 44,576 | 43,642 | 42,236 | 38,348 | 32,024 | 26,920 | 25,240 |
| Persistent, 1,100 | 2,200 | 2,200 | 2,200 | 2,200 | 2,200 | 2,040 | 1,970 | 1,834 | 1,736 |
| Persistent, 2,900 | 5,800 | 5,800 | 5,800 | 5,800 | 5,800 | 5,310 | 5,156 | 4,876 | 4,562 |
| Persistent, 38,500 | 77,000 | 77,000 | 77,000 | 77,000 | 77,000 | 70,732 | 68,876 | 63,802 | 60,264 |

With a reliable sensor, a high book of size one costs exactly one per history at $k\ge5$ and is impossible below. Every one of the twelve feasible forced selectors has opposite required outputs on a pair at distance one. **No persistent sensor can deliver that worst-one guarantee, even with unlimited reads.** With two bits of communication a persistent sensor still has value. The uniform numerator drops from 2,200 to 1,736.

There is an exact contrast with the [sender switch](campaign54_sender.md#a-sharp-switch-over-all-eleven-slot-schedules). Complementing all six bits complements the receipt, preserves the ambiguity mask, distances, deletion positions and weights, and negates every signed triple change $z$. The cheapest admissible labelling above is invariant under complement. Thus every menu's minimized expectation is constant over **all thirty orientations at all amplitudes with full support**. This applies also to the global address control. The code checks the cancellation separately by message and law. One can store the public truth table in $2^{k-1}$ bits by XOR with the first inspected bit.

## Optimal read trees and Boolean circuits

[Adaptive trees](../artifacts/campaign54/rereads.json) · [Exact circuit frontiers](../artifacts/campaign54/circuits.json) · [Source programs and all lower-bound cases](../artifacts/campaign54/sourcebits.json)

Under a single transient fault, one answer over the entire adaptive run can be changed. Track the histories $A$ still entitled to the error and $B$ which have spent it. For answer class $M$ the child is
$$
(A\cap M,\ (B\cap M)\cup(A\setminus M)).
$$
If the second answer would not split $A\cup B$, a truthful branch would return the same problem, so skip the question. Every informative question decreases $2|A|+|B|$ in each child. Stop at a monochromatic leaf. Combine depths by maximum plus one and sizes by sum plus one, discarding dominated pairs. This gives the entire depth and internal-node frontier for trees. The [checker](fiftyfour/rereads.py) rereads every forced input with the fault at each successive step. Free inputs may take either output. Preorder letters `a` through `i` select the raw bit, zero branch first, and numerals denote outputs.

* Ten selectors need four reliable or eight fallible reads. The other two, `01123221443` and `01123303224`, need five or nine. An earlier informal impression that the hardest pair changed was wrong. On that same pair permitting **eleven** reads drops the minimum stored decisions from 93 to 89. Allowing ten does nothing.
* The cheapest robust tree uses eight reads and 65 internal nodes on the pilot or `01223211443`. In its pilot version, without an actual error 30 of the forced receipts take four reads and 14 take seven. The worst pattern on each receipt gives eight at depth six, twelve at seven and 24 at eight.
* The complete fixed-input frontier over the twelve selectors is $(k,r)=(5,2),(6,1)$ for $r$ AND gates. At minimum support **all twelve take two gates**, six on five positions, six on six. Two schedules can trade five positions for six to save a gate, another four can save a gate at seven. On the pilot the five-bit support mask 61 uses two consecutive gates even though two parallel ones fail. Receipt position zero is least significant here.

For the gate proof restrict the first inspected bit to zero. Complement gives a solution on the whole domain by feeding the remaining bits XOR that bit into the restricted program. This preserves the optimum with free affine work. Enumerate products of two linear combinations of the available signals. Constants add only terms already in the affine span. Only one representative per coset modulo this span needs to be retained since subsequent gates may use arbitrary linear combinations and the output has a free constant. Recurse on the extended signal list. [Elimination](fiftyfour/_gates.py) with [support pricing](fiftyfour/circuits.py) stops once the LIII full-input lower bound is attained. The archive stores masks for gate inputs then output masks and constants in increasing input order with new products appended. Every returned program is evaluated on the original receipts.

### What every optimal protected sender must read

In each open rate regime the proof of the [communication bound](campaign54_sender.md) restricts an attaining code to 56 possible central short classes or twenty shifted short classes, up to renaming. At the switch either is available. The [source search](fiftyfour/sourcebits.py) tests all 76. A full optimum requires **four fixed source bits, four adaptive reliable reads or eight adaptive fallible reads**. Each bound is attained, using schedule `01122545520` and its three books. The short decision alone always needs four fixed bits and fails with three adaptive reads. With one error the short decision fails at depth seven for all 56 central cases and succeeds for all twenty shifted cases. In the latter cases an extra condition at a pure long leaf, that it contains no confusable pair, already defeats every depth-seven tree. This lower bound even allows the same message to get different long labels on different paths. The actual depth-eight constructions have consistent labels.

Let the first output be the long indicator and read the second only on long messages. All 56 central indicators fail an affine test. **One AND** suffices on the central book with ordered variables $(x_0,x_1,x_3,x_5)=(a,b,c,d)$. Put $h=(a+b)(a+c)$. The two outputs are $b+d+h$ and $1+b+c+h$. A shifted optimum has nine short messages, an odd number. Every polynomial of degree at most two on the weight-three slice has even total, since monomials of orders zero, one and two occur 20, 10 and 4 times. A single AND cannot work. On $(x_0,x_1,x_3,x_4)=(a,b,c,d)$ use $h=(a+b)(a+c)$ and $j=a(b+c+h)$. The two outputs $b+d+j$ and $c+d+h+j$ give one shifted optimum. **Exchange their order** to obtain the opposite, with the same two gates. These are simultaneous minima for fixed support and AND count. The pilot modulo-nine book also admits four fixed bits and two ANDs. Its length indicator alone takes one product.

For actual streaming on the pilot start from zero and update $r\gets(2r+x)\bmod 9$ on each of eleven scheduled bits. Equivalently start with two bits and then three groups of three, updating $r\gets(B-r)\bmod9$. The [traces](../artifacts/campaign54/sourcebits.json) verify both and give the output book. Storage for the latter includes a four-bit residue, a buffer of up to three bits, two phase bits if boundaries are given only at the start, and an 18-bit two-output lookup if implemented by table. Count eleven raw reads, four block updates and one lookup. For fixed width the phase may be hardwired. A protected acquisition using repeated reads takes up to 23 raw reads on the eleven slots. An online source that cannot be reread needs its own protection before this comparison. With binary subtraction and conditional wrap priced at $u$ per block the corresponding extra recurring bill is $24/32+4u$ before communication. The bitwise version has eleven small updates. The four-bit direct program costs only nine fallible reads and two products. We keep the original pilot's minimum 69 total truthful reads at depth four separate from minimizing stored nodes.

## When does computing beat looking up?

[All integer lifetimes, two priors and five tariffs](../artifacts/campaign54/feedback.json) · [Layouts and strict comparisons](fiftyfour/feedback.py)

The following is an exact comparison of **specified implementations**. It does not optimize storage over all Boolean encodings. Let $H$ be the lifetime. Price one static bit as $1/H$ per message. Add expected prefix bits including stop, address and reply. Add worst provisioned reads, ANDs and table accesses at $1/32$ bit each. This is a capacity reservation even on an early exit. The tree is hardwired with a paid description. Charging a table fetch per traversed instruction as well changes its slope. Affine wiring, routing and diagnosis are separate.

* A full table takes 512 setup bits and one access. A folded table uses the half table above and a nine-bit support mask unless every site is used. Use the best projected menus at each $k$ and high book size. The circuit comparison includes the twelve worst-one frontiers plus compiled truth tables for the winning two-query rules through $k=4$.
* A circuit on $n$ inputs with $r$ products and $a$ output bits uses $2nr+r(r-1)+a(n+r+1)$ coefficient bits plus a support mask. For public selectors $n=k-1$, $a=1$ after complement folding. For source programs $n=k$, $a=2$, with six support bits. The two shifted books can share the setup with a disclosed sign. A tree with $m$ internal nodes costs $7m+2$ bits on nine inputs with two outcomes, $7m+3$ on six inputs with three outcomes. Pay one flag per vertex, four or three bits per question, one or two per answer.
* For **full acquisition** of an arbitrary $k$-bit projection, a transient error costs $2k+1$ reads. Read twice until a discrepancy, then a third time and take subsequent bits once. There are up to $k$ comparisons and one tie resolution. Along a truthful path every coordinate must be read twice since a different input with one lie could imitate a singleton. A discrepancy on the last second read requires at least one further question. The lower bound uses arbitrary projections. A partial decision may be cheaper and is charged by its own tree.

The global comparator is the cheapest unrestricted prefix **of interactive coordinate addresses** at the same law, including longer worst caps. Under a transient fault, the first strict wins for a computed public decision are as follows.

| Law | Against direct 512 and global | If the computed decision must cap communication at one | Against both plus all folded tables |
| --- | ---: | ---: | ---: |
| Uniform | 71 | 95 | 4,203 |
| Burst | 57 | 98 | 4,332 |
| Early | 105 | 196 | 27,302 |

Uniformly the first circuit compares receipt positions two and four on the pilot. With equal bits select the pair of coordinates 0 and 5, otherwise just 5. It costs $11/H+249/160$. The first worst-one circuit uses six inputs and one AND at $26/H+23/16$. The LIII 719-message threshold is recovered by the original uncharged-access comparison $1+512/H\le1884/1100$. The complete uniform envelope here has the following consecutive minimizers.

| Lifetime | Installed bits | Recurring bill | Choice |
| --- | ---: | ---: | --- |
| 1 to 57 | 0 | $471/275$ | Global |
| 58 to 107 | 13 | $327/220$ | Folded table on three inputs |
| 108 to 2,292 | 25 | $11/8$ | Folded table on five, cap one |
| 2,293 to 4,202 | 137 | $1167/880$ | Folded table on eight |
| 4,203 onward | 457 | $5/4$ | Eight-read adaptive selector |

Solve each pair of linear inequalities after multiplying by $H$. Preserve a tie at both ends when appropriate. For example $457/H+5/4<137/H+1167/880$ requires $H>281600/67$. At $1/64$ per operation no computed option strictly beats the compact tables and global together. At $1/16$ the first win is at 2,149. At $1/8$ the global comparator survives indefinitely. The persistent sensor gives no net gain at $1/32$ in this menu. With reliable reads the robust price is unnecessary. The uniform tree wins against the folded tables strictly from 641 through 898 before larger tables regain the lead.

For a sender with $|t|=1/2$ the optimal code itself costs $29/20$ bits, invariant to all three deletion laws. Its four-input circuit costs $38/H+11/32$ more with the same transient fault and its tree costs $528/H+8/32$ more. Centrally those two additions to $3/2$ are $26/H+10/32$ and $402/H+8/32$. At $1/32$ the central sender therefore loses even to the uniform global address control. The shifted tree beats that control for $H>528/(471/275-17/10)$, by which point the public trees already win if the sensor is free to observe. Single protected packet errors and erasures have their [own prices](campaign54_sender.md#which-deletion-changes-matter).

**Fixed and variable charges.** These figures pay for the extra sensor or source program on preinstalled schedules and decoders. One concrete equal-capacity stand-alone convention adds 33 bits for the eleven names, six for each of the two sensor books and a common decoder bank with 512 rows. For example provision three five-bit message names and a two-bit count per receipt, filling unused cells, for 8,704 bits. For feedback, one row read gives both candidates and the coordinate test can be wired. For the protected sender, place the three possible messages by word label with a reserved invalid rank, retaining the same allocation. One read per message adds $1/32$ to all slopes. A global prefix can use a separate fixed allocation of seven action tags at three bits and seven depths at three bits, 42 bits. Reserve those 42 and the twelve book bits on every installation for an equal-site comparison. If already installed on only one side, shift the corresponding intercept before comparing. Source raw reads here are only for computing the supplement. A reliable reply comes from the source word already in hand. A new paid fetch per reply adds its own per-use cost. There are no training samples or online fit in the table. Known law, regime and sign select a fixed protocol offline. Switching among the three sender books with a new common two-bit header costs $2/H$ extra per block plus installation of the relevant book. Under unknown sign the optimal [common communication bill](campaign54_sender.md) is $3/2$ by averaging. No finite data-driven sign guarantee is assumed.

## Losing the computed bit

[Same-schedule survival envelopes](../artifacts/campaign54/erased.json) · [Fallback optimization](fiftyfour/erased.py)

If sending the public bit costs one each time, its concatenation with the prefix address is already a global prefix. If the bit is replaced by an arbitrary unannounced value, either book must work on every receipt. Fixing either reported value recovers the global lower bound under a worst event per history. With a **common erasure flag** instead, let $q$ be the independent survival probability. Optimize a successful sensor code and a fallback on the **same schedule**. An erased bit gives no information, so the fallback uses the global one-root prefix at the stated cap on that schedule. A paid transmission attempt or status signal adds its own fixed charge regardless of survival.

For three inspected positions with reliable reads, a cap of two on success and three on fallback, early losses give the lower envelope in numerator units
$$
\min(63740-17340q,\quad67916-23220q,\quad70020-25444q).
$$
The successive schedules are `01122303324`, `01223211443` and `01122321443`. Switch at $174/245$ and $263/278$. The archive records 225 combinations of law, input budget, persistent flag, success cap and fallback cap. Nineteen have an interior switch. A cap of seven covers all full binary trees on the seven actions. There can even be a **negative** benefit from success for an individual schedule when the success cap is stricter. Optimizing each branch on a different physical schedule would miss that effect and the intermediate optimum.
