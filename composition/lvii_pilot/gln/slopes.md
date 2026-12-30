# Which readings decide weak admissibility?

[Filtered model](crystal.md) · [Isomorphism](crystal_arity.md) · [Cyclic offsets](slope_offsets.md) · [Computation](slopes.py) · [Certificate](../../../artifacts/campaign57_pilot/gln_slopes.json)

We know the total Newton number. We want to decide if the inequalities on **all** invariant subspaces hold. The input is a vector of nonnegative rational valuations on the simple Frobenius spectrum, indexed by subsets. We can assign any such valuations using a common finite extension containing the indicated prime roots and distinct unit tags. The first step of the filtration is the kernel of the unsigned down map in [the crystalline example](crystal.md#2-a-filtered-module-for-every-middle-slice), and monodromy is zero. The claims concern this particular family of filtered modules.

At six labels the total is five. The minimum size of a fixed panel depends substantially on the allowed readings and prior knowledge.

| What is available first | What can be bought | Rational profiles | Nonnegative integer profiles |
|---|---|---:|---:|
| Total | Pair marginals | 14 | 14 |
| Total and singleton marginals | Pair marginals | 9 | 9 |
| Total | Aggregate affine offsets, changing the cyclic start | Insufficient even with singletons | 5 |
| Total and all six offsets | Pair marginals | 11 | 0 |

All integer lower bounds here already hold for zero-one profiles. The [offset comparison](slope_offsets.md) uses exactly the prior Collatz readings. The thresholds concern fixed measurements. They count neither the cost of obtaining the valuations nor the complexity of constructing a representation.

## 1. The complement totals are necessary and sufficient

Write $X$ for the middle $m$-sets on $2m$ labels and $d=\binom{2m}{m}/(m+1)$ for the dimension of $K$. Write $x_T$ for valuations of total $d$. For each complementary class put $w_{[T]}=x_T+x_{T^c}$.

For any $S\subseteq X$, $K\cap E^S$ depends only on the complementary pairs **fully** contained in $S$, since its elements satisfy $z_{T^c}=(-1)^m z_T$. Consequently the simultaneous inequalities $x(S)\ge h(S)$ are equivalent to the tests on unions of complete pairs. These use only $w$. Also every admissible $w$ has $w_{[T]}\le1$ by testing the complement of that pair. The two coordinate functionals have rank one there on $K$.

**For every fixed rational linear observation $F$, deciding the inequalities on the rational domain is equivalent to determining $w$.** To prove necessity, suppose a rational direction invisible to $F$ and to the total increases one of the $w_{[T]}$. The cap at that class has an admissible, strictly positive rational equality point. Here is why.

Choose a basis of coordinate functionals on $K$ containing one member of the class. Its zero-one indicator is admissible, since a vector supported on $S$ can be read back from just the selected members of $S$. Average all such indicators, allowing either representative of the designated class. Every coordinate occurs in some such basis. The only proportional pairs are complements by [the matching count](crystal_arity.md#1-minimum-supports), so one can extend the desired independent pair of functionals. Every basis in the average takes just one member of the designated class. This proves positivity and equality at the cap. A small positive perturbation in the invisible direction now violates the cap, with all entries still nonnegative. This proves necessity.

Thus arbitrary rational linear readings need exactly $|X|/2-1$ scalars in addition to the known total. At six labels the cap point has weights $1/2$ on the two distinguished triples and $2/9$ on each other triple, by the transitive action of the stabilizer on the other nine classes.

## 2. A parity boundary for the face readings

Let $M_A=\sum_{T\supset A}x_T$. All the proper marginals are determined by those at level $m-1$, by summing and dividing. For odd $m$,
\[
 w_{[T]}=\sum_{A\subsetneq T}(-1)^{|A|}M_A
 =\sum_{|B|=m-1}\frac{(-1)^{|B\cap T|}}{m\binom{m-1}{|B\cap T|}}M_B .
\]
The first formula is inclusion–exclusion for $x_{T^c}$. For the second, the coefficient at intersection size $j$ is
$\sum_{k\le j}(-1)^k\binom jk/(m-k)$, obtained by distributing each lower face over its extensions. Integrate $(t-1)^jt^{m-1-j}$ from zero to one to evaluate it.

* **Odd $m\ge3$.** Any $\binom{2m}{m-1}-1$ of the top proper marginals suffice. Their sum including the missing one is $md$. If two distinct faces $A,B$ are omitted, vary them by $+1,-1$. The down map has full row rank, so this has a rational lift with total zero. Choose $T\supset A$ with $1\le |B\cap T|\le m-2$. If the faces are disjoint, add a member of $B$. Otherwise add a label outside their union. The two coefficients in the formula are different. The cap construction proves insufficiency.
* **Even $m\ge4$.** All proper marginals together can fail. The matching interaction is invisible to them, and now the complementary entries have the same sign. Hence it changes a complement total. Apply the same cap construction.

At an interior valuation these hidden directions can preserve admissibility and still change the filtered system, as in [the sharp gap calculation](crystal_gap.md). The decision and the isomorphism problem have different sufficient observations.

## 3. Six labels give a five-vertex graph

In this section and the [offset note](slope_offsets.md) use labels **1 to 6** in chronological order. Each complementary pair has exactly one representative $1ij$. Identify it with edge $ij$ of the complete graph on labels 2 through 6. Write $A$ for the five by ten **unsigned** vertex-edge incidence matrix. The equations defining $K$ on the fifteen pair marginals reduce to
\[
  y_{ij}=z_{1ij},\qquad Ay=0,\qquad z_{(1ij)^c}=-y_{ij}.
\]
Indeed the equations at $1i$ are exactly $Ay=0$. The sum of the edges disjoint from $ij$ is $y_{ij}$ by the zero total and the two zero vertex sums. This gives the other equations and proves the converse.

For an edge set $H$ we therefore need
\[
 w(H)\ge |H|-\operatorname{rank}A_H.
\]
The unsigned incidence rank of a connected component is its number of vertices, less one exactly for a bipartite component. A left null vector has to alternate sign on every edge.

With $w\ge0$ and total five, the following **40 tests** suffice.

* Each of ten edges has weight at most one.
* Each of fifteen four-cycles has weight at least one.
* Each of fifteen four-edge sets consisting of a full star or a triangle with its disjoint edge has weight at most three.

Each is a required inequality, using the complement in the first and third rows. For the converse, a dependent graph of at most five edges contains a four-cycle and has nullity one. On six edges the only nullity-two graphs are a complete four-vertex graph with an isolated vertex or a complete bipartite graph on parts of sizes two and three. The complements are just the third row. For other six-edge sets, edge caps outside give the needed lower bound of one. At seven or more edges the rank is five, and the caps outside suffice.

### Ordinary integer weights and an integral basis

Any admissible integer input has five ones, no two complementary. Projection to these five coordinates must identify $K$, since the zero-weight coordinates alone have allowed intersection dimension zero. Conversely such a projection gives all the inequalities by injectivity. Thus the five **unselected edges** must have independent unsigned incidence columns. They form a connected graph with precisely one cycle, of odd length. Indeed each component would have to contain an odd cycle and there is room for only one such component. There are 12 five-cycles and $\binom53(9+6)=150$ ways to attach the two remaining vertices to a triangle. This gives **$162\cdot2^5=5,184$** admissible choices among the 15,504 binary profiles of weight five.

These are the bases of a familiar regular matroid, up to duality and the two choices of representative. In the basis of cycle edges $e_i=\{i,i+1\}$ with indices on a five-cycle, the incidence column of the chord $\{i-1,i+2\}$ equals $e_{i-1}-e_i+e_{i+1}$ in edge coordinates. This is the cyclic representation of [$R_{10}$](https://doc.sagemath.org/html/en/reference/matroids/sage/matroids/database_matroids.html#sage.matroids.database_matroids.R10) in the [catalogue implementation](https://github.com/sagemath/sage/blob/develop/src/sage/matroids/database_matroids.py#L1416-L1468). The dual has the same form by exchanging the two sets of five columns and reversing column signs.

All of these projections from the **integral** kernel onto a basis are isomorphisms over $\mathbb Z$. Each invertible five-column incidence minor has determinant $\pm2$ by pruning leaves and computing the determinant on an odd cycle. The column lattice is contained in the even-sum lattice of index two, so each such minor already generates the whole column lattice. Arbitrary integer values on the selected edges extend uniquely by solving on the other five.

There is a useful prime-sensitive caution. In the column order $1ij,(1ij)^c$, the original fifteen by twenty matrix has blocks $[A,0]$ over $[I,B]$, where $B$ records disjoint edges. Clearing $A$ leaves $-AB=-2(J-A)$, with $J$ rectangular and all ones. Here $J-A=(J_5/2-I)A$, whose nonzero maximal minors therefore have absolute value three. The Smith factors of the original down map are $1^{[10]},2^{[4]},6$. Taking a raw kernel after reduction gives dimension ten at two or six at three. Reducing the saturated characteristic-zero kernel gives dimension five in both cases.

## 4. Which labelled pairs must we ask for?

Write $m_{ij}=M_{ij}$ and $n_i=M_i$. Each pair lies in four triples. The six pairs internal to the sides of $T\mid T^c$ have total reading $5+2w_{[T]}$, since every other triple uses exactly one of them. The 14-reading upper bound follows again. To see the lower bound even for binary inputs, the two types of missing pairs have the following witnesses. Each entry is a list of the five coordinates of weight one.

| Unseen pairs | Admissible | Inadmissible |
|---|---|---|
| 12, 13 | 134 135 245 356 346 | 124 125 345 356 346 |
| 12, 34 | 134 234 456 125 135 | 123 124 456 125 135 |

In each case the indicated pair counts change by $+2,-2$ and no other pair count changes. The right-hand profile uses both representatives of a split. Thus all fifteen readings protect against one erasure, but cannot always correct even one unknown wrong reading.

With singleton totals supplied, **the graph of omitted pairs** may have any number of tree components and components with just one odd cycle. This exact rule follows from $\sum_{j\ne i}m_{ij}=2n_i$. In these components the incidence columns are independent and the missing edge counts can be recovered. Six edges can be omitted, for instance a triangle with three attached leaves. This costs nine further readings.

Every dependence contains one of the following supports up to relabelling. A minimal dependence has no leaves and is connected. An even cycle is already dependent. In its absence, two independent cycles must be odd and either meet in a vertex or be joined by a path, since three internally disjoint paths between two vertices contain an even cycle. On six vertices these give just the last two rows. In each row the two profiles have identical singleton sums and differ on precisely the listed pairs.

| Differences | Admissible | Inadmissible |
|---|---|---|
| 12 14 23 34 | 123 124 126 145 235 | 123 124 125 126 345 |
| 12 16 23 34 45 56 | 123 124 136 145 235 | 123 124 125 134 356 |
| 12 13 14 15 23 45 | 124 125 145 234 235 | 123 124 125 245 345 |
| 12 13 14 23 45 46 56 | 123 126 135 245 346 | 124 134 156 235 236 |

The same unsigned incidence rule now controls two distinct tasks. On five vertices it identifies the coordinates on which hidden states can be read. On six vertices it identifies which lower-order readings may be dropped.
