# The sign must arrive after at most twelve purchases

[Loss experiment](campaign60_broken.md) · [Earlier omitted-space argument](campaign60_calibrations_localmetric.md#fresh-products-at-the-two-interior-probes) · [Numerical inequalities with rational margins](sixty/broken_bounds.py)

At order six start with the actual seven product rows and put $t=31/10000$, $\epsilon=10^{-3}$. Knowing the sign costs fourteen products in total. The same row tolerance must hold for every chamber.

**No positive-sign fourteen-space and negative-sign fourteen-space meeting the tolerance can have a common nonzero omitted direction.** In particular their intersection has dimension exactly twelve. This lower test allows arbitrary extra coefficient rows and ignores gain. The [actual products](sixty/broken_seeds.py) attain twelve common purchases with gain below 100 even when the last purchases also guard one or two losses. That makes twelve the latest possible disclosure under the fixed-installation tariff.

## An almost saturated squared norm budget

Suppose both signs admit such a common unit direction. Complete it separately to an orthonormal basis of the omitted two-space for each sign. Use the first basis position for the common direction throughout. For each output block $i=00,01,10,11$ write these two normals in the orthogonal coordinates of the [earlier calculation](campaign60_calibrations_localmetric.md#fresh-products-at-the-two-interior-probes) as
\[
  \ell(a_i E+b_i F_0+w_i J)/\sqrt2,\qquad
  \ell=\epsilon/(\sqrt2 t).
\]
Each letter here is a **two-vector**, one entry per basis position. The blocks are traceless because the ordinary product belongs to the old span. Orthonormality and the seven actual purchases imply
\[
 \sum_i(a_i a_i^T+b_i b_i^T+w_i w_i^T)=19.22 I_2,\quad
 b_{00}+b_{01}=b_{10}+b_{11},\quad
 a_{01}=w_{01}-b_{01},\quad a_{10}=b_{10}-w_{10}.
\]
Write $c=\sqrt3/2$, $\rho=\sqrt7/2$, $\delta=1-c$. Within one block use
\[
 u=2(w-cb)/t,\quad f=2(b-cw),\quad
 g=\rho b=\sqrt7(f+ctu),\quad w=2cf+2tu .
\]
For sign $\sigma$ set $z=u+\sigma a$, $e=u-\sigma a/2$. The three angles of the real panel give
\[
 \|z\|\le1,\qquad \|e\pm c f\|\le1.
\]
In particular $u=(z+2e)/3$, $\|u\|\le1$ and
\[
 c^2\|f\|^2\le1-\|e\|^2-2c|e\cdot f|.
 \tag{1}
\]
Dropping the common-normal condition would allow separate choices of the first entries for the two signs.

Let $S_i=\|b\|^2+\|w\|^2+\|a\|^2$. The following identity is used twice.
\[
 S_i=7\|f\|^2+16ct f\cdot u+7t^2\|u\|^2+\|a\|^2
     =\|g\|^2+\frac{ct}{\rho}g\cdot u+\frac{t^2}4\|u\|^2+\|a\|^2.
\]
In a diagonal block substitute (1) and $u=(z+2e)/3$ in the first expression. The negative term in $|e\cdot f|$ absorbs the cross term involving $e$. The constant is at most $28/3+16t/3+7t^2<9.35$. Completing the square in $-(28/3)\|e\|^2+(4/9)\|z-e\|^2$ gives
\[
 S_i\le9.35+7/15-(80/9)\|e+z/20\|^2 .
\]
For the off-diagonal blocks write $a=\pm2\delta(f-tu)$ and let $d=\pm\sigma$ with the corresponding sign. Then $(1+d\delta t)u=e+d\delta f$. Substituting it in the new cross term gives
\[
 K=7+4\delta^2,\quad
 C_d=K+\frac{(16c-8\delta^2)t d\delta}{1+d\delta t},\qquad
 S_i\le C_d/c^2+Kt^2-9.4\|e\|^2.
\]
Indeed $C_d/c^2>9.421$ and the remaining cross term in $e\cdot f$ is absorbed by (1).

The $d$ values are opposite, so $C_++C_-\le2K$. Write $D$ for the diagonal sites and $O$ for the other two. Since $\sum S_i=38.44$, the entire slack is below $0.052$. In particular
\[
 \frac{80}{9}\sum_D\|e+z/20\|^2+9.4\sum_O\|e\|^2<0.052.
 \tag{2}
\]

## What sharing the first direction forces

In the first coordinate, $e+z/20=(21u-9\sigma a)/20$. Average (2) over the two signs. The first coordinates of $u,a$ are unchanged. Only the squared terms remain. Hence
\[
 \sum_i a_{i1}^2<0.029,\qquad
 \sum_i u_{i1}^2<0.00554,\qquad
 \sum_O a_{i1}^2<0.02213.
\]
Since $a=\pm2\delta(g/\sqrt7-(1+c)t u)$ off diagonal, the common direction satisfies
\[
                          \sum_O g_{i1}^2<2.2. \tag{3}
\]

Fix just one sign now and form the $2\times2$ matrix $G=\sum_i g_i g_i^T$. The estimates used below are
\[
 9.19<\|g_i\|^2<9.348,\qquad
 19.19<G_{11}<19.221,\quad 17.539<G_{22}<18.202,\quad |G_{12}|<0.21.
 \tag{4}
\]
For the first upper bound apply (1) to $7\|f+ctu\|^2$ as before. For the lower bound every $S_i$ must be within $0.052$ of its own upper constant. On the diagonal, $\|e\|\le1/20+\sqrt{0.052\cdot9/80}$ gives $\|a\|^2<0.565$. Off diagonal $\|a\|\le2\delta(1/c+t)$ gives $\|a\|^2<0.097$. The remaining correction beside $\|a\|^2$ in $S_i-\|g\|^2$ is smaller than $0.0063$ in absolute value.

For the other estimates substitute $w=(c/\rho)g+t u/2$ into orthonormality. It yields
\[
 19.22I-G=\sum_i\left(a_i a_i^T+
   \frac{ct}{2\rho}(g_i u_i^T+u_i g_i^T)+\frac{t^2}4 u_i u_i^T\right).
\]
In entry 11 the terms after $a_i a_i^T$ together have magnitude below $0.001$ by Cauchy–Schwarz and $\sum g_{i1}^2<4\cdot9.348$. This proves the bounds on $G_{11}$, and the trace gives the bounds on $G_{22}$. In entry 12 use $\sum a_{i2}^2<2(0.565+0.097)$ and $\sum u_{i2}^2\le4$. These inequalities give (4).

## The old balance relation gives a contradiction

Put
\[
 d=(g_{00}+g_{11})/\sqrt2,\qquad o=(g_{01}+g_{10})/\sqrt2,\qquad
 r=(g_{00}-g_{11})/\sqrt2=(g_{10}-g_{01})/\sqrt2 .
\]
The last equality is the relation on the seven purchases. Then $G=dd^T+oo^T+2rr^T$. The differences of squared lengths in (4) yield $|d\cdot r|,|o\cdot r|<0.08$. Initially
\[
 \|r\|^2\le\sum_O g_{i1}^2+\sum_D g_{i2}^2
 <2(2.2)+2(9.348)-19.19<3.91.
\]
As the least eigenvalue of $G$ exceeds $17.3$, testing $r$ in $G-2rr^T$ improves this to
\[
 (17.3-2\cdot3.91)\|r\|^2 < 2(0.08)^2,\quad \|r\|^2<0.0014.
\]
Write $H=dd^T+oo^T$, $A=H_{11}-H_{22}$, $B=H_{12}$, $D'=\|d\|^2$ and $O'=\|o\|^2$. We now have
\[
 0.98<A<1.69,\quad |B|<0.212,\quad
 d_1^2>16.98,\quad d_2^2<1.71,\quad D'<18.696,\quad |D'-O'|<0.316 .
\]
For example $d_1^2=G_{11}-\sum_O g_{i1}^2-r_1^2$, and the bound on $d_2^2$ follows by summing the diagonal second coordinates. The two ways of evaluating $d^T(2H-\operatorname{tr}(H)I)d$ give
\[
 A(d_1^2-d_2^2)+4Bd_1d_2
   =D'(D'-O')+2(d\cdot o)^2 .
\]
The left side exceeds ten. The right side is below eight because $4(d\cdot o)^2\le A^2+4B^2$ by the discriminant of the Gram matrix. This contradiction proves the claim.

Finally, thirteen early products in a fourteen-product solution would have rank thirteen since the full solution must have rank at least fourteen. If both signs could use this prefix, the two completed fourteen-spaces would have a sum of dimension at most fifteen. Its annihilator would supply the forbidden common direction. With $e$ erasures at total price $14+e$, erase the last $e$ positions to obtain exactly the same obstruction. The conclusion concerns **when purchases can still be changed**. Both signs can always be used to select the decoder after their separate lists have been installed.
