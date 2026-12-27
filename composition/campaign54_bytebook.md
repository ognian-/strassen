# Mid-LIV assessment · Pricing a finite dictionary

[Proposal and limits](campaign54_compression.md) · [Encoder and decoder](liv_pilot/bytebook.py) · [Exact results](../artifacts/campaign54_pilot/bytebook.json) · [Independent union calculation](../test_geometric_pilot.py)

**In this format a fixed rank for a well-chosen subset beats a fixed rank for the whole table. The optimum over arbitrary prefix addresses is also computable.** On the uniform two-byte census the latter still costs 5,871 bytes more than the raw file. These are calibration results, under a fixed public model.

## The exact comparison

The source comprises 0 through 65,535 in order, two bytes per block, high byte first. The external contract supplies this width, the number of blocks and the codebook to both ends. The encoder has to support every sequence of this length. It must price each block independently. Its choices cannot depend on the block number. This compares payloads before any charge for selecting a format, constructing a table or storing the block count. The full file experiment needs those charges too.

* Send `0` and the 16 raw bits, or `1` followed by a prefix address and a correction. For correction $e=X-p$ send the positive integer $2e+1$ for $e\ge0$ or $-2e$ otherwise, in binary preceded by one zero per binary digit after the first. Its length is $1+2\operatorname{bitlength}(|e|)$, with bit length zero for zero.
* Construct the proposed table **forward** from the listed first 32 primes and nondecreasing index lists of lengths 1 to 3 with repetitions. The counts are 32, 528 and 5,984. Sort by product. The table has 6,544 distinct entries and needs 22 unsigned bits for its largest value 2,248,091. Exactly 3,405 values fit in two bytes. The last inside is 65,533, the first outside 65,549. Keep ordinary integer differences until after addition and the range check. The tests include a large positive table entry corrected to zero.
* Except for the length-first control, use canonical codes in increasing order of length and then value. Start with the all-zero word of the first length. Increment and append zeros when passing to the next length. Choose a literal on a tie, then the least absolute error and the smaller value among equally cheap records. Count every minimizing choice, including the literal. Send bits from the high end of each byte and pad with zeros only at the end. Reject spare addresses, truncated words, values outside the declared width, surplus bytes and nonzero padding.
* In the length-first control use `0`, `10`, `11` for tuple lengths one through three. For length $k$ use the fixed-width rank $\sum_{j=1}^k\binom{i_j+j-2}{j}$. The shifted labels $i_j+j-2$ form a strictly increasing subset of $0,\ldots,30+k$. Ranking by the largest differing element proves bijectivity. The complete addresses have 6, 12 and 15 bits. For truncated binary on the joint list the first $8192-6544=1648$ addresses have length 12 and the rest length 13.

| Public rule | Bits before padding | Bytes | Strict wins over the tagged literal | Extra bits with nearest value |
| --- | ---: | ---: | ---: | ---: |
| Raw, no tags | 1,048,576 | 131,072 | — | — |
| Literal tag on every block | 1,114,112 | 139,264 | 0 | — |
| Length first | 1,110,867 | 138,859 | 1,515 | 407 |
| Joint 13 bits | 1,107,302 | 138,413 | 3,405 | 0 |
| Joint truncated binary | 1,103,271 | 137,909 | 5,788 | 0 |
| Only in-range entries, 12 bits | 1,098,137 | 137,268 | 9,165 | 0 |
| Best fixed size, selected 2,048 | 1,097,728 | 137,216 | 6,144 | 0 |
| Best variable size, selected 3,142 | 1,095,541 | 136,943 | 10,378 | 0 |
| Best variable size, every record addressable | 1,095,542 | 136,943 | 10,378 | 263 |
| Regular grid $8+16j$, 4,096 entries | 1,093,632 | 136,704 | 12,288 | 0 |

The nearest rule keeps the literal fallback and uses the cheaper address if the two nearest values tie. In the length-first control it makes **169** strictly worse choices. The first is $X=4$. The exact pair $(1,1)$ costs $1+12+1=14$. Either 3 or 5 plus a correction of magnitude one costs $1+6+3=10$. The selected word is `1000001011`. A three-index record can at best tie a literal in that control. With joint 13-bit addresses the nearest criterion attains the best length throughout. Using the full table with a different address rule can therefore change even the yes-or-no answer about nearest selection.

