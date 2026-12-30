# Same torsion and curvature, different costs of transporting a product

[Study overview](README.md) · [Rotation theorem](rotations.md) · [Exact finite samples](examples.py)

A family of torsion-free affine connections on the plane has **exactly the same curvature matrix at every point in the same frame**. In the first member a rectangular loop inserted between the inputs costs eleven products for the full two-by-two task. At every positive value of the deformation parameter it costs sixteen. The full second-order measurement agrees. Third order suffices to tell them apart. Four signed rectangles give the distinction without taking any limits.

The experiment asks for $A H(s,t) B$ with $A,B$ arbitrary and the loop chosen after installing the scalar products. Here $H$ is the **linear** parallel transport around a based rectangle, with $H(0,0)=I$. The observer knows which connection and the frame used. No cost is assigned to calculating $H$ once the loop is known. A known loop before installation can always be absorbed into an input.

## 1. Two endpoints in one frame

Use
\[
 J=\begin{pmatrix}0&-1\\1&0\end{pmatrix},\quad
 F=\begin{pmatrix}1&0\\0&-1\end{pmatrix},\quad
 S=\begin{pmatrix}0&1\\1&0\end{pmatrix}.
\]
Write $\nabla=d+\Gamma$ in the coordinate frame of $(x,y)$, with $\Gamma=X\,dx+Y\,dy$. Parallel vectors satisfy $\dot v=-\Gamma(\dot\gamma)v$. The torsion component is $X e_2-Y e_1$ and the curvature coefficient of $dx\wedge dy$ is
\[
           \partial_xY-\partial_yX+[X,Y].
\]
Compare these choices.

| Connection | $X$ | $Y$ | Derivative term | Commutator term |
|---|---|---|---|---|
| 0 | $2xI$ | $2xJ$ | $2J$ | $0$ |
| 1 | $-F$ | $S$ | $0$ | $2J$ |

Both torsions vanish. In the first case $X e_2=Y e_1=2x e_2$, in the second both equal $e_2$. The curvatures agree because $[-F,S]=2J$. The first preserves the positive metric $e^{2x^2}I$, checked by $dG=\Gamma^T G+G\Gamma$. The second cannot preserve any positive metric even near the origin, as the loop computation below will show.

