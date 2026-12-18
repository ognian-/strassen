# Campaign X · Cycles invisible to signed carry totals

**18 December 2026** · [Main report](campaign10.md) · [IX digit squares](campaign9_digits_results.md) · [VII Work2 markings](campaign7_walsh.md#work2-and-ordered-relations) · [Code](ten/digits.py) · [Evidence](../artifacts/campaign10/digits.json)

**The same two primes can be connected by legal digit changes with identical signed carry totals in all six bases and still give a noncontractible loop.** Here is one example from the original centre. The middle numbers are composite.

| Prime endpoints | Base | Two legal intermediate numbers |
|---|---:|---|
| 294001 and 294059 | 10 | 294009 and 294051 |
| 294001 and 294059 | 16 | 294011 and 294049 |

Each row supplies a filled square. No legal square between these endpoints pairs a middle number from one row with a middle number from the other. The loop
$$
294001\to294011\to294059\to294009\to294001
$$
survives all digit faces. Its signed carry totals vanish in every position in bases 2, 4, 8, 10, 12 and 16. The calculation below proves survival against *all* the attachments in the digit complex. The subsequent Work2 experiment adds further relations and kills this particular example.

## 1. Fix the integers before changing bases

Use [IX's 9,303 returns](../artifacts/campaign9/geometry.json), each a square with primes on the main diagonal and composites at both other corners. The ten centres were chosen for their earlier arithmetic properties. We analyse one complex per centre, with no identification across centres. The isolation ranking remains closed.

Fix a centre $n$. An allowed two-step route $n\to x\to z$ supplies the two edges with those integer endpoints. Identify the same integer in every chart. For each unordered pair of routes through $x,y$ ending at the same prime $z$, keep the set of bases in which those four numbers actually form a legal digit square. At threshold $k$, keep all vertices and edges and attach each distinct square supported in at least $k$ bases. The control attaches the same source squares whenever $n,z$ are at digit distance two in at least $k$ bases, ignoring the intermediate vertices there. This can add spurious relations.

**Exact reduction.** The graph has three disjoint layers, one centre, composite intermediates, and prime endpoints. Collapse all edges from the centre and one route edge to each $z$. This is a spanning tree. The other route edges are free letters. For fixed $z$ an attached square equates two letters, with the tree letter interpreted as the identity. No relation mixes two different $z$. Thus the fundamental group is free, with rank
$$
\sum_z \left(\#\text{components of the route graph at }z-1\right).
$$
Here the route graph has one vertex per intermediate and one edge per attached square. This also proves the example above. Choosing the least representative of each component and returning along the least overall route gives the [explicit basis loops](../artifacts/campaign10/digits.json).

There are 1,761 intermediates and 7,584 prime endpoints summed over centres. The 7,944 distinct squares have support sizes 1, 2, 3 and 4 with counts 7,137, 457, 148 and 202. Weighting by support recovers the original 9,303. The following ranks sum the individual ranks across the ten components.

| Minimum supporting bases | Genuine faces | Free rank | Distance-control faces | Control rank |
|---:|---:|---:|---:|---:|
| 6 | 0 | 8,304 | 22 | 8,282 |
| 5 | 0 | 8,304 | 79 | 8,225 |
| 4 | 202 | 8,102 | 326 | 7,978 |
| 3 | 350 | 7,954 | 616 | 7,688 |
| 2 | 807 | 7,497 | 1,520 | 6,784 |
| 1 | 7,944 | 360 | 7,944 | 360 |

At threshold two, using only the diagonal erases **713 additional generators**. The count differs from IX's directed failures because we now deduplicate the integer squares and compare whole sets of supporting bases. The number of filled faces equals the rank decrease at every true threshold. There are no redundant face boundaries in this particular dataset.

## 2. Fix signed carry totals

Orient each edge by traversal and use the signed digits of the integer increment, with the convention from [IX](campaign9_digits_results.md#a-path-invariant-and-a-counterexample-for-unsigned-work). Reversal negates each carry by the digit recurrence. Each genuine square uses the same two increments in opposite orders, so its boundary has signed total zero in **every** chart. Consequently the vector of carry sums defines a homomorphism
$$
C:H_1(K_n;\mathbb Z)\longrightarrow \mathbb Z^{6\cdot32}.
$$
The implementation checks that 32 positions per chart suffice. It reads all six charts even when a step changes more than one digit in the new base. The following ranks refer to the complex with every source square filled.

| Centre | Free rank | Integral image rank | Rank modulo two | Integral kernel rank |
|---|---:|---:|---:|---:|
| 294001 | 47 | 26 | 26 | 21 |
| 1062599 | 27 | 21 | 21 | 6 |
| 1282529 | 37 | 25 | 25 | 12 |
| 1524181 | 32 | 18 | 18 | 14 |
| 2017963 | 40 | 17 | 17 | 23 |
| 2474431 | 32 | 20 | 20 | 12 |
| 2690201 | 28 | 18 | 18 | 10 |
| 3070663 | 34 | 22 | 22 | 12 |
| 3085553 | 46 | 24 | **23** | 22 |
| 3326489 | 37 | 23 | 23 | 14 |
| **Sum** | **360** | **214** | **213** | **146** |

Apply integer Euclidean elimination to the images of the free generators, recording swaps and changes $g_i\mapsto g_i g_j^q$ as actual words. These are invertible free basis changes. The resulting zero-image letters give a basis of the kernel **on first homology**. Ordered loops with zero image also include commutators. The kernel of the free-group homomorphism need not be freely generated by these letters alone.

At 3085553 the nonzero Smith entries are 23 ones and a **four**. All other centres have only ones. Equivalently, the image lattice at that centre has index four in its saturation, giving a cyclic order-four summand in the cokernel of the carry map. The digit complex's own first homology is free. Independent [unit-pivot elimination modulo eight](../test_composition10.py) finds 23 unit pivots initially, none after one division by two, and one after a second division. The distinction between parity and integral carries occurs on an actual collection of routes. Its dependence on the selected bases remains open.

## 3. Add the Work2 markings and rotation relations

Use the original centre 294001. The 47-letter basis after the change above has 26 letters with independent images and 21 with zero image. Choose the **first fourteen** of the latter in elimination order. Identify them, in generator order, with VII's fourteen marked based loops in the eight-leaf rotation graph. This is a chosen gluing. The numerical labels do not imply a canonical correspondence between a Work2 path and a digit loop.

The [Work2 reader](route_words.py) checks the source chains, spanning tree, attachment hash and path section when the continuation evidence is supplied. The run used that evidence read-only. The compact reconstruction produces the identical result without it. The [VII archive](../artifacts/campaign7/geometry.json) supplies the marked rotation words, face relations and surviving images. Give rotation letters zero carry. Since each marked digit letter has zero image, the signed carry map descends to the glued group.

At each width use VII's square and pentagon attachments. Identify the basepoints and add the fourteen loop equalities. Each equality eliminates a different free digit generator and replaces it with a rotation word. The resulting group is the free product of the rotation group at that width with the remaining free group on 33 letters. This proves that the following combined binary homology ranks equal VII's ranks plus 33.

| Width | Binary first homology rank | Marked letters surviving in homology |
|---:|---:|---|
| 3 | 892 | 1–14 |
| 4 | 822 | 3–14 |
| 5 | 702 | 7–14 |
| 6 | 543 | 11–14 |
| 7 | 347 | 13 and 14 |
| 8 | 33 | None |

Mark 3, Work2 transport 49, is the four-edge example from the opening table. It maps to rotation word $g_2^{-1}$ and is filled by width five. At width seven, VII's free projection detects the commutator of marks 13 and 14. At width eight all fourteen marked loops are themselves filled. The **seven unmarked zero-carry letters** still survive, as do the 26 with independent images. This last count follows from the chosen gluing. It is not evidence that every marking has the same behaviour.

For a separate ordered witness take zero-carry basis letters 15 and 16. Project them to two distinct free letters and all other letters to the identity. Their commutator has zero ordinary flow but degree-two Magnus term $X_1X_2-X_2X_1$. The [archive](../artifacts/campaign10/digits.json) stores its 164-letter reduced word in original digit generators. Thus both homological and ordered distinctions remain after the full rotation attachments.
