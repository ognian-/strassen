# R3 · Directed trees, cuts and clocks

[Campaign R](../campaignR.md) · [Enumeration](trees.py) · [Witnesses and cohorts](../../artifacts/campaignR/trees.json)

## A carrier that retains branch structure

Every finite tree is contractible. Passing straight to the ordinary homology of its symmetric powers loses the branching. Instead use the tree to **produce a polynomial**, then study the topology of its evaluation maps. This reverses the order of the two operations in [the Work2 construction](topology.md).

For non-plane rooted trees including unary nodes, use [Pengyu Liu's tree distinguishing polynomial](https://arxiv.org/abs/1904.03332)
$$
P_{\rm leaf}=x,\qquad P_T=y+\prod_{C\ {\rm child}}P_C .
$$
A frontier either stops at the current internal node or chooses one frontier from each child. Count original leaves by $x$ and internal stops by $y$. This proves the recursion directly. The maximal total degree is the number of leaves, since selected vertices cover disjoint nonempty sets of descendant leaves and selecting all leaves attains it. Thus the [motion theorem](composition.md#6-a-second-way-to-buy-degree) gives a sufficient number of circles by leaf count.

For clarity, the complete-invariant step belongs to Liu. At $y=0$ the polynomial is the monic $x^L$, where $L$ is the leaf count. For internal roots, the constant term in $x$ is divisible by $y$ but never by $y^2$, since the root contributes $y$ and all coefficients are nonnegative. Eisenstein at $y$ proves irreducibility over $\mathbb Z[y]$ for internal trees. The leaf is already irreducible. Equality of two internal polynomials allows subtraction of $y$ and comparison of the multisets of monic irreducible child factors. Induction recovers the rooted shape. The same object is irreducible for ordinary multiplication and visibly composite for root grafting. The operation must be part of any claim of irreducibility.

### When do different trees become indistinguishable?

Enumerate each rooted shape once by taking a multiset of smaller shapes of total size $n-1$. At sizes 1–10 the layer counts are 1,1,2,4,9,20,48,115,286,719. On all 1,205 shapes, independent frontier lists and multiplication give identical polynomials.

| Circles | Residue modulus | Distinct responses through ten vertices | Sizes of first two colliding trees |
|---:|---:|---:|---:|
| 1 | 1 | 509 | 4 and 5 |
| 2 | 1 | 1,188 | 9 and 9 |
| 3 | 1 | 1,205 | 13 and 13 |
| 1 | 2 | 1,156 | 8 and 8 |
| 2 | 2 | 1,205 | 12 and 12 |

These are moment observations **after** applying the tree recursion. Scan in increasing size, retaining all prior observations. A first collision minimizes the larger size. The first equal-size one-circle pair occurs at six vertices. Both have mass four, total leaf exponent five and total stop exponent three. Their second leaf moments are 11 and 13. The archive retains the actual shapes, with an empty list for a leaf.

## An obstruction inside the image of the tree construction

The general polynomial counterexample alone need not be realized by trees. Here is a construction within the tree family, for every modulus $m\ge1$ and order $k\ge1$.

Given $0=s_0\le \cdots \le s_{a-1}<L$, build a spine of $a$ internal vertices. At vertex $j<a-1$ attach $s_{j+1}-s_j$ leaf children as well as the next spine vertex. Attach $L-s_{a-1}$ leaves at the last. Expanding the choices of stopping position gives
$$P=x^L+y\sum_{j=0}^{a-1}x^{s_j}.$$
Split $(x^m-1)^k$ into positive and negative coefficients. Take each side's exponents with their multiplicities, insert one extra zero into **both** lists, sort, and choose $L=mk+1$. The two trees have the same number of leaves and $mk+2+2^{k-1}$ vertices each. Their polynomial difference is exactly
$$y(x^m-1)^k.$$
The differing terms have a common residue vector. All marked moments of order below $k$ coincide by finite differences. At order $k$ in the leaf variable the difference is $m^kk!$. Thus no fixed finite number of motion directions and residue labels gives a complete observer on all these trees. The construction permits unary vertices and yields no lower bound for strictly binary phylogenetic inputs. The code constructs both trees and verifies all 21 cases $1\le k\le7$, $1\le m\le3$.

**A second propagation mechanism.** If distinct rooted polynomials $F,G$ agree through order $b$, form trees with
$$U=y+(y+F^2)(y+G^2),\qquad V=y+(y+FG)^2.$$
Their difference is $y(F-G)^2$. Vanishing order at a sign vertex at least doubles. The construction adds only binary parents and preserves strict binarity whenever it holds in the starting pair. It gives a way to move from a finite collision to an infinite sequence without enumerating further shapes.

The binary starting pair exists. Enumerating all non-plane full binary shapes by leaf number, the first same-leaf collision of unlabelled first moments is at 11 leaves. Both have 37 frontiers, 70 total stop occurrences and 183 total leaf occurrences. The displayed operation produces a 44-leaf pair indistinguishable through order three and separated at four. The [archive](../../artifacts/campaignR/trees.json) records the seed trees. Iteration proves that even within strictly binary trees, no fixed number of **unmarked** circles suffices.

### A stronger obstruction with strict binarity and residue labels together

The preceding power construction can be started for **every** modulus. Here is a direct proof. Write $[A,B]=y+AB$ for binary grafting and $C_1=x$, $C_{j+1}=[x,C_j]$. Take
$$F=C_{m+1},\quad K=x,\quad G=[C_2,C_5],\quad H=[x,[C_3,C_3]].$$
At $x=1$ the comb has value $1+(j-1)y$, so $G$ and $H$ both give $1+6y+4y^2$. They are different trees, splitting seven leaves as $2+5$ and $1+6$. Hence $G-H$ is nonzero and divisible by $x-1$. Also
$$F-K=x(x^m-1)+y(1+x+\cdots+x^{m-1}).$$
Use the four-block interchange
$$[[F,G],[H,K]]-[[F,H],[G,K]]=y(F-K)(G-H).$$
The right hand side is nonzero and divisible by $x^m-1$. Both trees have $m+16$ leaves. Each application of the preceding binary propagation squares the difference and multiplies by $y$. After $j$ applications every residue component has a factor $(X-1)^{2^j}$ in the deflated variable $X=x^m$, since multiplying by this polynomial preserves each residue component. Thus all moments through order $2^j-1$ agree, including mixed moments with the stop variable.

For any $b\ge0$ take $j=\lceil\log_2(b+1)\rceil$. This produces a pair of different strictly binary shapes on $(m+16)4^j$ leaves each with **identical marked cohomology observations** through $b$. It gives an explicit upper bound on the size needed for an obstruction, without claiming minimality. It concerns a fixed observer of the root polynomial. Observing subtrees separately or retaining labels on the leaves changes the problem. The code verifies the starting pair and first lift at moduli 1, 2, 3 and 5. The identity proves the remaining cases.

## A directed dynamical check

Return to the [first-arrival model](../campaign33_rival.md). From a positive odd parent $u$, admit $v=(2^d u-1)/3$ if integral and $v>1$, for $1\le d\le8$. The child is odd and $3v+1=2^d u$ gives its exact delay. Excluding 1 prevents re-entry into the root. Reversing a deterministic map with this convention produces unique paths in the rooted basin. This finite truncation certifies membership only for vertices generated by the specified edges.

Generate all 88 distinct roots through four inverse steps from 1, including 1. At each root take the depth-three inverse tree with the same delay cap. They have five unlabelled shapes and twenty distinct timed shapes. One unmarked circle already separates the five shapes in this particular cohort. Even the full unmarked polynomial loses times, for example at roots 5 and 3013. Their immediate delay sets are odd and even respectively.

| Depth observed | Edge-delay histogram at each level | Entire prefixes of delays |
|---|---:|---:|
| 1 | 4 | 4 |
| 2 | 8 | 8 |
| 3 | 18 | 20 |

**Why the repair works.** The delay at a given parent selects at most one edge. The set of delay words from a root is prefix closed and reconstructs the rooted timed shape as its prefix tree. Forgetting the parent of each delay is a many-to-one projection. If the root value is supplied, iterating the inverse formula along an admitted word recovers its integer endpoint too. Neither the bare polynomial nor a delay word without a basepoint certifies that endpoint. This does not address unbounded convergence.

[Window persistence](../campaign31_persistence.md) and [the phylogenetic work](../campaign32.md) supply different types of information. An unlabeled tree polynomial cannot replace a rooted triplet on named leaves or certify simultaneity in a moving window. The split between level histograms and words is the directed counterpart of the [prefix cut obstruction](cuts.md#cuts-and-observations).
