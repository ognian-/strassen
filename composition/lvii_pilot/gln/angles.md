# When an overlap reveals a missing angular frequency

[Rank and twists](global_twists.md) · [Integral and erasure costs](jumps.md) · [The same observer on the square spiral](square.md) · [Previous polygon signals](../../campaign56_layersignals.md) · [Exact and numerical checks](angles.py) · [Data](../../../artifacts/campaign57_pilot/gln_angles.json)

The Gaussian character gives a natural address on the circle. It is the *relative* phase used to separate two conjugate labels. Exact separation at all split primes still allows arbitrarily poor conditioning. The first loss of a coefficient is controlled by a circle return. The first overlap between such losses has its own measurement content. In particular a difference that vanishes on an entire Fourier mode can acquire a derivative jump that detects **every** mode.

## From the local polynomial to an angle

Write $T=\chi^2(\mathfrak p)=\exp(2\pi i x)$ with $x$ in turns. Here $\chi=\Xi_1$ in the [Gaussian angular character convention](https://arxiv.org/pdf/1705.07498#page=13). For the four paired twists, after subtracting known lower degrees, the coefficient matrix at degree $j$ is
\[
      \begin{pmatrix}1&1\\1&T^j\end{pmatrix}^{\otimes 2}.
\]
Its singular values before squaring by the tensor product are $\sqrt{2\pm2|\cos(\pi jx)|}$. Through degree $r$ the largest condition number of a linear stage is
\[
       \cot^2\!\left(\frac{\pi}{2}m_r(x)\right), \qquad
       m_r(x)=\min_{1\le j\le r}\|jx\|_{\mathbb R/\mathbb Z}.
\]
Here $r$ is **product** degree. These costs concern the individual linear stages. Errors in substituting previously recovered coefficients have a separate effect.

Let $F_r(x,h)=1_{m_r(x)\le h}$, $0<h<1/2$. This event is the union of the neighborhoods of every return with time at most $r$. Each reduced fraction $a/b$ contributes a radius $h/b$. Later visits to that same centre are redundant.

### Exact distribution

On consecutive fractions $a/b<c/d$ of the Farey sequence of order $r$,
\[
               m_r(x)=\min(bx-a,c-dx).
\]
Indeed $bc-ad=1$ and $b+d>r$. Starting with $0/1,1/1$ one inserts the mediant exactly when the sum of the denominators becomes allowed. This preserves the determinant. Every interior fraction has positive integral coefficients on the two endpoint columns, proving both the insertion rule and exhaustiveness. For a competing fraction outside the interval the coefficients have opposite weak signs, so its absolute error is at least the smaller endpoint error. The maximum in the gap is $1/(b+d)$ at the mediant.

Every ordered coprime pair $b,d\le r<b+d$ occurs once, by solving $bc-ad=1$ in the unit interval. Consequently
\[
   \Pr(m_r>h)=\sum_{\substack{1\le b,d\le r<b+d\\(b,d)=1}}
           \frac{[1-(b+d)h]_+}{bd}.                          \tag{1}
\]
This holds for uniform circle measure and gives the limiting fraction for Gaussian split primes ordered by norm by [Hecke's angular equidistribution](https://arxiv.org/pdf/1705.07498#page=2). Either choice of prime above a rational prime gives the same return length. Boundary angles have measure zero. There is no uniform bound on the stage condition number. Under the limiting angle law its moment of order $s\ge0$ is finite exactly for $s<1/2$, by the positive constant density at zero. This last assertion is about the limiting measure and makes no unbounded-moment convergence claim for the primes.

For $h=1/(2r-1)$ the replay uses one representative $a+bi$ with $0<b<a$ of every split rational prime up to one million. The inequalities in this table use floating-point angles. The program checks a separation margin from the tested thresholds and the count of underlying primes. The limiting predictions are rational.

| $r$ | Surviving among 39,175 | Observed fraction | Limit from (1) |
|---:|---:|---:|---:|
| 4 | 9,316 | 0.23780 | 0.23810 |
| 30 | 14,711 | 0.37552 | 0.37702 |
| 70 | 15,017 | 0.38333 | 0.38681 |

**An incidence criterion.** At $r=n-1$ the jump in the slope of (1) at $1/n$ is
\[
      J_n=2\sum_{\substack{1\le b<n\\(b,n)=1}}\frac1b\le 2H_{n-1}.
\]
Equality holds exactly for prime $n$. Geometrically it means that *every* ordered positive split of $n$ supplies a unimodular pair of neighboring layers at that stage. This is a geometric restatement of the coprimality criterion. Before adding the weights one knows the actual missing neighbor pairs and where the contacts occur. Summing over the possible common multiples of a primitive pair gives $2H_{n-1}=\sum_{d\mid n}J_{n/d}/d$ with $J_1=0$.

## What becomes visible at the first contact

Let $D_r=F_r-F_{r-1}$, the new angles lost at time $r\ge2$. For a function on turns use $\widehat f(m)=\int f(x)e^{-2\pi i m x}\,dx$. Write $c_r(m)$ for the sum of $e^{-2\pi i m a/r}$ over primitive positions $a$ modulo $r$. Before the first overlap, $0<h\le1/(2r-1)$, the new intervals are disjoint up to endpoints and
\[
              \widehat D_r(m)=c_r(m)\frac{\sin(2\pi m h/r)}{\pi m}. \tag{2}
\]
At $m=0$ use the limit. This gives the [earlier polygon measurement](../../campaign56_layersignals.md) times the transform of an interval. At $r=4$ all odd frequencies are absent.

Immediately after $h_*=1/(2r-1)$, until $h=1/(2r-2)$, the only losses to subtract from (2) are the interval
\[
          \big[(1-h)/(r-1),(1+h)/r\big]
\]
and its reflection. This follows by the two neighboring denominator pairs $(r,r-1),(r-1,r)$. The right derivative minus the left derivative of $\widehat D_r(m)$ at $h_*$ equals
\[
            -2\left(\frac1r+\frac1{r-1}\right)
                 \cos\!\left(\frac{4\pi m}{2r-1}\right).      \tag{3}
\]
It is nonzero at **every** integer frequency because the denominator is odd. Thus each mode invisible throughout (2) begins contributing immediately after the first collision. A concrete instance is $r=4,m=1$. The first new interval shrinks on its right, the reflected one on its left, and the coefficient is positive at $h=1/6$.

There are even single apertures inside that open regime at which *all* coefficients are nonzero. Choose $h$ there so $U=\exp(2\pi i h/[r(r-1)])$ is a Gaussian rational on the circle other than a Gaussian unit. These points are dense by rational parametrization. For any $m\ne0$, multiply the formula including the two subtractions by $2\pi i m$. The old terms and the right endpoints use powers $\pm(r-1)$ of $U^m$. The left endpoints use powers $\pm r$, each once with a root of unity as coefficient. A zero would imply a monic polynomial for $U^m$ over the cyclotomic integers, by clearing the negative powers and dividing by the leading unit. This would make $U^m$ a Gaussian integer of absolute value one, impossible. The mean is positive. One such exact observation as a function of rotation determines every finite measure by its Fourier coefficients. Its inverse is ill-conditioned at high frequency. The [jump itself](jumps.md) has a bounded inverse with an explicit finite formula.

## What this says about zeta frequencies

The angular index and the ordinate in a Mellin transform are distinct. Here there is a way to identify **which** $L$-function belongs to a given angular mode. For $\Re s>1$ let
\[
  Y(s,\phi)=\sum_{\mathfrak p}\sum_{l\ge1}
       \frac{\log N\mathfrak p}{(N\mathfrak p)^{ls}}\,
       D_r(lx_{\mathfrak p}-\phi,h),\qquad
       e^{2\pi i x_{\mathfrak p}}=\chi^2(\mathfrak p).
\]
Include all prime ideals of $\mathbb Q(i)$ and all their positive powers. By absolute convergence and the [Hecke Euler product](https://arxiv.org/pdf/1705.07498#page=13),
\[
   \int_{\mathbb T} Y(s,\phi)e^{2\pi i m\phi}\,d\phi
     =\widehat D_r(m)\left(-\frac{L'}{L}(s,\Xi_{2m})\right).      \tag{4}
\]
Alternatively use the jump and (3). No choice of a zero list is involved. At $m=0$ this is the Dedekind zeta function's logarithmic derivative. At $m\ne0$ it is an angular Hecke character. Under meromorphic continuation of the right side, a nonzero multiplier preserves the orders read as residues at zeros and poles, with the sign given by the logarithmic derivative. It gives no location theorem for the zeros.

For split primes only, at phase one the prime 2 contributes $\log 2/(2^s-1)$ and each inert rational prime $p$ contributes $2\log p/(p^{2s}-1)$ to the logarithmic derivative. Subtract these before interpreting it as a split sum. For just first powers, apply $\sum_{l\ge1}\mu(l)H_{lm}(ls)$ to the corrected logarithmic derivatives $H_m$, since the divisor sum of $\mu$ kills repeated visits. Equation (4) retains the angular addresses and multiplicities before an average can destroy them.

This gives a concrete test for the zeta and moving-centre work. A Gaussian prime **ideal norm** differs from the integer label at a square-spiral address. The [rank comparison on the square](square.md) measures the additional information one needs for those labels. The earlier failed [scaled wave forecasts](../../campaign57_waveinside.md) remain failures.
