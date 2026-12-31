# LIX · What can fit between the two extremes on three triangles?

[Rules and end proofs](campaign59_triangles.md) · [Predictive tests](fiftynine/covers.md) · [Promoted search](fiftynine/_dense.cpp) · [Restoration](fiftynine/nine.py) · [Nine-parent record](../artifacts/campaign59/nine.json) · [Installations](fiftynine/interior.py) · [Witnesses](../artifacts/campaign59/interior.json) · [Full request replay](../test_composition59_triangles.py)

The second forecast was successful. **Twenty-three early purchases suffice with only two extra leaves.** The first forecast, an improvement on 51 leaves with nine parents, remains unresolved. Every number in the upper row below is supported by an actual installation. The same chosen histories must work for all 729 compulsory line tuples. The first six short lines suffice for some exclusions only.

| Parents at most | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Lower bound | 55 | **49** | 38 | 36 | 34 | 33 | 31 | 29 | 29 | 29 |
| Upper bound | 55 | 51 | 49 | 48 | 45 | 41 | 40 | 39 | 38 | 37 |

| Parents at most | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 | 27 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Lower bound | 29 | 29 | 29 | 29 | 29 | **29** | **29** | 28 | 28 | 27 |
| Upper bound | 36 | 35 | 34 | 33 | 32 | **29** | **29** | 28 | 28 | 27 |

The baseline combines the one- and two-copy rules, allowing the entire second controller to depend on the first part's early choice. Both orientations are tried. This already beats fixed products at some sizes, but gives only 56 at nine, 43 at thirteen and 31 at twenty-three. The upper improvements at 9, 10, 13 and 14 came from varying parents and solving node-limited binary covers of their actual children. We keep the paths, with no inference of optimality from a node limit.

