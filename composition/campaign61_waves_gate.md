# A sign, a failed book and two contacts on the same detour

[Constructions](sixtyone/waves_gate.py) · [Literal checks](../artifacts/campaign61/waves_gate.json) · [Inherited instruments](campaign60_instruments.md#continuing-all-five-instruments)

## An index without known polarity

Use the [three- and four-menu problems at 18 and 21 steps](campaign60_instruments_prefix.md). The installation has already been made. Both orientation values occur with every *specified* truthful menu index. As before the index is due at a prefix deadline, the orientation at the end, and $d=1+a+2b$ for $a$ reported erasures and $b$ wrong bits in total. Add a possible complement of the entire transmission, fixed across the deadlines. Distances for an interval of $n$ bits now mean $\min(h,n-h)$ with $h$ the ordinary Hamming distance. Opposite orientations within one index need this distance on the **whole** word only. Different indices need it already on the prefix.

The earliest index deadline is

$$
                  n=2d+[d\text{ odd}].
$$

For either three or four indices at that deadline the additional orientation suffix costs $d$ for $d=1,2$ and **zero for every $d\ge3$**. Clearly $n\ge2d$. At equality representatives of any three different indices must have all distances $d$, forcing $d$ even by parity.

At $d=1$ the four complement classes on three bits cannot carry even six messages. One suffix orientation bit suffices with prefix $0ij$ coding the index. At $d=2,n=4$ the four rows of the binary two-bit character table work for the index. If the suffix had less than two bits, every within-group pair of prefix rows would have to be distinct even up to sign. In sign coordinates each group spans at least two dimensions, orthogonal across groups. Even three would require dimension six. Repeating the orientation twice suffices.

At $d=2,n=5$ just **one** suffix bit suffices. On the first four positions take the empty and full sets for one index and the three complementary pairs of two-sets for the others. Append zero at both dates. Cross distances are two, and within-group ordinary distance four becomes usable at length six. Five alone would require six or eight projective words of minimum distance two. Choose even-weight representatives and translate one to zero. All other words have weight two and intersect pairwise, giving a star of at most four edges or a triangle.

For $d\ge3$ express $\lceil d/2\rceil=2u+3v$ with nonnegative integers. Concatenate $u$ copies of the order-eight sign character table and $v$ copies of eight rows from a twelve-square sign matrix with orthogonal rows. For the latter use a positive first row and column, and entry $+1$ precisely when the difference of the other indices modulo 11 lies in $\{1,3,4,5,9\}$. Each nonzero difference occurs twice among ordered pairs of this set, proving orthogonality. When $d$ is odd puncture once. All distances in either polarity suffice. The checker uses the actual six or eight messages through distance 32. In contrast with the [calibrated law](campaign60_instruments_prefix.md#exact-staged-law), the index deadline itself supplies enough columns for simultaneous orientation for all larger distances.

## Return the sign to translated clock comparisons

For the [freely translated instrument](campaign60_instruments_clock.md#the-exact-clean-phase-price-for-every-interval-length), test every possible phase by buying translations of a single interval of length $r\ge2$ in a ring of $n$ positions. Permit repeats and require distance $k$ with a hidden polarity shared by the whole transcript. This intervention uses the same interval geometry as the length-two and length-four byte tests. The original prescribed byte flags, incoming phases, predictor actions and both endings remain more restrictive. No arbitrary translation is inferred for those streams.

* At $n=2r$ opposite phases are complementary at every address. Exact recovery fails.
* At $n=2r+1$ the minimum is $nk$. Two disjoint intervals can leave any one prescribed address, forcing $k$ copies of each. These copies suffice by the absence of identical or complementary intervals.
* At $n=2r+2$, writing $k=2t+e$ with $0\le e\le1$, the exact price is
  $$
           nt+e\left(n-\left\lfloor(r+1)/2\right\rfloor\right).
  $$

To see the last formula, write $x_i$ for the count at start $i$. It is necessary and sufficient to have $x_i+x_j\ge k$ on the circulant edges of lengths $1,r,r+1$. Neighbouring phases force length $r$ by the ordinary difference. Disjoint intervals leave two consecutive or two opposite addresses by complementation, forcing the other lengths. For an overlapping pair its symmetric difference contains a length-$r$ pair and the equal part contains consecutive positions. For a disjoint pair the symmetric difference also contains consecutive positions.

The graph is a cycle of $r+1$ opposite pairs. Each pair is an edge, and successive pairs are completely joined. Thus every vertex has the same degree, and the independence number is $\lfloor(r+1)/2\rfloor$. For even $k$ sum edge inequalities and take constant $t$. For odd $k$ the low vertices with $x_i\le t$ are independent. Relative to $t+1$ everywhere they save $1+(t-x_i)$ each. Every neighbour must spend at least $t-x_i$ above baseline. Averaging over the regular edges, the total paid excess covers these latter savings, leaving at most one unit per low vertex. Equality uses $t$ on a maximum independent set and $t+1$ elsewhere. The replay compares all pairs for $2\le r\le17$ and $1\le k\le4$.

## Losing a physical book before the announcement

Retain the [123 disjoint short word groups](campaign60_instruments_service.md#all-pairs-of-different-groups), buffered first word, one final selection bit and unchanged 14-bit service. A book chooses one polarity per group. The first announcement must permit both polarities of an unknown second group other than the first. Keep 246 early alternatives. If one installed book is removed and the removal is disclosed before that choice, the optimum rises from 185 to **287 distinct books**.

Write $d_i=\mathbf1+e_i$ in the binary cube of books. For each fixed first demand $(i,b)$ we need two disjoint pairs of books in direction $d_i$ with bit $i$ equal to $b$. They suffice by choosing an intact pair. Necessity follows since any successful two books must agree at the first demand and disagree everywhere else. Edges in one direction are disjoint. Thus each required direction needs four edges.

For the lower bound take $m=122$ independent directions, extend by one spare coordinate and [compress](campaign60_instruments_service.md#one-bit-still-to-come) to a down-set. Compression preserves or increases edge counts. Besides the empty set and $m$ singletons, allocate each larger set's cost equally across its members. Each required coordinate lies in at least three larger sets, since its four edges have distinct upper endpoints. If it lies in no triple, these larger sets are pairs and its share is at least $3/2$. Otherwise it lies in at least two pairs and one triple, giving at least $4/3$. Thus at least 163 larger sets are needed. Equality leaves just $1/3$ above $4m/3$. A spare singleton alone would exceed this. Any coordinate common to two triples pays at least $3/2+2/3$, too much. A coordinate in one triple with an extra pair likewise costs $1/2$ extra. So triple components are isolated complete triangles, and at most two remaining vertices must each have at least three partners among themselves. This is impossible as $3\nmid m$. Hence $1+122+164=287$.

For attainment take the 41 successive triples of the 123 directions. Starting at the zero book include the three-cube on each triple and continue from its opposite vertex. The last corner returns to the start since the only dependence is the sum of all 123 directions. Thus at most $41\cdot7$ books occur. In each cube and each direction the four edges split evenly between the two polarities, because either other direction flips that bit. The check constructs the actual 287 books and verifies both disjoint pairs at every demand. This also handles a removal announced after naming the first demand if the final bit is still allowed to select a new intact pair under that public removal. If the prefix has already bound the two individual books, loss of one can make the other fail an adversarial second demand. No width of installation repairs that stricter rule.

The same counting proof gives $7n/3$ for odd multiples of three $n\ge9$, and $1+7n/3$ for even multiples $n\ge6$ using all independent directions.

## Touching loops can protect an uninterrupted turn

Use the [triangle with two lanes](campaign60_instruments_turns.md#a-physical-family), retaining its original assignment of $m$ direct rounds among $2m$ on each segment and the cyclic change at the root. Place $g,h\ge1$ copies of the loop $DEN$ at $P=(1,-1)$ and $Q=(3,-1)$ on the first detour. In the contact experiment move $Q$ to $(2,-1)$ so the loops share $(1,-2)$. In both cases each of the $m$ traversals enters the decorated lane at $P$ and must ultimately take one of the $m$ onward exits after $Q$. Delete this whole interior path when reducing to the old trace. Merely deleting two labelled loops would miss paths that change connections at the shared vertex.

Let $N(m)$ count the ways to insert the ordered interiors into the $m$ visits. With separate loops weak compositions give

$$
 N_0(m)=\binom{m+g-1}{g}\binom{m+h-1}{h}.
$$

With contact the answer is
$$
 N_1(m)=N_0(m)\binom{g+h}{g}
                 \left(1+\frac{gh}{m(g+h)}\right),\qquad m\ge1.
$$
Both counts at zero visits vanish. For the contact calculation collapse forced chains and add a root whose only exits are the $m$ arrivals at $P$. The choices of ordered local departures at $P,Q$ and the common vertex multiply to $\binom{m+g}g\binom{m+h}h\binom{g+h}g$. They form a complete tour precisely when the last exits away from the root lead back to it. Indeed premature exhaustion leaves a balanced unused part whose last exits would trap a cycle. The last exit at $Q$ must choose the root. The one at $P$ must choose $Q$ directly or go through the shared vertex with its last exit pointing to $Q$. The fraction is
$$
      \frac m{m+h}\left(\frac m{m+g}+
                    \frac g{m+g}\frac h{g+h}\right).
$$
Multiplying proves the formula. Neither multiplier depends on the ordered choices in the other lanes, so the complete old law survives.

As in LX count a turn into the first detour only if it passes straight through **both** contacts. Requiring $j$ specified traversals to do so removes $j$ copies of each forward edge, leaving exactly $N(m-j)$ ways for the others. Hence the conditional falling factorial moment given last turn count $x$ is $(x)_j N(m-j)/N(m)$. The whole mixed cumulant is multiplied by $N(m-1)/N(m)$. At $m=1$ it vanishes. At every larger $m$ the new factor is strictly larger for touching loops because $N_1(m)/N_0(m)$ decreases with $m$.

| $m,g,h$ | Complete walks separate / touching | Survival separate / touching | Third cumulant separate / touching |
|---|---:|---|---|
|1,1,1|8 / 24|0 / 0|0 / 0|
|2,1,1|864 / 2,160|1/4 / 3/10|1/108 / 1/90|
|2,2,1|1,296 / 5,184|1/6 / 5/24|1/162 / 5/648|

The checker spells out every physical walk in these rows and compares edge counts, the original law and the uninterrupted mixed measurement. The unmarked turn table alone cannot select the correct survival factor. This is a concrete feedback from the last-exit constraint to an ordered observation. It gives no improved remainder for the dense ellipse.
