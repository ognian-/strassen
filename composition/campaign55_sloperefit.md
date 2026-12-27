# LV · Predicting slopes while choosing the boundaries

[Prediction](fiftyfive/instruments.md) · [LIV format, predictor and local lower bound](campaign54_pascalstates.md) · [Search](fiftyfive/_slopeprices.cpp) · [Replay](fiftyfive/sloperefit.py) · [Schedules](../artifacts/campaign55/sloperefit.json) · [Independent rankless read](../test_composition55_sloperefit.py)

**Global length determines all 57 formerly ambiguous block flags, with zero primary probes.** On the same twelve Pascal files, jointly fitting the widths, shears and boundaries also reverses the earlier sweep price comparison. At one unit per word the selected nonuniform plans had lost to uniform by 116 before location costs. The refitted plans win by 4,916 on the same terms. Every stream changes both its old storage-optimal uniform length and its pair of lengths.

| Contract | Layout | Bytes | Sweep words | Replayed endpoints | Charged total |
|---|---|---:|---:|---:|---:|
|Storage, pinned selected shear|Uniform|637,148|788,530|0|637,148|
|Same|Two lengths|632,832|787,736|0|632,832|
|Storage and words, pinned selected shear|Uniform|644,900|773,844|0|1,418,744|
|Same|Two lengths|640,308|773,520|0|1,413,828|
|Storage, words and replays, compact own endpoint|Uniform|652,854|858,023|238|1,511,115|
|Same|Two lengths|647,516|782,582|307|1,430,405|

One unit buys a byte, each charged word read or each additional charged endpoint replay. The comparison includes opening. In the last two rows the predictor is the prescribed state minimizing the absolute sheared first component of the block's own final record, ties by state. The reader can remember one such answer. Pinned files store three bits in each descriptor to select among all eight states. In both formats block one and the last record of every block stay absolute. The [native reader](fiftyfour/pascalstates.cpp) checks all 363,353 pairs in every family and replays all eight orders in LIV order. We verify the encoded body again from decoded coordinates. Each archive schedule gives lengths, then blocks as length, state, widths and escape count. The metrics include opening and report words, comparisons, cache misses and replays. The displayed prices charge neither comparisons nor transient work.

## Exact installed choices and bounds beyond them

Uniform covers every positive integer full length with a legal one-byte block count. For paired schedules, the installed menu includes all 51 distinct full lengths in the earlier uniform and paired winners for [storage](../artifacts/campaign54/twosizes.json) and [priced access](../artifacts/campaign54/twotariffs.json), plus the three new uniform winners on that stream. Require $a<b\le n$, at most 48 blocks, each nonfinal length either $a$ or $b$, and any final length from one through $b$. The 12,460,610 interval requests use 5,442,870 distinct intervals within streams for the paired searches alone. Testing every pair of integers instead would give over a billion nominal pairs for just the largest stream. The paired optimum is certified within the installed menu. We use a relaxation for unrestricted comparisons below.

At step $j$ the number $l$ of long full blocks determines the next position $ja+l(b-a)$. Every choice of next interval is independent of the earlier shear choices. For each of 144 width pairs and each permitted state prefix counts of escape events give the exact number $K$ after restoring the last absolute record. Reject $K>2^v$. Use $w=u+v$, $D=\lceil(hw+22K)/64\rceil$, $g=\gcd(w,64)$ on a block of length $h$. The aligned storage is $8D$ plus a descriptor of four or three bytes. Before compact descriptor crossings or replays the word count is
$$
 2h+K+D-1-\lfloor(h-1)g/64\rfloor
 -\#\{0\le i<K:hw+22i\equiv0\pmod {64}\}.
$$
Each field and descriptor takes one word plus each internal word boundary. Of the $D-1$ internal data boundaries the subtractions identify exactly the aligned field starts. The last subtraction uses $i\equiv-3hw/2\pmod{32}$ for even $hw$, empty otherwise. A compact descriptor starting in byte 6 or 7 of a word costs one extra word on each access. A noninitial own block with $h>1$ charges one replay plus the exact final primary read and its side read if escaped, including splits.

Thus retaining just the cheapest path per $(j,l)$ suffices until closing. For $k$ blocks the number of schedules is
$$
 C=\sum_{0<n-(k-1)a-l(b-a)\le b}\binom{k-1}{l}.
