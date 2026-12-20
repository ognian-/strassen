# How many knot closures recover a braid matrix?

20 December 2026 · [Inclusion assessment and search experiments](campaign26_search.md) · [XXVI proposal](campaign26_plan.md) · [Braid code](knot_pilot.py) · [Planar code](planar_pilot.py) · [Evidence](../artifacts/campaign26/retention_pilot.json) · [Checks](../test_retention_pilot.py)

**Three knot determinants suffice. Even an adaptive strategy needs three in the worst case.** For the planar question there is also a full answer for the specified integral form. Each nontrivial Dyck path contributes a Smith factor determined by its maximum height.

The submitted contribution supplies the pure continuation example, the four-knot panel and inversion, the centered derivative through six pairs and the suggestion to use the meander determinant. The proofs below extend these results. They are mathematical arguments and reproducible finite checks, with no claim of literature priority or proof-assistant verification.

## 1. Which closures are allowed?

Use the framed disk braid convention of [Work 65, (65.19)](/home/ogi-agent/poly_complex/poly_complex/work-65.md). Multiply in written order. Write $a_0=\sigma_0$, $a_1=\sigma_1$, $x=a_0^2$, $y=a_1^2$, $z=(a_0 a_1)^3$. Their matrices are

\[
 A=\begin{pmatrix}1&1\\0&1\end{pmatrix},\quad
 B=\begin{pmatrix}1&0\\-1&1\end{pmatrix},\quad X=A^2,\quad Y=B^2,\quad Z=-I.
\]

