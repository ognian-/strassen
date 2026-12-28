# At 572 the short paths can absorb every internal antipodal obstruction

[Question](fiftysix/ruler_extension.md) · [Prediction](fiftysix/tail_plan.md) · [Harmonic bounds](campaign56_fourwidth.md) · [Calculation](fiftysix/tailguard.py) · [Archive](../artifacts/campaign56/tailguard.json) · [Tests](../test_composition56_tailguard.py)

At price $572-33$ the [distance test](campaign54_rulers.md#1-the-distance-condition) asks for paths of distinct positive gaps. All nonempty consecutive sums must differ across all paths. At most one pair of unmarked sites may be antipodal. This is the fixed experiment with separate prices for cuts and stem marks.

## The forced palettes

Write $k$ for the number of paths with gaps, $\delta$ for the excess in the sum of individual gaps over $T(33)=561$. A saving of 34 is impossible by width. Thus $k+\delta\le11$. If $k\le10$ then $h=33-k\ge23$, and $h(67-3h)/2+3\delta$ is negative using $\delta\le h-22$. This violates the [two-endpoint inequality](campaign56_fourwidth.md). So $\delta=0$, $k=11$ and all bins are tight. Exactly 44 unmarked sites occur. There are 22 sums of two consecutive gaps. Each is at least 34.

Let $b$ count the paths with at least two gaps. Call these long. Write the gaps in increasing order and label each by its degree in the disjoint union of paths on gaps. The multiplicities of degrees zero, one and two are $11-b,2b,22-b$. By the two-endpoint inequality $b^2\le11$, hence $1\le b\le3$.

There is an exact budget for two choices. Let $I$ be the sum over inversions of the positive degree difference and $J$ the excess of the sorted two-gap sums over $34,\ldots,55$. Then
\[
                    I+J=11-b^2 .
\]
Indeed sorting the degrees increases their dot product with $1,\ldots,33$ by $I$, and the sorted product falls short of twice the sum of the top 22 gaps by exactly $b^2$. The actual product counts each adjacent sum once. This gives every candidate degree word by charging the inversions created when the next letter is placed. For the sums, raising the smallest remaining value by $t$ costs $t$ times the number remaining. The largest possible sum is $32+33=65$.

| $b$ | Degree words | With sum palette | Singleton inventories | Tail recursion nodes |
|---:|---:|---:|---:|---:|
| 1 | 291 | 1,005 | 71 | 29,312 |
| 2 | 201 | 375 | 40 | 84,550 |
| 3 | 8 | 9 | 4 | 3,498 |

In all 1,389 cases the two largest endpoints sum to less than 34. Hence no long path has just two gaps. The table enumerates necessary conditions. It does not assert that even one of the degree words is realizable with every interval sum distinct.

## The placement theorem

Take any legal long paths for the distinct-distance condition. Concatenate them in **any prescribed order and orientation**, starting at zero. Put the singleton paths in a contiguous tail of width $H$ and write $L=572-H$. Let $A$ be the long unmarked sites. The least possible number of antipodal pairs under tail reordering is exactly
\[
   \#\{u\in A:u+286\in A\}
      + {\bf1}_{L-286\in A}+{\bf1}_{285\in A}.
\]
All three terms are compulsory. The two endpoints of the tail are always present. Its width is at most 75, 61 or 46 at $b=1,2,3$ respectively, by the enumerated inventories. Thus it has no internal antipodal pair.

To attain the bound, mark in local tail coordinates all interior sites opposite $A$. Within one long path any two marked sites have separation outside the singleton inventory. Each three span at least 34. At $b=2$ the opposite interval can meet two long paths. At $b=3$ it also meets at most two. In this case $J\le2$, so all lengths 34 through 53 occur among adjacent sums. A triple sum must be at least 54. Consequently the opposite interval of width at most 46 cannot cross a whole intervening long path.

It suffices to beat an adversary marking sites subject only to these local conditions within one piece for $b=1$ or two successive pieces otherwise. For any partial set of marks try a permutation of the singleton widths $1+g$. At an internal boundary $x$, sites $x-1,x$ are both unmarked dates of the panel and must avoid the adversary's marks. A subset of remaining widths determines the position uniquely, so failed subsets can be cached. The adversary can rule out a successful permutation only by adding a mark on its internal boundary sites. Branch on the first such site in increasing order, excluding earlier choices. The piece conditions pass to subsets. Hence this finite recursion covers every possible defeat. The counts in the last column give all nodes of the recursion. There were no defeats. As controls, widths two and three are blocked by marking site two, and on the earlier four long paths at length 540 a change of tail order avoids the three marks $5,6,15$ and leaves zero antipodal pairs.

**One long path has an exact test without the contiguous-tail restriction.** The two endpoint indicators cannot both be one, since they would give two occurrences of 285 inside the long path. The first term is at most one by uniqueness of 286. Thus the obstruction is precisely a length 286 together with a length 285 incident to an end. Every one-long-path layout has a contiguous tail after rotation. For two or three long paths, failure at every ordering of the long paths would still allow trying split tails.

The seven original explorations each stopped at 100 million prefix trials on a three-long-path palette. They gave no completed witness or exclusion. The existence of the required long paths at 572 is still open. One can now test a proposed completion directly on the three terms above before searching split tails.
