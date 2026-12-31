# LIX · How much of the multiplication law is in one reading?

[Predictions](fiftynine/triality.md) · [Pascal meter](campaign59_multiply.md) · [Continuous recovery](campaign59_fourprobes.md) · [Errors](campaign59_lies.md) · [Small integer purchases](fiftynine/mixed.py) · [Receipts](../artifacts/campaign59/mixed.json) · [Coordinate census](fiftynine/fanoprobes.py) · [Tables](../artifacts/campaign59/fanoprobes.json)

**Restrict the unknown orthogonal transport to signed coordinate permutations. Now one integer question suffices.** The ability to choose directions still matters. For fixed purchases, the cheapest single question costs 14, the cheapest pair costs 10 and the least total with any number of questions is nine. A different experiment, protecting coordinate answers against an arbitrary number of errors, has an exact periodic price with an initial exception. Both calculations use the actual 480 signed tables.

## Charge for choosing the directions

Give two nonzero integer vectors $a,b$ in the external imaginary frame. The inputs to the meter are their unit normalizations. The price is $\|a\|^2+\|b\|^2$ **before** normalization. At known positive height remove the known multiple of the input and divide by the Pascal sine coefficient. The scalar part of the resulting product is known. Its imaginary part before normalization is the evaluation of
\[
                        a\wedge b
\]
on the alternating multiplication table. For a list of readings use the largest Euclidean error in a single normalized product. Its sharp uniform decoding radius is half the minimum distance, with equality already allowing an ambiguous midpoint. Multiply the radius by $b_H$ when bounding errors on the actual meter with common height $H$.

Keeping the metric alone or a single associative three-plane does not determine the table. On any three coordinate directions, choose a signed permutation placing the three on a Fano line. Reflecting one unused direction fixes every product within the plane and changes the law. This rules out total support at most three on the entire list, even if a large price is allowed.

Swap the two inputs, change a sign or subtract an integer multiple of one vector from the other. The unnormalized response changes at most by a known sign. With dependent inputs the reply is free. At a least price take
\[
              0\le 2\langle a,b\rangle\le\|a\|^2\le\|b\|^2 .
\]
Otherwise an integer subtraction strictly lowers the bill after ordering the lengths and adjusting signs. This reduction also preserves the set of occupied coordinates. Order questions by cost. For each of the seven positions read all its coefficients across the questions, choose the first nonzero sign positive by a common reflection, omit zero positions and sort by squared length and lexicographically. These operations preserve the full population. They need not give unique representatives. At price $N$ each position costs at most $N-3$. The enumeration takes every such sorted list with four through seven positions and checks the reductions.

To compute the responses exactly, a product coordinate has absolute value at most $\|a\|\|b\|\le N/2$. Encoding in powers of $2N+1$ is injective by successive reduction of differences and fits signed 64-bit arithmetic at the tested prices. For the distance and for independent checks we return to seven integer coordinates.

| Number of questions | Last failing price | Most distinguishable tables there | First success | Successful lists after reductions |
|---:|---:|---:|---:|---:|
| 1 | 13 | 432 | 14 | 4 |
| 2 | 9 | 472 | 10 | 56 |
| 3 | 8 | 456 | 9 | 85 |

All smaller prices are included in the receipts. Examples use external coordinates numbered one through seven, with unlisted coordinates zero.

* One question takes $(0,1,1,2,1)$ against $(1,-1,-1,0,2)$. The squared distance is $2/49$ for each of the four least lists. If the total support has to be exactly four the first success costs 25. For support five, six and seven it costs 14, 24 and 22 respectively. Buying the fewest addresses can be more expensive than paying for every address.
* Two take $(e_5+e_6,e_4-e_5+e_6)$ and $(e_3-e_6,e_1+e_2-e_6)$. Their squared distance is $1/3$. It occurs on 36 lists. The other 20 give $2/9$.
* Three can use $(e_7,e_6),(-e_7,e_5),(e_4-e_7,e_1+e_2+e_3)$. The last direction mixes information about products on different lines.

Four questions at price eight are four ordinary coordinate products. The next calculation excludes those. Five questions already cost ten.

At the least price nine there is still a choice of **precision**. Among the 85 three-question lists, the least squared distance is one for 40 lists, $2/3$ for 21 and $1/3$ for 24. With four questions, three must be coordinate products and the fourth must, up to a shared signed coordinate change, be $e_1$ against $e_2+e_3$ or have an overlap between its two inputs. In the latter case the wedge is a single coordinate edge and gives at most four edge tests. Repetition among the three edges also fails, since dropping the repetition would give a successful cheaper list. Of the 1,330 choices of three other edges, exactly 24 succeed. All give squared gap one. One choice is the edges $(2,4),(5,6),(5,7)$ with the indicated mixed question. On a distinguished coordinate edge the squared gap is at least two. The closest two laws agreeing on the edges have raw squared gap two on the mixed question, whose squared normalization factor is two. Thus at fixed total price the fourth measurement adds no precision beyond the best three. The [adaptive choices](campaign59_askplane.md) give a separate test of how early the previous answers were available.

