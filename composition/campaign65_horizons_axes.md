# LXV · Which occupation constraints force the travel?

[Forecast](campaign65_horizons_predictions.md) · [Earlier finite budget](campaign64_horizons_axes.md) · [Seven-column stock](sixtyfive/horizons_travel.py) · [Plane tests](sixtyfive/horizons_forced.py)

## Three missing switches in arbitrary dimension

Use the connected signed minor after pruning unused edges as in [LXI](campaign61_horizons_sections.md#from-large-sums-to-an-affine-family). Let $b\ge12$ be the cycle dimension, $Q=2^{b-4}$. Let an odd supplied prime $p>7Q/2$ divide the **nonzero** determinant. If there are two forbidden squares in direct sum, some matching has at least $b-3$ disjoint alternating cycle switches. All signs are allowed. With fewer independent squares the supplied axis already admits a short signed program.

Consequently the [three missing switch theorem](campaign63_horizons_axes.md) gives the signed-program comparison throughout **$p>7\cdot2^{b-5}$** with no switch hypothesis. The same threshold at any larger budget covers all smaller connected minors by the same result and the earlier budgets through eleven. Keep the original simultaneous nonzero reduction, whose inequality $p-1>3b-2$ is automatic here. This measures anonymous additive feasibility only on supplied axes. The ten-cycle 277 and 281 control is unchanged.

At twelve this starts at 907. The one-square case cannot occur here. There the old intersecting-plane argument gives odd part at most eight or a divisor of $2^j\pm1$ for $j\le11$. None has a prime divisor this large. Generally the latter case gives a program by $j$ doublings and one adjustment, stopping at the first positive-index zero on the supplied axis. A single power cannot produce the requested comparison.

### Incidence reduction

Assume fewer than $b-3$ switches. Choose a maximal number $t\ge2$ of forbidden squares in direct sum. The seeds are $t$ copies of the punctured binary square $00,01,10$. Every further restriction either deletes seeds by two affine equations or imposes one exterior equation whenever a seed bit has a specified value. This follows by projecting its two-dimensional normal space off the selected normals, where rank two would add another disjoint square. At a fixed seed the surviving fibre in $d=b-2t$ coordinates is affine. The signed contribution is zero or its signed size by the earlier alternating-cycle character argument. Any affine family of dimension $b-3$ already supplies the required switches regardless of its signs.

For two squares at most one fibre can be unrestricted, since any two with the full exterior form such a family. The absolute bound is then $5Q$. At three or more squares the total unsigned count is at most $27Q/4$. Thus the determinant has magnitude **exactly** $p$, and some fibre is a singleton. Select $d$ independent exterior equations active there. If $k$ of their inactive hyperplanes contain a given seed its contribution has magnitude at most $2^k$. Each such hyperplane covers at most two thirds of the seeds. At $t\ge4$ the chord bound $3^{t-1}(2^{d+1}+1)$ is at most $27(Q/8+1)<7Q/2$. For the maximum one can check the two endpoints in $t$, since the expression is convex in $t$ and $3^{\lfloor b/2\rfloor}$ times the final factor is already no larger at $b=12,13$ and grows more slowly thereafter.

### Two squares and a lifting condition

There are $d=b-4\ge8$ selected hyperplanes. At most six seeds lie on one and at most four on two distinct ones. Call contributions of magnitude $Q$ and $Q/2$ full and half.

* Without a full contribution six halves are necessary, since five, three quarters and the singleton are too small. On six such seeds at most six inactive incidences are missing. At least two hyperplanes cover them all and hence coincide with a common $H$. A different hyperplane misses at least two of the six, so at most three differ. Outside $H$ a contribution is at most eight. Even six halves and three eights fail.
* With a full contribution four halves are necessary. Otherwise even the largest possibility of three halves, four quarters and a singleton only reaches $7Q/2+1$. Any smaller power loses at least $Q/8$. The eight large contributions can miss at most $3+4\cdot2=11$ inactive incidences in total, but each selected hyperplane misses at least two of these eight, giving at least sixteen. At least $d-4$ hyperplanes coincide on those five seeds. Exterior to this common $H$ a contribution is at most sixteen. With at most four halves this bounds the total by $13Q/4+48$, still too small. Thus $H$ consists of one full and five halves.

Here counting alone nearly suffices. The crucial extra constraint is on **which fibres can be halves together**. On the $2\times3$ rectangle $H$, group all further exterior equations, selected or otherwise, by their nonzero exterior normal. Different groups must be active on disjoint subsets since all five halves have rank one. No group can be active at the full point. Every nonempty individual active set has size at least two, so no three groups can occur. If two occur their combined support must have sizes two and three. The two-set is a column. Every three-set meets it, since such a set takes one point of every column. This rules out two groups.

Thus a single normal suffices on the entire rectangle. Choose any binary two-by-two subrectangle containing the full point. Assign the values of this normal by the equations at its other three points. Extend affinely to the free point. Together with the common exterior kernel this gives an affine family of dimension $2+d-1=b-3$, a contradiction. This is the same direction of reasoning as the [lift with a missing Fourier entry](campaign65_horizons_bank.md). Here a free value permits the common affine extension. Prescribing it independently could destroy the lift.

### Three squares and the cost of deleting all boxes

Let $L=2^d=Q/4\ge64$, so the target exceeds $14L$. A binary box is a product of two choices per square. Its eight unrestricted fibres give the forbidden affine family. The [small intersection table](../artifacts/campaign65/horizons_forced.json) uses the 126 nonconstant affine hyperplanes and all 27 boxes. A hyperplane has at most 18 seeds, two distinct ones share at most 12. Sizes below 18 are at most 15.

If every multiplicity among the $d$ selected hyperplanes is at most $d-2$, maximize the sum of $2^k$ by convexity over multiplicities with that cap and fixed sum. The extreme points have counts $d-2,2$, giving at most $12L+6L/4+24+3<14L$. With counts $d-1,1$ on $H,J$ a smaller first hyperplane of size at most 15 gives at most $12L+3L/2+12+6$. For $|H|=18$ use the next incidence test. It also handles the case of all $d$ copies of $H$ with **one additional** different exterior restriction, since the rank off $H$ is then maximal.

On $I=H\cap J$ allow magnitude $L$, on $H\setminus J$ allow $L/2$, and elsewhere at most two. If $|I|\le9$ the upper estimate is $13.5L+18$. At ten the estimate is $14L+18$, but a whole box inside $I$ forces loss at least $L/2$. Eleven does not occur. At twelve the bound is $15L+18$. The three boxes inside have no common point. Destroying them by seed deletions loses at least $2L$. Any further exterior restriction active anywhere inside $I$ cuts at least four of its points, again losing at least $2L$ from the original bound. These tests use all intersections of a size-18 hyperplane with the other 125. The only overlap sizes at least ten are ten and twelve.

It remains to consider a single inactive hyperplane $H$ for all selected equations and no different exterior restriction. The other seeds contribute at most one each. At size below 14 the sum is too small. At 14 there is a complete box, requiring a deletion. At 15 three boxes with empty common intersection require two deletions. In the last case the 18 unrestricted candidates are a $2\times3\times3$ product. A plain hitting set can destroy every box with three deletions. **Admissible seed restrictions require five.** On this product test every union of intersections of two affine hyperplanes. For a proposed deleted set $S$, the union of all such intersections contained in $S$ must equal $S$ and that test suffices. The following counts are for sets meeting every box.

| Size | Cannot be such a union | Can be such a union |
|---:|---:|---:|
|3|48|0|
|4|1,368|0|
|5|6,228|144|

For example on one of the two layers take the two-by-two upper left square and the opposite corner. These five satisfy the layer equation and equal indicator bits of the final row and column, both affine on the punctured squares. They hit every box. With five lost, $13L+9$ is too small. This proves the theorem. The converse test on the [Catalan stocks](campaign65_horizons_bank.md) has the same warning. A solution of the abstract support requirement must still lift to actual paid rows, and conversely restrictions on actual rows can exclude families even before the signs are tested.

## Seventeen crossings are necessary and sufficient at the unmarked floor

[Earlier laws](campaign64_horizons.md#six-crossings-restore-the-triple-advantage) · [Prefix classes](../artifacts/campaign65/horizons_travel.json) · [Purchase replay](sixtyfive/horizons_route.py) · [All survivors](../artifacts/campaign65/horizons_route.json) · [Six-cut controls](../artifacts/campaign65/horizons_six.json)

At seven vertices retain ordinary purchase groups of size up to two or three, and allow even four in the lower test. Erase any two columns, including from the same observation. On unmarked histories **seven purchased columns are possible at 17 crossings and impossible any earlier**. Every seven-column winner consists exclusively of singletons. At seven crossings triples still cost eight, pairs lie in $[8,9]$. With the mark, seven columns remain sharp at seven crossings even when the sign is hidden. In particular the 720 unmarked histories and the 1,440 histories with concealed orientation behave differently at the same movement budget.

### Classify observations first, then charge for their order

Number the six moving positions. A nonterminal purchase is a prefix of size one through four at some visited ordering, giving a binary cut on positions. A terminal purchase supplies a zero cut for distinguishing the order. The six incidence words must have distance at least three. Otherwise puncturing their differences leaves the corresponding transposition invisible on every surviving joint observation.

To classify codes permit arbitrary permutations of positions and columns and independent complements of whole columns. Normalize the first row to zero. Extend one row at a time, trying every count of new ones inside each class of identical columns so far, retaining the distance condition. This is exhaustive by permutations within each class. Canonicalize by trying every row permutation, taking the smaller of the column mask and its complement and sorting. Equivalent partial codes admit equivalent extensions. The numbers of distinct classes on one through six rows and seven columns are $1,5,8,35,69,203$.

In each class restore **both orientations** of every cut. A constant is realized only as terminal 63. Keep all possible partitions into groups of strictly nested cuts, with sizes drawn from the actual prefix sizes and terminal. A nested group is realizable by one visit. The [integer laws](campaign64_horizons.md#six-crossings-restore-the-triple-advantage) depend on these sets only. For each of 5,400 transposition comparisons the cost to erase a group's distinction is zero on equal laws and otherwise one plus the least such cost over its single deletions, clipped at three. Sum across groups and require at least three on every comparison. Two classes survive. Repeat with all groupings in both classes and compare the full histories under every two-column puncture. Three choices survive up to the enumerated symmetries, all singletons. This also excludes **fewer** purchases at any travel cost. One could pad a smaller winner by a terminal singleton and no survivor has even one terminal.

For a fixed list of groups start at any ordering, absorbing all groups visible there. Traverse adjacent swaps in breadth-first order on the pair of current ordering and acquired subset. Every visit is free to acquire all remaining groups it covers. Starting anywhere simply relabels the initial positions. Distances of the three survivors are 17, 26, 26. The first uses masks
\[
              60,58,54,15,46,23,27
\]
in the archive, starting at permutation index 120 in zero-based lexicographic order and walking $32132343210321323$ with zero-based swaps. Buy each at its first observed occurrence, in the order dictated by that walk.

For the marked lower control, a six-column distance code can be padded to seven with a constant. Exactly four of the 203 classes have such a column. Remove it and use the same travel test, now granting either orientation at each visit and requiring only the incidence cuts. The earliest crossings are $12,12,11,9$. Thus even eight crossings cannot buy only six columns, regardless of mark. The previous seven-column marked walk, replayed with every puncture, still fits.

The switch argument starts in the reverse direction. A large signed count forces an affine family by how much it would cost to cut every box with physical restrictions. The route argument classifies admissible families without movement first and then forces a lower bound on the actual cost of reaching any of them. The lifting check matters on both sides. A collection of singletons that hits every box may have no legal common deletion mechanism.
