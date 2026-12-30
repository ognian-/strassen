# What an integral filtration costs on the twenty coordinates

[Local Galois representations](crystal.md) · [Balanced residues in all sizes](balanced.md) · [Fixing the numerical products](unit_torus.md) · [How to certify optimality](stable.md) · [Arithmetic operator test](operators.md)

Two different losses appeared in our direction-recovery experiments. One was the total index of the forgotten lattice. Another was the denominator needed to restore every direction. We can now compute both in an example with a Hodge filtration. The direct link to `gln` is the [determinant test on filtered subobjects](crystal.md#1-what-the-formalization-supplies). Everything integral below is an additional problem we pose on the resulting filtered vector spaces.

## 1. Statement

Use the field $E$ with uniformizer $\pi$ over an unramified extension of $\mathbb Q_p$, where $\pi^{4L}=p$. Denote its valuation by $\nu(\pi)=1$, its ring of integers by $\mathcal O$. The **base** of the filtered module stays $\mathbb Q_p$ so its Frobenius $F$ is linear. The twenty lines have labels $T$, the triples from $0,\ldots,5$. The filtration is full at zero, the kernel $K$ of the fifteen pair totals at one, and zero at two. Put $z_T$ equal to the [old alternating interaction](crystal.md#3-use-exactly-the-old-interaction). The eigenvalues have valuations $L+t z_T$ with $|t|=c<L$. Write $b=L-c$.

Use full $\mathcal O$-lattices with the following strong divisibility condition
\[
             M=FM+p^{-1}F(M\cap K).                                  \tag{1}
\]
Let $M^+=\bigoplus_i\operatorname{pr}_i M$ be the sum of its projections on the specified lines. We price the failure of $M$ to split by the length of $M^+/M$ and the least $d$ with $\pi^d M^+\subset M$. The latter is the maximum of the individual projector prices. These are intrinsic lattice questions. We do not identify $M$ with an integral realization of a specified [group](groups.md) or an automorphic lattice.

**With free unit labels** the least length is $30L-10c$ and the least $d$ is $3L$, allowing finite unramified coefficient extension. Moreover the following list simultaneously minimizes the **sum of the first $j$ elementary exponents for every $j$**. Brackets give multiplicities.
\[
     0^{[5]},\ b^{[4]},\ L,\ (L+b)^{[3]},\ (2L)^{[2]},
                 (2L+b)^{[3]},\ (3L)^{[2]}.                          \tag{2}
\]
We give explicit simple spectra at $p=101$. Once these are fixed the same minima hold. For $L=4$ we arrange that **every labelled proper-face determinant is exactly the same throughout**.

| $t$ | Minimum length | Minimum $d$ |
|---:|---:|---:|
| 0 | 120 | 12 |
| $1,-1$ | 110 | 12 |
| $2,-2$ | 100 | 12 |
| $3,-3$ | 90 | 12 |

Length recovers $|t|$ here. Neither price recovers its sign. The [filtration tests](crystal_arity.md) do distinguish the two signs when $c>0$. Three comparisons must be kept separate. The seven systems have a common set of products. Prescribing instead the **numerical** products of [the original example](crystal.md) forces a [cubic constraint](unit_torus.md). Prescribing every original unit fixes still more information.

## 2. A useful lattice test

This step also works for $n$ lines and a filtration step of rank $r$ with $\sum_i\nu(\lambda_i)=r\nu(p)$ and positive valuations. The right side in (1) is $p^{-1}F(pM+(M\cap K))$. The intersection is saturated in $M$, hence a direct summand. In an adapted basis the volume of the right side equals that of $M$. Consequently either inclusion in (1) suffices. More generally the family of solutions of (1) is closed under intersections by the inclusion into $M$, and under sums by the reverse inclusion.

For existence on any of our weakly admissible positive modules, first forget $E$ and use [Laffaille, §3.1 and Théorème 3.2](https://www.numdam.org/article/BSMF_1980__108__187_0.pdf#page=11) on the base $\mathbb Q_p$. In weights zero and one an adapted lattice satisfies the inclusions just used. Sum the translates by a $\mathbb Z_p$-basis of $\mathcal O$. This is an $\mathcal O$-lattice, still satisfying (1). See [the coefficient argument](crystal.md#4-coefficients-and-irreducibility) for the weak admissibility hypothesis. The explicit constructions below also prove existence directly.

Let $G$ have columns a basis of $p^{-1}(M\cap K)$. By (1),
$M=\sum_{j\ge0}F^{j+1}G\mathcal O^r$. Indeed the first $n$ terms suffice by Cayley–Hamilton and $F^j M\to0$, or by nilpotence modulo $\pi$. Divide each row of $G$ by a generator of its content ideal. Call the resulting matrix $A$. Performing those divisions and dividing by $F$ on the ambient space identifies $M\subset M^+$ with
\[
       P=\sum_{j\ge0}F^j A\mathcal O^r \ \subset\ \mathcal O^n .          \tag{3}
\]
Each row of $A$ is primitive. Row ranks over $E$ are the projection ranks of $K$. Two further consequences are
\[
 pF^{-1}A\subset P,\qquad A:\ (\mathcal O/p)^r \xrightarrow{\sim} P/FP. \tag{4}
\]
The first follows from $pG\subset M$. The second is surjective by generation, then bijective by length. We use matrix inclusions for the lattices generated by the columns.

Here is a convenient converse for explicit examples. Let $Z$ be a basis matrix for $K\cap\mathcal O^n$ with primitive rows. Put $P=\sum_{j\ge0}F^j Z\mathcal O^r$. If this has full rank and $pF^{-1}Z\subset P$, the same argument gives the isomorphism in (4) with $A=Z$. Thus $FP\cap K=pZ\mathcal O^r$, since $P\subset\mathcal O^n$ and $Z$ is saturated. It follows that **$M=FP$** solves (1) with the original filtration, and $M^+=F\mathcal O^n$.

## 3. The lower bounds

Use the [five-vertex coordinates](slopes.md#3-six-labels-give-a-five-vertex-graph) $y_{ij}=x_{0ij}$. Complementary rows are negatives. In the order $24,25,34,35$ followed by $12,13,14,15,23,45$ denote the two sets by $T_0,R$. The first four coordinates and $y_{23}$ give the saturated matrix $Z=(B;-B)$, stacked, where
\[
 B_{T_0}=[I_4\ 0],\qquad B_R=
 \begin{pmatrix}
 -1&-1&0&0&-1\\0&0&-1&-1&-1\\0&1&0&1&1\\
 1&0&1&0&1\\0&0&0&0&1\\-1&-1&-1&-1&-1
 \end{pmatrix}.
\]
Both parts have rank four over every residue field, with kernels generated respectively by $n_0=(0,0,0,0,1)^t$ and $e_0=(1,-1,-1,1,0)^t$. All entries of $B_Rn_0$ and $B_{T_0}e_0$ are units. In the doubled matrix denote the four high, four low and twelve middle positions by $H,D,R'$ respectively. In case of a tie make the same split as at $t>0$. Their valuations are $L+c,b,L$.

Let $D_j$ be the minimum valuation of a $j$-minor in (3), the sum of the $j$ smallest exponents. In expansion by time blocks each time $k$ can use at most five rows, including at most four middle rows. This latter constraint is the part supplied by the face geometry. A row selected at time $k$ costs at least $k\nu(\lambda_i)$. Give the high and middle rows weight $s$ and the low rows weight $w\le s$. Set $\alpha_0=s,\ \beta_0=0$ and both offsets zero after time two. In each line below one checks
\[
 k\nu(\lambda_i)\ \ge\ h_i-\alpha_k-\beta_k [i\in R'],\qquad
 h_i=\begin{cases}s&i\in H\cup R',\\ w&i\in D.\end{cases}
\]

| $s$ | $w$ | $\alpha_1$ | $\alpha_2$ | $\beta_1$ | $\beta_2$ |
|---:|---:|---:|---:|---:|---:|
| $b$ | $b$ | 0 | 0 | 0 | 0 |
| $L$ | $b$ | 0 | 0 | 0 | 0 |
| $L+b$ | $2b$ | $b$ | 0 | 0 | 0 |
| $2L$ | $2b$ | $b$ | 0 | $c$ | 0 |
| $2L+b$ | $3b$ | $2b$ | $b$ | $c$ | 0 |
| $3L$ | $3b$ | $L+b$ | $b$ | $c$ | $c$ |

Thus
\[
          D_j\ge js-4(s-w)-5(s+\alpha_1+\alpha_2)-4(\beta_1+\beta_2). \tag{5}
\]
The maximum of these lines and zero is the partial-sum polygon of (2). For $D_{20}$ the last line gives $30L-10c$. For the maximum exponent one needs a separate lower bound. On the sixteen high and middle rows the first three times supply only fifteen columns, and later times vanish modulo $\pi^{3L}$. A primitive covector on those rows killing the first fifteen columns gives $d\ge3L$.

## 4. Make the lower bounds sharp

Put $\rho=\pi^{2L}$. Use representative and complementary eigenvalues $\lambda_i,\mu_i$ with $\lambda_i\mu_i=\rho$. For $t\ne0$ take the representative units
\[
             (x,y,y^{-1},x^{-1},v_1,\ldots,v_6),
\]
and reciprocal units on the complements. Reversing $t$ gives the same spectrum under the permutation $w$ of the earlier construction. At $t=0$ multiply each unit by $r_0^{z_T}$, to avoid coincidences at equal valuations. This factor and every change in the power of $\pi$ have product one on each proper face.

Write $S=\operatorname{diag}(\lambda_i+\mu_i)$ on the ten representatives and $Q=[B,SB]$. Require distinct residue units within each valuation class and
\[
                  \nu\det Q=3b+2L .                                   \tag{6}
\]
For $c>0$ the leading coefficient uses exactly three transversal rows and two middle rows in the second block. Four transversal rows would leave only middle rows in the first block, of rank four. Write $U$ for the diagonal of the four low units in the residue field and $C=\operatorname{diag}(v_j+v_j^{-1})$. The coefficient is that of $X^3$ in
$\det[B,\operatorname{diag}(XU,C)B]$. In each sign it is nonzero as a Laurent polynomial over any field. For example take second-block rows $24,25,34,45,12$. Both complementary minors are $\pm1$. The product of three low units determines the omitted transversal position and the two independent $v$ variables determine the other positions, so one of the Laurent monomials has no other source. For $c=0$ the analogous residue determinant at weight $5L$ contains the plus coefficient at $r_0^{-3}$. Thus one can avoid all the finitely many zero sets and residue collisions over a finite extension.

At $p=101$, take $x=2,y=3,v_j=3+j$ for $1\le j\le6$ and $r_0=5$. The two leading coefficients and the uniform determinant are $17,23,80$ modulo 101. Use actual rational reciprocals for lifts.

**Integral recurrence.** There are integral matrices $Q_0,Q_1$ with $S^2B=BQ_0+SBQ_1$. To see this, give the first block of $Q$ a unimodular basis starting with $e_0$. Divide the transversal rows by $\pi^b$ and the middle rows by $\pi^L$, multiplying the five columns in that first block by $\pi^b,\pi^L,\pi^L,\pi^L,\pi^L$. This is integral and invertible by (6). The row division also leaves $S^2 B$ integral, so solving and restoring the column factors gives the claim.

The two eigenvalues on each pair satisfy $X+\rho/X=S_i$. Multiply the recurrence by $X^2$ to obtain
\[
   F^4 Z-F^3 Z Q_1+F^2 Z(2\rho I-Q_0)-\rho FZ Q_1+pZ=0.              \tag{7}
\]
Consequently the columns of $W=[Z,FZ,F^2 Z,F^3 Z]$ give a lattice stable under $F$ and containing $pF^{-1}Z$. To see its full rank, start from $F^{-1} W$, multiply the first five columns by $\rho$, then add the $FZ$ block to that block and $\rho Z$ to the last block. After rearrangement and complementary signs one obtains
\[
           \begin{pmatrix}Q&\operatorname{diag}(\lambda)Q\\
                           Q&\operatorname{diag}(\mu)Q\end{pmatrix}.
\]
Thus $\nu\det W=20L-10L+2(3b+2L)+4b+6L=20L+10b$, since each complementary difference has valuation $b$ or $L$. Section 2 now constructs $M$. Its length attains the lower bound. Combining $D_{19}$ from (5) with this equality gives $d\le3L$, as required.

## 5. All the intermediate exponents

At $c=0$, divisibility of time $j$ by $\pi^{jL}$ and equality of the total length already suffice. Suppose $c>0$. The sums of ordered exponents are convex as functions of the number of terms. It suffices to attain (5) at its breakpoints $5,9,10,13,15,18,20$, since between consecutive breakpoints the lower bound is the chord.

Choose in each block a unimodular basis including $e_0$. Assign weight $\alpha_k$ to that column and $\alpha_k+\beta_k$ to the other four. Multiply columns by the indicated powers of $\pi$ and divide each row by $\pi^{h_i}$. This is integral, since $e_0$ vanishes on the middle rows. An invertible residue minor including the four low rows and all the positive-weight columns witnesses equality in (5).

Remove complementary minus signs. Write $J$ for the twelve diagonal middle units and $D'$ for the doubled $B_R$. The high units are $U^{-1}$. Choose $q_0$ with $B_{T_0}q_0=U^{-1}B_{T_0}e_0$ over the residue field. In the scaled $Q$ above a kernel vector must satisfy
$a B_{T_0}e_0+U B_{T_0}z=0$, so $z$ is a combination of $n_0,q_0$. The remaining equation is $B_R w+C B_R z=0$, where $w$ runs over a complement to $e_0$. Invertibility therefore gives
\[
            C B_Rn_0,\ C B_Rq_0
            \quad\text{independent modulo }\operatorname{im} B_R .     \tag{8}
\]

* **5 and 9.** $Z$ has a unit minor of size five. On the first line of the table read the zeroth block on the four high rows and any one middle row. Time one independently supplies all four low rows.
* **10.** Use line two. Take both transversal groups and both copies of a middle row. The high rows force a kernel vector at time zero to be a multiple of $n_0$. The low rows force the same at time one. The two middle units are distinct and $B_R n_0$ never vanishes, so both coefficients vanish.
* **13.** Use line three. The first two variables $a,z$ on high and middle rows give $B_{T_0}a=0$ and $D'a+J D'z=0$. Subtract paired rows with distinct units. The kernel consists precisely of $a=0,z\in\langle e_0\rangle$. Keep nine independent rows there. The low rows detect this last line and time two surjects onto the low rows alone. Three of its columns complete the minor.
* **15.** Use line four and variables $a,h e_0+z,d_0$ at times zero, one, two, with $z$ in a complement to $e_0$. The high and low equations give $a=A_0 n_0-h q_0$ and $d_0=D_0 n_0-h q_0$. The middle equation is $D'a+J D'z+J^2 D'd_0=0$. Divide by $J$ and subtract the two rows in each pair. Since $v_i\ne v_i^{-1}$ this forces $B_R(a-d_0)=0$, hence $A_0=D_0$. The remaining equation is $B_R z+C B_R a=0$. By (8) both $A_0,h$ vanish and then $z=0$. The fifteen columns have full rank. The four low rows are independent on the last block, so include them in a basis.
* **18.** Use the last line. The scaled $W$ is invertible by its determinant. Its first fifteen columns have positive weight. On low rows the $e_0$ column at time two is nonzero, and the final block has rank four. Adjoin three of its columns that complete this line on the low rows. The eighteen columns are independent and the low rows can be included in a basis on them.

The same six linear bounds and the seven displayed cases are checked directly by [strong.py](strong.py). The calculations use [exact truncated valuation rings](ramified.py). In particular joining the time-four and $pF^{-1}$ columns leaves the same Smith profile. A full sublattice contained in another of the same length is equal to it, giving an independent inclusion check.
