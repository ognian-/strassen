# LXI · The quadratic alternative at a vanishing fifth slice

[Forecast](sixtyone/calibrations.md#before-checking-the-independent-formal-chart-and-five-loss-reserve) · [Graph and local identities](sixtyone/calibrationschart.py) · [Records](../artifacts/campaign61/calibrationschart.json) · [Checks](../test_composition61_calibrationschart.py)

On the [independent formal chart](campaign60_calibrationsflags.md#independent-readouts-at-the-quartic-boundary), the first transverse slope **does** force a rational second limit for the $u$ or $d$ pole at quarter order. An irrational limit requires the third pole and a *specific* quadratic law
$$
                  nT+2dT^2=\kappa e .
$$
The same alternative holds at the next, third-order balance. Both have explicit exceptional models at the level of the necessary identities below. Thus a test of the slopes and the next two formal readings alone leaves a real gap. We give no replacement program or new exclusion of a whole cubic flag.

Use the supplied graph on all symbolic inputs at fixed parameter, with the original constraints. All tests below are necessary ones in characteristic zero. We work over algebraically closed constants for the pole arguments. A square root with the indicated specialization descends to the original coefficient field by uniqueness up to sign.

## A bounded second input

Keep [the three identities](campaign56_vanishing.md#contract-and-branch-bounds) of readings 5, 7 and 11. The outputs of formal polynomials $J,Q,R$ of degrees $5,4,10$ at most, in seven inputs and two independent chart names, must equal
$$
 e_0^3(e_0+2)(a_0+1)^2+1,\quad
 16r_0^2 Y^4(a_0^2-1)+1-u_0^2,\quad
 ((a_0+u_0^4-a_0u_0^2)^2-1)(n_0+4d_0Y)^2+1.
$$
Scale $e_0-a_0,r_0,n_0,d_0-Y,u_0-Y$ and the chart names by $t$ in a generic independent direction. Lowercase arguments of homogeneous parts denote limiting scaled inputs. A prime restricts to $a=y=0$. Suppress arguments other than $a,e,y$ in forms. By [the monic projection](campaign54_lifts.md#proof-using-every-branch), a polynomial in the actual inputs of growth at most $t^j$ on **all** branches has normalized limits integral over the polynomial ring of the directions. For $j=0$ the polynomial is constant. Recall the bounds from [LX](campaign60_calibrationsflags.md#removing-the-multiplier-exception-with-a-ninth-power).

* On large branches $Y$ has order $t$, $a_0^2-1=O(t^{-2})$ and $u_0d_0=O(t^{7/4})$.
* On I, which occurs, $a_0/t\to a\ne0$, $x=e_0/t=O(t^{-1/4})$ and $Y=Ax+O(x^2+t^{-1})$, where $A=[e]R_{10}(a,e,0)/(8du^8n)$. In particular $R_{10}(a,0,0)=u^8n^2$.
* On II, $e_0/t\to e\ne0$. Assume **$J'_5=0$** throughout. Then $a_0$ and $Y$ are bounded. Write their limits as $b,T$. Thus $u^8(n+4dT)^2=R'_{10}$. Limits may be taken on subsequences.

Assume $A\ne0$. Let $h=4$ or $3$ according as $J_5(a,e,0)$ has order zero or one in $e$. Write
$$
 J_5(a,e,0)=a e^{4-h}L_h(a,e),\qquad L_h(a,0)\ne0.
$$
On I, $x=O(t^{-1/h})$ and **some** branch attains $t x^h\to L_h(a,0)/a$. For $h=4$ this follows directly from the fifth identity. At $h=3$ compare $t x^4$ to $x L_3(a,0)/a+O(x^2+t^{-1})$, using the scaled actual $a$ before passing to the limit. Either $x=O(t^{-1})$ or the stated balance holds. If only fast branches occur then $(a_0^2-1)Y^2$ is bounded everywhere, impossible.

In both cases
$$
      A=\kappa/v,\quad L_h(a,0)=\lambda v^h,\qquad
      v\in\{u,d,n\},\quad\lambda\kappa\ne0.
$$
This is [LX's quarter test](campaign60_calibrationsflags.md#a-second-necessary-condition-at-quarter-order) for $h=4$. For $h=3$ the polynomial $(a_0^2-1)Y^3$ grows at most linearly on all branches, giving the integral limit $a L_3(a,0)A^3$. Its denominator can involve only $u,d,n$. Since $A$ has degree $-1$, clearing its cubed denominator against the cubic forces the displayed form.

There must be a branch of II, and $a_0^2-1$ cannot be $O(1/t)$ on all of II. Otherwise take
$$
          (a_0^2-1)Y^{2h+1}(u_0d_0)^{8h}.
$$
After discounting exponent $16h$, growth exponents on I, II and the large branches are at most $-1/h,-1,-1$. At an attaining branch of I the $h$th power of the normalized limit is
$$
       (ud)^{8h^2}(\lambda\kappa^h)^{2h+1}/a.
$$
Its pole contradicts integrality. This tests the case that the second input itself has limiting square one, even if $T$ is nonzero.

## What the lower readings enforce

Suppose $R'_{10}$ is nonsquare. On I the fourth form $Q_4(a,e,0)$ is divisible by $e^4$. In fact its value on the attaining branch is $O(x^4+t^{-1})$, so the successive lower coefficients must vanish identically. On II $Q'_4=0$, eliminating the remaining pure fourth power. At order three on II we obtain $Q'_3+T(\partial_y Q_4)'=0$. Irrationality forces both coefficients zero. With these polynomial vanishings, the next comparison is exact without needing a rate of convergence to $b,T$. The two readings give
$$
\begin{aligned}
 e^4(b+1)^2 &= J'_4 + b L + T V, \\
 16r^2(b^2-1)T^4-u^2
  &=Q'_2+b(\partial_a Q_3)'+T(\partial_y Q_3)'
      +bT(\partial_{ay} Q_4)'+T^2(\partial_{yy} Q_4)'/2 .
\end{aligned}
$$
Here $L=(\partial_aJ_5)'=e^{4-h}(\lambda v^h+O(e))$ and $V=(\partial_yJ_5)'$. The $d,u$ shifts do not contribute from identically zero restrictions. Eliminate $b^2$. The coefficient
$$
 16r^2 T^4(L-2e^4)-e^4((\partial_a Q_3)'+T(\partial_{ay} Q_4)')
$$
is nonzero by specializing at the $e=0$ root tending to $-n/(2d)$, where its order is $4-h<4$. Thus $b$ is a unique homogeneous degree-zero rational function in the quadratic field of $T$, and both conjugates satisfy both equations. This works even if only one root has been seen on the actual branches.

Use valuations along finite prime divisors, extended to that field with base uniformizer of value one. At any pole of $T$ of order $p>0$, $b$ is regular. A pole of order $j>0$ would demand $2j+4p\le\max(j+p,2p)$. Consequently $b=\pm1$ up to terms of order at least $2p$. Also $b$ is regular at the $e=0$ root with nonzero $T$, by the same equation. Put $H=e^4(b+1)$. It is integral everywhere since away from poles of $T$ it satisfies
$$
             H^2=LH+e^4(J'_4-L+TV).
$$
If $H$ had order at least four on both lifts at $e=0$, $b$ would be integral homogeneous of degree zero and hence constant. The sum of the $T$ roots is $-n/(2d)$ so one has a pole at $d=0$, forcing that constant to be a sign. On every actual II branch the convergence of $Y$ and $a_0$ to their limits is then $O(1/t)$ by the eleventh and fifth equations in order. Their leading derivatives in $T,b$ are nonzero, the latter by $2e^4(b+1)-L\ne0$. This contradicts the preceding all-branch test.

On the near-zero $T$ lift the order $s$ of $H$ therefore lies below four. The monic equation leaves only $s=0$ for $h=4$ and $s=1,3$ for $h=3$. For example, if $s>4-h$ then $s+4-h\ge4$. For $s=4-h$ the residue of $H/e^s$ is $\lambda v^h$. Write $D=4-s$, so $D=h$ or $1$.


## Only one quadratic remains

Factor symbolically $R'_{10}=W^2 Z$ with $Z$ squarefree of degree $2m>0$. By trace and squarefreeness the integral element
$$
          H/e^s=P+B\sqrt Z
$$
has polynomial $P,B$ of degrees $D,D-m$. Indeed the square of the difference from the half-trace is integral and a denominator squared cannot divide a squarefree polynomial. At $e=0$ the two values differ by a nonzero polynomial, proportional to $v^h$ for $D=h$. Also $W^2Z=u^8 n^2$ there. Thus $Z|_{e=0}$ is $u^{2m}$ or $n^2$, up to rescaling. This is immediate also for $D=1$ since $B$ is then constant. In particular $B|_{e=0}$ is proportional to the corresponding variable to the power $D-m$.

At $d=0$ at least one $T$ root is regular. Otherwise each $b$ reduces to a sign and the squared difference $4B^2 Z$ reduces to zero or $4e^{2D}$ there. Both contradict its nonzero value at $d=e=0$. Hence $R'_{10}|_{d=0}=u^8n^2$. Unique factorization and the value on the intersection show that $Z$ has the **same** specialization on $d=0$ as on $e=0$.

* **Specialization $u^{2m}$.** At $u=0$ both $T$ roots have poles of order $p=4-\operatorname{ord}_u W-\tfrac12\operatorname{ord}_u Z\ge m-1/2$, using $W|_{e=0}=u^{4-m}n$ up to sign. Their limiting $b$ signs coincide, since opposite signs would give $4B^2 Z=4e^{2D}$ at $u=0$, impossible at $u=d=0$. Thus $B\sqrt Z$ has order at least $2p$. As $2p$ is integral and $\operatorname{ord}_u Z\le1$, we need $2m-1\le 2p\le D-m$. This forces $m=1$. Now $Z=u^2+\eta ed$ with $\eta\ne0$, so $p$ is integral, $D\ge3$ and $p=1$. The two specializations and order three at $u=0$ force $W=\pm u^3 n$. But $[e]R'_{10}=\eta d u^6 n^2$ contradicts the required $8\kappa d u^7 n$ for $v=u$.
* **Specialization $n^2$.** We have $Z=n^2+\eta ed$, $\eta\ne0$. At $u=0$ any poles of $T$ would occur on both roots. Opposite signs of $b$ are impossible since $Z$ remains nonsquare there. Equal signs would force $u\mid B$, contradicting $B|_{e=0}$. Hence $W=\pm u^4$. Comparing $[e]R'_{10}$ forces $v=n$ and $\eta=8\kappa$. Even $D=1$ is impossible. At the $d=0$ root with a pole, $b$ agrees with a sign through first order in $d$. For $D=1$ the derivative of $P+B\sqrt Z$ would then vanish there, impossible because the derivative of the radical contributes $\pm B\eta e/(2n)$ with $B$ a nonzero constant.

This proves the claimed alternative. In particular the $d$ and $u$ denominators force rationality **without** a shared leading quartic. In the $n$ case the only irrational candidate has
$$
        R'_{10}=u^8(n^2+8\kappa de),\qquad
        nT-\kappa e=-2dT^2 .
$$
The centered first-order measurement misses a quadratic residual.

## Reverse tests and limits

For **each** $h=3,4$ the exceptional identities really survive. Set $S=n+4dT$, $S^2=n^2+8\kappa de$. Take
$$
 H=\lambda e^{4-h}((n+S)/2)^h,\quad
 L=H+\bar H,\quad J'_4=L-H\bar H/e^4,\quad V=0 .
$$
These are polynomial coefficients of the required degrees, since $H\bar H/e^4=\lambda^2(-2\kappa d)^h e^{4-h}$. Put $b=H/e^4-1$. Then $(b+1)T^h=\lambda\kappa^h$ and the seventh reading becomes
$$
       16r^2\lambda\kappa^h(b-1)T^{4-h}-u^2 .
$$
This has precisely the permitted coefficient slots at order two. These local models disprove the forecast that this comparison alone would force rationality at quarter order. They are **not** polynomial chart implementations. The next comparison should take $n_0Y+2d_0Y^2-\kappa e_0$ back to I and test the order of its residual there. If either the initial slope vanishes or $e^2\mid J_5(a,e,0)$, the attaining balance used here is missing. In the latter case the fifth equation gives $x=O(t^{-1/2})$. The old [half-order condition](campaign60_calibrationsflags.md#what-survives-at-half-order) on $J'_5T^2$ and $J'_5T^3$ is vacuous for the present slice. These are open branches.

On the [cubic graph](campaign60_calibrationsflags.md#cubic-cap-four-coordinates) the two graded priorities give another caution. All 30 surviving equal flags would break their volume cap if **any** coordinate could be defined quadratically from actual earlier names. In 25 flags all four leader monomials can be installed from products of two or three earlier names. Across all monomial prefixes 20 flags give 27 possible quadratic substitutions. At each such position install exactly the previous monomials and the recorded pair product. Next add $a^3$ to that product. Both priorities keep the same leaders through this step because the original degree exceeds three. Earlier names use no $a$. Hence no quadratic in the available names can supply the new $a^3$ term. This is an actual pair of local definitions with opposite replacement prices. Neither is asserted to supply all the readings. Five flags require a cancellation even to build the entire leader list. The correct reverse test is to force or exclude the cubic correction by the **lower** terms of the readings, before reducing a graph degree.
