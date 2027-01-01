# LXI · Two independent ambiguities on one square side

[Study](campaign61_waves.md) · [Prediction sequence](sixtyone/waves.md#before-new-geometric-support-checks) · [Endpoint checks](sixtyone/waves_angles.py) · [Exact records](../artifacts/campaign61/waves_angles.json) · [LX angular classification](campaign60_instruments_angles.md)

The [signed wave test](campaign61_waves_field.md) fixes the reversal-even field and asks what remains. On the square, keep the same physical folds but withhold cell addresses from the repair. **Pooled powers through degree $2e$ repair exactly $e$ missing coordinates**, even with an unknown common shift in the local difference measurements. The earlier marked price was one linear moment on each of $e$ specified cells. A width-seven ambiguity needs one marked site, but every integral pooled polynomial responds in multiples of fourteen.

Two direct searches failed to exhibit $e>1$. A rational interpolation gives two independent ambiguities on one side at one width. The width has 8,267 binary digits. The proof checks four pairs of addresses, independently of any large-site sampling.

## Why the observations have this rank

Keep the two half-side charts, radius $r$, all folded angular class sums, and every mean of two positions interchanged by reversal within the same residue cell of width $m$. By [the complete joint kernel](campaign60_instruments_angles.md#complete-joint-kernel) its basis consists of the directions
\[
 [L,x]-[R,y]-[L,r-y]+[R,r-x],\qquad y=\frac{rx}{2r-x}.
\]
The integers satisfy $bm<y<x<(b+1)m$ and $D=r-x-y$ is a positive multiple of $m$. Both halves use positions from 1 to $r$. Write $g=x-y$. Since $D>g$, both $x,y$ lie below $r/2$. Armed with the old readings one may subtract any representative of their fibre and solve on the remaining coefficients. All formulas below for unknown origin use **moments of that difference**, with the same unknown shift used in both acquisitions. A raw field with unknown baselines would need a separate calibration.

The intervals $[y,x]$ of distinct basis members are disjoint. Different width blocks are separated. In a common block, distinct ordered pairs have distinct sums by strict increase of $y(x)$. The sums differ by a multiple of $m$, hence by exactly $m$. For the earlier pair the smaller endpoint exceeds $bm$ and for the later pair the larger is below $(b+1)m$. Subtract these two facts from the difference of the sums to get $x_{\rm early}<y_{\rm late}$.

Pool the positions over both halves without their addresses. A degree $p$ reading at a fixed shift $s$ acts by
\[
 M_p=(x+s)^p+(r-x+s)^p-(y+s)^p-(r-y+s)^p .
\]
Centre at $s=-r/2$. Odd degrees vanish. Put $A=(r/2-x)^2,\ B=(r/2-y)^2$. At degree $2j$ the response is
\[
 -2(B^j-A^j)=-2j\int_A^B u^{j-1}\,du.
\]
Our intervals $[A,B]$ are positive and disjoint. Order columns by increasing $A$. For $e$ columns and the first $e$ even powers, multilinearity gives a determinant which is a nonzero constant times the integral of a strictly positive Vandermonde on their product. Any $e$ distinct positive even powers work. To see the sign for arbitrary increasing exponents, the monomial evaluation determinant has no zero on strictly ordered positive samples. A combination of $e$ monomials has at most $e-1$ positive roots by dividing out the lowest power, differentiating and using Rolle's theorem inductively. The sign stays constant on the connected ordered region.

Translation acts triangularly on the complete list of powers. Thus the rank through degree $d$ is $\min(e,\lfloor d/2\rfloor)$. If $s$ is hidden, the first nonzero degree $2j$ is independent of the shift. Whenever $2j<2e$, the next reading gives
\[
 M_{2j+1}=(2j+1)(s+r/2)M_{2j}.
\]
So one can undo the shift. If $2j=2e$ or everything vanishes, all needed centred moments are already known. A different shift for each reading would change the experiment.

**Loss and error.** On centred even powers a roster of $e+a+2b$ distinct addresses is necessary and sufficient for $a$ reported erasures and $b$ arbitrary wrong values. Any $e$ correct common answers identify the same field. With fewer, choose a nonzero vector vanishing on up to $e-1$ specified good addresses, erase some remaining disagreements and split the rest between the two histories. In contrast, the first two *raw* powers usable at all, 2 and 3, are proportional on every side. The constructed example checks all pairs from 2,4,5,6 in the unshifted coordinates. These suffice even when one report is from the wrong position. These error prices assume the class sums and reversal observations are correct and calibration is known.


## Unlimited integral powers still have a cost

On a fixed pair use $T=t(r-t)$. The symmetric powers $p_k=t^k+(r-t)^k$ satisfy $p_0=2,p_1=r,p_k=rp_{k-1}-T p_{k-2}$. The leading term of $p_{2j}$ is $2(-T)^j$, that of $p_{2j+1}$ is $(2j+1)r(-T)^j$. For odd $r$ the two leading coefficients generate the unit ideal over the integers. Subtract lower powers inductively, disregarding constants since their difference vanishes. For even $r$ all coefficients are even, and the even rows suffice to generate twice each monomial by the same induction. Integer translations with known shift do not alter this lattice.

For a single ambiguity the gcd of responses is therefore
\[
 (1+[2\mid r])\,|T(x)-T(y)|=(1+[2\mid r])\,gD .
\]
Every pooled response has this divisibility and the combination attaining it is integral. With several columns the bound applies separately to each. Any linear integer reconstruction of a common multiple of the independent coefficients must clear every one of these divisibilities. This is a lower bound for the joint problem. It need not describe the whole integral lattice.

At $m=7,r=15$, the pair $(5,3)$ gives $M_2=-28,M_3=-630$, with gcd 14. A marked left-cell trend gives $-7$ and the addressed left site gives $1$. Doubling $m$ and $r$ doubles $g,D$ and also changes the factor from one to two, giving 112. At $m=30$ the LX theorem gives $e=0$ at every radius. Applying an exceptional-width cost to the actual wheel would be incorrect.

## Finding a multiple ambiguity after two misses

The direct scan through widths 160 and radii 2,500 gives 192 one-direction cases and no higher one. The bound from LX covers the entire width-seven search here. A positive control uses three separate sides scaled from $(r,m)=(15,7)$ by $1,2,4$. The degree-$p$ row scales by $1,2^p,4^p$. Thus the five raw degrees 2,4,6,7,8 have all ten triple minors nonzero. They recover the three amplitudes despite one wrong report. Normalizing each half to the unit edge before pooling instead leaves a single column direction at every degree. This control does not yet realize two ambiguities on one side.

To seek such a side normalize $q=r/m$ and $d=D/m$. The pair equation implies
\[
 D^2=r^2-6rg+g^2,\qquad
 g/m=3q-\sqrt{8q^2+d^2}.
\]
A second pair requires a second positive integer $e'<d$ producing a rational square root. The [normalized scan](sixtyone/waves_angles.py) uses reduced $x/r$ with denominator below 700, $2\le d\le20$ and $\max(1,d-4)\le e'<d$. Of 1,052,833 tests one square passed and its second interval straddled a boundary. This prompted a change to the construction, keeping both side equations exact before imposing the interior inequalities.

**An exact witness.** Use $(d,e')=(3,2)$. The difference of the squared roots should be five. Parameterize them by the absolute values of $(5t+1/t)/2,(5t-1/t)/2$. The remaining relation on $|z|=8q|t|$ is
\[
 z^2=2(25t^2-1)(t^2-1).
\]
The following recursion specifies every digit of one valid pair of integers. It can be checked with rational arithmetic.

1. Begin with $(t_1,z_1)=(97,66528)$ and $w=z_1/(t_1-1)$. Through $(1,0),(t_1,z_1)$ and the current point take the parabola $P(t)=(t-1)(p(t-t_1)+w)$. At the first step take its tangent condition $P'(t_1)=(200t_1^3-104t_1)/(2z_1)$.
2. The fourth intersection has abscissa $v=2p(w-p(1+t_1))/(50-p^2)-1-t_1-t_i$ by the cubic coefficient in the quartic equation. Continue at $(v,-P(v))$. Stop at term 25.
3. Put $q=|z/(8t)|$. From each of the two roots $b$ above form $G=3q-b$, $X=(q-d'+G)/2$, $Y=X-G$ using $d'=3,2$ respectively. Take $m$ equal to the lcm of all denominators of $q$ and the four endpoints, then $r=mq$ and $(x,y)=m(X,Y)$.

For orientation, $q=3.350304470829\ldots$ and the two normalized intervals begin at approximately $[.119512,.230792]$ and $[.492121,.858184]$. The [integer check](../artifacts/campaign61/waves_angles.json) supplies $r,m$ in hexadecimal. It verifies both exact folded equalities on both pairs, both actual reversals and the strict inequalities. Only $D=m$ could contribute an additional pair. The integer $8r^2+m^2$ lies strictly between consecutive squares. Thus $e=2$ exactly. The absolute determinant on powers 2 and 4 has 49,600 bits. This is an existence example, with no claim of least size.

The spectral construction and this interpolation have opposite sensitivities to order. The wave reversal has to respect the **projected** angular directions. The moment calculation depends on the intervals left by the **intersection** of two actual kernels. The positive determinant comes from linear order on those intervals. A return question is whether a single monotone change of the physical angle preserves that order for the next pair of charts, and how the first nearly touching intervals change a noise bound.
