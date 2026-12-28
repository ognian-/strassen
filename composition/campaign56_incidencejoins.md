# Can sum incidences share the same witness?

[Return layers](campaign56_returnlayers.md) · [Registered tests](fiftysix/return_extension.md) · [Panel](fiftysix/incidencejoins.py) · [Table](../artifacts/campaign56/incidencejoins.json) · [Checks](../test_composition56_incidencejoins.py)

## Where replacing a point by its layer works

Fix a finite diagram with a prescribed first-return layer for each variable. A gate has a relation such as $x+y=z$ or $x-y\in E_c$ and all its incident variables are distinct. A local assignment can be transported by a common unit of a common cyclic grid. This acts transitively on each layer. Therefore the number of local assignments with one specified incident variable fixed is independent of the chosen value. A nonempty gate accepts every value of each single input.

Suppose the bipartite graph of gates and variables is a tree. Root it at a variable. After choosing the root point, each gate directed away from it has a single previously chosen variable. Extend independently down its children. For a gate $g$ with $N_g$ legal tuples and a variable $v$ with domain of size $D_v$ and degree $k_v$, the exact number of global tuples is
\[
             \prod_g N_g\ \prod_v D_v^{1-k_v}.
\]
Multiply the root domain size by one conditional count per gate to obtain this identity. The same proof applies to forests. A freely shared one-point interface really is sufficient. Orientation marks or fixed points on other branches invalidate the symmetry hypothesis.

Two shared points already change the answer. On $E_3$, one gate requires $x+y\in E_1$, another requires $x-y\in E_1$. Each projection is full. A simultaneous solution would require $2x=0$, impossible on $E_3$. The bipartite graph is a square. The missing distinction is whether the points agree. There is a larger family even if every pair of gates shares at most one variable. Choose $p$ variables in $E_p$, one for each vertex of a complete graph on $p$ vertices. On each edge require $x-y\in E_p$, which means inequality. For an odd prime all gate projections are full. There are only $p-1$ values. Removing **any one** edge allows exactly $(p-1)!$ assignments, by identifying its endpoints and taking a bijection on the rest. Hence minimal failure size $\binom p2$ grows without bound. The checks at 3 and 5 use the actual point differences.

## The price of a retained label

For $k$ interface variables on $E_p$ consider all future equality questions on pairs. Equivalence of complete answers is exactly equality of the induced partitions of the named slots. With $q=p-1$, the optimal message alphabet size is $\sum_{i\le q} {k\brace i}$, where the braces count partitions into $i$ nonempty parts. The lower bound is an unequal answer on one pair for any distinct partitions. Number the classes in order of first appearance to attain it. Permitting comparisons with named external points changes the answer to $q^k$. For example one common value has one class before the external tests and $q$ after. Two slots have two classes instead of $q^2$ for $p>2$. This answers the pricing question for these continuations only. An arbitrary additive gate may distinguish two arrangements with the same equality partition.

## Union size and its top interaction

On the ten supplied layers of the [five-vertex comparison](campaign56_returnlayers.md#a-family-of-minimal-relations-of-unbounded-order), let $x_e$ indicate availability. The event that *some* nonempty subcollection closes has indicator
\[
    1-\prod_{C}\left(1-\prod_{e\in C}x_e\right)
\]
over the 37 simple cycles. Accumulating coefficients by union of required edges computes its multilinear representative. On adjoining a new cycle $C$, send the old polynomial $f$ to $f+x_C-fx_C$, reducing squares to first powers. This gives a direct transfer from algebraic set union to the return study. The reverse verification checks every available set.

| Available layers | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Contains a closing support | 0 | 0 | 0 | 10 | 85 | 252 | 210 | 120 | 45 | 10 | 1 |
| Whole nonempty set closes | 0 | 0 | 0 | 10 | 15 | 30 | 58 | 52 | 21 | 6 | 1 |

A forest on five vertices has at most four edges and the numbers by size are $1,10,45,110,125$. The last number counts spanning trees. The top signed difference of the union predicate is $-(1-10+45-110+125)=-51$. The largest minimal requirement has size five, and the degree of the combined binary response is ten. The two integers answer different questions.

## An actual primitive reading

Choose the pairs $(5,25),(3,9),(22,4)$ in thirtieths, lying on the respective layers $6,10,15$. Keep one endpoint in each pair. The eight patterns form a signed population on the middle layer of the six-dimensional Boolean cube, weighted by $(-1)^{\#\text{ second choices}}$. Only the three first choices together close. The response is one. Every observation of fewer than three slots leaves a whole untouched pair whose two contributions cancel.

In the Boolean incidence complex this signed column is the product of the three coordinate differences. Summing its coefficients over all supersets of any two-slot set gives zero, the primitive condition for the lowering map. Thus the geometric decision pairs integrally with a primitive direction. This computation uses ordered pairs. Averaging over all assignments of the slots would kill the direction. At any length $k$, the same paired-slot construction sends a nonzero top difference of a $k$-bit response to a primitive class on $2k$ slots. In particular the union example has such a lift to 20 slots, with response $-51$. The slots are the two choices for each availability bit, with no assertion about a geometric realization of every possible 20-site direction.

## Missing intermediate times

In a complete board a chord arrow $m\to mp^a$ has exactly $a-1$ intermediate layers in its open inclusion interval. Each one by itself decomposes the arrow into two existing contacts. Therefore **all** $a-1$ have to be hidden to forge a cover. If the measured order is inclusion instead, any proper inclusion becomes a cover precisely when every member of its open interval disappears. For example $1\to30$ needs deletion of $2,3,5,6,10,15$ for the inclusion test. There is no direct chord contact to forge in that case. The finite controls exhaust all deletion subsets on five intervals. In a partially observed campaign an apparent cover is a statement about visibility until the interval has been checked.
