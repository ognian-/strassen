# A nestohedron test for the 49-product composition

[Overview](README.md) · [Previous lower and upper bounds](../harmonics/recursive.md) · [Checks](checks.txt)

Keep all 49 products of the repository's recursive four-by-four Strassen scheme. Also request $A(I_2\otimes J)B$ with arbitrary input matrices and a quarter-turn $J$. The earlier bound is 22 through 28 additional products. Here is how to use the nestohedron in an actual search.

## 1. Find the dependencies that matter for this question

Work over the reals in the space of scalar bilinear forms. Let $S$ be the 49-dimensional old product span and $T$ the span of the sixteen new output forms. The earlier calculation gives $\dim(S+T)=65$. For a candidate list of $q$ new products $p_i$ make two column matrices, using any fixed bases in the quotients,
\[
   X_i=p_i\bmod S,\qquad Y_i=p_i\bmod(S+T).
\]
The following is an exact test of **linear readout**,
\[
     \boxed{\quad\operatorname{rank}X-\operatorname{rank}Y=16.\quad}
\]
Indeed $\ker Y$ consists of coefficient vectors which leave no component outside the permitted space. Its image under $X$ lies in the desired 16-space, and $\ker X\subseteq\ker Y$. The difference of ranks measures exactly how much of the request this image supplies. If the test passes, solving the two linear systems yields the readout.

Use the minimal dependencies of $Y$ to generate a building set. Split off zero columns as individually available directions. A nonzero column in no circuit cannot contribute to any successful linear combination, so it can be removed. The other connected components record which products must be considered together for cancellation. To verify this, take a basis of the columns, and write each remaining column in that basis. The resulting fundamental circuit relations span the entire nullspace by elimination of the nonbasis coordinates. They are supported within components. The **actual** component contributions are the images of those relations under $X$, and their span must have dimension sixteen. Two components can supply the same output. Adding their separate dimensions without checking their joint image would give a false positive.

For any cut $U$ the number of independent relations crossing the cut after quotienting by the two locally supported relation spaces is
\[
           r_Y(U)+r_Y(U^c)-r_Y(V).
\]
The same calculation underlay the nine-point example. It can rank candidate groupings. A physical implementation needs a legal scheduling and storage model in addition.

## 2. The known 28-product completion

Let $M$ be the seven-dimensional scalar product span of one Strassen multiplication, $W\subset M$ the four-dimensional ordinary output span and $L$ the four-dimensional inserted output span for the inner problem. We have $M\cap L=0$. Group tensor coordinates by recursion level. Then
\[
        S=M\otimes M,\qquad T=W\otimes L .
\]
The known completion takes each of the seven outer products times four added inner variants. Modulo the inner $M$, those variants form a basis for the image of $L$. Consequently $X$ has rank 28. After also quotienting by $T$, $Y$ is the direct sum of **four copies of the seven columns in $M/W$**, with independent second coordinates. Thus $r_Y=4(7-4)=12$ and $28-12=16$.

The [script](pilot.py) reads the actual seven output vectors. In one block the quotient columns have three parallel pairs
\[
              \{2,4\},\quad\{3,5\},\quad\{6,7\}.
\]
Choosing one representative per pair gives a basis. Column 1 has all three basis coefficients nonzero. These assertions also follow by solving the four ordinary output equations in product coordinates. Explicitly one may choose columns 2, 3 and 6. The relations give $4=-2$, $5=-3$, $7=6$, $1=2-3-6$ in column notation.

There are three pair circuits and eight quartets containing 1 and one element from each pair. The overlap closure consists of seven singletons, three pairs, and the 27 sets containing 1 and a nonempty selection from every pair. This yields 37 building members, 392 vertices and 20 leaf bases per block. The full nestohedron is a product of four such factors. Its 23,612,624,896 vertices are a reason to operate on components and subproblems, rather than enumerate it.

One binary grouping has maximum cut dimension one. Group each parallel pair, then group the four resulting directions in any binary tree. Every nontrivial split of those four directions has ranks summing to four, against total rank three. Individual paired leaves also cost one. Joining whole components costs zero. No binary tree can do better since an individual nonzero column here belongs to a circuit. Thus this successful construction already admits extremely small interfaces in the rank model. Reducing the largest interface alone cannot explain a product saving.

## 3. What to search for next

With 27 added slots the necessary conditions include $r_Y\le11$. If the list is irredundant modulo the old products, $r_X=27$, so equality is required. With smaller $q$ use $q-16$ instead. Losing a direction of $Y$ at the expense of a direction of $X$ gives no gain.

The [earlier separation test](../harmonics/recursive.md) also requires some left factor and some right factor to mix the two recursion levels. At least one product must leave the entire outer space tensored with the locally completed inner eleven-space. Its unwanted part must belong to a dependence in that coarser projection. The two quotients answer different questions.

**Next discriminating experiment.** Allow one independent direction outside the local eleven-space and then two. Compare proposed circuits of those directions with circuits in $Y$. Track the rank of the image in $X$ after each local cancellation. Reject lists with insufficient image or with too many independent unwanted directions for the budget. A positive conclusion requires explicit products and every coefficient of both requested matrix outputs. Separately test legal moves, peaks, and order. A negative search restricted to these two outside dimensions would leave the unrestricted problem open.

This study provides pruning conditions, a factorization of the reference example and an exact decoder test. It does not close the 22–28 interval.
