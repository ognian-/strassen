# Price a repair at the place it is needed

[Original six tours](campaign56_rebase.md) · [One loss after an open service](campaign57_erased.md) · [Physical taps](fiftyseven/redate.py) · [Minimum cover](fiftyseven/_cover.py) · [All date bills](../artifacts/campaign57/redate.json)

Use the same six full words in LVI order. Preserve the cap on every vertex. On the index-three control there are **43** legal choices of date and outgoing edge that supply the missing residue, from dates 8 to 33 inclusive, counting the initial order as date zero. At home the cheapest new reading needs **five** moves. The word $7,6,9,8,7$ works. Indeed the stored ternary functional $v\mapsto v\theta$ vanishes on the original rows. The minimum over all rows pairing nontrivially with it is five by the [packing formula](campaign55_oddmotion.md). The cost of returning from that excursion is another five. At a useful intermediate order a swap followed by its undo costs **two** in total. The [single word edits](campaign56_rebase.md) still fail to supply the inverse for this sixth word.

## Known or hidden loss

Each action starts at a named date on this fixed trip and uses a legal extra swap and its inverse. Charge one excursion, or equivalently two additional swaps, in either of two observation models. Keep only the outgoing reading, or also buy the return reading at the second step. Several actions at the same date can be concatenated. One **original** observation may be lost. In the informed case the loss is disclosed before departure. In the hidden case a single list of extra observations must suffice for every deletion. The decoder learns which value was lost. All prices below optimize over those excursions. They place no restriction on the reconstruction coefficients.

| Sites | Peak | Original index | Original loss costs 0 / 1 / 2 outgoing excursions | With return readings | Common outgoing list | Common list with returns |
|---:|---:|---:|---:|---:|---:|---:|
| 14 | 13 | 1 | 10 / 20 / 0 | 10 / 20 / 0 | 16 | 9 |
| 14 | 13 | 1 | 10 / 20 / 0 | 10 / 20 / 0 | 15 | 8 |
| 16 | 13 | 1 | 14 / 28 / 0 | 14 / 28 / 0 | 7 | 7 |
| 16 | 14 | 1 | 13 / 29 / 0 | 13 / 29 / 0 | 7 | 6 |
| 16 | 15 | 1 | 13 / 29 / 0 | 13 / 29 / 0 | 4 | 3 |
| 16 | 16 | 3 | 0 / 29 / 13 | 0 / 38 / 4 | 4 | 4 |

For the last two words the requirement before purchasing protection actually weakens with a change of trip, from a unit basis to index three. The common outgoing price agrees. By contrast a return answer is particularly valuable on the first two trips, where it nearly halves the number of excursions. These are simultaneous constraints on the same paid observations. Taking the maximum of separately minimized deletion bills gives an incorrect prediction.

## A finite joint certificate

Choose the recorded binary pivots as rows $B$. In each case $p=|\det B|$ is 1 or 3 and equals the index on **all** the answers. Consequently all original spare rows have integer coefficients in $B$. Deleting a nonbasis row leaves the same problem as before. On deleting basis row $i$ let $g_i$ be the gcd of column $i$ among those spare coefficients, zero if all vanish.

For $p=1$ the remaining quotient is cyclic with relation $g_i$. For $p=3$ use $z(v)=3vB^{-1}$ and a nonzero component of its reduction, denoted $b(v)$. The image of $z$ modulo three is a line. On the support of the line the quotient after removing the pivot is cyclic with coordinate $z_i$ and relation $3g_i$. Outside that support it is the product of a cyclic group with coordinate $z_i/3$ and relation $g_i$, and an order-three group with coordinate $b$. These statements follow by the same kernel calculation as in the [index-two proof](campaign57_erased.md). The relation zero denotes the infinite cyclic group.

Each cyclic coordinate needs a new nonzero value modulo every prime dividing its relation. For a zero relation test the primes through the largest available absolute value or two, whichever is larger. This detects a common divisor and also rejects the all-zero column. In the two-coordinate case the projections must additionally span modulo three whenever $3\mid g_i$. The four required directions are $b,q,q+b,q-b$ with $q=z_i/3$. Once the projected cyclic coordinate is generated, the only possible proper subgroup is a graph into the order-three group. These tests are therefore sufficient. For the common problem take the union of **all** the clauses. One paid excursion covers the union of the tests its answers pass.

The solver branches on a missing clause, trying every covering action after discarding subsets at the same fee. Its recursive state is the set of clauses remaining. The table contains exact lower bounds by this recurrence. The archived addresses attain the bounds and the full Hermite lattice is recomputed for every deletion independently.

## Which labels matter

* Reversal retains the same multiset of signed answers up to a row sign. The entire sequence of heights reverses with the shared zero endpoint. For every time shift of all six words the checker recovers the old masks by transporting the starting order. Resetting the labels loses rank as in LVI.
* For even $m$ the opposite gate label gives the identical answer. For odd $m$ the sign flips. A **single fixed linear decoder** that must tolerate an unspecified sign at a named date must ignore that reading if nonzero. Subtract the two decoder equations to see this. On each fourteen-site word ten dates survive that ambiguity and twenty lose rational rank. This is separate from knowing one sign was flipped at a known date, which allows its immediate correction.
* Forgetting a single timestamp with all other dates known costs nothing because the unused date determines it. For the stronger erasure of *all* timestamps within each gate, ask for a linear decoder valid under every permutation inside a bucket. Interchanging two distinct rows there forces equal decoder columns. A bucket of identical rows also supplies at most one direction. Rationally the available space is precisely the span of bucket sums. With physical edge labels the six ranks are $7,7,8,8,8,8$. Retaining only residues gives $4,4,4,4,4,5$. With no labels all six fall to one. The timestamp question permits no new ordered probe. It does not bound nonlinear inference from multisets.
