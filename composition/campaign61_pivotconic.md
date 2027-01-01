# One mixed trace determines the projection

[Forecast](sixtyone/pivot.md) · [Earlier interpolation control](campaign60_batchreturn.md#why-seven-can-be-different) · [Arithmetic labels from two uses](campaign60_lagcurve.md#recovering-the-walsh-labels-from-the-two-use-optimum) · [Verification](sixtyone/pivotconic.py) · [Exact data](../artifacts/campaign61/pivotconic.json)

Suppose the conic response is known up to a change of matrix basis. Which measurement determines it? The [golden example](campaign60_batchreturn.md#inverse-data) and the seven-slot interpolation problem give two different answers. An optimal placement can determine the field action needed to carry five labels. Even knowing the whole interpolation table need not identify a seven-slot projection. On that table **one mixed trace in any matrix basis suffices**.

## All admissible seven-slot projections

Take $h_j=(1,j,j^2,j^3)$ for $j=1,\ldots,7$, target $T=(1,0,1,0)$ and the four consecutive interpolation windows of length four. The $4\times7$ matrix of window readings has rank four. Indeed on a window with other three nodes $k,l,m$ the entry for $j$ is
\[
  \frac{-klm-k-l-m}{(j-k)(j-l)(j-m)}.
\]
Every row is nonzero at its first position. Each row has weighted sum $T$ on the $h_j$. Thus if the four window readings on a matrix list all equal identity, each scalar entry of that list has the form $\ell(h_j)$ with $\ell(T)$ equal to the corresponding identity entry. This follows since the three independent zero-at-$T$ restrictions already fill the kernel of the window test.

Require the matrices to have rank one and span dimension three. Write $B_j=Lh_j,\ LT=I_2$. The form $q=\det L$ is quadratic of rank three for a smooth plane section. The polynomial $q(1,t,t^2,t^3)$ has degree at most six and seven roots, so it vanishes identically. Its entire space of possibilities is
\[
 a(x_0x_2-x_1^2)+b(x_0x_3-x_1x_2)+c(x_1x_3-x_2^2).
\]
The three generators are independent. Evaluating all degree-two monomials on the curve gives all seven powers, so there is no further generator. Twice the symmetric matrix of the form has determinant $(ac-b^2)^2$. This identity can be checked on the $5^3$ coefficient grid because its degree in each variable is at most four.

Consequently up to scalar $(a,b,c)=(s^2,st,t^2)$ with $[s:t]\in\mathbb P^1(\mathbb Q)$. Each resulting nonzero form has rank three. It is the determinant on the three independent forms $s x_i+t x_{i+1}$, $i=0,1,2$, arranged as successive entries of a symmetric matrix. The target forces $s^2-t^2\ne0$, and occupied slots force $s+tj\ne0$. Indeed the radical of the form is exactly the kernel of $L$, and would kill this slot otherwise. Conversely every such parameter gives the solution
\[
 B_j=(s+tj)
 \begin{pmatrix}1&j\\ j&j^2\end{pmatrix}
 \begin{pmatrix}s&t\\t&s\end{pmatrix}^{-1}.
\]
The rank and nonvanishing are immediate, and the interpolation equations follow by linearity. Thus the earlier displayed subfamily extends to all eligible rational projections, including $[0:1]$.

A different realization with the same projection is simultaneously conjugate to this one. Both linear maps have the same kernel and send the target to the identity. Identify the two smooth conic planes as in the [five-point proof](campaign60_batchreturn.md#why-arbitrary-opposite-maps-must-use-these-data), using three rational directions to choose the projective line coordinates. A linear change fixing three conic points projectively and preserving the conic is scalar, since in these coordinates all three mixed coefficients of the conic equation are nonzero. The two ambient matrix changes are therefore left and right multiplication, with inverse factors by the target.

At $j=2$ the trace is five for both $[1:0]$ and $[1:2]$. But $B_1$ is the constant all-ones matrix. For **any** one fixed $j>1$ measure
\[
   r=\frac{\operatorname{tr}(B_1 B_j)}{(1+j)^2}
     =\frac{s+t j}{s+t}.
 \qquad [s:t]=[j-r:r-1].
\]
In particular $\operatorname{tr}(B_1 B_2)$ is nine versus fifteen. The two traces are invariant under the allowed conjugation. This solves the projection question for the stated curve. The seven marked Walsh addresses need not lie on this curve.

## Returning the two-use incidence

The [five rectangles of the optimal two-use code](campaign60_lagcurve.md#recovering-the-walsh-labels-from-the-two-use-optimum) require a permutation $i\mapsto c\pm2i$ of cycle indices. The labelled directions on each side of the actual golden solution determine which field action realizes that permutation. Use the image lines of the two-by-two rank-one vertex matrices, in the supplied pentagon order. For an ordering $v_0,\ldots,v_4$ record
\[
       r_i=\frac{[v_0,v_i][v_1,v_2]}{[v_0,v_2][v_1,v_i]},\qquad i=3,4,
\]
where the bracket is a two-by-two determinant. These readings determine an ordered projective equivalence since three distinct lines already fix the transformation. Test every permutation in characteristic zero and modulo three, using the integral golden basis and nonzero reduced denominators.

Both supplied lists give the same base pair $(\varphi-1,2-\varphi)$ with $\varphi^2=\varphi+1$. Of the 120 permutations, exactly ten preserve the pair, namely $c\pm i$. Exactly ten take it to its conjugate $(-\varphi,1+\varphi)$, namely $c\pm2i$. This is true on both lists and also over the field of nine elements where conjugation becomes cubing. The determinant denominators in the displayed reading are units there. Thus the two-use incidence forces the **conjugate** class for matching these ordered projective directions. This statement concerns the five lines and their permitted field actions. It gives no blanket condition on a new Walsh construction.

In reverse, the [actual vertex purchases](campaign61_pivotorbits.md#how-to-buy-nine) with slope $c\pm i$ retain the one-use projective class. Trying $c\pm2i$ on those same five positions with the same coefficient fails at every shift, even though it worked for the two-use code. On the [mixed rectangle](campaign61_pivotpacked.md#recover-the-available-readings-first) precisely the doubled relabelling converts the second placement to the same five-column rule. The incidence by itself determines neither the scalar coefficient nor the direction of the field action on the full product.

A next test for a new seven-address family is to recover its entire kernel of interpolation readings before specifying a mixed probe. If the quadratic forms through its marked points leave a line of projective parameters, one can price the first basis-independent trace distinguishing them, then check whether the same probe recovers the admissible address permutations. The argument for the rational curve does not establish that the actual seven-slot Walsh kernel has this form.
