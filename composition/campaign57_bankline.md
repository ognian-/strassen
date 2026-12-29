# What an endpoint measurement buys instead of a suffix

[Comparison bank](campaign57_jointbank.md) · [LVI endpoint convention](campaign56_interfaces.md#a-preselected-line-and-a-marked-join) · [Calculation](fiftyseven/bankline.py) · [Margins](../artifacts/campaign57/bankline.json)

Use the marked matrices $X=T^k A$, $Y=AT^k$ in row convention. Measure $\|vP^m-v\|/\|v\|$ on a **preselected** endpoint line for $P=X,Y$. This is an extra real measurement. In the exact repeated-rank model without a suffix both products are hyperbolic, so all ranks vanish. With the earlier pair $M,L$ at an even lap, the line $(0,1)$ selected an exact section on one side. Here positive residuals on both sides carry information.

## An unknown date from one real number

Write $t=F_k,u=F_{k-1},w=5t-u$. Then
\[
 X=\begin{pmatrix}w&w-t\\t&t-u\end{pmatrix},\qquad
 Y=\begin{pmatrix}w+t&-t-u\\t&-u\end{pmatrix}.
\]
At $v=(0,1)$, $m=1$, the squared residuals are $t^2+(t-u-1)^2$ and $t^2+(u+1)^2$. Their difference is $t(t-2u-2)$. At the first date the unsquared results are $1,\sqrt2$. At the second they are $\sqrt{34},\sqrt{29}$. For $k\ge3$, $t\ge24$ and $u<t/4$, so the absolute gap in the unsquared results exceeds $(t/2-2)/(2\sqrt2)$. Every date lies in $[t,\sqrt2 t]$ and the next begins above $4t$. The exact closest separation among **all** marked products is $\sqrt2-1$. Thus a single measurement, at absolute error strictly below $(\sqrt2-1)/2$, resolves both date and branch. At equality the two earliest products can send the same report. The output's required dynamic range still grows exponentially.

The other coordinate works too. The squared residual difference is $4t^2-8tu+2t>2t^2+2t$ and each norm is at most $7t$. At $k=1$ the gap is $\sqrt{32}-\sqrt{26}$. For $k\ge2$ it exceeds $(2t+2)/14$. Different dates are separated since both readings are at least $3t$.

## Normalization can change the question

Divide the first measurement by the Frobenius norm of its actual matrix, or by its top singular value. A uniform absolute margin still suffices for the **branch**, even at unknown date. Here are bounds for either normalization.

| Date | X | Y |
|---|---|---|
|1|$(.152,.153)$|$(.229,.230)$|
|2|$(.186,.187)$|$(.179,.180)$|
|At least 3|$(.199,.207)$|$(.168,.173)$|

For the last row $1/5\le u/t<.21$, $0<1/t\le1/24$ by the recurrence. Substitute in the two row norms and the four-entry sums of squares, after division by $t$. If $M$ is the Frobenius norm, using the top singular value increases the result by a factor at most $(1-2/M^4)^{-1/2}$ by determinant one. The first two rows follow by direct substitution. Error $.002$ is safe. Recovering unbounded dates with a fixed positive error is now impossible by bounded range.

Alternatively divide both norms by $\rho^{6k+1}$, the charge of a literal scale $\rho>0$ per positive letter. At a disclosed date the unscaled gap for large $k$ is comparable to $\lambda^k$, so a uniform decision margin exists exactly when $\rho^6\le\lambda$. A normalization by $2$ per letter destroys the margin. Neither rate describes the length of an exact discrete suffix.

## A phase or one additional lap

On the stable line $v=(1,-\lambda)$ put $a=\lambda^{-k}$. Then
\[
                    vX=a(1,1-\lambda),\qquad
                    vY=av+(t,-u).
\]
At the first date the unphased residuals are about .833 and .776. At the second they are .965 and 1.104. The order reverses. For all later dates the first stays below one and the second grows. Paying for a half-turn phase on one lap measures $\|vP+v\|/\|v\|$. The X value is below 1.17 by the triangle inequality. The Y value exceeds 1.26 already at the first date and increases, since both absolute coordinates of $(1+a)v+(t,-u)$ increase (use $u+\lambda a=1$ at the first date and $1+1/\lambda$ at the second, then $u$ increases by at least four).

Without the phase, use **two** laps. Since $vX^2=a^2vA+a(t,t-u)$ and $at<1/\sqrt{21}$, the X residual is below 1.10. On Y at the first date it exceeds 1.29. Thereafter the first coordinate alone before subtracting $v$ is
$(t+a)(w+t)-(u+\lambda a)t>5t^2$.
This also gives a fixed threshold. The two alternatives trade one phase standard against an extra lap on the same initial line. The benchmark with rational direction $(0,1)$ needs neither to decide the two products with absolute error. All of these claims presume access to the marked endpoint, in contrast to reading only the periodic counts.
