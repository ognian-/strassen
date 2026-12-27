# Campaign LIV · When a calibration can also be wrong

[Observation model](campaign54_foresttests.md) · [Row tests](fiftyfour/_multiaxis.py) · [Exact check](fiftyfour/forestfault.py) · [Cases and examples](../artifacts/campaign54/forestfault.json)

Keep the positive base $L$ correct. The instrument supplies six labelled singleton values and **all fifteen four-axis values**, in base units. Allow up to two edges on the six labelled axes. Equal observations must determine the whole matrix. The following prices are for additional reliable pair readings. They apply with either normalization convention.

| Possible defects | Further readings needed |
| --- | ---: |
| One missing singleton at a known position and one arbitrary wrong four-set | 0 |
| One arbitrary wrong singleton at an unknown position and one four-set erased at a known position | 0 |
| One arbitrary wrong singleton and one arbitrary wrong four-set, both locations unknown | **3 adaptive or 5 fixed** |

A binary reply computed from a bad calibration can have many descendants. The comparison uses the unrounded numbers directly. There is no independent lie budget on all the induced threshold bits.

## How to certify the only ambiguities

Write $d_i=1+C_{ii}$ and use the nonnegative sign convention for $C$. For a subset $S$, the logarithm of $V_S$ starts with $\sum_{i\in S}\log d_i$. Each pair $e$ inside one component subtracts a positive number
$$
 b_{ij}=-\log(1-C_{ij}^2/(d_i d_j)).
$$
For a connected triple $T$, add $c_T$ if the whole triple occurs. Here $0<c_T<\min_{e\subset T} b_e$.

To check both strict inequalities let $x,y$ be the two squared edge correlations in $I+C$, and put $u=C_{kk}/d_k$ at the centre. The squared endpoint correlation is $z=xy/u^2$, with $x,y<u<1$. After division by the singleton prediction, the determinant exceeds $(1-x)(1-y)(1-z)$ by
$$
 \frac{xy}{u^2}\big((1-x)(1-y)-(1-u)^2\big)>0.
$$
It falls strictly below each product of two factors. The gap is the squared difference between the remaining correlation and the product of the other two. For instance the gap to $(1-x)(1-y)$ is $(\sqrt z-\sqrt{xy})^2$. No gap is zero since dividing by the increased diagonal strictly contracts the intervening product. Taking logarithms proves the claim.

Thus a triple contributes losses with strictly positive coefficients on the following four columns of a fifteen-row table,
$$
  [e\subseteq S]\quad(e\subset T,\ |e|=2),
  \qquad (|S\cap T|-1)_+.
$$
Use $b_e-c_T$ on each pair column and $c_T$ on the last column. A two-vertex component uses just its single pair column. This positive linear system is a relaxation. The individual coefficients must still come from a common matrix.

