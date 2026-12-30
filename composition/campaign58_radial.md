# What an encounter reveals about the Gamma clock

[Forecast](fiftyeight/radial.md) · [Geometry of Context](context/README.md) · [Code](fiftyeight/radial.py) · [Probabilities, costs and counts](../artifacts/campaign58/radial.json) · [Independent checks](../test_composition58_radial.py)

The radial receiver recovers the positive clock from the probability of hitting a centred ball. On the original clock it can do more. **The exact curve near radius one identifies the time, the ambient ball dimension and the number of successful exponential comparisons** in the family below. Near radius zero a second logarithm in the original curve predicts the acceptance probability for selection. At every interior radius, selecting once puts the hit probability strictly between those at the original time and at time two units later.

These exact conclusions concern probabilities. In the paid experiment a single named radius distinguished three specified laws at the recorded confidence, while seven radii gave substantially overlapping intervals for the reconstructed transform. Asking which law applies can be cheaper than reading back the latent variable.

## Inputs and source checks

We checked the original files in `/home/ogi-agent/poly_complex/poly_complex`. In `theory353-levy.md` §1 the determinant of the actual two-by-two multiplier is $2y^2(y^2+3t/4)$. Subtracting the zero-parameter log trace gives the exponent
\[
 \Psi(t)=\tfrac12\int_0^\infty e^{-y}\log(1+3t/(4y^2))\,dy
        =\int_0^\infty\log(1+t/\lambda)\rho(\lambda)\,d\lambda,\qquad
 \rho(\lambda)=\frac{\sqrt3}{8\sqrt\lambda}e^{-\sqrt{3\lambda}/2}.
\]
Thus $2\rho$ is the probability density of $\lambda=4Y^2/3$ for $Y$ unit exponential. Its mean is $\mu=8/3$. The *clock* $X_u$ with transform $L_u(t)=\exp(-u\Psi(t))$, $u>0$, has infinite mean, since $\Psi'(0+)=\infty$. The distinction is explicit in `theory357-gamma-observers.md` and `theory357-gamma-regularity.md`. The actual probability construction is in Theory 353. Positivity also follows from $L_u(\infty)=0$.

The original independent comparison at shape one in `theory363-main-integration.md` conditions on $E_1\le X_u$ with $E_1$ unit exponential. The density, literal moment strip and positive approximation subsequently recorded in `theory364-main-integration.md` resolve issues still listed as open in 363. In particular we use its stick construction and bound below, preserving the infinite mean. The later `theory365-main-integration.md` records logarithmic Mellin singularities and `theory377-synthesis-v1.md` distinguishes rounded sampling from the actual law. The local copies contain these reports, but lack the linked `campaign-code/theory363` proof directory. We derive the selection and inversion here. No claim is made about executing the historical native implementations.

The experimental extension allows $q\ge0$ independent such tests all to succeed on the **same** $X_u$. Write
\[
 w_q(x)=(1-e^{-x})^q,\quad
 Z_q=\mathbb E w_q(X_u),\quad
 L_{u,q}(t)=Z_q^{-1}\sum_{j=0}^q(-1)^j\binom qj L_u(t+j).
\]
Here $q$ is integral, $Z_0=1$, and the numerator at zero gives $Z_q$. Conditioning first on $X_u$ proves this exactly. The expected number of independent proposals for one accepted observation is $1/Z_q$. Testing all comparisons on a proposal costs $q$ further exponential readings, or fewer with early rejection.

## Exact and finite observations

For now let $X$ be any strictly positive, almost surely finite variable. With **fresh**, independent $E\sim\mathrm{Exp}(1)$ and $U$ uniform in the unit ball of $\mathbb R^m$, set $T=\sqrt{X/(X+E)}$, $Z=TU$, $H(r)=\Pr(\|Z\|\le r)$ and $F(r)=\Pr(T\le r)$. For $0<r<1$, put $t=r^{-2}-1$. The event $T\le r$ on the latent scale is $E\ge tX$, so $F(r)=L(t)$. The volume ratio inside the random ball gives
\[
 H(r)=F(r)+r^m\int_{(r,1]}z^{-m}\,dF(z)
 =r^m\left(1+m\int_r^1 F(z)z^{-m-1}dz\right),\qquad
 H(r)-\frac r m H'(r)=L(t).
\]
Integration by parts gives the second expression. It can be differentiated since $F$ is smooth at interior points. Every positive $t$ is reached. Laplace uniqueness recovers the probability law for known $m$. No moment at the origin was required. For each fixed $T$, the intersection volume of two balls is at most the smaller volume, attained at a common centre. Thus $H(r)$ is also the supremum among all translated balls of radius $r$. The same prior bound applies conditionally when the draw is still independent of the observer's information.

