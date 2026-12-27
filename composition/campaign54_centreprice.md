# Campaign LIV · Universal prices for a private centre

[One-letter experiment](campaign54_shells.md) · [Registered extensions](fiftyfour/compression_plan.md#what-if-eligibility-depends-on-the-private-centre-too) · [Calculation](fiftyfour/centreprice.py) · [Proof objects](../artifacts/campaign54/centreprice.json) · [Graph routines](fiftyfour/_angular.py)

**On the same 32-site square, the price of advance information depends on exactly how future eligibility may change.** Measured in advance symbols the following six minima are exact. Each also holds if one asks only to match the *binary width* of the public forward list. The stronger requirement to attain the optimum conditioned on each individual advance symbol gives the same table.

| Previous centre and next label | Common multiplicities | A centre interval per copy | An arbitrary centre subset per copy |
| --- | ---: | ---: | ---: |
| Any jump | 8 | 9 | 12 |
| Nondecreasing labels | 4 | 5 | 6 |

For instance a public weight at a destination may count its possible completions after a distance transcript. After a jump that count is shared by every eligible centre. Inside an ordered tuple, the *previous* label also enters the numerical width test, so it can exclude some of those completions. For a fixed suffix of positive value $v$ and a fixed correction $e$, the condition $0\le p_i v+e<2^B$ on an increasing public table $p_i$ gives an interval of centre indices. Intersecting with the ordering condition still gives an interval. This explains the second column. The table concerns **all** such abstract eligibility systems, a larger class than the [finite public dictionary](campaign54_bytebook.md).

## Contract and graph

Use labels 1 through 32 and distance in the maximum-coordinate metric. The receiver knows the previous label $i$. One advance message $h(i)$ partitions the centres independently of the radius, weights and eligibility. Both parties know the part $H$, the radius $r$, the public copy lists and where each copy is allowed. Only the sender starts with the actual destination and copy index. Require exact recovery of that copy. Charge the advance alphabet separately. Matching a forward budget with a reverse message can cost more in total.

At radius $r$ write $P_i$ for the destinations allowed from $i$ by geometry and the order contract. There are finitely many distinct copies per destination. Every copy is public at all its geometric centres in column one, restricted to an interval in column two, or restricted to any subset in column three. Write $F_i$ for the resulting list. The public forward budget for that instance is $q=\max_i|F_i|$ or, conditionally, $q_H=\max_{i\in H}|F_i|$. Empty lists need no answer. At radius zero the previous label determines the destination. Each centre can reuse its list ranks independently since the destination is then also known to the sender.

For fixed radius, lists and part, make two copies conflict if they can occur together in at least one $F_i$ in that part. A forward table is precisely a proper colouring of this graph. The lower bounds below use the **largest global** public budget. The constructions attain the **conditional** budget. They thus prove both assertions at once. The proof objects give the actual parts and the order, parent map or bipartition at each of the five positive radii.

## Common multiplicities

For a destination $j$ put $D_j=\{i:j\in P_i\}$. In the graph on destinations put an edge when $D_j\cap D_k\cap H$ is nonempty. Every copy of a destination needs a different colour, and adjacent destinations need disjoint palettes.

**Necessary test.** If the graph has a clique $C$ lying in no single $P_i$ on the whole board, place one copy at each of its vertices and none elsewhere. At most $|C|-1$ colours would be public, yet $|C|$ are necessary. This also witnesses a width failure after scaling. Take $m=\lfloor 2^a/(|C|-1)\rfloor$ copies of each for $2^a>|C|(|C|-1)$. Now the public budget is at most $2^a$ and the clique needs more. A clique missing on a part can acquire a common row when the part grows. Using the full board for this test makes the obstruction persist under enlargement.

**Unrestricted lower bound.** First take triples of destinations of empty common intersection. Choose a centre from each of their three pair intersections. Those three centres cannot share an advance symbol. There are 3,321 different forbidden triples of centres. Enumerate subsets avoiding them by adjoining centres in increasing order and deleting the remaining choices which finish a forbidden triple. Then check every maximal clique on each surviving group. The second test is essential.

| Group size | 1 | 2 | 3 | 4 | 5 | 6 | Larger |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Survive all forbidden triples | 32 | 496 | 1,639 | 1,188 | 208 | 1 | 0 |
| Survive all missing cliques | 32 | 496 | 1,232 | 490 | 29 | 0 | 0 |

For example, centres $\{1,4,13,17\}$ pass the triple test. At radius 2 their destination clique $\{1,4,11,15,19\}$ has no common public row. Of the 29 five-centre groups, 29 pairs and three triples are disjoint, and no four are. Seven parts cover at most $3\cdot5+4\cdot4=31$ centres. An alternative short check gives centre 2 weight two, centres $17,19,24,26$ weight zero and everyone else weight one. The total is 29, and every surviving part weighs at most four.

**Ordered lower bound.** Already on centres $\{1,2,3,4,6,7,8,10,11,12,15\}$ there are 94 triple exclusions and no three-colouring. The [branch check](fiftyfour/_angular.py) assigns the next centre every available colour in turn. It may add at most one previously unused colour since permuting their names preserves feasibility. Reject a branch exactly when an exclusion becomes monochromatic. The layer counts before rejection are $1,1,2,4,9,15,21,19,16,7,2$, with no complete assignment.

**Sufficiency.** The eight and four partitions in the archive have the following property. At each radius, delete destinations in the given order. At deletion, the destination together with all its remaining neighbours is contained in the recorded geometric list of a centre in that same part. Colour in reverse deletion order, giving that destination as many unused names as it has copies. The names already forbidden there together with the required ones number at most $q_H$. This is an elimination proof for **every** choice of weights.

**Linear control.** Take parities of the five address digits of $i-1$, allowing affine constants. The answer for the first column now costs **four bits** across a jump and **three bits** inside an ordered word, one bit more in both cases. Lower ranks can be refined to the tested rank. For three and two linearly independent parities respectively the calculation enumerates all 155 possible kernels each, identifying bases with the same kernel. Every one makes at least one forbidden centre triple monochromatic. Constants merely permute the classes. The four or three lowest digits respectively give classes admitting the same elimination proof. This compares a specified binary reader with an unrestricted advance function. It does not assign a tensor conversion cost to an arbitrary Boolean implementation.

## Interval eligibility

For $i<j<k$ suppose $P_i\cap P_j$ and $P_j\cap P_k$ are nonempty and $(P_i\cap P_k)\setminus P_j$ is nonempty. Choose a destination from each set and use a separate copy even if two choices coincide. Allow them respectively on $[i,j]$, $[j,k]$, $[i,k]$. The first two intervals meet only at $j$, where the third copy is geometrically impossible. Every public list has size at most two, yet all three copies conflict in any part containing $i,j,k$.

Across jumps there are 4,216 such centre exclusions. Give unit mass to all centres except $17,19,21,22,26,30,31$. Every allowed group has mass at most three. The 25 units need at least nine parts. With order there are 524 exclusions. Give centres 1 through 15 masses
$$
             (2,1,2,2,1,2,1,1,2,1,2,2,0,1,1)
$$
and everyone else zero. Every allowed group has mass at most five, so 21 units require five parts. The checks use just the positive support of each mass assignment and enumerate 462 and 209 allowed subsets respectively, including the empty set.

For the matching upper bounds use the nine and five partitions in the archive. For each radius and part make a graph on its centres by joining consecutive members of each sorted list $D_j\cap H$. The union of these edges is a **forest** in every case. The indices on which any copy is present form one connected path in this forest, since the eligibility interval takes consecutive members of its destination list.

Root the forest and assign names to copies in order of increasing depth of their highest node. The highest node of a connected set is unique. Any earlier set intersecting the current one contains the current highest node, since both highest nodes are ancestors of their common point. All conflicting earlier names are therefore charged to the public list at a single centre, where there is room for the new copy. Ties in depth may be resolved arbitrarily. This proves the universal conditional bound.

## Arbitrary eligibility

Now join two centres in a part whenever a common geometric destination exists. At a fixed radius **bipartiteness of this graph is necessary and sufficient** for matching the public budget for all subsets.

If there is an odd cycle, make one copy per edge, selecting a destination shared by its endpoints and allowing it only there. No list has size greater than two. The copies along the cycle cannot be coloured with two names.

Conversely, in a bipartite graph each copy can be present at most twice in the part, since three centres sharing it form a triangle. Treat the copy as an edge, using a distinct dummy endpoint of opposite colour for each singleton. Omit absent copies. The resulting bipartite multigraph has maximum degree $q_H$. Complete it to a $q_H$-regular graph by equalizing side sizes with new vertices and pairing degree deficits. For a subset of one side with $a$ vertices, its $q_H a$ incident edges require at least $a$ neighbours. A perfect matching follows by the augmenting path argument. Otherwise from an unmatched left vertex follow alternating paths and reach only matched right vertices, all matched back into the reached left set. That would give fewer neighbours than reached left vertices. Remove a perfect matching, repeat at the lower degree and use one name per matching. The restriction colours the original copies.

At radius two across jumps, 23 centres have pairwise shared destinations. Take the first 25 except 5 and 7. Each part can contain at most two of them, so twelve are necessary. With order, checking only triangles on the first 26 centres except 17 and 22 gives 940 exclusions with no five-colouring. The archive supplies twelve and six partitions with the actual two sides checked for each radius. These constructions need no promise of equal counts at different centres.

The interval argument used only a sufficient forest condition. A cycle in that *consecutive-pair* graph alone would not prove failure. Likewise the missing-clique tests for common counts are used only for lower bounds. The separate positive constructions are what close the two gaps.
