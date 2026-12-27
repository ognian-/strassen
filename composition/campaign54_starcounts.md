# Campaign LIV · Counting lists before and after grouping

[Projection theorem](campaign54_projection.md) · [Lifts](campaign54_starlifts.md) · [Previous counts](campaign53_pairing.md#4-counting-and-detecting-inseparable-product-lists) · [Four blocks](../artifacts/campaign54/intact.json) · [Counts and limits](../artifacts/campaign54/starcounts.json)

Keep the binary tensor on named blocks fixed. We count individual lists up to product order only. On the [first branch](campaign54_projection.md), $k$ blocks have one prescribed genuine deletion each, $m=2a$ and $R=7a-k$. Let $d$ record the numbers of edits in row order $00,01,10,11$. Let $s$ give the spare dimensions in the order $T_{00},T_{01},T_{10},T_{11},6,9$, where $T$ denotes the three-bit label missing that corner. Thus
$$
     k=|d|,\quad a=k+|s|,\quad D=|s|,\quad l=m-k=k+2|s|.
$$
The last number counts intact blocks. The actual multiplicities of full labels are $h=(d,0,0)+s$. The split event for grouped lists in the following count means **complete** splitting into six- and seven-product pairs.

## Formulas for arbitrary slack on this branch

Write $G(n)=|\mathrm{GL}_n(\mathbb F_2)|=\prod_{j=0}^{n-1}(2^n-2^j)$, $f(n)=G(n)/n!$ and $B(n,j)$ for the number of $j$-spaces in an $n$-space. Use $G(0)=1$. Index the four edit types by numbers $i=0,1,2,3$ with $\oplus$ denoting exclusive or. At a triple $i$, let $r,t$ be the two ranks in [the spare diagram](campaign54_projection.md#direct-summands), $b=s_i-r-t$, and put
$$
 C_i(r,t)=B(d_{i\oplus1},r) B(d_{i\oplus2},t),\qquad
 A_i(r,t)=G(b)\,2^{b(r+t)+rt}.
$$
Sum over nonnegative $r,t,b$ with the subspace choices possible. At a permutation label use the single choice $(r,t)=(0,0)$ and $C_i=1$.

| Count at fixed $d,s$ | Value |
|---|---|
| Grouped orbits under changes on intact blocks only | $\prod_i\sum C_i(r,t)$ |
| Groupings on the named blocks | $M=G(l)\prod_i\left(\sum C_i(r,t)/A_i(r,t)\right)$ |
| Completely split groupings | $M_0=G(l)/\prod_i G(s_i)$ |
| Individual lists | $L=M\prod_j f(n_j)$ |
| Completely split individual lists | $G(l)\prod_i G(d_i)/(\prod_i d_i!\prod_i s_i!)$ |

Here $n_j$ counts the occurrences of short label $j$ in the following multiset. For each edit include its [six labels](campaign53_pairing.md#4-counting-and-detecting-inseparable-product-lists). For each spare include its full label and the six active rank-one labels from the [two-direction test](campaign54_projection.md#first-restore-the-entries).

The subspaces counted by $C_i$ are $\ker p$ and $\operatorname{im} q$. Once fixed, a stabilizer on the spare space fixes $\operatorname{im}p$ pointwise and acts trivially modulo $\ker q$. In the three consecutive sizes $r,b,t$ its diagonal blocks are $I,U,I$ and all three strictly upper blocks are free. This gives $A_i$. These stabilizers inject into the intact general linear group, since acting trivially there and fixing all edits forces identity. Orbit counting gives $M$. Set all ranks to zero for $M_0$. Each group has exactly its rank in products and every basis of its column space determines the row factors. Dividing by the product order in each group gives the individual count. For the last row choose decompositions of the edit types into lines and of the intact space into assigned lines and planes. At each plane there are $G(2)=6$ distinct seven-product lists for a fixed full label, cancelling its basis divisor. Each single matched pair gives one list. The individual components recover the subspaces, so only permutations within each kind of pair remain to divide out.

For the other one-unit support, with a lone surviving corner $v$ and $a$ genuine single deletions, use $G(a)$ groupings. Take the six-label multiset from $d$ and add one copy of the short unit at $v$ before multiplying by the $f(n_j)$. This follows from [singleton elimination](campaign54_projection.md#one-isolated-entry). In both support rows, reattaching named fully erased blocks makes no change to the counts.

## One unit and the sampling question

With a single spare, there are six choices without a link. At a spare triple $i$ there are
$$
           L_i=2^{d_{i\oplus1}}+2^{d_{i\oplus2}}-1
$$
choices including no link. Only one of the two links can be nonzero. Put $L_i=1$ at a permutation. Every choice gives $G(k+2)$ named groupings. At four blocks and one deletion of type 00 the [rank-drop census](fiftyfour/intact.py) gives the following. Entries on a row are for **one** of the 168 groupings in the indicated orbit.

| Spare label | Link | Individual lists | Connected |
|---:|:---:|---:|---:|
| 6 | none | 81 | 80 |
| 7 | none | 27 | 26 |
| 9 | none | 9 | 8 |
| 11 | none | 27 | 26 |
| 11 | $q$ | 27 | 27 |
| 13 | none | 27 | 27 |
| 13 | $p$ | 27 | 27 |
| 14 | none | 729 | 728 |

Thus 1,008 of 1,344 groupings split. Only 1,008 of 160,272 individual lists split. The [path study](campaign54_exposure.md) fixes individual binary factors throughout.

For a uniform grouping the chance of complete splitting is $6/\sum L_i$. It tends to zero uniformly in $d$ as $k$ grows. For a uniform **individual** list ask the same question about its grouping. Let $n_j^0$ count the six-label occurrences before adding the spare. If $B_i$ is its seven-label set, define
$$
       W_i=\prod_{j\in B_i}\frac{2^{n_j^0}(2^{n_j^0+1}-1)}{n_j^0+1}.
$$
These are products of rational multipliers $f(n+1)/f(n)$ per shared label. The answer is
$$
                         \frac{\sum_i W_i}{\sum_i L_i W_i}.                     \tag{1}
$$
With eight identical edits the two probabilities are about 0.01163 and 0.99999999983. With four of each of two adjacent edits they are about 0.09091 and 0.06250.

**Limit.** Divide the four edit types by the parity of row plus column. If both parity populations tend to infinity, (1) tends to zero. If the two counts in one parity stay fixed at $u,v$ and the other population tends to infinity, the limit is
$$
                              \frac1{2^u+2^v-1}.
$$
In particular all edits in one parity give limit one. To prove this, the sum of $n_j^0$ over $B_i$ is $3k+3d_i$ for a triple, and $2k+2(d_0+d_3)$ or $2k+2(d_1+d_2)$ for a permutation. This follows by the [intersection table](../artifacts/campaign54/starcounts.json). The base-two logarithm of $W_i$ is twice this sum up to $O(\log(k+1))$. Writing $M=\max d_i$, permutation weights are exponentially smaller than the largest triple weight, since
$$
          6k+6M-(4k+4\min(2M,k))\ge k .
$$
If both populations diverge all four triple multipliers $L_i$ diverge. Otherwise even after multiplication by $L_i$ the two fixed-count triples have exponentially smaller weight than the largest triple, and both growing-side labels have the same multiplier $2^u+2^v-1$. This proves both conclusions.

## Connectivity of the individual products

For **any** sequence of profiles $(d,s)$ with $a\to\infty$, the probability of a connected individual list tends to one uniformly. This includes the case where (1) tends to one.

Use [the contraction graph](campaign53_pairing.md#a-criterion-invariant-under-common-basis-changes) on individual products. Both long flattenings have full dimension, so the components give a direct sum of paired block subspaces. The original tensor forces each block projection to preserve the edit type spaces and the intact complement. In a component add the missing coordinate products using bases of those type spaces. The dimension bound applies to each component. Their sum is equality, hence each component again has an even number of blocks and satisfies the same exact bound. The full multiplicities and edit counts add, so the spare dimensions also add.

Write $z=(d,s)$, $G_z=G(l)\prod_i G(d_i)$ and $C(z)$ for the connected count. Decomposing each physical space into an ordered complementary pair of given dimensions costs $G_z/(G_xG_y)$ for $x+y=z$. The components recover those choices. Choosing one distinguished component with its weight $|x|$ gives the recurrence
$$
 |z|\,L(z)=\sum_{x+y=z,\ x\ne 0}|x| C(x)L(y)\,\frac{G_z}{G_xG_y},
 \qquad L(0)=1.
$$
The [checker](fiftyfour/starcounts.py) computes every nonempty profile through five pairs, 3,002 in all. At $d=(1,0,0,0)$ and one spare it recovers the 159,264 connected lists from the independent direct graph test.

For the uniform bound rewrite
$$
 \frac{L(z)}{G_z}
   =\frac{\prod_i N_i(z)}{\prod_i G(d_i)\prod_i G(s_i)}
      \prod_j f(n_j(z)),\qquad
 N_i=G(s_i)\sum C_i(r,t)/A_i(r,t).
$$
Here $N_i$ counts literal pairs of maps $p,q$ with $qp=0$. Putting two such pairs on disjoint coordinates proves $N_i(x)N_i(y)\le N_i(z)$. A split of prescribed shape has probability at most $(L(x)/G_x)(L(y)/G_y)/(L(z)/G_z)$. Use the [basis and shuffle inequalities](campaign53_pairing.md#how-typical-is-a-connected-list) from LIII. The ten label sets, four edited and six unedited, have pairwise intersection at least two, and each set has at least six entries. Consequently
$$
                \sum_j n_j(x)n_j(y)-2\sum_i x_i y_i\ge2|x||y|.
$$
Summing over proper shapes bounds disconnection for $a\ge2$ by $4^{10}(a+1)^{10}2^{-2(a-1)}$. This is an asymptotic estimate. The recurrence supplies exact finite counts.
