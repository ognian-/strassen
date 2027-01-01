# The moving Kummer cut gives the entire inhomogeneous equation

[Support and transport](campaign61_collapse.md) · [Overlap application](campaign61_collapse_glue.md) · [Symbolic verification](sixtyone/collapse_kummer.py) · [Ledger](../artifacts/campaign61/collapse.json)

**The full moving-boundary calculation agrees with the prescribed finite part, including its regular terms.** This was not a safe conclusion from the divergent fixed-chart integral alone. The raw holomorphic measurement can also be separated from **every integral closed period** at specified parameters. The normalization, proof and limits follow.

## The native chain

Use the fixed cuts and orientations of [Theory 327](file:///home/ogi-agent/poly_complex/poly_complex/theory327-hodge.md) and the resolved Kummer family $S_a=\operatorname{Km}(E_a\times E_a)$ of [Theory 328](file:///home/ogi-agent/poly_complex/poly_complex/theory328-hodge.md), with
$$
 E_a:\quad w^2=x(x-1)(x-a),\qquad \delta=a+1,\quad
 0<|\delta|<1/8,\quad \Im a>0.
$$
This chapter alone uses $a$ as the elliptic parameter and $m$ as the literal multiplier of the historical cycle. The marked path for $-1\le t\le1$ has
$$
 x=x_1=\frac{a t^2+1}{t^2+a},\quad x_2=1/x,\quad
 z=-it(a^2-1)/(t^2+a),\quad w_2=(x-1)z/(x w_1).
$$
Keep the product relation and take $w_1$ even. Set $p\,dt=dx_1/w_1$, $q\,dt=dx_2/w_2$ and $U,V$ their primitives starting at $-1$. Direct substitution gives
$$
 \boxed{p=tR,\qquad q=iR,\qquad
 R^2=\frac{4(a+1)}{(1-t^2)(a+t^2)(1+a t^2)}.}
$$
In particular the apparent pole at $t=0$ in the second path cancels. Reversing both square roots preserves the following reading.

The first primitive returns to zero and the second to the closed marked period $\lambda_2$. With orientation $dt\wedge dr$ the strip in Abel coordinates
$$
 (1-r)(U,V)+r(0,(1+t)\lambda_2/2)
$$
has boundary the original path minus the comparison loop. Retain the moving endpoint period. Its comparison loop projects to a backtracking path on the rational Kummer branch curve because inversion at the marked torsion point identifies opposite parameters. Cap there. At exceptional attachments keep the marked tangent directions and use the resolved collars and exceptional caps of Theory 328 §2. Equivalently perturb the interior away from the finite quotient points relative to the boundary, excise the finitely many remaining end collars and close the resulting boundary differences in the exceptional projective lines. The form is smooth on the resolution, the path is smooth in $t=-\cos\theta$, and the shrinking collar integrals tend to zero. The exceptional and rational caps have zero holomorphic integral. This is an ambient membrane. A contraction of the entire torus forgetting $\lambda_2$ would not be single valued.

The normalized holomorphic two-form pulls back to $dU\wedge dV$. On the strip $U\,dV$ gives the raw representative
$$
 I(a)=B(p,q),\qquad B(f,g)=\int_{-1<t<v<1} f(t)g(v)\,dt\,dv .
$$
The marked higher cycle in [Theories 323](file:///home/ogi-agent/poly_complex/poly_complex/theory323-hodge.md) and [326](file:///home/ogi-agent/poly_complex/poly_complex/theory326-hodge.md) is in codimension two and level one. Its two curve functions have cancelling divisors on the smooth receiver, with specialization boundary $m\beta$. In their negative-real cut convention the two curve-log contributions evaluated on the holomorphic two-form vanish by dimension. The resulting **raw** test is $-mI$ modulo the integral periods, as in Theory 328 §3. For the source frameworks see [Kerr, Lewis and Müller-Stach](https://arxiv.org/abs/math/0409116) and [Asakura's Kummer setting](https://arxiv.org/pdf/1402.0074#page=8). Our calculation uses that specific period-normalized scalar. It does not equate every complex current or the real regulator with it.

## Moving both factors kills the cut pole

Use primes for $\partial_a$ at fixed path parameter $t$. Write $r=a(1-a)$, $u=1/(4r)$, $v=(2a-1)/r$ and
$$
 L_3=r^2\partial_a^3+3r(1-2a)\partial_a^2
       +(1-7a+7a^2)\partial_a+a-\tfrac12 .
$$
This is the symmetric square of the homogeneous equation $y''=uy+vy'$. It kills all the closed periods here by the two elliptic factors. The [fixed cut pole in Theory 329](file:///home/ogi-agent/poly_complex/poly_complex/theory329-hodge.md) prevents ordinary integration of that meromorphic surface primitive. Instead differentiate **the moving path expression**. On compact subsets of the indicated sector all the parameter derivatives used below are dominated by a constant times $(1-t^2)^{-1/2}$.

Put $b=t^2$, $D=(a+b)(1+ab)$, $K=(1-b)/(4a\delta^2D)$. The exact corrections are
$$
 \begin{aligned}
 P &= RK\big[(a^2+3a+1)b^2+2(a^2+a+1)b+a\big],\\
 Q &= itRK\big[ab^2+2(a^2+a+1)b+(a^2+3a+1)\big].
 \end{aligned}
$$
They vanish at both ends. Differentiating the rational identity for $R^2$ gives
$$
 p''-up-vp'=\partial_t P,\qquad q''-uq-vq'=\partial_t Q.
$$
For example division by $R$ turns the first right side into $\partial_t(P/R)+(P/R)\partial_t\log R$. The [checker](sixtyone/collapse_kummer.py) cancels both polynomial numerators independently.

With $J=B(p',q')$, $H=\int_{-1}^1(Pq-pQ)\,dt$ the two integrations by parts give
$$
 \begin{aligned}
 I'' &= 2uI+vI'+2J+H,\\
 J' &= uI'+2vJ+\int_{-1}^1(Pq'-p'Q)\,dt .
 \end{aligned}
$$
The sign of the second endpoint term follows from integrating the second slot from $t$ to 1. Dropping the moving first factor would lose $Pq$, and omitting the transported second factor would lose $-pQ$. Substitution gives
$$
 L_3 I=r^2\left[H'-2vH+2\int(Pq'-p'Q)\,dt\right].
$$
Now $Pq-pQ=i h$, $h=(1-t^2)/(a\delta D)$. Since $p$ and $q$ have the same logarithmic parameter derivative $\ell=R'/R$,
$$
 r^2\left(\partial_a h+2(\ell-v)h\right)
 =\partial_t\left[
 \frac{a-1}{a+1}\left(\frac{t}{a+t^2}+\frac{t}{1+at^2}\right)
 \right].
$$
The two endpoints therefore give
$$
 \boxed{L_3 I=\frac{4i(a-1)}{(a+1)^2}.}
$$
At $a=-1+i/16$ the value is $64+2048i$. It equals the **entire** [Theory 330 finite part](file:///home/ogi-agent/poly_complex/poly_complex/theory330-hodge.md) as a rational function. This comparison licenses that particular value on the marked cut, with the matched subtraction constants. The unsubtracted even fourth-order pole still diverges. Independent constants on the two sides would change the proposed answer. The calculation bypasses any need to smooth the fixed ambient primitive by a scalar exact form.

## Period normalization and an effective regular part

Keep the flat elliptic basis of [Theory 325 §3](file:///home/ogi-agent/poly_complex/poly_complex/theory325-hodge.md). With $d\mu=dx/\sqrt{x(1-x)}$,
$$
 A=2\int_0^1\frac{d\mu}{\sqrt{1-ax}},\qquad
 C=2\int_0^1\frac{d\mu}{\sqrt{x-a}},\qquad B_{\rm ell}=iC,\qquad Z=C^2-A^2 .
$$
Both square roots are positive at $a=-1$. The first two doubled intervals give an integral homology basis with intersection one. The sign of $Z$ is that of the positive graph minus the negative graph with the degree-two Kummer quotient. In particular $L_3Z=0$.

The previously bounded constant $\kappa=Z'(-1)$ has the exact value $4\pi$. Indeed let $d\omega=dx/\sqrt{x(1-x^2)}$, $J_0=\int d\omega$ and $d_1=\int (1-x)/(1+x)\,d\omega$. The substitution $x\mapsto(1-x)/(1+x)$ preserves the positive measure, so $d_1=\int x\,d\omega$. Thus $J_0=\tfrac12\mathrm B(1/4,1/2)$ and $d_1=\tfrac12\mathrm B(3/4,1/2)$ with product $\pi$ by the gamma recurrence. Direct differentiation gives $\kappa=4J_0d_1$. Also $Z''(-1)=2\kappa$ by expanding the first two binomial coefficients. In detail the coefficient of $\delta^2$ in $C-A$ is $3d_1/4$, while $C+A=4J_0+J_0\delta+O(\delta^2)$.

Put $P_0=-Z/(2\pi i)=2i(\delta+\delta^2)+O(\delta^3)$. Applying $L_3$ to $P_0\log\delta$ gives no logarithm, since $P_0$ is homogeneous. The negative powers are exactly $-8i/\delta^2+4i/\delta$, agreeing with the new forcing. The leading coefficient of $L_3$ is nonzero throughout $|\delta|<1$. The ordinary inhomogeneous initial value theorem applied to $h_0=I-P_0\log\delta$ therefore gives a single holomorphic extension across zero, determined by the actual strip at any interior point. In this gauge
$$
 -m I=\frac{mZ}{2\pi i}\log\delta-m h_0 .
$$
In particular its jump is $mZ$. This checks the sign and scale of the predicted scalar logarithm. A closed-period change may still alter the regular term. We do not identify an unrecorded representative of the full extension class with this one.

Here is an explicit, deliberately loose numerical bound for this branch. Take $a_*=-(1-i/32)/(1+i/32)$, $d=|1+a_*|=2/\sqrt{1025}$, with the upper logarithm. At $a_*$ each factor $a+t^2$, $1+at^2$ has squared modulus $(1-t^2)^2+d^2t^2\ge d^2(1-d^2/4)$. On the disk of radius $d/4$ about it both moduli exceed $d/2$. Consequently $|I|\le10\pi^2/d$ there by the triangular integral and $|\log\delta|<8$. On $|\delta|\le1/2$ the elliptic formulas give $|Z|\le16\pi^2$, so $|P_0|<32$. Cauchy's estimate at $a_*$ bounds the first three entries $(h_0,h_0',h_0'')$ in max norm by $2^{25}$, using $d>1/17$.

On $|\delta|=1/4$, the coefficients of $L_3$ in descending order have bounds $9,36,22,2$, and the reciprocal leading coefficient is less than one. In $L_3(P_0\log\delta)$ only the differentiated-log terms survive. Use $|P_0'|\le128$, $|P_0''|\le1024$ by Cauchy. The regular forcing has bound $2^{21}$ there, hence in the whole disk. The first-order system has matrix norm at most 60 in max norm. Integrating on straight paths of length at most $5/16$ and using Gronwall gives
$$
 \sup_{|\delta|\le1/4}|h_0|\le10^{17}.
$$
The Taylor remainder after order $n$ on the open quarter disk is thus at most $10^{17}(4|\delta|)^{n+1}/(1-4|\delta|)$. These constants apply to the stated raw representative, with no division by a period chosen by numerical fitting.
## Separating integral periods at a named point

We can now test a receiver that is harder than nonvanishing of the raw number. Compare to the whole **integral** period group on the smooth Kummer surface. Take $a=-e^{-i\theta}$, $\theta>0$, $d=|1+a|<1/8$ and $\rho=e^{-i\theta/2}=\sqrt{-a}$. Conjugation of the period integrals gives $\overline A=\rho C$. Put
$$
 U+iV=\rho A^2,\qquad L=|A|^2=\rho AC.
$$
Since $1+e^{-i\theta}x$ has argument between $-\theta/2$ and zero, $-\theta/2<\arg(\rho A^2)<0$. Thus $U>0$ and $-L<V<0$. Transfer a closed integral two-cycle by pullback of its Poincaré dual to the blown-up product, using the degree-two quotient. Pairing with the holomorphic form there yields twice its period downstairs. Exceptional and factor classes have zero such periods. Integral Künneth on the product therefore implies that every closed Kummer period $w$ satisfies
$$
 \operatorname{Re}(\rho w)\ \in\ (U/2)\mathbb Z .
$$
This projection remains discrete even when the full complex period group need not be.

On this arc $R$ is a common phase and scale times the positive even density
$$
 H_d(t)=\frac{1}{\sqrt{1-t^2}\sqrt{(1-t^2)^2+d^2t^2}},\qquad R=2\sqrt{\delta/a}\,H_d .
$$
Let $M=\int_0^1 H_d(t)\,dt$. Normalize the density on $[-1,1]$ to mass one and take independent samples $T,T'$. Reflection $(t,v)\mapsto(-v,-t)$ in the triangle of integration gives
$$
 I=-\frac{i}{4}\int\!\!\int |v-t| R(v)R(t)\,dt\,dv
   =\frac{i\lambda_2^2}{4}\,K_d,\qquad
 K_d=\mathbb E|T-T'|=\mathbb E\max(|T|,|T'|).
$$
The second equality in the definition of $K_d$ follows by averaging the two relative signs. Thus $0<K_d<1$. This turns the same two-reading statistic as in [the earlier Green study](campaign59_spiralgreen.md) into a period comparison, with the density determined by the actual moving path.

To identify the marked period, $\lambda_2^2=-16(\delta/a)M^2$. Scaling $u=(1-t^2)/d$ gives
$$
 \lim_{d\downarrow0}\sqrt d\,M
 =\frac12\int_0^\infty \frac{du}{\sqrt u\sqrt{1+u^2}}
 =\tfrac14\mathrm B(1/4,1/4).
$$
For domination use $t\ge1/2$ where the scaled integrand is bounded by a constant times the limiting integrand. The other half contributes $O(\sqrt d)$. Since $\delta/a\sim-id$ and $\mathrm B(1/4,1/4)=\sqrt2\,\mathrm B(1/4,1/2)$ by gamma reflection,
$\lambda_2^2\to2iA(-1)^2$. The period is the integral of a continuously marked closed elliptic loop. In the flat basis $(A,iC)$ its two integer coefficients are constant on the arc. At the endpoint $(n+ik)^2=2i$ forces $(n,k)=\pm(1,1)$. Therefore $\lambda_2^2=(A+iC)^2$ all along it. We have proved
$$
 -U/2<\rho I=-(L+V)K_d/2<0 ,
$$
since $0<L+V<U$. In particular $I$ is outside the entire integral Kummer period group for **every** such $a$, for example at the specified rational complex $a_*$. The expression is real after the marked projection. The regular value at the center in our strip gauge is $h_0(0)=-A(-1)^2/2$, using the following limit.

The comparison tolerates finite precision in the calibrated projection. At $a_*$, $1/17<d<1/16$ gives $1\le H_d(t)$ and $M\le\pi/d<54$, using the common factor lower bound $d/2$ in the denominator. The probabilities of $|T|\le1/2$ and $|T|\ge1/2$ both exceed $1/108$. Hence $K_d>1/216$ and $1-K_d>1/(2\cdot108^2)$, by the events that the first draw is large or that both are small. Also $(L+V)/U>1-d$. The normalized observation $2\operatorname{Re}(\rho I)/U$ therefore has distance greater than $1/25000$ from every integer. Even closed-period and membrane readings each corrupted by less than $1/50000$ in these units cannot be confused. This assumes the frame and $U$ are known.

For each fixed nonzero integer $m$ the multiple also avoids that group at $0<d\le2^{-12}/m^2$. Indeed
$$
 1-K_d=\int_0^1\left(\frac{\int_0^{1-u}H_d(t)\,dt}{M}\right)^2du
 \le d+10d\log(1/d).
$$
On $[1-d,1]$ the integrand in $M$ is bounded below by $1/(\sqrt{10}\,d\sqrt{1-t})$, in particular $M\ge1/\sqrt{10d}$. For $u\ge d$ the numerator is at most $(1-u)/\sqrt{u(2-u)}\le u^{-1/2}$ by replacing $H_d$ by $H_0$. Also $(L+V)/U\ge1-\tan(\theta/2)>1-d$. Thus
$$
 0<1-\frac{(L+V)K_d}{U}<2d+10d\log(1/d)<1/|m|.
$$
The last inequality follows by substitution at the upper endpoint and monotonicity in $d$. Multiplication by $|m|$ puts the normalized absolute value strictly between consecutive integers. For a fully specified example at each $m$ take the same rational parametrization as $a_*$ replacing $1/32$ by $1/(16384m^2)$.

This establishes nonzero classes in the **integral holomorphic period test** with the inherited cycle convention, at explicit smooth parameters. A rational span of periods can have a dense real projection. No fixed-parameter non-torsion or nonzero real projection of the Deligne regulator follows. For an independent variable-parameter check, the nonzero inhomogeneous equation excludes equality to any fixed rational period combination on an open set. The zero sets of these countably many analytic differences are discrete individually. This last assertion concerns very general parameters and must not be used as a certificate at a prescribed one.
