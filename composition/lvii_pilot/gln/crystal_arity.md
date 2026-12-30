# How many Frobenius eigenlines must be read together?

[The crystalline example](crystal.md) · [Admissibility and the measurement panel](slopes.md) · [The old question about retaining a decision](../../campaign54_bridge.md) · [More labels and the integral projector](primitive.md)

Take the [middle-slice construction](crystal.md#2-a-filtered-module-for-every-middle-slice) with $m\ge3$. The Frobenius eigenvalues are distinct and part of the observations. Assign this same spectrum in two ways to the $m$-subsets $X$. We compare the resulting filtered modules. For a set $S$ of eigenvalues let $V_S$ be their joint eigenspace sum and project along all the other eigenspaces.

| All measurements of the indicated kind on at most $k$ eigenlines | Least sufficient $k$ | Six underlying labels |
|---|---:|---:|
| $\dim\operatorname{pr}_{V_S}(F^1)$ | $m+1$ | 4 |
| $\dim(F^1\cap V_S)$ | $2^m$ | 8 |

**These bounds decide filtered isomorphism in this family.** The same lower examples work with actual absolutely irreducible crystalline representations, with equal labelled determinants on all the proper faces. Taking the complementary set converts either measurement into the other, but changes the number of lines queried. The table counts the largest group that must be measured. A mixed adaptive protocol below both bounds fails on the same pair.

## 1. Minimum supports

Write $K=F^1$. For any matching $M$ of the $2m$ labels into pairs, let $H_M$ be the set of its transversals, one element taken from each pair. The product of the $m$ differences is in $K$ with exactly this support.

Conversely, fix a nonzero $x\in K$, and a coordinate $A$ with $x_A\ne0$. All proper marginals vanish, so inclusion–exclusion gives
\[
  \sum_{T:\ T\cap A=B} x_T=(-1)^{m-|B|}x_A\quad(B\subseteq A).
\]
This forces at least $2^m$ nonzeros. In case of equality there is a unique supporting set $T_D$ with $T_D\cap A=A\setminus D$ for each $D\subseteq A$, with sign $(-1)^{|D|}$ relative to $x_A$. Write $T_{\{i\}}=A-i+f(i)$.

The map $f$ is injective. For distinct $i,j$, sum over the extensions of $A\setminus\{i,j\}$ with $f(i)$ adjoined. If $f(i)=f(j)$ the two singleton deletions contribute $-2x_A$, while the only possible cancellation contributes at most one $x_A$. This is impossible in characteristic zero.

Induct on $|D|$. For each $i\in D$, impose the $m-1$ elements $(A\setminus D)\cup f(D\setminus\{i\})$. By induction the extensions include $T_{D\setminus\{i\}}$. Any other extension adding a member of $D$ has the same sign. The only possible opposite term is $T_D$. Thus $T_D$ contains $f(D\setminus\{i\})$ for each $i$. For $|D|\ge2$ these exhaust $f(D)$. This gives exactly the transversals of the matching from $f$ and proves the assertion. In particular a support of size $2^m$ carrying any nonzero vector carries just one line.

The support-rank tests through $2^m$ therefore recover the family of transversal sets. They also recover the pairs of complementary coordinates. A coordinate belongs to $m!$ such sets. Two coordinates at distance $j=|A\setminus B|$ lie together in exactly $j!(m-j)!$, by matching the four regions of their Venn diagram in opposite pairs. Two different coordinates have identical memberships exactly when complementary.

## 2. From either observation to the same incidence structure

Pass to the unordered classes $[T]=\{T,T^c\}$. The coordinate functionals on $K$ in each class are proportional with sign $(-1)^m$. Distinct classes are independent in pairs by the matching count just proved. Hence projection ranks on pairs already recover the classes.

For each $(m-1)$-set $A$ define
\[
  B_A=\{[T]: A\subset T\},\qquad |B_A|=m+1.
\]
We show that the $B_A$ can be recovered in either experiment.

Call a nonempty collection $Q$ of classes admissible for this paragraph if every transversal set, read on classes, meets $Q$ in either zero or at least two elements. Any support of a nonzero relation among chosen coordinate functionals on distinct classes has this property. Otherwise evaluation on the corresponding product of differences gives just one nonzero term. In particular the $B_A$ have the property by the defining equations of $K$.

Take $[T]\in Q$. The $m!$ matchings crossing $T$ must each cross at least one other class of $Q$. Any other class can cover at most $(m-1)!$ of them. Therefore $|Q|\ge m+1$. In case of equality every other class covers exactly $(m-1)!$, with no overlap. Orient it at distance one from $T$, writing it as $T-i+j$. Its portion of the matching family is exactly the matchings containing the edge $ij$ across $T$. Two such portions are disjoint precisely when the two distinct edges have a common endpoint. A pairwise intersecting set of $m$ edges in a complete bipartite graph is a full star. A common removed element gives $B_{T\setminus\{i\}}$. A common added element gives the analogous block on the complementary side.

Thus the $B_A$ are exactly the smallest nonempty collections satisfying the transversal test. They are also exactly the smallest dependent sets of classes for the projection experiment. The upper bound for dependence uses the signed sum in each defining equation, so no recovery of coefficients from ranks is being assumed.

## 3. Recover the labels

Two distinct blocks $B_A,B_B$ meet in one class if $|A\cap B|=m-2$, in two if $A,B$ are disjoint and in none otherwise. In the first case their union of underlying labels is an $m$-set. In the second the two remaining labels can be allocated to opposite sides in two ways.

Intersection size one recovers the Johnson graph on $(m-1)$-sets. To see directly why its automorphisms come from permuting the $2m$ labels, consider $k$-sets with $2\le k\le m-1$. A clique consists of sets containing a common $(k-1)$-set or contained in a common $(k+1)$-set. Indeed any neighbor of a fixed vertex is a swap, and two such vertices are adjacent exactly when their swaps agree on the deleted or inserted label. The largest cliques have size $2m-k+1>k+1$, so recover the $(k-1)$-sets, their incidence, and their adjacency by nonempty intersection of cliques. Iterate to singletons. Finally the blocks through a complementary class specify all the $(m-1)$-subsets on its two sides, and hence the two sides.

The ambiguity is exactly a permutation of the $2m$ labels and an independent swap in each complementary class. All of these preserve $K$ by monomial transformations. For a within-class swap multiply the two moved coordinates by $(-1)^m$ to act trivially on $K$. Conversely the simple spectrum forces any intertwiner to be monomial, and the rank measurements are invariant under these transformations. This proves both upper bounds.

## 4. A common sharp lower example

Use the involution $w$ in [equation (2)](crystal.md#3-use-exactly-the-old-interaction). It preserves the complementary classes as a partition. Any projection on at most $m$ coordinates has rank equal to the number of classes represented, by the dependence result. All support tests below $2^m$ are zero.

Change the original matching $M$ on its first three pairs to $(0,2),(1,4),(3,5)$ and leave the other pairs unchanged, obtaining $J$. On these six labels the two matchings form a single alternating six-cycle. Consequently $|H_M\cap H_J|=2^{m-2}$. The transversals in that intersection leave $H_J$ under $w$ because the first two labels now belong to different pairs of $J$. The rest of $H_J$ is fixed. So the distinct sets $wH_J$ and $H_J$ have three quarters of their elements in common. Distinct matching supports can agree on at most half, since a common transversal must alternate around each cycle of the union. Hence $wH_J$ is not a matching support. The rank on $H_J$ changes from one to zero in the support experiment, and the upper bound also guarantees a change on some $m+1$ lines in the projection experiment.

At $m=3$ an explicit projection uses the four triples through 02, namely 012, 023, 024, 025. The last two move to 124, 125. The original four functionals have rank three. The new classes, represented with 0 present, give edges $12,23,35,34$ on five vertices. These form neither a star nor a triangle with its disjoint edge, the [two types of block](slopes.md). The new rank is four.

There is also a lower example using only [ordinary integral slopes](slopes.md). Fix any coordinate basis $I$ for $K^\vee$. Swap two entire complementary classes disjoint from $I$. They exist since $n/2-n/(m+1)\ge5$. There is a matching crossing one class but not the other, by the joint count above. Its support loses two of $2^m$ elements and cannot become another matching support. This time the two spectra can even be assigned the same valuation at each coordinate. This version makes no irreducibility claim.
