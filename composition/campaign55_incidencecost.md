# Campaign LV · The incidence search needs two conditional bits

[Prediction before testing](campaign55_lastmarks.md#prospective-test-on-the-four-archived-supports) · [Code](fiftyfive/incidencecost.py) · [Every layer and witness](../artifacts/campaign55/incidencecost.json) · [Independent centre construction and backward minimization](../test_composition55_incidencecost.py)

The prediction held on all four terminal supports in the [product fifty exclusion](campaign55_lastmarks.md). At depth two the unweighted graph misses 30 distinctions on each support. When we check the existence of an actual common rational centre satisfying all the incidence conditions, it misses 29. At depth three **two bits** are required beyond the residual vertices in either experiment. A line or point intersection with its excluded endpoints is sufficient but can remember more than necessary. These statements concern the incidence test alone. No matching passes the entire tensor problem.

## The continuation experiment

Fix a seven-set $B$ and a version of the incidence rule. The twelve nonmarks, their $n_y$ and the seven $s_x$ are public. A history is an unordered partial matching extendible to an accepted perfect matching. Every ordering of its edges is allowed. A continuation appends disjoint new edges. Accept exactly the complete matchings passing the specified incidence rule.

For each history collect the family of accepted suffixes. Distinct families require distinct states since an element of their symmetric difference distinguishes the histories. Equality suffices for online updating. To append an edge, retain suffixes containing it and remove it from them. An empty set of suffixes signals rejection, with one additional dead state if invalid histories must be stored. Thus the number of different **nonempty** families is the exact minimum at this depth for viable histories. Since every suffix covers the unused vertices, two different used sets give disjoint nonempty families. If the vertices are already known the extra number of states is instead the maximum within a fixed vertex set. The costs here are worst-case fixed-width state costs at a known depth with a fixed public support. They omit the price of storing a transition program.

For the geometric control keep the used vertices, the subspace resulting from intersecting the edge lines and points, and the set of endpoints forbidden by edges with two independent entries. All further incidences intersect this same subspace and enlarge the endpoint set by union. The forbidden $s_x$ and five-point bound are public. Consequently the geometric control suffices regardless of edge order. The program checks this claim inside every resulting class.

## Results and a strengthening

The original incidence rule keeps every positive-dimensional intersection. It checks excluded points and the five-point bound on a forced point. This was an intentional relaxation in the exclusion proof. At the two-edge cut it accepts 653 histories on 367 vertex sets. Exactly 30 sets have two different acceptance families. There are 397 necessary states, and 477 with the geometric control. On the first support $B=(1,3,4,5,10,11,15)$, the prefixes
$$
 (3,5),(6,7)\qquad\text{and}\qquad (3,6),(5,7)
$$
differ on the common suffix $(8,9),(10,11),(12,13),(14,15)$. In the program's basis the first prefix imposes no condition while the second forces the line $Y=0$ in projective coordinates $[X:Y:Z]$. The suffix forces $Y=Z$. The intersection $[1:0:0]$ is forbidden. The second prefix itself is extendible under the relaxed rule.

This example also identifies a reason to strengthen the test. On $Y=0$ five slots already lie on the centre line. They can provide at most two distinct conic points, so even with the two other slots the total falls short of five. We can decide the existence of a rational centre satisfying the incidence conditions exactly. On a permitted line, take a generic point. Positions $s_x$ on that line count together. Off the line only projectively identical positions count together. Indeed the secant of any two distinct remaining points meets the permitted line at only one point. Avoid those finitely many points together with the forbidden points. If the whole plane is allowed, avoid all the secants and forbidden points. Such rational choices exist over an infinite field. Every exceptional coincidence can only decrease the sum of the class bounds $\min(2,m)$. A fixed point is handled as before. This decides the centre condition and the five-point bound together. Further conic, scalar and tensor constraints are separate.

Exactly six of the 243 matchings fail the stronger rule on each support, leaving all sixteen terminal scalar candidates from the original exclusion still to be tested on their quads. The stronger rule also separates two histories on the first support. The prefixes $(3,5),(8,10)$ and $(3,8),(5,10)$ consume identical vertices. The suffix $(6,7),(9,12),(11,14),(13,15)$ works only for the first. The second accepts $(6,7),(9,11),(12,13),(14,15)$.

| Depth | Viable prefixes | Vertex sets | Sets split | Exact states | Maximum per set | Geometric states |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 1 | 1 | 0 | 1 | 1 | 1 |
| 1 | 62 | 62 | 0 | 62 | 1 | 62 |
| 2 | 619 | 335 | 29 | 364 | 2 | 444 |
| 3 | 2,036 | 612 | 44 | 698 | 4 | 948 |
| 4 | 2,655 | 335 | 29 | 364 | 2 | 724 |
| 5 | 1,422 | 62 | 0 | 62 | 1 | 208 |
| 6 | 237 | 1 | 0 | 1 | 1 | 13 |

The table is identical for all four supports in the strengthened test. The complete comparison includes the original rule's middle cut with 760 states on 668 vertex sets and 1,012 geometric states. The maximum of four families at depth three proves the two-bit claim in both cases. Without the free vertex information, both middle cuts need ten bits, the same width as simply indexing their vertex sets. Those ten-bit indices need the correct state partition to answer future queries.

## Independent controls and return to extraction

The tests recover all 237 strengthened matchings by an explicit construction. Try rational projective points with integer representatives in $[-2,2]^3$. Discard forbidden points and count slot directions by crossing the candidate with the seven $s_x$. At a candidate $w$ pair frequencies exactly when $w\times n_i$ and $w\times n_j$ are both zero or projectively identical and nonzero. These are precisely the pairs allowing two nonzero weights after projection. This finite set supplies witnesses for all counted matches. The upper bound comes from the intersection proof, with no bound on integer coordinates. The tests also minimize backwards by identical lists of labelled moves to successor classes. They agree with the first five data columns at every cut under both rules and check all eight separating examples.

This returns a useful test to extraction. A common projected point gives a finite search state once the legal point and line conditions have been specified. The computation shows exactly how much of that state survives future queries. In the converse direction, testing a failed merge exposed an entire line with too few possible original conic points. Try carrying the exact incidence test into a $7\times7$ support where the projected coefficient kernel has dimension one. Compare continuation families before and after restoring scalar weights on the same edges. A split within any incidence class would disprove sufficiency for that enlarged problem. The product-fifty calculation already warns against treating a feasible projected centre as a certificate of a tensor solution.

Run `python -B -m composition.campaign55 incidencecost` after `lastmarks`. The sole archive input provides the four terminal supports and their matchings.
