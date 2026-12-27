# Campaign LV · The first changed zero

[Scope](campaign55_plan.md) · [LIV definitions](campaign54_slack.md) · [Pencil](campaign54_pencil.md) · [Exact tests](fiftyfive/offtarget.py) · [Binary covers](fiftyfive/_offtarget.cpp) · [Archive](../artifacts/campaign55/offtarget.json)

Keep the binary and integral models of $2\times2$ by $2\times m$ multiplication, products $R$, differing cells $k$, changed zeros $z$, and
$$
 D=7R+6k-24m,\qquad g=2(R+k)-7m.
$$
**Slack two still forces $z=0$.** Across all sizes the first possible slack now lies in **3–6**. At two blocks it is exactly six. If three works anywhere, its smallest example needs at least five blocks and a specific isolated opposite entry. The following table describes the remaining possibilities. For these necessary conditions minimize $D$ first and then $m$ among examples with $z>0$. At $D<6$ reduction modulo two preserves every change and product by nonnegativity. The reductions yielding smaller examples below take place over the binary field, so the support classification is for a first binary example. The lower bounds hold integrally as well.

| $D$ | Necessary structure or construction |
|---:|---|
| 2 | Excluded, including arbitrarily many changes |
| 3 | $2a+1$ blocks, $a\ge2$, with $a$ genuine deletions on separate blocks, one opposite wrong loop on another, $a$ intact and $6a+3$ products |
| 4 | A partial permutation with $g=1$, or a common incident block with $g=2$, in the last three rows of the local table below |
| 5 | A partial permutation with $g=1,2$, or a common incident block with $g=2$ |
| 6 | Integral two-block example with $R=6,k=2,z=1$ |

The existence questions at three, four and five remain open. The reduction to the displayed cases uses a rigidity property of **individual products** at exact multiplication rank.

## Replacing one product in an exact list

