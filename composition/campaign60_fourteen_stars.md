# Overlapping fifteen-point neighbourhoods by an exterior product

[Main table](campaign60_fourteen.md#what-the-actual-tables-serve) · [Literal labels](sixty/fourteen_faces.py) · [Matching and cuts](sixty/fourteen_seats.cpp) · [Alignment checks](sixty/fourteen_bounds.py)

The physical labels are corners of the fourteen-cube. The odd centres are binary words of length **fifteen**, on the other side of a one-bit erasure. In each design the selected odd centres have their full fifteen neighbours placed inside actual four-faces. All other odd centres are subsequently priced at their actual hulls. Counts below use the original 256 seats per odd word.

## Two classes on the same addresses

Index positions by the nonzero four-bit integers $1,\ldots,15$. Write $\sigma(y)$ for the XOR of all occupied positions. Use the 1,024 primary odd centres $P$ with $\sigma=0$. Within this class distinct words have distance at least four, since changing two positions always changes the syndrome. Their neighbourhoods are disjoint. The same holds for the 1,024 possible secondary centres $R$ with $\sigma=1$. Both sizes follow by five independent equations, using positions $1,2,3,4,8$ for parity and the four syndrome bits.

A secondary centre $y$ meets exactly seven primary centres. Pair positions $2j,2j+1$ for $j=1,\ldots,7$. Toggling any one pair takes $y$ to a primary centre, with precisely the two corresponding neighbours shared. The neighbour reached by flipping position 1 lies outside every primary neighbourhood. It needs one more physical corner. This is the point at which a supply of disjoint leaves alone ceases to settle the construction.

For every word retain the singleton bit and seven pair parities as its group. Within a group write $z_j$ for the bit at $2j$ and define over the binary field

$$
 s=\sum_j z_j j,\qquad
 q(u)=(u_1u_2,u_1u_3,u_2u_3),\qquad
 h=\sum_j z_j q(j)+q(s).
$$

Three-bit indices use the least significant bit first. For a fixed group and chosen class, $(s,h)$ names all 64 centres bijectively. Indeed the parity of $z$ is fixed by the low bit of $\sigma$. The seven functions $1,u_i,u_i u_j$ for $i<j$ form a basis on the seven nonzero inputs. A relation would be a degree-at-most-two polynomial supported only at zero, whereas the indicator of zero has degree three. The group must have odd parity, and the top three bits of $\sigma$ impose three independent equations on the pair parities. Thus there are sixteen groups.

Let $v$ be the primary index when the secondary index is $s$. They meet for $v\ne s$, by toggling pair $j=s+v$. The corrected moment at the primary end is

$$
          h'=h+q(s)+q(v)+q(s+v)=h+s\wedge v .
$$

This formula simultaneously determines all seven neighbours from one label. Retaining only the parity of $z$ or only $s$ loses the three pairwise terms.

## Disjoint and overlapping choices

The axes in the following constructions are literal physical axes. A binary tree chooses one available coordinate at each internal node and partitions by its two values. In the [generator](sixty/fourteen_faces.py) start at state 1, apply the three 32-bit XOR shifts left 13, right 17, left 5 for each draw, and take the residue modulo the number of available indices in increasing order. Visit the zero branch first. The exact ordered assignments are deterministic.

**Primary centres only.** Assign the 1,024 primary neighbourhoods in increasing order to a partition by 1,024 four-faces. Any fifteen of the sixteen corners suffice. With ten fixed axes in common the opposite clients must all free the remaining four and number $3^{10}=59049$. Varying the test axes over the tree of depth ten instead gives 311,138 eligible requests. Matching fills every primary seat, attaining the [disjoint bound](campaign60_fourteen_bounds.md#disjointness-integrality-and-the-next-spectral-level).

**One additional index.** Use all 128 secondary centres with $s=0$. Their seven-primary lists are disjoint. For each primary index $v\ne0$ the secondary moment specifies exactly one matching primary moment. Add an eighth primary centre to each group of seven from the unused primary centres. Use one seven-dimensional physical block per group, with the blocks obtained by seven tree tests. Within a block choose four axes and split three times adaptively on these axes, obtaining eight primary four-faces. Give the secondary centre the four-face varying all four chosen axes, with the other three fixed at zero. It meets each primary four-face in one edge. The first seven edges serve the shared pairs. On the eighth put the secondary's remaining neighbour at the missing corner of that primary face. All 294,912 seats now fill.

## Two indices and a physical intervention

Use $s=0,1$. Within each group, two secondary centres from different indices can share primary partners only in pairs. More explicitly, on the seven $z$ coordinates they differ by a pair $j,k$ with $j+k=1$. There are three pairwise disjoint choices, $2,3$ or $4,5$ or $6,7$. Toggling them makes three independent directions on the secondary centres, giving 32 ordinary three-cubes across all groups. Each edge has two associated primary centres, one reached by each single toggle. Each vertex has one more private primary reached by toggling coordinate 1 of $z$. This accounts for $12\cdot2+8=32$ primaries per cube.

Allocate one physical nine-face to each cube by five preliminary binary tests. Its coordinates consist of three vertex bits $u$, four further bits $b$, and two more bits $a$. A secondary at vertex $u$ uses all four $b$ bits, with $a$ held fixed. Tile the $b$-cube by the square $0,1,2,3$ and six edges. Associate two edges to each vertex direction.

* A private primary uses the square and both $a$ bits at the specified $u$. Its intersection with the secondary has four positions. Two carry the common pair, one carries the secondary's extra point in the primary hole, and the fourth is missing from the secondary.
* For a cube edge in direction $j$, the two other primaries use respectively its two assigned $b$-edges, the variable vertex coordinate $u_j$, and both $a$ bits. Each has two common points with each endpoint and none with any other secondary. This partitions the whole block into primary four-faces.

In the first trial fix $a=0$ at the secondaries and take the consecutive pairs from 4 through 15 in the $b$-cube. Next keep $a=0$ but change the pairs to

$$
    (4,5),\ (6,14),\ (7,15),\ (8,10),\ (9,11),\ (12,13).
$$

Finally let the two $a$ bits repeat the first two vertex bits at the secondaries. For the **second** edge in each direction the primary now fixes those vertex values by the copies whenever available. This still gives a partition. For each of the six possible edge positions all four assignments to the chosen two tests are used. At the secondary addresses the two readings agree, so the incidences and costs in swaps are unchanged.

The selected words in these three trials have identical numbers of neighbours and contacts. Yet their exact matched loads are **291,921, 315,106 and 327,680**. The first arrangement even does worse than the smaller 1,152-address installation. The last fills every selected seat. Copying a coordinate value on a subfamily changes which faces of the larger cube a request can contain.

## Three indices at once

Use $s=0,1,2$. Assign one physical ten-face to each of the sixteen groups by four preliminary binary tests. The ten coordinates are six high bits and four slot bits. For each $v=0,\ldots,7$ in order use one of the following slot edges.

$$
 (0,1), (2,3), (4,6), (5,13), (7,15), (8,12), (9,11), (10,14).
$$

They partition the slot cube. A primary centre of index $v$ takes its edge and fixes three of the six high bits. A secondary fixes all six high bits and varies all four slot bits. The common edge is then available exactly when the selected high tests agree.

For two-bit vectors write $[a,b]=a_1b_2+a_2b_1$. Put $r=(1,1)$, write $h=(h_0,g)$ with $g$ two bits, and identify $s=0,1,2$ with vectors in the first two coordinates. Set the six high bits at the secondary to

$$
             U=g+s,\qquad
             L_w=h_0+[s,r]+[g,w+r]\quad(w=0,1,2,3).
$$

Here $U$ takes two bits. Any three $L$ values determine the affine function on two bits, hence recover $g$. Then $U$ recovers $s$ and one $L$ recovers $h_0$. Thus the 24 secondary faces in one group are disjoint.

For a primary index $v$ with third bit one, put $w$ equal to its first two bits. The required primary moment is $(h_0+[s,w],g+s)$. Fix $U$ and $L_w$. Indeed

$$
        L_w=h_0+[s,w]+[U,w+r].
$$

For a primary index with third bit zero the required moment is $(h_0+[s,v],g)$. Fix any three $L$ bits. The discrepancy between the intercept read from them and the required first bit is $[s,v+r]$. It vanishes when $v=r$. Otherwise the two allowed $s$ distinct from $v$ differ by exactly $v+r$, so the discrepancy is known and constant. In the code the three chosen tests start at $v$ cyclically. For every $v$ all eight settings of its tests occur once among the primaries. This proves the primary partition and the seven required contacts.

The slot edge $v=s$ is still unused at that secondary. One of its two endpoints serves the extra point, the other is omitted. For fixed $s$ the eight choices of $h$ give eight distinct readings even on this unused edge, by the three affine evaluations. Thus no primary loses two corners to these extra positions. The [full permutation check](sixty/fourteen_faces.py) places every common pair, then every singleton, then all remaining neighbours and finally the leftover labels. It recomputes **all** hulls from the actual words. The construction gives 1,408 tight words with 340,357 distinct eligible requests, all matched. The remaining 14,976 words add no eligible request.

## A fourth full index is impossible in this layout

The following obstruction allows *arbitrary* binary functions for the six high readings. Keep eight distinct primary slot edges, with a fixed set of three high tests per primary index. The test outcomes may be arbitrarily renamed. Require the seven common pairs for every secondary of each chosen index. At most three full indices can be chosen.

Here is a finite proof. Select any four indices $S$. The physical high bits are functions on the 32 secondary labels $(s,h)$ with $s\in S$. For each primary index $v$, on the domain $s\ne v$ its three bits must distinguish the eight values $h+s\wedge v$. Each value has only one three-bit outcome, since there are eight values and eight outcomes. Thus each used bit is constant within each such class, and nonconstant on the domain.

Call an index outside $S$ exterior. If two exterior indices use a common bit, it must be constant on the components obtained by joining every pair demanding equality at either index. Include additional indices in this test by adding their equality edges on their own domains. The [component verifier](sixty/fourteen_bounds.py) checks all 70 selections. For each index it starts from the eight explicit classes above. Merging all intersecting components at each step implements transitive closure exactly.

* **Fourteen affine planes.** All exterior pairs yield the same four-component partition. Therefore every exterior index needs one dedicated bit unused by the other exterior indices. The four exterior triples together need four such bits plus the remaining two positions, both shared. Adding any interior index to an exterior pair gives a single component. Adding two distinct interior indices to one exterior index does likewise. The two shared bits cannot be used inside, and each dedicated bit can serve at most one interior index. Four bits cannot provide twelve uses.
* **Fifty-six independent quartets.** Every exterior pair gives just two components. It can share at most one bit since two such bits would agree up to complementation. The four exterior triples make twelve uses of six positions. The sum of the numbers of pairs using each position is at least six by equalizing the use counts, with equality only at two uses apiece. There are only six pairs, so every pair shares exactly one position. All six bits are now prescribed up to complement and order by the two-component partitions. For each interior index and each of its eight demanded classes the verifier takes the positions constant on that class. It tests every triple of them for separation from the other seven classes. None succeeds. Complementation and order do not affect this test.

In the first case, to see why both shared positions are compulsory, even two dedicated bits on a single exterior triple would require at least five dedicated positions overall. With just one remaining shared position, four triples could then receive at most nine uses. The same count excludes yet more dedicated positions.

This excludes a fourth full index in the six-bit layout. A different division of the physical axes, partial indices and tests chosen separately for each primary centre remain open.
