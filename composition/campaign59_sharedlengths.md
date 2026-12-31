# LIX · One pair of lengths for twelve Pascal files

[Forecast](fiftynine/packetfront.md) · [Earlier grouped ranks](campaign58_preview.md#pages-pascal-and-the-polling-clock) · [Search](fiftynine/_sharedlengths.cpp) · [Menus and physical replay](fiftynine/sharedlengths.py) · [Prices and twelve named schedules](../artifacts/campaign59/sharedlengths.json) · [Independent checks](../test_composition59_sharedlengths.py)

A single pair of lengths **341 and 1,824** gives **634,404 bytes** on the twelve stored Pascal streams. This is the unique best common pair of the 1,326 tested. Choosing separately costs 632,832 bytes. One early bit selecting a pair **recovers 860 of the 1,572 bytes**. Asking just whether the order is 65 attains the best possible binary split, even compared with arbitrary partitions of the twelve files. A bit determined by the mode alone recovers at most 204 bytes.

At higher menu capacities a second distinction appears. A five-pair menu strictly improves the bill over any four, yet **no nonnegative price per installed pair ever makes five optimal**. There is also a difference between retaining one best layout per stream and retaining every optimal pair of lengths. The former requires eleven entries and the latter fourteen.

## What is frozen

Use [the twelve ordered slope streams](../artifacts/campaign54/pascaldata.json) on orders $29,41,53,65$, with modes $0,1,2$ inside each order. The target consists of all 363,353 signed coordinate pairs in their given order. The active flags of the acquisition trace are outside the file payload. The [LV storage layout](campaign55_sloperefit.md) gives the physical contract. One short length $a$ and one longer length $b$ specify the nonfinal blocks. The last has any positive length up to $b$. Each file has at most 48 blocks, an eight-byte header and a four-byte descriptor per block. The descriptor contains a two-byte offset in units of eight body bytes, two four-bit widths, three bits of state and a five-bit schedule-rank fragment. The actual pair stays in every header even when shared. A common purchase freezes only $a,b$. Each stream can still choose its own sequence of lengths, shears and widths.

The installed menu is the union of the 51 earlier lengths in LV's `menu` and the lengths on both sides of each [LV paired storage winner](../artifacts/campaign55/sloperefit.json). The only extra length is 341. Requiring $a<b$ leaves $\binom{52}{2}=1326$ pairs. Exactly 731 can serve all twelve streams. For the other pairs at least one stream is longer than $48b$. On the original 51 lengths the best shared pair is $231,1408$ at 634,412 bytes. The extra eight-byte gain uses a length present in one earlier individual winner. Uniform lengths, arbitrary new lengths and altered alphabets are outside this search.

### Return to the six repeated pairs in LVIII

The [earlier controls](../artifacts/campaign58/previewmarker.json) grouped recorded layouts sharing an identical pair across streams. Keep those pairs and refit the internal choices on the full population. At most 48 blocks are available per file.

| Pair | Prior streams sharing the pair | New all-file price in bytes |
|---|---:|---:|
| 128, 515 | 2 | Infeasible |
| 128, 768 | 2 | Infeasible |
| 128, 1272 | 2 | 635,228 |
| 128, 1987 | 2 | 635,864 |
| 128, 2048 | 3 | 636,100 |
| 256, 1824 | 2 | 634,800 |

The prior three-file example with $128,2048$ had no rank-bit gain from combining the three counts. On all twelve it is 1,696 bytes above the new common pair. Even the best recurrent pair costs 396 bytes more. Repetition in prior winners does not minimize the cost of a new joint acquisition.

## Exact fitting and placement

Let $(x,y)$ denote a stored slope. A block chooses the original first coordinate or one of seven values obtained by adding $y/2^j$ rounded to nearest with halves away from zero, $0\le j\le6$, then reducing to $[-512,511]$ modulo 1024. The entire first block and the last record of every block stay absolute. Write $z$ for the resulting first coordinate. For widths $1\le u,v\le12$ a primary record fits exactly when
\[
 -2^{u-1}<z<2^{u-1},\qquad -2^{v-1}\le y<2^{v-1}.
\]
The asymmetric first inequality leaves the most negative code for an escape. The second field then stores the unsigned ordinal of a literal in the block's exception list. A literal has ten and twelve bits. If $K$ entries escape among $h$ records the charge including alignment and one descriptor is
\[
 c=4+8\left\lceil\frac{h(u+v)+22K}{64}\right\rceil,\qquad K\le 2^v .
\]
Thus minimizing $K$ over the admissible shears separately for every width pair preserves the minimum charge, including feasibility. It may discard other shears tied in bytes. Compute $K$ by subtracting counts before the block from those immediately before its final record, then add the absolute final escape flag. The search stores the least price of an interval only once. The raw first block has state zero.

After $t$ nonfinal blocks, $r$ long ones, the next position is $i=ta+r(b-a)$. For every reachable $(t,r)$ keep the cheapest prefix. Close at any $0<N-i\le b$ with the price of that last block and the header. Otherwise, or as an alternative even when the file can close, append a short or long full block with at least one record left, allowing room to finish within 48. A legal continuation depends only on the next position and remaining block allowance. The rank requires no extra body bytes, since at $k$ blocks there are at most $2^{k-1}$ length words and already $5k$ reserved bits. This proves the prefix reduction. All twelve separate LV plans occur in the grid, with their original byte bills, and the column minima equal those bills. The individual LV searches had allowed different extra uniform lengths on each stream. Agreement here is verified on the common menu.

For the population write $p_i(a,b)$ for the resulting file price, using infinity for an infeasible position. On a nonempty client set $S$, define $G(S)=\min_{a,b}\sum_{i\in S}p_i(a,b)$ and $G(\varnothing)=0$. Then $F_1=G$ and
\[
 F_{k+\ell}(S)=\min_{T\subseteq S}\bigl(F_k(T)+F_\ell(S\setminus T)\bigr).
\]
Indeed partition any menu of at most $k+\ell$ entries into two such menus and assign each file to one entry serving it. Conversely joining two feasible menus costs no more than the displayed sum. The implementation peels off one entry at a time. The independent computation splits the capacity as evenly as possible. Both include unused entries. Equal length pairs may be merged at no extra price.

| Allowed pairs | Minimum bytes | Above the individual optimum | Gain from one more allowed pair |
|---:|---:|---:|---:|
| 1 | 634,404 | 1,572 | 860 |
| 2 | 633,544 | 712 | 256 |
| 3 | 633,288 | 456 | 116 |
| 4 | 633,172 | 340 | 72 |
| 5 | 633,100 | 268 | 76 |
| 6 | 633,024 | 192 | 56 |
| 7 | 632,968 | 136 | 48 |
| 8 | 632,920 | 88 | 40 |
| 9 | 632,880 | 48 | 28 |
| 10 | 632,852 | 20 | 20 |
| 11 | 632,832 | 0 | 0 |

The archive lists zero-based pair indices in lexicographic order and twelve-bit assignment masks for every row. At capacity two choose $(192,1100)$ on orders 29 through 53 and $(576,1816)$ on order 65. At three retain the latter, use $(128,707)$ on the first five files, and $(192,1100)$ on the remaining four. At four one optimal menu uses $(231,1152)$ on order 53 modes 0 and 1 and leaves the other two intermediate files on $(192,1100)$.

### What can the first answer depend on?

If only order is available, aggregate the three columns of each order before optimizing. With mode alone, aggregate the four columns per mode. The comparison fixes every acquisition group before choosing its pair. Once that pair is fixed the file is optimized from its own actual records.

| Information allowed to select a menu entry | One entry | Two entries | Three entries | Four entries |
|---|---:|---:|---:|---:|
| Full identity | 634,404 | 633,544 | 633,288 | 633,172 |
| Order alone | 634,404 | 633,544 | 633,320 | 633,300 |
| Mode alone | 634,404 | 634,200 | 634,144 | 634,144 |

For the mode-only bit, separate mode 2 using $(256,1664)$ and use $(231,1408)$ on the other two modes. All three modes disclosed still cost 600 bytes more than the single order question. In reverse, disclosing order exactly costs 12 bytes more than the best choice among three unrestricted messages. A receiver must know the rule linking a message to the supplied pair. The table counts file bytes. A separate transmission fee per early message has not been added.

### Why the fifth purchase never wins

At price $f$ per installed pair, charge $F_k+kf$ in the same units. The reduction from four to five requires $f\le72$, while beating six requires $f\ge76$. At $f=74$ four and six tie at 633,468. Five costs two more. The envelope contacts, in order from one entry to eleven, are
\[
 860,\quad256,\quad116,\quad\underbrace{74}_{4\leftrightarrow6},\quad56,\quad48,\quad40,\quad28,\quad20.
\]
Thus a hard limit on the number of available settings and a linear installation tariff give different attainable choices.

For exact individual byte optima, the only pair attaining minima in two columns is $(256,707)$, on order 41 modes 0 and 1. No pair attains three. Hence eleven are necessary and sufficient. If the receiver must keep **every** optimal pair, fourteen are needed. There are exactly three two-way ties, on $(41,1)$, $(53,2)$ and $(65,2)$. The extra pair choices beyond the displayed eleven-entry assignment are $(128,707),(128,1408),(647,3008)$ respectively. This supplies a direct return test for [distinguishing one winner from all](campaign59_packetfront.md). Ties of internal shear or word order at fixed pair are a different question.


## Actual files, rank fragments and word alignment

[Raw streams](../artifacts/campaign54/pascaldata.json) · [Reader](fiftyfour/pascalstates.cpp) · [Complete witness](../artifacts/campaign59/sharedlengths.json)

The pinned schedules below are the ones selected for $(341,1824)$. Each block in the archive is $[h,q,u,v,K]$ in physical order. Opening plus sweep counts an eight-byte word each time a span accesses it. A split costs both words. All files include the header.

| Order, mode | Records | Blocks | Bytes | Extra bytes over separate fit | Rank bits | Opening plus sweep words |
|---|---:|---:|---:|---:|---:|---:|
| 29,0 | 8,253 | 20 | 13,504 | 112 | 5 | 17,733 |
| 29,1 | 8,889 | 22 | 14,632 | 148 | 5 | 19,320 |
| 29,2 | 8,872 | 26 | 14,392 | 144 | 0 | 19,162 |
| 41,0 | 20,154 | 22 | 34,240 | 72 | 18 | 43,220 |
| 41,1 | 19,983 | 33 | 34,156 | 100 | 21 | 42,734 |
| 41,2 | 21,034 | 25 | 35,516 | 152 | 20 | 44,976 |
| 53,0 | 35,443 | 37 | 61,516 | 240 | 33 | 77,653 |
| 53,1 | 37,511 | 29 | 65,132 | 172 | 24 | 81,845 |
| 53,2 | 36,451 | 34 | 63,064 | 220 | 31 | 79,523 |
| 65,0 | 53,993 | 47 | 97,220 | 24 | 43 | 117,538 |
| 65,1 | 53,995 | 42 | 97,168 | 88 | 36 | 117,102 |
| 65,2 | 58,775 | 48 | 103,864 | 100 | 43 | 126,878 |
| All | 363,353 | 385 | 634,404 | 1,572 | 279 | 787,684 |

The twelve files have 221 short and 152 long full blocks before the twelve final blocks. There are 1,382 escapes. For example, on order 29 mode 0 the first three blocks are $[341,0,9,10,0],[341,2,6,10,10],[341,2,7,10,0]$. The first two cost 820 and 716 bytes respectively, with descriptor included. The final length is 291. These names determine the literal stream together with the original integer pairs.

For $N$ records in $k$ blocks the number of schedules given the header is
\[
 R = \sum_{0<N-(k-1)a-r(b-a)\le b}\binom{k-1}{r}.
\]
Order the bit masks by the number $r$ of long full blocks and then their ordinary integer value, first block at the low bit. On the first file both zero and one long are compatible, so $R=1+19=20$ and the archived rank is 8. On the third file $R=1$ since 25 short blocks already leave just 347 records. No rank read is needed there. Rank counts describe potentially valid schedules under the header. Actual offset information gives a different observation.

The [LVIII pooling experiment](campaign58_preview.md#pages-pascal-and-the-polling-clock) now gives
\[
 \sum_i \lceil\log_2 R_i\rceil=279,\qquad
 \left\lceil\log_2\prod_i R_i\right\rceil=274 .
\]
This five-bit saving is exact for a joint index of arbitrary header-compatible choices. A single dense byte string still needs 35 bytes either way. Storing the individual ranks separately rounded to bytes needs 40 bytes. In the actual pinned format no additional bytes are allocated for rank. Its placement **does** matter for access. For $t_i$ rank bits file $i$ needs $\lceil t_i/5\rceil$ fragment accesses. There are 60 such accesses plus twelve header words. If each eight-byte descriptor word could be retained across the opening, the distinct words containing rank fragments would number $\sum_i\lceil t_i/10\rceil=34$. Keep the original 60 charges in the measured bill.

The full sweep after opening touches 787,612 words. Each record reads one aligned four-byte descriptor within one word, a primary field, and a literal when escaped. Each field starting at bit $s$ of a word-aligned block and containing $d$ bits adds a split if $(s\bmod64)+d>64$. In total
\[
  2\cdot363353+1382+59524=787612.
\]
There are 1,904,981 location comparisons, excluded from the byte objective. The independent test reconstructs every stored byte by bit packing, checks all twelve named digests and derives the aggregate read counts from these spans. The campaign reader separately reconstructs each original pair from the encoded file.

The common layout uses 52 fewer opening and sweep words than the [LV specialized storage winners](campaign55_sloperefit.md), despite costing more bytes. This small improvement alone cannot win a linear trade against both older specialized designs. At nonnegative fee $p$ per sweep word, comparing with the specialized storage bill $632832+787736p$ requires $52p\ge1572$. Comparing with the specialized LV sweep fit $640308+773520p$ requires $14164p\le5904$. No price meets both. A separate acquisition constraint, an installation fee or a different workload is needed to justify freezing just this common layout. Other shared schedules have not been optimized for sweep traffic.


## Return to the endpoint oracle

For a fixed witness make the same layout comparison as [LVI](campaign56_endletters.md). Keep the aligned bodies, and use three-byte descriptors followed by compact states. A stored compact rank, if present, follows the descriptors before the states. Its 40 bytes use sixteen aligned-word reads, including splits at the actual offset $3k\bmod8$. For the alternative with no stored rank, a paid aligned directory word reveals only its valid descriptor bytes. Retain the public header, file size and flag count constraints. The local oracle uses a gap only after **both** adjacent offsets are fully known. Outer endpoints are public. If the width byte is missing grant every width pair. No primary probe or use of a wider gap is allowed. As before, count the header separately on both sides.

For $D$ observed body words, a length $h$ is locally possible for known $u,v$ precisely if
\[
 h(u+v)\le64D,\qquad h(u+v)+22\min(h,2^v)>64(D-1).
\]
Indeed each additional escape changes the aligned word count by at most one. For each of the 373 nonfinal blocks in the common layouts the actual $u+v$ is at least nine. At known widths even the maximum short charge and minimum long charge are separated, since $341(w+22)+64<1824w$ for $w\ge9$. Thus reading all the descriptors suffices. This is a new property of these files, without assuming that arbitrary directories always determine their schedules.

For each wrong length the least set of words excluding it contains both complete offsets. Add the width word if some width could otherwise realize it. A known width that still allows the wrong length gives no local exclusion. There are at most two header-compatible totals of long blocks, since $b/(b-a)<2$. Compute the cheapest of three possible certificates.

* Exclude every wrong nonfinal length.
* Prove all actual shorts. If a smaller number of longs is header-compatible, exclude the corresponding final length.
* Prove all actual longs. If a larger number of longs is header-compatible, exclude the corresponding final length.

These are sufficient by the public count. Conversely, if one length of each kind is unresolved, exchanging their positions preserves the true count and every observation. If only one kind remains unresolved, flipping one such position must also be excluded. Any alternative count is adjacent to the true one and hence realizable this way whenever it points in the required direction. This proves necessity under the local oracle. Forward and reverse prices are the shortest prefixes or suffixes containing a whole certificate. For the supplied mask comparison, specifying $s$ words out of $W$ costs $\lceil\log_2(W+1)\rceil+\lceil\log_2\binom Ws\rceil$ additional bits on each file. The certificate is evaluated from the retrieved words alone.


| Same local endpoint model | All words | Forward stop | Reverse stop | Certificate | Certificate bits | Rank bytes | Rank words |
|---|---:|---:|---:|---:|---:|---:|---:|
| LV storage layouts as read in LVI | 168 | 160 | 154 | 130 | 158 | 53 | 16 |
| Shared pair on the twelve named layouts | 149 | 121 | 122 | 86 | 150 | 40 | 16 |

The new endpoint certificate saves 44 reads on the earlier whole population under the same local rules. Recovering a rank by reading these bytes still costs far more than reading the compact rank itself. On order 29 mode 2 the header alone suffices. On order 29 mode 1 just one of nine directory words suffices with the mask supplied. Only one long is present. The header permits one or zero long blocks, so identifying the long also forces all remaining lengths. These charges isolate the boundary decision. A compact version also requires the state stream and changes the alignment of later descriptors.

## Which numbers survive a change among tied schedules?

The [independent check](../test_composition59_sharedlengths.py) builds every reachable interval for the common pair. At the required prefix positions, histogram the two least sufficient signed widths before imposing the actual widths. The entry for the first coordinate uses $1+\operatorname{bitlength}(|z|)$ and the second uses $1+\operatorname{bitlength}(|y|-\mathbf1_{y<0})$. Two-dimensional cumulative sums count every fitting pair. Restore the final absolute record and minimize over states. This rederives every interval price in a separate implementation. Reverse the block recursion, counting all length words on minimum-byte paths. A last block fitting both bounds is counted only once. Width and shear ties on a fixed length word are deliberately identified.

| Order | Mode 0 | Mode 1 | Mode 2 |
|---|---:|---:|---:|
| 29 | 2 | 1 | 1 |
| 41 | 3 | 6 | 6 |
| 53 | 32 | 9 | 10 |
| 65 | 48 | 27 | 32 |

The optimum is unique as a pair, yet has **25,798,901,760** joint length-word choices. All but one stream have the same number of blocks on all their minimum-byte words. Order 53 mode 0 has 20 words with 37 blocks and 12 with 45 blocks. In the first class the header permits 15 full long blocks with remainder 922. In the second it permits 13 with remainder 1,160. The number of header-compatible words changes from $\binom{36}{15}=5,567,902,560$ to $\binom{44}{13}=51,915,526,432$. The needed rank length changes from 33 to 36 bits. Hence on **all** winners the separate and pooled lengths are either $(279,274)$ or $(282,277)$ and the saving remains five bits. The unpooled dense count now straddles a byte boundary. In the second class a dense unpooled string needs 36 bytes against 35 pooled. Under the physical pinned rule the 45-block choice needs one additional opening fragment on this stream, without changing the total file size.


### Price sweep traffic among all byte ties

Requiring just the minimum byte count leaves a further **76 words** to save. Among all layouts attaining 634,404 bytes the best opening plus full sweep costs **787,608 words**. The twelve prices in the same file order are
\[
 17733,19320,19162,\quad43219,42734,44975,\quad
 77620,81812,79519,\quad117537,117099,126878 .
\]

To prove it, keep the same reverse recursion with a secondary charge. Let $w=u+v$ and $D$ be the number of body words. The concatenated primary and escape fields occupy one contiguous bit interval. Each internal word boundary strictly inside a field adds one split. Of the $D-1$ internal boundaries, exactly $\lfloor(h-1)\gcd(w,64)/64\rfloor$ are starts of later primary fields. Another
\[
 \#\{0\le i<K:hw+22i\equiv0\pmod{64}\}
\]
are starts of literals. When $hw$ is even the latter indices start at the residue $-3hw/2\bmod32$ and recur every 32, otherwise none qualify. Subtract these two counts from $D-1$ and add $2h+K$ for the paid spans. At fixed widths the read count cannot decrease on increasing $K$, since the primary spans stay unchanged and every appended literal is paid. Thus taking the fewest escapes still suffices. Keep all widths tied for byte price until evaluating their read counts. At closing add one header word and the pinned rank fragments for the actual number of blocks. Minimize lexicographically by bytes then words. The independent test packs the resulting files and rechecks every bit position against the split calculation.

This strengthens the sweep comparison above without changing the pricing conclusion. The best byte tie can beat the two specialized comparators only if $128p\ge1572$ and $14088p\le5904$ simultaneously, which is impossible. A different byte count may have a better sweep trade.

## Return tests and limits

* **Information available before installation.** One order question matches the unrestricted two-way optimum. Three messages depending only on order already miss the unrestricted price. In the [packet experiment](campaign59_packetfront.md), make the early message depend only on an address class and recompute the full prefix cover. In reverse, keep all ties on the files and require one common acquisition message before both the mode and the price per read. Test the mode-only gap and the four-to-six switch as controls.
* **A different role for the surrounding data.** The same pair can be specified once, yet its schedules still have independent ranks. Knowing the whole directory plus public totals can determine those ranks. Reading sufficient descriptors costs more than reading the compact stored rank here. Try a stronger oracle that uses total offsets across missing descriptors, with paid queries and the same hidden-width counterexamples as [LVI](campaign56_endletters.md). Return any gain to the code for partial prefixes.
* **What remains open.** The menu optimization uses the 52 named lengths and the pinned selected-shear contract. The grid reports byte minima. Only the winning common pair has twelve reconstructed schedules and the secondary read optimization here. The other menu rows supply pair indices, assigned populations and exact prices within the search, without stored physical bytes for every alternate schedule. Extending to all integer lengths, optimizing a joint fee for traffic and directory access, and measuring random-query or wall-clock performance are separate studies. Neither a five-bit change in joint rank nor a cache-line prediction is a five-bit reduction of the pinned files.