$$
For uniform use one. Add the eight-byte header and its one opening word where priced. For $t=\lceil\log_2 C\rceil$ pinned opening reads $\lceil t/5\rceil$ rank fragments. Compact pays $\lceil t/8\rceil$ bytes and all touched words at the actual trailing alignment. These costs depend only on $k$ at fixed lengths, so testing every closing step completes the optimization.

There is also a rigorous interval across **all** partition choices, even permitting more lengths and unrestricted predictors from the same eight states. For a storage-only pinned file bound each block below by $4+8(hw+22K)/64$. At unit word price both formats are bounded below by
$$
 1+[9(hw+22K)+(128-g)h+62K]/64.
$$
Indeed the aligned side starts are at most $1+K/32$, the primary starts at most $hg/64$ and the descriptor costs at least three bytes. Omit capacity, rank, crossings of descriptors and replay costs. Keep final records absolute. These linear bounds allow arbitrary partitions by a minimum per state and width of previous prefix price less its running linear contribution. Add the ending contribution, substituting the absolute last record, and minimize again. Induction gives the relaxed minimum. Round up once per file after including the header. The lower sums are **625,688** and **1,398,810** respectively. The archive's `search` row gives menu count, distinct intervals, requests and both lower bounds.

On every stream the appropriate uniform winner is less than this lower bound plus the record count. Consequently one unit per comparison on every access restores uniform's advantage over every genuinely nonuniform comparison-only scheme in this aligned class, since each lookup needs at least one decision. On the fitted pinned unit-word pair the 1,963,608 binary-search comparisons consume the entire advantage at $4916/1963608$ per comparison. See the [separate tree test](campaign55_addresslaw.md) for conditional location on the original layouts.

## Recovering the rank from the header and directory

With $D$ known from offsets or the end of the body, a candidate length $h$ needs and, for arbitrary escape placements in the local oracle, admits exactly
$$
 \max(0,1+\lfloor(64(D-1)-hw)/22\rfloor)
 \le K\le \min(h,2^v,\lfloor(64D-hw)/22\rfloor).
$$
For each nonfinal block test both lengths. Count the forced longs. For each possible number of additional longs the header fixes the final length. Require its own interval nonempty. This uses all offsets and the header, with **no** primary field. On the old selected pair files there are 57 ambiguous nonfinal positions on six files. The allowed additional-long counts on those files are exactly $6,4,8,17,20,2$, each the full ambiguity count. All are long. The previous sum of local worst-case charges was 20,546. The new schedules have 17, ten and zero ambiguous positions by tariff, again every one forced long. A separate test with only the header, compact three-byte descriptors and body size counts feasible complete length words by direct dynamic programming and finds one each on all 48 files. The result prices primary probes only. The table above still pays rank and normal opening. Scanning every descriptor to save rank can cost more.

Here is a general obstruction when the public total does leave choices. Assume ambiguous short and long escape intervals are strictly separated and all legal placements are possible independently. Permit adaptive probes of escape status and ordinal in the common first $a$ primaries of nonfinal blocks. Write $c_i=a-L_i+1$ for the [local price](campaign54_pascalstates.md#recovering-a-boundary-flag-from-ordinals), where $L_i$ is the short minimum. If the total fixes zero or all unresolved longs the price is zero. For one intermediate allowed count the exact worst cost is $\sum c_i-\max c_i$. With two adjacent allowed counts the price is $\sum c_i$.

For the upper bounds solve all but the most expensive when one count is known, otherwise solve all. For necessity, in each block answer like a long block with all its escapes first. Before probe $c_i$ enough uninspected positions remain after the initial escapes to complete a short block as well. At that probe commit either way and continue consistently. Interleaving cannot force earlier commitments. With a fixed intermediate weight an adversary can spend the first commitments leaving both kinds needed among the last two. With allowed counts $s,s+1$ it can assign exactly $s$ longs in the first $m-1$ commitments among $m$ unresolved positions. The last bit can still go either way. This proves both lower bounds. No claim concerns simultaneous word probes, probing the last block or correlated source restrictions. The original ambiguity example with overlapping count intervals still rules out universal rank removal.