For a three-strand closure our single-variable Alexander measurement is $|2-\operatorname{tr}M|$. Indeed the prefactor $(1-t)/(1-t^3)$ is one at $t=-1$ and $\det M=1$. See [An, Theorem 3.4 and Example 3.5](https://www.mit.edu/~anser/files/burau.pdf#page=3). Here 3 counts **strands**. Absolute values remove the Laurent unit. The tests also compute a cofactor of $I$ minus the unreduced three-dimensional Burau matrix.

Reduction modulo two gives the endpoint permutation through $\mathrm{SL}_2(\mathbb F_2)\simeq S_3$, since the two generators become distinct transpositions. The unknown braid is pure. A probe appends one chosen braid on these same strands whose permutation is a three-cycle. It returns one ordinary knot determinant. No sign, writhe or crossing budget is supplied.

**The motivating shorter experiment uses links.** The histories $xy$ and $yx$ are conjugate. Their pure closures have three components. For continuations $1,x,y,x^{-1},y^{-1}$ the measurement pairs are $(4,4),(8,8),(8,8),(0,0),(0,0)$. Appending $xy$ gives $(0,16)$. This proves length two for the indicated signed pure alphabet. The different continuation $a_1a_0$ already gives knots with readings 9 and 5. Compare the [28-shear experiment](campaign25_digits.md), whose length also depends on the legal alphabet.

The commutator $[x,y]=xyx^{-1}y^{-1}$ has zero pairwise linking numbers by additivity on pure braids. The [ordered series](route_words.py) starts with $1+XY-YX$ in formal letters. The integral matrix is $\left(\begin{smallmatrix}13&8\\8&5\end{smallmatrix}\right)$, congruent to $I$ modulo four and different modulo eight. Its closure measurement is 16. This compares two readings of a marked word. Identifying a coefficient with a link invariant requires a descent argument for the chosen presentation, base points and closure moves.

## 2. Four necessary readings inside one menu

Write $K=BA$, $N=MK=\left(\begin{smallmatrix}a&b\\c&d\end{smallmatrix}\right)$, and $p=2-a-d$. Then $a,b,c,p$ are odd and $d$ is even. For the submitted panel $K X^u Y^v$ the signed measurements are
\[
 p-2cu+2bv+4auv,\qquad 0\le u,v\le 1.
\]
Relative to $p$, the residues modulo four differ by $2(u+v)$. Each odd absolute value has two distinct possible signed residues. Thus a choice for the sign of $p$ determines all the others. First and mixed differences recover the entries. Reversing all signs sends $(a,b,c,d)$ to $(-a,-b,-c,4-d)$ of determinant $1-4a\ne1$.

The following witnesses use the order $00,10,01,11$ and capitals for inverse pure letters. Each pair agrees after the indicated deletion.

| Deleted | First word | Readings | Second word | Readings |
|---|---|---|---|---|
| 00 | `Yxyx` | 9,3,3,1 | `zYXyx` | 7,3,3,1 |
| 10 | `zYx` | 3,3,1,1 | `YX` | 3,13,1,1 |
| 01 | `xyx` | 3,1,3,1 | `zXyx` | 3,1,13,1 |
| 11 | `zx` | 1,1,1,1 | `X` | 1,1,1,15 |

The pilot independently takes both central signs of all reduced words through length seven in $x,y$ and their inverses. This gives 8,746 distinct matrices. The four-reading signature is injective on that set. Deletion certificates address this particular menu.

## 3. Exact optimum over all knot suffixes

**Construction.** Use the three words
\[
 a_1 a_0,\qquad a_1 a_0\,z\,x^3,\qquad a_1 a_0\,y .
\]
The corresponding matrices are $K,-K X^3,KY$. The signed readings are
\[
 p,\qquad q=4-p+6c,\qquad r=p+2b.
\]
Since $b,c,p$ are odd, $q\equiv p$ and $r\equiv p+2\bmod 4$. Only a simultaneous reversal remains. But $p+q\equiv4\bmod 6$, while its negative is $2\bmod 6$. This fixes the signs. Now
\[
 b=(r-p)/2,\qquad c=(p+q-4)/6,\qquad a+d=2-p,\qquad ad=1+bc .
\]
Of the two roots of the diagonal quadratic, $a$ is the odd one. Recover $M=NK^{-1}$. The driver checks every reconstructed entry on all 8,746 matrices.

**Lower bound, allowing adaptation.** Let $P$ be any first suffix matrix. When the first answer equals $|2-\operatorname{tr}P|$, the strategy selects some second suffix $Q$. Put $H=P^{-1}Q$. For $N=MP$ the two signed answers depend only on $\operatorname{tr}N$ and $\operatorname{tr}(NH)$. Both traces are unchanged by conjugating $N$ by $H$. Modulo two, $P,Q,H$ belong to the same cyclic subgroup of order three. Conjugation by $H$ therefore preserves the required residue $N\equiv P$.

To ensure two **distinct** choices on the specified first branch, consider $N=P$ and $N=XPX^{-1}$. Both have the required trace. They do not commute. If $P_{21}=c$, then $c$ is odd and the lower-left entry of their additive commutator is $4c^2$. A nonscalar two-by-two matrix over $\mathbb Q$ has commutative centralizer, since a cyclic vector and its image form a basis and every commuting map is a linear polynomial in the matrix. Thus a nonscalar $H$ fails to commute with at least one of the two choices. Use that choice and its conjugate by $H$. For scalar $H=\pm I$ simply use the two original choices. All products used are words in the braid image. Multiplication on the right by $P^{-1}$ makes both histories pure. The second answer necessarily agrees. [The pilot](knot_pilot.py) instantiates the construction on 4,624 ordered suffix pairs in both permutation classes.

**What is recovered?** Equality of all such future knot readings on pure histories is exactly equality of their integral matrices. The kernel on $B_3$ is $\langle z^2\rangle$ by the specialized presentation in [An, proof of Theorem 4.2](https://www.mit.edu/~anser/files/burau.pdf#page=4). The projective receiver in Work 65 already loses $z$. Writhe changes by 12 per $z^2$ and so resolves the remaining ambiguity when supplied separately. There is no assertion of recovering an arbitrary braid presentation from an unmarked knot.

## 4. Known erasures and arbitrary errors

For a fixed panel of $m\ge3$ knot determinants the largest possible minimum Hamming distance between distinct matrix signatures is **$m-2$**. In particular $3+e+2t$ readings are necessary and sufficient for up to $e$ disclosed erasures and $t$ wrong values at unknown positions. Word length is unrestricted.

The upper bound follows from the two-probe collision on any two coordinates. For the construction choose $H_i=X^{u_i}Y^{v_i}X^{u_i}$ and probe $KH_i$. Write
\[
 H_i=\begin{pmatrix}\alpha_i&\beta_i\\\gamma_i&\alpha_i\end{pmatrix},
 \qquad \alpha_i=1-4u_iv_i,\quad\beta_i=2u_i(1+\alpha_i),\quad\gamma_i=-2v_i.
\]
The signed reading is $s_i=2-\alpha_i(a+d)-\gamma_i b-\beta_i c$. All readings are odd. Their relative residues modulo four are known, since $H_i-H_j$ is even and $N$ is known modulo two. For each triple it suffices to have

1. independent rows $(\alpha_i,\gamma_i,\beta_i)$ over $\mathbb Q$,
2. a pair $H_i+H_j\equiv0$ modulo some odd prime.

The second condition gives $s_i+s_j\equiv4$ at that prime, excluding simultaneous reversal since no odd prime divides eight. The first gives the three unknowns, and the same odd-root rule finishes.

To achieve this simultaneously, take a prime larger than $m$ and prescribe $(u_i,v_i)\equiv(i,1)$ at that prime for zero-based indices. Every triple is nonsingular there by the Vandermonde determinant on polynomials of degrees $1,0,2$ with unit leading coefficients. For each pair $i<j$ use a fresh odd prime and prescribe $(0,1)$ and $(-1/2,-1)$ respectively. Their matrices reduce to $Y$ and $-Y$. The Chinese remainder theorem realizes all prescriptions.

Any three readings now suffice. To see the distance criterion directly, erasures may remove $e$ differences and two competing explanations can split at most $2t$ remaining differences. Conversely, if the distance is at most $e+2t$, erasing and splitting the differing entries produces an ambiguous received word. A decoder can enumerate surviving triples, verify each candidate on the whole panel and retain the unique candidate within budget.

For one erasure the smaller parameters $(0,1),(3,1),(1,-1),(-2,-1)$ suffice. Every triple contains opposite matrices modulo three and has nonzero row determinant. For one error the [five-probe example](../artifacts/campaign26/retention_pilot.json) has exponents in the millions. All triples of both panels were checked on the same matrix sample. This leaves an important experiment on minimizing actual crossings.

## 5. The integral closure derivative at every size

Let $n\ge1$ and let $\mathcal P_n$ be the $C_n$ noncrossing perfect matchings on $2n$ ordered boundary points. Use the usual Dyck path, opening a chord at its smaller endpoint. Write $H(P)$ for its maximum height. Let $G_{PQ}(\delta)=\delta^{\ell(P,Q)}$ where the exponent counts the loops of the superposition. Restrict $G'(1)$ to the augmentation lattice
\[
 V=\{v\in\mathbb Z^{\mathcal P_n}:\ \sum_P v_P=0\}.
\]
In the difference basis $e_P-e_0$, $P\ne0$, its matrix is the submitted centered $D$. Keeping row and column zero would add one zero Smith factor. Changing reference is unimodular.

**Theorem.** In order of increasing height, the nonzero Smith factors of $D$ are
\[
 \boxed{\quad 2\,\operatorname{lcm}\big(1,2,\ldots,\lfloor(H(P)+1)/3\rfloor\big)
           \qquad (P\in\mathcal P_n,\ H(P)\ge2).\quad}
\]
The unique height-one path is omitted. Equivalently, for a prime $p$ and $a\ge1$ the number of factors of $D/2$ divisible by $p^a$ equals the number of paths reaching $3p^a-1$.

The proof needs both a determinant and a basis giving divisibility of individual rows. A determinant by itself cannot distribute valuations among directions.

### Determinant and height counts

Put $[0]=0,[1]=1,[j+1]=\delta[j]-[j-1]$. Thus $[j]\big(2\cos\theta\big)=\sin(j\theta)/\sin\theta$. Write $b_i=\binom{2n}{n-i}$, zero outside the binomial range, and $a_i=b_{i-1}-2b_i+b_{i+1}$. The [meander determinant, Di Francesco, Theorem 1](https://arxiv.org/pdf/hep-th/9612026#page=7) in this convention gives
\[
 \det G=\prod_{i=2}^{n+1}[i]^{a_i}.
\]
Use the identity as a rational product, since some individual exponents can be negative. At $\delta=1$ the nonzero values are units and the zeros are precisely the $[3j]$, with $|[3j]'(1)|=2j$ by differentiation.

For $r\ge3$ let $T_r$ count paths reaching height $r-1$. Then
\[
 T_r=\sum_{j\ge1}a_{rj}.
\]
Indeed the number staying in $[0,r-2]$ is $\sum_{j\in\mathbb Z}(b_{rj}-b_{rj+1})$. To see this, start walks at the signed images $2rj$ and $-2+2rj$, with respective signs $+,-$. The sum vanishes at the two absorbing barriers $-1,r-1$ by reflection and starts inside the strip with one unit at zero. Evaluate the unrestricted walk counts back at zero after $2n$ steps. Pairing opposite indices gives $C_n-\sum_{j\ge1}a_{rj}$ as claimed.

In particular $T_3=C_n-1$. Use $e_0$ and the difference basis on both sides of $G$. At 1 the upper-left entry is one and everything else vanishes. Factoring $\delta-1$ out of each lower row gives leading determinant $\det D$. Hence
\[
 |\det D|=\prod_{j\ge1}(2j)^{a_{3j}},
 \qquad v_p(\det D)=\mathbf1_{p=2}(C_n-1)+\sum_{a\ge1}T_{3p^a}.
\]
This proves rational nonsingularity and gives exactly the valuation sum of the claimed factors.

### Projectors at the required heights

Fix a prime $p$. For each $h=3p^a-1$ with $a\ge0$ use the ordinary Jones–Wenzl projector $f_h$. We need its diagram coefficients to be regular in the local ring
\[
 R=\mathbb Z[\delta]_{(p,\delta-1)} .
\]
Here is the input and the lifting argument. At loop value one the first vanishing quantum integer is $[3]$ in every residue characteristic, including two and three. The mixed-characteristic criterion in [Spencer, §10.3](https://arxiv.org/pdf/2011.01328#page=32) gives the projector over the residue field at these heights. In his notation $h+1$ has a single nonzero mixed digit. Equivalently, the quantum binomials in row $h$ are units by the [field criterion, Theorem 9.6](https://msp.org/gt/2024/28-3/gt-v28-n3-p11-s.pdf#page=59). For a direct check write $k=3s+t$, $0\le t\le2$. In $[h]!/([k]![h-k]!)$ the simple-zero counts cancel at one. Removing the zeros via the derivatives above leaves, up to sign, $\binom{p^a-1}{s}$, nonzero modulo $p$ since $(1+x)^{p^a}=1+x^{p^a}$ over the residue field. This calculation uses the integral quantum binomial polynomial before reducing modulo $p$.

Impose identity coefficient one and annihilation by every adjacent turnback on both sides. These are linear equations in the diagram coefficients. The solution over the residue field is unique. Indeed, the product of two solutions is each one, since all nonidentity diagrams belong to the turnback ideal. Existence and uniqueness give a square full-column minor which is a unit in $R$. Solve those equations in $R$. Over $\mathbb Q(\delta)$ this is the generic projector by uniqueness, so the remaining equations hold as well. This explains why the variable parameter may still be differentiated even at a bad prime.

With the convention that a closed circle contributes $\delta$, the unnormalized full closure of $f_h$ is $[h+1]$. For clarity, in the generic recursion put $F=f_{h-1}\otimes 1$ and $f_h=F-([h-1]/[h])F e_{h-1}F$. Closing the first term multiplies the preceding trace by $\delta$. Closing the second diagram without its scalar gives the preceding trace by idempotence and removal of the final cup and cap. Starting with traces $1,\delta$ gives the displayed recurrence. This computation takes place generically, so it avoids any separate division by a vanishing quantum integer in $R$.

### A basis with the required row divisibilities

Take the height-one path for the reference. For every other $P$ choose the largest $a\ge0$ with $h=3p^a-1\le H(P)$. Cut the arch diagram at the first time the path reaches $h$. Insert $f_h$ on the $h$ open strands and expand to a vector $v_P(\delta)$ of matchings over $R$.

* The identity term contributes $P$ once. Any other term joins some left open ends to each other and some right ends to each other. On the left this changes openings to closings, on the right it changes closings to openings. The resulting height is everywhere at most the initial one and is strictly smaller at the cut. Sorting by path area therefore gives a triangular change with diagonal one.
* Pair with any matching $Q$. Outside the projector the diagram consists of loops and a noncrossing pairing of its free ends. A same-side pair gives an innermost adjacent turnback and vanishes. Otherwise the unique through pairing closes the projector. Thus $v_P(\delta)^T G(\delta)e_Q$ is zero or a power of $\delta$ times $[h+1]$.
* Evaluating at one shows $v_P(1)\in V\otimes\mathbb Z_{(p)}$. Triangularity, with the height-one vector adjoined, shows these vectors give a basis of that lattice. Pair against $e_Q-e_0$ and differentiate. The term differentiating $v_P$ vanishes because $G(1)(e_Q-e_0)=0$. Every remaining entry in that row is divisible by $2p^a$ in $\mathbb Z_{(p)}$.

Divide each row by its guaranteed factor. The determinant valuation above leaves a unit determinant. The resulting matrix is invertible over $\mathbb Z_{(p)}$, giving exactly the local Smith exponents. The proposed global integers already form a divisibility chain in height order. Their local lists agree at every prime, which proves the theorem.

### Finite checks and tensor powers

| Pairs | Size of $D$ | Smith factors with multiplicities | Rank of $D/2$ modulo two |
|---|---|---|---|
| 2 | 1 | $2$ | 1 |
| 3 | 4 | $2^{[4]}$ | 4 |
| 4 | 13 | $2^{[13]}$ | 13 |
| 5 | 41 | $2^{[40]},4$ | 40 |
| 6 | 131 | $2^{[121]},4^{[10]}$ | 121 |
| 7 | 428 | $2^{[364]},4^{[64]}$ | 364 |
| 8 | 1,429 | $2^{[1093]},4^{[335]},12$ | 1,093 |

[Pure Python](planar_pilot.py) independently counts alternating loops, computes integer determinants through six, binary ranks through eight, and compares the strip formula with a recurrence through 44. [Sage](check_planar_sage.py) computes exact determinants through eight and direct elementary divisors through seven. The [Sage transcript](../artifacts/campaign26/planar_sage.txt) lists size, two-adic valuation, odd part and multiplicities. At eight direct PARI reduction exceeded its default 1 GiB stack. The exact determinant $3\cdot2^{1765}$ in absolute value and rank 1,093 already force the displayed factors by divisibility. The rank defect of $D/2$ is 336, exactly the remaining two-adic valuation, and the single factor of three must occur last.

For $m$ independent copies restricted to $V^{\otimes m}$ on both sides, the first nonzero coefficient of $G(1+s)^{\otimes m}$ is at $s^m$ and equals $D^{\otimes m}$. The ordinary order-$m$ derivative includes $m!$. At each prime the valuation multiplicities of the coefficient are the $m$-fold convolution of the one-copy list. At six pairs, $m=2$, this gives $4^{[14641]},8^{[2420]},16^{[100]}$. This is an integral matrix statement. Turning it into the cost of a physical wire requires specifying the sites, their allowed maps and who knows the address at each decision.
