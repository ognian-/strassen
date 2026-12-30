# The cycles of the six-line degeneration

[Local factors and models](polar_limits.md) · [Sylvester graph and recovery](sylvester.md) · [Triple lattices](segre.md) · [Two-torsion](modtwo.md) · [Exact program](polar_graph.py) · [Smith tables](../../../artifacts/campaign57_pilot/gln_polar_graph.json)

**The question.** Do the twenty-coordinate hidden directions occur in the actual degeneration of the sextic, beyond a shared parameter count? We give an isometric inclusion at every choice of a marked label. Three such choices suffice integrally. Mixing the two types of label has a different obstruction, of index five.

## 1. Keeping the order of the two marks

At $\kappa=\pi$ the ordered graph has one vertex on either side for each of the six labels. There is an edge $i\to j$ for $i\ne j$ directed from the left to the right copy. Its cycle lattice $H$ consists of off-diagonal integer matrices with all row and column sums zero. The swap $\iota$ acts by **negative transpose**. Give unit length to each edge.

The invariant lattice is skew and is the transfer of the ordinary cycle lattice of $K_6$. The anti-invariant lattice is symmetric and is the transfer of
\[
  L=\{x\in\mathbb Z^{\binom62}:\ \sum_{j\ne i}x_{ij}=0\ \text{for every }i\},
\]
using one coordinate per unordered pair. Both transferred forms are twice the original dot products. The ranks are ten and nine. Rational addition of the two subspaces loses the following integral information.

* For any $y\in L$, its reduction is an even-degree graph. Orient Euler circuits to get a skew integral cycle $x$ of the same parity. Then $(x+y)/2\in H$ maps to $y$ under $1-\iota$. Hence $(1-\iota)H=H^-$ and $H/(H^++H^-)\simeq(\mathbb Z/2)^9$.
* Pushforward to $K_6$ has index two. Its image has even total edge parity since all closed walks upstairs have even length. It contains twice the downstairs lattice. Modulo that double, the preceding quotient has size $2^9$ by applying pushforward with kernel $H^-$. This proves sufficiency of the parity condition.

## 2. Which integral form does the Prym carry?

