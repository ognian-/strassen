# Campaign LIV · Random access to the Pascal slopes

[Plan](campaign54_plan.md) · [LIII](campaign53_boundaries.md) · [Frozen choices](fiftyfour/prospective.md) · [All twelve raw streams](../artifacts/campaign54/pascaldata.json) · [Integer search](fiftyfour/splitstream.cpp) · [Encoding](fiftyfour/_passages.py) · [Tests](../test_composition54_passages.py)

**Two lengths save 2,336 bytes. The entire saving disappears at a very small positive price for a comparison.** Changing the address law has an independent effect. Reusing the previous block is helpful on locally correlated calls and expensive on the equally long shuffled control.

## The physical contract

Regenerate 363,353 ordered pairs, including the inactive entries. The old tags and ordering remain in the control. Require an origin divisible by 64 bytes. Four unsigned 16-bit integers give two full lengths $1\le a\le b\le n$, stream length $n$ and block count $k$. Each of the first $k-1$ lengths is $a$ or $b$. The final length lies in $[1,b]$. Uniform uses $a=b$. Start every block on a new eight-byte word, with no other padding within it. Place a directory at the end. Each aligned four-byte descriptor gives a starting word number relative to the body, two four-bit widths $u,v$ and one auxiliary byte.

Use the same signed primary field and escape rule throughout. The most negative first field introduces a local exception number in the second, interpreted as unsigned. After $h$ primary records at width $w=u+v$, the $K$ exceptional pairs occur in order as 10 and 12 signed bits. Require $1\le u,v\le12$ and $K\le2^v$. All offsets fit. Even a record with an exception uses at most 46 bits before end rounding, hence at most one word per record overall. Independently validate the fit histogram and all 144 prices on every selected block. Decode every record, run the held reads directly and encode the resulting pairs back to identical bytes. The [file and trace evidence](../artifacts/campaign54/passages.json) includes lengths, digests and complete counts. No query needs an earlier slope value.

Let $D=\lceil(hw+22K)/64\rceil$ and $g=\gcd(w,64)$. The number of aligned words read on one complete sweep, counting again on each call, is
\[
 R=2h+K+D-1-P-S,\qquad
 P=\lfloor(h-1)g/64\rfloor,\quad
 S=\#\{0\le i<K:hw+22i\equiv0\bmod64\}.
\]
Each of the $D-1$ interior boundaries contributes a split except at these exact seams. The first primary start is external. When $hw$ is even the exceptional starts solve $i\equiv-3hw/2\bmod32$ and otherwise there are none. A separate reader counts physical spans directly. Bill $4+8D+\lambda R$ per block, plus eight per file. Use $\lambda=0,1$. Opening the file and locating the block are separate charges below.

## Certifying the search over all integer lengths

[Bytes](../artifacts/campaign54/twosizes.json) and [priced sweep](../artifacts/campaign54/twotariffs.json) include the lower bound, grid incumbent, pair trials including repeats, expanded positions, distinct interval evaluations and allocated cache slots. Each witness gives its lengths, price without header and blocks $[h,u,v,K]$.

1. Allow arbitrary lengths. At price zero find the exact optimum. At price one relax $P\le hg/64,\ S\le K/32+1$. The relaxed cost is $(4-2\lambda)+(8+\lambda)D+\lambda((2-g/64)h+62K/64)$. Compute the suffix minimum in units of $1/64$. For a fixed width choice write $e_j$ for the prefix exception count and $F_j=wj+22e_j$. On $[i,j)$, $D$ equals the difference of the two integer quotients of $F$ by 64, plus one if the right remainder exceeds the left. For each of 64 remainders keep a monotone queue of endpoint minima with key
\[
 64\,\mathrm{suffix}(j)+(512+64\lambda)\lfloor F_j/64\rfloor
       +\lambda((128-g)j+62e_j).
\]
   Work backwards. Insert $i+1$ and expire endpoints with $e_j>e_i+2^v$. Taking the best over all widths gives the recursion. Round the resulting bound $L$ up to integer units. Since actual prices are integral, the reduced cost $C(i,h)+L(i+h)-L(i)$ is nonnegative. It telescopes along a path. Thus for an improvement every partial sum must stay strictly below the current gap.
2. Bound useful lengths at each position. Splitting one interval on an even prefix with the old widths preserves legality. The extra descriptor and padding cost at most 12. At price one the formulas give at most 16 in total. Indeed $D_1+D_2-D\le1$, $P-P_1-P_2\le2$ and $S-S_1-S_2\le2$. For the last bound, if the full primary bit count is even both pieces have even bit count, and each counts a residue modulo 32. The difference is integral and strictly below three. Odd total gives $S=0$. Consequently a prefix with excess at least the incumbent gap plus this margin excludes **every** longer edge by suffix consistency. The bisection only excludes lengths using such high values. A low observation can leave extra work. No assumption of monotone excess is needed.
3. Compute the best uniform length, then strengthen the incumbent on multiples of 32. Sweep all remaining $a$ that could fit first. A larger first length beyond the limit is also excluded. For each $a$ check every affordable initial run followed by one tail. When both full lengths occur one has $a+b\le n$ and the first $b$ fits at zero or after a run of $a$. These bounds cover all remaining candidates, including a full block followed by a truncated one. At fixed pair and depth, keep positions ordered by number of long blocks, with the cheapest reduced cost per position. A short successor can coincide only with the previous long successor. Recover the winner with a fresh backward recursion on all positions. The independent small-stream tests try every length pair and every width. On the full streams the improvement with unrestricted integer lengths over the 32-step pilot totals 84 bytes and 110 priced units respectively.

