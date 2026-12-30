# The sign estimate in the constructed completion

[Chapter 6](monomials.md) · [Finite box](box.md) · [A two-place extension](place_sign.md) · [Source definition](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/Limit/Defs.lean#L74-L87)

On the stated box sector of the **actual constructed gauge**, the sharp power in the residual tolerance is $1/2$, independent of $r$. The coefficient estimate in [the finite calculation](box.md) uses a different norm. Neither sharpness statement is a bound for unstructured polarizations in the full theorem.

## 1. Which norm?

For the [constructed model](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/Limit/Main.lean#L23-L51), [the sign-limit implementation](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/Limit/ToricClasses/HodgeSignLimit.lean#L73-L96) uses the [gauge completion](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/Limit/ToricClasses/GaugeCompletion.lean#L12-L44) of the complexified Chow ring. Here $e=2r+2$. On a finite element $z$ take the infimum of $\sum_i |c_i|^{1/e}$ over presentations $\sum_i c_i s_i$ in the [specified multiplicative set](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/Limit/ToricClasses/ToricDivisors.lean#L89-L121). Zero-distance elements are identified. The auxiliary [Banach quotient](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/Limit/BanachClasses.lean#L19-L30) has a different construction. We use
\[
             \|cZ\|^e=|c|\|Z\|^e,\qquad
             |I(Z)|\le C\|Z\|^e
\]
from the [scalar and boundedness laws](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/Limit/TameClasses.lean#L120-L130) and [the atom estimate](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/Limit/ToricClasses/ToricDivisors.lean#L152-L175). $C$ depends on the fixed model. A convex $H$ with `SizeLE H M` has $\|[H]\|^e\le M$. Indeed [its approximants](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/Limit/ToricClasses/ToricLimits.lean#L90-L102) are eventually bounded on places by any rational $q>M$ times the weak majorant. Dividing by $q$ gives an atom with $J=1,k=0$. Pass to the [norm limit](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/Limit/ToricClasses/ToricLimits.lean#L138-L155), then let $q$ decrease to $M$.

On a **fixed** normalized frame the coefficient maximum is comparable to $\|Z\|^e$ on each homogeneous slice. Test each coefficient by its complementary product for one inequality. Use scalar homogeneity and the triangle inequality for the other. The finite frame thus remains embedded after completion. This comparison need not be uniform in a varying frame.

### A bound for products

Suppose $[H_j]\pm B_j$ have convex representatives, for $1\le j\le l<2r$. Then for every completed $Z$,
\[
 \left|I\left(Z\prod_j B_j\right)\right|
             \le 2^{2r-l} C\,\|Z\|^e\prod_j\|[H_j]\|^e.                \tag{1}
\]
First take an atom $s=c[D]\prod_{i=1}^k[Y_i]$. The unit and all terms except $k=2r-l-1$ vanish by [grading](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/Limit/ToricClasses/ToricLimits.lean#L210-L227). Each $Y_i$ is a difference of two polytopes of weak bound one. Expand these differences and also $D=D_+-D_-$. When $D=P-Q$ the parts are $\max(P,Q)-Q$ and $\max(P,Q)-P$. Each is still in [`Dom 1`](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/Limit/ToricClasses/ToricDivisors.lean#L38-L46) and has the required smaller bound $J^{-e}$. For the $Y_i$ use each single polytope minus zero. Each resulting unsigned term with scalar $|c|$ is again an atom.

Each such term pairs nonnegatively with every product of convex factors by [positivity](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/Limit/ToricClasses/ToricLimits.lean#L216-L227). Expand $\prod_j([H_j]+\sigma_j B_j)$ over independent signs. Its top Fourier coefficient is bounded in absolute value by the mean. Thus the absolute pairing against $\prod B_j$ is at most that against $\prod [H_j]$, itself at most $C\prod\|[H_j]\|^e$ by submultiplicativity. There are at most $2^{k+1}$ terms. For any presentation in the gauge use $\sum|c_i|\le(\sum |c_i|^{1/e})^e$, take the infimum, then pass to the completion. This proves (1).

## 2. A moving polarization

Use the real inputs, domination and [size assumptions](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/Limit/Defs.lean#L82-L87) of the source. Let
\[
 X=\sum_b\beta_b\prod_{j=1}^r v_{bj},\qquad
 R=[H]X-\sum_a\alpha_aD_a\prod_{j=1}^r u_{aj},\qquad
 S=\sum_a|\alpha_a|\sqrt{\deg_H D_a}.
\]
Each side has at most $N$ terms, the coefficients have magnitude at most $M$, $2\le N\le M$, $H$ has size at most $M$ and $\alpha_a^2\deg_H D_a\le\gamma$ with $\gamma\ge1/M$. The $D_a$ are nonnegative and all divisor factors are dominated by $H$. Write $I$ for the real top number on these real products.

Assume $[H]=\sum_{i=1}^{2r} b_i$ for convex square-zero classes $b_i$. Put $V=I(\prod b_i)\ge0$. If $V=0$, then $I(H^{2r})=0$ and the sign average bounds every pairing of $2r$ dominated factors by zero. Otherwise set
\[
       P_k Z=\sum_{|T|=k} I(Z b_{T^c})b_T/V,\qquad
       |\sum z_T b_T|_B^2=V\sum |z_T|^2 .
\]
These are genuine projections by the complementary tests. For homogeneous classes they commute with multiplication by $[H]$, by expanding the complementary product. The [Boolean gap](box.md#2-a-sharp-remainder-for-the-primitive-sign) gives $(-1)^r I((P_r X)^2)\ge-\frac12 |[H]P_r X|_B^2$.

For a right-hand term set $d_i=I(D b_{\{i\}^c})/V$. Then $0\le d_i\le1$ by positivity for $D$ and convexity of $H-D$. Also $\deg_H D=(2r-1)!V\sum d_i$. For $|T|=r+1$ averaging signs gives
\[
             |I(D\prod u_j\,b_{T^c})|\le I(DH^r b_{T^c})
                                  =r! V\sum_{i\in T}d_i .
\]
Squaring and summing yields $|P_{r+1}(D\prod u_j)|_B^2\le r(r+1)\deg_H D$. This step uses domination on places. It does not require the factors to be boxes on the full dual.

If $P_{r+1}R=\sum q_T b_T$, then $|q_T|\le2(r+1)!NM$ by averaging on both sides. Use this estimate on one copy of $q_T$, and (1) on the other with $B_j=b_j,H_j=H$ for $j\notin T$. The convex bounds hold by the class decomposition of $H$. Thus
\[
 \begin{split}
 |P_{r+1}R|_B^2 &\le K_r NM^r\|R\|^{2r+2},
 \qquad K_r=2^{r+2}(r+1)!\binom{2r}{r+1}C,\\
 (-1)^r I((P_r X)^2)&\ge
 -\tfrac12\left(\sqrt{r(r+1)}\,S+\sqrt{K_r NM^r}\,\|R\|^{r+1}\right)^2 .       \tag{2}
 \end{split}
\]
No denominator involving $V$ remains. Since $S\le N\sqrt\gamma$, the tolerance $\|R\|\le M^{-1/2}$ gives loss $O_{r,C}(N^2\gamma)$.

**Scope of (2).** It holds for the projection of all such inputs. It holds for $X$ if $X$ belongs to the box span. More generally, if $[H]X$ belongs to that span then $X-P_r X$ is primitive and orthogonal to $P_r X$. Apply the source's exact primitive sign to this difference. To justify that use even with a decomposition only in classes, take convex representatives $B_i$ of $b_i$ and the larger polarization $H'=H+\sum B_i$ of class $2[H]$. Both the old factors and the $B_i$ are dominated by it. The difference stays primitive. For this fixed finite presentation take zero residual and let $\gamma\downarrow0$, increasing $M$ as necessary with $N$ fixed. This last extension relies on the supplied sign. The box calculation itself uses the incidence gap and positivity. The [next extension](place_sign.md) controls a larger specified span explicitly.

## 3. Sharpness in this norm

Fix the normalized frame $h_i$. Choose fixed rational $\eta>0$ small enough for `SizeLE` using the finite bounds of the segment representatives by the model majorant. For rational $0<\epsilon\le1$ take
\[
 H=\eta M(\epsilon h_1+\sum_{i>1}h_i),\qquad
 X=M(\eta M)^r(\epsilon h_1+h_2)\prod_{i=2}^r(h_{2i-1}-h_{2i}).
\]
Use the nonnegative segment representatives and scale each product factor by $\eta M$. Both signs of each domination give nonnegative combinations of convex segments. Take the empty right side, $N=2,\gamma=1/M$. The fixed class $B=h_1h_2\prod_{i=2}^r(h_{2i-1}-h_{2i})$ is nonzero even in the completion by complementary extraction. Exactly
\[
 -(-1)^r I(X^2)=2^r\eta^{2r}M^{2r+2}\epsilon,\qquad
 \|R\|^e=2\eta^{r+1}M^{r+2}\epsilon\|B\|^e .
\]
Thus every $0\le\theta<1/2$ fails as a tolerance exponent by taking $\epsilon$ between fixed sufficiently small positive multiples of $M^{-r-2-e\theta}$. The norm is at most $M^{-\theta}$ and the loss divided by $\gamma$ grows like $M^{r+1-e\theta}$. A larger tolerance for negative $\theta$ also fails. This compares powers under a uniform $O_{r,C}(N^2\gamma)$ target, separate from the source's use of one large natural exponent in both hypotheses and conclusion.

For the other term, fix $H=H_0$ and take $N$ copies of the unscaled product at $\epsilon=1$ with coefficient $\sqrt{\gamma/(2r)!}$. Match each exactly on the right using $D=H_0$. With $M\ge N$ sufficiently large and $\gamma=1/M$ this gives loss $2^r N^2\gamma/(2r)!$. Thus the $N^2$ dependence cannot simply be removed either.

These are mathematical deductions from the fixed construction. The general simultaneous approximation in [the source](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/Limit/ToricClasses/HodgeSignLimit.lean#L28-L45) and its [final estimate](https://github.com/constantterm/gln/blob/9924a353b78b2920c20fdf585ae0e302d6206451/GaussianModel/AllRanks/Limit/ToricClasses/HodgeSignLimit.lean#L96-L135) address inputs beyond this sector. The actual choice of a small residual for zero classes is an independent issue in [the spectral application](https://hexagonmath.org/pdf/2612.11294v1#page=21).
