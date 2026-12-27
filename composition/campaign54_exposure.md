# Campaign LIV · When a height-one lift needs a change of order

[Grouping and projection](campaign54_projection.md) · [All-size lift](campaign54_starlifts.md) · [Four-block counts](campaign54_starcounts.md) · [Previous height model](campaign54_height.md) · [Eleven-move route](../artifacts/campaign54/ordertrace.json)

Fix four blocks with a genuine deletion of bit 00 in the first block. The eight grouped orbits of the [binary theorem](campaign54_projection.md) give 160,272 unordered lists of thirteen products. Specify **each** binary factor, and lift to the integers. Height is the largest absolute coefficient of any of the three factors, over all terms. For paths take the maximum over every visited list, endpoints included.

| Minimum endpoint height | Minimum path height | Minimum common-first height | Lists |
|---:|---:|---:|---:|
| 1 | 1 | 1 | 130,356 |
| 1 | 1 | 2 | 8,460 |
| 2 | 2 | 2 | 21,456 |

The same conclusions hold with physical axes relabelled for another single corner. For an endpoint no operation model is imposed. Path minima start at the corresponding one of the eight [archived signed representatives](../artifacts/campaign54/blockexposure.json). Signed permutations of the intact blocks, permutations of the products and sign transfers between factors are free. The allowed paid operations are as in the [earlier height calculation](campaign54_height.md).

* A common operation adds or subtracts one intact coordinate from another for both output bits with the inverse dual change for input. The edited block stays fixed.
* A local operation adds or subtracts one product column from another on the output side within an equal signed short group, using the inverse dual change on the input side.

With common operations first there is no further common move after the first local move. The unrestricted path can alternate. All these moves preserve the **integer tensor**, including every prescribed zero. Different choices of starting representative can change path prices.

## A sign test independent of the moves

