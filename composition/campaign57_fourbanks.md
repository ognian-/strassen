# Four spare coordinates with the geometry hidden

[Forecast](fiftyseven/fourbanks.md) · [Census question](fiftyseven/bankfour.md) · [Length-two and length-three extension](fiftyseven/suffixpath.md) · [Single-list bound](campaign57_readbanks.md) · [Intrinsic checks](campaign57_readloop.md) · [Tests](../test_composition57_fourbanks.py)

The sender learns just the suffix length, up to three. It serves the original seven placements, three choices of incomplete observation, every legal prefix and one known loss, without being told which. Use the same linear channel of arbitrary integer superpositions as in [LV](campaign55_blindsuffix.md). There are now four spare coordinates.

| Length | Columns | Distinct receiver lists | Largest $k$ | Rows | Sharp with two writes | Sharp with four writes | Unlimited writes |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 32 | 703 | 16 | 20 | 4 | 4 | 3–4 |
| 2 | 528 | 5,207 | 156 | 160 | 39 | 21 | 21 |
| 3 | 5,984 | 3,119 | 1,092 | 1,096 | 273 | 138 | 138 |

The first length still costs four with **five** writes. Three reads are impossible on four fixed banks even with arbitrary writes. The [overlap argument](campaign57_readprivate.md) removes the fixed-bank assumption through five writes. The two longer cases attain the general integer lower bounds with one common sender per length. In particular treating the rational single-list price as an attainable integral price would undercharge both.

## Two writes and changes of component

[Generator](fiftyseven/fourbanks.py) · [Complete columns and lists charged](../artifacts/campaign57/fourbanks.json)

With two writes, parity gives a forest on each maximum list, hence four components. A leaf loss in a tree of at least $k/4$ edges forces at least that many reads. For attainment use a single partition into four banks of $d+1$ coordinates, $d=k/4$. The one-letter assignment comes from the exact census below. For the other two, insert suffixes in decreasing order of largest incident list, then total incident length, breaking ties by the LVI seeded order. Prefer the least weighted discrepancy at that suffix over all containing lists, weighting the discrepancy by $(k+1-|F|)^{-4}$. Assign a pair of vertices in its bank only if it preserves a forest on every affected list. Transmit the oriented difference on that pair.

Within a tree, deleting the requested edge gives two complementary signed readings. Use the side avoiding the loss or the smaller side if free to choose. The checker verifies the two signed products including all zero responses. It additionally counts all occurrences of repeated lists.

| Length | Requested symbol and loss pairs | Total reads fixed | Changed edge $(x,u,v)$ | Total reads after change | Component sizes on the new union |
| ---: | ---: | ---: | --- | ---: | --- |
| 1 | 2,748,480 | 2,991,286 | $(2,8,15)$ | 2,991,110 | $5,5,10$ |
| 2 | 21,880,320 | 32,060,978 | $(33,0,120)$ | 32,059,845 | $40,40,80$ |
| 3 | 137,727,744 | 451,796,864 | $(9505,188,822)$ | 452,532,227 | $274,274,548$ |

The changed sender still attains the same worst cost. No fixed partition of the indicated bank sizes accommodates all its edges. The change occurs on shorter lists. A search for a two-edge switch on full one-letter lists of the first sender found none. We do not infer general rigidity at four reads from that search. Labels $x$ use the zero-based packed suffix. Each stored five-byte word in `map` has label in bits 0–14 and endpoints in 15–25 and 26–36.

The [LVI common change-of-coordinates obstruction](campaign56_twostars.md) from two singleton edge cuts and their union occurs in **all four** first-letter banks. Its witnesses use the actual 36, 30, 31 and 41 respective saturated projected lists, with repetitions of identical projections permitted if their original lists differ. In the two longer assignments each bank is saturated on just one distinct original list. The three-cut test finds no such obstruction there.

## A complete first-letter census

[Families and exact catalogues](fiftyseven/bankfour.py) · [Constraint solver](fiftyseven/_bankfour.cpp) · [Counts and assignments](../artifacts/campaign57/bankfour.json)

Take the 703 distinct lists on letters $0,\ldots,31$. Any fixed bank can meet each in at most four letters. Each of the eleven 16-lists must give exactly four. Among them are the windows starting at 7 and 9 through 16. The successive one-step moves force equal membership at $j$ and $16+j$ for $9\le j\le15$. The first two-step move equates the counts on $\{7,8\}$ and $\{23,24\}$. Enumerate the first four, the two-step split, and membership on 0 through 6. Check all remaining lists, dropping only subsets. There are 4,077 candidate banks. Join pairs of disjoint banks by complementary union. There are **302,538** unordered four-bank partitions, using 3,850 different banks.

For each projected family assign one label per letter with the restrictions in the table. The constraint program chooses one saturated row, tries every assignment up to the stated symmetry, then assigns further letters in order of overlap. For each receiver it intersects the next label choices with the table of permitted extensions of the already assigned set. Distinct letters on a receiver must receive distinct labels. Every catalogue is downward closed. Thus discarding sublists in this search is exact.

| Permitted labels | Passing banks among 3,850 | Simultaneous partitions |
| --- | ---: | ---: |
| Four scalar colours | 0 | 0 |
| Opposite-parity edges on five vertices, [balanced cut](campaign57_shelltwo.md) | 0 | 0 |
| Arbitrary forest edges on five vertices | 3,310 | 134,107 |
| Arbitrary independent nonzero vectors in $\mathbb F_2^4$ | 3,592 | 231,073 |
| Independence plus the necessary integral three-read restriction on every full projection | 635 | 0 |

