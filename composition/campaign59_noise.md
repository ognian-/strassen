# LIX · Exactly how a fifth product buys precision

[Forecast](fiftynine/conditioning.md) · [The two-reading test](campaign59_partial.md#what-width-does-not-determine) · [When must the sign arrive?](campaign59_sign.md) · [Installations](fiftynine/conditioning.py) · [Exact values](../artifacts/campaign59/conditioning.json)

Fix $A$ of size $2\times m$ and $B$ of size $m\times 2$. The receiver requests the two linear readings of $AB$ with weight matrices
\[
             I,\qquad C_\sigma=\begin{pmatrix}0&g\\ \sigma b&0\end{pmatrix},
      \qquad 0<s\le\tfrac12,\quad s\le g\le1,\quad b=s^2/g .
\]
The sign $\sigma$ is fixed for the moment. The weight convention is entrywise pairing. Reorder inputs so the corresponding bilinear matrices are $I_{2m}$ and $C_\sigma\otimes I_m$. Each paid multiplication has **unit Euclidean norm on each input form**. All readout coefficients are real. Exact response is mandatory without error. Each stored number can be changed independently by an adversary by at most $\delta$. The sharp worst absolute error in either reading is $\delta$ times the maximum of the two row sums of absolute readout coefficients. Call that maximum the gain. There is no noise on the inputs or on subsequent arithmetic.

Changing $g$ keeps the determinant roots fixed. A diagonal similarity of the two output weights effects that change. Input norms remain in the original frame. This separates a projective test, the gain in a specified metric and the timing of the sign.

## The price

Put $\mu=(g+b)/(2s)$. On the positive branch the exact best gain with $2m+k$ products, $0\le k\le m$, is
\[
               \boxed{2k+2(m-k)\mu.}
\]
On the negative branch $3m$ products are necessary and sufficient and the optimal gain is $2m$. One list of $3m$ works even before disclosing the sign. No smaller list works for both. If the negative lower entry is changed to zero with $g>0$ the repeated-root case still needs $3m$.

For example, at $m=2$, $s=1/10$, $g=1$, the gains at four, five and six products are $101/5,121/10,4$. The fifth product removes exactly half the excess over the six-product price. At $g=s$ all three gains are four.

### Constructions

For one positive channel use the two spectral projectors
\[
       P_\pm=\tfrac12(I\pm C_+/s)=u_\pm v_\pm^T/\rho,
       \quad u_\pm=(g,\pm s)^T/N,\quad v_\pm=(s,\pm g)^T/N,\quad
       N=\sqrt{g^2+s^2},\qquad \rho=1/\mu .
\]
Each has nuclear norm $\mu$. Thus $I=P_++P_-$ and $C_+=s(P_+-P_-)$ cost gains $2\mu$ and $2s\mu=g+b$. For a stable three-product list use
\[
       R_\pm=\tfrac12(1,\pm1)^T(1,\pm1),\qquad E_{12}.
\]
Their two readouts are $R_++R_-$ and $\sigma b(R_+-R_-)+(g-\sigma b)E_{12}$. The second gains are $g+b$ and $\ell=g+3b$. Here $\ell\le2$ by convexity in $g$ and the endpoints $s,1$. Use $k$ stable channels and $m-k$ spectral ones. The nuclear norm $2m$ of the identity is a lower bound for any installation since a unit product has nuclear norm one.

### Counts on the negative and repeated branches

Write the two readouts as sums of the same rank-one matrices with coefficients $a_j,c_j$. The left and right lists each have rank $2m$. In the negative case subtract $is$ times the first equation from the second. After dropping unused terms all coefficients remain nonzero. The result has complex rank $m$. The rank inequality for a product of the two lists with an invertible diagonal in between gives $m\ge4m-q$ for $q$ slots.

For the repeated root the right flattening is the graph of $m$ copies of a nonscalar two-by-two nilpotent $N_0$ up to transpose. If $2m+k$ products suffice, select $2m$ independent first columns of the rank-one pairs, as in [the two-column proof](campaign59_partial.md#what-width-does-not-determine). There is a real diagonalizable $D$ differing from the repeated nilpotent $N$ by rank at most $k$. For $K=\ker(N-D)$ the subspaces $K\cap\ker N$ and $NK$ are disjoint, both contained in $\ker N=\operatorname{im}N$. Their dimensions add to $\dim K\le m$. Hence $k\ge m$. The stable construction applies at lower entry zero as well.

## Why mixing all the channels does not improve the gain

The following argument is for arbitrary real factors, including ones supported on every channel. Let $n=2m$, and put $q=n+k$ after dropping unused terms. A smaller list only strengthens the lower bound. If $g=s$ or $k=m$, the nuclear norm suffices. Assume $\rho<1$ and put $t=m-k>0$.

For each sign $\epsilon=\pm1$ mark those products with $c_j=\epsilon s a_j$ in the **positive** installation. Write $p$ for the number of these marks at this sign and $T$ for their sum in the identity readout (including $a_j$). The marks at opposite signs are disjoint. Denote the unit directions at the chosen sign by $u,v$ and the repeated spectral projector by $P=P_\epsilon\otimes I_m$.

Use the remaining $q-p$ products. Let $L$ be the orthogonal complement of their left directions, $R$ the orthogonal complement of their right directions, of dimensions $d,e$. Subtracting $\epsilon s$ times the identity reading, the remaining coefficients are all nonzero and the target has rank $m$. Consequently
\[
      m\ \ge\ (n-d)+(n-e)-(q-p),\qquad d+e-p\ge t .
\]
The left and right nullspaces give $L=v\otimes L_0$ and $R=u\otimes R_0$. Also $l^TT=l^T$ on $L$ and $Tr=r$ on $R$ (here $r$ denotes a vector). In particular $R\subseteq\operatorname{im}T$ and $\operatorname{rank}T\le p$.

Put $d_\epsilon=(u-v)/\sqrt{2-2\rho}$. For $x\in L_0$ require
\[
                T(d_\epsilon\otimes x)\in R .
\]
This imposes at most $p-e$ independent linear conditions, since the image already lies in $\operatorname{im}T$. Choose a $t$-space $W_\epsilon$ of solutions. If the displayed vector equals $u\otimes y$, pairing with $v\otimes z$ for all $z\in L_0$ gives
\[
     \operatorname{proj}_{L_0} y=-\sqrt{(1-\rho)/2}\ x/\rho .
\]
It follows that the compression of $T$ to $Q_\epsilon$, the orthogonal projector onto $d_\epsilon\otimes W_\epsilon$, is exactly $-(\mu-1)Q_\epsilon/2$. This gives a quantitative obstruction even when one mark serves several channels.

The reflection $I-2Q_\epsilon$ has operator norm one. Testing the marked terms against it, the sum of their absolute identity coefficients is at least
\[
                 \operatorname{tr} T+t(\mu-1).
\]
For unmarked terms use the trace alone. The total identity trace is $2m$. The two disjoint marked families add $2t(\mu-1)$ to that lower bound. This proves the claimed price. The [equality argument](campaign59_sign.md) will use the actual two subspaces exposed by these tests.

The gain is for additive errors on **normalized scalar products**. Altering the units of a stored value without charging for that alteration changes this question. It is also different from a common perturbation of all the inputs and from the [ten-address coefficient budget](campaign59_gain.md).
