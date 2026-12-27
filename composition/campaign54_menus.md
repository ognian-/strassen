# Campaign LIV · Which angular measurements pay for themselves?

[Protocol](fiftyfour/compression_plan.md#tuple-instruments-specified-before-scoring) · [Boards](fiftyfour/_compass.py) · [Six measurements](../artifacts/campaign54/shellmap.json) · [Individual digits](../artifacts/campaign54/tuplepolicy.json) · [Local parities](../artifacts/campaign54/localparity.json) · [Joint parities](../artifacts/campaign54/jointparity.json) · [Independent checks](../test_composition54_menus.py)

**On a common 32-site square, three radius readings can leave 277 possible suffixes.** Nine adaptive digit readings then suffice. The same fibre requires 12 fixed local parities. One installation to handle every such three-step transcript requires 14 individual digits, 14 separate parities or 12 joint parities. The radius word is already supplied in these comparisons. Paying for it changes the accounting.

## The physical observations

Use the [finite 6,544-entry book](campaign54_bytebook.md). The length, prefix and legal set are known to the reader. A suffix contains $m=1,2,3$ nondecreasing labels from 1 through 32. The previous label is the last in the prefix or label 1 for the empty prefix. Measure its successive steps from $i$ to $j$ in six ways.

1. The ordinary difference $j-i$.
2. The signed change in the absolute ring.
3. The absolute ring of address $1+j-i$ on a fresh traversal.
4. The distance in the original coordinates.
5. The full displacement in those coordinates.
6. The displacement rotated back through the known incoming heading, updating the heading after reading the step.

The archive indexes these from zero. The first, fifth and sixth determine every step given its start. The heading begins east, selects the dominant displacement component, breaks ties horizontally and stays fixed on a repeat. Rotation by a known heading is a permutation of the displacement alphabet, including for non-square placements. No invariance of a triangular norm under quarter turns is assumed.

Use the square traversal in the [pilot](campaign54_shells.md), its reverse label order, the reversal of the five address bits, and two sparse placements given by the marked integers at addresses $p_i$ and $p_i-1$. Putting 32 consecutive integers starting at 1 or 2 on consecutive sites gives identical coordinates after rebasing. On their common integers 2 through 32 the two placements differ. The [census](fiftyfour/shellmap.py) gives both distance histograms and both distributions by ring.

On the hexagonal grid use axial coordinates and radius $\max(|x|,|y|,|x+y|)$. There are $6r$ sites on positive shell $r$, beginning at $(r,0)$ and moving along six sides of length $r$. On the simplex use nonnegative $x+y=r$ in increasing $x$, with distance given by the taxicab norm. Its absolute shell has $r+1$ sites. The [inverses](fiftyfour/_compass.py) sum through the preceding shell using $1+3(r-1)r$ or $r(r+1)/2$ respectively and then count along the side. The census inverts the first 4,096 addresses on each traversal including its incomplete last shell. It checks every increasing or equal step and every incoming heading. [Different constructions](../test_composition54_spirals.py) check the ring sets and short paths.

## Sufficiency on real lists

For each of the three partial observations, use all public contexts from the [width and correction table](campaign54_tuplehint.md#complete-finite-results), keeping all suffixes agreeing on the whole measured word. Encode the label at position $i$ in five bits as its value minus one. Pack the first label at the low end. A digit reader can ask for one of the $5m$ bits. A local parity reader can choose any nonempty XOR within **one** label. A joint parity can combine all labels. A shared installation is fixed across all observation words, prefixes and legal sets for the given placement, measurement and remaining length. It suffices to impose the conditions of the unfiltered set, since all other lists are restrictions.

There are 195,100 nonempty contexts and 11,682 distinct non-singleton problems after identifying equal candidate lists of a given suffix length. The fixed digit search retains every tied optimum. [Its generator](fiftyfour/_tuplereads.py) reproduces 75,636 optimum masks and a public adaptive query tree per problem. A mask works precisely when it meets the support of every pair difference. For one installation over many lists take the union of the differences. No required distinction can disappear merely because it was already charged on a different list.

* After prefix 16 on the square, a last radius of one in a two-letter word leaves $\{17,18\}$. Only the lowest bit works as a one-digit test. A radius of three leaves $\{20,32\}$. The one-digit optima are masks 4 and 8. The public length, prefix and list size agree. The two minimum menus are disjoint.
* With five-bit reversal the triple $(1,1,3)$ of distances leaves 94 names. Fixed digits cost 13, fixed local parities 10 and either adaptive reader seven. For prefix 2 and the following radii $(4,5)$ there are 13 names. The digit tree needs six readings. Adaptive local parities need only four.
* For adaptive individual digits, 10,424 problems reach $\lceil\log_2 |F|\rceil$, 1,246 require one extra and 12 require two extra. Adaptive local parities reach the bound on **11,523** and require one extra on the remaining 159. These are counts of distinct problems, with no frequency assumption.

[The digit search](fiftyfour/tuplepolicy.cpp) and [the parity search](fiftyfour/localparity.cpp) try depths from the counting lower bound to the first successful tree. A question with more than $2^{d-1}$ remaining names on either branch cannot be first at depth $d$. Try the most balanced splits first, then the smaller index, descending through the zero child first. A failed set at depth $d$ also fails at smaller depths. The digit cache identifies a set by its fixed coordinates and answers within the original fibre. The parity cache uses the actual remaining list. Parity imbalances are Walsh coefficients of the single-position count arrays. There are 332,268,718 recursive calls in the local parity runs including repeated subproblems and immediate returns.

A receiver following a public tree needs no instruction selecting the next test. In the private-choice comparison each answer also carries $\lceil\log_2(5m)\rceil$ bits or $\lceil\log_2(31m)\rceil$ bits to name the test. The archives separately give the preorder address bill for the tree, assuming each split is effective and leaves can be recognized by list size. The tree is chosen for minimum worst depth. Its mean is the actual mean for that tie rule.

### Fixed parities

Let $D$ be the set of XOR differences that must be distinguished. A linear reader is valid exactly when its kernel misses $D$. A local reader has a product of kernels. Enumerate the 374 binary subspaces in five coordinates by adjoining vectors and their cosets. At each position choose a kernel $K$, drop all differences whose component is outside $K$ and project the survivors to the remaining positions. A surviving zero makes that choice impossible. Differences already zero in the current component give a lower bound on the remaining cost independent of the current choice. The last kernel search is cached by the set of forbidden components. Minimize the sum of codimensions, counting equal optima by kernels, with bases identified. The [calculation](fiftyfour/localparity.py) gives **100,473,867** such optimal kernel tuples over the distinct problems. Each reported representative is tested against every required difference.

For joint installations the 63 questions reduce to 39 distinct sets of differences with their ambient widths. [The certificate list](fiftyfour/_jointmenus.json) gives two small bases per question.

* The first spans a space $S$ whose every nonzero vector belongs to $D$. A valid reader is injective on $S$, so needs at least $\dim S$ rows. The pair witnessing a difference can vary across the space.
* The second spans a kernel $K$ missing $D$. Taking a basis of its annihilator gives an actual reader. The [verifier](fiftyfour/jointparity.py) reconstructs all inverse lookups.
* In 35 cases the bounds meet directly. In the other four the gap is one. Equality at the smaller price would force the kernel to be a complement of $S$. Use a linear section of the quotient and list each nonzero coset's available representatives outside $D$. Choose a coset $u$ with the fewest options. For a chosen lift $x$, identify $v$ and $v+u$, retaining the smaller representative index. Keep a lift $y$ for $v$ precisely when $y+x$ is available for $v+u$. The retained indices are a subspace with the leading bit of $u$ zero, so the same test applies recursively. An empty option set kills that branch. Conversely any surviving section extends by $x$. Exhausting the branches therefore rules out every complement.

Here are the exact installation ranks for **distances**, in order of suffix lengths one, two, three. The other measurements are in the same archive.

| Placement | Individual digits | Separate parities | Joint parities |
| --- | --- | --- | --- |
| Square | 5, 10, 14 | 5, 10, 14 | 5, 9, 12 |
| Reverse square | 5, 10, 15 | 5, 10, 14 | 5, 9, 10 |
| Five-bit reversal | 5, 10, 14 | 5, 10, 14 | 5, 9, 11 |
| Marked integers from 1 | 5, 10, 14 | 5, 10, 13 | 5, 8, 9 |
| Marked integers from 2 | 5, 10, 13 | 5, 9, 12 | 5, 7, 9 |
| Hexagonal | 5, 10, 14 | 5, 10, 14 | 5, 9, 12 |
| Triangular | 5, 10, 13 | 5, 9, 12 | 5, 7, 8 |

Joint readings strictly reduce the separate installation rank in 24 of the 63 questions. A linear combination across labels requires physical access to those labels. The difference cannot be claimed in a model that only permits separate local operations.

### How large can this advantage be?

Take the [ordered ambiguity](campaign54_pathfront.md#what-changes-for-absolute-rings) $8^a9^{k-a}$, $0\le a\le k$. A fixed separate parity family needs at least one test at every position by comparing adjacent cuts, and $k$ suffice. A fixed joint reader needs only $\lceil\log_2(k+1)\rceil$ tests. Choose this many output coordinates and assign distinct binary codes $c_a$ to the cuts. At position $a$ take one digit distinguishing 8 from 9. Give that input column coefficient vector $c_{a-1}\oplus c_a$. Moving the cut toggles exactly that column, so the outputs equal the chosen codes up to a common translation. The fixed joint reader now matches adaptive binary search.

There is also a limit to pooling. Take two independent cuts with three and $s$ choices, with a public restart between the words. Any joint linear output has the form $x_i+y_j$. Translate the first three images to $0,u,v$. Their differences exhaust the nonzero elements of a plane. The second images must lie in different cosets of this plane or some sums would coincide. The exact cost is therefore $2+\lceil\log_2 s\rceil$ by separate coding. For $s=5$ this is five, even though 15 pairs fit in four unrestricted bits. This example uses geometric words on supplied labels only.

## Paying for the public measurement

[Full prices](../artifacts/campaign54/fieldprice.json) · [Offset and code rules](fiftyfour/_fieldprice.py) · [Ordering transfer](fiftyfour/fieldprice.py)

For a fixed prefix, length and legal set of $T$ equally weighted words let a measurement value occur $f$ times. Its ideal price plus the ideal supplement is $\log_2(T/f)+\log_2 f=\log_2 T$. The calculation checks the mass identity with exact rational arithmetic and actual distinct completions. A code using the entire ordered pair of fields is a prefix code on $T$ equiprobable words. An optimum has depths differing by at most one, since a deepest sibling pair can be replaced by its parent while splitting a shallower leaf. Thus the truncated binary cost $Tb-(2^b-T)$, $b=\lceil\log_2 T\rceil$, is a lower bound on the total bits.

Use a population Huffman code on the complete observation word. After it compare three supplements. The direct offset uses the full unfiltered shell, with a new angular rank on each step. For a triangular displacement this is the full taxicab diamond. The successive conditional ranks use only next labels occurring on some remaining legal completion of the known transcript. The final alternative uses one rank of the whole conditional list. All ranks use truncated binary. These are mathematical prices with public tables.

For all 5,984 three-letter words on the square with no prefix, the one-field optimum is **75,584 bits**. The first numeric column is the observation alone. The following three are totals including that observation.

| Observation | Observation bits | With direct offsets | With successive ranks | With whole-fibre rank |
| --- | ---: | ---: | ---: | ---: |
| Signed change of ring | 20,532 | 85,608 | 77,147 | 75,592 |
| Ring of a fresh increment | 24,351 | 80,355 | 76,148 | 75,592 |
| Local distances | 35,845 | 100,344 | 77,967 | 75,611 |

For example, the distance supplement alone costs 39,766 bits by whole-fibre rank. With the measurement paid it is 27 bits above the single rank. A three-bit public check using the low bits of the rotated label XOR followed by an explicit one-bit collision flag and the rank in its check class costs 48,377 **supplement** bits on that same population. There are 5,843 assignments in collided classes. The decoder knows the class size from the public context and check, so omitting the redundant flag removes 5,984 bits. No correction of transmission damage is involved.

Across the 41,055 public prefix families, the Huffman field plus whole-fibre rank ties the single rank on 20,647. Reusing the actual installed digit masks on different placements produces collisions in 123 of 581 directed comparisons including the unchanged placements. In the largest example the three-label signed-ring mask 7399 from the first marked placement fails on 39 fibres under five-bit reversal, with 26,399 colliding pairs. Conjugating the complete experiment by the address permutation $x\mapsto17x+3\bmod32$ on zero-based labels, including order, legality and tests, preserves every one of 522,160 control lookups. The [integral readout experiment](campaign54_wirelists.md) changes what a sender may transmit.
