# Campaign LV · Balanced cuts on a public board

[Scope](campaign55_plan.md) · [LIV integral basis](campaign54_shellbasis.md)

## Before the construction search

I predict three writes still force 32 reads at $(R,r)=(12,4)$ but four suffice for 17. Start from the [radius-six colouring](fiftyfour/_ringtables.json), using edges of a path from 0 to 32. Seek an assignment of opposite-parity edges on 33 vertices, testing each receiver for cuts with endpoints 0 and 32 separated and even-minus-odd count zero or one on the side containing 0. The proposed sender column for oriented even and odd endpoints $i,j$ is $e_i+e_j-e_0-e_{32}$. Use every ordered centre and erasure, counting all surviving coordinates in the actual inverse. This is a feasibility question with an exact one-list lower bound. No claim about performance of a search order will be based on the successful assignment.
## Result

**Four writes suffice and are necessary.** On the radius-12 board at jump four, with dimension 33 and one known loss, every coefficient of every allowed integer superposition can be recovered in at most **17 reads**. The same sender works on the unbounded spiral. The result holds on every board of radius at least four. These are simultaneous linear readbacks on the legal lists. No limit on colourings, compression ratio or time to look up an address follows.

With at most three writes the exact worst cost is still **32**. In fact for a largest list of size $k$ at dimension $k+1$, every $k$-row minor is a unit. Modulo two the unique dependence on the rows therefore uses every row. Each column has positive even binary weight, hence weight two with at most three integer writes. The resulting graph on $k+1$ vertices is a tree by independence. Erase a leaf. Its incident coefficient needs all $k$ other vertices by the unique binary inverse. This is the [LIV obstruction](campaign54_shellbasis.md#the-cost-of-reading-one-answer-after-one-loss) with one more write allowed. The old two-write sender attains it. With arbitrary writes the one-list lower bound is 17. After signing the rows to make their dependence the sum, any nonconstant reading loses at worst the least frequent of its values when the erased coordinate is subtracted. One such value occurs at most 16 times. All 32 destinations of the shell of the origin are later, so this lower bound applies here.

## The common sender

Keep the signs of $x,y$, the identity of the greater absolute coordinate and the two integers
$$
     u=\min(|x|,|y|),\qquad d=\big||x|-|y|\big|.
$$
Replace both integers independently by $F(t)$, equal to $t$ below seven and $7+((t-7)\bmod 9)$ thereafter, then reconstruct the signed coordinates. The [table](fiftyfive/_shellcuts.json) is indexed by the resulting fixed points of the fold in ordinary spiral order. Concatenate its strings and read one pair of base-36 digits per point. Those are two vertex indices $i,j$ between zero and 32. One is even and the other odd. Send
$$
                       e_i+e_j-e_0-e_{32}.
$$
Every column sums to zero. Of 1,921 keys, 129 write two coordinates and the rest four. The table uses 88 distinct edges. To find it we first assigned the [inner radius-six colours](fiftyfour/_ringtables.json) to a permutation of the successive edges of a 32-step path. In spiral order on the other keys we tried more path edges, then chords of increasing odd length, keeping the cut test below on every partially filled list. The proof uses the resulting table independently of the search.

## Why the cut test works

For a desired edge delete it and choose a union $S$ of the remaining components such that

* $0\in S$, $32\notin S$ and exactly one desired endpoint lies in $S$,
* the number of even vertices minus the number of odd vertices in $S$ is zero or one.

To find it, fix one orientation of the desired crossing, force the four indicated memberships, and add free components by a subset-sum calculation on their signed counts. Both orientations are tried. Toggle membership on every odd vertex. The resulting indicator $h$ has weight 16 or 17. On a column with even endpoint $v$ and odd endpoint $w$,
$$
            h_v+h_w-h_0-h_{32}=1_S(v)-1_S(w).
$$
Thus the indicator or its negative recovers precisely the desired coefficient. At an erased vertex $t$ subtract $h_t$ from every entry of $h$. This preserves the reading and uses the original support or its complement, both of size at most 17. The two fixed subtractions in the sender turn a balanced cut constraint into a sparse integer column. In reverse, reduction of any three-write solution modulo two reinstates the tree obstruction. This explains the sharp change at the fourth write.

## Checking all centres

If a centre has $u\ge20$, decrease both magnitudes by nine. Every position on its shell keeps its signs, comparisons of magnitudes, relative ring number and earlier-or-later status, including ties on the seam. Every smaller magnitude after this operation is at least seven. The keys therefore agree with the original keys. Repeat until $u\le19$. Next, if $d\ge24$, decrease just the greater magnitude by nine. Every point on the shell remains on the same dominant side. Its gap after the decrease is at least $24-9-8=7$, and the centre precedes the same members. Repeat until $d\le23$. Thus centres through radius $19+23=42$ suffice, allowing the entire shell outside that box. Any finite board drops only destinations, so its reader may use the same cuts.

[Replay](fiftyfive/shellcuts.py) checks 2,930 distinct edge lists on the spiral, with 50,538 coefficient requests. All **1,667,754** single-loss rows multiply to the appropriate coordinate vectors, including their zero cells. The [separate check at radius 12](../artifacts/campaign55/shellcuts.json) covers all 621 nonempty lists and 7,728 requests. It charges 16 reads on 131,376 loss cases and 17 on 123,648. [Tests](../test_composition55_shellcuts.py) walk the original spiral by steps and remove erased coordinates explicitly. The sender knows the public jump throughout. The result supplies no such information to the sender on a hidden suffix menu.
