# The mixed rectangle loses two coordinates

[Forecast](sixtyone/pivot.md#beyond-equal-orbit-weights) · [The lower bound nine](campaign61_pivotorbits.md) · [Exact matrix checks](sixtyone/pivotblocks.py) · [Augmented rows](../artifacts/campaign61/pivotblocks.json)

Use the [same two independent golden outputs](campaign60_batchreturn.md#two-copies-with-a-rational-opposite-side), with $P$ fixed on the first block and its conjugate on the second. For **arbitrary rational** matrices $T_{ij}$ of rank at most one, satisfying
\[
  \sum M_i\otimes\bar M_j\otimes T_{ij}
           =I_7\otimes I_7\otimes I_N,
\]
we obtain
\[
                         11\le N_{\max}\le 30.
\]
The previous bounds were eight and thirty. The [eleven constructions and stronger cubic argument](campaign61_pivotpacked.md) improve the lower bound and the conditional estimates further, to 23 at outside rank sixteen and 27 at fifteen. We improve the **upper bound conditionally**, including to 24 whenever one of the outside marginals has rank sixteen. The key is that even the five by eleven rectangle alone cannot supply four independent answers. A first-moment test on its two marginals would permit five.

## The marginal equations

Keep $V,E,D,G$ as in the [nine-coordinate construction](campaign61_pivotorbits.md), in particular the interchange of $E,D$ on changing the known side. Write $b_j=1,1,-3,5$ on $V,E,D,0$ respectively. Scale $S_{ij}=5T_{ij}$. There exist two $N$-square rational matrices $P_*,Q_*$ such that
\[
 \sum_j b_j S_{ij}=P_*-{\bf1}_{i\in V} I,
 \qquad
 \sum_i b_i S_{ij}=Q_*-{\bf1}_{j\in V} I.
\]
Indeed the known vertex indicator gives the functional with Walsh readings $b_j$. Its value on the conjugate identity is $a$, where $a=\varphi-1$ on known rows or $\varphi$ on known columns. The sum of $M_i$ on $V$ is $-5aI$. Adding the indicated corrections therefore gives a rational list of matrices killed by $M$. The matrix obtained by stacking $M$ with its conjugate has rank fifteen and kills the constant vector. This leaves just the displayed freedoms. The checks use the actual site lists and the integral golden basis in characteristic zero.

Put $X=\bigcap_{i\in G,j}\ker S_{ij}$ and $h=\dim X$. On $X$ every column uses just its five vertex rows. Hence $Q_*|_X$ and $(Q_*-I)|_X$ have ranks at most five each. Their difference has rank $h$, so $h\le10$. The intersection $X$ need not fill $\ker P_*$, since terms summing to zero on a vector can still act nontrivially on it.

## Four outputs on the mixed rectangle are impossible

Suppose only $V\times G$ is used. It suffices to exclude size four, by restricting any larger identity to four coordinates. The column equation is now
\[
                      \sum_{i\in V} S_{ij}=I_4\qquad (j\in G).
\]
Choose any nonzero real list $\gamma$ on $V$ obtained by a golden linear functional on the $M_i$ with value zero on the target. For example take five times the first diagonal minus the sum of that diagonal on the vertices, using the vertex indicator for the constant reading. Equivalently subtract the common vertex mean using any functional constant and nonzero there, since $\sum_V M_i=-5aI$. All five cyclic translates $\gamma^{(t)}$ have the same property. The [row-space check](../artifacts/campaign61/pivotblocks.json) appends the identity to the sixteen columns and checks that rotating $V,E,D$ simultaneously by one while fixing the origin, leaving the identity unchanged, preserves the row space. In particular
\[
          \sum_i\gamma_i^{(t)}=0,\qquad
          \sum_t(\gamma_i^{(t)})^2=s>0
\]
with $s$ independent of $i$.

Contracting the first known output by this functional shows that the eleven matrices
\[
                   L_j^{(t)}=\sum_i\gamma_i^{(t)} S_{ij}
\]
satisfy $\sum_{j\in G}\bar M_j\otimes L_j^{(t)}=0$.

### A consequence of the actual kernel

For every such list, suppressing the superscript, we have
\[
       L_{E_i}=(1-p)L_{D_i}+pL_0,\qquad
       \sum_i L_{D_i}=\frac5{3-p} L_0,
\]
with $p=1-\varphi$ for known rows and $p=\varphi$ for known columns. To see the kernel directly, on the **unconjugated** list take $u=\bar p$. The script checks
\[
 u\sum_i M_{E_i}+\sum_i M_{D_i}+(3-u)M_0=0,
 \qquad M_{D_i}+(1-u)M_{E_i}\ \text{independent of }i.
\]
The first relation and four successive differences from the second span the kernel since its rank as a system is six on these eleven positions. Conjugate and substitute. The constant term uses $p(3-p)=2p-1$.

It follows that any homogeneous quadratic function $f$ of the entries obeys
\[
   \sum_i f(L_{E_i})=(1-p)^2\sum_i f(L_{D_i})
     +5\left(p^2+\frac{2(1-p)p}{3-p}\right)f(L_0).
\]
This needs only polarization. In particular the same holds after summing over the five different $t$. A **nonzero constant** across the eleven positions is impossible for this sum. The two coefficients after dividing by five would add to $3-2/(3-p)$, unequal to one.

### The rank deficiency forces that constant

For fixed $j$, factor the five summands of $I_4$ as the columns of $U$ times the rows of $W$, so $UW=I_4$. Then $WU=I_5-R$ with $R$ an idempotent of rank one. Write $B_t=\operatorname{diag}\gamma^{(t)}$, so $L_j^{(t)}=U B_t W$. Apply the quadratic function
\[
                        f(L)=\operatorname{tr}(L^2)-(\operatorname{tr}L)^2.
\]
Since $\operatorname{tr} B_t=0$ and $R$ has rank one, the terms quadratic in $R$ cancel, giving
\[
 f(L_j^{(t)})=\operatorname{tr}(B_t^2)-2\operatorname{tr}(B_t^2 R).
\]
Summing over $t$ gives $5s-2s=3s$ at **every** $j$. This contradicts the kernel identity, proving the bound of three on the mixed rectangle. Exchanging the two blocks and conjugating gives the same bound on $G\times V$. There is no assumption of positive matrices or of scalar support groups on the unknown side.

## The return to arbitrary supports

Suppose $h\ge9$, and write $D=(Q_*-I)|_X$. Then $4\le d=\operatorname{rk}D\le5$. Put $Y=\ker D$. The outside rows already vanish individually on $X$.


At $d=5$, for every $j\in V$ the five remaining terms in that column must span the row space of $D$ on $X$, since their sum is $D$. They all vanish on $Y$. Thus the remaining $V\times G$ supplies the inclusion of $Y$ into the output, of rank $h-5\ge4$. Taking a rational left inverse gives the impossible four-coordinate answer.

At $d=4$, necessarily $h=9$. The spaces $\operatorname{im}D$ and $Q_*X$ are disjoint and sum to $X$ since their sum contains $X$ and has dimension at most nine. In particular $Y\subseteq Q_*X$ is disjoint from $\operatorname{im}D$. In each vertex column the five restricted rank-one terms have left and right ranks at least four and sum of ranks at most nine by the product rank inequality. Thus either all terms map into $\operatorname{im}D$, or all vanish on $Y$. Restrict the input to $Y$ and project the output modulo $\operatorname{im}D$. This removes **every** term of every vertex column, independently of which case held on each one. The target still has rank five. This is again impossible on $V\times G$.

Consequently $h\le8$, also with left and right interchanged or with the two blocks exchanged. At $r=\operatorname{rk}P_*=16$, the sixteen summands in each outside row have independent column factors. Thus $X=\ker P_*$, giving $N\le24$. In general let $\ell_i,s_i$ denote the excess dimensions of the two factor spans in outside row $i$ above $r$. Their sum is at most $16-r$. The common right kernel has dimension at least $N-r-\sum s_i$, and similarly on the left. Hence
\[
          2N\le 2r+11(16-r)+16=192-9r.
\]
At $r=15$ this bounds $N$ by 28 instead of the earlier conditional 30. At $r=14$ one still has 30 from the opposite row type, whose rank is at most sixteen. Reaching 30 would require both outside ranks fourteen and both vertex ranks sixteen. The [further saturation test](campaign61_pivotsaturated.md) excludes this case.

## Comparing the four rectangles

If each output belongs to just one rectangle and the four are required separately, $V\times V$ can deliver at most five by the marginals, and either mixed rectangle at most three by the quadratic test. On $G\times G$ the two marginal sums both equal identity. Thus eleven is the rank bound. At equality the eleven terms of each row must be independent rank-one summands after weighting. Each weighted summand must have trace one. At $(i,j)$ this requires trace $1/b_j$ in its row and $1/b_i$ in its column. The weights on $G$ are unequal. Hence the four separate allowances are at most $5,3,3,10$ for a total of 21. This applies to separate groups with arbitrary unknown matrices within each, without any cyclic assumption.

Now hold one local direction fixed within each cyclic orbit of each rectangle, allowing an arbitrary opposite vector at every address. The direction, and even the choice of which factor holds it, can vary by orbit. Averaging over the simultaneous rotations preserves the equations by the augmented row-space test, and it preserves rank at most one by the fixed factor. For either mixed rectangle the column or row at zero has one orbit, so the marginal identity gives at most one. For $G\times G$ the [orbit bound](campaign61_pivotorbits.md#why-the-two-new-answers-are-sharp-under-the-stated-condition) gives two. The four allowances are therefore **exactly $5,1,1,2$**, attained on the old five vertex matchings with slope one and the new orbit purchases. The caveat about a common direction is essential to this averaging proof.

The [follow-up](campaign61_pivotpacked.md) removes this last direction constraint from the mixed rectangle alone. An answer of size three would compress five diagonal entries by a kernel of dimension two. The rank-one cancellation in the trace calculation would then leave a second elementary symmetric function from that kernel. In the reverse direction, project a four-coordinate claim onto all the zero-mean translates before imposing any disjoint support pattern. Their sum of squares already forbids that claim, without fitting any missing scalar.
