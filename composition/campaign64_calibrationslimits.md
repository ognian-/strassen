# LXIV · A common coefficient across the two branch tests

[Forecast](campaign64_calibrations.md#forecasts-before-the-new-tests) · [The independent formal graph](campaign61_calibrationschart.md) · [Bounded comparison](campaign62_calibrationslimits.md#the-quadratic-residual-on-the-initial-branch) · [First correction](campaign63_calibrationslimits.md#a-coefficient-returned-from-the-fifth-reading-to-the-eleventh)

## A sign visible at the next contact

Assume the earlier surviving irrational case, $h=3$ or $4$, $J'_5=0$, $A=\kappa/n$ with $\lambda\kappa\ne0$. All conclusions here are necessary conditions on **actual lower coefficients**, in characteristic zero. The same 27 monomial prefix substitutions and invisible $a^3$ changes under both prior graded orders remain valid as controls. Those top monomials cannot decide these conditions.

Keep the LXIII variables and tables (2), (3) and [the cubic formulas](campaign63_calibrationslimits.md#why-the-cubic-test-has-a-different-date). In particular $S=2d$, $w=1/t$, $x=e_0/t$ and
$$
 E(Y)=Y(n+SY)/\kappa,\qquad x=E(Y)-wZ/\kappa.
$$
Write $L=\lambda\kappa^h$ and let $b,T$ be the two finite limits on II. The first new restriction determines the **entire** second-branch function up to a sign. With the same constants on both conjugate roots of $e=E(T)$,
$$
 b=\begin{cases}
       \epsilon+L/T^3 & h=3,\\
       \epsilon+L/T^4+\mu\kappa^3/T^3 & h=4 ,
   \end{cases}
 \qquad \epsilon\in\{1,-1\}.
$$
Consequently LXIII's $q$ is $\epsilon L$ in the fourth-order case. At cubic order $q_2=\xi=0$.

**Proof.** By [the pole test](campaign61_calibrationschart.md#only-one-quadratic-remains) the order at the near-zero lift of $e^4(b+1)$ is $4-h$. The alternative order three at $h=3$ was excluded there by the pole derivative. Thus $e^h(b+1)$ is a polynomial plus a polynomial times the indicated square root. Substitute $e=T(n+ST)/\kappa$ and the square root $n+2ST$. The result is a polynomial in $T$ and the directions, homogeneous of degree $h$ in the latter. At $n+ST=0$ the other lift was regular. Hence $(n+ST)^h$ divides the polynomial. This is ordinary divisibility by a primitive linear polynomial in $n$ at its generic point. The quotient has degree zero in the directions. It follows that $T^h(b+1)$ is a polynomial in $T$ alone with constant term $L$. On the lift tending to infinity along $d=0$ we have $b=\epsilon+O(T^{-2})$ by the same pole estimate. So $b$ has a constant sign term and only inverse powers from 2 through $h$.

Write
$$
 G=(\partial_a Q_3)'+T(\partial_{ay} Q_4)',\qquad
 N=Q'_2+u^2+T(\partial_y Q_3)'+T^2(\partial_{yy}Q_4)'/2 .
$$
Substitute $e=E(T)$ throughout. The seventh equation becomes
$$
      16r^2(b^2-1)T^4=bG+N,\qquad \deg_T N\le4.                          \tag{1}
$$
At $h=4$ we know $G=16r^2(L+\mu\kappa^3 T)$. Since $b$ has a pole of order four, $16r^2 b T^4-G$ must vanish through degree three. Its constant remainder in $N$ after multiplication by $b$ is $16r^2\epsilon L$, proving the formula for $q$.

At $h=3$ the cubic table gives
$$
 G=16r^2 L T+g_3 T^3+g_4 T^4+q_2 S^2T^5/\kappa^2,\qquad
 g_3=\frac{n S q_1+n^2 q_2}{\kappa^2}-\frac{S^2p}{\kappa},
 \quad g_4=\frac{S^2 q_1+2n S q_2}{\kappa^2}.
$$
The pole of order three rules out a $T^{-2}$ coefficient of $b$. The leading term at infinity forces $q_2=0$. Now
$$
 N=16r^2\epsilon L T-(\epsilon T^3+L)(g_3+g_4T).                            \tag{2}
$$
The constant term agrees with the earlier degree-three identity restricted to $a=0$ only if $\xi=0$. This proof compares both lifts even when only one appears as an initial limit in the physical chart.

## The missing cubic reading is one order later

Let $h=3$. Put $\ell_j=[e^j]L_3$ for $j=2,3$ and $\beta=2-4\gamma/\kappa$. Keep $P_i,D_i$ from LXIII. The two independent readings of $\rho$ now agree by the following identity:
$$
 \boxed{\quad
 \frac n\kappa [e]J_4(a,e,0)+\partial_y J_5(a,0,0)
 = (2+\epsilon-\ell_3)L\,n^4/\kappa^4
   +3\lambda n^2 S\big((2-2\gamma/\kappa)a-\ell_2\big)
   -3a\lambda\rho n^3/\kappa+\lambda^2\kappa^2 S^3 n .
 \quad}                                                                    \tag{3}
$$
Thus the fifth and seventh data, including the sign selected by the second branch, recover the same first fractional correction as [the eleventh](campaign63_calibrationslimits.md#a-coefficient-returned-from-the-fifth-reading-to-the-eleventh). In particular the linear transverse slot of $J_5$ at $e=0$ is divisible by $n$. The comparison does not imply equality of entire readings or a polynomial implementation.

For the proof use $B=n+SY$ and expand on an attaining I branch. Put
$$
 \begin{aligned}
 C_0 &=Q_2(a,0,0)+u^2-\gamma P_1/\kappa=-L g_3,\\
 C_1 &=\frac n\kappa [e]Q_2(a,e,0)+\partial_y Q_3(a,0,0)
       -\frac{\rho P_1+\gamma(2nP_2/\kappa+D_1)}{\kappa}.
 \end{aligned}
$$
The equality in the first line follows from $\xi=0$. All expansions use the actual scaled arguments before passing to the limit. In the seventh reading
$$
 16r^2a^2 tY^4=a(16r^2 L Y+g_3Y^3+g_4Y^4)+w(C_0+YC_1)+o(Y^4).
$$
Indeed expand $P(E)+YD(E)$ and use $x=E-wZ/\kappa$, $Z=\gamma+\rho Y+o(Y)$. The missing terms $wY^2$ and $w^2$ are smaller. First $tY^3=L/a+O(Y^2)$ so $w=aY^3/L+O(Y^5)$. Substitution cancels the cubic terms and gives
$$
 tY^4=LY/a+\chi Y^4/(La)+o(Y^4),\qquad
 \chi=(C_1+Lg_4)/(16r^2).
$$

The fifth equation through order four is
$$
 tY^4B^4/\kappa^4+(2-4Z/\kappa)E^3+2E^4/a
 = E L_3(a,E)/a-\frac{w Z}{\kappa a}(\lambda n^3+6\lambda\kappa S nE)
   +\frac w{a^2}\left(J_4(a,E,0)+Y\partial_y J_5(a,0,0)\right)+o(Y^4).
$$
Use $E L_3=\lambda E(B^3-S^3Y^3)+\ell_2 E^3+\ell_3 E^4$. At degree three the previous coefficient agreement applies identically. Equating degree four gives (3) with $\chi$ in place of $\epsilon L$. In particular $n^4\chi$ is polynomial. The only possible denominator of $\chi$ is $r^2$, so $\chi$ is a scalar by degree. Restrict to $a=0$. Now $C_1$ is exactly the linear coefficient of (2) and $\chi=\epsilon L$, proving (3).

**Fast branch.** If the additional fast branch of I occurs then $x,Y=O(w)$ there. The leading fifth equation determines
$$
      e_0\longrightarrow -\frac{J_4(a,0,0)}{a\lambda n^3}
                =\ell_2/a-2+3\gamma/\kappa,\qquad
      Y/w\longrightarrow\kappa(\ell_2/a-\beta)/n .
$$
Use here the common $\gamma$ on this branch proved in LXIII. The seventh equation at order $w$ reduces to $16r^2\kappa(\ell_2-a\beta)=n g_3$. The right side is independent of $r$, hence
$$
           p=q_1=0,\qquad \ell_2=a\beta,\qquad Y=o(w).
$$
The free monomial slots of the two priorities do not force this. It uses the actual additional branch. If that branch does not occur this further conclusion is not available.

**Checks in both directions.** On the local identities take $h=3,\epsilon=-1,\ \gamma=\ell_2=\ell_3=p=q_1=0$ and leave $\rho$ arbitrary. Use $P=0,D=16r^2a L,\ Q_2=-u^2,\ \partial_y Q_3(a,e,0)=-16r^2 L$ with zero second transverse derivative of $Q_4$. Take $V=\partial_y J_5(a,e,0)=0$ and
$$
 J_4(a,0,0)=2\lambda a n^3,\quad
 [e]J_4(a,e,0)=\lambda n^3+\lambda^2\kappa^3S^3+6\lambda\kappa a nS-3a\lambda\rho n^2 .
$$
At $a=0$ complete $J'_4$ by [the old local model](campaign61_calibrationschart.md#reverse-tests-and-limits), which has exactly these overlapping slots. For the eleventh take $R_{10}(a,e,0)=u^8(n^2+8\kappa d e)$, $R_9(a,e,0)=-2au^6 n^2$ and $\partial_y R_{10}(a,e,0)=8d u^8\rho-16au^6nd$. These meet both calculations for every $\rho$. On II the bounded formula reads $Z\to\rho T$ on either conjugate. Changing just the $an^2$ coefficient of $[e]J_4$ leaves the earlier fifth comparison and the whole calculation of $\rho$ from the eleventh intact but fails (3). Conversely changing just the $du^8$ coefficient of the transverse tenth form fails the return from the fifth reading. This model does not accommodate the extra fast branch. No elimination of the double-zero or zero-slope alternative is claimed.