For the general lower row fix each of the six short requests on one axis. Give the first three weight two and the other three weight one. If $x$ parents can serve one such request, the two-copy answer requires at least
\[
                        g(x)=\max(9,18-x,23-2x)
\]
leaves serving it. Each parent serves at most five units on that axis, and a leaf at most three. Summing each of the three affine bounds gives $3L\ge\max(81,162-5E,207-10E)$ with $E$ parents and $L$ leaves. The [exact 27- and 28-leaf thresholds](campaign59_triangles.md#what-a-single-extra-leaf-buys) give the much stronger bound near the late end.

## Two switches at once

Use $n=2k+1$, $k\ge1$. Start with two groups of $k$ axes, whose row labels form words $a,h$. On the remaining axis the two partitions of requests, listed by purchases, are
\[
                R=(acd,bde,abf),\qquad C=(bcd,abe,adf).
\]
Choose two distinct row words $e,f$. Use two special blocks $(a,h)=(e,e),(f,f)$ with the following four-covers on the remaining axis, in order $u,v,w,b$.
\[
          (acd,adf,abe,bce),\qquad (bcd,bde,adf,aef).
\]
In each block $w,b$ share a parent. The two words $u,v$ do too. Each pair of first entries is oriented oppositely relative to $R,C$ across the two blocks.

Away from those blocks use $R$ along $h=e$ and $a=f$, and $C$ along $h=f$ and $a=e$. Use $R$ elsewhere. For each origin $o$ replace the entire line of $u$ entries along $h=o$ by varying the first word through **columns**. Replace $v$ along $a=o$ by varying the second word through columns. The off-diagonal crossings require the same partition and switch **different** entries, so neither replacement removes an entry twice. Coverage of the entire lines is preserved.

The resulting families along the two axes at $o$ can share early purchases on $2^k$ pairs of histories. In each coordinate precisely two columns have two sites in common with the fixed row. The additional $w,b$ pair works at the origin itself. The pairings at the other origin use different histories. Thus
\[
                L=3^{2k+1}+2,\qquad
                E\le 3^{2k+1}-2^{k+1}.
\]
The replay produces $(23,29),(235,245),(2171,2189)$ in three, five and seven copies. Only the three-copy **leaf price at this parent count** is proved sharp here. The programs check union directly at three and five. The proof explains larger sizes.

## Nine parents cannot buy 48 leaves

Here are details of the computer-assisted lower bound. If a parent were unused or repeated, combine histories on it and use the exact eight-parent result. Thus require nine distinct, occupied parents. A parent's private requests are tuples no other parent can serve. A leaf below it is one of $4^3=64$ actual continuations. Price private requests by a finite covering recurrence, charging one even on an empty set because the parent is occupied.

### Promoting the first date

Each local two-site purchase has its request set contained in that of one of
\[
                      ab,cd,\quad ad,be,\quad bd,af .
\]
On the short lines these come in three complementary pairs. One member serves one spoke and all sides, its partner the other two spokes and the opposite side. These are the only complementary pairs among the six. The program also checks dominance on **all nine** lines. Promotion is only used to generate possibilities. It can change which leaves can be purchased.

For a promoted multiset write the nine parent words as the rows of three columns. Each short request must occur at least four times in each column, because at least four parents are needed on the remaining two axes even for just the short requests. On two axes every intersection must have size at least two. If exactly two row positions remain their last letters must be complementary. These forced relations are a graph on the nine positions. Reject odd cycles. Each connected component then has just one free choice among the six letters. Test each larger intersection as soon as its last component is set.

Sort the first column and sort the second inside ties. Rename complementary pairs in order of first appearance on each axis, keeping the two roles distinguished. This can be done while preserving the sorts by assigning earlier names first to pairs appearing in earlier tied groups. The third column uses first appearance on the ordered components. Finally quotient by the independent pair permutations and by axis permutations. There are 6,288 promoted classes, including 252 with repeated words. Repetitions here are essential.

Restore every possible original label dominated by the promoted label that still covers its promoted private requests. Count the minimum local cost on this set before taking the product of choices. After restoration check distinctness, actual coverage, **newly private** requests, prices and symmetries again. The incoming multiplicities before the final symmetry removal are

| Private bill | 39 | 44 | 45 | 46 | 47 | 48 |
|---|---:|---:|---:|---:|---:|---:|
| Promoted lower test | 1 | 3 | 6 | 2 | 96 | 1,728 |
| Restored passing lists | 1 | 3 | 6 | 14 | 108 | 1,925 |

Among distinct restored lists there are 1,833 with an optional parent having no private request. Every such bill is 48. Try each of the 64 possible single leaves at this parent. Recomputing the requests unique among the remaining eight and removing those already served forces at least one of the eight over budget in every case.

### Charging shared requests

For each parent and its current assigned set of requests compute the cost $c$ and the union of **all** leaves participating in some minimum cover. A leaf participates exactly when taking it first leaves a residual of price below $c$ (use price zero on the empty residual). For each still uncovered request form the set of parents that could serve it. Hitting every such set is necessary for the parents that spend more than their local minima. This provides a lower bound on the number of extra leaves, even when it misses conflicts between equal-price choices.

Of the remaining 190 lists, 189 have private bill at least 44. This test eliminates 68 immediately. The other 121 need the actual simultaneous constraints below.

The exceptional list has private bill **39**. A first independent strengthening gives at least 46. Take the 36 shared requests of [the tariff](fiftynine/nine.py), indexed in base nine in the displayed order of lines in the [experiment](campaign59_triangles.md#experiment). Give nine price 48, nine price 5 and eighteen price 4, in units of $1/88$. Subtract from every leaf the prices of all charged requests that it serves. These adjusted costs are nonnegative. The minimum adjusted costs on the nine private sets still sum to $39\cdot88$ in these units. Every global cover must pay back at least $549/88$. The separate test recomputes these nine weighted optima from the free sites.

Next assign each of the nine most expensive requests to a parent that covers it. There are three choices apiece. Recompute the private and assigned prices and the preceding hitting bound. Of the $3^9$ assignments the resulting lower bounds are 46 on 6, 47 on 1,597, 48 on 16,496 and 49 on 1,584. The group of 36 symmetries preserving the parent set acts on these assignments. At cap 48 there are **569** remaining representatives.

### The simultaneous check

Use one Boolean variable for each of the 576 parent and child pairs. Require each assigned request at the designated parent and all 729 requests globally. With remaining slack $s$ allow at most $c+s$ leaves at each parent. A child absent from every minimum forces the counter past $c$. Bound the sum of all counters above their own minima by $s$, using totalizers. With zero slack only participating children need be considered.

The exact solver rejects all the remaining tests. If the preliminary conflict limit is reached, branch on one request outside the union of all local minima, assigning it to each possible provider. This strictly increases the local bill in each branch. If the union is already complete the solver runs to decision. These are executable finite exclusions with CaDiCaL, without archived proof traces. All exclusions at 48 were repeated.

## Limits of this search

The direct searches before promotion and some early canonical sorts were stopped in favor of these finite reductions. An unfinished shared-price optimization was replaced by the integer tariff, then by the assignment proof. Some limited SAT attempts at 48 initially returned unknown. The final replay resolves them by splitting or completing the search. An additional exploration at 50 with 3,000 conflicts per case on the 1,833 optional-parent lists returned 444 refusals and **1,389 undecided**, with no improved witness. That run supplies no lower bound at 50. It does not include every other purchase list. The open part includes caps 49 and 50 at nine parents and the intermediate frontier at 10 through 22. Neither the two-switch construction nor the activated-set bound decides all those prices.
