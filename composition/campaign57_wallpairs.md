# A single missing parity on an unbounded family of directions

[Prospective test](fiftyseven/walltest.md) · [Earlier radius theorem](campaign55_oddmotion.md) · [Gate lower bound](campaign56_walls.md) · [Projection](fiftyseven/_hills.py) · [Physical construction](fiftyseven/wallpairs.py) · [Witnesses](../artifacts/campaign57/wallpairs.json) · [Tests](../test_composition57_wallpairs.py)

**Two additional units of radius suffice and are necessary.** On $2m$ sites with even $m\ge12$, let $R=m(m-2)/4-3$ be the first full radius. There is a closed line journey of peak $R+2$ on the minimum $m-3$ gate residues whose **entire** signed record has full rational rank and index exactly two. Its missing parity is the sum of all the coordinates of the three-block family below. No journey at peak $R+1$ can have that particular index-two lattice, even with unlimited moves, freely chosen starts or selective purchases. The number of coordinates in the sum grows quadratically. The result concerns this specified omission. A different parity could vanish earlier.

For 48 sites, 27 coordinates share the same missing bit. The explicit part serving these 27 uses 7,064 paid crossings, 21 gate residues and peak 131. Add the previously proved ordinary pivot trips for the other coordinates. Once home, acquiring one more reading to repair this common defect costs exactly 129 swaps, or 258 if returning home again. These travel figures concern the supplied construction and its repair. We have not minimized total travel over all possible defective journeys.

## The family and its signs

Put $m=2h$. Pair consecutive sites $(2i,2i+1)$ for $i$ on a cycle of size $m$. At three nonadjacent starts $i$ replace the adjacent pairs on $2i$ through $2i+3$ by the outer and inner nested chords. Record the three numbers $a,b,c$ of untouched pairs between blocks in circular order. Use the representatives

$$
0\le a<b<c,\qquad a+b+c=m-6.
$$

There are $d=\#\{(a,b,c)\}$ such representatives, with $d=m^2/12+O(m)$ by counting ordered compositions and removing ties. The long chords determine the blocks, and the distinct spacings exclude every nontrivial symmetry. A tie gives a reflection and its odd coordinate vanishes. Each chosen orbit has radius $R$ by the [last-direction argument](campaign55_oddmotion.md). More explicitly, relative to the consecutive-pair reference cost $B=m(m-2)/4$ each nested block saves one unit at a centre unless its four sites straddle one of the two corners of circular distance. One can avoid all three starts and their antipodes.

For any triple of pair positions define $F(i,j,k)$ to be zero for repeated positions, adjacent positions or tied gaps. Otherwise sort its three circular gaps and take the corresponding unit vector with the permutation sign of the sorting. Subtract two from a distance between starts to get the gap. A cyclic permutation of the three entries has positive sign. This definition agrees with the odd integral orbit basis. Translating by complete pairs preserves orientation. Reflection reversing the order of the gaps negates it, including the sign from reversing chord endpoints. Equivalently a site map $x\mapsto s x+r$ on a representative, $s=\pm1$, has coefficient $(-1)^r$ on its sorted product for even $m$. Reflection preserving this pair tiling has odd $r$. In particular

$$
\sum_{k\in\mathbb Z/m}F(i,j,k)=0
$$

by $k\mapsto i+j-k$, which exchanges the two fixed starts.

## One unit of excess

Use zero-based indices and centre zero. The cheapest selection on the reference pairs is the bit string $(10)^h(01)^h$. A nested block entirely in the first half changes $10\,10$ to $11\,00$, while the other half changes $01\,01$ to $00\,11$. These are the uniquely nearer endpoints. In both cases the change interchanges the two middle bits, saving one. At the two exceptional starts $h-1,m-1$ the minimum saves nothing. Reflection through the centre swaps the two reference tilings, so it suffices to classify a contributing product on the displayed tiling.

At radius $R$ the old triangularity proof makes every nonzero projection a signed unit. Now consider a mask at cost at most $R+1$ transverse to a product of the family. Translate a minimizing centre to zero. There are just three possibilities beyond the nearest regular choices.

* One exceptional block occurs. All three blocks take their nearer endpoints.
* An ordinary chord outside the three blocks takes its farther endpoint.
* The inner chord of one regular block takes its farther endpoint. That block reverts to two ordinary balanced pairs.

Indeed an ordinary or inner chord costs one to reverse and a regular outer costs three. Two exceptional blocks already cost two. In the first two cases there are six monochromatic base pairs. A nested block either covers two opposite monochromatic pairs or two equal balanced pairs. The six monochromatic pairs force all three starts uniquely, since every run has to be paired consecutively and the entire circle is longer than six. The transverse coefficient is a signed unit. The same applies with no change.

