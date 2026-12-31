# LX · Buying a rotation before the frame is known

[Orders](campaign60_lie.md) · [Forecast](sixty/lie.md) · [Prior price argument](context/irreducibility_proofs.md#4-norm-images-quarter-turns-and-a-priced-hodge-partner) · [Code](sixty/lieproducts.py) · [Evidence and readouts](../artifacts/campaign60/lieproducts.json)

Which second request should an installation prefer? With the standard table public, two complementary quarter turns cost four extra separated products together. An overlapping pair costs six over the rationals. **With the table disclosed only at readout the ordering reverses, to 24 and 22.** In a separate experiment the table is public but the second axis pair is named late. The optimal four-term first installation needs exactly three further terms in the worst case over the rationals. Four individually optimal edge terms need four more.

## 1. What is paid and what is admissible?

There are two independent inputs $x,y$ of length eight. A purchased scalar is $(x^\top u)(v^\top y)$. Only linear readout of purchased scalars is allowed after inputs disappear. The eight coordinate products $x_i y_i$ must be retained except in the explicitly fresh experiment. Thus one may adjust any target matrix by any diagonal before looking for a span of dyads. Prices below count **additional** products. The supplier must be able to answer any one of the requests in the announced menu, with a different linear readout for each. The two dates of installation and readout matter.

Let $E_i=L_{e_i}$ for $1\le i\le7$. The first three constraints are permanent. Use actual addresses $4,5,6,7$ for the four adjustable axes. In characteristic other than two the admissible endomorphisms commuting with the active generators have basis
$$
I,\qquad J_{ij}=E_iE_j\quad(i<j\text{ inactive}),\qquad
\Omega=E_4E_5E_6E_7\quad(\text{all inactive}).
$$
Indeed the 64 even words are a basis by the distinct conjugation characters. A word commutes with precisely the generators outside it. This is the degree-zero fibre of the [adjustable pencil](context/irreducibility_handoff.md#5-four-independently-adjustable-octonionic-directions). Two requests with exactly two inactive axes each can belong to distinct menus. Requiring both menus is weaker than allowing all outputs for their common inactive union.

The checker directly eliminates all matrix commutator systems at $2,3,5,7,11$ for all 16 masks. Order the rows by the number $z$ of inactive axes. At two all signs disappear and the active translations generate the regular binary space of addresses, except at $z=4$ when they preserve two cosets. This gives dimensions eight and sixteen. Reducing the **named** integral requests to prove a lower bound is different from asking for the full commutant in that field.

| $z$ | Odd dimension | Dimension at two | Public coordinates over $\mathbb Q$ | Late table, fixed axes | Late frame and table |
|---:|---:|---:|---:|---:|---:|
| 0 | 1 | 8 | 0 | 0 | 0 |
| 1 | 1 | 8 | 0 | 0 | 0 |
| 2 | 2 | 8 | 4 | 16 | 28 |
| 3 | 4 | 8 | 9 | 28 | 28 |
| 4 | 8 | 16 | 10 | 44 | 49 |

Here the late experiments allow real orthogonal transports of the seven imaginary coordinates, fixing the scalar. The installed dyads and the eight retained coordinate terms stay in **external** coordinates. The two columns differ in whether the named axes move with the transport.

## 2. Public calibration and two-request prices

Work over a field of characteristic different from two. With no retained terms the fresh price of $I,J$ for a single quarter turn is eight when $-1$ splits, by diagonalizing the four two-dimensional blocks. In the nonsplit case it is twelve. In the quadratic extension $I+\mathrm iJ$ has rank four, while both outer matrices of an $r$-term formula have rank eight and each used weight is nonzero. Hence $4\ge16-r$ by the rank inequality. Two coordinate terms and one additional edge term per block suffice. Over an odd prime field this is $12-2M_2(p)$ where $M_2$ is the [Gaussian stable-line count](campaign60_lie.md#3-one-line-two-markings-a-return). The checker produces inverse spectral bases at five and 13 and verifies the edge formula at three, seven and eleven.

With coordinates retained, an additional four terms are necessary since $J$ plus a diagonal has rank at least one on each of four disjoint edges. On edge $ij$ the product $(x_i+x_j)(y_i-y_j)$ supplies the skew reading up to sign and diagonal correction. The Hodge partner $\pm J\Omega$ uses those same edges since $\Omega$ is constant with opposite signs on the two quaternion blocks. This costs zero further products.

Two **noncomplementary** pairs share an axis. Their turns $J,K$ anticommute. On each four-cycle choose a signed coordinate basis $e,-Je,-Ke,JKe$ so their upper triangular nonzeros are $J_{12}=J_{34}=1$ and $K_{13}=1,K_{24}=-1$ in local one-based indices. Put $L=-JK$, so $L_{14}=L_{23}=1$. The argument below verifies and implements the [prior two-request bound](context/irreducibility_proofs.md#4-norm-images-quarter-turns-and-a-priced-hodge-partner).

1. In a cycle the two completed column spaces together have rank at least three. Each contains the direct sum of two full-support lines on its two edges, and their intersection has dimension at most one by propagation around the cycle. Likewise for rows. For six dyads overall there must be a full-support common left normal $h$ per cycle. The right normal is then $h\epsilon$ up to scalar, with $\epsilon=(1,-1,-1,1)$, by the alternating signs on the square. Each completed matrix has rank two on the cycle.
2. Scale rows by $h$ and columns by $h\epsilon$. The completed forms are symmetric with zero row sums, $a uu^\top+bvv^\top$ and $c ss^\top+dtt^\top$, where $u,v,s,t$ are edge differences for $12,34,13,24$ in that order. Write $w=u-v=s-t$. For $a+b\ne0$ use
$$
(a+b)(auu^\top+bvv^\top)=(au+bv)(au+bv)^\top+abww^\top .
$$
Use the other pair similarly and share $ww^\top$. With $h=(1,-1,-1,\theta)$ the coefficients are $-1,\theta,-1,-\theta$. Outside the three-element field in characteristic other than two choose $\theta\ne0,\pm1$. This gives six. The archive uses $\theta=2$ with integral terms and divisors four and twelve, hence also works over odd prime fields larger than three.
3. At three, $abcd=-1$ in normalized signs, so exactly one coefficient sum vanishes. The determinant of the restricted pencil in the basis $u,s,w$ is $xy(xab(c+d)+ycd(a+b))$. Across two cycles some axis has multiplicity at least three but rank drop two. Six independent row and column terms would diagonalize the restricted pencil, contradicting this mismatch. To attain seven, use $h=(1,1,1,\pm1)$ with opposite choices on the two cycles. Normalize by the invertible sum. Each eigenvalue zero and one has one simple and one double Jordan block. The following six-dimensional pair realizes the same normalized chains with seven terms.
$$
\operatorname{diag}(x,x,y,y,x,y)+(x+y)(1,1,1,1,0,0)^\top(1,-1,1,-1,0,0).
$$
The checker constructs the two generalized bases, transports both factors of every dyad and verifies the original eight-dimensional outputs including their coordinate corrections.
4. For integral implementations reduce the named outputs at two. In any cycle with a common kernel, propagation forces all diagonals one and gives a common left kernel too. The two matrices there commute and square to zero. If $h_0$ cycles have such a kernel the generic rank is at most $8-2h_0$ and the two joint spans have rank $8-h_0$. Sylvester gives $8-2h_0\ge2(8-h_0)-r$ for $r$ used terms. Eight additional edges suffice integrally.

All six ordered complementary cases and 24 ordered noncomplementary cases use the actual CD matrices. The archive retains one full canonical example. The signed basis formula transports it to every ordered pair.

## 3. A sharp hedge when the next pair is unknown

First require $J$ with exactly four extra terms. A second noncomplementary turn is disclosed **after this purchase but before inputs disappear**. Its matching can be either $K$ or $L$ on the two cycles above, possibly with the signs of a Hodge partner. The new products may depend on the disclosure. Over $\mathbb Q$ the minimax number of further products is **three**.

**Construction.** In one cycle buy the two $J$ terms of §2 adapted to $K$. In the other buy the analogous pair adapted to $L$. Once the new turn is named use the single missing term for the adapted cycle and two matching edges on the other. The signs in either cycle are free readout coefficients. This also works over odd fields beyond three elements.

**Why two cannot always suffice.** Suppose a single four-term purchase could be completed with two terms in either case. Its realization $A$ of $J$ modulo the diagonal has rank four, so both lists of four factors are independent. In each cycle the column space is a direct sum of two full-support lines on the $J$ edges. In particular no nonzero diagonal lies in the span of the four dyads. Thus the completion $A$ and its coefficients are fixed even if the second menu gives a new readout.

Fix the normalization of §2 for the successful $J,K$ extension. In each cycle take the two $J$ edge differences as basis in both factors of $A$, which is now a diagonal form with two nonzero weights per cycle. For either later extension all six factors in each leg are independent by the joint rank bound. Each turn uses exactly four terms since its completion has rank four. The two shared terms must therefore span the intersections of the respective column spaces and of the row spaces. Those intersections are direct sums of one line per cycle.

For the $K$ extension the common line on a cycle has coordinates $(1,-1)$ in **both** legs. For the $L$ extension the shared column and row lines have coordinates $(1,t)$ and $(1,-t)$ with $t\ne0$. Indeed new row normalizers differ from the old by one scalar on each $J$ edge, as $A$ is fixed. The column normalizers differ by those same scalars up to a common factor and an extra minus sign on the second edge. The alternating vertex signs on the $J,K$ square are $(+,-,-,+)$, and on the $J,L$ square $(+,-,+,-)$. In the new normalization the two shared lines again agree, with both entries nonzero. Undoing the scales gives the asserted opposite ratios.

For the four original terms $x_i y_i^\top$ after absorbing their nonzero coefficients, $y_i^\top A^{-1}x_j=\delta_{ij}$ on the four-dimensional edge coordinates. No original term can be shared in **both** extensions. In some cycle its row and column projections would both have to be nonzero to pair to one, and their required ratios cannot both agree. Thus the two disjoint pairs of shared terms exhaust the four. The row space of either pair must annihilate the column space of the other under this pairing. On a cycle of weights $a,b$ this requires **both**
$$
1/a-t/b=0,\qquad 1/a+t/b=0,
$$
a contradiction in odd characteristic. This proof allows mixing the two cycles in a purchased dyad.

**Frozen edge control.** If the four individual $J$ edges have already been bought, select in each cycle rows on one $J$ edge and columns on its opposite edge. The combined four-by-four submatrix is zero on all installed dyads and diagonals, but a signed permutation on $K$ or $L$. Four further terms are necessary, and sufficient by the matching construction. Over the rationals this gives three different costs for learning the same target. They are two after correct preparation, three under optimal uncertainty and four after the edge commitment. At three the archive's seven-term design also uses four for $J$, but the rational hedge argument for attainment uses a scale unavailable at three. Integrality forces four by §2.

### At three there is no uncertainty surcharge

[Four first terms and all repairs](sixty/liehedge.py) · [Readout vectors](../artifacts/campaign60/liehedge.json)

Over $\mathbb F_3$ the rational construction is unavailable, but the optimum under uncertainty is still **four plus three**. The first seven-term bound already forces this lower bound, even with both labels known. The following finite certificate shows that no extra purchase is needed to accommodate the timing constraint relative to that bound.

Use the same canonical coordinates for $J,K,L$ as above. Write $H=\operatorname{diag}(1,1,1,1,1,1,1,-1)$, $D=H\operatorname{diag}(+,-,-,+,+,-,-,+)$, $D'=H\operatorname{diag}(+,-,+,-,+,-,+,-)$. Let $U$ have columns the first-minus-second difference on each of the four $J$ edges. Put
$$
Q=\begin{pmatrix}1&0&1&0\\-1&0&0&1\\0&1&0&1\\0&1&1&0\end{pmatrix},
\quad X=HUQ,\qquad Y=DU\operatorname{diag}(1,-1,1,1)Q^{-\top}.
$$
Buy the four dyads from corresponding columns of $X,Y$. For a requested turn $M$ use the completion $C(M,R)$ obtained by scaling to $HMR$, subtracting the diagonal of its column sums, and undoing both signs. Then $XY^\top=C(J,D)$. Write $S=X\operatorname{diag}(0,0,1,-1)Y^\top$, $P=\operatorname{diag}(I_4,-I_4)$. Direct elimination gives
$$
\begin{aligned}
\operatorname{rank}(C(K,D)-S)&=\operatorname{rank}(C(PK,D)-S)=3,\\
\operatorname{rank}(C(L,D')-S)&=\operatorname{rank}(C(PL,D')+S)=3,\\
\operatorname{rank}(C(PJ,D)-XY^\top)&=2.
\end{aligned}
$$
This specifies an actual continuation for any of the five other requests up to overall sign. The checker records three or two factors of each residual from pivot columns and the nonzero reduced rows for every first pair. It also checks the initial and final coordinate corrections. The pair-specific edge scheme still needs four after the wrong second choice.

## 4. Which edges of a rectangular associahedron are legal?

Take the chain $X\,T\,Y\,d$ of sizes $1\times8,8\times8,8\times2,2\times1$. Here $X,Y$ are variable, $d=(1,1)^\top$ is public, and $T$ will be $J,K$ or $L$. Insist that every internal node of the chosen bracketing have its **own** output. Linear preprocessing of either input is free, and a bilinear node must be obtainable by linear readout of purchased terms. Later linear nodes take those actual intermediate values. The test allows sharing precomputed terms across bracketings. A separate local gate count at each node would be another problem.

Use independent input channels $Y_1+Y_2$ and $Y_2$, a unimodular choice. On both buy the eight coordinate terms per channel. On the sum buy the six additional terms for $J,K$. On the second channel buy only the four $J$ terms of the same preparation. A full two-entry node $XTY$ requires the reading on **both** channels. The inverse map is $(s,v)\mapsto(s-v,v)$. A node $XT(Yd)$ uses only the sum channel. Thus the pentagon becomes

| Bracketing | Required bilinear intermediate | $J$ | $K$ | $L$ |
|---|---|---|---|---|
| $((XT)Y)d$ | both | yes | no | no |
| $(X(TY))d$ | both | yes | no | no |
| $X((TY)d)$ | sum | yes | yes | no |
| $X(T(Yd))$ | sum | yes | yes | no |
| $(XT)(Yd)$ | sum | yes | yes | no |

For example the rotation $(XT)(Yd)\leftrightarrow((XT)Y)d$ at $K$ needs a new intermediate even though the scalar is unchanged. Set the sum channel to zero. Then the first six terms vanish and §2 forces two new terms on $Y_2$. They suffice, opening exactly the two missing vertices. $L$ still fails even on the sum since all existing terms are supported on the two matchings and their diagonals. The archived ranks of the span, the span with the scalar, and the span with both needed readings are $(10,10,11)$ for $K$ before and $(12,12,12)$ after, with coordinates quotiented out. The code checks independent minors modulo 101. Exact readout is supplied by the integer identities with nonzero denominators there.

The multiplication of **matrices** in this chain is associative. Inserting a replacement $L_a L_b\mapsto L_{ab}$ is a different move. Even the weaker requirement of preserving the image lattice has a separate [exact test](campaign60_lie.md#4-a-sharp-gate-for-replacing-a-composed-arrow).

## 5. When three pairs are admissible together

The preceding menu contains one later choice. A three-inactive-axis fibre contains the span of **all three** turns $J,K,-JK$. At four inactive axes we can take separate readouts in each four-cycle, because the complementary turns differ by the block signs of $\Omega$ and $\Omega$ itself is diagonal. Here are bounds with the eight retained terms. They do not assume additivity of tensor rank across blocks.

**Five integer terms on one cycle.** In the canonical basis use
$$
p_1=(1,1,-1,-1),\quad p_2=(1,-1,1,-1),\quad
p_3=(1,-1,-1,1),\qquad f=(1,1,1,-1).
$$
For each turn $M$ put $F_M=M-\operatorname{diag}(\mathbf1^\top M)$, so column sums vanish. Only $F_J$ is nonzero on $p_1$, only $F_K$ on $p_2$, only $F_L$ on $p_3$. On $f$ we have $F_K f=F_J f+F_L f$. This gives three individual dyads plus two shared ones in the dual input basis. All output vectors are even and twice the dual basis is integral. This is the ten-term design in the archive and it also supplies all Hodge partners. It costs ten extra terms over the integers and gives an upper bound of ten on the minimum.

**One four-cycle requires at least five over the reals.** Write $J(v)=v_1J+v_2K+v_3L$. It satisfies $J(v)^2=-\|v\|^2 I$. Suppose $D(v)+J(v)$, with any linear diagonal correction, were a combination of four dyads with linear coefficients. For $v\ne0$ at least two coefficients are nonzero since the skew part of a single dyad has rank at most two. Thus any three coefficients are independent and we can scale their unique dependence to a zero sum. On the six input lines where only two coefficients remain, the completed matrix has rank at most two. Choose representatives $v$ by taking coefficient vectors $e_i-e_j$. The six $v$ are the differences of four affinely independent points in $\mathbb R^3$.

At any such $v$ the two matrices $D\pm J(v)$ are transposes, both of rank at most two. The eigenspaces of $J(v)^{-1}D$ at $1,-1$ have dimension at least two apiece. Squaring gives
$$
D J(v)D=-\|v\|^2 J(v).
$$
Thus the diagonal entries at the ends of each occupied edge have product $-\|v\|^2$. A triangle is impossible over the reals. Each pair of the four points agrees on at least one coordinate. When the difference uses exactly two axes, its diagonal lies in the span of the constant vector and $p_j$ for the **missing** axis $j$, by alternation on a square. A constant diagonal alone is impossible for any nonzero tested difference.

There are only two patterns to consider.

* If no coordinate is shared by three points, each coordinate must cover two disjoint edges to cover all six. They are the three perfect matchings. After translation the four points have coordinates $(\pm a,\pm b,\pm c)$ of one parity with $abc\ne0$. For each missing axis the two corresponding differences span its coordinate plane. Linearity then forces the diagonal on every axis to be constant, a contradiction on the differences.
* If three share the first coordinate, the fourth must agree with two of them on a second coordinate and with the remaining one on a third. Up to permutation and translation write the four points $(0,0,a),(0,0,b),(0,c,0),(d,0,0)$ with $a\ne b$ and $cd\ne0$. When $ab\ne0$ the two planes through the third axis spanned by the respective difference pairs force a constant diagonal on that axis, contradicting the difference $a-b$. If one of $a,b$ is zero, use the three differences among the three nonzero points. Each uses two axes and their oriented sum vanishes. Independence of $1,p_1,p_2,p_3$ forces all three diagonals constant.

**Why mixing the two cycles still needs at least nine.** The following detail matters because a lower bound per block alone would not justify summing them. A completed cycle has joint column and row ranks at least three. They cannot both be three. A common left and a common right normal would have full support and their coordinatewise ratios would have to alternate on a triangle. Say the column rank is three. The transposed case is symmetric.

Let $h$ be its common left normal and scale rows and columns by $h$. Each scaled turn is a sum on its two edges of
$$
h_i h_j M_{ij}(e_i-e_j)(e_i+e_j)^\top,\qquad i<j,
$$
forced by zero column sums. The three resulting two-dimensional images, spanned by the two differences on each matching, have zero triple intersection. Therefore any input on which the three outputs span at most a line belongs to the kernel of at least one turn. Every such kernel lies inside the hyperplane $\mathcal H=\langle p_1,p_2,p_3\rangle$. Yet a generic pencil member has rank three **on** $\mathcal H$. In this basis its three columns are the respective columns multiplied by $v_1,v_2,v_3$ in the matrix
$$
\begin{pmatrix}
0&c-d&e-f\\
a-b&0&e+f\\
a+b&c+d&0
\end{pmatrix},
\quad
(a,b,c,d,e,f)=(h_1h_2,h_3h_4,h_1h_3,-h_2h_4,h_1h_4,h_2h_3).
$$
The determinant before multiplying the columns is $2h_1h_2h_3h_4\sum h_i^2$ by expansion. Hence the generic kernel line is **outside** $\mathcal H$.

Suppose eight dyads suffice for both cycles, padding if necessary. Write the pencil $P\operatorname{diag}(\ell_i(v))Q^\top$. Keep only nonzero used coefficients.

* If the joint row rank is eight, the eight right factors are independent. Evaluating at their dual basis gives inputs where outputs span at most a line. Their projections to any column-rank-three cycle could not span that cycle, by the hyperplane just proved. The analogous obstruction holds with rows and columns exchanged. Thus if either joint rank is eight, both must be eight. Normalize by any generic invertible member. The family then diagonalizes simultaneously, and the same holds on each invariant cycle. Indeed a commuting diagonalizable family remains so on an invariant subspace by its spectral projections. Undoing normalization would give four terms per cycle, already excluded.
* Otherwise the joint ranks are seven and seven, with a column-rank-three cycle and a row-rank-three cycle. Generic total rank is six, so there must be eight terms and both $P,Q$ have rank seven. For a generic $v$ take a nonzero kernel vector $y(v)$ supported on the first cycle. The first cycle has full joint row rank, so $Q^\top y(v)\ne0$. If $\ker P=\langle c\rangle$, scale $y(v)$ so that $Q^\top y(v)=(c_i/\ell_i(v))_i$. Group proportional linear forms. For each distinct form with nonzero numerator, multiply by that form and specialize to a generic point of its zero plane. This yields a constant vector in the image under $Q^\top$ of the first cycle, supported on that group alone. Its preimage in the first cycle is unique, and under the entire pencil its outputs span at most a line because only proportional weights act there. Thus it belongs to $\mathcal H$ in the scaled coordinates. Summing these vectors divided by their forms puts the generic $y(v)$ itself in $\mathcal H$, the contradiction.

### Nine rational products when three axes are inactive

[Construction](sixty/lienine.py) · [Actual dyads and readout coefficients](../artifacts/campaign60/lienine.json)

The lower bound is attained. In this experiment both cycles must use the **same three outputs**. They can share three dyads across the cycles by arranging different normalizations. In the first cycle take $h=(1,1,1,1)$, in the second $h=(1,3,3,3)$. Scale and complete the columns as above. Write the second input in the basis $\mathbf1,p_1,p_2,p_3$. Across the three output matrices the responses on $p_i$ are supported only in column $i$, and these three response vectors give a basis of the output hyperplane by the determinant above. Use them as the first-leg coordinate frame, allowing a separate row scale on each. In other words, view each fixed second input as a matrix with three rows of remaining first-leg coordinates and three columns of requested outputs.

For the first cycle leave these rows unscaled. For the second multiply the rows by $21/6,28/6,56/6$. The three $p_i$ now contribute individual diagonal directions on each side. The two constant-input responses become
$$
A=\begin{pmatrix}0&1&0\\0&0&1\\1&0&0\end{pmatrix},\qquad
B=\frac16\begin{pmatrix}-6&18&9\\12&-8&24\\48&24&-16\end{pmatrix}.
$$
The required six-by-three response space contains the six individual diagonal directions and $(A,0),(0,B)$ stacked vertically. A span of nine dyads on the first leg and **output** leg suffices to realize the original tensor. Indeed expand these eight responses in that span. The expansion coefficients give linear forms on the second input. Contracting each dyad with the first input, multiplying by its second form and distributing the output coefficients uses one purchased product per dyad.

Keep the six individual diagonal dyads. For a three-by-three matrix with every off-diagonal entry nonzero, a rank-one completion of the diagonal exists if and only if the two oriented three-cycle products agree. This follows by fixing one row scale and solving successively around the six off-diagonal positions. For $tA+B$ the condition reads
$$
(t+3)(t+4)(t+8)-12=(t+2)(t+6)(t+7)=0.
$$
All three roots are nonzero and the six off-diagonal entries are nonzero at each. Write the completion as $v_t c_t^\top$. Buy the three additional dyads $(v_t,v_t/t)c_t^\top$ in stacked coordinates. Modulo the six diagonal terms their projections are
$$
(tA+B,\ A+B/t)=t(A,0)+(B,A)+t^{-1}(0,B).
$$
The three weight vectors $(t,1,1/t)$ are independent by Vandermonde. Thus we can isolate both required constants while cancelling a shared unwanted term. This gives **exactly nine** over $\mathbb Q$ and $\mathbb R$. The checker reverses every change of basis and verifies all entries of the original signed targets for 24 orientations. One raw integral list has final divisors $1680,2520,5040$. This particular installation therefore needs division, and its coefficient sizes are a separate charge.

### Independent Hodge readouts force ten

With four inactive axes, in each of the three matching pairs we have both signs across the cycles. Over the reals this allows the three skew outputs on either cycle **independently** by taking half-sums and half-differences. Ten terms from the separate integral construction suffice. The following projection argument rules out nine even when every dyad is allowed to cross the cycles. In particular it avoids assuming additivity of a general tensor rank.

Suppose there were nine, the only smaller number left by the preceding bound. Denote the two cycle spaces by $A,B$ in this argument. Write the nine dyads as
$$
\binom{x_i}{u_i}\binom{y_i}{v_i}^{\!\top},\qquad
x_i,y_i\in A,\quad u_i,v_i\in B,\qquad i=1,\ldots,9.
$$
Every target is determined modulo the coordinate diagonals. Choose a linear readout for the six independent skew outputs and denote the resulting six-dimensional space of coefficient lists by $D\subset\mathbb R^9$. Each slot is used somewhere, or eight would suffice. The two cross matrices vanish for every coefficient list in $D$.

1. The $x_i$ or the $y_i$ span four dimensions. Otherwise the three completed skew matrices in the first cycle would have both a common left and a common right normal, impossible by the triangle argument. Transpose throughout if necessary so the $x_i$ span four dimensions.
2. Let $S$ be the set of indices compulsory in **every** basis chosen from the $x_i$. Put $s=|S|$. Their vectors are independent, and the span of the others has dimension $4-s$ by extending any basis of the others. If $s=4$, only those four terms could contribute to the first cycle, already impossible.
3. Consider all readings prescribing just the $B$ turns and zero off-diagonal entries in $A$. The resulting $A$ blocks are diagonal. Suppose some position $j$ in these diagonal blocks vanishes identically. For any $i\notin S$ choose an $x$ basis avoiding $i$. There is a linear map $\Phi:A\to B$ sending each basis member $x_k$ to $-u_k$. Project the left factors to $u_k+\Phi x_k$ and the right factors to $v_k+\Psi y_k$, where $\Psi:A\to B$ uses only coordinate $j$. These projections preserve the $B$ block on every such reading. Indeed the cross matrices are zero and the remaining extra term $\Phi D_A\Psi^\top$ is zero by the missing position of the diagonal $D_A$. They remove four terms. If $y_i[j]\ne0$ take $\Psi$ to kill the right factor of slot $i$ as well, leaving at most four terms for $B$, impossible. Thus $y_i[j]=0$ for every $i\notin S$.
4. Column $j$ on the $A$ targets needs at least three independent directions from the three matching edges there. Hence $s\ge3$ and so $s=3$. For all $k\in S$, $y_k[j]\ne0$. For every $B$-only reading that column in the $A$ block vanishes, forcing all three coefficients on $S$ to vanish by independence. Every resulting $A$ diagonal has image inside the same one-dimensional span of the remaining $x_i$. Hence at least three positions vanish identically. Applying step 3 at each of them puts all remaining $y_i$ on a common coordinate line as well. Those terms contribute at most one dyad in $A$, again giving at most four.
5. Therefore some $A$ block in the linear family is an **invertible diagonal**, by avoiding four proper hyperplanes. By symmetry so is some $B$ block. We finish by a commutator test.

Write the local diagonal as $D_0$ with entries $d_i$ and take two locally completed turns $M_i,M_j$. In
$$
[D_0^{-1}M_i,D_0^{-1}M_j]
$$
the diagonal vanishes, since the two matchings are disjoint. On an edge of the **third** matching, the two length-two paths have opposite signs by anticommutation. The commutator entry therefore equals a signed nonzero row scale times $1/d_a+1/d_b$, where $a,b$ are the complementary vertices. The reverse entry vanishes under exactly the same condition. Diagonal corrections cannot affect those edges. Some pair of vertices has nonzero reciprocal sum, since three nonzero scalars cannot be pairwise opposite. Choose the third matching accordingly. The two-by-two minor on that edge is nonzero, giving rank at least two.

For each projected cycle this exhibits a nonzero minor as a rational function of the normalizing member and two other members of the six-dimensional family. Clear denominators in each projected block separately. Simultaneously avoiding these two polynomial zero sets, both determinant zero sets and the nine zero weights of the normalizing member is possible over the reals. The resulting block diagonal commutator has rank at least four.

But normalizing a nine-dyad family of eight-by-eight matrices at an invertible member with all weights nonzero gives matrices $P D_i Q$ for diagonal $D_i$ and $P Q=I_8$. Here $P$ has nine columns, with the original weights of the normalizing member absorbed. Since $I_9-QP$ has rank one and the diagonal matrices commute, every such commutator has rank at most two. This contradiction proves the **ten-term minimum** even allowing arbitrary extra diagonal coefficients. The integral construction attains the real lower bound.

Consequently, at three inactive axes the exact public price is nine over $\mathbb R,\mathbb Q$ and lies between nine and ten integrally. At four it is ten in all three settings. The extra direction $\Omega$ itself costs no dyad. What raises the cost is the ability to ask for the two cycles **independently**, which destroys the coupling used by the nine-term construction.


### An integral obstruction to the nine-term method

For integral formulas the minimum is exactly ten under a natural extra hypothesis. After their coordinate corrections suppose the three integral turns have a common left or a common right normal in **each** cycle, as in the coupled construction. The choice of side may differ. The relevant normal has full support. On any matching edge the two diagonal entries of the completed block must have product $-1$. Integrality forces them to be opposite signs, so modulo two every completed turn on that cycle becomes identity plus its matching translation.

Over $\mathbb F_2$ identify a four-cycle's coordinate space with the regular representation of the Klein four group, and set $a=1+g,b=1+h$ for its first two translations. Thus $a^2=b^2=0$ and the three completed matrices act by multiplication by $a,b,a+b+ab$. Discard the common kernel $\langle ab\rangle$ and the unused constant codomain coordinate. With domain $1,a,b$, codomain $a,b,ab$ and a common invertible change of output variables the two copies have identical matrix pencils
$$
\begin{pmatrix}
x&0&0\\
y&0&0\\
z&y&x
\end{pmatrix}.
$$
Their direct sum needs at least ten dyads. The four leading rows across the two cycles are independent as rows of linear forms. Choose four terms whose projected left factors on these rows are independent, and subtract linear combinations of the leading rows from the two last rows to kill those four contributions there. Regardless of the subtractions, the two remaining rows have six independent columns as vectors of linear forms. Inspect $z$ first on the two initial columns, then $x,y$ on the four others. At least six terms must therefore remain.

This excludes even changing the rational nine-term list within this normalization to remove its divisors. A general nine-term integral formula, if one exists, must leave at least one cycle without either common normal. The proof reduces fixed **integral completions** and does not assign a cost to a freely reoptimized characteristic-two observer.

**A late Hodge disclosure costs two net slots on this installation.** Freeze the nine rational products just constructed before asking for the remaining signs. The first six dyads have their first factor confined to one quaternion cycle, so reflecting it by $\Omega$ only changes the sign. For the other three buy their reflected copies. Applying the same coefficients to the reflected list reads $\Omega J,\Omega K,\Omega L$ up to the available diagonals. Conversely stack the nine off-diagonal rows and the three demanded off-diagonal Hodge rows. The [independent coefficient test](../test_composition60_lie.py) gives rank twelve over $\mathbb Q$. Thus this purchase needs **exactly three further products**, twelve in total, versus ten from the outset. The result concerns this specific list. It does not show that every optimal nine-term purchase has the same late price.

## 6. The table arrives after purchase

Take the historical hidden law $x\star y=g((g^{-1}x)(g^{-1}y))$, $g\in O(7)$ extended by the identity on the scalar. At installation $g$ is unknown. At readout the required matrix is public, for example because the law was calibrated separately. No free oracle acts on $x$ or $y$. First keep **all named axes fixed externally**.

For a pair $i,j$ the turn $L^\star_i L^\star_j$ is skew and preserves the $ij$ plane with a fixed quarter turn there. Its remaining skew edges lie in the complementary six coordinates, including the scalar. Conversely the span of the possible matrices projects onto all $1+\binom62=16$ edge directions. To see it, transport the table by permutations of the seven imaginary units. In old addresses the signed matching translates by the XOR of the two assigned labels. Every complementary edge occurs. For an edge from the scalar, assign the XOR to the other endpoint. For two imaginary endpoints choose a disjoint pair having that same XOR, which exists among the three imaginary pairs at a fixed nonzero translation. Now act by independent signs $s_i$ on the external imaginary basis, with $s_0=1$. The edge $kl$ picks up the character $s_i s_j s_k s_l$. These are distinct, including the constant character on $ij$. Character projection therefore isolates each occurring edge. The checker enumerates all 5,040 permutations and records the support and hit counts before projection.

This is also an exact price. Modulo the installed diagonals each additional product supplies at most one dimension. The edge formula attains the bound. Two complementary requests have eight common directions, the two selected edges and the six edges on the remaining four coordinates. Two requests sharing an axis have ten common directions, the complete graph on the five remaining coordinates. Thus the respective prices are **24 and 22**. With any three inactive axes the union fills all 28 skew directions.

For four inactive axes we must add $\Omega^\star$. This symmetric involution commutes with the three permanent generators and anticommutes with the four others. Write $M=\Omega^\star$ and $\lambda=\langle 1,M1\rangle$. Its two diagonal blocks on the permanent quaternion **coordinate space** $\langle1,e_1,e_2,e_3\rangle$ and the remaining four coordinates equal $\lambda I$ and $-\lambda I$. Indeed evaluate $\langle E_i^\star 1,M E_j^\star 1\rangle$ using the sign of commutation and the Clifford relation. Off-diagonal entries within a block vanish by symmetry, and $\langle1,M E_i^\star 1\rangle=0$ for a permanent generator by skewness. This argument does not require the coordinate space to remain a subalgebra.

All 16 cross-block symmetric edges occur. For example choose a permutation making the XOR of four adjustable labels nonzero. It cannot equal a permanent label, since it is also the XOR of the complementary triple. Hence the scalar pairs with an adjustable axis, and the remaining three permanent coordinates do likewise. Permuting within the two named triples or fours and projecting sign characters isolates every cross edge. These are independent from the skew edges over the reals. Buying both ordered products on a cross edge gives both signs. The full answer is **44** extras. The fixed-axis counts also apply as lower and upper bounds for an integer installation with integer signed-permutation transports. The lower bound extends scalars and the upper uses only integral edge formulas.

If instead the external axes travel with the unknown frame, the requested turns are $gJg^{-1}$. Their span contains all 28 skew edges already for one turn, by signed permutations. The diagonal volume moves by conjugation, and its off-diagonal part fills the 21 symmetric edges among the seven imaginary coordinates. Rotate any two coordinates of opposite diagonal sign through a nontrivial plane angle and subtract the opposite angle, then permute. No such rotation introduces a symmetric edge involving the scalar. Thus this version costs 49 for the full observer. Here true rotations are needed, since signed permutations alone preserve diagonality of the volume. If the moving frame is known before purchase and even the sunk coordinates can move, a simultaneous basis change instead recovers the public calculation.

### Why the distinction matters

The [LIX calibration theorem](campaign59_multiply.md) and [fixed probes](campaign59_fourprobes.md) price vector-valued calls on chosen axes. Three adaptive or four fixed calls recover an arbitrary real transported law under those assumptions. Those prices concern learning the law. Our additional terms measure which separated products of **different unknown inputs** survive until after learning it. If the law never becomes available, even retaining all input products cannot generally determine a requested reading. For example the standard law and its transport reflecting $e_1$ give opposite entries on $(e_0,e_1)$ for the request $E_4 E_5$, with identical purchased data. Conversely signs in a permitted table change are enough to force the large calibrated span. The arithmetic edge calculation therefore predicts exactly when deferring calibration is expensive, while the probe theorem supplies an independent means of making that later readout meaningful.


## 7. A single physical answer before installation

[One-query check](sixty/liequery.py) · [Purchased vectors](../artifacts/campaign60/liequery.json)

Now perform one of those interventions. Before installing, obtain the response $u\star v=w$ with $u=e_4,v=e_5,w=e_1$. The last is the answer in the historical table. Use the fixed external axes and learn the rest of the law only after the inputs disappear. Charge the early call separately. The following **exact real prices** hold in this response fibre.

| Requested turns | Span dimension off the diagonal | Additional products | Without that early answer |
|---|---:|---:|---:|
| $45$ | 7 | 8 | 16 |
| $45,67$ | 10 | 11 | 24 |
| $45,46$ | 17 | 18 | 22 |
| $45,46,56$ | 21 | 22 | 28 |
| Seven requests at full inactivity | 32 | 33 | 44 |

A single earlier answer reverses the preference back toward the complementary pair. It does **not** make the table known. Reflect $e_6$ in the external basis and transport the standard law. The response remains fixed while the $67$ entry of the $45$ turn changes sign.

**Why the answer restricts the span.** The quaternion space $H=\langle1,w,u,v\rangle$ now has a fixed multiplication. Its complement $C=\langle e_6,e_7,e_2,e_3\rangle$ is preserved by $H$ multiplication by adjointness. In this paragraph products use the transported law. On $H$, $J=L_uL_v$ acts by $L_w$. On $C$ it acts by $-L_w$. To see this, $L_uL_vL_w$ is a traceless involution by anticommutation with a fourth generator and is $-I$ on $H$. This also proves $L_a L_b|_C=L_{ba}|_C$ by linearity in $a,b\in H$. For a unit imaginary $t\in C$ the isometry $h\mapsto ht$ identifies $H$ with $C$. Thus $C C\subset H$ by writing a first unit vector as $t$, and using $t(ht)=-\bar h$ for the second.

There are two fixed skew edges on $H$ tied in $J$ and six possible skew edges on $C$. For a mixed turn $L_u L_t$, $u$ pairs only with $t$. All other edges join $H\setminus\{u\}$ to $C\setminus\{t\}$ in the displayed bases. This adds at most ten directions, or fourteen for both turns sharing $t$. At full inactivity allow all 16 cross edges.

For the complementary pair let $t=e_6,s=e_7$ and $m=ts\in H$. On $H$ we have $L_t L_s=R_m$. Indeed $s=mt$, so $s x=(m\bar x)t$ and $t(sx)=x m$. Its skew contribution there is thus in the span of $R_w,R_u,R_v$. Together $L_w,R_w$ allow the two individual skew edges. The other two give the two remaining skew matchings and need at most three terms by §2 on this single four-cycle. This gives eleven including $C$.

At full inactivity, $\Omega|_H=L_w R_m$ adds at most two off-diagonal symmetric directions, since $L_w R_w$ is diagonal. By §6 the restriction to $C$ adds at most four symmetric edges between its first and last pairs. It follows that the full span has dimension at most $6+10+16=32$ away from the diagonal.

**Finite lower certificate.** Fix $H$ pointwise and use the 384 signed permutations of $C$ as transports. For each menu form the off-diagonal rows of all corresponding targets. Ranks modulo 101 already reach the displayed dimensions. The code also solves for the actual purchased dyads in the reverse direction, by inverting a rational minor and checking every entry with denominators cleared. Thus the finite family spans the real upper spaces just described. It suffices to realize those finite targets simultaneously.

Every row of the price table needs at least one product beyond the span dimension. Equality would require a dyad basis entirely in that off-diagonal space. For the first four menus it is skew. A rank-one matrix with skew off-diagonal part supported nontrivially at $ij$ has both factors nonzero there, and cannot use a third index since their ratios would alternate on a triangle. So it supplies only an individual edge. In every case the span on $H$ has a tied pair of edges, impossible for such a basis. For the last menu, split $H$ into coordinate pairs $(1,w)$ and $(u,v)$. The off-diagonal two-by-two blocks between the pairs are independent matrices of complex-scalar form $\left(\begin{smallmatrix}a&-b\\ b&a\end{smallmatrix}\right)$ by the preceding $R_u,R_v,L_wR_u,L_wR_v$ expressions. These blocks have rank zero or two. Any dyad lying in this space has both blocks zero, so cannot form the proposed basis.

**Seven terms on $H$ at full inactivity.** Two give the individual skew edges inside the pairs. For the other five identify a complex number with its column of two real coordinates. Let
$$
c=1+\mathrm i,\quad t\in\{1,\mathrm i,1+\mathrm i\},
\qquad\text{or}\qquad
c=-1+\mathrm i,\quad t\in\{1,1+\mathrm i\}.
$$
Buy the real dyads with left factor $(t,-2t/c)$ and right factor $(c/t,1/t)$, concatenating the two real columns on each side. The archive doubles the right factors to keep them integral. The resulting five dyads have the same residual outside the desired space. In complex coordinates the real outer product $a b^\top$ acts on $z$ by $(a\bar b z+ab\bar z)/2$. The two antilinear cross coefficients are fixed and the two internal symmetric off-diagonal sums depend only on $\operatorname{Im} c$ and $\operatorname{Im}(-2/c)$, also fixed. The two linear cross coefficients are proportional to
$$
\frac{t}{\bar t}\left(1,-2\frac{\bar c}{c}\right).
$$
For the first $c$ the phases $1,-1,\mathrm i$ affinely span one real plane. The second $c$ gives two independent points in a complementary plane. Thus the four differences span the desired four cross directions after removing individual internal skew readings. Ten terms on $C$ and 16 cross edges now give 33. These are real scalar formulas, without an integral optimality assertion.

The next calibration test is a **second** actual earlier query. Compare a new quaternion edge to a mixed edge through $e_6$ in the first response fibre. Keep the two incoming responses while moving a surviving matrix entry as the lower control. For the public installation, resolving the integral three-axis price in §5 would isolate the remaining purely algebraic losses.