The [integer example with distinct labels](campaign54_veronese.md#coefficient-height-and-exposing-a-unit-product) needs height two in its orbit after exposing a unit. Its particular reduction nevertheless has a height-one lift. In [the new lift](../artifacts/campaign54/exposure.json) there are ten rational short labels instead of thirteen. The rational commutant is still scalar. This changes the actual rational scheme.

For any height-one lift, binary zeros must be zero and binary ones must have signs. Fix the two free signs per term. At each tensor cell the number of negative summands must be half the number of contributors rounded down, since the target is zero or one and parity already holds. Modulo two these equations are linear in the signs of individual entries. An inconsistency gives a list of cells with all variables paired but odd total right side. Otherwise check the exact counts, varying the remaining signs. Only cells with at least three contributors need further tests. In an even-size cell complementing all summands preserves the count condition. The [solver](fiftyfour/_heights.py) projects the free directions onto these sign readings and enumerates the distinct images. Every accepted signing is multiplied out again.

There are 28 common binary frames up to the six permutations of the three intact blocks in each orbit. Their action is free by [the stabilizer count](campaign54_starcounts.md). In each representative grouping the nontrivial local choices are the three unordered decompositions of a binary rank-two matrix. The [unrestricted sign test](fiftyfour/exposure.py) treats all 26,712 lists modulo intact permutations. In this population every consistent parity test has an exact signing. This last assertion is a finite result.

| Spare | Link | All height-one endpoints | Parity obstruction | Height one with common changes first |
|---:|:---:|---:|---:|---:|
| 6 | none | 12,474 | 1,134 | 12,474 |
| 7 | none | 4,374 | 162 | 4,374 |
| 9 | none | 1,458 | 54 | 1,458 |
| 11 | none | 4,374 | 162 | 4,374 |
| 11 | $q$ | 4,266 | 270 | 4,266 |
| 13 | none | 4,374 | 162 | 4,374 |
| 13 | $p$ | 4,266 | 270 | 4,266 |
| 14 | none | 103,230 | 19,242 | 94,770 |

## A constructive upper bound and two failed restrictions

Start with the adapted signed pair bases of [the lifting construction](campaign54_starlifts.md#keeping-the-prescribed-units). A common integer basis $X$ on the three intact blocks acts on the two long matrices by $W X$ and $N X^{-\top}$ there. A local basis $U$ on two output columns acts with $U^{-\top}$ on the corresponding input columns. These actions commute on the arrays, although an intermediate height constraint can distinguish the order.

In [the first calculation](fiftyfour/twoheight.py) take ternary unimodular $X$ and the identity or one signed local addition per group. Restricting the intermediate product height to one missed some lists even when the final height allowance was two. Allowing height two through the common step reaches all lists as endpoints, before checking the common route. At height one this ternary restriction still misses 270 endpoints in the linked 13 case and 8,460 with repeated 14.

The [next graph](fiftyfour/blockexposure.py) allows either $X$ **or** its inverse to be ternary. Normalize by column signs and permutations. There are 193 such common vertices, with 594 undirected unit moves. Keep at each vertex the choices of local basis that meet the height cap there. Two common vertices permit a move between their local components if each label can keep at least one common basis at the two ends. This is sufficient because different groups can move independently at a fixed common basis.

At cap two, changing the common frame first, then making the local changes, reaches **every** list. At cap one the 270 previously missed linked 13 endpoints all return. The apparent loss was from bounding a basis instead of bounding the products. With repeated label 14 this graph reaches 96,102 of the 103,230 possible height-one endpoints by interleaving. The remaining 7,128 require a wider test.

## Complete height-one search for the repeated label

Start at the indicated representative with both full labels 14. The [unrestricted search](fiftyfour/orderpeak.py) puts **no a priori bound** on the basis entries.

At each proposed common frame, consider the two output columns $W$ and two input columns $N$ of an equal group before any local change. Choose two independent rows of $W$. Their values on a column of $U$ must be a nonzero ternary pair, leaving just four possibilities up to sign. Invert the two rows exactly and retain every integral possibility passing all the output rows. Try every pair of columns of determinant $\pm1$ and check $N U^{-\top}$ in full. The singleton has no local change. This gives all local frames up to signs and permutations. Connect these frames by every legal signed unit addition. At the common level visit all neighbors, computing their admissible local components by the same test. The overlap condition above gives exact reachability. Normalizing signs and column order loses no moves because both signs and every ordered pair are tried.

This exhausts the starting component by queue closure. Of 609 common bases examined, 99 occur. There are 291 edges after contracting local components and 126,443 vertices before contraction. The largest common entry encountered is two and the largest local entry three. Project each reachable vertex to the sorted binary columns of the common basis and the six local bases. These identify individual lists up to intact permutations. The grouping determines the common reduction by its trivial stabilizer and each local reduction is then unique up to column order.

For the common-first calculation visit only common changes with identity local bases, then take the local component of identity. This proves the upper **and** lower count of 94,770 at height one. With interleaving the full 103,230 are attained. Together with the sign obstructions and cap-two paths this proves the first table.

## The price of limiting the number of phases

The [expanded graph](fiftyfour/ordertrace.py) counts 180,555 common and 838,932 local edges. It rechecks common-first reachability and allows an arbitrary number of moves of one kind in each phase. Counts below include the six intact permutations and allow an empty phase.

| First phase | One phase | Two | Three | Four |
|---|---:|---:|---:|---:|
| Common | 162 | 94,770 | 100,926 | 103,230 |
| Local | 4,374 | 96,150 | 103,230 | 103,230 |

Thus 7,080 lists require at least three phases even when allowed to choose which comes first. The order local, common, local suffices for every height-one endpoint in this orbit. Constraining **both** bases and their inverses to height one throughout reaches 95,418. A basis cap of two suffices for all while keeping the products at height one. The visited threes are dispensable.

With one unit per addition, ignoring the free normalizations, the largest shortest distance is eleven. Exactly 780 lists have that distance. The [stored example](../artifacts/campaign54/ordertrace.json) requires at least three phases and eleven moves and attains both simultaneously. It starts with two intact moves, uses local groups $2,4,12,10,10,15,15,14$ in that order, and finishes with an intact move. Each record gives the group or intact axis, the receiving column, the giving column and the sign. Normalize the resulting columns to first nonzero entry positive and increasing binary mask before the next record. The checker rebuilds every intermediate signed list and verifies all 256 entries. The counts apply to the stated moves and starting list. They do not bound paths that can replace the full short-label profile.