**What three paid radii buy.** Put $x=r^m$, $J(x)=H(r)$, $b=m/2$ and $0<h<\min(x,1-x)$. Since $J(x)=\mathbb E\min(1,x/T^m)$ is concave, left and right secants $s_-,s_+$ with step $h$ give
\[
                 J-xs_-\le F(r)\le J-xs_+.
\]
At deterministic error at most $e$ per reading, padding either side by $e(1+2x/h)$ suffices. Actual intervals can use the signs of the three coefficients. There is also a second-order certificate on the *same* observations. Put
\[
 K=J-\tfrac x2(s_-+s_+),\quad
 g=1-(x+h)^{1/b},\quad
 P=\frac{2+1/b}{b\,\mathrm e\,g},\quad Q=\frac4{b^2\mathrm e^2g^2},
 \qquad d=\frac{xh^2}{6(x-h)^3}.
\]
Then $K-dQ\le F(r)\le K+dP$. Add at most $e(1+x/h)$ per side for the reading errors.

To see this, at a nearby volume coordinate $y$ put $v=y^{-1/b}$ and $M_j=\mathbb E[X^j e^{-(v-1)X}]$. Differentiate $J-yJ'=L(v-1)$ twice. This gives
\[
 y^3J'''(y)= (2+1/b)vM_1/b - v^2M_2/b^2.
\]
The two nonnegative terms are bounded separately by $P,Q$ using the maxima of $z^j e^{-z}$. The central difference minus $J'$ integrates $J'''$ against a nonnegative kernel of mass $h^2/6$. This yields the stated signs and constants. Taking $h$ of order $e^{1/3}$ at a fixed interior point gives error $O(e^{2/3})$ from bounded probability errors. The constants deteriorate toward the endpoints. This is an upper guarantee, without an optimality claim.

**No exact finite replacement on the full law class.** For deterministic $X=z$ the kernel read by one question at radius $r$ is
\[
 k_r(z)=(1+t)^{-b}\left(1+b\int_0^t e^{-sz}(1+s)^{b-1}ds\right).
\]
As a function of $z$ it is the Laplace transform of an atom at zero and a bounded-interval density. No finite span with constants contains $e^{-t_* z}$ for $t_*>0$, by uniqueness of the signed representing measure and its missing atom at $t_*$. Take any reference law $\nu$ of full positive support, such as ordinary Gamma. In $L^2(\nu)$ project $e^{-t_* z}$ onto the finite span and take the residual $g$. It is bounded, nonzero by continuity and orthogonal to one. The two probability laws $(1\pm\epsilon g)\nu$ for sufficiently small $\epsilon>0$ have identical measured probabilities and differ in the desired transform by $2\epsilon\|g\|^2$. The same construction applies to the actual finite path of a deterministic adaptive probability receiver on $\nu$. For binary queries on fresh draws from a fixed finite menu, the entire transcript law also agrees. A direct marked question at $T\le r_*$ distinguishes the two in distribution. This obstruction leaves open exact finite identification in smaller parametric models.

## Ordinary control and a second critical logarithm

For ordinary Gamma of shape $v/2$ and rate one, $F(r)=r^v$ exactly and
\[
 H(r)=\frac{v r^m-m r^v}{v-m}\quad(v\ne m),\qquad
 H(r)=r^m(1+m\log(1/r))\quad(v=m).
\]
This is symmetric in $m,v$. For instance ordinary shape $3/2$ in dimension five and shape $5/2$ in dimension three have identical radial curves. The known dimension assumption has content. The panel first checks the three ordinary controls at $v=3,5,7$, including both deterministic three-reading bounds.

For the original law write $a=u/2$ and
\[
 C_u=(4/3)^a e^{-u\gamma}.
\]
Indeed $\mathbb E\log\lambda=\log(4/3)-2\gamma$. All positive moments of $\lambda$ are finite. Expand $\log(1+\lambda/t)$ to a fixed order in the integral. The next absolute moment bounds the integrated Taylor remainder because the derivatives decrease in magnitude on the positive half-line. Thus $L_u(t)=C_ut^{-a}(1-a\mu/t+O(t^{-2}))$ and the expansion continues to any fixed finite order.

Expand through order $q+1$ before taking the $q$th difference. With $(a)_q=a(a+1)\cdots(a+q-1)$, $A_q=C_u(a)_q/Z_q$ and $v=u+2q$, we get
\[
 L_{u,q}(t)= A_q t^{-v/2}\left[1-\frac{v}{2t}\left(\mu+\frac q2\right)+O(t^{-2})\right],
 \qquad
 F_{u,q}(r)=A_q r^v\left[1-\frac v2\left(\mu-1+\frac q2\right)r^2+O(r^4)\right].
\]
In fact the first surviving powers in $\sum_j(-1)^j\binom qj j^k$ at $k=q,q+1$ are $(-1)^q q!$ and that value times $q(q+1)/2$. The shift by two is exact at the level of powers. The correction separates even leading-amplitude-normalized transforms with equal $v$ and different $q$.

The integral for $H$ now gives
\[
 H_{u,q}(r)\sim
 \begin{cases}
 m A_q r^v/(m-v),&v<m,\\
 m A_q r^m\log(1/r),&v=m,\\
 \mathbb E[T^{-m}]\,r^m,&v>m.
 \end{cases}
\]
In the last regime monotone convergence applies to $H/r^m=\mathbb E\min(r^{-m},T^{-m})$. The support remains the full ball. A uniform concentration power of exactly $m$ fails at $v=m$, where every smaller positive exponent works. None of these probabilities alone fixes any spectral, Hausdorff or operator trace dimension.

At $m=u+2$ define $B_0=-\tfrac u2(\mu-1)C_u$. The two adjacent records are
\[
 H_{u,0}(r)=\tfrac m2 C_u r^u + mB_0 r^m\log(1/r)+K_0 r^m+O(r^{m+2}),
 \qquad
 H_{u,1}(r)=m A_1 r^m\log(1/r)+K_1 r^m+O(r^{m+2}).
\]
Hence the ratio of the first logarithmic coefficient to the second gives **$-(\mu-1)Z_1$**. With the leading coefficient removed, subtract the scaled values at $r,2r$ to cancel the constants. The archive evaluates this difference by an integral only over that annulus. At $u=3,m=5$ the inferred acceptances at $r=2^{-3},2^{-7},2^{-11}$ are $0.786863,\ 0.917217,\ 0.918098$ against $Z_1=0.91810169$. This is a geometric readback of a sampling cost. It is numerically sensitive since the original smaller term is extracted after subtracting the dominant power.

At time three the relative transform corrections multiplied by $t$ at $t=262144$ are $-3.99985,-7.91626,-6.66638$ in original, selected and time-five order, with respective limits $-4,-95/12,-20/3$. Both latter hit curves have the critical logarithm. Their amplitudes and next terms differ.


## A strict comparison at every radius

For every $u>0$ and $t>0$ we have
\[
                       L_{u+2}(t)<L_{u,1}(t)<L_u(t).
\]
The same strict order holds for $F$ and $H$ at each interior radius. The right inequality follows from opposite strict monotonicity of $1-e^{-x}$ and $e^{-tx}$ and nondegeneracy of the clock. For the other direction set $w=2\Psi(t)$, $J_t=2(\Psi(t+1)-\Psi(t))$. Then $0<J_t<J_0$ and
\[
 \frac{L_{u,1}(t)}{L_{u+2}(t)}
     =e^w\frac{1-e^{-aJ_t}}{1-e^{-aJ_0}}
     >\frac{e^w J_t}{J_0}.
\]
It suffices to show $e^w J_t>J_0$. The rational certificate in the archive gives $1.6<J_0<1.68$ and $C_2<0.423$.

* For $0<w\le1$, $J_t>J_0-w$. The minimum of $e^w(J_0-w)$ on $[0,1]$ is at an endpoint, and $\mathrm e(J_0-1)>J_0$.
* For $w\ge1$, $\mathbb E\log(\lambda+t)=\log C_2+w$. Apply Jensen to $\log(1+e^{-z})$ at $z=\log(\lambda+t)$. Then $J_t\ge\log(1+e^{-w}/C_2)$. The function $y\log(1+1/(cy))$ is increasing for $c,y>0$. Already $y=2.71,c=0.423$ gives more than $1.68$.

For the constants and the next inference, write $c=\sqrt3/2$, $z=ic\sqrt t$. The exact identity
\[
   \Psi(t)=\Re(\gamma+\log z+e^z E_1(z)),\qquad
   E_1(z)=-\gamma-\log z-\sum_{j\ge1}\frac{(-z)^j}{j\,j!}
\]
follows by integrating $\int_0^\infty e^{-y}\log(y+z)\,dy$ by parts for real positive $z$, then continuing into the right half-plane and taking the boundary value. The series follows by differentiating $E_1(z)=\int_z^\infty e^{-s}ds/s$ on the positive axis, with constant from $\int e^{-s}\log s\,ds=-\gamma$ over that axis. In particular with $z=ic$ the real formula is
\[
 (1-\cos c)(\gamma+\log c)
 -\cos c\sum_{k\ge1}\frac{(-1)^k c^{2k}}{2k(2k)!}
 +\sin c\left(\frac{\pi}{2}-\sum_{k\ge0}\frac{(-1)^kc^{2k+1}}{(2k+1)(2k+1)!}\right).
\]
The rational calculation bounds each alternating series by seven terms and the next remainder. It brackets $\gamma$ between $H_{1024}-\log(1024)-1/1024$ and $H_{1024}-\log(1024)$, uses Machin's identity for $\pi$, and the positive odd-power expansion of $\log((1+y)/(1-y))$ with geometric tail bounds. The stored outward bounds for $J_0$ are $1.66781252,1.66855623$. This comparison does not rely on plotted inequalities.

If the exponential that passed the selection test is **reused** in forming $T$, then $T\ge1/\sqrt2$ and its CDF is
\[
   [L_u(t)-L_u(1)]_+/Z_1.
\]
It is smaller than the fresh selected CDF everywhere in the interior. For $0<t<1$ the difference in favour of the fresh draw is $(L_u(1)-L_u(t+1))/Z_1>0$, and for $t\ge1$ the reused probability vanishes. Below the threshold the hit curve is a pure constant times $r^m$ and the critical logarithm disappears. A retained successful mark is already an intervention on what the receiver sees.

## Identifying the observer as well as the law

Suppose the observer knows this original family and the use of fresh draws, but none of $u,m,q$. Put $G(t)=H((1+t)^{-1/2})$. At $t\downarrow0$, expand the exact auxiliary integral to obtain
\[
 \Psi(t)=A\sqrt t+B t\log t+D t+O(t^{3/2}),\quad
 A=\pi c/2,\quad B=c^2/4,\quad D=c^2(\log c+\gamma-3/2)/2 .
\]
There is no $t^{3/2}\log t$ term in $\Psi$, since the logarithm multiplies $1-\cos(c\sqrt t)$. There **is** such a term in $e^{-u\Psi}$, of coefficient $u^2AB$. For $q>0$ all added terms in the numerator of $L_{u,q}$ are analytic at zero. Their linear coefficient is
\[
 D_q=\mathbb E[X_u(1-w_q(X_u))],
\]
finite since $1-w_q(x)\le q e^{-x}$. It increases strictly with $q$ starting at zero. The integral identity
\[
 1-G(t)=\frac{b}{(1+t)^b}\int_0^t(1-L_{u,q}(s))(1+s)^{b-1}ds
\]
gives the following coefficients of $1-G$, in order $t^{3/2},t^2\log t,t^2,t^{5/2}\log t$,
\[
 (c_1,c_2,c_3,c_4)=
 \frac b{Z_q}\left(\frac{2uA}{3},\ \frac{uB}{2},\
 \frac{uD}{2}-\frac{uB}{4}-\frac{u^2 A^2}{4}-\frac{D_q}{2},\
 -\frac{2u^2 A B}{5}\right).
\]
The remainder after these terms is $O(t^{5/2})$. Thus $u=-5c_4/(3Bc_1)$. Next $c_3/c_1$ determines $D_q$, and strict increase determines $q$. Finally $m=3c_1Z_q/(uA)$. This proves identifiability even after saturation of the power at small radius. The coefficient $c_2/c_1$ supplies an unused check of the source normalization.

**Resolution control.** The independent special-function generator uses $u=3,q=1,m=5$ and supplies five exact-model probabilities numerically at $t_j=2^{-k-2j}$, $0\le j<5$. Fit the displayed four terms and a nuisance $t^{5/2}$ term at high precision. Select the nearest $D_q$ among $q=0,1,2$.

| $k$ | Time estimate | Selected count estimate | Dimension estimate |
|---:|---:|---:|---:|
| 8 | 3.51883 | 0 | 4.64304 |
| 24 | 3.02236 | 0 | 5.40574 |
| 44 | 3.00006 | 1 | 4.99992 |

At the first two resolutions the selection estimate fails. At the third even the largest miss probability is only $1.01\cdot10^{-19}$ or less. More than $10^{19}$ independent trials at a single such radius would be needed for one expected miss at the smaller of these probabilities. Inferring the asymptotic coefficients by regression on exact-model numbers is distinct from identifying them through feasible numbers of binary questions. No statistical consistency at fixed precision is asserted.

## What the actual samples cost

Use $m=5$. The controls draw ordinary Gamma directly. For the original clock use the [forecast](fiftyeight/radial.md) and the Theory 364 positive approximation. With $G_0\sim\mathrm{Gamma}(a,1)$, $P_i=V_i\prod_{j<i}(1-V_j)$ from independent $V_i\sim\mathrm{Beta}(1,a)$ and independent $Y_i\sim\mathrm{Exp}(1)$, take
\[
 X^{(n)}=G_0\sum_{i=1}^nP_i\frac{3}{4Y_i^2}.
\]
The infinite limit has the required law. A direct verification uses the first stick. $G_0 B$ and $G_0(1-B)$ **need not** be independent for $B\sim\mathrm{Beta}(1,a)$ with $G_0$ of shape $a$. Instead add an independent unit exponential to obtain a total of shape $a+1$. The first-stick distributional identity for the limiting mean $M=\sum_iP_i 3/(4Y_i^2)$ and Beta–Gamma splitting give, for $f(t)=\mathbb E(1+tM)^{-a}$,
\[
 f(t)+\tfrac t a f'(t)
  =\mathbb E(1+tM)^{-a-1}
  = f(t)\, \mathbb E(1+3t/(4Y^2))^{-1}.
\]
The tail mean is an independent copy of $M$, so the right side factors. The resulting ODE with $f(0)=1$ gives $f(t)=L_u(t)$. Existence and the approximation bound follow by subadditivity at $0<p<1/2$ and a geometric sum of the stick moments,
\[
 \mathbb E|X_u-X^{(n)}|^p\le
 B_n=a\Gamma(p)(3/4)^p\Gamma(1-2p)\left(\frac a{a+p}\right)^n .
\]
Here $\mathbb E G_0^p=\Gamma(a+p)/\Gamma(a)$ and $\mathbb E V_i^p=\Gamma(1+p)\Gamma(1+a)/\Gamma(1+a+p)$. At $p=1/4$ this gives $3.36\cdot10^{-6}$ and $3.57\cdot10^{-6}$ as rounded-up errors for 96 sticks at three and 160 at five.

For either observation $F,H$ the absolute probability error is bounded by $t^pB_n$ since $|e^{-sx}-e^{-sy}|\le s^p|x-y|^p$ and the kernel for $H$ uses rates in $[0,t]$. Selection by one comparison adds a numerator error of at most $B_n$ and a normalization error at most $B_n$. Pad each selected probability by $(2+t^p)B_n/0.90$, since $Z_1-B_n>0.90$ at time three. Draw the new radial exponential only after acceptance. The selected run used **17,904 proposals for 16,384 accepted**. The ideal law costs $1/Z_1\simeq1.08920$ proposals per acceptance.

Each of six laws has 16,384 independent accepted trials. The 28 ball thresholds per law use the same draw within a trial. Four direct marks $T\le r$ are billed separately. This is 458,752 binary ball responses plus 65,536 extra marked responses per law if all are requested. For the fixed candidates $r=0.20,0.65,0.82,0.96$ and three spacings per candidate, take simultaneous 99 percent coverage across all six laws and 192 readings. Invert the binomial tail inequality $N\,D_{\rm KL}(\hat p\|p)\le\log(2\cdot192/0.01)$ and enlarge for truncation. No independence across thresholds is needed. The coverage allows subsequent spacing selection within the prespecified family. A second analysis uses the same counts, charging the same reads, with its own 99 percent union bound over 240 quantities. For each centre retain just its probability and the three interval masses between each pair among the three radii at each spacing. Subtraction is now counted as a single Bernoulli event on each trial. The two confidence families are reported separately.

| Law | Hits at 0.65 | Interval for $H(0.65)$ | Recovered $F$, first family | Recovered $F$, nested counts | Direct mark, first family |
|---|---:|---|---|---|---|
| Original 3 | 3,647 | 0.2079–0.2378 | 0.0076–0.1397 | 0.0137–0.0959 | 0.0502–0.0671 |
| Selected 3 | 3,065 | 0.1733–0.2014 | 0–0.1036 | 0–0.0627 | 0.0222–0.0341 |
| Original 5 | 2,485 | 0.1390–0.1649 | 0–0.0834 | 0–0.0456 | 0.0070–0.0144 |

At this radius, three disjoint *directly observed* hit intervals coexist with completely overlapping intervals for the inferred transform. At 0.82 the same three direct hit intervals separate. At 0.20 the fitted $F$ intervals reach zero despite actual positivity. At 0.96 the time-three width from marginal measurements reaches 0.3303, narrowing to about 0.1808 with the interval counts. On exact-model probabilities at 0.65 for time three the centred certificate has width 0.00355 at the smallest spacing, against 0.00503 from concavity. With sampled marginals the centred width there grows to 0.272. A narrower finite difference need not be the best use of purchased information. The reported intervals concern known sample groups. They give no guarantee of classifying a single unknown trial.

Theoretical bounds assume exact Bernoulli simulation of the finite approximation and outward interval endpoints. The saved pseudo-random experiment and quadratures use floating arithmetic. We checked probabilities independently by first conditioning on the volume coordinate and using a convergent expansion of the complex integral, against the main calculation in the original positive $Y$ variable. All recorded counts satisfy both respective interval checks. Numerical agreement does not certify floating-point rounding in an implementation of the historical sampling port.


## A uniform constant for the encounter experiment

The [conditional encounter argument](campaign58_encounters.md) requires a bound valid at **all** radii. For $q=0,1$, take $v=u+2q$. From $2\Psi(t)\ge\log t-\mathbb E\log\lambda$ and $2(\Psi(t+1)-\Psi(t))\le1/t$ we obtain
\[
 F_{u,q}(r)\le\min(1,A_q t^{-v/2})\le K r^v,\qquad
 K=(1+A_q^{2/v})^{v/2}.
\]
For $q=1$ use $1-e^{-x}\le x$ in the positive difference formula. The maximum of the bound divided by $r^v$ occurs at the intersection $r=(1+A_q^{2/v})^{-1/2}$. At $m=v$ this gives
\[
 H_{u,q}(r)\le r^m(1+mK\log(1/r))
 \le \left(1+\frac{mK}{\mathrm e\,\eta}\right)r^{m-\eta}\qquad(0<\eta<m).
\]
For $u=3,q=1,m=5,\eta=0.01$ the displayed constant is about 718.28. It could be sharpened. Conditioning on the history preserves this estimate when the relevant trial is fresh and independent. An adaptive proof must separately justify that hypothesis. For instance, once the latent radius $T$ is known the correct bound is $\min(1,(r/T)^m)$, and the coefficient $T^{-m}$ has infinite expectation in the critical case.

## What are the new deep connections between the recurring lines that the past campaigns revealed?

**Counting a marked bit and learning that at least one exists.** The [Walsh calculation](retrospective/dimension.md#one-operation-in-three-forms) uses $K\mid X\sim\mathrm{Poisson}(X/h)$. Marking an occurrence and deleting one selected bit weights the mixing law by $X/\mathbb E X$. On rate-one Gamma mixing, shape $a=d/2$, this proves the exact shift $-e^{ht}\partial_t H_{d,h}=(d/2)H_{d+2,h}$ for the Walsh trace. Keeping just $K\ge1$ changes the weight to $1-e^{-X/h}$ before normalization. At $h=1$ this gives precisely the geometric selection experiment even on the original clock.

With ordinary Gamma the second operation gives the transform
\[
 \frac{(1+t)^{-a}-(2+t)^{-a}}{1-2^{-a}},
\]
strictly between those at shapes $a+1$ and $a$ for every $t>0$. Indeed the weight is increasing relative to the original law and its ratio to the occurrence weight is strictly decreasing. The relative correction at large $t$ is $-3(a+1)/(2t)$ compared with $-(a+1)/t$ for the true shift. This explains why the shared power increment alone cannot justify a shift equation.

There is an exact way to distinguish the clocks by changing the physical question. At $h\to\infty$ the positive-count conditioning on ordinary Gamma converges in total variation to the occurrence law by $h(1-e^{-X/h})\le X$ and dominated convergence. The original infinite-mean law has no normalized occurrence bias. Its threshold acceptance is $1-L_u(1/h)\sim uA/\sqrt h$. For every fixed $M$, conditional probability of $X\le M$ is at most $M/[h(1-L_u(1/h))]\to0$. Thus the selected $T$ tends to one in probability and the hit curve tends to the **uniform ball** $r^m$ at fixed $r$. The selection is now rare and the radial observation loses its clock dependence in the limit. Neither limit can be obtained by silently taking the usual fine Walsh mesh $h\downarrow0$.

**Two prospective transfers.** At fixed proposal budget, vary $h$ in the Walsh receiver, retain the rejection count, and test the predicted two limits against fresh radial probes at the same midrange radii. In the reverse direction, collect annular probabilities at the original and selected clocks to reconstruct the acceptance cost without the count. Use the actual rejection ledger as a control and require intervals for the inferred cost before using it for a decision. A separate [encounter test](campaign58_encounters.md) can vary the disclosure time of the successful test and hold the one-trial marginals fixed. The all-radius comparison and the loss of the logarithm on reusing an exponential give controls for detecting changes in the marginal law before attributing an effect to adaptive search.

## Research omissions and constraints

### Policy restrictions

None affected this investigation.

### Interrupted investigations

The two recorded repetitions and both independent test runs completed. No incomplete simulation is counted as a result.

### Mathematical obstacles

The finite menu obstruction applies to unrestricted positive laws. Within the original parametric family the upper endpoint proof needs exact limiting coefficients. We have no optimal finite menu, stable inverse near the endpoints, or sharp sample complexity. The uniform constant need not be best possible. The hidden one-trial inequality alone does not control reuse of a shared radius or the full adaptive search cost.

### Technical limitations

The linked Theory 363 proof directory was absent in the local copy. We checked the surviving source reports and gave direct proofs. The six simulated laws use one fixed pseudorandom experiment, replayed for reproducibility. Binomial coverage and truncation padding concern ideal independent trials and exact finite approximation probabilities. Finite-bit sampling and quadrature rounding were not certified. The high-precision endpoint example requires far more resolution than the random trial count supplies. Computation used a paced single core.

### Scope deviations

The observer extension includes repeated independent comparisons on the same latent variable, the second logarithm, the all-time comparison and unknown-parameter identification. The nested-count analysis was added after the original count experiment, with a separate simultaneous coverage statement. The two repetitions reuse the same seed. The conditional search analysis and audit of the optimization paper are separate investigations.
