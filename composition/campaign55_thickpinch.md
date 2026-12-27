# Campaign LV · Ramification, conductor length and a first message

[Prescribed elliptic gluing](campaign54_ramified.md) · [Actual Abel chart](campaign54_abel.md) · [Finite arcs](campaign54_arcs.md) · [Two coefficient rings](campaign54_arcdigits.md) · [Calculation](fiftyfive/thickpinch.py) · [Archive](../artifacts/campaign55/thickpinch.json) · [Tests](../test_composition55_thickpinch.py)

The conductor has two jobs here. On the elliptic family it records the first failure of a fixed line identification. In a thicker local model its length changes both the last spurious arc and the first necessary communication between two sites. We vary these parameters separately.

## The inherited gluing on a longer overlap

Use the [actual derivative obstruction](campaign54_ramified.md#the-infinitesimal-test) on $C'_{-112}$ with $p=p_0-t$, $t=(1/4,B/8)$, $B^2=-108$, $R=(1,B)$. The prescribed solution of the line equation is $a_3=p_0+3p_1+2t$. At $R$, $v=z-1$ is a uniformizer, the origin fibre has length two and the normalized nowhere-zero section restricts to
\[
 1-\eta v/3\bmod v^2,\qquad \eta^2=-3.
\]
We replayed the calculation for both signs of $B$.

Take the smooth projective model of the cover $w^h=z-1$. There is one point above $R$, totally ramified of degree $h$, by the valuation-one equation there. In particular the cover is connected. The pulled-back origin fibre has length $2h$. The section restricts to $1-\eta w^h/3$ on that whole fibre. On the quotient of length $N\le2h$ it matches the fixed frame up to a common scalar **exactly for $N\le h$**. Every global unit on the connected projective cover is constant. Thus a test of the reduced value and all derivatives through order $h-1$ can pass with the line globally trivial and the prescribed gluing still impossible. Replacing $w$ by $cw+O(w^2)$ multiplies the first nonconstant coefficient by $c^h$. A nonzero power of the unit multiplies it by that power. Neither operation removes it in characteristic zero.

The split control with $t=O$ retains its common scalar under pullback. The split $(0,\pm1)$ translation retains its primitive cube-root ratio and three powers suffice. These claims concern the specified twists and their pullbacks. New morphisms from the new cover may give additional twists. We make no obstruction claim for all such choices.

## A local family of every positive conductor thickness

Work over a complete base with $2$ invertible. Use $B=R[[X]][x]/(x^2-sx-X)$ and
\[
 A_e=R[[X]]+X^eR[[X]]x,\qquad Y=xX^e,\qquad
 Y^2-sX^eY-X^{2e+1}=0,\qquad e\ge1 .
\]
An element $a+bx$ belongs to the conductor exactly if it and its product with $x$ lie in $A_e$. This forces both coefficients into $(X^e)$ and suffices. The downstairs overlap is $R[[X]]/(X^e)$ and the upstairs overlap is free of rank two over it. Over a field at a split point these are the two length-$e$ branches upstairs. At $s=0$ they combine to the length-$2e$ point with $X=x^2$.

For a prescribed comparison by an upstairs unit $a+bx$ the descent criterion is simply $b=0\bmod X^e$, with $a$ then a unit. The actual square is a fibre product and equality on the overlap explicitly glues the trivial lines. For example take $s=w^h$ and the comparison $1+w^k X^j x$ for $j\ge1$ over the truncated base $w^N=0$. Failure occurs exactly when $N>k$ and $e>j$. With $k=0$ at the cusp the missing term first lives at $x^{2j+1}$. On split discs the order in $X$ is $j$. For $k>0$ the whole special fibre misses the failure. The frame and allowed downstairs adjustments are part of this test.

### Reflection still gives the moving ideal

For a point $(a,b)$ satisfying the curve relation, the ideal $(X-a,Y-b)$ has the indicated basis over $R[[X]]$ in the completed chart. With $D_n=(X^n-a^n)/(X-a)$, multiplication by $Y$ has matrix
\[
 M=\begin{pmatrix}b&D_{2e+1}+sbD_e\\X-a&sX^e-b\end{pmatrix}.
\]
In $B$ use the kernel of $r+tx\mapsto r+tu\bmod X^e$ with parameter $u$ independent of $X$. Its basis is $X^e,x-u$. Put $a=u(u-s),\, b=(s-u)a^e$. Then
\[
 K=\begin{pmatrix}uX^e&X-a\\X^{2e}&(s-u)X^e\end{pmatrix},\qquad
 H=\begin{pmatrix}(u-s)D_e&1\\1&0\end{pmatrix},
 \qquad MH=HK .
\]
Multiplication by $x-(s-u)$ sends the kernel basis to $Y-(s-u)X^e,X-a$. These are precisely the columns of $H$ in the moving ideal. Its determinant is $-1$. The reflection exchanges split branches and negates the last coordinate at $s=0$. Thus the local comparison extends to arbitrary thickness. For $e=1$ the prior global moduli result applies. For $e>1$ this argument constructs a slice of the presentations, with no assertion of versality or of a global Jacobian identification.

## How long can a false arc survive?

Fix the whole base arc $s=2c$ over a complete discrete valuation ring of odd residue size $q$. Put $r=v(c)$ with $r=\infty$ allowed. For $a,y\in\pi R$, centring by $y=b-ca^e$ gives
\[
 y^2=a^{2e}(a+c^2).
\]
Permanent records are exactly projections of $a=u^2-c^2,\ y=a^e u$, by taking $u=y/a^e$ away from $a=0$. At zero choose $u=c$. For $N$ retained digits the least horizon deciding permanence is
\[
 \boxed{M_*=\max(2N-1,\ N+2e\min(N-1,2r))}.
\]
In particular the exact cusp costs $(2e+1)N-2e$.

Write $x=a+c^2$ and cap $k=v(a), j=v(x)$ at $N$. Put $H=\lceil M/2\rceil$. For a fixed $a$ record the numbers of $y$ records extending through horizon $M\ge N$ are as follows in priority order.

| Test | Count |
| --- | ---: |
| $j=N$ | $q^{N-\min(N,H,ek+\lceil N/2\rceil)}$ |
| $k=N$ or $2ek+j\ge M$ | $q^{\max(0,N-H)}$ |
| Odd $j$ or nonsquare leading unit | 0 |
| $ek+j/2\ge N$ | 1 |
| Otherwise, $h=j/2$ | $2q^{N-\min(N,M-ek-h,N+ek-h)}$ |

The first case combines $x=0$ with actual normalized solutions where $u$ has order at least $\lceil N/2\rceil$. In the second the right side already vanishes at the required precision for a suitable lift. Otherwise, when cancellation is required, the leading square test is necessary. A square root lifts on either sign ball. Its variations as the chosen lift of $x$ varies begin at order $N-h$. The other sign differs by order $h$. Multiplying by $a^e$ and comparing the two signs gives the two cutoffs $N+ek-h$ and $M-ek-h$.

For the horizon proof a true square $x$ through the full ring works at $2N-1$ by comparing $y\pm a^e\sqrt x$. For $j=N$ use the first row. If $v(x)=j<N$ is nonsquare, $k=\min(j,2r)$ since cancellation at equality would require a square leading digit. The residual cannot have order above $2ek+j$. The bound is attained when its second term dominates by taking $x$ nonsquare of order $N-1$ and $y=0$. The first term is sharp from $a=0,y=\pi^{N-1}$ for $N\ge2$. The trivial $N=1$ case has horizon one.

## The first different literal records

Take $c=\pi^r$ or zero, and compare the ordinary digits at the same positions on $\mathbb F_p[[\pi]]$ and $\mathbb Z_p$, with odd prime $p$. Counts agree by the table. The projected labelled sets differ precisely on the union of the applicable rows.

| Regime | Retained $N$ at least | Horizon $M$ at least |
| --- | ---: | ---: |
| $r=0$ | $e+2$ | $2e+2$ |
| $1\le r<\infty$ | $2r+2$ | $2r(2e+1)+2$ |
| $r\ge2$, including the cusp | $2e+3$ | $4e+4$ |

The respective series witnesses are $a=\pi,y=-\pi^e\sqrt{1+\pi}$ with residue-one square root, then $a=-\pi^{2r},y=0$, then the normalized $u=-\pi$. In the first and last cases the next digit after the leading root is fixed in the given retention. The same integer digits give residual coefficient $-2\bmod p$ at order $2e+1$ and $4e+3$ respectively. In the middle case the integer digits give $v(a+c^2)=2r+1$, so cancellation at the next horizon would require a square of odd order. Each witness survives permanently on the series side.

For necessity at the node, below horizon $2e+2$ only leading digits can cancel. When $N<e+2$ at most one nonzero root digit can be required and it lifts on either side. At positive contact, $k=1$ gives odd leading order $2e+1$. For $k\ge2$ below horizon $4e+4$ cancellation compares at most leading digits. For $N<2e+3$ at most one leading root digit is retained, again liftable whenever the leading square agrees. The remaining possible difference is at $k=2r$ when the first digit of $x$ cancels. Detecting any further $x$ digit requires both thresholds of the middle row. Below either, all further digits of $x$ are free or irrelevant to the test. For $r=1$ the middle thresholds alone cover every possible difference.

## When the conductor exponent matches the residue characteristic

A new family of exact communication prices follows. Let $p=2e+1$ be prime and $r\ge2$, cusp included. Use [LIV's separate prefix isometries](campaign54_arcdigits.md#the-permitted-changes-of-address) on the two inputs, preserving success at every level through $M$. From the series to the integer ring, with first site $a$ allowed to advise site $y$, the **minimum message alphabet** has size
\[
 p^{\max(0,M-2p-2)}.
\]
From horizon $2p+3$ the reverse direction of advice fails even with arbitrary separate bijections. For thickness two and five-symbol digits the first required message arrives at thirteen. For thickness three and seven-symbol digits it arrives at seventeen.

To prove this put $F(a)=a^{p-1}(a+c^2)$. On a stratum $k=v(a)<2r$ the leading order is $n=pk$. Same-leading-digit first words at distance valuation $k+d$ have output differences of order
\[
 \ge n+d+\min((p-1)d,2r-k)\quad\text{in series},\qquad
 =n+d+1\quad\text{in integers when }2r-k\ge2 .
\]
The series power $p$ is additive. On integer units the difference of $p$th powers divided by their difference has order one by binomial expansion. The perturbing term has extra order at least $2r-k$. Only even $k$ can match a square, so $2r-k\ge2$ in those tests.

Use $k=2$ and fixed leading digit one. Each such word has exactly $2p^p$ second replies when $M\ge2p+3$. The count forces its image to lie at $k=2$ with square leading digit. Distinct strings of the first digits at positions $3,\ldots,M-2p$ give a target output difference below $M$ while the series outputs agree at least one digit longer. On a common sign ball of square roots subtract $p$ from the output difference valuation. If the series outputs agree through $M$, a common reply works there. In either case these two source replies can be closer than any target pair. Opposite signs only increase separation. A single isometry of second words cannot implement both, proving the lower bound.

For attainment send exactly that fixed substring. Use the ordinary digit isometry on values. Lift its action on squares to a second-word isometry preserving leading sign, by the unique square root on each leading ball. For first words with $k\ge2r$ use the normalized value isometry on each fixed leading ball. The normalized polynomial in the unit $v$ is $v^{p-1}(v+1)$ at equality, or $v^{p-1}(1+\pi^{k-2r}v)$ above. Both derivatives are units there. Below $2r$ keep ordinary first digits. A second word of order $\ell=pk/2$ identifies the only exceptional $k$ it can serve and its leading digit determines the needed first leading digit by squaring. Translate this sign ball by the difference between the desired integer root and the current mapped root. Only first digits at positions $k+1,\ldots,k+M-pk-2$ can affect that correction through precision $M-\ell$. They lie in the sent substring. The displayed difference estimates show that a change at position $k+d$ affects a root only from position $\ell+d+1$ onward. This is causal on joint prefixes. If $pk\ge M$ no correction matters. All these balls are disjoint.

Conversely, fix a second word providing a square root of the integer $F(p^2)$. Its fibre has exactly $p^{2p-1}$ first words by the integer difference identity. On the series side any nonempty fibre has at least $p^{2p}$ first words. Order one is impossible. Adding any multiple of $\pi^{M-2p}$ preserves the $p$th power through $M$ and changes the perturbation only from order $2r+2(p-2)+M-2p\ge M$. Thus no bijection on second words, even with full downstream advice, can work.

The archive checks matrix identities through thickness six, controlled counts for 770 parameter choices, 45 literal finite panels, both ramified signs and leading exceptional variations through eleven-symbol digits. The finite checks support the derivations. The prefix theorem here is specific to $p=2e+1$. Other residue characteristics can have different critical unit balls.
