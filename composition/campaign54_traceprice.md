# Campaign LIV · When neighboring projections are misleading

[Original domain comparison](campaign54_conductor.md#an-actual-comparison-with-the-rdic-domain) · [Calculation](fiftyfour/tracemeans.py) · [Measurements](../artifacts/campaign54/tracemeans.json) · [Addresses on a dyadic tree](campaign54_haar.md)

The mean derivative on a shrinking interval has a critical regularity. At exactly half a derivative the projection gap between consecutive dyadic intervals tends to zero, **yet the projections fail to converge in norm**. Compare instead lengths $t$ and $t^2$. The squared gap tends to $1/2$. This supplies a failure test for comparisons run only at neighboring precisions.

## A matched cost

Use $b=a'$ on $[0,1]$ with cosine coefficients $b_0,b_k$ in the basis $1,\sqrt2\cos(k\pi x)$. Give the derivative target the norm
$$
 \|b\|_\alpha^2=\sum_{k\ge0}(1+\pi^2k^2)^\alpha |b_k|^2,\qquad 0\le\alpha\le1 .
$$
Hold the input cost at $|a(0)|^2+\|a'\|_\alpha^2$, with $a$ reconstructed by integration. This is a declared interpolation of the targets in the [conductor test](campaign54_conductor.md#an-actual-comparison-with-the-rdic-domain). The endpoint norms are $L^2$ and the usual $H^1$ norm, by the sine series for the derivative. The mean condition $D_ta=0$ has derivative image exactly $\ker\mu_t$, where $\mu_t(b)=t^{-1}\int_0^t b(x)\,dx$. Integration proves onto this kernel. Let $P_t$ be its orthogonal projection in this *same* norm.

The functional has squared norm $C_\alpha(t,t)$, with
$$
 C_\alpha(s,t)=1+2\sum_{k\ge1}
 \frac{\operatorname{sinc}(\pi ks)\operatorname{sinc}(\pi kt)}
      {(1+\pi^2k^2)^\alpha},\qquad \operatorname{sinc}(x)=\sin(x)/x .
$$
The value at zero is by continuity for sinc. By working on the span of the two representing vectors one gets
$$
 \|P_s-P_t\|^2=1-\frac{C_\alpha(s,t)^2}{C_\alpha(s,s)C_\alpha(t,t)}.
$$
This is also the worst **squared** cost of correcting the derivative of a unit input satisfying the first condition to satisfy the second, with $a(0)$ unchanged. For example subtract its orthogonal component along the second functional and integrate.

### Below and above the threshold

For $\alpha<1/2$,
$$
 C_\alpha(t,t)\sim t^{2\alpha-1}\frac2\pi
 \int_0^\infty \operatorname{sinc}^2(x)x^{-2\alpha}\,dx .
$$
After multiplication by $t^{1-2\alpha}$ this is a Riemann sum. The two tails are bounded using $|\operatorname{sinc} x|\le\min(1,1/x)$. With $s=\rho t$, $0<\rho<1$, rescale the cross term the same way. The limiting squared gap is positive by strict Cauchy–Schwarz since the two sinc functions differ and agree at zero. At $\alpha=0$ the exact gap squared is $1-\rho$.

For $\alpha>1/2$, $\mu_0(b)=b(0)$ is bounded by the summable inverse weights. The exact leading order is
$$
 \|P_t-P_0\|^2\sim
 \frac{2t^{2\alpha-1}}{\pi C_\alpha(0,0)}
 \int_0^\infty (1-\operatorname{sinc}x)^2x^{-2\alpha}\,dx .
$$
Indeed the functional difference has this squared norm before dividing by $C_\alpha(0,0)$. At the lower end use $1-\operatorname{sinc}x=O(x^2)$. The inner product of that difference with the limit vector is $O(t^{2\alpha-1})$ by the same argument with one power. Its square is lower order. This also proves convergence in functional norm. At $\alpha=1$ integrate the Neumann Green kernel $\cosh(\min(x,y))\cosh(1-\max(x,y))/\sinh1$ of $1-\partial_x^2$. It has zero normal derivatives and derivative jump $-1$. For $s\le t$ the result is
$$
 C_1(s,t)=\frac{1-(\sinh s/s)\sinh(1-t)/\sinh1}{t}.
$$
The functional difference has squared norm asymptotic to $t/3$, matching the earlier triangular-kernel bound. The squared projection distance divided by $t$ tends to $\tanh(1)/3$.

### Half a derivative

For $0<s\le t$ the first $\lfloor1/t\rfloor$ terms give the harmonic sum up to bounded error. Use $1-\operatorname{sinc}(\pi kt)=O(k^2t^2)$ there. On the tail, using only the factor at $t$ already gives a uniform bound. Thus
$$
 C_{1/2}(s,t)=\frac2\pi\log(1/t)+O(1).
$$
The normalized functionals tend weakly to zero at and below the threshold since every fixed coefficient stays bounded while the norm diverges. Approximate any one input by its truncations. The kernel projections therefore converge strongly to the identity, while the distance from the identity is always one. In particular imposing $b(0)=0$ on smooth inputs does not give a closed condition at the threshold. Normalized finite cosine sums representing evaluation, divided by their value at zero, have trace one and norm tending to zero.

Putting $s=t^a$ with fixed $a>1$ gives squared gap tending to $1-1/a$. In contrast at $s=t/2$ the harmonic terms agree to bounded error. The functional difference itself has limiting squared norm
$$
 \frac2\pi\int_0^\infty\frac{(\operatorname{sinc}(x/2)-\operatorname{sinc}x)^2}{x}\,dx .
$$
The same Riemann sum estimate applies. The difference of squared norms is bounded, so the integral without $2/\pi$ is exactly the limit of $\log(1/t)\|P_{t/2}-P_t\|^2$. Its value is
$$
                    \frac94\log 3-3\log 2 .
$$
To verify, put $F(x)=(2\sin(x/2)-\sin x)^2$. Integrate $F/x^3$ twice by parts to get $\tfrac12\int F''/x$. The cosines at frequencies $1,2,1/2,3/2$ have coefficients $2,2,1/2,-9/2$. Use $\int_0^\infty(\cos ax-\cos bx)dx/x=\log(b/a)$ for positive $a,b$. One direct justification inserts $e^{-\epsilon x}$, differentiates in $b$, integrates back, then removes the cutoff using the uniform oscillatory tail bound from integration by parts.

## How many coefficients must be read?

Allow individual cosine coefficients, at unit price, for estimating the mean on the unit ball. The optimal linear answer keeps the selected coordinates of the representing vector. Opposite points in the unobserved part of the ball give the same lower bound for any estimator and for a deterministic adaptive reader along its all-zero path. At the critical exponent, to leave a fraction at most $\eta$ of the squared worst error, $0<\eta<1$, the least number satisfies
$$
                \log N=(1-\eta)\log(1/t)+O(1).
$$
Any $N$ coordinates capture at most $1+(2/\pi)\sum_{j\le N}1/j$. The initial segment attains this up to bounded error for $Nt\le1$. This proves both inequalities. The $L^2$ test needs order $1/t$ because each contribution is bounded and the tail of the sinc series can be cut at a fixed multiple of $1/t$. Above the threshold a fixed initial segment suffices for small $t$ by norm convergence.

| $t$ | Critical squared gap to $t/2$ | To $t^2$ | Initial readings for half the squared error |
| --- | ---: | ---: | ---: |
| $2^{-4}$ | 0.08330 | 0.35383 | 2 |
| $2^{-8}$ | 0.05248 | 0.42013 | 5 |
| $2^{-12}$ | 0.03829 | 0.44509 | 15 |
| $2^{-20}$ | 0.02485 | 0.46621 | 229 |
| $2^{-128}$ | 0.00433 | 0.49454 | Not enumerated |

[The numerical check](../artifacts/campaign54/tracemeans.json) splits off the $1/(\pi k)$ weights and evaluates their series via the real part of $\operatorname{Li}_3$ on the unit circle, by the defining absolutely convergent series and the product of sines. For the remaining weights the tail beyond $K$ is bounded by $1/(2\pi^3K^2)$ before rounding. Calculations use 206 decimal digits and $K=320$. These are numerical checks with a truncation bound. The asymptotic results follow from the estimates above. At the listed finite cutoffs through depth twenty the last retained frequency lies in the decreasing first half-lobe and beats the whole tail beyond the first zero. The [dyadic counterpart](campaign54_haar.md) makes the price exact on a finite tree and varies who knows the address.
