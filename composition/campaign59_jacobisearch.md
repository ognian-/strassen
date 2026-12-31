# Which two names may be erased?

[Prediction](fiftynine/jacobisearch.md) · [LVIII Hall and lattice arguments](campaign58_movement.md#two-possible-deletions-and-the-cost-of-the-first-physical-step) · [Counter](fiftynine/jacobisearch.py) · [Results](../artifacts/campaign59/jacobisearch.json) · [Literal checks](../test_composition59_jacobisearch.py)

**On six sites with five named arrivals the three-hole observer has 3,300,371 states.** The count below is for every board size. On a different physical instance, double damage costs exactly four after freezing the wrong first move in every one of fourteen terminal orders. The shared issue is the pair of labels. Even knowing what each individually can do against anonymous partners can erase information about a particular pair.

## An all-size count by the action of the labels

Let $n$ be the board size and $3\le t\le n$. Jobs are nonempty intervals in $[n]$, repetitions allowed. Keep even a failed placement because later deletions can cure it. The state requested in LVIII is the tuple of ordinary hole languages after omitting each unordered pair of labels. At $t=n-1$ these are three-hole languages.

For a **multiset** $J$ of jobs let $B(\emptyset)=\{[n]\}$ and recursively take any $I\in J$ and set
\[
 B(J)=\{H\setminus\{x\}:H\in B(J-\{I\}),\quad x\in I\cap H\}.
\]
The braces on $J-\{I\}$ remove one occurrence. This recursion is order independent since it enumerates all unused sets of matchings by the last edge of the matching. For each of the $\binom{n(n+1)/2+t-1}t$ multisets $J$ of size $t$ in sorted order build a complete graph on its occurrences. Give $ij$ the **exact** edge color $B(J-\{I_i,I_j\})$. In comparing graphs never permute the colors.

Sort the vertices by the sorted list of colors incident to each. In each tied block allow every permutation of the block. Among the resulting upper triangles take the lexicographically least as $K(J)$ and let $m(J)$ count permutations giving that least word. Define $\mathcal K$ as the set of distinct such words, keeping $m_K$ from any preimage. Then the answer is
\[
 \boxed{D_{n,t}=\sum_{K\in\mathcal K}\frac{t!}{m_K}.}
\]
Indeed the vertex order respects every isomorphism. The tied-block permutations giving a fixed minimum form a coset of the automorphism group. Thus $m_K$ is its order, independent of the chosen preimage. The graph may have automorphisms that move *different* jobs. Every labeled graph in its orbit is realized by a relabeling of a preimage, and graph equality is precisely equality of the ordered tuple. This gives a finite recurrence on submultisets and orbits. It avoids expanding the full labeled arrival population, although a large tied block can still cost factorial work. For zero through two jobs retain the literal as in LVIII.

A second way to see the distinction is to fix *one* hole set $H$. Make an edge whenever the two omitted labels leave precisely these holes attainable. Unless empty, this graph after removing isolated vertices is complete multipartite. In fact matchings into $[n]\setminus H$ define the independent sets of a transversal matroid by augmentation along alternating paths. The edge condition says the complementary $t-2$ labels form a basis, so those edges form the bases of the rank-two dual. Its nonloops partition into parallel classes. Equivalently, if two omitted pairs with four different labels are feasible, overlay their two matchings. The alternating paths pair each omitted label of one basis with one of the opposite basis, allowing the two corresponding exchanges. This exchange also proves transitivity of nonadjacency on nonisolated vertices.

The degrees in this graph can lose the partition. Let $A,B$ be the singleton jobs at 1 and 2. Compare $AABB$ and $ABAB$ at $n=5$. The only nonempty color is $\{\{3,4,5\}\}$, on the four cross edges. At every label the list of edge colors is identical across the two histories. Erase the first two labels and pin $3,4,5$. Only $ABAB$ accepts. At $n=4$ the same test uses just the two final singleton refills $3,4$. Thus even a per-label **list** of incident colors loses the pairing. Sorting those lists is safe only as a preliminary partition in the count.

The counter stores $H$ as a bit mask and $B$ as a bit set of masks. It returns 8,873 states at $(4,4)$, then 47,719 and 515,007 at $(5,4)$ and $(5,5)$. For the held-out $(6,5)$ there are 53,130 job multisets. The 40,229 distinct anonymous colored graphs have the following stabilizer distribution.

| Automorphisms | 1 | 2 | 4 | 6 | 8 | 12 | 24 | 120 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Orbits | 17,675 | 17,752 | 2,607 | 1,440 | 114 | 474 | 156 | 11 |

On that census sorting the multisets of vertex lists alone gave the same number of anonymous classes. It still cannot replace the stabilizer calculation, as the four-label example shows. A structural question for larger boards is whether two nonisomorphic graphs here can share all the same anonymous lists.

## Four moves after an informed first swap is frozen

Take the [fourteen cap-thirteen terminal orders](campaign57_erased.md). Keep the original signed physical row orientation, canonicalize only the choice of the initial independent basis, and project new readings on columns 3 and 11 of twice its inverse. Each candidate move is an adjacent swap. The new row is the actual eight-position window *after* the swap. Each intermediate inversion count must stay at most thirteen. By the [integral criterion](campaign58_movement.md#physically-disclosing-one-lost-row), either single loss needs gcd one in its coordinate. A double loss needs gcd **two** over all two-row minors. The two columns have equal parity and the target lattice has index two. Rational dimension is insufficient.

Freeze the first step of an optimal two-move policy when exactly one row is lost and the sender will disclose it after the first step. The LVIII exhaustive first-action lists have no intersection with optimal three-step double repair at any terminal. Now retain **every** legal three-move suffix after each such commitment and compute the minor gcd. All fourteen terminals have a unique such commitment. Twelve have eight successful suffixes and two have seven. None needs the five-step undo strategy predicted in the forecast.

For example, after swap 5 on the first order, one extra bit tells the reader to take 4 for row 3 or 13 for row 11. These second actions are disjoint and individually forced. With both rows lost take $5,4,6,5$. The signed projections are $(0,0),(1,3),(0,0),(0,2)$, generating the required lattice. This suffix also works blindly for either single loss. Among 2,279 four-step histories from that same first swap, 2,139 give rank below two, 8 give index two, and 106, 9 and 17 give index four, six and eight respectively. The retained order matters even when two of the readings are zero. The [archive](../artifacts/campaign59/jacobisearch.json) gives the fourteen paths and all gcd histograms.

For a shared terminal order this prices two distinct instructions. One bit before the first swap selects between pursuing an optimal single-loss policy and a shortest simultaneous repair. One bit **after** committing to the former identifies the lost row within the two-move budget. Late double-loss news instead raises three to four. These conclusions assume the known damaged pair and the original physical cap.
