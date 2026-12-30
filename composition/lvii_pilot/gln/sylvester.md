# Two systems of six labels and one system of 36 measurements

[Cycle lattice](polar_graph.md) · [Segre signs and pentads](segre.md) · [Mod-two exterior square](modtwo.md) · [Program](polar_graph.py) · [Smith and angle tests](../../../artifacts/campaign57_pilot/gln_polar_graph.json)

The two label sets of the sextic have the same size, but there is no preferred bijection. We can compare their graphs by **incidence**. The resulting 36 lines recover the incidence that defined them, even if their signs are lost. Their measurements also give a test of the price of equivariance. The least integral inverse multiplier is ten, rising to twenty when one decoder must commute with every permutation of the original labels.

## 1. The integral comparison

Use $L$ on the six original letters $i$ and $L'$ on the six pentads $P$, each the unsigned edge kernel of [the preceding note](polar_graph.md). A pentad is a partition of the fifteen edges into five perfect matchings. Two pentads share one matching. Set
\[
          D_{ij,PQ}=[ij\in P\cap Q].
\]
The column at $PQ$ is a perfect matching of the original letters, the row at $ij$ a perfect matching on the new letters. The row rule follows because in each pentad exactly one matching uses $ij$. Both $D$ and $D^\top$ therefore carry one unsigned kernel into the other, since every vector of either kernel has total zero. With $U'$ unsigned incidence on the new letters,
\[
         D^\top D=4I+J-(U')^\top U',\qquad DD^\top=4I+J-U^\top U.
\]
Indeed two distinct columns have inner product one exactly for disjoint pentad pairs. The normalized map $D^\top/2$ is thus a rational isometry on $L$, with inverse $D/2$. Integrally the restrictions in either direction have index $2^9$ and cokernel killed by four.

**Rank at two.** For the alternating square on two disjoint pairs $X,Y$, omitting the remaining pair $Z$, the parity of the sum on a matching is odd exactly when the matching avoids all three of $X,Y,Z$. Count the cross edges between each two pairs. All three counts have the same parity, and in the odd case there is one of each. Thus $D^\top$ takes this square modulo two to the cut of the two pentads containing the matching $(X,Y,Z)$. The even cuts form a four-space. Every one of these generating cuts occurs even when the squares must avoid a particular letter $i$, by omitting the pair containing it.

Conversely the complete graph away from any one $i$ gives a parity class $k_i$ in the kernel of this map. It lifts integrally by putting $+1$ on a pentagon and $-1$ on its complementary pentagon. The six $k_i$ have just the sum relation, since the $ab$ entry of $\sum c_i k_i$ is $\sum c_i+c_a+c_b$. The kernel thus has dimension five. Consequently
\[
   \operatorname{Smith}(D^\top|_L)=1^{[4]},2,4^{[4]},\qquad
   \operatorname{Smith}(D^\top|_{L_i})=1^{[4]},2,                        \tag{1}
\]
where $L_i$ denotes deletion of $i$. For the second claim we have rank four modulo two, and every factor divides four by saturation and $DD^\top$. A lift divisible after applying $D^\top$ by four must have its matching sums all zero modulo four. On a fixed four of the other five vertices all three opposite-pair sums then vanish, by pairing the remaining vertex with $i$. In particular two disjoint edges away from $i$ have opposite values. The graph of disjoint edges on five letters is connected and has an odd cycle, forcing every value even. This rules out a factor four.

## 2. Mixing a letter and a pentad

For **every** $i,P$ the lattice $D^\top L_i+L'_P$ has index five in $L'$. The two five-planes have principal cosines $1,2/3,2/3,2/3,2/3$.

To prove this choose cyclic coordinates on the five letters away from $i$ with the matchings of $P$ given by
\[
           (i,t),\ (t-1,t+1),\ (t-2,t+2),\qquad t\in\mathbb F_5.
\]
Such coordinates exist for any $P$. The stabilizer fixing $i$ of this arrangement is the group of affine permutations of the other five letters since it preserves midpoints. Its orbit has $120/20=6$ members. For $x\in L_i$ write
\[
             r_t=x_{t-1,t+1},\qquad s_t=x_{t-2,t+2},\qquad a_t=r_t+s_t .
\]
These $a_t$ are precisely the five star readings of $D^\top x$ at $P$. Let $C,Q$ be the adjacency matrices at distances one and two on the pentagon. The vertex equations read $Cr+Qs=0$. Since $(C-Q)^2=5I-J$, for any $\sum a_t=0$ the full set of rational solutions is
\[
      r=(2I-Q)a/5+c\mathbf1,\qquad s=(2I-C)a/5-c\mathbf1.
\]
Thus integrality requires and suffices that $(2I-Q)a$ be constant modulo five. Write the reduced vector as $\sum a_t Z^t$ modulo $(Z-1)^5$. The operator $(1-Z^2)(1-Z^{-2})$ adds two to the order at $Z=1$, and constant vectors are multiples of $(Z-1)^4$. Since the sum already vanishes the **one missing condition** is
\[
                          \sum t a_t\equiv0 \pmod5 .
\]
It has index five. The star map on the whole target lattice is onto with kernel $L'_P$, proving the claim. The squared norm is $3\|a\|^2/5+10c^2$ by the two adjacency identities. On the orthogonal complement to the kernel $D^\top$ gives squared norm $12\|a\|^2/5$, while the squared distance to $L'_P$ is $4\|a\|^2/3$ by the star lift. This gives the four equal nontrivial cosines.

## 3. Identifying the common lines

Let $H_{T,P}$ be the [earlier sign matrix](segre.md). In $L_i$ set
\[
        X_{iP,ab}=H_{iab,P}\ \ (i\notin ab),\qquad X_{iP,ib}=0.
\]
Every such vector is a signed pentagon, since its ten nonzero entries are signs with zero unsigned degrees. It is the generator of the kernel of the mixed star map from §2. Indeed the affine permutation multiplying by two about $t$ preserves the pentad, exchanges the other two pairs and is odd. The sign convention therefore gives exactly opposite entries there. Thus $D^\top X_{iP}/2$ is the corresponding primitive signed pentagon on the new letters up to sign. It lies in $L'_P$, maps back to $2X_{iP}$ under $D$, and has the required primitive norm. In particular the intersection of $D^\top L_i$ with $L'_P$ consists of **twice** the multiples of that target pentagon.

Write $X$ for the matrix of the 36 columns in the fifteen edge coordinates. At fixed $i$ their Gram matrix is $12I-2J$ by complementing triples. They generate a lattice of index sixteen in $L_i$. Its Gram determinant on five independent columns is $12^4\cdot2$, while $L_i$ has determinant $\det(3I+J)/4=162$. All columns agree modulo two, so the inclusion has Smith factors $1,2,2,2,2$. Hence the 36 columns together generate
\[
    S=\{x\in L:D^\top x\in2L'\}
      =L\cap(D/2)L'
      =\{x\in L:\langle x,L\rangle\subseteq2\mathbb Z\}.
\]
Indeed they contain $2L$ in their span since three deletions suffice, and their reductions generate precisely the five-space of §1. Each $k_i$ pairs evenly with all of $L$ by the total and degree equations. These exhaust the radical by [the Gram Smith form](polar_graph.md). Thus $S\subset L$ has index sixteen, and $D^\top/2$ interchanges $S$ and its analogue on the other side integrally.

## 4. Recovering a known graph from the angles

With the signs above the Gram entries are
\[
 \langle X_{iP},X_{jQ}\rangle=
 \begin{cases}
 10 & (i,P)=(j,Q),\\
 -2 & \text{exactly one label agrees},\\
 -6 & i\ne j,\ P\ne Q,\ ij\in P\cap Q,\\
  2 & \text{otherwise}.
 \end{cases}                                                         \tag{2}
\]
One proof is the [finite certificate](polar_graph.py) computing all 630 unordered pairs from the signed products of differences. It gives 180, 90 and 360 pairs in the three off-diagonal rows. This completely specifies the fixed six-letter assertion. One can also fix $i,j$ and permute the other four letters, using that on their edges $X_{jQ}$ is the negative of $X_{iQ}$ on the opposite edge by complementation.

Join lines when the absolute inner product is six. This recovers **the Sylvester graph**. Its vertices are the 36 pairs of an ovoid and a spread in the generalized quadrangle of order two. In our coordinates the points are edges of $K_6$, the lines are matchings, the ovoids are the six stars and the spreads are the six pentads. The adjacency is precisely the [classical construction described by Brouwer](https://aeb.win.tue.nl/graphs/Sylvester.html). For an independent check let $A,B,R$ be the three zero-one matrices for entries $-6,2,-2$ respectively. Multiplication gives
\[
      A^2=5I+B,\qquad AB=4A+2B+4R,\qquad AR=2B+R .
\]
So the intersection array is $(5,4,2\,;\,1,1,4)$. Distance three is the grid relation. Recover its six rows and six columns as the maximal cliques. This recovers both label sets up to exchange and relabelling. The edges between any two columns now recover the matching they share. **Signs are unnecessary for this reconstruction.** The Gram matrix itself satisfies $AX^\top X=-3X^\top X$. Thus the nine-dimensional embedding is the least-eigenvalue space of this classical graph.

## 5. The price of an equivariant decoder

Use the half-correlations $C x=X^\top x/2$ on $L$. They are integral by §3. They obey
\[
                         XX^\top x=40x,\qquad XCx=20x .
\]
Indeed the contribution at fixed $i$ is twelve times projection onto $L_i$. Summing their projected squared norms gives $(6-2\cdot4/3)\|x\|^2$ by the star-lift formula.

Allow a decoder on **all** of $\mathbb Z^{36}$ with values in $L$. Require its composite with $C$ to equal $m$ times the identity, $m$ a positive integer. Its minimum $m$ is **10**. The Smith factors of $C$ are $1^{[5]},2^{[3]},10$. To see this in an integral basis with Gram matrix $G_L$, the columns of the transpose map generate $G_L S/2$. Since $G_L S=G_L L\cap 2\mathbb Z^9$, in Smith coordinates replace unit factors by two and then halve all factors. The largest factor is exactly the minimum multiplier by integer diagonalization.

Now require the decoder to intertwine the edge action with the signed permutation action on readings, with the sign given by the sign of the original permutation. This is precisely how the columns transform. A column at $(i,P)$ must be invariant under affine translations on the other five letters and reverse under multiplication by two. Translations force all entries at $i$ equal and constant values on each distance among the other five. The sign reversal kills the first value and leaves two opposite values. Thus the column is an integral multiple of $X_{iP}$. Transitivity forces a common multiple. The optimum is therefore **20**. These multipliers price a linear extension to arbitrary integer readings. A promise that readings already lie in the image of $C$ changes the task.

The finite maps here concern the lattices of the degeneration. They give no automatic isogeny of smooth Prym varieties and no assertion that local automorphic forms carry this integral decoder.