## What must be retained for addressing?

Set $m=k-1$. Given the header, allowed counts $r$ of long blocks satisfy $1\le n-ma-(b-a)r\le b$. There are $C=\sum_r\binom mr$ sequences, or one for uniform. Recovering the entire sequence without data probes thus takes at least $\lceil\log_2 C\rceil$ fixed bits in this header model. Rank first by $r$ and then by $\sum_{i=1}^r\binom{j_i}i$ for zero-based positions in increasing order. Unrank greedily from the last position. Across files the sums of fixed widths are 280 and 303 bits. This prices explicit recovery of boundaries. A decoder allowed to infer them from stored values has a different information problem.

* **Pinned** uses the first spare descriptor bytes for the rank. On opening, expand to $m$ bits, 310 or 334 across the twelve files. Boundary $j$ has address $ja+(b-a)\operatorname{popcount}(\mathrm{mask}\bmod 2^j)$. Binary search then reads just one descriptor. Uniform uses division.
* **Compact** stores consecutive three-byte descriptors followed by the rounded rank. This saves one byte per descriptor less the rank bytes but adds unaligned reads.
* **Inline** puts the prefix count and flag in the fourth byte of each descriptor, which fits on these files. Read the actual address at every comparison. Reuse the last successful lower probe.

| Layout fixed by objective | Bytes | Opening words | Sweep words | Sweep comparisons | Shuffled misses, 49,152 calls | Local misses, 49,152 calls |
|---|---:|---:|---:|---:|---:|---:|
| LIII tag 5 | 735,252 | 12 | 982,992 | 0 | 45,159 | 7,364 |
| Uniform bytes | 735,416 | 12 | 798,572 | 0 | 45,130 | 7,394 |
| Pair bytes, pinned | 733,080 | 52 | 797,902 | 1,802,568 | 45,041 | 7,245 |
| Pair bytes, compact | 732,798 | 29 | 879,669 | 1,802,568 | 44,969 | 7,233 |
| Pair bytes, inline | 733,080 | 12 | 2,245,439 | 1,802,568 | 45,010 | 7,253 |
| Uniform priced | 740,852 | 12 | 788,119 | 0 | 44,879 | 7,385 |
| Pair priced, pinned | 738,256 | 55 | 788,144 | 1,823,665 | 44,823 | 7,296 |
| Pair priced, compact | 737,953 | 26 | 870,305 | 1,823,665 | 44,806 | 7,296 |
| Pair priced, inline | 738,256 | 12 | 2,261,034 | 1,823,665 | 44,816 | 7,308 |

Misses use 64 lines of 64 bytes with least recently used eviction, starting with the opening accesses. Their own misses are archived separately. Trace order is active forward, active reverse, full, full shuffle, first 4,096 shuffled, local from zero and local from the first shuffled address. Each record gives calls, opening misses, service misses, spans, bytes touched, spans crossing a word, word loads, spans crossing a line and comparisons. Both [predictions](fiftyfour/prospective.md) hold. For example changing only the local start gives 7,259 misses on the pinned storage plan. A smaller file can give fewer cache misses while increasing word reads.

## A comparison is a separate purchase

The [exact envelopes](../artifacts/campaign54/blockfees.json) include opening words and use whole frozen families. Pricing a word at $p$ with free comparison on one full sweep, the winners are compact storage, pinned storage, pinned priced, uniform priced. The ties are $47/13624,\ 5176/9755,\ 649/17$. At $p=1$ the pinned priced saving over uniform is 2,528, exhausted by a comparison fee of $2528/1823665$. On local calls the switch is from pinned storage to uniform storage at $2666/230651$. Endpoints include both winners. Refitting or mixing files could alter these thresholds.

For any nonuniform layout in the block-boundary comparison model a stateless address needs at least one comparison. On **each stream** the gap between the uniform winner and even the relaxed arbitrary-partition bound is smaller than $n$. Thus at one unit per comparison on the sweep, uniform wins within the aligned four-byte family at either word price, even allowing another choice of lengths. This argument assumes comparison-only location on nonuniform layouts. A direct arithmetic address formula or a lookup with separately priced memory needs its own bound.

For fixed lengths the optimal ordered tree on weights $w$ has cost zero on one block. On a longer interval add its total weight to the least sum of the two child optima over all internal boundaries. For the sweep this lowers the two comparison counts to 1,725,535 and 1,697,616. With public previous address, the next weight for block $j$ is proportional to $h_j+n\,m_j$, where $m_j$ counts the seven specified shifted addresses landing there with multiplicity. The uniform law is stationary. Sum the conditional minima over every previous address to obtain the exact stationary comparison bound. The archive gives numerators with denominator $8n^2$. The first held call uses the ordinary tree.

On the storage layout the local sequence needs 220,643 comparisons with the fixed optimal tree, 119,411 checking the previous block first, and 113,328 with conditional optimal trees. On the equally long shuffled control the same rules spend 220,559, 282,876 and 237,297. The middle rule needs at most one retained block number, charged separately in bits per file, with 14,692 changed cells between local calls and 115,784 on the shuffled control. The last rule treats context and tree selection as free, so its count gives no runtime or total storage advantage by itself. A useful next test is to encode a small family of these conditional trees and charge their selection under a changing mixture of local and uniform calls.

