# Can every local label be correct and yet fail globally?

[The stronger Lean theorem](separation.md) · [Proofs for varying ranks and few labels](pencil_bounds.md) · [Positive lifting](positive.md) · [Exact check](pencil.py) · [Tables](../../../artifacts/campaign57_pilot/gln_pencil.json)

**Yes, already on four points.** Local separation of the characters and positivity of *every observed packet* do not imply a common positive decomposition. In a finite translation model with fixed local ranks the exact first possible failure over all dimensions and label counts is at total mass $p+1$. Under the local order hypothesis it then takes **a plane and $p+1$ labels of rank one**. No rank budget is needed in dimension at least three with at most $p$ labels under that hypothesis.

These are results for a model of the input conditions of [algebraic twist separation](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/Functoriality/SmallRank/AutomorphicForms/SolubleTransfers/GroupRingCancellation.lean#L1225-L1236). We deliberately remove the fresh-place condition. Neither the published implication nor its intended application to actual automorphic forms is contradicted.

## 1. Observation rules

Let $V=\mathbb F_p^r$, $q=p^r$, $m=p^{r-1}$. Both twisting groups and the class set are $V$, with translation as action. Each place reads a nonzero linear functional $\ell$ on $V$. Readout of $x$ is the singleton with exponent $\ell(x)$ in the $p$th roots of unity. The character of a shift $z$ is $\exp(2\pi i\ell(z)/p)$. Repeat every direction infinitely often and allow every twist at every place. Every object is spherical. The first six hypotheses in the cited definition follow, and the seventh follows from [histogram inversion](positive.md). Because everything is unramified, the fresh-place test fails whenever there is a rival.

Label $i$ moves by $A_i t$ for a linear endomorphism $A_i$ of $V$. Require $A_i-A_j$ invertible for $i\ne j$. Each place supplies a multiset $Y_{i,\ell}$ of exponents for each label. The eighth hypothesis says the nonnegative integer packet $S_t$ satisfies
\[
 \ell_*S_t=\sum_i \tau_{\ell A_i t}Y_{i,\ell}\qquad(t\in V), \tag{1}
\]
where $\tau$ translates a histogram. The total is $M$. With at least two labels the weaker [local powers test](group_ring/LocalOrder.lean) is exactly $|Y_{i,\ell}|<p$ everywhere. Each pairwise ratio runs over the $p$th roots. All orders through $p-1$ separate the two characters and order $p$ does not.

First require **fixed ranks** $r_i=|Y_{i,\ell}|$ independent of the place. Remove empty labels. Even if different copies of a direction could initially use different lists, the nonzero Fourier coefficients of each list agree after the indicated relabeling of exponents. Indeed at each nonzero frequency the characters of $t$ in (1) are distinct. Their coefficients are therefore determined by $S_t$. The known rank supplies the remaining frequency. This same argument works with ranks below $p$ since two histograms agreeing away from frequency zero differ by a constant integer. The separate [rank argument](pencil_bounds.md) determines when the size is also forced across **different** directions.

## 2. Two inversions

Let $v_i$ be the unique signed weight table with profiles $Y_{i,\ell}$. With $N_j=(p^j-1)/(p-1)$,
\[
 m v_i(y)=\sum_{[\ell]}Y_{i,\ell}(\ell y)-r_i N_{r-1}.
\]
Thus $mv_i$ is integral. First apply (1) to every direction and use injectivity. Then follow one trajectory, keeping the $i$th input fixed while each other input runs once through $V$. This gives
\[
 S_t(x)=\sum_i v_i(x-A_i t),\qquad
 \sum_{t\in V}S_t(y+A_i t)=qv_i(y)+M-r_i.                 \tag{2}
\]
The common label problem is solved exactly when every $v_i$ is a nonnegative integer table. In particular any negative coefficient would require $M-r_i\ge p$. **If $M\le p$ all weights are nonnegative.** With at least two nonempty labels every $r_i<p$, so [the positive lifting theorem](positive.md) makes them integral. With one label use $S_0$. More generally a nonnegative solution is integral if at most one label has rank at least $p$, by subtracting all the smaller labels from $S_0$.

## 3. Sharp example by incidence alone

Take $r=2$. Choose $p+1$ nonzero vectors $u_i$ spanning all distinct lines, and $p+1$ nonzero linear forms $h_i$ spanning all dual lines, in **any** order. Set
\[
 A_i t=u_i h_i(t),\qquad S_t=\sum_i\delta_{A_i t}-\delta_0+\delta_c,
 \quad 0\ne c\in V .
\]
Pairwise differences are invertible because both pairs of directions are independent. Every $t$ is killed by some $h_i$ so the subtraction is legal. Every $\ell$ kills exactly one $u_i$. Give that label the local singleton $\ell c$ and the others zero exponents. Projection gives (1) exactly.

For $p$ of the labels, all but one projective direction read zero and the remaining one reads a nonzero exponent. Two independent zero readings require the global point to be zero. Thus no such point exists. Equivalently for such a label, with exceptional form $\ell$, the inverse is
\[
 v_i=\delta_0+\tfrac1p\big(\mathbf1_{\ell x=\ell c}-\mathbf1_{\ell x=0}\big).
\]
It is negative on the punctured zero line. Both inversions hold and all local powers tests pass.

### Four points by hand

Use $p=2$, $c=(1,0)$ and $A_1 t=(0,t_2)$, $A_2t=(t_1,0)$, $A_3t=(t_1+t_2,t_1+t_2)$. In directions $y,x,x+y$ the lists of singleton exponents are
\[
 \begin{array}{c|ccc}
 &y&x&x+y\\ \hline
 1&0&1&0\\
 2&0&0&0\\
 3&0&0&1
 \end{array}.
\]
The first and third rows each violate additivity. The packets in twist order $00,01,10,11$ are respectively
\[
 \{00,00,10\},\quad\{01,11,10\},\quad\{10,11,10\},\quad\{01,10,10\}.
\]
The local data, including all continuations by $t$, are exact. A solution cannot be obtained even by multiplying every packet and list by the same positive integer, because the unique inverse remains negative.

### Why fixed ranks matter

At $p+1$ labels one may instead take $S_t=\delta_c$, and give only the label annihilated by $\ell$ the singleton $\ell c$, leaving the others empty. This satisfies (1) at mass one. No fixed-size lift is possible. If nonempty lists are required and $p\ge3$, add a base point at zero to every label, with its corresponding shift in $S_t$. The ranks one and two still pass the local test. Thus the fixed-size assumption in §2 cannot simply be erased.

## 4. Why the first obstruction is planar

Assume fixed positive ranks below $p$, mass $p+1$ and failure. Some $v_i$ is negative. By (2) it has rank one, the minimum is $-1/m$, and whenever $v_i(y)<0$ the **whole trajectory** $S_t(y+A_i t)$ vanishes. No coefficient of any label is below $-1/m$.

If there is a nonnegative label, it is integral. Along this trajectory its value can be made at least one, by invertibility. Thus $n-1\ge m$ for $n$ labels. Since $n\le p+1$, this forces $r=2$ and $n=p+1$, except for $r=1$ where a single coordinate gives the object directly. If all labels are negative somewhere then every rank is one, hence $n=p+1$ again.

To exclude $r\ge3$ in the latter case write the singleton exponents as homogeneous functions $\alpha_j(\ell)$. For the negative label $i$, $\alpha_i$ is nonlinear, so additivity fails on some dual plane. Its induced signed table on that quotient is negative somewhere. Otherwise its two singleton coordinate histograms would force a point. By the plane formula, that negative value is $-1/p$. The fibre $F$ above it has $p^{r-2}$ points, every one of which must have value $-1/m$ by the lower bound. Thus we have a family of entire empty trajectories.

Fix $\xi\ne0$ in the dual and Fourier transform the vanishing in $t$, with positive exponents and $\zeta=\exp(2\pi i/p)$. Substituting $z=y+(A_i-A_j)t$ gives
\[
 \sum_{j\ne i}\zeta^{\,\alpha_j(\ell_j)-\ell_j(y)}=0,\qquad
 \ell_j=\xi\circ(A_i-A_j)^{-1},\qquad y\in F.
\]
There are exactly $p$ terms. The cyclotomic polynomial requires each residue exactly once. For distinct $j,k\ne i$, the difference $(A_i-A_j)^{-1}-(A_i-A_k)^{-1}$ is invertible. Hence $\ell_j-\ell_k$ runs over all nonzero forms as $\xi$ varies. Choose one nonconstant on $F$. Varying $y$ in $F$ forces these two exponents to coincide, a contradiction.

## 5. What can be transferred

This calculation separates three operations in the current searches. One can identify the modes of a **signed** label by twisting, test whether the same integer rank works at every place, and test whether the inverse is a genuine multiset. The [bounded-label proof](pencil_bounds.md) adds a fourth operation. Difference operators acting on the packet across several twists control the degree of fractional residues. Thus low rank, many observations and positivity have independently testable effects. All conclusions in this note require the full finite model above. A collection of incomplete or unrelated local histograms does not supply (1).