## Which differences must a coordinate receiver see?

Every signed table has seven unoriented Fano lines and a choice of their cyclic signs. Transporting the original table gives 30 planes and 16 sign choices per plane. A reading on edge $ij$ gives the third point with its sign. Compare all unordered pairs of different laws. There are 561 distinct sets of changed edges. Only **210** are minimal under inclusion. The [comparison](fiftynine/fanoprobes.py) checks equality of the following two lists of edge sets, including the actual addresses.

* For each vertex $v$ take all six incident edges and any perfect matching on the remaining six vertices. Call this $S(v,M)$. There are $7\cdot15=105$ such nine-edge sets. For example flipping one coordinate changes the three lines through it.
* Take all their complements, the twelve-edge graphs of type $K_{2,2,2}$ on six vertices. They include changes to the incidence plane.

Thus if $w_{ij}$ is the number of purchased readings, $T=\sum w_{ij}$, and $d_v$ the incident weight, the exact condition for distance $h$ is
\[
           h\le d_v+\sum_{ij\in M}w_{ij}\le T-h
                       \qquad\text{for every }v,M.
\]
Use $h=1+e+2f$ for $e$ known erasures and $f$ substitutions of complete replies. Necessity follows by erasing differences and splitting the rest between the two laws. Sufficiency follows by minimum-distance decoding. The price here is the **number** of actions. Multiply by two for the preceding integer bill.

## The exact fixed-coordinate price

Write $h=9q+r$ for $0\le r\le 8$. All entries in the last row have to be added to $21q$.

| $r$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Distinct readings, $q=0$ | 0 | 5 | 7 | 9 | 12 | 15 | 17 | 19 | 20 |
| Repetition allowed, $q=0$ | 0 | 5 | 7 | 9 | 12 | 14 | 17 | 19 | 20 |
| Repetition allowed, $q\ge1$ | 0 | 4 | 6 | 9 | 12 | 13 | 17 | 19 | 20 |

The [binary calculation](fiftynine/_fanocover.cpp) examines every subset of 21 edges. The counts at the first positive distances one through nine are 1680, 465, 35, 105, 3080, 735, 210, 21, 1. Subsets cannot reach ten because the nine-edge tests are present.

Here is why a finite calculation settles the unrestricted weights at **every** $h$. Each edge belongs to 45 of the 105 smaller masks, so $T\ge7h/3$. Subtract $q$ from every weight, writing $x_{ij}=w_{ij}-q$, $s=T-21q$ and $D_v=\sum_j x_{vj}$. Negative $x_{ij}$ must initially be allowed. The residual conditions are
\[
             r\le D_v+x(M)\le s-r+3q. \tag{1}
\]
Averaging at a fixed centre gives $D_v\ge\lceil(5r-s)/4\rceil$. For an edge $ij$, sum the lower inequality over the fifteen masks where $ij$ belongs to the **matching**. The resulting total is $9s-6(D_i+D_j)+18x_{ij}$. For a second bound sum over the sixty masks omitting $ij$ altogether. This gives $30s-6(D_i+D_j)-18x_{ij}$. Hence
\[
 \left\lceil{5r+2(D_i+D_j)-3s\over6}\right\rceil
 \le x_{ij}\le
 \left\lfloor{5s-D_i-D_j-10r\over3}\right\rfloor .
\]
These bounds are consequences solely of the left inequality of (1). For example in the first sum, edges incident to exactly one of $i,j$ occur three times, disjoint edges nine times and $ij$ fifteen times.

The [residual enumeration](fiftynine/_fanodebt.cpp) visits every $s$ from $\lceil7r/3\rceil$ to just below the binary upper bound for $r$. Sort the seven degrees by symmetry, enumerate every such list summing to $2s$, subtract the individual edge lower bounds and distribute the remaining degree in edge order. An edge at the end of a row has a compulsory remainder. Reject a branch if an upper bound or a degree fails. On these levels even the individual lower bounds already give nonnegative entries. For each completed vector test all 105 lower inequalities. With $q=0$ also require all upper inequalities. With $q\ge1$ ignore them for the lower bound and check an actual winner at $q=1$ for the upper bound. This suffices by monotonicity of the right side of (1). At the binary upper bound itself use the binary witness unchanged.

At $r=5,s=13$ just one vector survives after sorting degrees. It is the complete graph on five points plus weight three on the remaining pair. Its star totals satisfy the lower demand but fail an upper one at $q=0$. At $s=14$ there are 98,079 completions, 30 meet the lower demands and two meet both. At $r=6,s=16$ none of 12,775 completions meets the lower demands. The counts use ordered edges at fixed sorted degrees and make no orbit claim.

Uniform repetition buys distance nine on the small masks and twelve on the large ones. The three units of excess in the latter can replace an actual reading bought later. This is the same decision to test on the [timed knot receiver](campaign59_hidden.md). There too it matters which comparisons were already protected when the next address disappears.