Let $\widetilde J$ be the Jacobian of the ordered curve and $P$ the identity component of the norm kernel. The generic cover is connected étale. Use the principal Prym polarization, for which the restriction of the Jacobian polarization is twice the principal one ([Mumford's formula recalled here](https://arxiv.org/pdf/1902.09410#page=13)). The following calculation works at either split semistable model in [the boundary analysis](polar_limits.md). Write $H$ for the current ordered graph lattice.

Recall three standard facts. The torus character lattice of a semistable Jacobian is the integral graph cycle lattice with **edge length** monodromy pairing ([Baker–Rabinoff, Theorems 2.3 and 2.9](https://arxiv.org/pdf/1308.3864#page=3)). One sees the characters by assigning gluing scalars to the edges modulo vertex rescalings. A semistable abelian variety has a natural pairing of toric characters with the corresponding characters for its dual, with component group given by the cokernel ([Stein, §4.5.1 and diagrams](https://wstein.org/papers/thesis/stein-thesis.pdf#page=88)). A polarized adjoint therefore acts by the adjoint on these lattices. In the case at hand semistability of the Prym also follows by restriction of unipotent inertia on the rational Tate module.

Write $i:P\to\widetilde J$ and $q:\widetilde J\to P$ with $iq=1-\iota$, $qi=[2]$. Then $q=i^\dagger$, since $i^\dagger i=[2]$ and $i^\dagger\iota=-i^\dagger$. On characters $q^*$ is injective and $i^*$ is **surjective**. Here are details for the latter point since the saturation changes the answer at infinity.

The torus kernel of the extension of $i$ to Néron identity components is killed by two, hence finite étale as $p>3$. Over the strict henselization, a geometric two-torsion point lifts to a two-torsion section by étaleness of multiplication by two. Its image specializing to zero has to be the zero section by the same étaleness and separatedness. Injectivity on the generic fibre forces the lift to vanish. Thus the torus kernel is trivial and the character map is onto. It follows that
\[
   q^*X^*(P_{\rm tor})=(1-\iota)H,\qquad
   B_{\widetilde J}(q^*u,q^*v)=B_P(u,i^*q^*v)=2 B_P(u,v),              \tag{1}
\]
where $P_{\rm tor}$ denotes the maximal torus of the connected special fibre. This agrees with the [continuous Prym lattice convention, Definition 2.4](https://arxiv.org/pdf/2607.18134#page=6). At a disconnected dilation locus the image of $1-\iota$ and the whole anti-invariant lattice can differ.

* At zero this gives $L$ with its **undoubled** dot product. The toric rank equals the Prym dimension nine. In the original scale variable, $\kappa=\tau^{-2}$, a uniformizer in $1/\tau$ doubles all lengths. The resulting principal form on $L$ is then the doubled form.
* At infinity after $t^{12}=\pi=\kappa^{-1}$ the graph has six two-edge paths between the main vertices. Its cycles are $A_5=\{\sum z_i=0\}\subset\mathbb Z^6$ with pairing twice the dot product. The swap acts by $-1$. Thus $(1-\iota)H=2H$ has index $2^5$ in $H^-=H$. By (1) the Prym pairing on a basis of its own character lattice is **four times** the ordinary $A_5$ form. Taking half the form on all anti-cycles would give a determinant smaller by $2^{10}$.

| Model | Nonunit Smith factors of the pairing | Determinant |
|---|---|---:|
| At zero, unordered | $6^{[4]}$ | 1296 |
| At zero, ordered | $4,24^{[3]},120$ | 6635520 |
| At zero, principally polarized Prym | $2,4^{[3]},20$ | 2560 |
| At infinity after the twelfth root, ordered | $2^{[4]},12$ | 192 |
| Same model, principally polarized Prym | $4^{[4]},24$ | 6144 |

Brackets denote multiplicity. For the graph entries the program computes the pairing and independently checks the reduced Laplacian ([Raynaud's theorem as stated by Amini, Baker, Brugallé and Rabinoff, §8](https://arxiv.org/pdf/1303.4812#page=49)). For $L$ the unsigned incidence $U$ on $K_6$ has image the vectors of even total, since differences give $e_i-e_j$ and one edge gives total two. Its row lattice has index two in its saturation, so
$\det L=\det(UU^\top)/4=\det(4I+J)/4=2560$. The full Smith factors, including four units, are checked by projecting a basis of the integral kernel onto its free edge coordinates. At zero the orthogonal-sum determinant also recovers the ordered value as $2^{19}\cdot1296\cdot2560/2^{18}$.

## 3. Recovering the triple lattice by marking one vertex

Fix $i$ and call the cycles with zero star at $i$ the sublattice $L_i$. Its five remaining vertices carry the unsigned kernel on $K_5$. By [the projection calculation on triples](slopes.md), restriction of the old integral triple kernel $K$ to triples $iab$ is an isomorphism onto $L_i$. To invert it put the negative of that entry on the complement. The star equations give the pair totals containing $i$. For a pair $ab$ away from $i$ the sum of the edges disjoint from $ab$ on the five labels is $x_{ab}$ by subtracting both star sums from the zero total. Thus the other pair equations hold too. In particular this is an **isometry** for the doubled metric on $L_i$, hence also for the principal Prym pairing in the scale variable of §2.

The star projection $s_i$ fits into
\[
              0\longrightarrow L_i\longrightarrow L
                  \xrightarrow{s_i} A_4\longrightarrow 0.
\]
It is onto by the even-total test on the five remaining vertices. For $z\in A_4$, the rational orthogonal lift has entries $z_j$ on $ij$ and $-(z_j+z_k)/3$ on $jk$. It has squared norm $4\|z\|^2/3$ before doubling. Its integrality is equivalent to $z\in3A_4$, since vanishing of every pair sum modulo three forces every coordinate zero there. Therefore
\[
          L/(L_i+(L_i^\perp\cap L))\simeq(\mathbb Z/3)^4.
\]
This is also the precise cost of splitting compatibly with permutations fixing $i$. In fact a linear equivariant entry on $jk$ is symmetric in $j,k$ and invariant under the other three permutations of coordinates. On a zero-sum vector it must be a multiple of $z_j+z_k$. The star equations force the displayed coefficient. Ordinary integral splitting needs no denominator.

With a second mark $j$ the projection of $L_j$ by $s_i$ is exactly the zero-$j$ part of $A_4$, by the same even-total argument on four vertices. So two such lattices span precisely the cycles with $x_{ij}=0$. A third mark supplies the missing coordinate with coefficient one. **Any three generate the entire lattice.** The calculations above apply using the branch labels. To identify original labels with pentads of the branches one needs a further nontrivial map. The [next calculation](sylvester.md) gives that map, its angles and an integral price of requiring the same decoder under relabelling.