There is no uncounted contribution from the tiling shifted by one site. In that tiling the baseline has two isolated monochromatic pairs at opposite corners. A regular near block just reverses a balanced pair of the shifted tiling. An exceptional block or the reversal of one ordinary pair changes only a neighborhood of at most three consecutive shifted pairs. At least one of the two corner pairs remains isolated since $h\ge5$. An isolated monochromatic pair cannot occur in a transversal.

In the last case there are two forced starts $i,j$. The third may be anywhere except for overlaps and the two boundary starts. Indeed two balanced pairs admit an extra nested block exactly when they agree. Its product contributes a minus sign relative to the two ordinary pairs. The two forced blocks together have constant sign. Summing over the third start by the zero-sum identity therefore gives the projection, in the unreflected chart,

$$
U=(-1)^h\big(F(i,j,h-1)+F(i,j,m-1)\big).
$$

This also covers a boundary position excluded already by overlap. It contributes zero in the formula.

### Why the shared defect stops at four

Two different coordinates occurring together in $U$ represent the **same three positions modulo $h$**, counted with multiplicity up to common rotation and reflection. In a fixed projected configuration there are at most $2^3/2=4$ different lifts because simultaneously changing all three choices is a rotation through $h$. Any dihedral alignment downstairs can be lifted before counting. Repeated positions can only reduce the count. Every two-term reading stays inside one group.

An index-two lattice with the claimed parity must have every row even on the sum of the $d$ coordinates. Every allowable row would therefore have even sum **separately in each group**, imposing at least $\lceil d/4\rceil$ independent binary conditions. For $m\ge14$, $d\ge5$. For $m=12$ direct enumeration gives three directions, just one genuine two-coordinate pair and one doubled unit, hence at least two conditions. For $m=10$ there is a lone direction and the double is possible at $R+1$.

Four is sharp. For $h\ge9$ take projected cyclic distances $2,3,h-5$ on the $h$-cycle. They are distinct and at least two. The four lifts modulo the simultaneous flip are valid and distinct since any identifying symmetry would project to a symmetry of the original triple. Every pair of lifts differs, up to simultaneous change, at just one position. Rotate that position to the two boundary starts and use the other two as forced starts. This yields all six pair sums after signing the coordinates by their lifted orientations. The complete graph contains a triangle and has one common parity.

## Two units of excess

Keep the two forced starts and additionally reverse one ordinary base pair $t$ away from the boundary pairs and both forced blocks. The choices for the free block now exclude $t-1,t$ too. The product sign reverses. The new projected row is

$$
V=-U-(-1)^h\big(F(i,j,t-1)+F(i,j,t)\big).
$$

As before one opposite corner in the other tiling stays isolated. This gives a way to **move one of the three starts by a single position** while keeping the two actual rows even.

Take any legal unit transfer between strictly sorted gap triples, keeping the entries in increasing order throughout. The corresponding motion fixes two starts $i,j$ and moves the remaining one between $t-1$ and $t$. Both terms in the last parentheses are active with equal orientation. Choose a pair of boundary starts $b,b+h$ before translating $b$ to $m-1$. Require both $F(i,j,b)$ and $F(i,j,b+h)$ active, with $t-1,t$ off these boundaries. Modulo $h$ at most six positions are forbidden by equality or adjacency to $i,j$. A tie of spacings requires $b=2i-j$, $b=2j-i$ or $2b=i+j$ modulo $m$, allowing either lift. The two solutions of the last equation when present agree modulo $h$. These remove at most three more residues. Avoiding $t-1,t$ removes at most two. Thus $h\ge12$ suffices. The two measurements each have even total and their sum supplies the desired signed edge of the form $\pm(e_x+e_y)$.

The transfer graph is connected. Move one unit at a time from the smallest gap to the largest until the smallest is zero. Then move from the middle to the largest until the middle is one. The sorted inequalities persist. There is even a triangle at

$$
(1,3,m-10),\quad (0,4,m-10),\quad (0,3,m-9).
$$

A connected graph of unsigned endpoint sums containing an odd cycle generates the whole even-sum lattice. Following the cycle with alternating signs gives twice one unit. Tree edges then identify every other coordinate with that one up to sign modulo the span. Total parity precludes the unit itself. A tree and the extra triangle edge therefore need at most $2d$ actual readings by the two-row construction.

