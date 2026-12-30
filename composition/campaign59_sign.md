# LIX · The last affordable product before the sign

[Inputs, errors and gains](campaign59_noise.md) · [Test program](fiftynine/conditioning.py) · [Archive](../artifacts/campaign59/conditioning.json)

In the preceding two-reading experiment the installer is told the common values $m,s,g$ but only learns $\sigma$ after $p$ purchases. Before that date the actual unit input forms must agree. Each purchase is retained. The final linear readouts can wait until the end. Require **both** the product count and the noise optimum for the true sign. The available counts are $2m+k$ if positive and $3m$ if negative. This is a deadline for one bit. It is not a mean over a prior.

Let
\[
  \ell=g+3s^2/g,\qquad
  \nu=\frac{(g^2+s^2)(g+s)}{g(g-s)}
  \quad(g>s).
\]
Then the latest date is
\[
 \boxed{
 p_*=\begin{cases}
  2m+k,&g=s,\\[2pt]
  3k+\min\{m-k,\ \lfloor m(2-\ell)/(\nu-\ell)\rfloor\},&g>s .
 \end{cases}}
\]
Indeed $\nu-\ell=2s(1-s/g+2s^2/g^2)/(1-s/g)>0$. This count allows arbitrary joint processing, including rotations mixing channels. At $s=1/4$ and $m=8$ the following inputs have identical determinant polynomials for each sign.

| Frame $g$ | $\ell$ | $\nu$ | Last common purchase, $k=0$ | Last common purchase, $k=2$ |
|---:|---:|---:|---:|---:|
| $1/3$ | $43/48$ | $175/48$ | 3 | 9 |
| $1$ | $19/16$ | $85/48$ | 8 | 12 |
| $1/4$ | $1$ | unused | 16 | 18 |

The middle frame is worse for the **informed** positive gain than the first, yet buys more time to learn the sign. At equality $g=s$ both spectral projectors are symmetric and fit inside the stable installation. At any $g>s$ the last date can be strictly earlier, even for an arbitrarily small distortion.

## Construction

Buy the stable triples on $k$ channels. On $j\le m-k$ other channels buy just the normalized positive projector $P_+$, with no second product yet. On the positive branch finish by spectral pairs. On the negative branch finish every untouched channel by a stable triple. On each of the $j$ marked channels choose the unique scalar $\lambda$ for which $C_--\lambda P_+$ is symmetric, and buy the two orthogonal unit projectors on its eigenvectors. They supply the identity. Explicitly
\[
     \lambda=2s(g+b)/(g-b),\qquad b=s^2/g .
\]
The remaining symmetric matrix has eigenvalues $-s(g+s)/(g-s)$ and $-s(g-s)/(g+s)$. Their magnitudes sum to $\lambda$. The gain for the second output on this channel is $\lambda(\mu+1)=\nu$. Untouched or already stable channels cost $\ell$ in that row. Thus $(m-j)\ell+j\nu\le2m$ suffices. Products can be ordered to finish at every earlier date.

## Necessity, first the positive branch

Write $t=m-k$. For $t=0$ the construction already shares everything. Suppose $t>0$ and $g>s$. A positive optimum uses the entire count, by strictness of the [gain curve](campaign59_noise.md). Use the two equality subspaces $W_+,W_-$ and projectors $Q_+,Q_-$ from that proof. The two directions $d_\pm$ are $(1,\mp1)^T/\sqrt2$, hence orthogonal. Call the sums on the marks $T_+,T_-$. Equality in the reflection tests implies
\[
        T_\epsilon=(I-2Q_\epsilon)S_\epsilon,\qquad S_\epsilon\ge0
\]
with each summand of $S_\epsilon$ symmetric positive semidefinite. Indeed an oriented unit rank-one matrix $uv^T$ saturates a reflection $H$ only when $u=Hv$. Every term of the identity outside both marked families is positive semidefinite for the same reason with $H=I$. Terms with zero identity coefficient contribute nothing here.

**The two subspaces coincide on the channel axis.** For $x\in W_+$, the vector $T_+(d_+\otimes x)=u_+\otimes y$ lies in the sum of the two $Q$ spaces. To see it, the skew part of $T_+$ between $Q_+$ and the complement of both projectors has to vanish. No other term can have such a skew part because $T_-$ is symmetric on the complement of $Q_-$. By reflection this forces the entire corresponding off-diagonal block of $S_+$ to vanish. Both components of $u_+$ along $d_+,d_-$ are nonzero. Thus $y\in W_+\cap W_-$. The projected formula for $y$ in the gain proof gives $y=-\sqrt{(1-\rho)/2}\ x/\rho$. Equal dimensions give $W_+=W_-=W$.

**No unpaid channel outside $W$ can absorb that skew part.** On $d_+\otimes W$, $S_+$ has diagonal block $aI$ with $a=(\mu-1)/2$ and off-diagonal block to $d_-\otimes W$ equal to $-\sqrt{a(1+a)} I$. This follows by resolving the same formula for $y$ along $d_-$ and using $u_+^T d_-=\sqrt{(1+\rho)/2}$. The negative mark has the exchanged blocks. Positivity forces the second diagonal block of $S_+$ to be at least $(1+a)I$ by taking the Schur complement. It cannot exceed this, since the negative mark gives $-aI$ in the identity and the remaining terms there are positive semidefinite. Equality also kills the remaining off-diagonal blocks against $W^\perp$. Indeed the first block has none and the second block of the Schur complement is zero. Every other identity term vanishes on the two copies of $W$.


