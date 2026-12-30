# Turning an internal edge after multiplication

[Study overview](README.md) · [Larger rectangles](larger.md) · [Construction with deletions](local.md)

## 1. What is bought?

Let $A$ be real $a\times2$ and $B$ real $2\times c$. Every slot computes a real linear form in $A$ times a real linear form in $B$. Fix the slots independently of the eventual question. The question may choose any linear combinations of those stored numbers. Only slots count. Changing which products are bought after learning the question is a different experiment.

Take $J=\left(\begin{smallmatrix}0&-1\\1&0\end{smallmatrix}\right)$. Observe
\[
 A R_\theta B=(\cos\theta)AB+(\sin\theta)AJB .
\]
An unknown angle, the four quarter-turns, any two angles distinct modulo $\pi$, and the value and angular derivative at zero all make the same demand. Reversing the orientation convention negates the derivative. Sampling only $0,\pi$ loses it. If the angle is known before installing products, absorb it into an input at no bilinear cost.

This is a fixed representation. An unspecified smooth family is not determined by the samples. For instance $R_{\theta+\epsilon\sin 4\theta}$ agrees at all quarter-turns and changes the derivative at zero. It generally fails the rotation group law. Even requiring a group action leaves $R_{5\theta}$ as an alternative on those samples. The choice of angular frequency comes from outside the four readings. With two active frequencies 1 and 5, use a second probe away from the sample grid.

## 2. A real product contains two angular responses

Define $x_i=A_{i1}+iA_{i2}$ and $y_j=B_{1j}-iB_{2j}$. Then $xy^T=AB+iAJB$. Write any real product as
\[
 \operatorname{Re}(u^Tx)\operatorname{Re}(w^T\bar y)
 =\tfrac12\operatorname{Re}(x^TDy+x^TE\bar y),\qquad
 D=u\bar w^T,\quad E=uw^T .
\]
On each pair of input planes these four real coefficients give invertible coordinates for the four bilinear monomials. Both matrices in the formula are complex. **All product spans are real** unless marked otherwise.

Under the intermediate change $(A,B)\mapsto(AR_{-\theta},R_\theta B)$, $x$ and $\bar y$ acquire the same phase $e^{i\theta}$. Thus the $D$ response is invariant while $E$ has frequency two. The unwanted response must cancel in $AB$. Its span measures how many coordinates must be held alongside the rotation outputs. Under the different change $(A,B)\mapsto(AR_{-\theta},R_{-\theta}B)$ the roles reverse. This latter operation changes the effective inserted angle. On slot coefficients it is
\[
          (u,w)\mapsto(\lambda u,\bar\lambda w),\qquad
          (D,E)\mapsto(\lambda^2 D,E),\qquad |\lambda|=1 .
\]
The two actions explain why a rotation which changes no ordinary answer can alter the cost of the next task.

## 3. Exact completion theorem

Given any installation computing $AB$, let $M$ be the real span of the retained products and $L$ its projection onto $E$. The minimum number of **additional** products for all rotations is
\[
              \boxed{2ac+\dim_{\mathbb R} L-\dim_{\mathbb R} M\ \le ac.}
\]

Proof. The new span must contain all pure $(D,0)$ and must retain $M$. Their sum is precisely the full pure $D$ space plus $L$. This proves the dimension lower bound. Originally, $M$ already contains all real $(D,0)$, since $AB$ is available.

For each old product form the variant with $\lambda=e^{i\pi/4}$. Subtract the old product to obtain $((i-1)D,0)$. Combining differences according to any old decoder for $AB$ supplies $((i-1)H,0)$ for every **real** matrix $H$. Together with $(H,0)$ these span the whole desired space. Select a basis of the variants modulo $M$. This meets the bound with products, even if the old list contained redundancies. For rational inputs and rational slots replace $\lambda$ by $1+i$, doubling the rotated product, and absorb the factor of two in readout. This step uses division in the readout.

