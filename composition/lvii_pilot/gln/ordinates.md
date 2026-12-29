# Prime powers in angles of a moving orbit, in any dimension above one

[Assessment](../../campaign57_gln.md) · [Cup formula](cup.md) · [Integer samples](covariance.md) · [Observation rule](ordinate_design.md) · [Program](ordinates.py) · [Results](../../../artifacts/campaign57_pilot/gln_ordinates.json)

**The leading small-scale distance is set by the density of zeros. The first angular correction between two separated increments detects a prime power.** The limit at the marked time is unchanged as the Hausdorff dimension varies through every real number above one. The profile on either side *does* change. At dimension two the real profile is exactly triangular. A signed imaginary part distinguishes the sides even there.

This construction uses the imaginary parts of **all** nontrivial zeta zeros, counting repetitions. The theorem on these ordinates is unconditional. The interpretation of the resulting space in the particular $H^1$ from `gln` uses the [additional clauses](cup.md). These are different routes to the metric. In particular discarding real parts prevents using this orbit alone to establish the [test for off-centre zeros](delays.md).

## The experiment

Choose $0<\beta<2$. On one complex coordinate per positive ordinate $\gamma$, including repetitions, let
\[
  (U(t)f)_\gamma=e^{i\gamma t}f_\gamma,\qquad
  W_\gamma=(1/4+\gamma^2)^{-(1+\beta)/4},\qquad
  v_\tau=(U(\tau)-1)W .
\]
Use the ordinary $\ell^2$ metric and the Hermitian product linear in the second variable. The zero count gives $W\in\ell^2$ precisely for positive smoothing order in this family. Write
\[
  I_\beta=\int_0^\infty(1-\cos y)y^{-1-\beta}\,dy,\quad
  F_\beta(s)=I_\beta^{-1}\int_0^\infty(1-\cos y)e^{isy} y^{-1-\beta}\,dy.
\]
Let $J(h)=\Lambda(n)/\sqrt n$ if $e^h=n$ is an integer greater than one and zero otherwise. For fixed $h>0$, bounded $s$ and $\tau\downarrow0$ we obtain
\[
 \|v_\tau\|^2\sim\frac{I_\beta}{\pi}\tau^\beta\log(1/\tau),\qquad
 \boxed{-\log(1/\tau)
 \frac{\langle v_\tau,U(h+s\tau)v_\tau\rangle}{\|v_\tau\|^2}
       \longrightarrow J(h)\,F_\beta(s).} \tag{1}
\]
At $s=0$ the real part reads just the cosine of the angle, multiplied by $-\log(1/\tau)$. In particular the unscaled angle tends to a right angle **also at a prime**. Retaining its rate matters. For an integer label $n>1$ a final multiplication by $\sqrt n/\log n$ gives $1$ at primes, $1/j$ at a power $p^j$, and zero away from prime powers. This is a characterization with infinite spectral data and a limit.

One can use only squared lengths. Put $W_2=(W-U(h)W)/2$ on the two-site primitive return layer. Then the exact identity
\[
     \frac{2\|(U(\tau)-1)W_2\|^2}{\|v_\tau\|^2}-1
       =-\frac{\Re\langle v_\tau,U(h)v_\tau\rangle}{\|v_\tau\|^2}
\]
makes the same limit accessible by a relative length. An overall normalization of the metric cancels. In the [integrated zeta model](covariance.md) at $\beta=1$ the left numerator before division is the difference of two measurements with a common logarithmic singularity. Their difference reveals the local jump.

### What changes with dimension?

Substitution of $ay$ for $y$ in the absolutely convergent integrals gives
\[
  \Re F_\beta(s)
  =\frac{|s+1|^\beta+|s-1|^\beta-2|s|^\beta}{2}.
\]
It is the normalized second difference of a real power. For $|s|>1$ it is negative below $\beta=1$, zero at one and positive above one. At $\beta=1$, $\Re F_1(s)=(1-|s|)_+$. The imaginary part is odd. For example $\Im F_1(1)=2\log 2/\pi$ by integrating $(\sin y-\sin(2y)/2)/y^2$ by parts, using exponential damping for the resulting cosine difference. Thus a real measurement can erase the side of a displacement.

The image of every nontrivial compact time interval has Hausdorff dimension exactly $2/\beta$. The first estimate in (1) gives a Hölder map for every exponent below $\beta/2$ and the matching lower separation by a positive constant times $|\Delta t|^{\beta/2}$ at small scales. Covering by intervals gives the upper bound. Pushing forward length on a small injective subinterval gives the lower bound. More precisely the gauge $(r^2/\log(1/r))^{1/\beta}$ applied to the chord length is asymptotic to $(2I_\beta/(\pi\beta))^{1/\beta}|\Delta t|$. There is no nonzero period, since a period would make every phase one, contradicting the nonzero-time estimate below. The entire orbit can still have approximate returns.