The [archive](../artifacts/campaign54_pilot/bytebook.json) gives address and correction totals, winning lengths, tie multiplicities and byte digests. The replay regenerates the minimizing names and emits and reads every stream. A second implementation compares the two sorted neighbours **in each width class** at every input.

## A sharp all-width lower bound

Let $B\ge4$. Allow **any** integer centres with **any** binary prefix addresses, a one-bit literal versus dictionary tag, and the same signed correction. The address must be read before the correction and cannot depend on it. Use a uniform $B$-bit input. Even with the optimal permitted choice for each input,
$$
       \boxed{\mathbb E[\text{bits}]\ \ge\ B+\tfrac{11}{16}} .
$$

Write the saving against the tagged literal from an address of length $b$ at distance $d$ as
$$
          (R-2\operatorname{bitlength}(d))_+,\qquad R=B-b-1 .
$$
For $R>0$ its sum over the **entire** integer line is
$$
          h(R)=\sum_{t=1}^R(2^{1+\lfloor (R-t)/2\rfloor}-1).
$$
This counts the interval where the saving reaches each positive height $t$. Clipping at an endpoint or overlapping a better description can only reduce the total. The first four sums are $1,2,5,8$. The maximum of $h(R)/2^{R+1}$ is $5/16$ at $R=3$. Indeed $h(R+1)-h(R)=2^{1+\lfloor R/2\rfloor}-1<h(R)$ for $R\ge3$. At even $R\ge4$ use the last two summands in increasing order of size and at least two earlier ones. At odd $R\ge3$ the largest summand alone matches the increment.

