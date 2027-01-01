# LX · Recovering a conic from one side

[Joint question](campaign60_batch.md) · [Prediction log](sixty/batch.md) · [Golden panels](sixty/batchreturn.py) · [Recovered labels and weights](../artifacts/campaign60/batchreturn.json) · [Checks](../test_composition60_batch.py)

**Fix either one of the two matrix lists in the [golden solution](campaign59_pentagon.md), without specifying anything about the opposite side except the four-site equation. The other matrix list is then forced up to simultaneous conjugation.** Use multiplier five as in the original tables, or divide the unknown side by five when targeting one. This holds over $\mathbb Q(\sqrt5)$ and over $\mathbb F_9$ after reduction, including after field extension. It concerns the products of the site vectors, so it leaves the separate reciprocal scalings of their factors free.

The operational lesson for rational solutions is the [second result below](#the-first-nonscalar-rational-case). With scalar responses fixed, five and six addresses carry a determinate test. Seven may require one more projection. This is separate from the [two-block release count](campaign60_bridgewalk.md).

## Inverse data

Let $P$ denote the given list and $Q$ the missing one. Write $M=P H$, flattening the seven-by-seven matrices into columns. A scalar group on the missing side must give a vector $q$ supported on that group with $Mq=I_7$. Put $V=\ker M$. In any completion the space
\[
             W=\{(\ell(Q_y))_y:\ \ell(I_7)=0\}
\]
is contained in $V$, of dimension $d_Q-1$. Its columns in a row basis record $Q_y$ modulo the identity. If $q$ is a scalar pair at $y,z$, its contrast $q_z e_y-q_y e_z$ defines a vanishing equation on $W$. Every relation within a group or at a known empty slot gives such an equation.

Here are the exact one-sided results in **both orientations and both fields**. The `inverse` routine is supplied only the known matrix list. The original missing matrices are used afterwards for checking.

* $M$ has rank eight. No column is zero or proportional to the identity. In a row basis of $V$ the sixteen evaluation columns are nonzero and pairwise projectively distinct.
* Solve on every one of the 120 unordered address pairs. Exactly five work, with unique nonzero weights and disjoint supports. On the six remaining addresses exactly ten triples work. They are all the triples avoiding zero, so none are disjoint.
* Any one of the five contrasts cuts $V$ down from eight to seven dimensions. All five cuts give the **same** space. Its evaluation columns have one zero at the origin, the five original pairs as proportionality classes of size two and five classes of size one. The last five span a three-space and determine a nonsingular conic in its projective plane.
* Project the five labelled points in increasing address order from the first of them onto its pencil of lines. In coordinates where the first three are the coordinate points, the cross-ratio convention is $B_4 C_5/(B_5 C_4)$ using the second and third coordinates. In all four tests it is $1-\varphi$, where $\varphi^2=\varphi+1$. The ordered points alone recover the quadratic generator. In particular no basis change can realize those five labelled points over the smaller field.

| Forgotten side | Recovered conic addresses | Nonzero scalar pair supports |
|---|---|---|
| Rows | $1,5,6,9,11$ | $(2,7),(3,10),(4,15),(8,14),(12,13)$ |
| Columns | $2,4,7,8,9$ | $(1,6),(3,10),(5,13),(11,15),(12,14)$ |

The [integer site tables](../artifacts/campaign59/pentagon.json) satisfy every coefficient of the target over both fields. Applying the nontrivial field involution on only one side gives **77** wrong coefficients in characteristic zero and **70** in characteristic three. The second count illustrates why a characteristic-zero discrepancy should be rechecked in the residue field.

## Why arbitrary opposite maps must use these data

The span bound gives $7\le d_Q\le9$. Seven disjoint scalar answers cannot exist. There are no singleton answers, so at least five pairs would be needed. They must be the five found above and the remaining groups must be two disjoint triples. In particular $d_Q=7$ is impossible by diagonalizing seven basis terms summing to the identity.

We use the following elementary component inequality. Partition a rank-one list by its linear matroid components, ignoring zero columns. In a component of dimension $d$, the dimensions $l,r$ of the two factor spans satisfy $l+r\le d+1$. To verify it, choose a basis and join the basis indices occurring together in each extra column's expansion. The connected components so obtained give the direct sum decomposition. Start with one basis column and extend across an expansion meeting the current set and adding $t$ new basis indices. The extra column minus a combination of the $t$ new terms equals a **nonzero** old matrix. Projecting the left factors modulo the old left space gives a full-support zero sum on $t+1$ terms. Thus the projected left rank and full right rank of those terms sum to at most $t+1$. The full right span contains a nonzero old row from the old matrix. The two increments in factor dimensions therefore sum to at most $t$. Extra columns cannot enlarge the final factor spaces. This proves the inequality.

Both total factor spans have dimension seven. With $m$ components we obtain $m\ge14-d_Q$.

**Span nine.** Now $W=V$. There are neither parallel columns nor zero columns. A one-dimensional component would have to be a singleton, allowing a functional that reads that address alone. Its response is zero or proportional to the identity, both impossible. At least five components of dimension at least two do not fit.

**Span eight.** A component on which the target projects to zero could be removed altogether, contradicting the span lower bound just proved. Seven or more components would supply seven disjoint scalar answers by taking one target-normalized functional per component. Hence there are exactly six components, with equality in the factor dimension bound. Their factor spaces are direct sums on each side. In these coordinates the target splits into six full-rank square blocks because it is invertible. Five are scalar and one has rank two and span three.

The rank-one directions in the rank-two block lie on a conic. A reducible section or at most four distinct points would give two disjoint scalar answers there by the [splitting argument](campaign60_batchdistance.md#make-one-side-scalar), again impossible. At least five addresses go to that block. Among the five scalar groups at least four are pairs since none are singletons. Consequently at least one of the five computed contrasts applies and recovers $W$ exactly.

Projection modulo $I_7$ is injective on each block and cannot identify two rank-one directions from different blocks. Thus the evaluation classes are intrinsic. The five singleton classes cannot be scalar groups, and there are exactly five remaining classes for the five scalar blocks. Every scalar weight is fixed by direct equality. The five conic matrices project injectively, and the conic itself is fixed by the five points. Its target is also fixed in the recovered space, by summing these columns against the first diagonal row of $M$.

For clarity, the last identification gives actual matrix uniqueness. Any smooth plane section in two-by-two matrices has equation $\operatorname{tr}(C A)=0$ with $C$ invertible. Left multiplication by $C$ takes it to traceless matrices. Their rank-one directions are the image of $[s:t]\mapsto[-st:s^2:-t^2]$ in the three free coordinates. Conjugation can match any ordered triple of these directions since it acts on their image lines by projective linear transformations. A remaining linear map fixing three conic points projectively is diagonal in those coordinates. Preserving the conic forces it scalar since the equation in the three-point basis is $aXY+bXZ+cYZ=0$ with all three coefficients nonzero. The equation is unique since the restriction of any other quadratic to the parametrization has degree four and vanishes at five distinct points. Undoing the identifications, two realizations differ by left and right multiplication. Both send the recovered target to the identity, so these changes are inverse. The same target normalization on all six blocks makes their assembly unique up to simultaneous conjugation. This proves the asserted rigidity.

## The first nonscalar rational case

Now fix the side of span seven in a **minimal rational** solution of spans $(7,8)$. In diagonal coordinates its seven weighted groups give a seven-by-sixteen matrix $M=P H$ with scalar target $t=\mathbf1$. Suppose the opposite side has five scalar groups and a rank-two block on $n$ slots. We give an inverse test at fixed scalar readings and fixed supports. This does not require the complementary rank two to be visible on a selected pair board.

On each of the five scalar supports the equation $M q=t$ determines all coefficients uniquely. A dependence permits cancellation of an occupied slot, contrary to minimality. Write $A$ for the columns of $M$ on the $n$ conic slots. The remaining problem is
\[
       \sum_j A_j\otimes B_j=t\otimes I_2,\qquad
       \operatorname{rk}B_j=1.
\]
Here $5\le n\le7$. At seven the other nine positions must be one mark and four pairs by [LIX](campaign59_twomarks.md). No column $A_j$ vanishes because deleting the term would preserve the equation. Two disjoint representations of $t$ by columns of $A$ would replace the conic by two scalar groups, reducing total span. Also $m=\dim\ker A\ge2$ since the block has dimension three and evaluation on $I_2$ is a single constraint.

**Claim.** At five and six slots $m=2$. At seven $m=2$ or $3$.

Write $r=\operatorname{rk} A$ and work in its column span. No functional there can have just one nonzero address reading. Contracting the equation would equate a nonzero rank-one matrix to a multiple of the identity. For $r=1$ there are two disjoint answers immediately. For $r=2$, if at least five nonzero vectors have no two disjoint bases they are all but at most one parallel. Indeed after removing one basis the rest would lie on a line and two vectors outside that line would give disjoint bases. This contradicts the functional test.

It remains to exclude $r=3$ for $n\ge6$. Choose any basis and call the other $n-3$ vectors the remainder. If it has rank three we have disjoint bases. If it spans a plane $L$, at most one old basis vector belongs to $L$ by the functional test. A removable remainder vector is one whose deletion leaves a spanning set of $L$. If some such vector can replace an old basis vector outside $L$, the complementary set spans as well. If no exchange works, all removable vectors lie in the span of the old basis vectors already in $L$, by taking basis coordinates. This has dimension at most one. Since there are at least three nonzero remainder vectors, at most one of them can be indispensable in a plane. Thus the removable vectors and an old basis vector are parallel, giving at least $n-3$ on one line. The same conclusion holds when the remainder already has rank one.

Take $n-3$ vectors on this line and pass to the two-dimensional quotient. If the demand projects to zero we can answer twice on the line. Otherwise the three remaining matrices carry a nonzero rank-two demand in the quotient. A nonzero quotient functional annihilating the projected demand supplies a dependence among those three matrices since the projected columns span the quotient. Three distinct projective points of the smooth conic would be independent. Hence two matrices are proportional and the third supplies an independent direction. Applying functionals selecting these two directions and normalizing on the identity gives disjoint representations of the quotient demand. Both coefficients on the identity are nonzero because it has rank two. Lift each representation with its own address on the line. This contradiction proves the claim.

### A finite conic test, then one possible extra projection

Choose $x$ with $Ax=t$ and a basis $k_1,\ldots,k_m$ of the kernel. Put
\[
        h_j=(x_j,k_{1j},\ldots,k_{mj}),\qquad T=(1,0,\ldots,0).
\]
Every completion has the form $B_j=Lh_j$ for one linear map with $LT=I_2$. In the required case $L$ has rank three. Consequently there must be a rational quadratic form of **rank three** through all $h_j$, nonzero at $T$, with no $h_j$ in its radical and at least five distinct projective directions after quotienting by the radical.

Conversely these conditions suffice for the block. The quotient conic has a rational point. A ternary nonsingular quadratic form with a nonzero isotropic vector can be written as $uv-dw^2$ up to scalar, by choosing a hyperbolic pair and its orthogonal complement. It is the determinant of $\left(\begin{smallmatrix}u&w\\dw&v\end{smallmatrix}\right)$. Multiply on the right by the inverse of the value at $T$. Then every slot gives a nonzero rank-one matrix and the target equation holds. Its factors are rational by choosing a nonzero entry.

For $m=2$ five distinct admissible points determine the only possible conic. This is a linear test followed by the stated rank and nonvanishing checks. For $m=3$ one needs a rank-three quadric through seven points in projective three-space. Its radical is the single unknown projection center. This final rational feasibility problem remains open on the actual marked Walsh supports. In particular merely finding a real center would not suffice.

### Why seven can be different

[Interpolation control](sixty/batchdistance.py) · [Exact weights and two sample families](../artifacts/campaign60/batchdistance.json)

Use $h_j=(1,j,j^2,j^3)$ for $j=1,\ldots,7$ and $T=(1,0,1,0)$. For each of the four consecutive windows of length four choose the unique interpolation weights summing those four points to $T$. The row entry at $j$ with the other nodes $a,b,c$ equals
\[
       \frac{-abc-a-b-c}{(j-a)(j-b)(j-c)}.
\]
The four rows form a rank-four matrix $A$ by their leading positions. Its kernel is three-dimensional and the given columns of the moment table realize exactly the affine construction above, after choosing coordinates taking the target to the first axis.

No three points span $T$ since the polynomial $(z-a)(z-b)(z-c)$ annihilates them and evaluates to $-abc-a-b-c$ on $T$. Thus each scalar answer needs at least four positions. Two cannot fit. Yet for every integer $u\ge2$ there is a conic answer
\[
     B_j=(1+uj)\begin{pmatrix}1&j\\j&j^2\end{pmatrix}
              \begin{pmatrix}1&u\\u&1\end{pmatrix}^{-1}.
\]
It follows from the same interpolation identities. At $j=2$ the trace is $(1+2u)(5-4u)/(1-u^2)$, a nonconstant rational function, giving infinitely many inequivalent answers. The two archived samples at $u=0,2$ deliberately retain an accidental coincidence first found in the direct test. At $j=2$ both traces are five, while $j=3$ gives ten and $14/3$ respectively. This control uses a general response matrix, **not** a Walsh installation.

A prospective return is to recover these projection centers from the marked seven-slot Walsh class, with the [ternary trace obstruction](campaign60_batchdistance.md#a-basis-independent-price-at-three) as an independent test. In the other direction, a search that keeps only pair feasibility should be challenged to distinguish the interpolation family after the conic coordinates are forgotten. The old scalar test cannot even tell how many inequivalent matrix answers it hides.

## An exact price before choosing matrix coordinates

This gives a direct return to the [cycle test at three](campaign60_batchdistance.md#a-basis-independent-price-at-three). Scale the known rational scalar side to have weights integral at three, at least one a unit. Scale the missing side reciprocally. For a fixed admissible conic completion, form the $\mathbb Z_{(3)}$-lattice generated by its $h_j$ in the rational parameter space above. Since $A$ is integral there and $\sum_j A_{ij} h_j=T$ in every row, $T$ belongs to that lattice. Make the quadratic form $q$ primitive on this lattice, meaning integral coefficients in a lattice basis with at least one coefficient a unit. Let
\[
  \beta(u,v)=q(u+v)-q(u)-q(v),\qquad
  h=v_3(q(T)),\qquad l=\min_j v_3(\beta(h_j,T)).
\]
These definitions use the actual lattice, which can differ from the ambient coordinate lattice after reduction. For the conic block alone the **least** exponent making $3^e B_j$ simultaneously integral in some rational matrix basis is
\[
                   e=\max\{0,\ h-l,\ \lceil h/2\rceil\}.
\]
Indeed $\det Lx=q(x)/q(T)$. Polarization with the identity gives $\operatorname{tr} B_j=\beta(h_j,T)/q(T)$. Polarization between slots gives
\[
   \operatorname{tr} B_i\,\operatorname{tr} B_j-\operatorname{tr}(B_i B_j)
     =\beta(h_i,h_j)/q(T).
\]
The minimum valuation among the slot polarizations is zero since the slots generate the lattice, their quadratic values vanish and $q$ is primitive. Thus exactly the displayed exponent clears both single and paired traces. This suffices by the shortest-cycle argument in dimension two. With integral edge weights and no negative cycle one uses ordinary integer shortest distances, so no extension is needed for the resulting lattice basis.

For the whole unknown side take the maximum with the denominator exponent of all its scalar weights. It is the exact local price for those fixed responses, allowing basis change. A rank-one matrix with integral entries admits integral factors by taking a pivot of least valuation. The known side has a unit weight, so any reciprocal scalar transfer preserving its integrality cannot lower the price. This concerns a fixed rational realization at one place, without a claim about a global minimum over unknown solutions.

Consequently any rational $(7,7)$ candidate must have at least one opposite scalar support whose response columns lose rank at three. Otherwise each unique scalar solution is integral by a unit minor. In $(7,8)$, if all opposite scalar weights are integral, then necessarily
\[
                              q(T)\equiv0\pmod3
\]
in the primitive normalization. The target lies on the reduced quadric even though it must lie off the rational one.

Two controls help distinguish the tests.

* In the interpolation family the form is $(x_0+u x_1)(x_2+u x_3)-(x_1+u x_2)^2$. It is primitive on the slot lattice for $u=0,2$ since $\beta(h_2,h_3)=(1+2u)(1+3u)$ is a unit. The target values are $1,-3$, hence the prices are zero and one. These distinguish the samples at which the trace of the second slot coincides.
* In the plane of matrices $\left(\begin{smallmatrix}a&b\\c&a\end{smallmatrix}\right)$ use slots $E_{12},3^{-k}E_{21}$ and $\left(\begin{smallmatrix}t&t^2\\1&t\end{smallmatrix}\right)$ for $t=1,2,3$, with $k>0$. They give five rank-one directions with integral traces. The primitive form on their lattice is $3^k(a^2-bc)$, and the target is identity. The paired trace of the first two is $3^{-k}$. The exact exponent is $\lceil k/2\rceil$, achieved by a diagonal conjugation balancing the off-diagonal valuations. This is a local matrix control independent of the address constraints.

## Two copies with a rational opposite side

This is a fixed-side control for [the batch problem](campaign60_bridgewalk.md). Keep $P$ on the first block and its field conjugate $\bar P$ on the second. Here $P$ can be either original matrix list, and stays **over the golden field**. Allow arbitrary joint rational rank-at-most-one matrices $T_{ij}$ on the other side. With $M=P H$, ask for
\[
       \sum_{i,j} M_i\otimes \bar M_j\otimes T_{ij}
           =I_7\otimes I_7\otimes I_N.
\]
Then **$8\le N_{\max}\le30$**. In particular no alteration of the other side's support alone reaches 49 under this restriction. This does not exclude changing both sides over the rationals. A nonzero rational target multiplier makes no difference.

Let $V$ be the ordered five vertices on the opposite pentagon, $u=\mathbf1_V/5$, and put $a=\varphi-1$ for known rows or $\varphi$ for known columns. In either case $a\bar a=-1$. From the original tables,
\[
 M u=M(u-\mathbf1/5)=-aI,\qquad
 \sum_{k=0}^4 M_{V_k}\otimes\bar M_{V_{k+d}}=-5 I\otimes I
       \quad(d\bmod5).
\]
The [test](../test_composition60_batch.py) multiplies the actual site tables in the integral golden basis and checks all entries for both orientations. The negatives of the four tensor products of the two indicated readers give four disjoint scalar answers. Replace the one on $V\times V$ by the five cyclic matchings with weight $-1/5$. These eight disjoint answers give eight diagonal units with rational factors. In contrast, using the *same* embedding twice would rule out even a rational single reading. Indeed the vertex indicator on the known side is a functional on $P$ with value $-1/a$ on its identity, by tracing the last block and dividing by $-2a$. Contracting twice would require a rational scalar to equal $1/a^2$.

For the upper bound let $w$ be that known-side vertex indicator and $b=w^\top H$. Contract block two with the corresponding functional. Since its identity reading on the conjugate list is $a$, we obtain, for $B_i=\sum_j b_j T_{ij}$,
\[
             \sum_i M_i\otimes(B_i+u_i I_N)=0.
\]
All $B_i$ are rational. The rational and irrational row parts of $M$ together have rank fifteen. Indeed they kill the all-ones vector, and the test checks rank fifteen already modulo seven. Thus $B_i=Z-u_i I_N$ for a common $Z$. Likewise $C_j=\sum_i b_i T_{ij}=Z'-u_j I_N$. The initial prediction of at least three levels failed. There are exactly two.

Each of the eleven rows $i\notin V$ represents $Z$ as a weighted sum of sixteen rank-one matrices with all $b_j$ nonzero (each is a sum of five signs). Put $r=\operatorname{rk} Z$. Then $r\ge N-16$ since the other row value is $Z-I_N/5$. In each of the eleven rows let $l_i,s_i$ be the excess dimensions of the two lists of factors over $r$, using zero factors at zero entries. Both spans contain the corresponding factor spaces of $Z$, and the product rank inequality gives $l_i+s_i\le16-r$.

Take the difference between one column sum of each type, which has rank $N$. The eleven outside rows contribute columns in a common space of dimension at most $r+\sum l_i$. The five inside rows contribute at most ten further directions since only two columns are used. The analogous estimate for the row spaces uses $s_i$. Adding gives
\[
        2N\le 2r+11(16-r)+20=196-9r,\qquad 11N\le340.
\]
This proves the upper bound for arbitrary rational outputs on the missing pair of sites. The gap between eight and thirty remains open.