For the smaller $m$ and as an independent control, the computation selects a tree of **actual** signed two-term readings and one inconsistent sign around a cycle, allowing a doubled unit as a loop. The equation for a null column along $u e_i+v e_j$ gives sign transport $-uv$ for $u,v=\pm1$. A conflict forces twice the root value to vanish. The archive verifies the determinant directly. This proves attainment also for $12\le m\le22$. The additional transfer check constructs the general tree at $m=24,26,32,48$.

## Keeping every intermediate reading

A mask attaining $U$ or $V$ in the construction has two regular forced blocks. Neither can begin at a boundary or the following position, and the inverted ordinary pair, if present, avoids these positions too. Reflect and translate by $x\mapsto m-x$ on the original sites. This negates the row, leaves sites $0,1$ outside and $m,m+1$ inside the desired mask and puts exactly $h-1$ selected sites to the left of $m$. Pack the selected labels in increasing order into the half-window $h+1,\ldots,3h$, keeping the other labels in increasing order. The resulting permutation fixes the four indicated sites. Its inversion length is $R+1$ or $R+2$. Indeed selected labels on the left move right and those on the right move left. The sum of their original distances to $m$ less $h^2$ is the travel, and the two forced changes save exactly two from $B$, with the additional reversal costing one.

The packed order has descents only at $h$ and $3h$. Undo the left descent and then the right one. At the first undo there are descents at $h-1,h+1,3h$. At the second they are at $h-1,h+1,3h-1,3h+1$. To check the local inequalities, each half of the original mask contains both selected and unselected sites in its first and last few pairs. The two swapped elements are the largest preceding outsider and the smallest selected element on the left, and the largest selected element and the smallest following outsider on the right. In each half the second smallest of the earlier labels is below the second largest of the later labels of the opposite type. For $h\ge12$ this follows already from the first and last four complete pairs of that half. Each interval of four complete pairs contains at least two of each bit, since only the ends can cut a two-pair forced block. The finite cases check the descents directly.

Any half-window has its two boundary edges at one gate residue. At least two of the displayed descents remain inside its pieces. Sorting the pieces removes at least two inversions without changing membership. Consequently **every** half-window at these immediate predecessors can be obtained below $R$. At all earlier positions of a descending route the height itself is below $R$. Finish by removing descents to identity. None can involve a fixed boundary site since labels stay on their original sides of that site. Reverse the sequence to obtain the outward trip, then retrace it. The only possible nonzero projected answer is at the peak, where the final swap at $h$ reads exactly the prescribed window. No temporary suppression of records has been used.

Concatenate the excursions. Supply the other coordinates by their [earlier pivot trips](campaign56_walls.md). Lower-radius pivots and intermediate steps project to zero. At level $R$ each pivot for another orbit also has zero projection by triangularity. This gives the full complementary lattice, so the index-two conclusion on the projection holds for the entire signed record. The original gate bound forces at least $m-3$ residues for full rational rank. All words just constructed use only $2,\ldots,m-2$ modulo $m$. A unit pivot in the family repairs the defect, and any repair from home must first reach radius $R$. This proves both repair prices.

| Pairs $m$ | $d$ | Different signed rows through $R+1$, up to sign | Doubled units | Genuine pairs | Closed movements in exhibited projected basis |
|---:|---:|---:|---:|---:|---:|
| 10 | 1 | 2 | 1 | 0 | 36 |
| 12 | 3 | 5 | 1 | 1 | 174 |
| 14 | 5 | 8 | 2 | 1 | 410 |
| 16 | 8 | 12 | 2 | 2 | 880 |
| 18 | 12 | 23 | 3 | 8 | 1,698 |
| 20 | 16 | 28 | 3 | 9 | 2,842 |
| 22 | 21 | 40 | 4 | 15 | 4,566 |
| 24 | 27 | 53 | 4 | 22 | 7,064 |

For the first two radius layers the verifier enumerates nearer choices at every orientation and all single affordable endpoint reversals at centre zero, retaining all cancellations before identifying signs. Every visible mask is covered after moving a minimizing centre there. For each physical peak the verifier independently multiplies the original chord factors over the whole orbit. The finite solutions use just $d$ nonzero projected readings.

## Odd control

For odd $m$ the final adjacent diagram has two translates. Their only common transversals are the two alternating selections. Their contributions cancel there. Thus every reading on this single coordinate is zero or a unit at **any** cap. There is no analogous nonzero even coefficient on that projection. Writing $B=(m-1)^2/4$, its least closed service costs $2B$ by radius and retracing. With one erased date at most one answer is possible on a closed trip of that length, since only the midpoint can reach $B$. Two more movements are necessary by parity and sufficient by undoing and repeating the final outward step. This also separates the cost of visiting a new date from that of buying another reading at the old one.