Now sum over records and apply the [Kraft inequality](https://web.stanford.edu/class/stats311/lecture-notes.pdf#page=36). Each address occupies the fraction $2^{-b}$ of the binary tree and these fractions sum to at most one. The mean saving is at most $5/16$. Equality requires full Kraft sum, length $B-4$ for every contributing address, no overlap of their positive intervals and no lost endpoints. Centres $8+16j$ for $0\le j<2^{B-4}$ attain equality. At $B=4$ the sole address is empty.

The result also gives a source control. For any law with largest atom $p_{\max}$ the mean saving is at most $(5/16)2^B p_{\max}$. Beating raw storage in this format requires $2^B p_{\max}>16/5$. This necessary test does not predict a win. The bound applies conditionally to each already shared state for immediate lengths, even if a future optimizer supplies the choice. Context-dependent tags, jointly coded corrections and mixtures of block widths call for their own bounds.

### Best single width on the supplied table

At $B=16$ the total saving at width $b$ is at most $2^b h(15-b)$. For $b=0,\ldots,10$ the largest such bound is 15,360. At 11 the bound is 16,384. At 12 all in-range entries together give 15,975, and every out-of-range entry is too far to contribute. At 13 and above the sum is at most 6,810 using the actual table. Width 11 attains its bound. Scan the in-range entries in order and take the first, then each one at distance at least three from the last taken. There are 2,849 positions. Use the first 2,048. Each earns four at its centre and two at either neighbour.

## Best prefix addresses for this particular dictionary

Let $G$ denote the total saving in bits over the 65,536 inputs and let $S$ denote the sum of address weights $2^{14-b}$ for the names of length at most 14. Kraft gives $S\le16384$. If any longer name is compulsory, $S\le16383$, since $S$ is integral. Names of length 15 or more cannot win strictly. Introduce the score
$$
                  U=6G-5S.
$$
This choice gives a ten-bit and a twelve-bit address the same score on an isolated centre. The gain from shortening a twelve-bit address to ten is ten bits on its full interval and the extra weight is twelve.

### An upper bound retaining the unused capacity

1. A width at most nine has individual score at most $-7$ by $6h(15-b)-5\cdot 2^{14-b}$. Removing such a name increases $U$ by more than six, even with overlaps. It suffices to exclude these names when seeking a score within six of the maximum. Replacing every ten-bit name by a twelve-bit name does not decrease $U$ and preserves $S\bmod12$. The full loss on the line is at most ten per name, by comparing the two gains **pointwise**. Remaining out-of-range names can contribute no saving at widths 11 through 14. We can drop those with zero benefit for the upper bound, defining $S$ on the retained names. A design requiring all names either has such discarded names or uses a width at least 15 for some of them. The strict capacity bound then applies to the retained set. For the width-at-most-nine exclusion, removing those names and using the unrestricted maximum below already gives $6G\le29512-7+5\cdot16384$.
2. On each integer position set $w$ to 0 for absent or $1,2,4,8$ for widths $14,13,12,11$. The gain at that position is
$$
 g_j=\max\{b(w_j),b(w_{j-1})-2,b(w_{j+1})-2\},\qquad b(w)=\operatorname{bitlength}(w).
$$
Allow positive $w$ only at supplied active entries. A gap of at least three separates independent groups. There are 2,695 groups, the largest with 67 entries. Keep the two previous weights and the running residue of $S$ modulo twelve. Appending $w_j$ finalizes $6g_{j-1}-5w_j$. Use zeros on both sides. Take the largest score for each final residue and combine groups by summing residues and maximizing the sum of scores.
3. The maxima for residues 0 through 11, allowing unlimited capacity in the relaxed calculation, are
$$
 (29508,29509,29510,29505,29506,29507,29508,29509,29510,29511,29512,29507).
$$
For original retained capacity $s$ use the corresponding entry $U_{s\bmod12}$ to bound $G$ by $\lfloor(U_{s\bmod12}+5s)/6\rfloor$. The best bounds through capacities 16,384 and 16,383 are **18,571 and 18,570**. In particular 18,572 would require simultaneously the unconstrained maximum and a capacity with the wrong residue.

### Attainment

Use the maximizing score in each group, breaking ties by larger weight and then the lexicographically larger weight list. This gives $U=29512$, $S=12418$. On $(158,159,161)$ change $(4,0,4)$ to $(4,2,8)$. The extra capacity is six and the score falls by six. Upgrade 330 isolated twelve-bit names to ten. Use the first 330 interior names at distance at least seven from both immediate neighbours, starting at 689 and ending at 14,457. Each upgrade preserves the score. This fills the entire capacity. The counts at lengths $10,11,12,13$ are $330,1,2737,74$.

To keep every record addressable, extend the first thirteen-bit name to fourteen bits. This loses at most one bit in total since its positive saving is confined to the centre. The freed subtree of depth 14 fits all 3,402 remaining names at depth 26. The numerical upper bounds are thus both attained. The difference disappears on rounding to bytes for this complete census.

### A second proof through unions

The [independent test](../test_geometric_pilot.py) confirms the score maximum, its capacity and the number of maximizing subsets after reduction. For this calculation alone replace every eleven-bit name by twelve. The saving falls by at most three and four capacity units are freed, so $U$ increases by at least two. A fourteen-bit name can be removed if already covered, or improved to thirteen if uncovered. A thirteen-bit name adjacent to a twelve-bit centre loses at least four units of score against deletion. Thus in a normalized optimum choose the twelve-bit set $T$ in the active set $A$, and give thirteen bits to every point of $A$ outside $J=\bigcup_{x\in T}[x-1,x+1]$. Intervals here are integer sets. The resulting score and capacity are
$$
      U=2|A|-8|T|+6|J|-2|A\cap J|,\qquad
      S=2|A|+4|T|-2|A\cap J|.
$$
Process selected centres in increasing order. For each new interval count only the part after the rightmost previous endpoint. Keep the best value ending at each of the preceding two possible positions and the best value ending earlier. On ties retain the union of possible loads and sum the numbers of choices. This uses only ordered interval unions. It gives **52,907,793,607,425,320,455,539,393,943,162,667,296,358,400** maximizing subsets. Every one has load 12,418. The count is for this reduced score problem, before the final capacity adjustment. Choosing any one of these sets by a fixed rule needs no selector. Letting a data-dependent sender choose freely among all of them and requiring its identity would take 146 fixed bits.

The general-purpose comparison, adaptive record laws, shared state and moving boundaries remain [questions for the proposed line](campaign54_compression.md). A guarantee for the particular tagged format is compatible with gains from more informative contexts.
