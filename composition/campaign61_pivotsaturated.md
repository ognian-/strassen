# Why a saturated vertex forces the outside purchases to repeat

[Predictions](sixtyone/pivot.md#a-further-return-to-exterior-rank-fourteen) · [Initial estimates](campaign61_pivotblocks.md) · [Eleven purchases and the bound of seven](campaign61_pivotpacked.md) · [Row-space certificate](../artifacts/campaign61/pivotblocks.json) · [Independent checks](../test_composition61_pivot.py)

Keep the known golden block and its conjugate, either placement. Give the opposite pair of sites arbitrary rational joint maps, one rank-at-most-one matrix $T_{ij}$ at each of the 256 positions. Require
\[
  \sum M_i\otimes\bar M_j\otimes T_{ij}=I_7\otimes I_7\otimes I_N.
\]
We obtain the unconditional improvement
\[
                              11\le N_{\max}\le 27.
\]
The lower bound was constructed on four rectangles. The upper bound allows all of them to mix. The earlier ceiling was thirty.

Recall $S_{ij}=5T_{ij}$, and $b_j=1,1,-3,5$ on $V,E,D,0$ respectively, with $G=E\cup D\cup\{0\}$. By the [marginal calculation](campaign61_pivotblocks.md#the-marginal-equations) there are rational $P,Q$ with
\[
 \sum_j b_j S_{ij}=P-{\bf1}_{i\in V} I,\qquad
 \sum_i b_i S_{ij}=Q-{\bf1}_{j\in V} I.
\]
Write $r,s$ for the ranks of $P,P-I$ and $r',s'$ for those of $Q,Q-I$. Each is at most sixteen and $N\le r+s,\ r'+s'$. If one block of addresses can be restricted to $V$ alone, the [outside common kernel theorem](campaign61_pivotpacked.md#back-to-the-full-grid) gives $N\le7$. The same bound applies if the target on the third factor is an arbitrary rational matrix of rank $N$, by extracting an identity.

## What readings do the addresses permit?

A reading on the first block means a vector $(\ell(M_i))_i$ for a linear functional $\ell$, allowing scalar extension. The [computed ranks](../artifacts/campaign61/pivotblocks.json) on $V,G,V\cup G$ are three, six, eight. Both column spans contain the identity because their sums are opposite nonzero multiples of it. Consequently the intersection of those spans is exactly the identity line. Readings supported on either of the two sets vanish on the target.

The two-dimensional space of readings supported on $V$ is stable under rotation by one by the augmented row-space check. It consists of real mean-zero readings before complexification. Therefore, choosing a suitable primitive fifth root $\eta$, its complex basis on the five vertices is $\eta^{i},\eta^{-i}$. Indeed the five rotation eigenvalues are distinct, the constant is excluded, and the two remaining eigenvalues must be complex conjugates. On the field-conjugate block the analogous space is instead spanned by $\eta^{2i},\eta^{-2i}$. One way to see the switch is to apply the field automorphism $\eta\mapsto\eta^2$ to the readings. Its action on the real quadratic field is the nontrivial one. The augmented lists need not be real under arbitrary changes of basis, but these calculated lists are.

On the first block there are also five readings supported on $G$, one per $k$, with nonzero entries
\[
                 (E_k,D_k,0)\longmapsto (1,-(1-p),-p).
\]
Here $p$ is the **unconjugated** parameter of the archived list, $\varphi$ for known rows and $1-\varphi$ for known columns. On the second block use its conjugate. These entries follow from the [five kernel relations](campaign61_pivotblocks.md#a-consequence-of-the-actual-kernel). The four differences annihilate the displayed vector because $-(1-p)+(1-p)=0$. The remaining relation uses $p-(1-p)-(3-p)p=0$. The entries sum to zero, so the resulting functional vanishes on the target and extends by zero on $V$. In the tests these readings are also appended to the augmented rows directly.

## Saturation implies constancy

Suppose $s=16$. The sixteen matrices $b_jS_{ij}$ in each vertex row have sum $P-I$ of rank sixteen. Thus their left factors are a basis of its image and their right factors are a basis of its row space. Use the same input quotient by $\ker(P-I)$ and output identification through $P-I$ on all vertex rows. The resulting matrices $e_{ij}$ sum to $I_{16}$ in each row. They are rank-one idempotents with $e_{ij}e_{i\ell}=0$ for $j\ne\ell$, by the inverse basis identity. The restriction loses no part of these matrices.

**Claim.** For each $j\in G$, $e_{ij}$ is independent of the vertex $i$. In particular $r'\le12$, since each exterior column now has just one repeated direction at the five vertex positions and eleven other rank-one terms.

For a vector of scalar values $u=(u_j)$ put
\[
    A_i(u)=\sum_j u_j e_{ij},\qquad
    F_t(u)=\tfrac15\sum_{i=0}^4\eta^{ti}A_i(u).
\]
Here $i$ denotes vertex index and frequencies are taken modulo five. Within a row $A_i(uv)=A_i(u)A_i(v)$ for pointwise product. A normalized second-block reading means a reading of $\bar M$ divided entry by entry by $b_j$. For these readings $F_{\pm1}=0$ by contracting the two-block equation against the two vertex readings on the first block. The conjugate equation holds because the unknown matrices are rational. Thus $F_{\pm2}=0$ on normalized readings of $M$.

For a fixed nonzero $t$, use the space $U_t$ of normalized $\bar M$ readings if $t=\pm2$ and normalized $M$ readings if $t=\pm1$. In each case $F_{2t}$ vanishes on $U_t$ and only $0,\pm t$ can occur. For $u,v\in U_t$ the convolution law gives
\[
                  F_{2t}(uv)=F_t(u)F_t(v).
\]
Only $t+t$ contributes. In particular these $F_t$ values commute, even though no relation across different rows was imposed initially.

Write $1_j$ for a coordinate function and define
\[
 \lambda_k=1_{E_k}+h1_{D_k}+z1_0,\quad
 h=(1-p_t)/3,\quad z=-p_t/5,
\]
with $p_t$ the parameter for this choice of $U_t$. Set $X_k=F_t(\lambda_k)$ and $f_j=F_{2t}(1_j)$. From the five outside readings and their products,
\[
 \begin{aligned}
 f_{E_k}&=-h f_{D_k}-z f_0,\\
 X_iX_j&=z^2 f_0=:C &&(i\ne j),\\
 X_i^2&=(h^2-h)f_{D_i}+(z^2-z)f_0.
 \end{aligned}
\]
The coefficient $h^2-h$ is nonzero. We also have
\[
 R=F_{2t}(\mathbf1_G)=-F_{2t}(\mathbf1_V)
    =(1-h)\sum_i f_{D_i}+(1-5z)f_0
    =-\tfrac1h\sum_i X_i^2+c C
\]
for a scalar $c$. The first equality with the negative holds because the full coordinate sum is constant. The two opposite vertex harmonics in $U_t$ multiply pointwise to $\mathbf1_V$ and have disjoint support from every $\lambda_k$. Consequently $X_kR=0$ by the same convolution identity.

Fix $i\ne j$, and put $B=X_i-X_j$. Then $B X_k=0$ for $k$ outside this pair and $BC=0$ by representing $C$ with such a $k$. Also $BX_iX_j=0$. Multiplying $X_iR=X_jR=0$ by $B$ gives
\[
                         B X_i^3=B X_j^3=0.
\]
At doubled frequency the new normalized readings use the conjugates $h',z'$. The equations just obtained show that their values are
\[
 Y_k=F_{2t}(1_{E_k}+h'1_{D_k}+z'1_0)
     =(h'-h)f_{D_k}+(z'-z)f_0=aX_k^2+bC
\]
for fixed scalars $a,b$. Therefore $Y_i^2-Y_j^2=0$. To see this, factor the fourth-power difference by $B$ and use all three vanishing identities above. The mixed correction involving $C$ vanishes by $BC=0$. The next doubling thus gives **equal** values on all five readings at frequency $4t$. Doubling twice permutes the four nonzero frequencies. Hence $X_i=X_j$ holds for every choice of $t,i,j$.

It follows that $f_{D_i}=f_{D_j}$, and likewise on $E$. So each difference $e_{k,D_i}-e_{k,D_j}$ is constant as the vertex row $k$ varies. Its square is $e_{k,D_i}+e_{k,D_j}$, also constant. This proves the claim on $D$, and identically on $E$. The equation for $f_{E_k}$ then gives $f_0=0$ at every nonzero frequency. The origin is constant as well.

## Why neither rank pattern can support 28

Assume $N\ge28$. If $s=16$, the claim gives $r'\le12$ and therefore $s'=16$, $r'=12$, $N=28$. Interchanging the two blocks gives $r=12$ too. Then $P,Q$ are projections, since their ranks and those of their complements add to $N$. In each exterior row the five vertex entries coincide, leaving twelve terms summing to $P$ of rank twelve after combining them. Every weighted term has trace one, by the basis argument on the image of this projection. In each exterior column the same holds with $Q$. At any exterior-exterior position this would require simultaneously
\[
                \operatorname{tr}S_{ij}=1/b_j=1/b_i,
\]
impossible for differing weights. This excludes saturation on either side.

It remains to consider $s,s'\le15$. Then $r\ge13$. Restrict the input to $\ker P$ and project the output modulo $\operatorname{im}P$. The third target becomes a rational matrix of rank
\[
  H=N-r-\dim(\ker P\cap\operatorname{im}P)
       \ \ge\ 2N-2r-s.
\]
Indeed $\ker P\subseteq\operatorname{im}(P-I)$ and the two images span the full output. In each exterior row the two spans of factors originally contained the column and row spaces of $P$ and their dimensions added to at most $16+r$ by the rank inequality. The new span dimensions therefore add to at most $16-r$. Denote the projected terms by $\tilde S_{ij}$ and put $Z_i=\sum_j\bar M_j\otimes\tilde S_{ij}$.

At $r\ge15$ every exterior row now vanishes. We would have $H\ge9$ using only the vertex rows, a contradiction. At $r=13,14$ each surviving exterior row has at least one common rational left or right direction. Killing such a direction costs at most one unit of target rank, by taking a further quotient or restriction. The exterior readings above require
\[
                       Z_{E_k}=(1-p)Z_{D_k}+p Z_0.
\]
Thus killing the origin and the five $D$ rows costs at most six and also kills the five $E$ contributions. These rows can now be set to zero with no change to the result. At $r=13$ we started with $H\ge15$, so the bound of seven on vertex rows is already contradicted.

At $r=14$ we started with $H\ge13$ and can lose at most **five**. Each nonzero $Z_i$ on the exterior is now a simple tensor of three factors because the two projected spans each have dimension one. If $Z_0=0$, kill the five $D$ contributions. Otherwise consider one triple $Z_0,Z_{D_k},Z_{E_k}$. If one is zero the other two are proportional. If all three are nonzero, a nonzero combination of two simple tensors is simple with both coefficients nonzero, so they share at least two of the three factor directions. Indeed if two factors were independent on both sides, flattening one against the others would give rank two. Hence the triple has a common direction on the rational input or output. The fact that the first factor is over the golden field is harmless since proportional nonzero rational vectors are proportional over the rationals. One step kills this triple, then four more suffice. This would leave an answer of rank at least eight on the vertex rows, again impossible. This proves $N\le27$.

## What moved between the two experiments?

The five-cycle supplied a way of identifying the missing multiplication rule in a table of observations. Saturated rank makes each row a representation of the pointwise algebra. Its spectral support then forces how products can alter the remaining observations. In return, the two outside purchases of [the asymmetric placement](campaign61_pivotpacked.md) show exactly why the saturation condition matters. On that weighted placement the exterior columns can vary across vertices. The frequency argument cannot be used merely because each supplied matrix has rank one.

A next test is to remove one summand from the saturated rank budget. With a rank-fifteen vertex row, the product law above acquires a correction of rank at most one before taking the Fourier coefficient. In reverse ask which corrections in the two-use incidence problem actually admit a common choice of left and right kernels at all five dates. This retains the older demand for an actual matrix realization and the comparison of the two field actions.