At $g=0$ on an exact multiplication list, the pairs of factors $S_i\otimes W_i$ are independent. Otherwise absorb a dependence into the input readings to shorten the list. Any nonzero simple tensor in their span uses just **one projective short label**. Indeed exchange it for any basis term used in its expansion. The new basis gives another exact list at equality and all other short labels stay unchanged. By [the pencil theorem](campaign54_pencil.md#exact-equality-and-the-trace-identity) the number of invertible short labels stays fixed. If the exchanged label has rank one, the counts in every projective left and right direction are even, forcing both directions to stay fixed. If the new label is invertible, all terms used in the expansion are invertible. Their output matrices are linearly independent by the same theorem. Comparing their coefficients forces the common label. The transposed assertion holds as well.

Here is the consequence for substitution. Take a block or several blocks with **zero outgoing cross entries**. On the input coordinates of these blocks let the local slices have rank $l$. Kill $l$ products by substitution and project away the blocks on the output. This preserves the rest. If restoring the remaining changed cells one product apiece gives an exact list with $g'=0$, then the discarded diagonal tensor itself has rank at most $l$.

To see this, write the output factors first on the remaining coordinates. The killed products' short-output vectors on those coordinates are combinations of the surviving ones since the input pivot matrix is invertible and the outgoing part vanishes. The surviving short-output vectors are independent even after adjoining the corrections. By the exchange property each nonzero coefficient in a killed vector's expansion uses its own short label. More explicitly, on the discarded inputs let the pivot rows be $b_j$ and write the other input rows as $\sum_j c_{ij} b_j$. This expansion holds on **all** discarded inputs since the outer short-output vectors of the surviving products are independent and the nonpivot slices are combinations of the pivot slices. The equations with zero outgoing part show $c_{ij}=0$ unless $S_i$ and $S_j$ are proportional. Grouping by $b_j$ now gives at most $l$ products on the discarded block. One may transpose throughout. This argument also allows some preliminary corrections to remove a crossing.

## Localizing a smallest obstruction

Suppose $2\le D\le5$ is the first binary slack with a changed zero. Drop fully erased isolated blocks. By minimality none were present. Likewise any block incident to at least five changed cells could simply be projected away, reducing $D$ below zero. If the edits form a partial permutation (at most one per input block and one per output block), use [LIII](campaign53_tradeoff.md#four-observations-with-partially-specified-entries) directly. Since a wrong entry precludes equality there,
$$
                     W=3R-10m+2k=D-2g\ge1 .
$$
We also have $g\ge1$ by the trace identity. This proves the matching bounds in the first table.

Otherwise take a block violating the partial permutation condition. Write $e$ for the number of incident changed cells, including loops once, and $b$ for the smaller of the two crossing counts. Restore the $b$ entries on that side by $b$ products. With that side free of cross entries, use the substitution above, choosing the larger $l$ in a tie. Then
$$
 R'=R+b-l,\quad k'=k-e,\quad D'=D-\Delta,\quad
          \Delta=7(l-b)+6e-24 .
$$
These are upper budgets, allowing a zero product after projection. Among the possibilities with $\Delta\le5$ and a wrong entry incident to this block we obtain exactly the following local types.

| $e$ | $b$ | $l$ | $\Delta$ | Local bit patterns and crossing counts |
|---:|---:|---:|---:|---:|
| 2 | 0 | 2 | 2 | 148 |
| 3 | 0 | 1 | 1 | 4 |
| 3 | 1 | 2 | 1 | 18 |
| 4 | 2 | 2 | 0 | 1 |

[Enumerate](fiftyfive/offtarget.py) every subset of up to four of the sixteen diagonal cells of a block, then distribute the remaining incidence count between the two crossing directions. Compute the two long ranks and the short rank directly. In each retained pattern the **short rank exceeds $l$**, and $g'=g-1$. A violating block with only genuine deletions would have two or three of them, removable at $\Delta=2,1$ respectively while preserving every wrong entry. Hence every violating block has a wrong entry. Since $\Delta\ge0$, minimality forces **all** wrong entries to be incident to **each** violating block.

Suppose first that after removing one such block the remaining genuine deletions are on separate blocks. The exchange property rules out $g'=0$. Therefore $g'\ge1$ and [LIII's equality condition](campaign53_tradeoff.md#equality-and-the-limits-of-the-result) gives $D'\ge 2g'+1$. This requires $D\ge3+\Delta$. If $g'\ge2$ or $D=3$, the only possible local type has two incoming and two outgoing arcs, and $D-2g+2\le1$. Keep one of each and restore the other two. All remaining genuine deletions are isolated. Indeed, any at an endpoint would give another violating block, which would then have to meet all four arcs, exceeding degree four. This matching has $W=D-2g+2$. By [LIV's $W=1$ screen](campaign54_slack.md#first-restrict-the-possible-components), any choice of one incoming and one outgoing must be a reciprocal pair with identical opposite labels. Keeping the same incoming arc and varying the outgoing would require two identical changed cells. This excludes the case.

The only way to leave two or more genuine deletions on the same block for **every** removal is two such blocks, with all wrong entries crossing between them. The local table forces each to have two genuine deletions and one incident cross, since four incident cells with two genuine deletions have no retained type. The two retained stars each have two genuine entries. One uses a single input, the other a single output, with the arc from the latter block to the former. Together their input rank is three. Dropping both costs $\Delta=7\cdot3+6\cdot5-48=3$, leaving $D'\le2$ and only isolated genuine deletions, hence $g'=0$. Yet these two blocks require more than three products.

In fact on their three active input columns and three active output rows the short entries have the form
$$
 \begin{pmatrix} x&s&0\\ y&0&0\\0&u&v\end{pmatrix}
$$
where $x\ne y$, $u\ne v$ and all five short vectors are coordinate units. Three products would require the column space to be spanned by rank-one short-output tensors. Any rank-one column combination involving the first column must include the second and have $s=x$, $u=y$, with the third coefficient zero. But then a combination omitting the first and involving the second cannot have rank one. This contradicts the exchange consequence. It completes the localization proof.

## What survives at three?

Now $g=1$, $W=1$. The [LIV first weighting](campaign54_slack.md#first-restrict-the-possible-components) allows only opposite loops, an opposite cross or a reciprocal opposite pair, with at most one nontrivial cross component. Its second weighting has allowance $5D-3g=12$ above the $99,75$ charges. A cross needs $12.5$ and a reciprocal pair $17.5$. Each wrong loop needs $5.5$, leaving at most two.

To exclude two loops, keep the individual orientations in the six tests $K,J,A,B,C,F$ of [LIV](campaign54_slack.md#price-the-three-survivors-together), adjoining tests 2,3,4 of [LIII](campaign53_tradeoff.md#the-single-product-and-block-calculations) in this order. Number the tests $9o+j$ from zero, with the [eight orientations in code order](fiftythree/tradeoff.py). Put the first loop at input and output zero with short label 3, using **bit indices** here. Take the second at the same or opposite corner, or at an adjacent corner. The two lists of test-index and weight pairs are
$$
 (0,1),(4,2),(5,4),(15,4),(31,2),(32,4),(36,1)
$$
and
$$
 (0,1),(6,4),(13,2),(14,4),(22,2),(23,4),(36,1)
$$
respectively. Every product costs 40, each intact block 136 and each center 24 plus two pivots. One intact and one genuine deletion therefore cost exactly six products. With $a-1$ such pairs, one intact and two wrong blocks remain. The latter three require 376 or 364 units for only nine products, exceeding 360 in both cases. [The archive](../artifacts/campaign55/offtarget.json) gives all label costs.

With just one wrong loop the first list instead gives exact equality. This yields a further restriction. In each positive-weight test choose a minimum-rank completion for each observed product after leaf elimination and descent. Their sum has rank at least the minimum completion rank of the target and at most the sum of their ranks. Equality makes both their images and their row spaces direct sums. In particular every product's observed column space lies in that of the observed target, and likewise on the other side. Restrict on the wrong block, whose observations are unchanged by descent. Of the 240 possible nonzero short labels and two possibly zero local long factors, 49 survive and just twelve are nonzero on both long factors. Their span contains the required block but loses it on removing **any of labels 7, 11, 13** in four-bit mask notation. Thus every such optimal residual requires all three labels. This obstruction uses the same individual-column information as the exchange proof.

## Small exact exclusions

With $a=0$ one isolated opposite loop has short rank four. With $a=1$ substitute the leaf input and output at the single genuine deletion. Removing the center then leaves two full blocks, one twisted by the opposite loop, on at most seven products. Six are impossible by the equality classification. Thus the seven remaining outer products on the two long legs are independent.

Enumerate the 225 binary outer products. Quotient by the four-dimensional span of the short slices and lift every independent triple of quotient classes, deduplicating the resulting seven-spaces. For each space with at least seven rank-one points take all bases from those points and solve for the short labels. There are exactly **four** decompositions. Append one possible central input coefficient and one output coefficient to each term, testing every binary word on each side. At center bit $c$ the new off-diagonal column may carry only short label $c\oplus2$, the new row only $c\oplus1$, from the two leaf substitutions. The center must read one at $c$ and zero at $c\oplus3$. None of the four bases works for any $c$. The [enumerator](fiftyfive/_offtarget.cpp) and [independent contraction of all four bases](fiftyfive/offtarget.py) use the original block and include all zero cells.

Finally, on two blocks the only remaining lower-slack budgets to test are $R=5,k=3$ and $R=4,k=4$. Enumerate all 41,608 and 635,306 choices respectively with a changed zero. The same quotient procedure now needs at most two extra directions. None admits the rank budget. The integral control at six modifies a short coefficient of a product with coordinate long factors in [the six-product pair](fiftyfour/unitcurve.py). All original coordinates are checked.

These tests do not imply additivity of the twisted-block problem across many blocks. The four exterior bases cannot simply be assumed to occur inside a larger list. The next test is to combine the three mandatory labels with the simultaneous pivot restrictions on an arbitrary number of remaining centers, then run the same projection tests on the $g=2$ local cases at four and five.
