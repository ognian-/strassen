# Buying one installation for every pair of interior holes

[Predictions](sixty/glue.md) · [Shortest walks with known sites](campaign60_glue.md) · [Two-person witnesses](campaign60_people.md) · [Initial design](../artifacts/campaign60/sphere.json) · [Shortened routes](../artifacts/campaign60/ports.json)

**The price of committing early is paid in distance.** For the 113-site chart, buy closed walks on the 98 outer vertices. The choice cannot depend on which two of the fifteen interior vertices will disappear. Then learn the two holes and the address of one missing walk report. Give the receiver all surviving edge and triangular readings. Require every remaining closed-walk answer, modulo two.

| Date at which the holes are learned | Worst minimum readings with a spare | Total steps at that count |
|---|---:|---:|
| Before buying, use the surviving graph | 17 | 106 |
| After buying, one fixed list on the outer sphere | 17 | 476 to 1,022 |

The first length is exact. The second interval has a certified lower bound and an explicit upper construction. A list that must remain physically traversable in full for every pair can only visit outer sites. This would change if a tour hitting a failed site could be abandoned in place of the announced loss, or if the measurements were available before damage.

## Installing a universal list

Use [the unique binary filling](campaign60_glue.md#remove-the-sites-themselves). In the outer graph the dimensions are 98 vertices and 168 edges. Root a breadth-first tree at the first vertex. There are 71 fundamental cycles. The verifier obtains the full rank 71 for their fillings. For each interior $i$, project to the 21 triangle coordinates through $i$. View the coordinate rows as functionals on the 71-dimensional space of available binary cycles and let their span be $V_i$. They have dimensions
\[
  \dim V_i=8,\qquad
  \dim(V_i+V_j)=
  \begin{cases}
  14 & i,j\text{ adjacent},\\
  16 & \text{otherwise}.
  \end{cases}
\]
These dimensions agree with the demands on the full surviving graph. Hence the outer graph already reaches all required classes for each pair separately.

The stronger demand is a **single linear map to sixteen bits injective on every one of the 105 sums**. Its transpose supplies sixteen outer walks. At a separated pair no smaller number suffices, even if a nonlinear message can be sent instead. The [population construction](campaign60_people.md) gives 65,536 different answers under identical prior readings.

Here is how to synthesize the simultaneous map. Extend an ordered basis first by $V_0$, then by the seven sites of one type, finally by the other seven sites. They contribute eight, six each and three each, respectively. Echelonize each required sum in this order using the largest occupied index as pivot. At the next pivot, the unknown image plus a known offset must lie outside the span of earlier images in this sum. For a span of dimension fifteen solve a single affine binary equation. Solve **all** such equations together before proposing any new vector. Test all lower-dimensional exclusions on the proposal. The first proposed batch of accepted vectors at each site sufficed. This is a finite construction with a fixed seed. The proof checks the ranks on the resulting physical walks, independent of how the proposals were chosen.

Append the XOR of all sixteen classes. Every sixteen of the seventeen now span the original sixteen. To realize a class, select its odd edges and connect components by paths bought in both directions. Use an Euler tour. This supplies literal closed walks, and any difference between adding their answers and measuring their sum is computable from surviving edge parities. More explicitly, on two walks subtract the disagreement count on each edge traversed twice when cancelling those traversals. Repeating an edge twice to connect components adds its known parity. This explains why the linear test remains valid under physical concatenation.


There is also a sharp extension to damaged binary values. Two announced erasures or one wrong value cost **21** positions. For one wrong value plus one announced erasure the price is **22**. In the first case minimum distance three is necessary even for erasures. At length twenty the disjoint Hamming balls for $2^{16}$ words would require $21\cdot2^{16}>2^{20}$ positions in the cube. Use a parity check matrix of five rows and 21 distinct nonzero columns including the five units. For the second case puncturing any coordinate must leave distance three. Appending overall parity attains the lower bound. Every coded coordinate is another combination of the same sixteen walks. These claims concern parallel readings with the old edge and triangle channel intact.

## A sharp minimum for a single candidate walk

At an inner site $j=1,\ldots,14$ there are four outer vertices attached just to $j$ among the interior sites. Call these the four representatives of $j$. Each of the 42 other outer vertices lies over a pair of adjacent inner sites. Every outer edge joins a representative to such a vertex. The verifier checks this structure on actual addresses. In particular every walk alternates between the two kinds of vertices.

For any of the 70 separated pairs, all seventeen classes in a minimum insured list must be nonzero on that pair. If one vanished, losing another would leave rank at most fifteen. Now follow a walk on the outer sphere. Its sequence of representatives gives a closed walk of inner labels with stays allowed. A two-step path via a vertex over $jk$ projects to staying at one end or traversing $jk$. The filling uses the triangle on each outer edge and its representative's inner label, then the triangle across each crossing of $jk$, then cones the resulting inner cycle to the center. All these triangles exist in the original ball. Therefore if $j$ does not occur in that sequence the unique filling avoids it. Two omitted labels must be adjacent. The inner link is bipartite, so at most two labels can be omitted.

At length 24 the projections would have to be a twelve-cycle with an adjacent omitted pair. This first prediction failed. Exhausting the simple cycles in the fourteen-site link finds **56 twelve-cycles, all omitting nonadjacent pairs**. At length 26 one needs an odd number of stays by bipartiteness, so the only possibility with at least twelve labels is a single stay on a twelve-cycle. Shorter lengths are excluded by counting. Length 28 works for this individual test. Lift a Hamilton cycle using one outer vertex above each edge and the common representative at each consecutive pair. The archive checks nonzero projections at all seventy pairs. Thus every position costs at least 28, for at least 476 steps. The individual test does not certify seventeen such walks together.

The earlier, weaker direct calculation found 56 six-cycles, 378 eight-cycles and 3,808 twelve-cycles on the **outer** graph through length twelve. Including even disconnected pairs of shortest cycles, no vector reached more than 51 of the 70 separated pairs. These counts refer to two different graphs.


## A tetrahedron inside each shortening problem

The synthesis gave 1,430 steps. The [local optimization](sixty/ports.cpp) changes even the edge sets used by individual walks. At a fixed inner $j$, the four representatives are joined in pairs through six distinct outer vertices, called ports here. This is the subdivision of the edges of a tetrahedron. A port also joins two representatives from the neighboring inner site. Write a 17-bit vector on every outer edge to record the odd traversals in each of the seventeen walks.

Keep the six port sums $p_{ik}$ on this tetrahedron, where $i,k=0,1,2,3$ label its representatives, and retain the span of its twelve incidence vectors. The six sums have rank five, adding to zero. The twelve vectors have rank eight. The constraints at each representative require its three incidences to sum to zero. Giving the incidences at the lower endpoints on edges $01,02,12$ the values $x,y,z$ forces the remaining three lower entries on $03,13,23$ to be
\[
           x+y,\quad x+z+p_{01},\quad y+z+p_{02}+p_{12}.
\]
The other ends differ by the prescribed port sums. Thus $x,y,z$ can be any ordered basis modulo the five-space, lifted into the old eight-space. The exact local minimization tries $168\cdot32^3$ possibilities using Hamming weights. The blocks are independent for this **odd traversal** objective.

The filling description explains what this preserves. At each inner site the twelve incidence bits on a walk give the coefficients of the triangles on its twelve outer edges. The remaining triangles at that site use port sums and their further sums on the inner link. Thus the local span stays fixed. The center sees only the crossings between inner labels, also fixed. The verifier independently checks the walks after reconnection against all 105 rank requirements.

| Choice of seventeen rows | Before local shortening | Minimum odd traversals at fixed port sums and local spans | Purchased steps with connections |
|---|---:|---:|---:|
| Initial | 1,430 | 1,026 | 1,056 |
| Recombined | 1,284 | 948 | 1,022 |

The second proposal chooses an independent basis among all nonzero binary combinations of the first sixteen, then appends its parity. For candidate ordering charge two per odd traversal and five per odd port sum. Allow up to eight improvements changing two rows at a time with the same sum and overall rank. This is a heuristic for the global order. The two middle-column minima under the stated constraints are exhaustive. Each physical walk is checked again. Finding the unrestricted shortest common purchase, even allowing repeats on surviving sites, remains open.

The local transfer is useful in both directions. The sixteen-dimensional projection supplied a shared arithmetic code. Returning to the graph forced a tetrahedral completion with a separate connection bill. Next test an integral multiplication installation where the twelve stored entries have the same port constraints. Keep real changes of basis separate from the binary ones. Returning to the walks, ask which choices of chart calibration make the same shortened list serve a third hole or a second hit to a shared edge.

## Replay

Run `python -B -m composition.sixty.sphere --out /tmp/sphere.json` and `python -B -m composition.sixty.ports --out /tmp/ports.json`. The latter uses the archived first list and requires a C++20 compiler supporting the population count flag. The [first verifier](sixty/sphere.py) constructs both the walks and exact ranks. The [second](sixty/ports.py) tests the two optimizations and the individual lower obstruction. Seeded proposals aid construction. The rank, parity and physical cost checks apply directly to the resulting lists.
