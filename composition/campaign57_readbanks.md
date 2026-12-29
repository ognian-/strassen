# Exact capacity of one list after losing a row

[Question](fiftyseven/readbanks.md) · [Construction](fiftyseven/readbanks.py) · [Exact products](../artifacts/campaign57/readbanks.json) · [Deletion tests](../test_composition57_readbanks.py) · [Ordered squares](campaign57_shelltwo.md) · [Concealed lists](campaign57_fourbanks.md)

The jump-four target of nine reads raised a question about **any** number of spare coordinates. We obtain a sharp answer, including a distinction between the rationals and the integers at odd bank sizes. The lower bound allows arbitrary writes, arbitrary mixing and a different recovery row at every loss. It requires only one saturated list of the stipulated size.

Let an $N$ by $k$ matrix transmit arbitrary linear combinations of its columns. Put $N=k+c$ with $c\ge1$. For every symbol $i$ and every missing coordinate $t$ require a reading $h$ with
\[
            hX=e_i^t,\qquad h_t=0,\qquad |\operatorname{supp}h|\le L .
\]
Here $e_i^t$ denotes the coordinate **row**. Minimize the maximum number $L$ read. If $1\le k\le c$, duplication gives one. Otherwise

\[
 \boxed{\quad L_{\mathbb Z}=1+\left\lceil{k\over2c}\right\rceil,\qquad
 L_{\mathbb Q}=\left\lceil{k+c\over2c}\right\rceil .\quad}
\]

Four writes per symbol suffice over the integers. This is a result for a single list. On a family of lists it gives a lower bound. Attainment requires one common sender.

More precisely, at $L\ge2$ the largest feasible $k$ is $c(2L-2)$ over the integers and over fields of characteristic dividing $L$. It is $c(2L-1)$ over any other field. For a solver over $\mathbb Z_{(p)}$ use the smaller capacity exactly when $p\mid L$. This is a one-prime obstruction at a **proposed** read budget. Increasing the read budget by one changes the test.

## Why an arbitrary choice of supports still pays

Fix a field and choose all the actual readings, one per symbol and loss. Let $V$ be the span of their differences **within** a symbol. Its dimension $h$ is at most $c$ since $VX=0$. Choosing one reading per symbol adds $k$ independent dimensions modulo $V$, so their entire span has dimension $k+h$. Choose a basis of $V$ among the differences. Their supports have size at most $2L$ and their union $U$ contains every reading support. Indeed any used coordinate can be erased and the difference with that answer is nonzero there. Thus
\[
                    k+h\le |U|\le 2Lh.
\]
This proves the field-independent bound, including $k\le c$ at $L=1$.

Suppose now that the characteristic divides $L$. Form the bipartite graph of the $h$ basis vectors against $U$ by nonzero incidence. In a connected component with $j$ vectors and $u$ coordinates there are at least $j+u-1$ incidences. So $u\le(2L-1)j+1$. The last unit is possible only for a tree in which every vector has support $2L$. We recover that unit in **rank** at each such component.

1. Any combination using $s\ge2$ vectors of this tree has support greater than $2L$. Indeed on their incident coordinates the subgraph is a forest. If its number of components is $a$, the number of repeated incidences beyond first uses is $s-a$. Even cancelling every multiply incident coordinate leaves at least $2Ls-2(s-a)>2L$ singleton incidences.
2. Every actual difference touching the tree is consequently a multiple of exactly one of its vectors and has no support elsewhere. Its two readings must have disjoint supports of size $L$. In particular **every reading** meeting the tree is a scalar times the restriction of one vector to $L$ of its coordinates. To see this, erase any used tree coordinate of the reading.
3. Give each tree coordinate $x$ a nonzero weight $w_x$ so that on each vector $g$, $w_xg_x$ is a constant depending only on $g$ throughout its support. Start at one coordinate of weight one and propagate along the tree. There is no consistency cycle. Now $w$, extended by zero, annihilates every reading since $L=0$ in the field. The different tree components give independent functionals.

If there are $b$ such components, then
\[
                k+h\le |U|-b\le(2L-1)h,\qquad k\le(2L-2)c.
\]
Reducing an integral identity at any prime dividing $L$ proves the integral lower bound. Reduction can discard both writes and reads, which only helps the putative cheaper solution. The proof uses the supports after reduction. It requires no prediction of a parity-check layout.

## Attainment with four writes

For $m=2a$ data symbols on $m+1$ coordinates use the [balanced path](campaign55_shellcuts.md). Number the vertices $0,\ldots,m$. The column at step $i$ is $e_i+e_{i+1}-e_0-e_m$, $0\le i<m$. Toggle odd vertices of the prefix through $i$ and sign the resulting indicator by $(-1)^i$. Its only nonzero response is one in column $i$, and its support has size $a$ or $a+1$. Subtract its value at the lost vertex from all coordinates. This works since each column sums to zero. At most $a+1$ entries remain.

For $2a-1$ symbols remove the first column $e_1-e_m$. Merge coordinates 1 and $m$ by **adding** those transmitted entries. Every surviving reading was constant on this pair because it annihilated the removed column. It descends to one entry and still handles either loss by the same subtraction. This contraction does not increase any write count. At a single symbol use duplication. Split $k$ into at most $c$ groups of size at most $2L-2$, padding with unused rows as necessary. This proves sharpness.

## The last symbol over a field

To carry $2L-1$ symbols on $2L$ rows split the rows into $A,B$ of size $L$. Take $1_A$, and all the indicators obtained by swapping $i\in A$ with $j\in B$ on a tree of the complete bipartite graph on $(A\setminus\{0\},B)$, $0\in A$. Include the all-ones row to make a square matrix. Subtract the first row from the swapped rows. The tree differences give the primitive zero-sum sublattice away from vertex zero. In the two remaining coordinates, value at zero and sum away from zero, the last two independent rows have values $(1,L-1)$ and $(1,2L-1)$. The absolute determinant is $L$. Thus wherever $L$ is a unit we can invert on data with final coordinate zero. Every reading or its signed complement uses exactly $L$ entries. Combine with the integral construction for the remainder.

In the archive the sender is multiplied by $L$ to check all products in integers. Its actual unscaled entries include $-1/L$ in row 1. This witnesses the denominator of this construction. The tree argument above excludes **all** alternate solutions in the bad characteristics.

## What changes in the two applications

| Data | Spare rows | Rational minimum | Integral minimum | One obstructing prime |
| ---: | ---: | ---: | ---: | ---: |
| 32 | 2 | 9 | 9 | — |
| 16 | 4 | 3 | 3 | — |
| 156 | 4 | 20 | 21 | 5 |
| 1092 | 4 | 137 | 138 | 137 |

The last entry loses an entire reading at a prime that appeared only because the public lists were split four ways. There is no such gap at lengths two and three with three spares, since the corresponding quotients 52 and 364 are even. For the square at $k=8r$, $c=2$ the unrestricted price $2r+1$ is now sharp on the first $(r+1)^2$ centres for every jump and on the complete ordered spiral through jump five. There is a separate [three-write exclusion](campaign57_shelltwo.md) there.