The [earlier RDIC construction](../../campaign56_octfold.md) varied the measured pieces, their trace dimension and their metric while retaining specified operations. Here the generator frequencies and translations remain fixed. A change of vector alone varies the orbit dimension, and measuring at a controlled displacement identifies the metric exponent. There is no inference from this dimension to the trace dimension of an octonionic bundle.

## Why (1) holds without an RH hypothesis

We use two classical inputs. The first is [Riemann–von Mangoldt counting](https://www2.math.uu.se/~ast10761/analtalt23/lecture_notes.pdf#page=191). The second is the [uniform Landau formula and the following unconditional density estimate](https://arxiv.org/pdf/0805.2745#page=4), also [Ford–Zaharescu, Lemmas 1 and 2](https://arxiv.org/pdf/math/0405459#page=7). For $u$ in a sufficiently small fixed neighborhood of $h>0$, write $S(T,u)=\sum_{0<\gamma\le T}e^{i\gamma u}$. Then
\[
 S(T,u)=-\frac{\Lambda(n)}{2\pi e^{u/2}}\int_0^T e^{iv(u-h)}\,dv
       +O_h(T/\log T)
 \quad\text{if }e^h=n\text{ is a prime power}.
 \tag{2}
\]
If $e^h$ is not a prime power the main term is omitted. The neighborhood can avoid the nearest prime powers in that case, so their oscillating main terms stay bounded. In (2) the change from $x^\rho$ to $x^{1/2+i\gamma}$ needs justification. Pairing zeros reflected about $1/2$ cancels linear errors. Selberg's density estimate bounds the remaining sum of squared real displacements by $O(T/\log T)$ by integrating its exponential tail. This is the unconditional step, with $x=e^u$ in a fixed compact subset of $(1,\infty)$.

Here are details about the two ends of the integral. They are important when $\beta\le1$. Write $w_\tau(v)=(1-\cos(\tau v))(1/4+v^2)^{-(1+\beta)/2}$ and set $u=h+s\tau$.

1. For $a\le \tau v\le b$, $0<a<b<\infty$, the rescaled cumulative sums $\tau S(y/\tau,u)$ converge uniformly to $-J(h)\int_0^y e^{isv}\,dv/(2\pi)$ by (2). Partial summation against the smooth rescaled weight gives the integral over $[a,b]$ of $-J(h)e^{isy}(1-\cos y)y^{-1-\beta}/(2\pi)$ after division by $\tau^\beta$.
2. On $1\le v\le a/\tau$, $a<1$, the weight and $v$ times its derivative are $O_\beta(\tau^2 v^{1-\beta})$. Partial summation using $S(v,u)=O_h(v)$ costs $O_{\beta,h}(\tau^\beta a^{2-\beta})$. Finitely many smaller ordinates contribute $O(\tau^2)$.
3. For $v>b/\tau$ combine the three sums at $u$ and $u\pm\tau$ **before** estimating the tail. This absorbs $1-\cos(\tau v)$ and leaves a decreasing weight. All three sums are $O_h(v)$ uniformly. The cost is $O_{\beta,h}(\tau^\beta b^{-\beta})$. Simply taking absolute values of the original tail would lose a logarithm.
4. For the self measurement the same argument uses $\tau N(y/\tau)/\log(1/\tau)\to y/(2\pi)$. At the two ends one can use the positive measure and $N(v)=O(v\log(2+v))$. The errors after normalization have limiting bounds $O_\beta(a^{2-\beta})$ and $O_\beta(b^{-\beta})$.

The overlap and squared norm each carry a factor of two. Taking $a$ down to zero and $b$ to infinity proves (1), uniformly for $s$ in bounded sets. With a cutoff $\gamma\le K/\tau$ at fixed $K$ take $b=K$ and omit the tail. Both integrals are then truncated at $K$. With a **fixed number of ordinates** the limit is different again, since every finite orbit is differentiable. These three experiments must be kept separate.

## Relation to the Hilbert space of the supplied model

In the common model at $\beta=1$ take the conjugate frequency vectors of [the energy calculation](covariance.md), counting multiplicity in the weights or using an orthonormal family. Orient the flow so they have phase $e^{i\gamma t}$. We get $B(t)=2\Re\langle W,U(t)W\rangle$. Therefore
\[
 \|v_\tau\|^2=C-B(\tau)
 =\tfrac12|\tau|\big(\log(1/|\tau|)+1-\gamma_E-\log(2\pi)\big)
      +O(\tau^2|\log|\tau||)
\]
by expanding the arithmetic expression before the first prime. For $a_j=c_m(j)/m$ and $W_m=\sum_{j=0}^{m-1}a_j U(jh)W$, put $r_d=\sum_{j=0}^{m-1-d}a_ja_{j+d}$. Pair the lags $d,-d$ in the squared norm. Their contribution is minus $r_d$ times the symmetric second difference at $dh$. Parseval gives $r_0=\varphi(m)/m$, hence
\[
  \|(U(\tau)-1)W_m\|^2
  =\frac{\varphi(m)}m(C-B(\tau))
     -|\tau|\sum_{d=1}^{m-1} r_d J(dh)+O_{m,h}(\tau^2).
\]
The two-site case has $r_1=-1/4$. Squaring a filtered vector brings in **both** orientations. The one-sided multiplier guarantee for [the full arithmetic test](delays.md) does not follow for that squared reading.

Finally, one full integration is sufficient but more smoothing than needed for a finite norm. Applying the future kernel $u^{\beta-1}e^{-u/2}/\Gamma(\beta)$ to a finite wave multiplies its coefficient by $(1/2-i\gamma)^{-\beta}$. In the [minimum norm product](covariance.md) this changes the summand per copy to $(1/4+\gamma^2)^{-(1+\beta)/2}$. The zero count gives the exact threshold $\beta>0$. The magnitudes give the vector above. For $\beta\ne1$ the phases in the second vector of the mixed cup generally differ. We have kept those phases out of the autocorrelation measurement.

## Finite heights

The [design](ordinate_design.md) fixes the integer window, smoothings, normalizations, table and controls before scoring. For $M$ ordinates use $K=4\pi$ and $\tau=K/\gamma_M$. In the table $S=1-\sum_{n=2}^{256}(\widehat J_n-J_n)^2/\sum_{n=2}^{256}J_n^2$. Perfect agreement is one and always returning zero scores zero. No parameters are fitted. The calibrated reading uses $-2\pi\sum w_\tau\cos(\gamma h)/(\tau^\beta I_\beta(K))$ with the truncated integral, so it avoids estimating the self measurement by its leading logarithm. All three columns on the left use Platt's data. The controls on the right use the same calibration at $\beta=1$ with their own final heights.

| $M$ | dimension 4 | dimension 2 | dimension 4/3 | mean density | adjacent midpoints |
|---:|---:|---:|---:|---:|---:|
| 32 | −0.459551 | −0.279386 | −0.018510 | −0.537682 | −0.617233 |
| 256 | 0.462242 | 0.377927 | 0.330600 | −1.001062 | −1.207465 |
| 1,024 | 0.876477 | 0.836492 | 0.705062 | −0.852448 | −1.551927 |
| 4,096 | 0.991694 | 0.980645 | 0.909911 | −1.024815 | −1.791869 |
| 16,384 | 0.999794 | 0.998220 | 0.972597 | −0.429988 | −1.452874 |
| 100,000 | 0.999998 | 0.999927 | 0.994452 | −0.065582 | unavailable |

The 32-mode result matters. Even a visually structured low-frequency wave can predict the wrong angular response. The adjacent midpoints miss badly here. Scoring only the local density also misses. At 100,000 the latter scores −0.017213, −0.065582 and −0.205814 in order of increasing $\beta$. A further midpoint needs ordinate 100,001. None of the controls establishes uniqueness of the input spectrum.

| $\beta$ at 100,000 | angle with leading log $S$ | calibrated RMSE on powers | calibrated RMSE elsewhere | worst absolute error | calibrated at $\log(3/2)$ |
|---:|---:|---:|---:|---:|---:|
| 1/2 | 0.980017 | 0.000179 | 0.000341 | 0.001083 | −0.000003 |
| 1 | 0.952302 | 0.001820 | 0.002071 | 0.002825 | −0.000101 |
| 3/2 | 0.851052 | 0.024485 | 0.013963 | 0.043721 | −0.002311 |

For $n=2,\beta=1$ the calibrated complex readings at offsets $s=-1/2$ and $1/2$ are $0.257307-0.265736i$ and $0.257307+0.265803i$. The central target is $0.490129$. At $s=1$ the measured real part is $0.012592$ and the truncated prediction is $0.012800$ to the shown precision. The limiting infinite-window real target there is zero. Across the four selected labels and seven offsets the largest complex errors against the **truncated** prediction are 0.000089, 0.002005 and 0.035277 rounded up to six decimals. Signed displacements retain orientation when the real profile nearly agrees.

To reproduce, supply the [LMFDB file](ordinate_design.md) as the sole positional argument to `python -m composition.lvii_pilot.gln.ordinates` with one BLAS thread. The code checks the full input digest and first 33 against the earlier register. I also compared its second column by index with the [first Odlyzko table](https://www-users.cse.umn.edu/~odlyzko/zeta_tables/zeros1.gz) from the [published list](https://www-users.cse.umn.edu/~odlyzko/zeta_tables/). The uncompressed file had SHA-256 `3436c916a7878261ac183fd7b9448c9a4736b8bbccf1356874a6ce1788541632`. In decimal arithmetic the maximum difference was $2.99311\cdot10^{-9}$ at index 42,358, within the stated precision. Direct quadrature after $y=x^2$ checks the independent Taylor integral evaluator. These are finite floating-point controls. The proof of (1) takes $h$ fixed and does not give a guarantee for a growing label window.
