# Integral recovery with the two signed families

[Results](campaign61_scroll.md) · [Graph](campaign61_scroll_graph.md) · [Period derivation](campaign61_scroll_period.md) · [Integral receipts](campaign61_orbit_lattice.md) · [Calendars](campaign61_scroll_calendar.md)

Let $\xi=e^{2\pi i/33}$, $E=\mathbb Q(\xi)$, $R=\mathbb Z[\xi]$. Use the marking of [the Pham calculation](campaign61_orbit_arithmetic.md). A rational input $v\in E$ specifies a rational cohomology class under (3) there. If it is given instead by the 33 integrals $e_j$ over $\tau_0^j S_{\rm Pham}$, with $\tau_0:x_0\mapsto \xi x_0$, take
\[
 v=\frac{1}{33\Psi}\sum_{j=0}^{32} e_j\xi^{-19j},\qquad \Psi=\prod_{i<5}(1-\xi^{-a_i}).
\]
Here the vector must already be in the twenty-character summand. Other characters can give the same one-axis readings outside it. Our geometric shifts are pullbacks by $\tau=\tau_0^7$, so the induced action in this marking is multiplication by $\xi$.

## Actual rational recipes

Take $\beta_\epsilon=[T_\epsilon]-891H_X^2$. The [absolute computation](../artifacts/campaign61/scroll_normal.json) gives their coordinates as the following ascending coefficient vectors, omitting trailing zeros.
\[
 \begin{aligned}
 33u_+&=(-2,2,1,-4,2,1,-2,4,-2,-5,4,0,-1,3,-4,-1,3),\\
 33u_-&=(0,-2,2,0,-2,-1,1,2,-1,1,-2,-2,3,2,-2,0,-1,0,2,-1).
 \end{aligned}
\]
Write $v/u_\epsilon=\sum_{j=0}^{19}m_j\xi^j$ by reduction modulo $\Phi_{33}$. A cycle for $v$ is
\[
 \sum_{j=0}^{19}m_j(\tau^j)^*\big(T_\epsilon-891H_X^2\big).
\]
Here $H_X^2$ may be represented by a fixed linear section. In particular with $v=1$ the first family needs just the integer coefficients
\[
 (-9,6,4,3,-10,8,4,-4,-10,5,2,-4,1,12,12,-3,0,6,4,-12).
\]
Both recipes and their full 33-position alternatives are [tested before and after the ambient correction](campaign61_scroll_calendar.md). The rational vector uses all twenty complex character lines.

## The arithmetic cost of one missing family

Let $\Delta=\Phi'_{33}(\xi)$. Every integral class in this rational summand has coordinate in $\Delta^{-1}R$. Indeed its integral Pham readings force $\mathrm{Tr}(\Psi v\xi^j)$ integral for every $j$. All $a_i$, $i<5$, are units mod 33 and $\Phi_{33}(1)=1$, so $\Psi$ is a unit. The trace dual of $R$ is $\Delta^{-1}R$. To see this, $\mathrm{Tr}(f(\xi)/\Delta)$ is the leading coefficient of $f$ in the basis through degree 19 by Lagrange interpolation. For monomial products this gives a pairing matrix with ones on the antidiagonal and zeros before it. This upper containment uses the existence of the integral test cycles alone, without requiring that they generate integrally. For their broader role see [Sertöz, Corollary 4.8](https://arxiv.org/pdf/1803.08068#page=18).

In the transfer-normalized intersection form, obtained by dividing the pairing on $X$ by $\delta=33^4$, the Gram row of either family is
\[
 g_j=\mathrm{Tr}(z\xi^j),\qquad z=-4\cdot33\, C^2\theta^3 T_1 T_{32}.
\]
This follows by summing the products of complementary coefficients and the [residue pairing](campaign61_scroll_period.md). The conjugacy of this expression for all twenty indices is also checked in the [normalization code](sixtyone/scroll_normal.py). The only nonzero entries are
\[
 g_0=4,\qquad g_{\pm1}=g_{\pm10}=1,\qquad g_{\pm11}=g_{\pm12}=-2 .
\]
For the mixed pairing of a plus translate $i$ and minus translate $j$ replace $z$ by $z\overline{(u_-/u_+)}$ and use exponent $i-j$. In particular unmarked self-pairings cannot distinguish these two stocks. Even their complete internal contact arrays agree.

Let $A_\epsilon$ be the 20 by 20 integer matrix whose column $j$ is the coefficient vector of $\Delta u_\epsilon\xi^j$. The [Smith calculations](sixtyone/scroll_lattice.py) give the following [exact factors](../artifacts/campaign61/scroll_lattice.json), with multiplicities in brackets.

| Object | Smith factors |
|---|---|
| One family $A_+$ or $A_-$ | $1^{[15]},3^{[5]}$ |
| Both families side by side | $1^{[20]}$ |
| Normalized pairing on one family | $1^{[10]},3^{[8]},33^{[2]}$ |
| Normalized pairing on their sum | $1^{[18]},11^{[2]}$ |

For the last calculation, if $G_0=(g_{i-j})_{0\le i,j<20}$, the form on the sum is $A_+^{-\mathsf T}G_0A_+^{-1}$. On $X$ multiply by $\delta$. The code verifies the second family and mixed entries against this change of coordinates too.

The upper containment is therefore attained **integrally by algebraic cycles**. For a prescribed integral vector solve $A_+m+A_-n=\Delta v$ in the power basis and use the two displayed families with these integer coefficients. Even a solution by integer elimination needs no denominator because the joint matrix has unit Smith factors. There is no further ambient obstruction here. On the cubic this also gives the whole lattice of integral primitive $(2,2)$ classes. Indeed their graph images are integral and in the target lattice just attained, and the graph is injective on the primitive space. Integral middle cohomology on both smooth hypersurfaces is torsion-free by Lefschetz in degree three on homology and the universal coefficient theorem.

As rival interventions, transposing gives the negative and cyclically permuting the five original coordinates by $x_i\mapsto x_{i+1}$ sends the marked coefficient to $\sigma_{16}u_+$ since $16a_i=a_{i+1}$ mod 33 and the orientation of a five-cycle is positive. Multiplication by $\sigma_{16}(u_+)/u_+$ is integral of determinant one. Neither intervention supplies the missing index $3^5$. Changing $CD$ does. The independent [array calculation](campaign61_orbit_lattice.md#one-cyclic-generator-from-two-scrolls) even gives the integral generator $u_+-\xi^{-2}u_-$ after a relative shift. It uses both original surface families. The predicted extra defect on the Fermat side failed. This saturation claim concerns the integral vectors lying inside this rational summand. Projections of the full integral cohomology may introduce further denominators.
