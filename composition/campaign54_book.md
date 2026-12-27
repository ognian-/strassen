# LIV · A sign choice changes the optimal dictionary

[Registered grammar](campaign54_bookplan.md) · [Uniform pilot](campaign54_bytebook.md) · [File protocol](campaign54_fileplan.md) · [Census and prices](../artifacts/campaign54/bookprices.json) · [Files and ties](../artifacts/campaign54/bookfiles.json) · [Independent checks](../test_composition54_book.py)

**On four consecutive positions, a dictionary can be uniformly optimal in either direction and still require an early decision that costs arbitrarily much on a weighted source.** Three positions always admit a common optimum in the interior. This is a finite example of the [common decision problem](campaign54_memory.md) inside a scalar code.

The file tests also separate two questions about the proposed small table. It paid for its 52-byte description on both planted files, beating every other dictionary row, and lost to bzip2 on both. Shuffling full records kept the savings. Shuffling bytes destroyed them. On the eleven unplanted original files the best paid dictionary row per file took 65,941 and 56,310 bytes, against 30,420 and 29,532 for native XZ. There is no general compression win.

## Uniform sources with an unequal sign price

For a uniform $B$-bit word, pay one tag bit, then either $B$ literal bits or a prefix address and a signed correction. Let $\ell(d)$ be the correction length, $b$ the address length, $s=B-b$ and
$$
q_t=\#\{d:\ell(d)\le t\},\qquad h(s)=\sum_{t=1}^{s-1}q_t.
$$
One address can save at most $h(s)$ bits summed over all inputs against the **tagged** literal. At each height count all displacements earning at least that saving. Extending to the integer line removes endpoint clipping. Summing over addresses counts overlaps repeatedly, so the mean saving is at most $\max_s h(s)/2^s$ by the address Kraft inequality. This is the [pilot interval argument](campaign54_bytebook.md#a-sharp-all-width-lower-bound) with no symmetry assumption.

| Residual law | $q_t$ for $t\ge1$ | Largest possible mean saving | Minimum mean total length |
| --- | --- | ---: | ---: |
| Signed gamma | $2^{1+\lfloor(t-1)/2\rfloor}-1$ | $5/16$ | $B+11/16$, $B\ge4$ |
| Separate zero flag | $2^{\lfloor t/2\rfloor}$ | $3/8$ | $B+5/8$, $B\ge3$ |
| Any prefix residual | Law dependent | At most $1/2$ | At least $B+1/2$ |

For the flag, zero costs one bit, $+1$ costs two and $-1$ costs four. At price $t\ge2$ the allowed corrections form $[1-r,r]$ for $r=2^{\lfloor t/2\rfloor-1}$. Thus $h(2),h(3),h(4)$ are $1,3,5$. For $s\ge3$, $h(s)>q_s$ by induction from $s=3,4$ since $q_{s+2}=2q_s$ and $h(s+2)=h(s)+q_s+q_{s+1}$. The ratio decreases strictly beyond $s=3$. For arbitrary residuals use
$$
2^{-s}h(s)=\sum_{\ell(d)<s}2^{-\ell(d)}
(s-\ell(d))2^{-(s-\ell(d))}\le\tfrac12
$$
by the residual Kraft inequality. The constant is asymptotically sharp. Use an empty address at zero, put $2^{B-1}-1$ in-range corrections at depth $B-1$, and use the spare prefix for all others.

**Equality for the flag.** Write $m=2^{B-3}$. Equality needs full Kraft mass at length $B-3$, hence exactly $m$ centres. Each earns two at $v$ and one at $v+1$. Every interval must fit and the intervals must be disjoint. Conversely these conditions suffice. The centre sets are precisely the $m$-edge matchings on a path of $8m$ vertices, and there are $\binom{7m}{m}$. Indeed subtract $j-1$ from the $j$th ordered start to remove the compulsory gaps. If a centre set must also attain the uniform optimum with the sign reversed, omit centre zero as well, leaving $\binom{7m-1}{m}$ choices. At 16 bits an arbitrary choice of geometry costs **33,922** or **33,921** fixed selector bits respectively, with addresses then assigned in order. A pre-agreed grid needs no such selector.

## When does one optimal table work for both directions?

This is an analytic sensitivity test. The reflected flag and the optimizing sets here never enter the registered file competition. Keep centres at least one step from each boundary and never adjacent, so either sign attains the uniform bound. Given counts $c_i$, the gains from centre $i$ become
$$
g_+(i)=2c_i+c_{i+1},\qquad g_-(i)=2c_i+c_{i-1}.
$$
Distinguish choosing centres after knowing the orientation from installing one set before it is known. Allow unused slots to be filled far from the data.

**Three positions suffice for agreement.** Suppose counts $(a,b,c)$ sit on positions $0,1,2$ in relative coordinates, with the whole neighbourhood in the permitted interior. Assume $m\ge3$. The alternating sets $\{0,2\}$ and $\{-1,1,3\}$ earn $2a+b+2c$ and $a+2b+c$ respectively, each in either direction. A set containing 1 can take both outside neighbours $-1,3$. Otherwise 0 weakly dominates $-1$ and 2 weakly dominates 3, in both directions. Choosing the better alternating set therefore works for both. The slots can always be filled because a maximal nonadjacent subset of $8m-2$ positions has at least $\lceil(8m-2)/3\rceil$ elements.

**Four positions suffice for a conflict.** Put $(1,0,2,3)$ at positions 0 through 3. The possible centres with a positive gain on at least one side lie in $-1,\ldots,4$. An outside centre $-1$ can be shifted to 0 if 1 is absent. Likewise 4 can shift to 3 if 2 is absent. Thus every set is weakly dominated by one of the following three.

| Centres | Forward | Reflected |
| --- | ---: | ---: |
| $0,2,4$ | 9 | 9 |
| $-1,1,3$ | 9 | 9 |
| $0,3$ | 8 | 10 |

The pair $(9,10)$ is unattainable. Put $k$ copies seven positions apart with $3k\le m$. Their candidate sets have no shared or adjacent sites. Against the orientation-specific optima, the two regrets sum to at least $k$. Taking the last row in $\lfloor k/2\rfloor$ copies and a parity row elsewhere gives the exact minimum worst regret **$\lceil k/2\rceil$ bits**. With both optimal sets preinstalled, a single disclosed orientation bit can choose the right one. This comparison charges body bits, before rounding or the cost of installing a second set. It gives a quantitative test for transmitting a choice of policy in [the public observation line](campaign54_sensor.md).

For the data, maximize independent-set weight along the allowed centre path by taking the larger of the preceding optimum and the optimum two positions earlier plus the new weight. Minimize the number of positive sites on ties. The largest such count across all 400 objectives was 4,787, below $m=8,192$. Each optimum was extended to $m$ sites and rescored. This certifies the cardinality restriction on the measured cases. Denser instances may need the cardinality in the recurrence.

On each of the 80 test histograms, built from aligned two-byte words, compare the sum of the two separate maxima with the maximum of $g_++g_-$ on a common table, using the same interior sites throughout. The difference is positive in **10 of 34 originals** and **26 of 46 rearrangements**. On the second text file the separate gains are 5,751 and 5,742 bits. The common sum is 11,471, a loss of 22. The largest loss is 75 on the first byte-shuffled square motion file. These are sample-weighted objectives, with no transfer of the fitted centres to any test encoder.

## A second sign effect on the actual 6,544 entries

M2joint uses colex order with lengths 12 and 13, including every public tuple. At 16 bits a nearest-value policy with smaller value on equidistant ties is **always optimal with the flag** for any set of distinct integers with these address lengths. At an exact hit the worst body is $1+13+1=15$, tied at best by a cheaper neighbour. At a miss the only correction able to beat 17 bits is $+1$. That neighbour, when present, is exactly the nearest under the stated convention.

For signed gamma the same claim fails precisely at holes $x$ with the 13-bit entry $x-1$ and 12-bit entry $x+1$. Both corrections cost three bits. A loss needs both neighbours at distance one because a larger distance cannot beat the literal. There are exactly 59 holes of this type. The first is 317. The complete files are `000000020401a6ca` with gamma from 318 and `000000020405be2f` with flag from 316. Both use 16 body bits. Forcing gamma from 316 takes 17. Sorting by product in the earlier pilot assigned the short addresses differently.

On the exact two-byte census the following are body bits before setup or padding. The tagged literal costs 1,114,112, plain bytes 1,048,576. The [archive](../artifacts/campaign54/bookprices.json) has all 45 complete sizes, bill components, multiplicities and digests. The census fits only its own observations.

| Address or assignment | Gamma | Flag | Fitted |
| --- | ---: | ---: | ---: |
| M1 values | 1,113,626 | 1,113,614 | 1,113,765 |
| M2 labels | 1,110,867 | 1,110,810 | 1,113,321 |
| M2rank | 1,108,026 | 1,107,641 | 1,112,439 |
| M2joint | 1,103,311 | 1,101,367 | 1,114,112 |
| M3 increments | 1,110,066 | 1,110,212 | 1,110,043 |
| M3huff | 1,110,228 | 1,109,993 | 1,112,500 |
| M4 full ring offset | 1,110,829 | 1,110,645 | 1,113,143 |
| M5 legal rank | 1,107,941 | 1,107,624 | 1,112,297 |
| M5 reversed values | 1,113,496 | 1,113,496 | 1,114,112 |
| M5 simplex values | 1,109,563 | 1,109,559 | 1,112,297 |
| M5 regular grid | 1,105,586 | 1,105,564 | 1,104,665 |
| Learned | 1,110,464 | 1,111,136 | 1,108,992 |

For empirical frequencies the above uniform mean saving bounds scale by $2^B p_{\max}$. A sharper row-specific test sums the actual clipped upper envelope $G(x)=\max_i(B-b_i-\ell(x-v_i))_+$ against the counts. Sorting the counts and $G$ together gives the best possible result over permutations of the histogram, sorting oppositely gives the worst. Swapping one inverted pair proves both bounds. On the first planted small-book file the learned flag's gain of 20,185 was within 40 bits of its rearrangement maximum. On the first repetitive source the same method for its own family earned zero of a possible 20,470. Concentration alone says little about alignment.

The [independent translations](fiftyfour/bookprices.py) enumerate all displacements up to magnitude 64 and every named displacement, since the shortest address is four bits and all other corrections exceed twelve bits. Each fixed displacement gives distinct translated values. Taking pointwise minima and counting equal costs reproduces every winning price and tie count from the search across the entire census. Weighting these translations independently reproduces all 3,600 held-out fixed two-byte lengths, including the three residual conventions, after adding selectors, fitted fields and any tail.

## Cost of learning and the first strict win

Use [the 15 frozen rows](campaign54_bookplan.md) and [the same raw and conventional streams](campaign54_files.md). Each row optimizes width and correction for each replay limit separately. These are cold sequential file sizes, including everything transmitted.

| Law | Split | Winning book row | Bytes | Next book row | Best native standard | Byte shuffle, best book |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| Public book | 2 | Joint rank | 1,989 | 2,178 | XZ 2,572 | 3,464 |
| Public book | 3 | Joint rank | 1,987 | 2,178 | XZ 2,588 | 3,457 |
| Regular grid | 2 | M5grid | 2,192 | 2,782 | XZ 2,196 | 3,207 |
| Regular grid | 3 | M5grid | 2,195 | 2,790 | XZ 2,200 | 3,241 |
| First 32 | 2 | Learned | 1,886 | 2,207 | bzip2 1,447 | 2,795 |
| First 32 | 3 | Learned | 1,888 | 2,221 | bzip2 1,448 | 2,793 |
| Sparse incidence | 2 | Learned | 2,089 | 2,292 | gzip 1,534 | 2,115 |
| Sparse incidence | 3 | Learned | 2,078 | 2,288 | gzip 1,521 | 2,125 |

The first full four-byte record of the first public-book test is `00002a11`. With flag, joint and M5 send `000000040406c6a8` and `000000040806eabc`. Both select the same name at zero correction. Joint uses 13 address bits. M5 uses two length bits, three observation bits and nine rank bits. The extra bit fills the byte, leaving total sizes equal. The matched raw file is `00000004000000002a11`. The held-out advantage for joint on this planted law is entirely compatible with coordinate transport. M5 deliberately splits the address into separately coded fields.

On the first-32 source the fit selected 31 of those 32 and one at the opposite end of the book, a consequence of pooling widths. Each test chose a two-byte record, flag and the five-bit address throughout. On split 2 the invoice in bits was
$$
48+416+2047+10235+2332+8+2=15088,
$$
in order header, subtable, tags, indices, corrections, raw tail and padding. Thus 1,886 bytes cold, 1,834 with the profile installed. Sharing removes exactly 52 bytes here. With 64-byte restarts the price rises to 2,165 through 252 directory bytes and 27 extra padding bytes. The 128 independent reads then reconstruct 8,191 bytes in total, down from 524,160 under sequential access.

**When does the table pay for itself?** Repeat the exact sequential price minimization on every prefix, preserving the original training files. Compare cold Learned with the minimum of all fourteen other dictionary rows and unframed raw. This is a diagnostic of the registered grammar. For fixed widths accumulate full records and add the current raw tail. For mixed widths minimize over last records of one, two or four bytes, paying the width prefix. Round each body and add its model and selectors. At full length this independent forward calculation agrees with the backward encoder.

| Source | First strict win in bytes, splits 2 / 3 | Strict through the remaining file starting at | Final margin in bytes |
| --- | ---: | ---: | ---: |
| First 32 | 618 / 570 | 618 / 576 | 321 / 333 |
| Same whole records shuffled | 598 / 578 | 598 / 578 | 321 / 333 |
| Same bytes shuffled | None / none | None / none | −81 / −79 |
| Sparse incidence | 957 / 663 | 988 / 713 | 203 / 210 |
| Sparse incidence shuffled | 1,765 / 923 | 1,788 / 980 | 142 / 155 |

Incidence also reverses the correction choice. The mixed flag beats the fitted mixture 2,089 to 2,096 and 2,078 to 2,079. At a 64-byte replay limit the fitted mixture wins both times, taking 2,422 and 2,408. These are strict switches with all fields priced. The different code lengths interact with the allowed segmentation and the distribution of padding across chunks.

## How to reproduce a file or recover ties

The [reader and training rule](fiftyfour/_bookcodec.py) export `book()`, `codes(row)` and `values(row, learned)` in the same order. For row 15 use the learned ranks in the transmitted order. The [file archive](../artifacts/campaign54/bookfiles.json) stores each fit as ranks, named corrections and canonical depths. M1 through M5perm share the same fitted residual. For M2joint the shifted tuple entries $i_j+j-2$ form a strictly increasing subset. Counting by largest element recursively gives the within-length rank $\sum_j\binom{i_j+j-2}{j}$. Adding all shorter counts gives joint rank. The tests unrank every word independently. For M4 use actual full-ring offsets. For M5 use the remaining complete lists of legal words with the same observations. Allowing both signs makes every entry usable at each source width. No unseen source value helps the receiver choose its list.

The [cost search](fiftyfour/_bookcost.cpp) tries every named correction that can still tie or improve the current price. For remaining entries it scans the sorted centres outward on each side until even the shortest address and current unnamed price would be strictly worse. Monotonicity holds separately on each side. Equal costs remain in scope. For each restart interval a backward dynamic program tries all three legal widths at each offset. Its only state is that offset. A literal, an unusual correction or a new record leaves the same state as any other choice consuming the same number of bytes. Consequently resets at every record or immediately before an outlier change no future price. A request to find that record without scanning still needs an address.

The [writer and tie enumerator](fiftyfour/_booksearch.py) use the minimum-bit path for each chunk. This gives minimum bytes since rounding is monotone. To recover all tied files for a mode take the Cartesian product of the chunk paths from `ties`. At every branch it retains all alternatives whose price plus the minimum suffix still fits the original rounded bit budget. Induction on remaining length gives exactly the rounded optima. Pass `rounded=False` for the bit optima alone. Every full-file tied mode is recorded even if it loses the secondary comparison by unpadded bits.

```python
from composition.fiftyfour._files import source
from composition.fiftyfour._bookcodec import Reader, fit, training
from composition.fiftyfour._booksearch import accelerator, optimize, select, write, ties

data = source(2, 9)
model = fit(tuple(training(source(0, 9)).items()), 15)
with accelerator() as lib:
    choices = [optimize(lib, data, 15, e, model) for e in range(3)]
winner, mask, _ = select(choices, 0)
q, w = choices[winner[2] // 4], winner[2] % 4
blob, bill = write(data, q, 0, w)
assert len(blob) == 1886 and Reader(blob).decode() == data
paths = ties(data, q, 0, w)
```

In `audit` each row gives the selected cold mode and its tie mask, then the shared mode and mask. Bit $4e+w$ indexes a correction and width at the named stride. Then come fourteen bit charges in `fields` order and all twelve cold lengths in bytes followed by their unpadded costs in bits. The envelope uses row numbers and bit $r-1$ for row $r$. Digests cover four-byte size followed by bytes, in row order, then strides 0, 64, 256, cold followed by the other winning mode when different. A shared stream omits precisely the agreed profile, which expands byte-for-byte to the checked cold stream for that mode.

## Computation and limits

Run `python -B -m composition.campaign54 bookfiles` and similarly `bookprices`, with `--seconds PATH` for timings. Use `python -B -m unittest test_composition54_book` for hostile headers, spare addresses, both error signs, range checks, tails, boundary truncation, surplus and padding, exact rank inverses, exhaustive two-byte mixed ties on a short witness, direct record minimization and independent price checks. Format validity alone conveys no protection against corruption into another valid file.

* The [trial driver](fiftyfour/bookfiles.py) uses 160 files, including fit and validation controls, with 812,756 source bytes. Of 7,200 cold row and stride decisions, 4,006 have multiple minimum-byte modes and 809 change the selected mode under sharing. All 8,009 selected streams were materialized and independently read. The sweep reads every chunk once. A second reader parses the directory afresh, reconstructs the prefix trees and expands the selected chunk independently for each of 128 requests.
* On two local runs the complete file panel took 69.52 and 68.80 seconds. Installing all public tables once took 0.43 and 0.44 seconds. Fitting took 0.25 seconds each. Using those tables, search took 6.26 and 6.28 seconds, actual writing 20.46 and 20.38, full decoding and comparisons 23.30 and 22.78, independent reads 13.40 and 13.33. Sidecars record individual file and row timings as search, write, sweep, reads, total. Times include validation in the respective stages and vary under concurrent replay. Neither archive uses them for decisions.
* Peak process RSS was 93,364 and 93,404 KiB. Witness arrays while comparing one row's three laws need $144n+576$ bytes for $n$ source bytes, at most 2,428,848 in this trial. They store every sliding-window choice, tie count and nearest control, the three mixed suffix tables and final totals. Search scratch, source, codebooks, trie construction and output buffers are additional. The measured Python decoder's public lookup and assigned values occupy 973,528 bytes for M2joint and 983,788 for M5, recursively counting each reachable object once. Learned uses a 3,432-byte public address lookup plus the 32 selected values and access to the common generated book for installation. The auxiliary native reader's packed input words take 52,352 bytes per full row or 256 for Learned, before trie allocation. Whole-process RSS includes the caches. Transmission charges only the fields in the [grammar](campaign54_bookplan.md).
* The [price panel](fiftyfour/bookprices.py) is independent of the file receipts. Both panels gave byte-identical archives on repeat runs. The native solver is for bounded files below $2^{25}$ input bytes. Generalization beyond the supplied forward table concerns the stated interval and placement theorems only.

The next test is a common-decision problem with updates. Give the sender an orientation or a short recipient hint at a declared time. Compare an already installed common table, a selectable pair, and the minimum paid list of centre changes. The path recurrence gives an independent value check. Conversely, [the directed move constraints](campaign54_slides.md) ask which of the individually legal optima can survive one common edit without disclosing the hidden orientation.
