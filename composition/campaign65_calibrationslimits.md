# LXV · An all-order obstruction to the irrational second branch

[Forecast](campaign65_calibrations.md) · [Independent names and the three readings](campaign61_calibrationschart.md#a-bounded-second-input) · [Comparison through the first correction](campaign64_calibrationslimits.md#the-missing-cubic-reading-is-one-order-later) · [Other recovery comparison](campaign65_calibrationsreads.md) · [Monomial and denominator checks](../test_composition65_calibrations.py)

**On the independent polynomial graph, the irrational second branch is impossible at both the cubic and quartic balances.** More precisely use the formal polynomial readings $J,Q,R$ of degrees at most $5,4,10$, the zero restriction $J'_5=0$ and nonzero initial slope $A$. Assume $J_5(a,e,0)$ has order zero or one in $e$. Then $R'_{10}$ must be a square over algebraically closed constants. By the [second-branch comparison](campaign61_calibrationschart.md), this forces rational $T$ in the second limit. This argument leaves the square alternative, higher orders of vanishing, zero initial slope and other fifth slices open.

We first show that the extra fast branch cannot intervene in the cubic argument. Then we give an [all-order proof](#two-functions-whose-coefficients-cannot-depend-on-direction) for the remaining balances. Both use the physical graph of the two polynomial names. Use the algebraic closure of the finitely generated coefficient field in characteristic zero for constants throughout. Choose the seven direction entries algebraically independent over this field, including for the monic projection argument.

**First step.** Keep $J'_5=0,\ h=3,\ A=\kappa/n$ with $\lambda\kappa\ne0$, and the nonsquare second-branch restriction on the independent formal chart. Thus *every* I branch has the fractional balance $tx^3\to\lambda n^3/a$. This first step alone does not exclude that balance or the fourth-order case. The exclusion of a fast branch uses the actual graph on generic inputs, including the equations defining the two names.

## The rescaling that sees all later coefficients

Suppose such a branch exists. Use $w=1/t$ as before. By [LXIV](campaign64_calibrationslimits.md) on this branch
$$
     e_0\to z=-\gamma/\kappa,\qquad Y=o(w).
$$
Here $\gamma$ is a scalar. In that proof the fast branch also forced $p=q_1=0$. Together with the [cubic coefficient table](campaign63_calibrationslimits.md#why-the-cubic-test-has-a-different-date) and $q_2=\xi=0$ this gives
$$
  Q_4(a,x,0)=Q_3(a,x,0)=0,\quad
  \partial_y Q_4(a,x,0)=16r^2aL,\quad Q_2(a,0,0)=-u^2,\qquad L=\lambda\kappa^3 .
$$
We now use the independent directions $a,r,n,d,u,f,g$ directly, so the exact input substitution at the chosen direction is
$$
 e_0=z+E,\quad a_0=a/w+e_0,\quad Y=wV,\quad
 d_0=d/w+Y,\quad u_0=u/w+Y,
 \quad(r_0,n_0,F,G)=(r,n,f,g)/w .
$$
Both $E,V$ tend to zero. Write $D_5,D_7,D_{11}$ for the three formal evaluations **minus** their prescribed readings, multiplied respectively by $w^4,w^2,w^9$.

These are polynomials in $w,E,V$ with direction coefficients. At $w=0$ their entire dependence is linear:
$$
 \begin{pmatrix}D_5\\D_7\\D_{11}\end{pmatrix}_{w=0}
 =
 \begin{pmatrix}
 \lambda a n^3&0\\
 0&16r^2 a L\\
 8\kappa d u^8&-8n d u^8
 \end{pmatrix}
 \binom E V .                                                        \tag{1}
$$
Indeed $J_5(a,x,0)=axL_3(a,x)$ supplies the first derivative, and the prescribed fifth reading grows only as $w^{-2}$ at bounded $e_0$. For the seventh reading the two identically vanishing restrictions above remove the apparent poles. Its first derivative in the scaled $y$ multiplies $w^2V$. The term $16r_0^2 Y^4(a_0^2-1)$ is bounded. For the eleventh the constant term of $R_{10}(a,x,0)$ is $u^8n^2$, cancelling the possible pole, and the first coefficient is $8\kappa d u^8$. In the required square $(n_0+4d_0Y)^2$ the linear contribution after normalization is $8n d u^8V$. The cross term from $-a_0u_0^2$ contributes at constant order independently of $E,V$. The shifts of $a,d,u$ do not differentiate an unmatched leading term. In particular the pure $u^8n^2$ cancels before any shift is made. The constants at $E=V=0$ vanish since this is the limit of exact solutions. This calculation takes the actual scaled arguments throughout.

## A third denominator leaves no correction

Let $b_{i,j}$ be the coefficient of $w^j$ in $D_i(w,0,0)$. These are homogeneous polynomials of degrees $4-j,2-j,9-j$, respectively, vanishing in negative degrees. This follows directly by substituting the fixed constants $e_0=z,Y=0$ into each reading. Suppose some is nonzero and let $j\ge1$ be the first such order in any of the three. On the purported branch, the first two equations and their invertible limit matrix give $E,V=O(w^j)$. In detail, subtract their values at $E=V=0$, factor out $(E,V)$ with a polynomial matrix, and invert that matrix near its nonsingular limit. Thus $E/w^j,V/w^j$ have limits $U,W$ and
$$
 U=-\frac{b_{5,j}}{\lambda a n^3},\qquad
 W=-\frac{b_{7,j}}{16r^2 a L},\qquad
 nW-\kappa U=\frac{b_{11,j}}{8d u^8}.
$$
These are identities over the independent direction field. They need no power-series hypothesis on the branch.

The left side has possible denominator $ar^2 n^3$, the right side $d u^8$. The two are coprime. Hence the common function is polynomial, but its degree is $-j$. It vanishes. In $nW=\kappa U$, the factor $r^2$ now divides $b_{7,j}$ of degree at most one. Thus $W=U=0$, contradicting the choice of $j$. This works at the first discrepancy however late. It uses no value of $\epsilon$ and no assumption on $\rho$.

Consequently $D_i(w,0,0)$ vanish identically. The same invertible polynomial difference matrix of the first two equations then forces $E=V=0$ **exactly** at each sufficiently large member of the supposed fast sequence. This cannot occur. On that slice $Y=0$ and $e_0=z$, so the [seven independent base functions](campaign54_lifts.md#proof-using-every-branch) are functions of only $a_0,r_0,n_0,d_0,u_0$. In particular the two actual chart names are determined by those five inputs. An algebraic relation on the base would hold along the generic ray for infinitely many $t$, contrary to independence of its directions. Equivalently, one can take the directions transcendental over the fixed coefficient field including $z$. This last step would fail on a formal incidence set that forgot the graph equations.

**Controls and transfer.** If the fast branch is absent, its additional slot vanishings cannot be imposed on the surviving fractional comparison. In particular the signed local models of LXIV do not have to pass (1). The third equation is essential to this test. Dropping it, a constant change of the actual seventh reading leaves (1) intact and gives an allowed first defect at $j=2$ for the two-equation local inverse. Restoring it rules out that correction irrespective of the lower eleventh coefficients. The $a^3$ changes that preserve both [graded priority lists](campaign61_calibrationschart.md#reverse-tests-and-limits) still preserve them here. No order test can replace this comparison of the actual lower slots. The argument suggests a reverse test for [sparse recovery](campaign65_calibrationsedge.md). Compare the exceptional projections simultaneously through all available ordinary answers before drawing a conclusion from a single full-rank contraction. This is a linear dependence question there. The final contradiction by algebraic independence is specific to the polynomial graph.


## Two functions whose coefficients cannot depend on direction

Assume a nonsquare $R'_{10}$ for contradiction. We use only the following consequences of [LXI](campaign61_calibrationschart.md), [LXII](campaign62_calibrationslimits.md#the-quadratic-residual-on-the-initial-branch), [LXIII](campaign63_calibrationslimits.md#a-second-reading-of-the-same-correction-at-fourth-order) and the fast-branch exclusion above. All polynomial identities in this argument concern formal coefficients in independent variables. In particular we are free to use the **actual scaled arguments**, which can move with the branch.

* On every branch I, for $h=3$ or $4$ as fixed by the fifth reading, $Y$ has order $t^{-1/h}$,
$$
       W=a_0Y^h\longrightarrow L=\lambda\kappa^h\ne0,\qquad
       Z=n_0Y+2d_0Y^2-\kappa e_0\longrightarrow\gamma .
$$
Here $L,\gamma$ are constants. On II, $Y,a_0,Z$ are bounded. On a large branch $Y=O(t)$ and $a_0^2-1=O(t^{-2})$. These alternatives cover all sequences after passing to subsequences. Branch I occurs.
* $Q_4(a,x,0)=0$ and $P(x)=Q_3(a,x,0),\ D(x)=\partial_y Q_4(a,x,0)$ are both multiples of $a$. For $h=4$ we have $P(0)=16r^2aL$. For $h=3$ we have $P(0)=0,\ P'(0)n/\kappa+D(0)=16r^2aL$.
* For polynomials $C_j$ divisible by $a$,
$$
           R_{10}(a,x,0)=u^8(n^2+8\kappa d x)+\sum_{j\ge h} C_j x^j.
$$
Here divisibility follows also from the second-branch restriction at $a=0$. The terms in degrees two through $h-1$ have been excluded by LXII.

### A simultaneous expansion without a pole at the first input

Now write $\mathbf s=(a,r,n,d,u,f,g)=w(a_0,r_0,n_0,d_0,u_0,F,G)$, with $w=1/t$. Thus $a$ in this calculation includes the shift by $x=w e_0$, and $d,u$ include the shift by $wY$. On I these seven coordinates tend to the independent direction vector, with the appropriate sign for its first entry. For now allow them to vary freely. Put
$$
       w=aY^h/W,\qquad x=(Y(n+2dY)-w Z)/\kappa .
$$
Define two functions of $\mathbf s,Y,W,Z$ by substitution in the exact rescaled readings. The notation for the forms suppresses $r,n,d,u,f,g$.
$$
\begin{aligned}
 A_* &= \frac{
   \sum_{j=0}^4 w^j Q_{4-j}(a,x,wY)
     -16 r^2 Y^4(a^2-w^2)-w^4+w^2u^2}{waY^{4-h}},\\
 B_* &= \frac{
   \sum_{j=0}^{10} w^j R_{10-j}(a,x,wY)
    -\big((u^4-aw u^2+aw^3)^2-w^8\big)(n+4dY)^2-w^{10}}{w}.
\end{aligned}                                                               \tag{2}
$$
Both vanish on I. **After cancellation their only variable denominator is a power of $W$.** For the first equation the formal sum is $w(P(x)+YD(x))+O(w^2)$ with polynomial remainder. At $h=3$ the first summand has the extra $Y$ since $x$ is divisible by $Y$. Every remaining factor $w/a$ is $Y^h/W$. The physical leading term becomes $-16r^2W$. For the second,
$$
 u^8(n^2+8\kappa dx)-u^8(n+4dY)^2=-8du^8 wZ,
 \qquad
 C_j x^j/w=(C_j/a)W Y^{j-h}(x/Y)^j .
$$
In particular no $a$ remains downstairs. This is precisely where both the initial and second branch constrain the computation.

At $Y=0$ the two functions reduce to
$$
 16r^2(L-W),\qquad
 -8du^8 Z + (C_h/a)W(n/\kappa)^h+R_9(a,0,0)+2au^6n^2.
$$
They vanish at $(W,Z)=(L,\gamma)$ identically in $\mathbf s$. The triangular derivative in $W,Z$ has diagonal $-16r^2,-8du^8$. Therefore there are unique simultaneous formal series
$$
          \mathcal W=L+\sum_{j>0} W_j(\mathbf s)Y^j,\qquad
          \mathcal Z=\gamma+\sum_{j>0} Z_j(\mathbf s)Y^j
$$
over the polynomial ring in the directions with only $r,d,u$ inverted. At each step apply the same inverse derivative to the discrepancy one degree higher. All coefficients are homogeneous of degree zero in $\mathbf s$. Indeed $Y,W,Z$ have weight zero and $w,x$ have weight one in the substitution. The equations (2) are homogeneous of degrees two and nine.

For every fixed order these are **actual asymptotic expansions on I**, evaluated at the moving $\mathbf s$. Substitute the degree $j$ truncations to obtain residual $O(Y^{j+1})$ uniformly near the limiting directions. After clearing powers of the nonvanishing $W$, subtract the two exact equations. The polynomial matrix of differences in $W,Z$ tends to the same invertible derivative up to nonzero factors, so the two unknown errors are $O(Y^{j+1})$. This requires no analytic expansion of the branches.

### Integral limits at increasing orders

Inductively assume the coefficients of both series below $j$ are constants. For $V=W$ or $Z$ let $T$ denote its constant-coefficient truncation through $j-1$. Consider the input polynomial
$$
              (a_0^2-1)^p (V-T(Y))^h .
$$
Use any sufficiently large integer $p$, charging growth degree $2p-j$. On II it is bounded. On the large branches its exponent is at most $-2p+h\max(3,h,j-1)$, which fits by choice of $p$. On I it fits by the expansion just proved, with normalized limit
$$
              a^{2p-j} L^j V_j(\mathbf s)^h                                   \tag{3}
$$
at the limiting independent arguments. By the [integrality of all-branch limits](campaign54_lifts.md#proof-using-every-branch), this is integral over the polynomial ring in the directions. A rational function integral over that ring is polynomial. The only possible denominators of $V_j$ are powers of $r,d,u$, coprime to $a$. Thus $V_j$ is polynomial and by degree a constant. This proves the assertion simultaneously at **every** order. The freedom to choose a new $p$ for each order removes any fixed precision cutoff.

### Why these expansions are impossible on a polynomial graph

The two constant-coefficient series solve the formal system at any fixed $\mathbf s$ with $rdu\ne0$. At one such constant specialization clear the powers of $W$. The two polynomials in $Y,W,Z$ still have independent gradients in $W,Z$ on the formal solution. Consequently $\mathcal W$ is algebraic over the constant field with $Y$ adjoined. For an elementary proof, if it were transcendental then $\mathcal Z$ would be algebraic over the field generated by it and $Y$, and both equations would contain the same irreducible factor over the field of rational functions in $Y,W$. Their gradients on the formal solution would be proportional. Alternatively differentiate both equations by a derivation fixing $Y$ and taking $\mathcal W$ to one, extended to the algebraic element $\mathcal Z$. The invertible derivative excludes this in characteristic zero.

Take a nonzero polynomial $H$ with $H(Y,\mathcal W)=0$. Thus $H(Y,W)=O(Y^N)$ on I for every fixed $N$. Choose $p>0$ with $2p\ge\deg_Y H+h\deg_W H$. Then
$$
                   (a_0^2-1)^p H(Y,a_0Y^h)
$$
is bounded on the large branches, bounded on II and bounded on I by taking $N\ge2hp$. By the degree-zero part of the same monic projection argument this must be constant. That is impossible for independent physical inputs $a_0,Y$. Substitution of $a_0Y^h$ for $W$ is injective on the two-variable polynomial ring and the factor $a_0^2-1$ forces a nonconstant product.

### Return tests and scope

The separate [coefficient tests](campaign64_calibrationslimits.md) allow many choices of $\rho$ and both signatures at low orders. Here even a putative choice surviving **all** orders has to respect that $a_0,Y$ vary independently. This is a return from local coefficient recovery to the global graph. In the other direction, the global degree bound is what turns each further local coefficient into a constant. The same issue arises for the [common displacement on the six banks](campaign65_calibrationsedge.md). The freedom left by a single factor test disappears when its output is required to satisfy another test on the very same object.

The restrictions in this proof are substantive. A term $C_j x^j$ with $j<h$ can leave a pole in $Y$, and omitting divisibility by $a$ permits coefficients such as $n/a$ that survive (3) for large $p$. The formal conclusions alone could hold on a smaller incidence space satisfying $W=L,\ Z=\gamma$, where the final contradiction would have no force. The next test is the **square** second branch. Check which of the vanishing slots and divisibilities in (2) survive there before trying all-order recovery. The result here does not settle the unrestricted Jones degree budget.


### A finite certificate and a recovered polynomial

There is a shorter final contradiction using the last campaign's explicit **second** limit. It needs constants only through $Y^{4h-1}$, so through degree 11 or 15. Moreover on I it recovers precisely the numerator measured on II:
$$
                    W=L+M Y+\epsilon Y^h+O(Y^{4h}),
      \qquad M=\begin{cases}0&h=3,\\ \mu\kappa^3&h=4.\end{cases}
$$
This is an additional return from one balance to the other. It uses no polynomial elimination.

Indeed set $a=0$ **after cancellation** in (2), and multiply the first equation by $W$. Write $E=Y(n+2dY)/\kappa$. The result is independent of $Z$:
$$
            H_0(Y,W)=-16r^2(W^2-Y^{2h})+
                 W\,G(Y)/Y^{4-h}+Y^{2h-4}N(Y),
$$
where $G(Y)=(P(E)+YD(E))/a$ evaluated at $a=0$ after division, and
$$
 N(Y)=\left.(Q_2(a,E,0)+u^2+Y\partial_yQ_3(a,E,0)
                      +Y^2\partial_{yy}Q_4(a,E,0)/2)\right|_{a=0}.
$$
Every term with an additional factor $w$ vanishes since $w=aY^h/W$. In particular $G,N$ are exactly the [functions of the second branch](campaign64_calibrationslimits.md#a-sign-visible-at-the-next-contact). The identity there gives
$$
                   H_0(Y,L+MY+\epsilon Y^h)=0 .
$$
For $h=4$, one may check this with $G=16r^2(L+MY),\ N=\epsilon G$. For $h=3$ substitute $G=16r^2 LY+g_3Y^3+g_4Y^4$ and $N=16r^2\epsilon LY-(\epsilon Y^3+L)(g_3+g_4Y)$. The extra terms cancel in pairs.

Since no coefficient of either series has $a$ in its denominator, the specialization of the truncated identities is legitimate. Since their coefficients up to the stated order are **constant**, the specialization determines the very same truncation at all directions. The derivative of $H_0$ in $W$ at $(0,L)$ is $-16r^2L\ne0$, giving the displayed recovery by uniqueness. Now
$$
          (a_0^2-1)^2\big((a_0-\epsilon)Y^h-L-MY\big)
$$
is bounded on I, since $Y^{4h}=O(t^{-4})$. Its large-branch exponent is at most $h-4\le0$, and it is bounded on II. This explicit nonconstant polynomial already gives the contradiction. In particular a finite-order sign measurement on II suffices to write down the global obstruction on the original inputs.
