# Campaign LV · Four-site exclusion replay

[Scope](campaign55_plan.md) · [LIV proof](campaign54_wires.md) · [Independent program](fiftyfive/wirecheck.py) · [New finite record](../artifacts/campaign55/wirecheck.json) · [Cross-checks](../test_composition55_wirecheck.py)

**The finite part of the $6$ by $9$ exclusion reproduces over the rationals.** We retained LIV's structural reductions and address representatives. The replay itself reads no previous artifacts or code. The tests compare the results afterwards. This is a second implementation of necessary conditions. It still shares LIV's case decomposition and the polynomial library. As an end-to-end control, contract the four separate maps of [the 44 example in LIV](campaign54_wires.md) by summing 256 outer products. All 44 diagonals and 1,892 zero cells agree. Changing one weight by one spoils four cells.

## A common elimination

Generate the 148 and 73 profiles by choosing the exceptional ranks first, then distributing sizes. The half conditions leave 20 profiles as before. On two marks retain the same two positive pairs, or the singleton together with an anchor. For all remaining columns use the following equations uniformly, including in the branches previously handled by rational-root checks.

Write the readings of groups $A,B$ at a pair $i,j$ as $(a,b),(d,e)$. Nonzero column weights must give average $(1,1)$, where “average” means linear combination. Both endpoints must agree across the groups or neither can. In the latter case the determinant must be nonzero. Any third reading $C$ therefore satisfies
$$
(e-d) C_i + (a-b) C_j -(ae-bd)=0.
$$
This remains necessary in the agreement case, when it says nothing. Carry exactly the **same** variables across all seven pairs. Use pair weights $(1+t,1-t)/2$ and crossing triple weights $(1,w/2,-w/2)$. With two independent pairs split off $s=\pm t$ before testing equality symbolically. With a singleton, test each crossing amplitude $\pm 2$ separately, since only these nonzero values can change equality with the singleton. In the unequal-mark branch use $(1+\epsilon t-w,w,1-\epsilon t)/2$ with $\epsilon=\pm1$ for the split triple.

Row-reduce monomial coefficient vectors using arbitrary-size integers and a cache keyed by the accumulated row space and next row. A singleton pivot equation forces a nonvanishing monomial to vanish. For the rest, adjoin $1-cg$ where $g$ is the product of required nonzero factors, including the class conditions just imposed. Check ideal membership of one, then of $t^2\pm4t-1$, then look for an elimination polynomial without rational roots. The second test works since the discriminant 20 is nonsquare.

| Case | Matchings before the third reading | Rejected by the unit ideal after row filtering | Remaining rejection |
|---|---:|---:|---|
| Two unequal marks, parallel | 0 | 0 | — |
| Unequal, skew, all 216 additional supports | 3,744 | 70,320 | 368 per quadratic sign |
| Equal, two positive parallel pairs, generic | 1,728 | 4,992 | — |
| Same, linked | 0 | 0 | — |
| Equal, positive skew pairs, generic | 79,008 | 144,912 | — |
| Same, linked with each sign | 3,744 per sign | 2,374 per sign | 40 per corresponding sign |

For the singleton branch test the second reading's agreement status against the singleton as well. The three anchors leave 768, zero and 240 unit-ideal rejections plus sixteen requiring $t^2+4=0$. All other lists failed earlier. The shared irrational quadratic in the two different branches illustrates the value of retaining coefficients through projection. A surviving solution to such necessary conditions over another field would still require an extension to all the sites.

## Three equal marks

For the two $W$ groups apply the same determinant equations on five disjoint edges outside the plane. Eight survive, listed by address. None extends to a sixth edge. Nor can the remaining two readings of the first group coincide, the alternative if their weights sum to zero. For the full 108 coset patterns recompute the two $S$ rows. Each edge fixed by them imposes affine conditions on all $W$ amplitudes. Keep all free coordinates and recheck each free edge on the fixed rows by solving linear systems, rejecting identically zero weights. Over an infinite field, finitely many proper hyperplanes cannot fill an affine space.

The counts at (marks, pairs) are 90 at $(3,3)$, 96 at $(4,1)$ and twelve at $(4,2)$. Neither $(3,4)$ nor $(4,3)$ survives. Only edges central on both $S$ readings occur at $(3,3)$. At four marks at least two $W$ magnitudes are forced to one. Each two-pair survivor permits just one potential triple on the known rows. The other five slots have relation rank four, exceeding two. Finally generate the binary-line partitions as exact covers, choosing each of the five negative members independently. Of 13,608 oriented choices 12,600 force nine zeros and 1,008 force ten. Even nine contradict the required support. These are precisely the terminal checks in [the LIV proof](campaign54_wires.md#finishing-the-rank-two-alternatives).