This also gives actual affine Cartan geometries. On the full frame bundle with frame matrix $h$, take the block form
\[
  \omega=\begin{pmatrix}
  h^{-1}\Gamma h+h^{-1}dh&h^{-1}(dx,dy)^T\\0&0
  \end{pmatrix}.
\]
The right column is the solder form in the chosen frame. Together the blocks determine all base and vertical velocities. The expression transforms by the adjoint under constant right frame changes and gives the generator on vertical fundamental fields, the defining properties in this model. The two curvature blocks in the coordinate section are $d\Gamma+\Gamma\wedge\Gamma$ and $\Gamma\wedge(dx,dy)^T$. Thus even the affine Cartan curvature forms agree under this fixed bundle identification. Compare the [affine frame-bundle formulation](https://fondationlouisdebroglie.org/AFLB-322/aflb322m609.pdf#page=9). We measure only the action of the linear holonomy on the two-dimensional tangent space. Translation in an affine development is outside this readout.

## 2. A finite experiment on four rectangles

Traverse the sides $+y$ by $t$, $+x$ by $s$, then $-y$ by $t$ and $-x$ by $s$, starting at the origin. Allow either sign of each parameter. For the two endpoints,
\[
  H_0(s,t)=e^{2stJ},\qquad
  H_1(s,t)=e^{-sF}e^{tS}e^{sF}e^{-tS}.
\]
In the first case the scalar transport cancels and the loop depends only on signed area. In the second use $F^2=S^2=I$, $JS=-F$ and $e^{-sF}S e^{sF}=\cosh(2s)S+\sinh(2s)J$. Put $c=\cosh t$, $d=\sinh t$. Multiplication gives
\[
 H_1=(c^2-d^2\cosh(2s))I
 + cd\sinh(2s)J + cd(\cosh(2s)-1)S
 + d^2\sinh(2s)F .
\]
For $\epsilon,\eta=\pm1$ take the four readings at $(\epsilon s,\eta t)$. Average with these four sign patterns.

| Weight | Recovered direction for connection 1 | Direction for connection 0 |
|---|---|---|
| $1$ | $I$ when its coefficient is nonzero | $I$ when its coefficient is nonzero |
| $\epsilon\eta$ | $J$ | $J$ |
| $\eta$ | $S$ | zero |
| $\epsilon$ | $F$ | zero |

The ordinary output is available in any case. At $s=t=\log 2$ all four coefficients for connection 1 are nonzero rationals. The two for connection 0 are nonzero since $0<2(\log 2)^2<\pi/2$. This gives a Fourier transform on the **signs of the controls**. It does not require the four holonomies to be a representation of that sign group.

Thus the first experiment asks for $AB,AJB$. The second asks for those plus $ASB,AFB$. The latter recover every scalar monomial by linear combination. The prices follow from [the rotation proof](rotations.md). A positive metric preserved around all loops based at zero would place the holonomies in a conjugate of $SO(2)$ by continuity, whose real linear span has dimension two. Dimension four excludes that possibility. The two connections also cannot be related by a frame change on any neighborhood of zero.

## 3. Vary the connection while keeping the curvature fixed

The change can be made arbitrarily small. For $0\le q\le 1$ solve
\[
 c_q'=-2q d_q,\qquad d_q'=2-2q c_q,\qquad
 c_q(0)=q,\quad d_q(0)=0
\]
as functions of $x$. Define
\[
 X_q=(c_q+d_q-q) I-qF,\qquad Y_q=c_q S+d_q J .
\]
These functions are analytic in $(x,q)$ by the exponential series for this constant-coefficient inhomogeneous system. At zero they give $c_0=0,d_0=2x$. At one they give $c_1=1,d_1=0$. The torsion vanishes because both required columns equal $(c_q+d_q)e_2$. The equations give
\[
       Y_q'+[X_q,Y_q]=2J
\]
at every point. The trace of the connection need not vanish. Its scalar part is exact and cancels on the rectangles.

To compute the loop, let $P_q(s)=\int_0^s X_q(x)\,dx$. All $X_q(x)$ commute along this side. Thus
\[
 H_q(s,t)=\exp(t\,\widetilde Y_q(s))\exp(-tq S),
 \qquad \widetilde Y_q(s)=e^{P_q(s)}Y_q(s)e^{-P_q(s)}.
\]
Differentiating yields
\[
 \widetilde Y_q'(s)=2e^{-sqF}J e^{sqF}
     =2\cosh(2qs)J+2\sinh(2qs)S .
\]
Consequently the value, first derivatives and all second derivatives of $H_q$ at zero are independent of $q$. The expansion by total degree is
\[
 \boxed{H_q(s,t)=I+2stJ+2q s^2t S+2q st^2 F+O((|s|+|t|)^4).}
\]
The mixed third derivatives are $4q S$ and $4q F$. They detect the first departure and measure $q$ itself in a calibrated frame. With $A=B=I$ even one nonzero entry of the appropriate derivative recovers the parameter. For arbitrary fixed singular $A,B$ this identifiability need not survive.

For each fixed $q>0$ the four averages at $(\pm h,\pm h)$, divided respectively by $1,h^2,h^3,h^3$, tend to $I,2J,2qS,2qF$. By continuity they are independent for sufficiently small nonzero $h$. This proves the all-size price jump
\[
  R_q(a,c)=
   \begin{cases}
     2ac+k(a,c)&q=0,\\
     4ac&q>0
   \end{cases}
\]
when the identity and arbitrary small rectangles are available. At $(a,c)=(2,2)$ this is $11\to16$. At $(3,3)$ it is $24\to36$.

## 4. What information changed?

Moving across the family trades derivatives of the connection against noncommuting products in the same curvature equation. Curvature at a point in a fixed frame does not say how to transport that curvature back from nearby points. One can see the missing information by differentiating the endomorphism $2J$ in the two coordinate directions at zero. The commutators with $-qF$ and $qS$ give $4qS$ and $4qF$, exactly the new coefficients in the two mixed derivatives. Here the reference area element is the fixed coordinate $dx\wedge dy$.

For a finite-precision observer the new sign averages are of order $q h^3$. For example, if each of the four observed matrices has entrywise error at most $\delta$, each signed average has entrywise error at most $\delta$ before division. Estimating the third-order coefficient by dividing by $h^3$ magnifies this term to $\delta/h^3$. The discrete exact price jump does not by itself imply an experimentally detectable jump. A natural next measurement is the trade-off between loop size, order, noise and the acceptable error in the matrix answer.

## 5. The very same four finite rectangles suffice throughout

One can keep the sample points fixed as $q$ changes. Take $h=\log2$ and include the identity along with $(s,t)=(\pm h,\pm h)$. At $q=1$ the four exact coefficients in the order $I,J,S,F$ are
\[
              \tfrac1{128}(47,225,135,135).
\]
The [replay](examples.py) multiplies the four transport matrices at each sample using rational entries. Here is why the extra directions remain present for every $0<q\le1$.

Write $\widetilde Y_q(h)=uS+vJ$ with
\[
 u=q+\frac{\cosh(2qh)-1}{q},\quad
 v=\frac{\sinh(2qh)}q,\quad
 d=u^2-v^2=q^2+2(q^2-1)\frac{\cosh(2qh)-1}{q^2}.
\]
Thus $u>q$, $v>0$ and $-9/4\le d\le q^2$. The lower bound uses the power series inequality $\cosh(2qh)-1\le q^2(\cosh(2h)-1)=9q^2/8$.

Let $C(d),R(d)$ be the coefficients of $I,T$ in $e^{hT}$ for $T^2=dI$. For $d>0$ these are $\cosh(h\sqrt d),\sinh(h\sqrt d)/\sqrt d$. At zero use $1,h$. For $d<0$ use $\cos(h\sqrt{-d}),\sin(h\sqrt{-d})/\sqrt{-d}$. They are positive here since $3h/2<\pi/2$. The ratio $R/C$ is decreasing in $d$, as follows by differentiating $\tan(x)/x$ and $\tanh(x)/x$ on the indicated positive intervals.

In the signed averages the coefficients of $J,F,S$ are respectively
\[
  vR(d)\cosh(qh),\quad vR(d)\sinh(qh),\quad
  uR(d)\cosh(qh)-C(d)\sinh(qh).
\]
The first two are positive. The last is positive because $uR(d)/C(d)>qR(q^2)/C(q^2)=\tanh(qh)$. This proves the fixed-sample statement. It is the basis for the [interactive plot](index.html).
