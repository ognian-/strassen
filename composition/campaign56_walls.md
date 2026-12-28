# Exactly how many different gates must the journey touch?

[Journey forecast](fiftysix/itinerary.md) · [LV basis](campaign55_oddmotion.md) · [Line computation](campaign56_itinerary.md) · [Constructive check](fiftysix/walls.py) · [Pivots](../artifacts/campaign56/walls.json) · [Tests](../test_composition56_walls.py)

On $2m$ sites a gate is the residue of an adjacent swap index modulo $m$. Count a touch even if the reading is zero. At full rank, for every admissible cap including the very first one, the minimum number of gates touched on **one continuous journey** is
\[
  \begin{cases}
  m-2 & m\ge3\text{ odd},\\
  m-3 & m\ge8\text{ even},\\
  2 & m=6,\\
  0 & m=4 .
  \end{cases}
\]
The bounds hold for rational recovery and are attained integrally, even with a compulsory return. In fact the upper bounds serve all smaller caps by deleting trips. The number of gates carrying a *nonzero* answer can be smaller. Counting only those loses a simple growing obstruction to short travel.

## Two immovable arcs

Color the original labels according to membership in any acquired half-window. At the start the two halves are monochromatic and opposite. Track the movement of labels through a fixed set of allowed gates. For a window with boundary residue $j$, let $k$ be the length of the maximal cyclic run of allowed residues containing $j$, zero if forbidden. Assume at least one forbidden residue. The run controls two components of $k+1$ sites around the two boundaries. Any remaining component lies in just one half. Hence two antipodal arcs of **$m-k-1$ consecutive original labels** retain opposite constant colors. This statement concerns the membership of labels at the end of the walk. It follows by tracing the fixed final window backwards through the allowed edges, even if the cut requested at earlier dates was different.

A nonzero reading of an orbit column must be a transversal of at least one diagram in the orbit. Thus an adjacent chord inside either arc excludes that diagram. The test is invariant under rotation and reflection.

* For odd $m$ the adjacent matching is active. If both arcs have length at least two, their starts have opposite parities. One of the initial pairs is a chord. Thus $k\ge m-2$.
* For even $m\ge8$ use adjacent pairs on the first $2m-8$ sites, followed by a block on eight sites with local chords $07,12,36,45$. The unique chord of length seven fixes the block under any symmetry. Its reflection fails on the length-three chord, so the orbit is active. The first $m$ sites are tiled by adjacent pairs. Each arc of three consecutive sites contains a pair starting at an even index. The antipodal pair starts with the same parity. One such start lies in $0,2,\ldots,m-2$, forcing a chord. Thus $k\ge m-3$.
* At six pairs a single gate permits just the two disjoint antipodal swaps. Either alone has zero reading by even parity. Together the two swapped boundaries still give just one complementary pair. Rank two needs two residues. The word $0,1,7$ attains them. At four pairs the odd sector is empty.

## A spare wall at every even size

For a matching $M$ put $F(c)=\sum_{ab\in M}|d(a,c)-d(b,c)|$ with circular distance. Maximizing $F$ minimizes LV's nearest-endpoint cost. Rotate a maximizing centre to $m$ and its antipode to 0. Select the nearer endpoint on each chord. This always includes $m$ and omits 0. Pack the selected labels on the left toward $m$ in order and do the same on the right. With $a,b$ selected labels on the two open sides, this costs
\[
    \sum_{x\ {\rm selected}} d(x,m)-T(a)-T(b),\qquad T(t)=t(t+1)/2.
\]
Since $a+b=m-1$ the subtracted term is at least $\lfloor m^2/4\rfloor$. The LV lower bound forces equality. The moves keep $0,m$ fixed and use only residues $1,\ldots,m-2$. Each prefix stays inside the cap, and reversing the word returns home.

For even $m$ the fully adjacent orbit is inactive. We can choose a maximizing $c$ and one of the two senses so that **neither** edge from $c$ and $c+m$ to its next site is a chord. To see this, suppose both senses are obstructed. Then $c,c+m$ each lie on an adjacent chord, in opposite senses. These chords contribute constant one apiece. All remaining endpoint distances are affine in the three consecutive arguments $c-1,c,c+1$ since the only corners occur at $c,c+m$ for those two central sites. Each absolute difference is convex there. Thus $2F(c)\le F(c-1)+F(c+1)$. If $c$ maximizes $F$, both neighbors also maximize. If every maximizer were obstructed, every site would maximize and every residue would carry an adjacent chord, forcing the fully adjacent matching. This contradiction proves the claim.

After orienting the chosen sense forward, site $m+1$ is selected and site 1 omitted. Indeed only $m$ is closer to $m$ than $m+1$, and only 0 more distant than 1. Ties on a chord are impossible by parity. Packing now fixes $0,1,m,m+1$ and uses only $2,\ldots,m-2$. All orbits share this same allowed set. Their pivot rows retain the LV triangularity and unit diagonal up to sign. Out-and-back concatenation gives the advertised single journey.

## A growing closed-route penalty

Let $d$ be the full rank and $g$ the stated minimum. Every touched residue must have a last update on returning home, scoring zero. Each such update is a different date. For even $m$ also count the blind first move, which cannot be the last touch of its residue because it moves a label across a cut that must be restored. Consequently the closed price is at least $d+g+\mathbf1_{2\mid m}$ at positive rank, rounded up to even. This grows beyond any fixed number of wasted moves. A residue whose every update is invisible still costs a last move. Applying the same argument to a quotient needs care because a compulsory blind prefix may overlap some last touches. The [itinerary bounds](campaign56_itinerary.md) use the surviving gates and separate the dates explicitly.