Compare two candidate models that agree on all except possibly two four-set readings. In the case of identical diagonals the distance-three argument for the [full values](campaign54_foresttests.md#retain-the-values-at-the-original-questions) gives equality. Otherwise mark the first differing diagonal, labelled $i$, and orient the comparison so its log increases. There can be at most one other differing diagonal $j$. Allow both signs for its change.

For each choice of component partitions and two omitted four-sets, write equality of the remaining thirteen rows with the two sets of loss columns on opposite sides and the signed singleton columns. Every unknown coefficient is strictly positive. A nonzero weakly one-signed equation, including an equation obtained by integer row operations, rules this out. The [elimination](fiftyfour/_multiaxis.py) uses row gcd reduction and permutations of the unmarked vertices. A smaller disagreement set may be padded to size two.

| Differing diagonals | Cases after permutations | Immediate signs | After elimination | Survive the linear test |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 7,256 | 7,237 | 15 | 4 |
| 2 | 65,678 | 62,408 | 3,266 | 4 |

The [eight exceptions](../artifacts/campaign54/forestfault.json) give the following exact restrictions on any genuine ambiguity.

**One differing diagonal is impossible.** The linear test leaves only the same connected triple on both sides containing $i$. For a fixed triple each of its pair values appears with two known outside singletons three times, and the full triple with one outside singleton three times. They must therefore agree in both models. Write the triple as $1,2,3$ with only $d_1$ varying. The retained pair values force
$$
 b=C_{12}=\sqrt{d_1d_2-V_{12}},\quad c=C_{13}=\sqrt{d_1d_3-V_{13}},
 \quad z=C_{23}=\sqrt{d_2d_3-V_{23}}.
$$
The derivative of the triple determinant along this variation is
$$
 -(d_2-zb/c)(d_3-zc/b).
$$
At both admissible ends the factors are at least one by the product rule for correlations of $C$. The ratio $b/c$ is monotone between them since its square is a fractional linear function. Both factors stay positive. Strict decrease contradicts equality of the triple determinants. This removes all four linear exceptions.

**Two differing diagonals force two specific disagreements.** In all four residual cases there is a third label $k$. The omitted four-sets must be the complements of $ik$ and $jk$. The partitions either have the same triple $ijk$ or use respectively the edges $ik$ and $jk$, possibly with the same disjoint edge on the outside. In particular every pair joining just one of $i,j$ to an outside vertex has a different value in the two models. The four-set discrepancies must occupy *both* positions. Otherwise one could pad a smaller discrepancy with a different omitted position, contradicting the list. This proves the two zero prices.

Here is a decoder. Enumerate the suspected error slots and component partitions. Exclude nonpositive readings at trusted slots. If the suspect singleton lies in a triple, take the three pair values and triple value from the repeated restrictions above. Solve the determinant equation for the unknown diagonal, squaring once to eliminate the square root and checking the original conditions. The squared equation is quadratic with a nonzero leading coefficient $(d_2d_3-z^2)^2$. Otherwise use the remaining linear log equations to infer the suspect diagonal. If a valid solution exists they determine this coordinate. Indeed, any kernel direction moving the coordinate would preserve strict positivity of the losses for sufficiently small displacement, creating a one-diagonal exception with this same partition. The enumeration excludes those. Rational row operations on logarithms can be executed as products of rational powers of positive values. Reconstruct as in the fifteen-reading decoder with the resulting diagonal and check the whole transcript, the inverse support and positive definiteness. Retain distinct admissible matrices. This gives at most one per suspected singleton position. The argument assumes exact comparisons and gives no stability guarantee.

## Why the answer is five or three

Every surviving pair of models differs in its erroneous singleton locations $i,j$ and has distinct erroneous four-set locations. Encode a four-set location by the excluded pair. The two locations are $ik,jk$ in some order. They meet in $k$. A family of at least four distinct pairwise incident edges is a star, since an edge departing from the common centre of two edges must close their triangle. Its leaves must be the singleton error locations. Indeed the symmetric difference for candidates $i,j$ is $\{i,j\}$. With at least three star edges the two comparisons involving $i$ identify its leaf. There are at most five candidates.

If four or five candidates survive, ask the value on two leaves. It separates these two candidates from all others, by the outside-vertex distinction above. In either branch at most three remain. With two or three candidates any query distinguishing a chosen pair drops at least one candidate. Thus three questions suffice.

For necessity take $L=1$, choose $k$, and let $i$ be any of the other five labels. Give $C$ diagonal one except $C_{ii}=9/8$, and a single off-diagonal magnitude $C_{ik}=1/2$. In the original signed basis use $-1/2$. Then $\det C=7/8$ for all five. The measured value on any subset is $2^{|S|}$ times $17/16$ if $i$ occurs without $k$, and $2^{|S|}$ otherwise. Report 2 on every singleton. Report 17 on every four-set missing $k$, and 16 on the others. Each model disagrees only at singleton $i$ and the complement of $ik$. Every further subset reading gives at most two values on these five models. Two adaptive questions cannot suffice.

For a fixed set of reliable pair tests, write $N$ for neighbors in its test graph. The exact requirement is
$$
 |(N(i)\cup N(j))\setminus\{i,j\}|\ge2\qquad(i\ne j).
$$
If it fails one can choose $k$ so that no test separates the corresponding two models of the example. If it holds a test always reaches outside $i,j,k$, proving sufficiency. With an isolated vertex all other vertices must have degree at least two. Five edges then require a five-cycle. Without an isolated vertex, each leaf must have a neighbor of degree at least three and no two leaves can share a neighbor. The degree sum is at least twelve. Hence five edges are optimal and there are exactly $6\cdot12=72$ labelled minima. [Enumeration](fiftyfour/forestfault.py) checks all simple panels through size six and all compatible error-location assignments.

## A different purchase with all pair values already in hand

Suppose instead the original panel consists of the six singleton and fifteen **pair** values with one possible error in each list. The correct diagonal is still determined. If one diagonal differs, the larger model needs a nonzero inverse entry at every other axis where the pair value agrees, hence at least three neighbors, impossible. If two differ, at least two disagreements occur between each changed axis and the other four. These two sets of pairs are disjoint. To recover the diagonal, try each suspect singleton and pair, infer a missing $d_i$ as the maximum of the remaining $V_{ij}/d_j$ at the trusted neighbors, then check consistency. At most two neighbors belong to its own component.

With reliable pairs this suffices for full recovery. One bad pair can still erase the only edge with unknown normalization. Even with known normalization a common all-zero correlation transcript can hide which single edge was erased. In contrast the four-set design uses the overlaps proved above. Faults in the base, or a demand that all auxiliary tests also be unreliable, would require separate prices.