Consequently each individual nonzero identity term on a mark has oriented factors of the form
\[
            u_\epsilon\otimes x+z,\qquad v_\epsilon\otimes x+z,
  \qquad x\in W,\quad z\in\mathbb R^2\otimes W^\perp .
\]
An overall common scale may be included in $x,z$. This uses the rank-one projector block of $S_\epsilon$ on $\mathbb R^2\otimes W$, since a positive summand has range in the range of the sum. All nonzero identity terms on the complement, including the restrictions of these, are symmetric there. On this complement of dimension $2k$ the positive second reading has skew part of rank $2k$. Hence at least $k$ terms with zero identity coefficient are required. At least $2m$ nonzero identity terms are required for rank. Both counts are tight. The factors on the nonzero identity terms are therefore biorthogonal after rescaling, because they give a square matrix times its inverse.

## Necessity, now the negative branch

The optimal identity gain $2m$ forces every active identity term to be positive semidefinite. The skew part of $C_-\otimes I_m$ forces $m$ other products. Thus the active identity products are exactly $2m$ orthogonal projectors. All $m$ remaining ones have independent pairs of input directions, since their alternating parts together have rank $2m$.

Put $J_0=\left(\begin{smallmatrix}0&1\\-1&0\end{smallmatrix}\right)\otimes I_m$. The $m$ two-planes of those remaining products are mutually orthogonal for the alternating form $J_0$. Indeed stack all pairs of directions consecutively as columns of an invertible matrix $B$. Subtraction of the transpose gives $B D B^T=(g+b)J_0$ with $D$ invertible block diagonal in pairs. Inverting gives $B^TJ_0 B$ block diagonal as well.

Consider a shared mark with $x\ne0$ in the positive factor description. It has to be one of these $m$ negative-branch products. Its plane contains $d_\epsilon\otimes x$ by subtraction and a vector with $W$ component proportional to $d_{-\epsilon}\otimes x$ by addition. Pairing a difference with a sum for equal signs, and two differences for opposite signs, shows that the $x$ vectors of distinct shared marks are orthogonal. Biorthogonality of the positive installation then forces their nonzero $z$ vectors to be mutually orthogonal. They are also orthogonal to the shared positive identity directions with $x=0$, all of which are supported on the complement. Thus at most $2k$ shared identity terms have a nonzero component on the complement. There are only $k$ positive terms with zero identity coefficient.

It follows that at least $j=\max(0,p-3k)$ shared terms are **pure** marked projectors ($x\ne0,z=0$). Their planes lie on distinct orthogonal channels, so $j\le t$. These planes are $J_0$ invariant. Orthogonality for $J_0$ forces the remaining negative-branch skew terms into their ordinary orthogonal complement. Each pure projector therefore requires the scalar and residual symmetric cost from the construction, with the opposite overall signs if it is $P_-$. The nuclear norm of each residual gives a lower bound even for a decoder mixing the symmetric products across channels.

### The residual on untouched channels

On $r=m-j$ remaining channels let $X$ be the sum of the $r$ skew-producing products with their negative-branch coefficients. Then $\operatorname{rank}X\le r$ and $X-X^T=(g+b)J_0$ on this part. Hence the rank is exactly $r$. Its kernel $K$ is isotropic for $J_0$ and has dimension $r$. In orthonormal coordinates on $K$ and $J_0 K$ the first block column of $X$ vanishes and the top right block is $\pm(g+b)I$. It follows that
\[
                \|X\|_*\ge r(g+b),\qquad
                \|\operatorname{sym}X\|_*\ge r(g+b).
\]
The second test uses the orthogonal matrix exchanging the blocks. Here $\operatorname{sym}X=(X+X^T)/2$. The prescribed symmetric part has nuclear norm $r(g-b)$. Thus the remaining symmetric products cost at least $2rb$ in the second row. Adding gives $r\ell$ on the complement. Nuclear norms of the symmetric residuals add because the residual is block diagonal, irrespective of how it was to be synthesized. Together the second-row lower bound is $(m-j)\ell+j\nu$. This proves necessity and the exact deadline.

The bit may be communicated once for all channels. The result assumes that the same deterministic physical products must be installed before it arrives, that a purchase counts even if its answer is later unused, and that both informed optima must be retained. Random expected gain, tolerating one erased term and noisy measurement of the sign itself remain different problems.


**Mixing control.** The [independent test](../test_composition59_partial.py) constructs a genuinely mixed five-slot optimum at $s=1/8$, $g=1$. On the second channel use $C_+=sI+(C_+-sI)$ with a rank-one remainder. Its first diagonal product and the first channel's positive spectral product have the same readout ratio $s$. Mix both pairs of factors by the orthogonal matrix with rows $(3,4)/5$ and $(-4,3)/5$ after distributing the scales. Their sum and the full optimal gain survive. The two mixed terms now have nonzero $x$ on the same one-dimensional channel. They cannot both be retained on a negative optimum, by the alternating-form test above. The theorem optimizes over installations before the common purchases are chosen.
