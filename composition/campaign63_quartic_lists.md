# Ten arbitrary linear measurements fail

[Study](campaign63_quartic.md) · [Prediction](campaign63_quartic_forecast.md) · [Classification and previous bounds](campaign62_quartic_linear.md) · [C++ certificate](sixtythree/quartic.cpp) · [Ledger](../artifacts/campaign63/quartic.json)

A list of ten hyperplanes on the fixed Fermat quartic sixfold cannot detect every primitive rational Hodge marking. The coefficients of the ten equations may be **arbitrary complex numbers**, chosen once before the request. This proof includes non-cones, repeated edges and opposite phases. It uses rank bounds over characteristic zero.

Take the complexified dual description on the 1107 balanced words of length eight in $-,0,+$ with entries $-1,0,1$. Use the actual hyperplane support spaces of [LXII](campaign62_quartic_linear.md#why-these-operators-force-pairs-and-triples). The sum of the spaces must have rank 1107, since otherwise the rational orthogonal complement contains a nonzero rational Hodge marking. The only possible rank above 51 is a two-site cone on an ordered pair $i<j$, with parameter $\lambda^4=-1$. It gives the 141 rows
$$
          a_{+,-}+\lambda a_{0,0}+\lambda^2 a_{-,+}=0
$$
on the balanced words, one row at each choice of balanced outside entries. At least seven observations must therefore be cones, since six and four others give at most $6\cdot141+4\cdot51=1050$. A redundant observation would reduce the problem to nine, [already excluded](campaign62_quartic_linear.md#a-small-finite-reduction-with-a-direct-obstruction-at-each-surviving-graph). Thus on an edge there are at most three phases and they are distinct. These conditions will be used in the loss test.

## Unlabelled graphs and necessary partners

Take the multiset $g$ of $m$ cone edges. Use the LXII relabeling by degree and adjacent multiplicities with neighbor degrees, retaining duplicates when this rule does not identify isomorphic lists. The recursion appends every legal pair to every retained list and removes only identical relabelings. Each relabeling acts by a genuine site permutation, including reciprocal phase if edge orientation reverses. No choice of phases is removed by deduplicating graphs **before** assigning phases.

The preliminary estimates are the [earlier averaged disjoint loss](campaign62_quartic_linear.md#the-cost-of-disjoint-incidences) and the set of missed words. For an edge with $d$ disjoint other purchases, the expected loss contribution in a uniformly random order is at least the average of the first $d+1$ entries of
$$
                  (0,19,35,45,52,55,55,\ldots).
$$
Use the five-edge bound for all larger counts. Sum these averages with common denominator 27720. Any nonintegral lower bound on the loss is rounded up. Subtract the resulting loss from $141m$, and allow $51(10-m)$ more. A missed word has no complementary pair anywhere in $g$. Their total number must also be at most $51(10-m)$.

A non-cone on a set $T$ of $t$ active sites has at most $d_t$ directions per balanced assignment on the other sites. For $t=3,\dots,8$ the values are $1,2,3,6,11,23$. Its possible visible words have total zero on $T$ and for $t=3$ use all three symbols there. Missed words must all be covered. The function **cover** tries a next set covering the first uncovered word, checking remaining dimension at each step and allowing overestimates when nothing is left to cover. Whenever one non-cone remains, it also checks the count of still uncovered words within each inactive slice. This residual set is reversal-stable because every visible mask is. A reversed pair entirely supported in $T$ cannot be separated by that instrument alone. Indeed all products of binary pairings and triple determinants have one common parity under reversal in the scaled coordinates. Scaling the variables back gives a fixed nonzero ratio at that pair of words. The all-zero word is already hit.

The next estimate treats **all** word coordinates. A nonzero minor of the cone matrix requires a matching between its rows and columns. Use the exact bipartite graph including every charge-zero outside assignment of every purchase, with three adjacent columns per row. The elementary augmenting path algorithm gives an upper bound on rank for all choices of phases. Even words with several partners separately can fail this simultaneous test.

## An insertion cost with the inactive values retained

This step excludes every surviving all-cone ten. The need to preserve the charge at inactive sites is important even when *no* whole word is missed.

Write $C(a,j)=[x^j]\,(x^{-1}+1+x)^a$. Suppose $a$ sites are incident to at least one edge. Fix an assignment on the remaining sites with sum $-j$. Each cone now contributes at most $C(a-2,j)$ independent rows on a space of dimension $C(a,j)$. These sectors are separate and have multiplicities $C(8-a,j)$. Sign reversal gives the same phase-independent bound in sectors $\pm j$.

On inserting edge $e$ after a set $B$ of purchases, keep the earlier edges disjoint from $e$. On the remaining $a-2$ active sites take the span of their rows of charge $j$. Tensor that span with the new binary vector on $e$. It lies in both the new space and the previous span. The rank on $a-2$ sites is therefore a **lower** bound on the overlap.

The routine **charge** proves a lower bound with private columns. Group each edge's purchases at each outside assignment into a block of $r$ rows on its three columns. Find columns touched by no other remaining block. On this private subset charge the following rank, then remove the block, allowing more private columns to appear.

* With $r=1$, charge one if there is any private column.
* With $r=3$, charge every private column by Vandermonde.
* With $r=2$, charge at most two. If only the two outer columns are private, charge just one. Opposite phases can make those columns proportional. Adjacent columns are independent for any two distinct nonzero phases.

Scan until the first block with full private rank or until the list ends. Keep the highest score seen, retaining the first in the displayed program order for ties. Since the remaining rows vanish on those private columns, every charge is additive. This is a lower bound even when zero is charged and an entire block is discarded. The complement includes all sites outside $e$ in the active set, even isolated ones. For a single earlier edge the count is simply $C(a-4,j)$.

For each charge $j$, maximize the total overlap lower bound over insertion orders by a subset recursion. With $D(e)$ the set of purchases disjoint from $e$, put
$$
 H_j(\varnothing)=0,\qquad
 H_j(B)=\max_{e\in B}\big\{
       H_j(B\setminus\{e\})+\mathrm{charge}_{a-2,j}(B\cap D(e))
                                   \big\}.
$$
Order can be chosen independently in each charge sector. Thus the cone deficit, meaning the codimension of their joint span, is at least
$$
       \sum_j C(8-a,j)\max\{0,C(a,j)-mC(a-2,j)+H_j(g)\}.
$$

## Returning to the other hyperplanes

After the cone estimates let $h$ be a lower bound on the remaining deficit. For each possible non-cone $T$ consider the graph $g'$ of cone edges entirely outside $T$. The same tensor argument bounds its contribution by
$$
             b_T=d_t\big(C(8-t,0)-\mathrm{charge}_{8-t,0}(g')\big).
$$
Indeed the common subspace includes the actual active factor of the non-cone tensored with that earlier span. Using the maximum possible active dimension can only increase the stated upper bound.

For two non-cones require $b_T+b_U\ge h$. The missed words invisible to $T$ must meet the single-instrument conditions for $U$ and conversely. We also test the disjoint case. Put $c_T=d_t C(8-t,0)$ and $p=d_t d_u C(8-t-u,0)$. When $T\cap U=\varnothing$, inserting $T$ before $U$ gives a total gain at most
$$
               \max\{b_T,p\}+c_U-p .
$$
To check the bound replace the actual active dimensions by $x\le d_t,y\le d_u$. The first gain is at most $x b_T/d_t$. The second is at most $y(C(8-u,0)-x C(8-t-u,0))$ by the two-instrument overlap. The parenthesis is nonnegative. Maximize first at $y=d_u$, then at an endpoint for $x$, obtaining the stated expression. Use both orders. These tests are upper bounds for arbitrary phases at arbitrary complex active coefficients. With three non-cones we use only the dimension bound after the preliminary tests.

## The remaining phases over the original field

Write $\lambda=\zeta_8 i^k$ for $k=0,1,2,3$. On an edge of multiplicity three every three phases span the same entire local space, by the invertible Vandermonde matrix. For the other edges the invertible diagonal change of variable
$$
                    a(v)\longmapsto i^{\sum_j h_jv_j}a(v)
$$
permits independent additive shifts of $k$ on a spanning forest. This is just solving differences of the $h_j$ along tree paths. On a forest edge take phase set $\{0\}$ if single, and either $\{0,1\}$ or $\{0,2\}$ if doubled. On every nonforest single or double take **all** subsets of the indicated size. The possible action on non-cones does not matter here. We use the transformation only to bound the rank among cones. The subsequent non-cone bounds apply in the original coordinates.

For every phase choice eliminate the rows over $\mathbf Z[q]/(q^4+1)\subset\mathbf Q(\zeta_8)$, $q=\zeta_8$. A single leading signed monomial is normalized by its inverse. Otherwise multiply the pending row by the nonzero stored pivot and subtract the appropriate multiple of the stored row. These operations preserve rank over the original field. Common integer factors can be removed. The algorithm shares the pivots of identical prefixes across choices and restores them on return.

All stored coordinates are bounded by $2^{20}$ in absolute value. A single update before normalization has bound $8\cdot2^{40}$ per coordinate by the four-term convolution formula, within signed 64-bit arithmetic. If any row still exceeds the limit after integer common-factor reduction, it is charged as one full independent row and left out of the stored pivots. Thus every cutoff gives a conservative upper rank even if the ignored row was dependent. The case record keeps the number of these charges summed across the terminal phase choices. The cone deficit is bounded below by the minimum, over the complete forest-normalized phase list, of 1107 minus pivots and charged omissions. Combine this with the earlier estimates and test the same non-cone conditions again.

## Finite exclusions and a direct example

The columns below give the successive numbers of retained multigraphs with $m$ cones. The phase tests column counts multigraphs for which that step was required. The receipt gives the edge list as consecutive pairs of decimal digits, the matching and sector deficits, the number of phase choices, the sum of omitted-row charges, the minimum phase deficit bound and the final indicator.

| $m$ | Generated | Preliminary | Cover | Matching | Sectors | Phase tests | Surviving |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 7 | 626 | 7 | 6 | 4 | 4 | 4 | 0 |
| 8 | 1981 | 98 | 65 | 53 | 43 | 7 | 0 |
| 9 | 6061 | 634 | 111 | 109 | 46 | 27 | 0 |
| 10 | 17971 | 210 | 210 | 15 | 0 | 0 | 0 |

The respective numbers of terminal phase choices tested at seven, eight and nine cones are 8, 84 and 957. Only the nine-cone stage needed any cutoff charges, totaling 5354 over those choices. For instance the plain seven-spoke star still misses 244 dimensions after measuring all phases assigned to those seven purchases. Any three non-cones add at most 153. For every one of the fifteen final all-cone ten graphs, the sector estimate proves a deficit of at least eight.

Take the first such graph
$$
          01,\ 01,\ 02,\ 03,\ 04,\ 05,\ 12,\ 13,\ 14,\ 23 .
$$
Keep two inactive plus signs. The active charge is $-2$, of dimension 90. The raw ten spaces have dimension ten each in this sector. There are fourteen disjoint pairs, each giving an overlap of one. These contributions do add. On four remaining sites of charge $-2$, the two untouched positions of a binary generator must both be minus. Each distinct edge has a unique word with zeros on its ends and minus on the remainder. Thus every singleton coefficient in a dependence vanishes and the only possible doubled edge has two independent vectors. This proves an upper rank $100-14=86$ here. The opposite charge gives four more missing dimensions. The ordinary matching by itself admitted full rank.

## Reversing the search at eleven

For discovery at eleven take only all-cone graphs and require the extra edge to cover every word missed by the preceding ten. After relabeling this gives 2897 graphs. The matching leaves 310 and the insertion estimates leave 129. The [ledger](../artifacts/campaign63/quartic.json) retains these **candidates**, without a sufficiency claim for any of the untested phases. Exploratory modular phase trials found several full-rank examples. We simplified the first by keeping only one adjustable edge. The final proof uses that specific example independently of trial order, with no search over mixed lists needed at eleven.

Use $\zeta=\exp(\pi i/4)$ and phase $k$ for $\lambda=i^k\zeta$. Take
$$
 \boxed{01\text{ at }0,1,2,\qquad
 02,03,04,05,12,13,23\text{ at }0,\qquad 14\text{ at }1.}
$$
This has rank 1107 already on reduction $q\mapsto2$ modulo seventeen. The first ten have rank 1088, and adding $14$ at phase zero gives just 1094. At **any** of the other three phases it gives all 1107. All five ranks are also certified directly by the original-field elimination without a cutoff, with the smaller [graph explanation](campaign63_quartic_phase.md) giving the cause of the distinction. The product of the eleven equations is therefore a common equation. This proves price **eleven** for the list of arbitrary hyperplanes. The lower bound for such lists does not apply to a single higher-degree equation with unrestricted irreducible components.

This is also the minimum possible number **six** of active sites for an eleven-element solution. If only five sites are used, fix the other three entries to be positive. On the five treated sites the charge $-3$ has dimension fifteen. A cone can read just one direction there. A non-cone has at most two inactive sites among the five, so cannot absorb charge $-3$ and reads nothing there. Thus any list confined to those five needs at least fifteen observations, even allowing complex equations. The successful construction leaves two zero-cost external site labels free and works on every assignment of those two labels.