For colours and independent vectors, relabel the first saturated set by a permutation or a linear isomorphism. For forests and the final row, quotient only by physical permutations of the five coordinates. For the anchored test enumerate every ordered admissible first row. The respective numbers of initial tuples in table order are 1, 48, 25, 1, 24. Successful sample assignments are checked directly in Python. These five catalogues have different meanings. Binary rank alone omits both integral decoding and read cost.

**Why the last row is necessary.** On four columns on five rows, dropping any row leaves a unimodular matrix. Sign rows by their signed cofactors to make the unique check the sum. All readings for one symbol differ by a constant. Each distinct entry must occur at least twice to permit every erasure with at most three reads. Thus there are two values with unit difference. Up to sign and constants the reading is an indicator of a pair. The four pairs, regarded as edges, form a tree by binary independence. The absolute determinant of these rows with the all-ones row appended is the absolute difference in the two bipartition sizes. Indeed sign vertices to orient the tree and eliminate its primitive differences. That determinant must be one since the four reading rows give an integral basis modulo constants. Thus the split is two against three. The tree is a path or has three leaves. Inverting on parity gives precisely 120 possible four-element sets of columns.

To apply this necessary test, project binary images onto the first four coordinates, which preserves independence on every list by the loss requirement. Append a parity coordinate. On saturated lists this restores the actual five-bit vectors since their check is the sum modulo two. For other lists the test uses only the guaranteed projected independence. This explains why the last line is an exclusion even when the actual sender has arbitrary integral entries. Assigning letters to four disjoint banks of unequal sizes cannot evade it. The [capacity bound](campaign57_readbanks.md) and a 16-list force four groups of five if there are four fixed nonempty disjoint banks with no cross writes.

## Seven units contradict eight

[Independent proof from decoder trees](fiftyseven/weightcuts.py) · [Twelve exceptional banks and their exact smaller witnesses](../artifacts/campaign57/weightcuts.json)

Give letters $7,12,17,19,21$ weight one each, letter 22 weight two and all others weight zero. **Every possible three-read bank weighs at least two.** Four such banks would need eight units and there are only seven. This certificate was suggested by a fractional packing calculation on the 635 survivors. The following test needs neither that calculation nor the four-part partitions.

Rebuild the menus by independent increasing-word enumeration. Keep their 120 inclusion-maximal sets. Intersect the eleven full-list equations, insisting on total weight below two and on all capacity bounds. Include all remaining choices on uncovered letters. There are 949 candidates and 268 inclusion-minimal ones. Testing just the minimal ones suffices since a feasible assignment restricts. Construct the catalogue afresh, starting with pairs as possible **readings**. Invert all balanced trees modulo two. Direct vertex permutations confirm the two shape orbits. On the first projected four-set try all 24 orderings of a representative of each shape.

* Of 268 families, 256 already fail the four-set tests. The twelve others have a combined 250 normalized assignment records. This counts the trials in the specified normalization, without additional symmetry division.
* For every record one of the recorded **triples** has dependent images. It suffices to check triples on letters occurring in full projections. For a given candidate the archive includes a minimum subfamily of shorter constraints killing all its retained records, by checking subfamilies in order of size. One bank needs five distinct triples to kill its 42 records.
* In the bank $\{4,9,11,18,21,25,27\}$ the four surviving records all fail on $4,9,11$. This is the bank forced later by [physical overlap](campaign57_readprivate.md).

The same proof therefore works when 0 and 2, absent from every 16-list, are removed. A zero-weight letter can be irrelevant to the counting argument even while it participates in other legal receiver lists.

## Reaching the integer lower bound on the longer alphabets

[Construction](fiftyseven/_suffixpath.cpp) · [Signed verification](fiftyseven/suffixpath.py) · [All assignments](../artifacts/campaign57/suffixpath.json)

Keep the successful fixed bank memberships at lengths two and three but replace each physical edge assignment. In a bank with $d$ data slots take the **even** path length $m=d+1$, on vertices 0 through $m$. Include edge $(0,1)$ as a permanent extra obligation in every cut test. Assign the actual letters other opposite-parity edges. For edge $(i,j)$ write $e_i+e_j-e_0-e_m$ and then add vertex 1 into vertex $m$, deleting vertex 1. This gives exactly $m$ sent coordinates per bank. At most four positions are nonzero.

The [ordered square cut](campaign57_shelltwo.md) for a requested real edge annihilates the permanent column $e_1-e_m$. Hence its entries at 1 and $m$ agree. After merging, it still gives a unit at the requested edge and zero at all others. The shorter reading before merging had weight $m/2$. It now has weight $m/2$ or $m/2-1$. Its signed complement handles the other losses with at most $m/2+1$ reads. Thus the odd bank sizes work with the same four writes as the even ones.

| Length | Non-path assignments by bank | Maximal projected edge sets by bank | Verified coefficient rows on those sets |
| ---: | --- | --- | ---: |
| 2 | 12, 11, 12, 10 | 135, 128, 126, 113 | 7,060 |
| 3 | 1, 8, 3, 7 | 5, 16, 10, 11 | 6,017 |

All assigned edges in a receiver are distinct. A signed inverse on a containing edge set restricts to any subset, so the displayed products and their complements cover 21,880,320 and 137,727,744 symbol and loss pairs. The stored five-byte fields here are label bits 0–14, bank 15–16, and pre-merge endpoints 17–25 and 26–34. Actual deletions on selected path and chord lists are checked separately.

The assignment search inserted the largest projected set first on the path, then used decreasing sums of incident list sizes and increasing letter order. The last triple bank needed a different path permutation. The certificate uses seed 32 after unsuccessful trials including the identity. No performance claim is made for this ordering. The lower bound with arbitrary writes applies to a single full list on either alphabet, even with access to all four banks in the reader.
