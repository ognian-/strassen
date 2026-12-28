# LVI · Pricing whole ranges of Pascal block lengths

[Preregistered question](fiftysix/continuationfees.md) · [LV reference](campaign55_sloperefit.md) · [Bounds and verified files](../artifacts/campaign56/rangeprices.json) · [Admission test](fiftysix/rangeprices.py) · [Interval solver](fiftysix/_rangeprices.cpp) · [Checks](../test_composition56_rangeprices.py)

## An integer lower envelope

Use the LV tariffs and predictor rules, first block and every closing record absolute. In a block with widths $u,v$ let $w=u+v$, $g=\gcd(64,w)$, $h$ its length, $K$ the exact number of escapes, and $z=wh+22K$. In 64ths of a unit the following are lower bounds on the block price before descriptor crossings, rank and endpoint replays.

| Tariff | Lower bound |
|---|---|
| Pinned storage | $8z+256$ |
| Pinned with words | $9z+(128-g)h+62K+130+g$ |
| Compact with words | $9z+(128-g)h+62K+66+g$ |

For the pinned sweep, the [exact formula](campaign55_sloperefit.md#exact-installed-choices-and-bounds-beyond-them) has constant term three in whole units, including a four-byte descriptor and subtracting one data boundary. Relax the word ceilings. Aligned primary starts save at most $(h-1)g/64$ and aligned side starts at most $\lceil K/32\rceil\le(K+31)/32$. This gives the displayed constants. A compact descriptor costs one byte less.

Relax the two allowed lengths, the number of blocks and escape capacity. Add $\lambda$ whole units per block. For each of the three tariffs and $\lambda=0,4,16,64$ minimize over arbitrary partitions by a one-dimensional recurrence. At an endpoint $j$ (zero based, included), with escape prefix count $P$ under a fixed predictor and widths, write
$$
     h=j+1-i,\qquad K=P(j)-P(i)+[\text{record }j\text{ escapes absolute}].
$$
So for any start $i$ the lower price plus optimal prefix separates into start and end terms. Keep the minimum start term per predictor, width and multiplier. When $i=0$ only the absolute predictor is permitted. Compact noninitial blocks use the predictor from their own endpoint. Treat the compact first interval separately at every endpoint. This computes a valid relaxed minimum $D_\lambda$ in 64ths with *one* pass over the coordinates. Prefix counts use 16 bits, justified by the largest file, and all linear price computations fit signed 32 bits.

## All legal pairs

For $1\le a<b\le N$ write $k=\lceil N/b\rceil$, $K'=\min(48,\lceil N/a\rceil)$. Every feasible schedule has from $k$ through $K'$ blocks by the final interval convention. There is a feasible schedule exactly when $k\le48$, by using only $b$ until closing. Group the integer pairs by this interval. At $K'=48$ the smallest legal $a$ is one, otherwise use the smallest length attaining that ceiling. If $k=K'$ count the strictly ordered pairs in the common length range and all pairs from any additional shorter lengths.

Each such rectangle, possibly cut by the diagonal, has a common lower price
$$
       \max_{\lambda}\{D_\lambda-64\lambda K'\}.
$$
For compact add one word per record at every mandatory crossing among the first $k-1$ full blocks. Descriptor $j$ crosses when $3j\bmod8>5$. Use the smallest $a$ in the range. If that length exceeds one, add at least one replay and one word at every mandatory interior full block. Finally round the body charge up to a multiple of four for pinned storage, or to an integer otherwise, and add the header and its opening word where priced. The receipt gives the best floor, the number of pairs excluded from strict improvement and total pairs. The last column gives the lower envelope indexed by $K'$.

## Physical upper bounds

Start at the three LV paired length choices on each file. Reoptimize all three tariffs on each length pair. Try simultaneous changes of both lengths by $0,\pm16$, then $0,\pm4$, finally $0,\pm1$, using every combination at each scale. At each scale repeat from the three incumbents until no strict improvement. This is finite descent on the sum of integer prices. Identical length trials and repeated interval quotations are memoized. For each fixed pair use the exact LV optimizer on all block schedules, predictor states, widths and escape placements determined by those choices. Emit the resulting physical format. Decode every pair in the forward sweep with the original native reader, verifying the field bytes by encoding again and checking every word and replay charge against the optimizer. In the archive each fit gives the two lengths, total, bytes, words, replays and the schedule of length, predictor, widths and number of escapes.

A gap between these bounds is a real limitation. Even a schedule locally minimal in both lengths can lose to a disjoint range, and some of the relaxed prefix choices cannot share one length pair. The bound never discards a candidate strictly beating the certified upper price. Both the free comparisons here and the priced address experiment need to be kept when making any operational comparison.

## The twelve streams

Count a length pair once per file. There are 7,372,092,079 legal pairs for each tariff. The search evaluated 1,133 such pairs in full, making 1,475,690 interval queries of which 1,096,206 were distinct within their files. Lower prices cover all legal pairs. The totals below allow a different choice on each stream and retain the same header and signalling rules as LV.

| Tariff | LV floor | New floor | LV feasible | New feasible | Strict improvements | Pairs excluded from strict improvement |
|---|---:|---:|---:|---:|---:|---:|
| Pinned storage | 625,688 | 626,040 | 632,832 | 632,592 | 9/12 | 5,641,546,673 |
| Pinned with words | 1,398,810 | 1,405,487 | 1,413,828 | 1,413,514 | 8/12 | 4,653,387,332 |
| Compact with words and replays | 1,398,810 | 1,405,262 | 1,430,405 | 1,425,696 | 9/12 | 656,439,399 |

Every one of the 36 floors rose strictly. Each remains strictly below its verified schedule. The compact tariff benefits most from new schedules and rules out the fewest pairs. Its largest single gain is on the 53,995-record stream. Lengths 32 and 2,080 yield 99,683 bytes, 114,049 word reads and 41 replays, totalling 213,773 against 214,694 in LV. The lower bound there grew from 210,501 to 211,670. A finer bound could retain the possible positions of the first few long intervals, reusing prefixes, and check where descriptor alignment forces a large penalty. The [offset example](campaign56_offsettour.md) gives a reason to keep testing hard constraints directly even when several multiplier prices agree.

The build reuses the LV solver with its former entry point renamed to `archive_driver`. A compiler may warn that this unused function lacks an explicit return. The new executable calls only the new entry point and the underlying solver methods.