Operationally, if the left coefficients on a row are $(\alpha,\beta)$ and the right coefficients on a column $(\gamma,\delta)$, the unnormalized positive variant replaces them by
\[
       (\alpha+\beta,\beta-\alpha),\qquad
       (\gamma-\delta,\delta+\gamma).
\]
For the [repository seven](../../../hub_composition.py#L19-L27), add the four variants of slots **1, 2, 3 and 6**. [The exact readout](certificates.json) gives both $AB$ and $AJB$. For naïve multiplication, one variant per output is necessary and sufficient. The two prices are eleven and twelve.

## 4. Design from scratch

Define $k(a,c)$ as the least real dimension of the span of $u_j w_j^T$ for which $u_j\bar w_j^T$ span $\mathbb C^{a\times c}$ **over the complex numbers**. Then
\[
       R_{\rm rot}(a,c)=2ac+k(a,c).
\]

Necessity follows by projecting an installation onto $E$. For attainment take $ac$ complex-independent $D$ columns attaining $k$. Select a real basis of $k$ of their $E$ columns. On those $k$ slots use phases $1,i,e^{i\pi/4}$, giving $D,-D,iD$ with common $E$. This isolates the pure $E$ and both pure $D$ coordinates of each. On the other $ac-k$ use phases $1,e^{i\pi/4}$. Their pure $E$ is already available. This costs $3k+2(ac-k)$. The real dimension of the unwanted response is the exact excess over the number of independent requested outputs.

A reflection $F=\operatorname{diag}(1,-1)$ changes the answer. If we allow arbitrary rotations **and** reflected rotations, $I,J,F,JF$ span the four real two-by-two matrices. The readouts then recover every one of the $4ac$ scalar monomials, and buying those all suffices. One isolated reflection in addition to the rotations need not do that.

## 5. Sharp rectangular consequences

For a single row $k(1,c)=c$ by complex independence and the coordinate construction. For two rows the [general row-space bound](larger.md) gives $k(2,c)\ge\lceil3c/2\rceil$. Here is its short form. Select $2c$ slots giving a complex $D$ basis, make a common change of coordinates avoiding zero first entries in the left columns, and write those columns as $(1,z_j)^T$ by transferring the scale into $w_j$. The $E$ columns are unchanged by this transfer. The $D$ columns are rescaled by nonzero scalars. Let $V$ be the row span of the matrix of right columns and $Z=\operatorname{diag}(z_j)$.

Then $V\oplus\bar Z V=\mathbb C^{2c}$ by the conjugate of the desired basis test, writing diagonal multiplication on row vectors in either order. The real rank of the $E$ columns equals the complex dimension of $U=V+ZV+\bar V+\bar Z\bar V$. For $d=\dim(V\cap\bar V)$ we have
\[
  \dim U\ge 2c-d,\qquad \dim U\ge c+d.
\]
The second inequality uses $V\oplus\bar Z(V\cap\bar V)\subseteq U$. Pairing output columns in blocks of two attains the resulting bound using eleven products per pair and six for an odd column. Therefore
\[
 \boxed{R_{\rm rot}(2,c)=\lceil 11c/2\rceil}.
\]

The completion theorem also implies $R_{AB}(a,2,c)\ge ac+k(a,c)$. Hence the two-row ordinary answer is $\lceil7c/2\rceil$, attained by the same pairing using seven and four products. This gives a reverse derivation of an ordinary multiplication bound from the larger family of angular requests. It is not a claim of a new ordinary record.

For three rows and three columns, [the separate argument](larger.md) excludes $k=5$ and attains six. Thus the exact rotation and ordinary counts here are **24** and **15**. The ordinary upper bound uses [the labelled construction](local.md). The shape is $\langle3,2,3\rangle$. It has inner dimension two.

For $2\le a\le c$ put $h=a+c-2$. [Two pencils of lines](larger.md) yield the general real upper bound $2ac+2h-\lfloor h/a\rfloor$. The proof uses real angles and can involve algebraic coefficients. A simpler rational bound is $2ac+2a+2c-3$. Take $u=(1,z,\ldots,z^{a-1})^T$ and $w=(1,z,\ldots,z^{c-1})^T$ for $z$ with rational real and imaginary parts. The desired monomials $z^i\bar z^j$ are independent as functions on this dense set by invertible linear substitution, so a finite basis can be selected. The other monomials have degrees $0$ through $h$, with the constant real. Thus their real span has dimension at most $1+2h$. No equality in the general bounds is presumed.
