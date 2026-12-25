# Campaign LIV · How much can the Jones coordinates share?

[Scope](campaign54_plan.md) · [LIII lifts and proofs](campaign53_atlas.md) · [Original readings](residuals.py) · [The seven initial lifts](jones_degree.md)

We fix $k$. A lifting identity must work on every input, including a failed reading. The upper bounds below use ordered auxiliary equations with integer coefficients, uniquely yielding nonnegative values on the specified orthant. The lower bounds may allow signed rational polynomials. Equality on the whole integer orthant implies a polynomial identity by the univariate root bound on each axis. We use no factors and do no witness search. Recovering a point of the zero set and deciding whether it has a point remain weaker tasks. The eleven free real coordinates in the two local charts concern smooth recovery there.

## A free input rules out one more degree budget

[Symbolic check](fiftyfour/projection.py) · [Powers and substitutions](../artifacts/campaign54/projection.json)

**Two arbitrary signed polynomial coordinates cannot realize degrees $(5,5,8)$ for readings 5, 7 and 11.** In particular, in any three-coordinate quartic solution, a last coordinate defined quadratically must occur at least twice in 5 or 7, even when it occurs to the fourth power in 11. This excludes the last case left by [the two-scale test](campaign53_atlas.md#testing-whether-one-of-three-quartic-coordinates-can-be-removed) for this usage rule.

For degrees $(5,4,10)$ we get a necessary identity. Denote the two substituted coordinates by $F,G$. Restrict the inputs to $a,e,r,n,d,u,y$, taking the others zero. Let $R$ be the proposed readout polynomial for 11 in the seven inputs and two *formal* coordinates. Then for a single $c_0\in\mathbb Q$,
$$
        R_{10}\big|_{e=y=0}=u^8(n+4d c_0)^2 .
$$
Here a subscript on a polynomial denotes a homogeneous part. This gives a test on the last coordinate of a triangular quartic solution. If eliminating its quartic definition $H$ gives these budgets and it occurs at most quadratically in 11, write $K$ for its degree-two homogeneous multiplier on that square. With $L=n+4dc_0$, the restrictions of $(H_4,K)$ to $e=y=0$ on this slice must be
$$
      (\beta u^4,\ \beta^{-2} L^2)
      \quad\text{or}\quad
      (\beta u^3L,\ \beta^{-2} u^2),\qquad \beta\in\mathbb Q^\times.
$$
Only $K H_4^2$ can have degree ten. Unique factorization in the polynomial ring gives the two choices, including the coefficient constraint. With integer coefficients $\beta=\pm1$ since $L$ has coefficient one on $n$. An eliminated cubic definition occurring cubically in 11 with homogeneous linear multiplier would give $H_3^3 K_1$ at degree ten. The triple power cannot divide $u^8L^2$. Thus that case is excluded outright under the same budgets. The quartic alternatives and the unrestricted $(5,4,10)$ budget remain open.

### Proof using every branch

Retain the independent input $n$ throughout the first calculation. The three polynomials on the slice are
$$
 e^3(e+2)(a+1)^2+1,\quad
 16r^2y^4(a^2-1)+1-u^2,\quad
 ((a+u^4-au^2)^2-1)(n+4dy)^2+1 .
$$
Use as base the seven polynomials $e-a,r,n,d-y,u-y,F,G$. In $a,y$ over that base the first and last identities have top terms $a^6,16y^{12}$. Replacing these powers lowers total degree. Thus the original ring is finite over the base with at most 72 generators, and the base quantities are algebraically independent by transcendence degree. This argument also works after restricting $n$ to zero and removing it from the base.

Scale the base to $t\mathbf b=t(\alpha,\rho,\xi,\gamma,\eta,f,g)$ with fixed algebraically independent entries and $t\to+\infty$ through integers. Take all embeddings into $\mathbb C$ over that specialization. Two useful facts from the [finite projection argument](campaign53_atlas.md#why-degree-five-needs-exactly-three-extra-coordinates) are as follows.

* All inputs are $O(t)$. Otherwise dividing the first and last identities by the sixth and twelfth powers of the largest magnitude forces both $a,y$ to be smaller than that scale.
* If an input polynomial $V$ is $O(t^b)$ in **all** branches, the coefficients $c_i$ of its monic minimal polynomial at distance $i$ below the leading term have degrees at most $ib$ over the base. Indeed the coefficients belong to the polynomial ring by integrality and normality, and the bound follows from the elementary symmetric functions and algebraic independence. Any limit of $V/t^b$ is integral over $\mathbb Q[\mathbf b]$ by scaling its monic equation. For $b=0$ the polynomial $V$ must be constant. The same coefficient bounds survive any linear specialization of the base. The monic equation gives the growth bound there by the root bound even when it ceases to be minimal.

Write $m,N$ for the budgets on 7 and 11. Put $k'=6-m$ and $P=(a^2-1)y^{k'}$. When $|y|\ge\epsilon t$ for a fixed sufficiently small $\epsilon>0$, reading 7 gives $a^2-1=O(t^{-k'})$ and $P=O(1)$. Otherwise $d,u$ have magnitude comparable with $t$. Reading 11 gives
$$
                n+4dy=O(t^{(N-8)/2}),\qquad y=O(1).
$$
In this latter region either $a/t\to-\alpha$ with $e=O(t^{3/4})$, or $a=O(\sqrt t)$ by reading 5. This dichotomy follows by cutting at $|e|=|\alpha|t/2$. Limits may be taken on subsequences. Write $Y$ for a limit of $y$ on a bounded branch.

**When $N<10$.** The limit $Y$ has to equal $-\xi/(4\gamma)$. The first alternative for $a$ would give an integral element $\lim P/t^2=\alpha^2(-\xi/(4\gamma))^{k'}$ by the second fact. This rational function has a genuine pole at $\gamma=0$, a contradiction. Consequently $a=O(\sqrt t)$ everywhere. Now impose $n=0$. The monic bound on $a$ survives this specialization. In the small-$y$ region we have $y=O(t^{(N-10)/2})$. For $(m,N)=(5,8)$ or $(4,9)$ this makes $P=O(1)$ in every branch, impossible for a nonconstant polynomial. The latter case independently recovers an LIII exclusion. At $(5,9)$ the surviving exponent is $1/2$ and the argument stops.

**When $(m,N)=(4,10)$.** We use the following elementary observation. Suppose $\eta^8(\xi+4\gamma Y)^2$ is a polynomial in the base directions and $WY^2$ is integral, where $W=\alpha^2$ or a nonzero homogeneous linear polynomial. Then $Y$ is a rational constant. In fact if the two different quadratic roots are conjugate, both have the integrality property. Multiplying their sum $-\xi/(2\gamma)$ by $\sqrt W$ gives an integral element, impossible after squaring since $\gamma^2$ does not divide $W$. Otherwise $Y$ is rational over the base. A reduced denominator for $Y$ can involve only $\gamma,\eta$ by the displayed equation. Its square must divide $W$, so it is constant. Homogeneity of the right side of degree ten then forces $Y$ to be constant. Only one constant can work for a fixed right side, by comparing the coefficients of $\xi$ in the two squares.

If an $a/t\to-\alpha$ branch exists, $P/t^2$ gives $W=\alpha^2$. The limiting equation for 11 has right side $R_{10}$ evaluated at $e=y=0$ on the scaled base. All remaining arguments there are free. The observation proves the claimed identity.

Suppose no such branch exists. Then $a=O(\sqrt t)$ everywhere and $P=O(t)$. On a bounded-$y$ branch write $A=\lim a/\sqrt t$. Reading 5 gives
$$
                  A^2=R^{(5)}_5(0,\alpha,\rho,\xi,\gamma,\eta,0,f,g)/\alpha^4,
$$
in input order $a,e,r,n,d,u,y,F,G$. The right side is rational, integral by the bound on $a$, and homogeneous of degree one. If it is zero, the order-five terms independent of $a,y$ vanish. Reading 5 then bounds $|a+1|^2$ by $O(1+|a|)$, hence $P$ is bounded, a contradiction. Otherwise this same nonzero linear form $W=A^2$ works on all bounded-$y$ branches. Now $P/t$ gives integrality of $WY^2$, and the right side from 11 is the same at every such limit. There is a common constant $Y=c$. The limit equation has nonzero derivative in $Y$ since $\xi+4\gamma c\ne0$. All normalized terms differ from their leading expressions by $O(t^{-1/2})$ uniformly for bounded $y$. Subtracting the two squares and dividing by the nonzero sum gives $y-c=O(t^{-1/2})$. Thus $(a^2-1)(y-c)^2$ is bounded there and also on the large-$y$ branches, again impossible. In the absence of any bounded-$y$ branches $P$ itself was already bounded. This proves necessity.
