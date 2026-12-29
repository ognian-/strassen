# What must a schedule retain about its partner?

[Prediction](fiftyseven/readcuts.md) · [Starting languages and prices](campaign57_allstart.md) · [Response functions](fiftyseven/response.py) · [Faults](fiftyseven/reread.py) · [Representatives](../artifacts/campaign57/response.json) · [Obligations](../artifacts/campaign57/reread.json) · [Checks](../test_composition57_response.py)

Take the [523,560,960 pairs](campaign57_allstart.md). A client initially wants to know whether paying during preparation saves one edit. It may ask later for the two exact prices. How many different descriptions of each schedule suffice, independently of its partner? A description must answer every possible pairing in its population.

| Population and side | Schedules | Saving bit | Freely paid price | Preparation price | Both prices |
|---|---:|---:|---:|---:|---:|
| 0 left | 79,040 | 16 | 11,720 | 7,080 | 11,720 |
| 0 right | 3,744 | 9 | 2,496 | 2,496 | 2,496 |
| 1 left | 182,400 | 6 | 10,680 | 14,160 | 14,160 |
| 1 right | 1,248 | 5 | 1,248 | 1,248 | 1,248 |

The individually sufficient price on the left **switches** between populations. For example in population zero, knowing the entire function of freely paid price versus the partner determines the other price function, but a preparation function can require up to three refinements. In population one this dependence reverses. A single saving class in population one contains 10,680 distinct left-side price pairs of functions. The tables store two concrete schedules and a test exposing a price difference inside a saving class for each row.

## Why these are exact contextual quotients

First follow all threshold tests of the paired index simultaneously, giving each accepting word its exact label. Given a left word, take the resulting function on right words. Two left words can share a description exactly when those functions agree. Store each function as a tree on the other alphabet, merging nodes only if all their labelled children agree, including terminal prices. Unequal roots give an explicit separating right word by descending to any unequal child.

To compute all roots without expanding the full product, proceed backwards through the paired diagram. At a paired node group the children by the next left letter. For each such group combine the available right transitions **pointwise at the same remaining left suffix**. At the leaf intern the tuple of right child roots indexed by right letter. This constructs a tree on left words whose terminal is a right function. Induction on remaining length proves the description. The code checks the full rectangular domain at each combination, repeats with the sides exchanged, compares the transposed answers on actual representatives and verifies the weighted number of improved starts. Relabelling the exact terminals and merging again yields the three smaller quotients.

## Actual tests and Cartesian covers

A probe supplies one opposite schedule and reads the saving bit. A fixed panel must distinguish every pair of classes. An adaptive test can choose a probe after each previous reply. The solver tries all fixed subsets on the small quotient and minimizes the worst depth over all nontrivial splits of each remaining set. All probes are realized by full schedules in the archive.

| Population | Probe the left, fixed / adaptive | Probe the right, fixed / adaptive | Minimum all-saving rectangles |
|---|---|---|---:|
| 0 | 8 / 5 | 5 / 4 | 8 |
| 1 | 4 / 3 | 3 / 3 | 4 |

Neither side determines the answer alone. The planned dozen-test bound holds. A rectangle means a Cartesian product of schedule classes in which every pairing saves. Exhausting maximal rectangles gives 15 and 5 candidates respectively. A second proof works for arbitrary independent copies. Take one rectangle per active column. In the archived order there is a square unit triangular submatrix on those columns, by repeatedly taking a row with exactly one still-active column. Its diagonal entries cannot share an all-saving rectangle in pairs because a crossed entry vanishes. This proves sharpness, even with overlapping rectangles.

With $n$ copies all required to save, the diagonal tuples again form such an obstruction, and products of the covers suffice. The exact numbers are $8^n$ and $4^n$. For the same conjunction the nonzero supports of the row functions are nonempty Cartesian products and remember every projection. All tuples involving an empty support give one zero function. Thus $s$ contextual classes on either side become $1+(s-1)^n$ since each of these four quotients has exactly one empty support. These statements require independent pairings and a conjunction. They do not assume that joint editing is additive.

## A parity surcharge for reliable measurements

Let $h\ge1$ be the required Hamming distance between every pair of distinct saving classes. For up to $e$ indicated erasures and $t$ arbitrary wrong bits the exact requirement is $h=e+2t+1$, by erasing differences and splitting the remaining differing letters between the two possible originals. Allow repeated purchases, each paid. The four exact **fixed** panel prices in table row order are
\[
             8h,\qquad 4h+[h\ {\rm odd}],\qquad 4h,\qquad 3h.
\]

For each pair of distinct histories list the opposite classes separating it. Retain the inclusion-minimal lists. Each list must receive at least $h$ total purchases. For the two left populations there is a singleton obligation for every nonzero column. For the right side of population one, probes 4 and 5 are forced, and probe 2 covers both remaining obligations $\{0,2\},\{2,3\}$. Here and below indices start at zero.

For the right side of population zero use the following three disjoint groups of purchased probe indices. The obligations and witness pairs are [archived](../artifacts/campaign57/reread.json).

* $\{2,7\},\{2,12\}$ cost exactly $h$ by taking 2.
* The three pairs on $3,8,13$ cost $\lceil3h/2\rceil$ by summation and a balanced purchase.
* The lists $\{9,10,14,15\},\{1,4,11,14\},\{4,5,9,10\}$ have empty triple intersection, forcing $\lceil3h/2\rceil$. Use $4,9,14$ in balanced quantities, each at least $\lfloor h/2\rfloor$ with at most one below $\lceil h/2\rceil$. The remaining obligations $\{4,5,14,15\},\{1,4,6,9\}$ are covered as well.

Adding gives $h+2\lceil3h/2\rceil$. At $h=2$ this uses eight purchases against ten for duplication of a fixed minimum panel. At $h=3$ it uses thirteen. An independent recursion branches on the next purchase in a deficient obligation and verifies every value through nine. At those sizes the physical class multiplicities permit distinct schedules for every repeated probe. For arbitrary $h$ the statement allows repetition. With indicated erasures alone the optimal **adaptive** cost is the ordinary depth plus $e$, by erasing the first $e$ answers for the lower bound and retrying an erased test for the upper bound. These are counts of schedule measurements. Their construction or movement cost is a separate resource.
