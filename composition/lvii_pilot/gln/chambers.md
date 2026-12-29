# When one more copy removes an arithmetic obstruction

[Review](../../campaign57_gln.md) · [Calculation](chambers.py) · [Exact data](../../../artifacts/campaign57_pilot/gln_chambers.json)

The finite model has three distinct prices. On seven sheets, every individual loop has the same cycle table on two different covers. Joint observations split them. Equivariant linear maps identify them rationally. The smallest integral scalar of a round trip is four. **Each prime separately admits two. With two parallel copies the integral scalar is also two.**

The motivating requirement is in the [profinite comparison](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/AnabelianGeometry/GrothendieckTeichmuller/FundamentalGroups/GrothendieckTeichmuller/Basic.lean#L115-L171). One change of marking must work across all loops for a given forgetful injection and source basepoint. The [tower reconstruction](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/AnabelianGeometry/CoveringTowers/LiftingMain.lean#L16-L68) retains additional actions, traces and compatibility. Here we deliberately test a weaker finite observation. The example uses the **actual** incidence geometry of `poly_complex` Theory 199, claims 177, 181, 185 and 233, together with the reassociation signs of [Theory 315 and LVI](../../campaign56_pentagon.md). It is a new choice of sheet action for the two peripheral generators of Work 65. It does not assert that the action is the integral Legendre representation reduced modulo two, or that it realizes the hypotheses of an arithmetic tower.

The classical comparison is [arithmetic equivalence](https://www.math.ru.nl/~bosma/pubs/ANTS2002.pdf) and the [integral study of projective incidence](https://arxiv.org/abs/math/0312506). The calculations below concern specified operational prices. We make no priority claim.

## One sheet shared by two loops

Let $G=\mathrm{GL}_3(\mathbb F_2)$. The two sets are the seven nonzero columns and seven nonzero covectors with action by inverse transpose. Generate $G$ by $x$ cycling the three coordinate vectors and $y=I+E_{12}$. Conjugating $y$ supplies the three cyclic transvections. Their commutators supply the other three. Row reduction generates every invertible matrix. Use the third peripheral word $(xy)^{-1}$.

For every word and every power, the two fixed-point counts agree, since $g-I$ and $g^{-t}-I$ have the same rank. Counts for all powers recover cycle lengths by divisor inversion. This holds for **all** single-word cycle probes even when the words are adaptive. Yet $z=[y,xyx^{-1}]=I+E_{13}$ gives

| Joint condition | Points | Hyperplanes |
|---|---:|---:|
| Fixed by $y$ | 3 | 3 |
| Fixed by $z$ | 3 | 3 |
| Independently selected fixed sheets | 9 | 9 |
| The very same sheet fixed by both | 1 | 3 |

The last row tests $v_2=v_3=0$ on points and $u_1=0$ on covectors. There is no common relabelling. The two-loop observation is minimal in arity.

There is also a shortest word price. Write $X=x^{-1}$ and $y=y^{-1}$. Use the sum of the lengths of two freely chosen words over $x,X,y$, multiplying matrices in the written order. The shortest separating pair costs **six**. For example $Xyx,yxy$ gives $1,0$. The program does breadth-first search in the simultaneous permutation action, retaining one shortest word per element, then checks all $168^2$ ordered pairs. Exactly 24 ordered **element pairs** attain the minimum. The calculation charges no shared prefix and leaves the sheet fixed between tests. It is a different experiment from walking through a concatenation.

The reconstruction of the building uses labels $1,\ldots,7$ as nonzero binary triples, incidence $a\cdot v=0$ and all unordered bases as apartments. It checks all 168 actions on the 21 chambers and 28 apartments. Each chamber lies in eight apartments. The optional history check compares the actual typed edges and every apartment against `theory199-fano-a2-building.json`, SHA-256 `f1f808d1e0fe643fd744932c4bf9bcf108229a4292eff134e40c216fee660546`. No correspondence of label names needs to be guessed.

## A sign we already compute implements the cheaper return

Let $C$ have rows indexed by covectors and columns indexed by points, with entries one on incident pairs. Write $J$ for the all-ones matrix. Then $C^t C=2I+J$. The ordinary incidence spectrum in Theory 199 already gives $|\det C|=24$. Modulo two its rows span the three coordinate functions and the constant. This gives rank four and the Smith list $1,1,1,1,2,2,6$ by the determinant.

Fix a row $a$, and choose $b,c$ spanning its plane. Reassociating the three octonion units of grades $v,b,c$ gives sign
\[
  (-1)^{[vbc]}=(-1)^{a\cdot v}=2C_{av}-1 .
\]
This follows from the actual [multiplication table](../../lvi_pilot/transport.py). The program checks all 42 ordered choices of plane basis on all seven grades. Put $H=2C-J$. Adjoining the zero row and column of the character table gives the order-eight Walsh matrix. On just the seven nonzero grades,
\[
  H^tH=8I-J,\qquad H^t(C-J)=4I .
\]
Thus the LVI sign reader supplies one whole direction of the optimal integral round trip. Choosing ordinary incidence for the forward map instead gives the optimal reverse $3C^t-J$ and scalar six. The difference between the two one-way indices, 24 and 32, has a measurable consequence.

## General theorem

Let $q$ be a prime power, $d\ge3$, and let $\mathrm{GL}_d(\mathbb F_q)$ act on one-dimensional subspaces and hyperplanes. On $r\ge1$ **direct summands** of each integral permutation lattice the group acts identically on every copy. Allow equivariant integer matrices mixing the copies. Minimize the positive integer $s$ for which maps $T,S$ in opposite directions satisfy $ST=sI$. Since these are square matrices, this also gives $TS=sI$.

Write
\[
 n=\frac{q^d-1}{q-1},\quad k=\frac{q^{d-1}-1}{q-1},\quad
 \lambda=\frac{q^{d-2}-1}{q-1},\quad L=q^{d-2},\quad Q=n-k=qL.
\]
There are $k$ hyperplanes through a point, $\lambda$ through two different points. Thus $C^tC=LI+\lambda J$, $k^2=L+n\lambda$, and $n=qk+1$. The identities hold on the other side as well.

**The minimum is $qL$ for one copy and $L$ for every $r\ge2$.** At any one prime, already the one-copy problem admits $s=L$. In the local assertion the comparison is by divisibility over the localized ring.

* There are exactly two orbits on point–hyperplane pairs, by extending bases adapted to the flag or to the direct sum. Consequently the intertwining matrices for one copy are precisely $aC+bJ$ and $cC^t+eJ$. On the augmentation spaces of coordinate sum zero and the constant lines the equations are
  \[
                 s=Lac=(ka+nb)(kc+ne).
  \]
  Both subspaces suffice over $\mathbb Q$. Verifying an identity on them proves equality of the original matrices, without an integral splitting assumption.
* If $0<ac<q$, change both signs so $1\le a,c<q$. The absolute value of each constant coefficient is at least $k$, since $n=qk+1$. Hence $s\ge k^2>qL$, a contradiction. Conversely $C-J$ and $qC^t-J$ attain $qL$. For any nontrivial additive character $\psi$ of the field the latter matrix entries are $\sum_{u\ne0}\psi(u\,a(v))$ with transposed indexing. The sum is independent of the representatives.
* At primes not dividing $k$ use $C$ and $C^t-(\lambda/k)J$. At primes dividing $k$ use $C-J$ and $(qC^t-J)/q$. Both have scalar $L$. These choices can be different. The augmentation equation forces divisibility by $L$.
* For $r$ copies write $T=A\otimes C+B\otimes J$ and write $S$ with coefficients $D,E$ and $C^t$. Define $M=kA+nB$, $R=kD+nE$. The equations are
  \[
                    LDA=RM=sI_r.
  \]
  In particular $L\mid s$ for every $r$. For $r=2$, take
  \[
  A=\begin{pmatrix}k&n\\-n&-q(n+1)\end{pmatrix},\qquad M=\operatorname{diag}(L,1).
  \]
  Then $\det A=1$ and $M\equiv kA\bmod n$. Take $D=\operatorname{adj}A$ and $R=\operatorname{adj}M$. Both $B$ and $E$ are integral and $s=L$. For three copies take $M=\operatorname{diag}(-q^{d-3},1,1)$. Its determinant is congruent to $k^3$ since $k\equiv-q^{-1}$ and $q^d\equiv1\bmod n$. Lift $k^{-1}M$ to a unimodular $A$ as below. Set $D=A^{-1}$ and $R=LM^{-1}$. The congruence $k^2\equiv L$ gives $R\equiv kD$. Decomposing larger counts into twos and threes proves the assertion.

**The elementary lift.** Any diagonal matrix of determinant one modulo $n$ lifts to an integral matrix of determinant one. Pair each slot except the last with the last. For the required unit $u$ choose $v$ with $uv\equiv1\bmod n^2$. The block
\[
            \begin{pmatrix}u&n\\ (uv-1)/n&v\end{pmatrix}
\]
has determinant one and the desired diagonal reduction. Multiplying the blocks forces the last slot as well.

## The full trade-off with one-way index

Normalize the index $|\det T|$ by $L^{r(n-1)/2}$ and call the quotient $I$. Indeed
\[
                 I=|\det A|^{n-1}|\det M|
\]
by restricting to the same two rational spaces. Let $j=r\bmod d$ and $h=\min\{t\ge1:k\mid t^r\}$.

| Residue | Nondominated pairs $(I,s)$ |
|---|---|
| $j=0$ | $(1,L)$ |
| $2\le j<d$ | $(q^{d-j},L)$ |
| $j=1$, $r=1$ | $(k,Lk)$ and $(Q,qL)$ |
| $j=1$, $r>1$ | $(k,Lh)$ and $(Q,L)$ |

To prove this, if $|\det A|\ge2$ then $I\ge 2^{n-1}>Q$. Otherwise the least positive absolute residue of $k^r\bmod n$ gives a lower bound for $I$, because $M\equiv kA$. The residues follow from $k\equiv-q^{-1}$, $q^d\equiv1$, $k<n/2$ and $L<n/2$. For $j\ne1$, the signed least residue divides $L$. Put it in the first slot of $M$ and fill with ones. The elementary lift attains both minima.

For $j=1$ the first two possible absolute residues are $k,Q$. At $I=k$ we have $s=Lt$ and $k\mid t^r$ by determinants and $\gcd(k,L)=1$. This bound is attained. Start with $k$ and remove the gcd of the remainder with $h$ at each of $r$ steps. The removed factors divide $h$ and multiply to $k$, as follows by comparing valuations. Use them as the absolute diagonal entries of $M$, adjusting one sign to obtain $\det M\equiv k^r\bmod n$. Lift $A$ and take $D=hA^{-1}$, $R=LhM^{-1}$. At $I=Q$, the one-copy case was proved above. For $r>1$ use $L,q,1,\dots,1$ as absolute entries of $M$, again with the correct sign, and take $t=1$. Both attain the respective lower scalar. This exhausts the possibilities.

On the Fano geometry these pairs are $(3,6),(4,4)$ for $r=1$, $(2,2)$ for $r=2$, $(1,2)$ for $r=3$ and $(3,6),(4,2)$ for $r=4$. Thus the obstruction to the best scalar disappears after two direct summands, while the obstruction to *simultaneously* minimizing the index recurs.

## Scope

Gluing equivariant maps tests a different condition from recovering which sheet was observed. Neither the two-summand identity nor rational representation equivalence supplies a common relabelling. The distinction survives on an old object with a fixed basis. It is a useful control for integral wires, transport through two forgetful maps, and a search retaining an entire witness. Tensor powers with independent symmetries are a separate operation.
