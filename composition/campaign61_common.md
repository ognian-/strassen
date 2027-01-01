# LXI · Every member can work and the common base can fail

[Question](sixtyone/common.md) · [Single-equation construction](campaign61_rulersplit.md) · [Plane periods](campaign61_invariant_planes.md) · [Grid checks](sixtyone/common.py) · [Table](../artifacts/campaign61/common.json)

Suppose **every** nonzero member of a linear system supports the same primitive complete-intersection class. Do the supports have a common refinement that still works? Up to $p$ equations the intersection itself works, even for the specified rational Chow class. The first possible failure is at $p+1$. When it happens, the class lost on the intersection comes entirely from the ambient projective space. We can count exactly how many linear planes must be added to repair that loss in a family of examples. Allow arbitrary complex linear planes in that count, including planes with other coordinate pairings.

## The simultaneous split

Use precisely the hypotheses of the [finite test](campaign61_rulersplit.md#scope-and-theorem). In particular $X\subset\mathbf P^{2p+1}$, $F=\sum_{i=0}^p f_i g_i$, $Z=V(f_0,\ldots,f_p)$ has degree $e$, $M=(p+1)(d-2)\ge d$, and $\alpha=[Z]-(e/d)H^p$. Let $L\subset S_k$ have basis $h_1,\ldots,h_l$ with $1\le k<d$. Assume the cohomological support condition for every nonzero $h\in L$, including linear combinations. Set $B=V(L)$ in projective space and $b=d-k$.

Introduce $l$ variables $s_j$ of weight $b$. There is **one** identity
\[
           F+\sum_j s_j h_j=\sum_i f_i(s)g_i(s)
\]
of the original degrees starting at the marked split. Indeed at each total order $a$ in $s$, restrict the current partial split to $s_j=t_j s$ for every constant vector $t$. By the scalar test, any legal partial split extends for this section. Hence the coefficient of order $a$ vanishes modulo $I=(f_i,g_i)$ on all these lines. Each coefficient of $t$ is zero modulo $I$ since the field is infinite. Solve the linear membership problem separately for every monomial at that order. The procedure stops after $\lfloor d/b\rfloor$ steps as before. Conversely restrict the simultaneous identity to lines. Testing just the original basis would miss mixed terms.

## The only remaining obstruction

On $U=\mathbf P^{2p+1}\setminus B$ take the affine bundle
\[
 A=\{(x,s)\in\operatorname{Tot}_U(\mathcal O(b)^{\oplus l}):F(x)+\sum s_j h_j(x)=0\}.
\]
It is locally a projection with fiber $\mathbf A^{l-1}$ by solving in any nonzero $h_j$. Its zero section in the sense $s=0$ is $X_U=X\cap U$, regularly embedded of codimension $l$. Along $Z_U$ some $g_i$ is nonzero by smoothness of $X$. There the other $p$ deformed $f$'s cut out the full vanishing set of the deformed $f$'s on $A$. Together with the $l$ fiber coordinates they form a regular sequence, since the intersection has the expected codimension in this smooth variety and on $X_U$ the original equations have the complete intersection multiplicities. Thus the codimension-$p$ cycle on $A$ of those components meeting $X_U$ pulls back by refined intersection to $Z_U$. If $Z_U$ is empty use zero.

By [surjectivity for affine bundles](https://stacks.math.columbia.edu/tag/02TS) and localization on projective space, the cycle on $A$ is rationally equivalent to an **integer** multiple $a$ of the hyperplane power. Pull back to get
\[
         [Z]|_{X_U}=a H^p|_{X_U},\qquad
          \alpha|_{X_U}=(a-e/d)H^p|_{X_U}.
\]
The first equality is integral Chow, the second rational Chow. If $B$ has codimension at most $p$, its intersection with general hyperplanes supplies a positive multiple of $H^p$ supported on $B$ in the ambient space, so the right side vanishes rationally. Localization provides the desired cycle. This applies in particular to $l\le p$ by the projective dimension bound. For $l\le p$ there is an elementary annihilator as well. The $l$ sections generate $\mathcal O(k)$ on $U$, so $k^l H^l=0$ there by the map to $\mathbf P^{l-1}$. Thus $k^l[Z]$ itself has an integral Chow lift on $B\cap X$.

If $B\cap X$ has dimension less than $p$, its degree-$2p$ homology vanishes. The first equality would make $[Z]$ ambient and contradict the nonzero primitive square. Thus $B$ has codimension at most $p+1$. In the remaining case $B\cap X$ must contain a $p$-dimensional component. There is no general reason for $H^p$ to vanish on the complement.

## A sharp failure and all its repairs in a plane grid

Use the degree-$d$ Fermat hypersurface with the $2p+2$ coordinates matched into pairs. Select a plane $P$ by one linear factor per pair, say $f_i$, and let $g_i$ be the complementary product of $d-1$ factors in that pair. For each word $J\subseteq\{0,\ldots,p\}$ let $B_J$ use the equation $g_i=0$ at positions of $J$ and $f_i=0$ elsewhere. To keep the section degree fixed at $k=d-1$, take the span of all degree-$k$ multiples of these chosen equations. The base is exactly $B_J$. Every member works, since one can absorb the linear combination into the *opposite* factors simultaneously, preserving the original split at zero. For $J=\varnothing$ one may instead take $k=1$ and just $p+1$ equations. This attains the claimed first failure.

Put $j=|J|$ and $N=(d-1)^j$. The base is the union of $N$ planes. In Chow its sum satisfies
\[
 [B_J]=(-1)^j[P]+\frac{N-(-1)^j}{d}H^p .
\]
Indeed summing a slot over all $d$ values at fixed other slots gives a linear section of $X$. Replacing a singleton by its complement gives the recurrence. So the primitive class $\alpha=[P]-H^p/d$ is carried together with a known ambient contamination.

None of these bases alone supports $\alpha$ even rationally. For a union of $p$-planes the top homology is freely generated by the components. The primitive Gram restricted to the box is
\[
             -\frac1d \bigotimes_i(\mathbf 1\mathbf 1^t-dI)_{n_i},
             \qquad n_i\in\{1,d-1\},
\]
by the [linear excess formula](campaign61_weave.md#why-the-fourfold-reading-is-nonzero). Every factor is nonsingular. Hence no nonzero combination can be pure ambient. The displayed sum identity would force just such a combination if $\alpha$ were supported.

Allow purchases of additional linear $p$-planes on $X$. Coefficients may be chosen rationally once the request is known. The exact answers are

| Supplied base | Extra purchases | Construction |
|---|---:|---|
| $P$ alone | $d-1$ | Complete a full pencil of $d$ planes along one slot |
| Any nonempty $J$, even if hidden among those choices | 1 | Buy $P$ |
| Unknown $J$ including the empty case | $d$ | Buy the full pencil including $P$ |

For the middle row the coefficient of $H^p$ in $[B_J]$ is positive, so adding $P$ suffices for all of them. For the other lower bounds, let $Q$ be any linear $p$-plane. Its primitive square has magnitude $(d-1)^{p+1}/d$. For distinct planes the absolute primitive pairing is at most $(d-1)^p/d$, with equality only if they meet in a hyperplane. This uses the same excess calculation, valid for an arbitrary linear intersection of two planes. A collection of fewer than $d$ distinct planes has strictly diagonally dominant primitive Gram, hence cannot supply a nonzero pure ambient class. If exactly $d$ can do it, apply the triangle inequality to a row of a kernel vector of largest coefficient magnitude. Equality forces all coefficients to have that magnitude and all planes to meet each other in hyperplanes.

Any stock of $d-1$ working with $P$ must therefore consist of neighbors meeting $P$ in hyperplanes. But every component supplied on any one-slot wide branch is also a neighbor. Put $r=(1-(1-d)^p)/d$. The functional pairing with $P-r H^p$ kills **all** neighbors and reads $\alpha$ with its nonzero primitive square. Thus those same purchases cannot serve this other branch. This argument allows planes in unrelated matchings. All the upper bounds actually work in rational Chow. Even if one restricts to grid purchases, the phase labels in the geometric pencil are necessary when the base is the singleton. The proof does not classify equal-cost constructions outside that menu.

As a result a single bit before installation, distinguishing the singleton from everything else, restores each branch's optimum. A bit after installation still lets the user choose the coefficients but cannot lower the uniform price of the stock. For the quartic sixfold the three prices are $3,1,4$. For the [septic fourfold](campaign61_weave.md) they are $6,1,7$. These costs count additional components in this support question. The seven differences that construct an integral generator on the separate curve product have a different meaning.

The quantitative test on $C^4$ and the box test here go in opposite directions. The first changes which coordinate is forgotten before a Fourier cut. The second keeps the class fixed and changes the common zero set. Both need an actual ambient correction. A future generalization should ask for the smallest mixed support stock allowed to use nonlinear components as well.
