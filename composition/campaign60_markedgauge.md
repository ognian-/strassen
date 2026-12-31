# Reversal through octonion frames and through braid blocks

[The question](lix_pilot/tetrahedral.md#5-from-a-shift-to-an-ordered-loop) · [LIX local law](campaign59_edge.md) · [LIX turn](campaign59_turn.md) · [LIX closures](campaign59_closures.md) · [Computation](sixty/markedgauge.py) · [Integral witnesses](../artifacts/campaign60/markedgauge.json)

Consider the sign word $S=++-+--$ and the reversed word $V=--+-++$, with any cyclic start for either. Keep the link instructions in place. In a one-shot determinant test with signed octonion automorphisms, **six nonidentity links, two different link types, and the residue modulo 32 suffice and are separately minimal**. Every homogeneous connection in this family misses reversal in its **entire integral Smith list at every length**. The unrestricted response of our two-type connection on all 64 inputs turns out to be one quadratic Boolean function. This gives another way to ask what a context buys.

## The physical operator

Use the [historical product](lvi_pilot/transport.py) and the orthonormal basis $e_0=1,e_1,\dots,e_7$. Put $J_v x=vx$ for imaginary $v$ and $J_i=J_{e_i}$. Keep $D_s=I-sJ_1$. For a signed permutation automorphism $G_i$ of the table, measure the loop
\[
           (D_{s_i} x_i-G_i x_{i+1})_{i=0}^{n-1},\qquad x_n=x_0 .
\]
This is a new installation of the shift law, with eight real entries at each site. The signed permutations preserve the integer lattice. By [unit elimination](campaign59_edge.md#from-a-loop-to-two-entries-of-a-smith-list) its Smith factors other than $8(n-1)$ unit pivots are those of $I-P$ for
\[
         P=G_{n-1}^{-1}D_{s_{n-1}}\cdots G_0^{-1}D_{s_0}.
\]
The determinant is $\det(I-P)$ since the links have determinant one. A cyclic change of the starting point of the entire product preserves the list. This includes cyclically moving one invertible link factor past the cut.

If $G_i$ fixes $e_1$, it commutes with $J_1$. Interchanging signs on either side of that link does not change $D_{s_{i+1}}G_i^{-1}D_{s_i}$. Interchanging the second and third signs of $S$ gives $+-++--$, a rotation of $V$. At any fixed such link choose the initial cut making that swap. Thus **each** link must move the axis. This lower bound counts physical nonidentity installations relative to the given fixed axes. It does not charge a change of coordinates at a vertex as an intervention.

## Why a single link type fails even at odd lengths

Here is a useful distinction from the two-dimensional [eight-letter example](campaign59_edge.md), where a common link can separate by Smith factors.

Alternativity gives
\[
             J_v J_w+J_w J_v=-2\langle v,w\rangle I.
\]
Products $J_A$ of distinct generators in increasing order for $|A|\le3$ form a family of 64 orthogonal matrices, mutually perpendicular in the trace inner product. Indeed any product of one through six distinct generators has zero trace. Conjugate it by one generator inside the product for even weight, or by one outside for odd weight. Thus the 64 matrices span all real endomorphisms. Their simultaneous commutant is scalar, and $J_1\cdots J_7=\pm I$ since it commutes and is orthogonal. Conjugating this identity by any signed table automorphism proves it preserves orientation on the imaginary part and hence the whole space.

Suppose all $G_i=G$. We construct a signed orthogonal involution $R$ on the seven imaginary coordinates reversing $G$, with $R e_1=-e_1$ and $\det R=1$. We will also control its action on the half-turn eigenspace so that the lift reverses $G$ **with the right sign**.

For each signed permutation cycle of length $l$ and total sign $\sigma$, start at a basis vector $e$, taking $e=e_1$ in the distinguished cycle. Define
\[
                 R G^j e=\eta G^{-j}e,\qquad \eta=\pm1 ,
\]
using $\eta=-1$ in that cycle. This respects $G^l e=\sigma e$. On the other cycles one may also replace $R$ by $GR$ there. Each cycle has at most one $+1$ and one $-1$ eigenline of $G$. On the former $R$ has sign $\eta$, on the latter sign $\eta$ toggled by the optional $G$. On a cycle having just the latter line, either sign is free unless it is the distinguished cycle. Thus signs on the two eigenspaces can be specified independently except that any such lines in the distinguished cycle are forced negative.

Write $a,m$ for the dimensions of the $+1,-1$ eigenspaces. Here $a$ is odd and $m$ even. Arrange exactly $m/2$ negative $R$ signs in the latter, possible also when $m=0$. On the former arrange the parity of the number of negatives to be $(7-a)/2$ modulo two. For $a=1$ the required sign is negative, consistent with the possible forced sign. For $a\ge3$ at least one sign is free.

On the remaining real rotation spaces, $R$ splits into reflections on $G$-invariant rotation planes. To see this on an angle space $0<\theta<\pi$, the complex structure $(G-\cos\theta\,I)/\sin\theta$ interchanges the two eigenspaces of $R$. Pair an orthonormal basis of the positive space with its images. The half-turn space also splits into planes reflected by $R$, pairing its two equally sized eigenspaces. There are now $(7-a)/2$ reflected planes, giving the required $\det R=1$.

Lift $R$ by writing a signed permutation of determinant one as an even product of reflections with normals $e_i$ or $e_i\pm e_j$. Conjugation by $J_v$ induces the **negative** of the reflection with normal $v$ on the $J_x$. The resulting product $U$ is invertible over $\mathbb Z[1/2]$ and satisfies $U J_x U^{-1}=J_{Rx}$. To check the sign on $G$ itself, a rotation on the oriented orthonormal plane $p,q$ taking $p$ toward $q$ by angle $\theta$ lifts over the reals to
\[
                     \cos(\theta/2)I+\sin(\theta/2)J_p J_q .
\]
The Clifford relation verifies its conjugation on all $J_x$. The lifts on disjoint planes commute. Their orthogonal product induces $G$ and hence equals $\pm G$ by the scalar commutant. Conjugation by $U$ inverts each factor because $R$ reflects each plane. It follows that $UGU^{-1}=G^{-1}$, regardless of that overall sign.

Transposing $P$, then conjugating by $U$, changes each $D_s^\top$ back to $D_s$ and each $G$ to $G^{-1}$. A cyclic cut now gives precisely the reversed product. This proves equality of all Smith valuations away from two. At two, even allowing **different** signed links, $P$ is nilpotent modulo two. In a power with more than seven sites move every link to one side. The conjugated $I\pm J_i$ commute modulo two and each squares to zero, so a repeated axis kills the product. Thus $I-P$ is always invertible there. This finishes the integral claim, at both odd and even lengths.

## Why the first four bits always tie

Let $N=\{\pm J_A:|A|\le3\}$, a group of order 128 by the volume identity. Each signed link normalizes it. So does $D_s/\sqrt2$, by direct conjugation of the seven generators. The orthogonal normalizer is finite, since its permutation action on $N$ has kernel just $\{\pm I\}$.

For even $n$ set $Q=P/2^{n/2}$. These rational orthogonal matrices lie in the same coset modulo $N$ for all signs at fixed links, since $D_-=J_1D_+$. The group they generate with $N$ is finite and preserves the full lattice obtained by summing the translates of $\mathbb Z^8$. In particular the characteristic coefficients of $Q$ are integers. On this lattice modulo two, take the fixed subspace of the normal 2-group $N$. It is nonzero by counting orbits, and invariant under the whole group. Iterate on the quotient. On each resulting graded piece $N$ acts trivially, so the trace modulo two is constant across the coset.

Consequently
\[
         \det(I-P)\equiv1-2^{n/2}\operatorname{tr}Q\pmod{2^n}
\]
has its first $n/2+1$ binary digits fixed. At six sites this rules out distinction modulo 16. The determinant is positive since $Q$ is orthogonal with determinant one and $2^{n/2}>1$. Signed and absolute readings give the same obstruction.

## One construction reaching all three bounds

Use signed images of $e_1,\ldots,e_7$, fixing $e_0$. Take
\[
 G=(-3,-7,-4,-5,-6,-2,1),\qquad H=(-6,-2,4,7,1,5,3)
\]
and links $G,G,G,G,G,H$. Both pass all 64 basis product checks. Let $R_0$ be the all-plus product. Direct multiplication gives $R_0^7=8^7 I$ and characteristic polynomial $(X-8)(X^7-8^7)$. With $x_i$ the bit for a minus sign, put
\[
        F=(x_0+x_2)(x_1+x_2)+(x_2+x_4)(x_3+x_5)+x_1+x_4+x_5
\]
over $\mathbb F_2$. For **each** of the 64 masks the [archive](../artifacts/campaign60/markedgauge.json) supplies an index set $A$ of size at most three certifying
\[
                     P=(-1)^F J_A R_0 J_A^{-1}.
\]
The values are 1 for every rotation of $S$ and 0 for every rotation of $V$.

| Subject | Determinant | Modulo 32 | Size of the cokernel modulo three |
|---|---:|---:|---:|
| $S$ | $(1+8)(1+8^7)=18874377$ | 9 | 9 |
| $V$ | $(1-8)(1-8^7)=14680057$ | 25 | 1 |

If the *same framed cycle* is repeated $k$ times, the remaining operator is $I-P^k$. For even $k$ all 64 histories have the same integral list by the witnesses. For odd $k$ the determinant separates the two signs again. Modulo three $R_0/8$ has order seven and is semisimple, with a two-dimensional fixed subspace. Thus the sizes in the last column persist for odd $7\nmid k$ and become $3^8,1$ for odd multiples of seven. At two every size remains one, including when a determinant residue separates.

### Every integral list and every first return

There is a stronger statement than the characteristic-polynomial match. Put $Q_0=R_0/8$. The matrix
\[
       U=(e_0,Q_0e_0,Q_0^2 e_0,\ldots,Q_0^6 e_0, e_7-e_0)
\]
has determinant $1/8$ and $Q_0(e_7-e_0)=e_7-e_0$, by [direct substitution](../test_composition60_marked.py). Thus over $\mathbb Z[1/2]$ the actual operator $P$ is conjugate to a scalar $d=(-1)^F8$ times a seven-cycle plus one fixed coordinate, with the scalar applied to both. The dyadic denominator in this conjugacy causes no missing integral data because $I-P^k$ is invertible at two.

In detail, put $g=\gcd(7,k)$ and $l=7/g$. After $k$ repetitions the seven-cycle gives $g$ cycles of length $l$. Eliminating one cycle leaves just $1-d^{kl}$ after unit pivots. The fixed coordinate gives $1-d^k$. Hence **all eight final Smith factors** are
\[
         1^{[7-g]},\qquad |1-d^k|,\qquad |1-d^{kl}|^{[g]} .
\]
They are in divisibility order and all are odd, so the away-from-two calculation proves the integral formula. In particular for one circuit the two final factors are $9,2097153$ on $S$ and $7,2097151$ on $V$.

For a state modulo any positive integer $m$ the count returning after $k$ circuits, including earlier returns and zero, is
\[
 N(k,m)=\gcd(m,1-d^k)\,\gcd(m,1-d^{kl})^g.
\]
The count returning **first** at $k$ is $\sum_{j\mid k}\mu(k/j)N(j,m)$ by subtracting proper period layers. This gives a reverse test for the return experiments even when the map on the whole finite set is not invertible. Every periodic state has zero component at the two-primary part of the modulus. No nonzero real state returns under unscaled iteration because distances grow eightfold. In the normalized orthogonal experiment the exact operator orders are 14 on $S$ and 7 on $V$. In the actual unscaled experiment modulo three the orders swap to 7 on $S$ and 14 on $V$. Removing a common scale preserves the two words' distinction here while exchanging their period labels.

**A complete visibility criterion.** At a power of an odd prime $p$, *every* return and first-return count agrees across the two signs exactly when $4$ divides the multiplicative order of 8 modulo $p$. Indeed even $k$ always agree. For odd $k$ a difference requires $8^{7k}=\pm1\bmod p$ by the two Smith orders, and suffices since only one sign can give that divisibility. Writing the order as $2^a r$ with $r$ odd, this is possible exactly when $a\le1$, and the first distinguishing $k$ is $r/\gcd(r,7)$. Subtracting earlier returns preserves this first difference. For instance every power of five misses the signs forever, whereas at eleven the first difference waits until five circuits. On a composite modulus the earliest visible prime component wins because the corresponding prime valuations cannot cancel. The two-primary component is always blind.

A frame change $U_i$ transports the local operator by conjugation and each link to $U_iG_iU_{i+1}^{-1}$. With frames $I,G,H,G^{-1},H^{-1},HG$ all twelve products are unchanged at the basepoint. Dropping just the destination factor on the first link restores common readings 16265089 and 16773121. This is a physical failure of the changed installation. Applying the same two automorphisms to the [Pascal product probes](campaign60_markedclock.md#return-to-reassociation) transports their signed residuals correctly.

**Reverse question.** To reproduce the determinant on *all* sign inputs from parity queries, exactly five fixed queries or three adaptive queries suffice. The polar form of $F$ has rank four, with radical masks $0,23,40,63$ in little-endian bit order. Its periods are just $0,23$, forcing a fixed linear observation to have kernel of dimension at most one. Conversely take that kernel. Any adaptive transcript defines an affine flat. A monochromatic flat has isotropic direction so its dimension is at most four, with equality requiring the whole radical. The derivative in direction 40 is constantly one, excluding equality. Thus three queries are necessary. Query the first factor of each quadratic term, then the remaining linear combination. This is the price of emulating the full response, a different population from the two cyclic histories.


## Keep the signs and replace the edges by three-braid blocks

Use the [LIX Work 65 matrices](campaign59_closures.md#what-counts-as-a-knot-reading) at $-1$, in word order,
\[
 a=\begin{pmatrix}1&1\\0&1\end{pmatrix},\qquad
 b=\begin{pmatrix}1&0\\-1&1\end{pmatrix}.
\]
Capitals mean inverses. Substitute `ab` for plus. For minus use first `baBa`, then the positive control `aaaabb`. The unknown cut is *between blocks*. In each installation all twelve cut matrices $P$ have trace 30 and reduce to the identity modulo two. In particular these original six-block closures are **links**. Append a common suffix $T$ to obtain knots. This requires and suffices that $T$ have odd trace. The resulting determinant is $|2-\operatorname{tr}(PT)|$.

The minimum suffix length is **two**. For either installation six of the eight knot suffixes of length two separate the entire cut populations. Only `ab` and `BA` fail. In the first installation `ba` gives
\[
            (9,45,23,11,23,45),\qquad(15,49,3,35,3,49).
\]
Four low bits suffice, minimal among these suffixes. The positive installation needs five bits, attained by `AB`. This corrects the forecast that a short suffix would work only at a known cut.

Now suppose the suffix action could consistently be inverted. In the first installation cut 0 of $S$ and cut 3 of $V$ give inverse matrices. For any requested $T$, $P^{-1}T^{-1}$ is conjugate to $(PT)^{-1}$. This preserves trace and the Smith list after subtracting identity. No repeated deterministic probing of that form can decide the word with the convention unknown. In the positive installation a **single** suffix immune to inversion first exists at four crossings. Odd lengths cannot give knots. All eight two-crossing candidates have intersecting possibilities after including inverse suffixes. The [full list](../artifacts/campaign60/markedgauge.json) contains 18 successes at four, including `AAba` modulo 256.

### A paid movement replaces one colouring measurement

Restore the given convention and use only the number of Fox seven-colourings of the knot obtained. By the integral strand change in [LIX](campaign59_closures.md#what-counts-as-a-knot-reading) this is $7|\ker(PT-I\bmod7)|$, including constant colours. At all twelve cuts the matrices reduce to $I+tN$ over $\mathbb F_7$ with the following data, listing $N$ in row order.

| Minus block | $N$ | $t$ on $S$ | $t$ on $V$ |
|---|---|---|---|
| `baBa` | $(3,5,1,4)$ | $1,2,4,2,4,2$ | $5,6,3,6,3,6$ |
| `aaaabb` | $(6,5,4,1)$ | $1,4,2,4,2,4$ | $3,6,5,6,5,6$ |

In both cases $N^2=0$. For any suffix the new trace is affine linear in $t$. If it is not identically two, at most one $t$ can give a count other than seven. If it is identically two the count is 49 except when $PT=I$, possible at most once. Thus a query of **any length** is constant except possibly at one of the six classes. With a fixed unknown cut even an adaptive procedure needs at least three queries. Always give the common answer for the first two, leaving members of both three-element populations. The suffixes `Ab`, `aB` and `ba` attain the bound. Every $S$ gives three sevens. Every $V$ gives two sevens and one 49. The six appended crossings in total are minimal since each knot needs two.

Allow one move to an adjacent block cut. Twice use `ba` in the first installation or `aB` in the second. Every odd-indexed $V$ cut gives 49. At least one of two adjacent cuts has that parity, even with unknown motion sign. Thus **two** reports with one movement are exact. With a completely restarted unknown cut at each reading the common answer is always possible in both populations. The price depends on reuse of a marked presentation, as it did for [height and location](campaign60_markeddrift.md). These probes concern the closures after continuations. They do not prove an intrinsic orientation distinction for the original links.

The octonion response and the two braid responses give specific opposite tests for a further transfer. For longer cycles ask whether the signed conjugators still reduce the physical list to one low-degree Boolean function. In the braid experiment a unipotent line instead makes a local reading an exception at just one point. Look for an installation with the same determinant split but with two independent local directions, then remeasure the price of retaining the cut.
