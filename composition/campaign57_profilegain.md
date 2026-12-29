# Two changes to the optimal ellipse and an expansion to arbitrary fixed order

[Prediction](fiftyseven/profilegain.md) · [First energy identity](campaign55_motiontraffic.md) · [Three terms and the limiting ellipse](campaign56_ellipseloss.md) · [Exact attachments](fiftyseven/twotip.py) · [Integers](../artifacts/campaign57/twotip.json) · [Quadrature and integer profiles](fiftyseven/profilegain.py) · [Estimates](../artifacts/campaign57/profilegain.json) · [Tests](../test_composition57_profilegain.py)

At fixed spatial directed counts, how many orders can remain? For the three steps $E=(1,0),N=(0,1),D=(-1,-1)$ use $n$ copies of each. Let $\Delta_*=L\log3-\log B_*$ where $B_*$ is the maximum size of one class, based or free. Use natural logs. Set
\[
 L=3n,\quad R=\log L,\quad q=\sqrt{L/R},\quad h=L/q,\quad
 A=\begin{pmatrix}2&1\\1&2\end{pmatrix},\qquad \kappa=4\pi\sqrt3 .
\]
On the area-one ellipse $\rho=\pi\sqrt3\,x^\top A^{-1}x<1$, radial integration uses $d\rho$. Write $j$ for the first positive zero of $J_0$ and set
\[
 \lambda=\kappa j^2/4,\quad c=\sqrt{\lambda/3},\quad
 U=J_0(j\sqrt\rho)/|J_1(j)|,\quad p=U^2,\quad F(t)=\int_0^t p .
\]
Thus $\int p=1$ and the radial energy is $\kappa\int_0^1 \rho (w')^2$. Define
\[
 \begin{split}
 C_J&=\log(2\pi)-\tfrac32\log3,\qquad
 \theta=\sum_{a\ge1}\frac{(3a)!}{3a (a!)^3 3^{3a}},\\
 I&=\int_0^1\log p,\qquad
 \beta=\tfrac12\log R-\log c+C_J+\theta+I,\qquad b=\beta-1,\\
 v'(\rho)&=\frac{\rho-F(\rho)}{\kappa\rho p(\rho)},\qquad \int_0^1 p v=0,\\
 D_2&=\int_0^1\frac{(F-\rho)^2}{\kappa\rho p},\qquad
 D_3=\int_0^1 (1+p)v^2 .
 \end{split}
\]

**Result for either marking convention.**
\[
\begin{aligned}
 \Delta_*/q={}&cR+c\beta
 -\frac{cb^2/2+6c^3D_2}{R}\\
 &+\frac{c(b^3-b^2)/2+18c^3 b D_2-36c^5 D_3}{R^2}
 +O((1+\log R)^4/R^3).
\end{aligned}
\]
The term $cb^2/2$ comes from changing the area. The strictly positive $6c^3D_2$ comes from changing the profile on that area. The original ground state, even with its area fully optimized, misses this second gain. The proof below gives a recursion at **every fixed inverse power** of $R$. It makes no claim that the resulting infinite series converges. Logarithms in the radial correction diverge near the outer boundary, and a cut on that correction is essential.

## First test the boundary by itself

Let $v_x$ be departures, $M_{\rm loc}$ the product of the local outgoing multinomials, $\tau$ the outgoing Laplacian cofactor and $D_o=\prod_{x\ne o}v_x$. Balance makes $\tau$ independent of the deleted vertex. The based count is $M_{\rm loc}\tau/D_o$. For a single disconnected union of two nonempty balanced components the cofactor vanishes. The local lists are still positive. Pricing two separate rooted components simply adds their individual deficits at their own lengths.

For connected patches $P,Q$ let the respective tips $a,b'$ have $u,w$ departures. Place them at opposite lexicographic extremes so they can be joined without sharing any other vertex. Use root $a$ on the first and $b'$ on the second and root the union at $a$. Translate the second tip to $a$ or $a+(k,k)$ and, in the latter case, insert one directed $END$ triangle at each of the $k$ successive bases. The cofactor multiplies, since trees of components meeting at a single point can be chosen independently, rooted toward the global root. The following entries are ratios to the products on the two original patches.

| Connection | Local lists | $D_o$ | Based orders |
|---|---:|---:|---:|
| One vertex | $\binom{u+w}{u}$ | 1 | $\binom{u+w}{u}$ |
| $k\ge1$ triangles | $(u+1)(w+1)2^{k-1}$ | $(w+1)2^{k-1}$ | $u+1$ |

The factors follow by interleaving departures at each contact. Any bridge of positive length has an edge of multiplicity one, so the cyclic action on the $u+1$ root visits is free. The free count is exactly the product of the two old **based** counts for all $k\ge1$. Each extra bridge cell contributes a local $\log 2$ gain and a tree cost of $\log 2$. At tips of multiplicity eight the one-point multiplier is 12,870 and the positive-bridge based multiplier is nine. The tests include unequal weights along the patches, lengths $1,2,5,11$ and explicit free counts by fixed rotations.

A second contact exposes a different piece of the Laplacian. Attach a simple directed cycle to a patch at $a,b'$ only, sharing no edges. Write $F_{ab'}$ for the determinant after deleting both rows and columns. Contracting the deterministic interior of each new arc gives one additional arrow each way between the tips. Equivalently, eliminate its interior of determinant one in the minor rooted at $a$. Its only effect there is a unit added to the diagonal of $b'$. Hence
\[
 \tau_{\rm new}=\tau+F_{ab'},\qquad
 B_{\rm new}/B_{\rm old}=w(u+1)(1+F_{ab'}/\tau).
\]
The free count is $B_{\rm new}/(u+1)$. The forest fraction is also the $b',b'$ entry of the inverse killed Laplacian. Multiplying it by $w$ gives the expected number of visits to $b'$ before hitting $a$, starting at $b'$, including time zero. This uses exactly the inverse governing the [mixed turns](campaign57_turngirth.md). To realize the attachment, let $b'$ be the upper vertex in the rightmost column, $a=b'-(0,1)$, and take $E^kN^{k+1}D^kED$ starting at $a$, $k\ge2$. The four finite patch checks use $k=2,4,9$. Increasing the length changes neither order count.

This explains why the full support need not have the limiting shape even at high precision. For example reduce $n$ by $k=\lfloor q/R^{M+2}\rfloor$ then append a chain of $k$ triangles to a single tip of an attaining construction. The additional deficit is at most $3k\log3+O(\log L)$ including any mark change. This preserves the expansion through $q/R^M$, yet its scaled diameter diverges. A chain of order $q$ vertices as in [LVI](campaign56_ellipseloss.md#two-reverse-tests) can change the constant term. At the finer precision the extra area in this example is negligible.

## From lattice traffic to a regularized radial problem

The point of the estimates here is to make the errors smaller than **any prescribed** $qR^{-M}$, with parameters fixed after choosing $M$. We recall the exact inequalities of [LV](campaign55_motiontraffic.md#lists-trees-and-a-positive-remainder). For outgoing counts $a_{xi}$ and $f_x=\sqrt{v_x}$, extended by zero, put
\[
 H=\sum_{x,i}a_{xi}\log(3a_{xi}/v_x),\qquad
 J=\sum_x(v_x\log v_x-\sum_i a_{xi}\log a_{xi})-\log M_{\rm loc},\qquad
 T=\log(D_o/\tau).
\]
These three losses are nonnegative, their sum is the based deficit, and $\mathcal E(f)=\sum_{x,i}(f_{x+i}-f_x)^2\le6H$. An attained ellipse already costs $O(h)$, so take $H+J+T=O(h)$. There are $V=O(h)$ occupied sites because $H+J$ charges at least $\log 3$ per site.

Choose a large constant $D>M+6$ and cut at $t\in[\sqrt h\,R^{-D},2\sqrt h\,R^{-D}]$. Let $g=(f-t)_+$, $G$ its affine extension on the northeast-split lattice squares, $s=|\{G>0\}|$, $Y=\int G^2$. The number of crossing edges can be made $O(\sqrt h R^D)$ by averaging, since $\sum |f_{x+i}-f_x|\le\sqrt{6V\mathcal E(f)}=O(h)$. This number times any fixed power of $R$ is $o(q)$. The same error bounds the difference between $s$ and the number of vertices above the cut. By the exact affine quadrature,
\[
 Y=\sum g_x^2-\mathcal E(g)/12=L(1+O(R^{-D+1/2})),\qquad
 \int\nabla G^\top A\nabla G=\mathcal E(g)\le6H.
\]
Indeed $\|f-g\|_{\ell^2}\le t\sqrt V$. By the [slicing argument](campaign55_motiontraffic.md#lower-bound-on-the-deficit), rearranging through $A^{1/2}$ and circular level sets preserves the distribution and reduces energy. After rescaling to unit area and norm write the rearranged function as $w$, with radial energy $E(w)=\kappa\int \rho(w')^2$. Then $6H\ge Y E(w)/s\ge Y\lambda/s$, so $s\gtrsim q$.

Above the cut, call an exit law bad when some probability differs from $1/3$ by more than $R^{-K}$. The quadratic entropy bound leaves $O(R^{2D+2K})$ such vertices for any fixed $K$. At all others Stirling gives $J_x=\log v_x+C_J+O(R^{-K}+1/t^2)$. This also proves $s=O(q)$. With $K$ large enough, the summed errors and even the loss of all bad sites cost $o(qR^{-M})$. Replace the sum of $2\log f_x$ at high sites by the integral of $2\log(G+t)$ on $\{G>0\}$. Crossing triangles cost at most $O(R)$ each and the other triangles cost in total $O(\sum |f_{x+i}-f_x|/t)$ by the Lipschitz bound. Consequently
\[
 J\ge s\left[\log(Y/s)+C_J+2\int_0^1\log(w+\nu)\right]-o(qR^{-M}),
 \qquad \nu=t\sqrt{s/Y}\asymp R^{-D}.
\]
It is important that the logarithm has a positive floor here.

### Matching the tree sum to the same precision

For the lower bound write $T=\sum_{j'\ge1}\operatorname{tr}(Q^{j'})/j'$ for the transition matrix killed at the root. This is the [positive series of LVI](campaign56_ellipseloss.md#counting-the-tree-price). Keep walks of length up to $B=\lceil R^{M+3}\rceil$. Discard starts within distance $B$ of a crossing, the root or a bad site. Each discarded object removes $O(B^2)$ starts, still $o(qR^{-M})$ in total. Else every path has probability at least $(1-3R^{-K})^B$ times its uniform value. The homogeneous omitted tail costs $O(1/B)$ per vertex by the factorial formula for $\theta$. Taking $K>2M+6$ proves $T\ge s\theta-o(qR^{-M})$.

For the matching upper bound on the integer constructions below use the [connected strips of LVI](campaign56_ellipseloss.md#counting-the-tree-price), now with box width $B$ and normalized inward margin $R^{-M-4}$. The lattice span $m\asymp\sqrt q$ dominates all fixed powers of $R$. Thus the margin accommodates all incomplete periods and the outside strips. There are $O(q/B+mB)$ strip and incomplete sites. Extra exterior sites number $O(qR^{-M-4}+m)$. Orient the strips toward their root, then the exterior toward this network or a box by shortest directed paths. All box exits go to strips. Prescribing each of these exits costs at most $R$, since a positive probability is at least $1/L$. In a complete box every exit probability is at least $(1-O(R^{C}/m))/3$ for some fixed $C$, by the profile estimates below. Comparing each full choice of outgoing arrows to the uniform law costs $O(R^C/m)$ per site, even when the box event is rare. The homogeneous event of no internal cycle costs at most $\theta$ per site by the killed trace sum. Multiply the disjoint events and change root if necessary at cost $\le R$. This gives
\[
 T\le m^2\theta+o(qR^{-M}).
\]

Put $x=s/q$. It lies in a fixed compact subinterval of $(0,\infty)$. We have reduced the lower bound for $\Delta_*/q$ to
\[
 \frac R{6x}\left(E(w)+2\eta\int_0^1\log(w+\nu)\right)
 +x\left(\frac{R+\log R}2-\log x+C_J+\theta\right)-o(R^{-M}),
 \qquad \eta=\frac{6x^2}R .
 \tag{1}
\]
Here $w\ge0$, of norm one, belongs to the radial Dirichlet space. The regularized log term does not justify minimizing an unregularized logarithm over all such functions.

## Solving the radial problem to any fixed precision

Define two formal series $P=1+\sum_{j'\ge1}\eta^{j'}v_{j'}$ and $\mu=\lambda+\sum_{j'\ge1}\eta^{j'}m_{j'}$. Impose
\[
 -\kappa(\rho p P')'=(\mu-\lambda)pP-\eta/P,\qquad
 \int pP^2=1 .
 \tag{2}
\]
This is the ground-state substitution in $-\kappa(\rho w')'+\eta/w=\mu w$. The coefficient $m_{j'}$ is uniquely determined by requiring the right-hand coefficient at order $j'$ to have zero integral. Integrate that coefficient from zero, divide by $-\kappa\rho p$, then integrate again, fixing the additive constant by normalization. Thus $m_1=1$ and $v_1=v$.

Every coefficient is smooth near zero, since an integral vanishing at zero cancels the factor $\rho$. Write $d=1-\rho$ and $\ell=1+|\log d|$. At the other endpoint $p\asymp d^2$. If earlier coefficients are bounded by powers of $\ell$, so is the new forcing. Its primitive vanishes at one by construction, hence is $O(d\,\ell^C)$. The new derivative is $O(\ell^C/d)$ and the coefficient $O(\ell^{C+1})$. Differentiating the equation gives corresponding bounds $O(\ell^{C'}/d^j)$ at each fixed derivative order $j$. All integrals used below are finite.

Use **formal** coefficients in
\[
 \mathcal P(\eta)=
 \lambda+\kappa\int_0^1\rho p(P')^2+
 \eta\left(I+2\int_0^1\log P\right).
 \tag{3}
\]
This use of the ground-state identity assumes the normalization in (2). At first order $\kappa\int\rho p v'^2=\int (p-1)v=-\int v=D_2$. At the next order $2\kappa\int\rho p v'v_2'=2\int(p-1)v_2$ and $2\int p v_2=-\int p v^2$. Therefore
\[
 \mathcal P(\eta)=\lambda+I\eta-D_2\eta^2-D_3\eta^3+\cdots .
\]

### Why a formal stationary calculation bounds the global minimum

Fix $j_*\ge M+2$ as the polynomial degree in (2)–(3). Use the first $j_*$ coefficients. Choose $B_0>2j_*+6$, set $\delta=R^{-B_0}$ and multiply **only $P-1$** by a smooth cutoff, zero at $d\le\delta$, one at $d\ge2\delta$, with derivatives of order $l$ bounded by $C_l\delta^{-l}$. Multiply by $U$ and normalize to get $V_R$. Uniformly for $x$ in the fixed compact interval, the relative perturbation is $O(R^{-1}(1+\log R)^C)$. Thus $V_R\asymp U$, its first finitely many derivatives have polynomial bounds in $R$ and $\|V_R-U\|_{H^1}=O(R^{-1})$.

Let $\mathcal L$ denote the radial Dirichlet operator and $\mu_*$ the truncated multiplier. Two estimates suffice, with $\mathcal P_*$ denoting (3) through the same degree.
\[
 \begin{split}
 \|(\mathcal L-\mu_*)V_R+\eta/V_R\|_{H^{-1}}&=O(R^{-j_*-1}),\\
 E(V_R)+2\eta\int\log V_R&=\mathcal P_*(\eta)+O(R^{-j_*-1}).
 \end{split}
 \tag{4}
\]
Here the dual norm tests radial Dirichlet functions with unit energy. For clarity, $\|e/U\|_2\le C\sqrt{E(e)}$. Near one this follows by integrating $e^2/d^2$ by parts and bounding $2\int |ee'|/d$ by Cauchy, then using density. On the inner half it follows from the first eigenvalue. Consequently a reciprocal term $b/U$ costs at most $C\|b\|_2$ in the dual norm.

In the energy norm the strip modification costs $O(\sqrt\delta(1+\log R)^C)$, by the derivative bounds above, including the derivative of the cutoff. The same bound in ordinary $L^2$ applies to discarded polynomials in the relative coefficients there. Normalization changes the multiplier of the profile by $O(R^{-j_*-1})$ since (2) cancels through degree $j_*$. Off the strip the reciprocal and log remainders after finite expansion are bounded by $O(R^{-j_*-1}\ell^C)$, because the relative perturbation tends uniformly to zero there. These bounds, (2), and the dual estimate prove the first line of (4), including the cutoff strip. The second follows by the same expansion and one integration by parts in the energy. There is no boundary term from a power of $\ell$ multiplied by $pP'$.

For any admissible $w$ in (1), put $e=w-V_R$. Since $\nu\asymp R^{-D}$ and $V_R$ is bounded above, pointwise
\[
 \log(w+\nu)\ge\log V_R+e/V_R-C_D(1+\log R)(e/V_R)^2.
\]
Use the usual quadratic bound for $w\ge V_R/2$. Below that threshold use the floor and $|e|/V_R\ge1/2$. The quadratic cost after integration is $O(\eta(1+\log R))E(e)$.

On these differences $E(e)-\mu_*\|e\|_2^2\ge c_0 E(e)$ for some fixed $c_0>0$ at large $R$. To see this decompose $e=aU+z$ orthogonally in $L^2$. Normalization gives $e\perp w+V_R$, and nonnegativity gives $\langle U,w+V_R\rangle\ge\langle U,V_R\rangle>1/2$. Hence $|a|\le4\|z\|_2$. The energy on the complement of $U$ has a strict gap above $\lambda$. Indeed otherwise compactness in $L^2$ on the fixed ellipse gives another orthogonal minimizer, contradicting the ground-state identity. Compactness follows by approximation by mesh averages of the zero extensions as in [LVI](campaign56_ellipseloss.md#leading-equality-forces-the-profile). The bound on $a$ and $\mu_*=\lambda+O(1/R)$ give the asserted coercivity.

Expand the energy around $V_R$, using $2\langle V_R,e\rangle=-\|e\|_2^2$. The excess over its price is bounded below by
\[
 \left(c_0-O((1+\log R)/R)\right)E(e)
 -O(R^{-j_*-1})\sqrt{E(e)} .
\]
This proves the required lower bound from (4). In particular arbitrarily small traffic on a part of the positive set cannot improve any of these coefficients. The argument does not require quantitative stability of the original unarranged domain.

### Returning to integer traffic

For the upper bound choose even $m=\sqrt{xq}+O(1)$ and sample $V_R^2$ on the centres of unit squares scaled by $1/m$ inside the ellipse. Use [the two directed triangle orientations](campaign56_ellipseloss.md#the-integer-ellipse-attains-the-expansion), one unit on each, then distribute the remaining copies proportionally by floors and largest fractional remainders, with orientation totals differing by at most one. Every cell has both orientations, so the support is unchanged. The horizontal row sections are intervals centred at half the height. The nearest centre of a square is within half a mesh of this midpoint. At consecutive positive rows the nearest choices differ by at most one mesh and the central two rows meet as well. On either side of the centre the half-width decreases as the height grows, with squared half-width decreasing by at least $3/2$ squared mesh units per row, so no empty row separates two occupied rows. In particular every circuit on a square meets those in the adjoining connected patch. Translation can choose the desired root.

Here are the error estimates needed for profiles depending on $R$. Write $R^{O(1)}$ for a fixed polynomial bound that may increase from line to line. Each fixed derivative used in the Taylor or quadrature bounds has such a bound. In inward distance $s_0$ from the boundary, $V_R\asymp s_0$ uniformly. The sampling factor is $K=n/\sum V_R^2=(n/m^2)(1+O(R^{O(1)}/m))$ and $K/m^2\asymp R$. Rounding and the one-per-orientation reserve change each triangle weight by $O(1)$ since $V_R$ is bounded. Outside a layer of width $R^{C_1}/m$ in normalized coordinates the three departures satisfy
\[
 a_i=K(V_R^2+V_R\,i^\top\nabla V_R/m+O(R^{O(1)}/m^2))+O(1).
\]
Choose $C_1$ sufficiently large after bounding the derivatives. The relative errors there are small, and on the complete boxes used above the exit probabilities are $1/3+O(R^{O(1)}/m)$. The expanded local entropy is $K\nabla V_R^\top A\nabla V_R/(2m^2)$ with error $O(K R^{O(1)}/(m^3s_0))$. The extra $1/m^4s_0^2$ from squaring the second-order error fits that bound. The sum of $1/s_0$ outside the layer is $O(m^2\log m)$ by rings of lattice width one. The layer has $O(mR^{O(1)})$ vertices of polynomially bounded mass and costs $O(mR^{O(1)})$. The same rings bound the summed errors of Stirling and log quadrature there and in the interior, since $|\nabla\log V_R|\le R^{O(1)}/s_0$ and the layer integral of $|\log s_0|$ is $O(R^{O(1)}/m)$. Thus
\[
 \begin{split}
 H&=\frac{L}{6m^2} E(V_R)+O(mR^{O(1)}),\\
 J&=m^2\left(\log(L/m^2)+C_J+2\int\log V_R\right)+O(mR^{O(1)}).
 \end{split}
\]
In each line the polynomial times $m$ is $o(qR^{-M})$. Replacing $m^2$ by $xq$ costs no more. These are actual balanced counts with the tree bound already proved. Moving from based to free changes log counts by at most $R$.

## Area optimization

Combining both bounds, to error $o(R^{-M})$ in units $q$ minimize
\[
 \frac R{6x}\mathcal P_*(6x^2/R)
 +x\left(\frac{R+\log R}2-\log x+C_J+\theta\right).
 \tag{5}
\]
One may enlarge the fixed compact interval to include $c$ in its interior. The leading part $R(c^2/x+x)/2$ forces the minimizer to $c$ and gives a positive second derivative of order $R$. Solving the stationarity equation gives
\[
 x=c(1-b/R)+O((1+\log R)^2/R^2).
\]
For the terms displayed at the start it suffices to substitute this first approximation. The resulting price error is quadratic in its distance from the optimum. For any further order divide the derivative by $R$, equate coefficients in $1/R$ using $\log R$ as a parameter, and solve linearly with leading derivative $1/c$. Taylor remainders on the compact neighbourhood are bounded by the first omitted inverse power times a fixed polynomial in $\log R$. Increasing $j_*$ and $M$ as needed proves the expansion to arbitrary fixed order. This calculation concerns the minimum value and constructing attaining sequences. It does not assert that every finite optimum has a smooth boundary or that its raw number of visited sites is $xq$.

## Independent check of the first profile correction

[Polynomial solver](fiftyseven/radialmoments.py) · [Coefficients](../artifacts/campaign57/radialmoments.json)

The cumulative formula used in the quadrature is $F(t)=t(J_0(j\sqrt t)^2+J_1(j\sqrt t)^2)/J_1(j)^2$, by differentiation, with $J_1=-J_0'$. There is an independent way to compute the moments $p_k=\int \rho^k p$. Put $a=j^2/4$, $D=\rho\,d/d\rho$. Since $D^2U=-a\rho U$, differentiating the square gives $D^3p+4a\rho Dp+2a\rho p=0$. Integrate against $\rho^{k-1}$. The endpoint term $D^2p(1)=2a$ yields
\[
 p_0=1,\qquad p_k=(1-k^3p_{k-1}/(2a))/(2k+1).
\]
Use the trial space spanned by $\rho^i-p_i$ for $1\le i\le d$. Projection in the energy $\kappa\int\rho p(v')^2$ solves the system with matrix $\kappa il p_{i+l-1}$ and right hand side $p_i-1/(i+1)$. The right hand side paired with the solution gives a lower bound for $D_2$ by orthogonal projection. It is strict at every finite degree, because $v$ is unbounded at the tip. These projection energies increase to $D_2$. Indeed cut the logarithmic tail as in (4), approximate the remaining continuous derivative uniformly by polynomials and adjust the constant. The same energy convergence gives convergence of $D_3$ by the ground-state identity, the gap and the radial inequality for $e/U$ applied to the error times $U$.

Using degrees 1, 2, 4, 8, 16, 24 gives estimated energies 0.016749, 0.020107, 0.022000, 0.022787, 0.023052, 0.023109. The recursion amplifies roundoff. Both 240 and 300 decimal digits gave the same 14 significant digits recorded. Direct quadrature with up to 262,144 intervals gives $D_2\approx0.0231590$, $D_3\approx0.00165$, $I\approx-1.15110$. These are diagnostics. The expansion uses the integrals, including the full convergent sum for $\theta$.

## Finite integer check

The degree-one projection prescribes a smooth test multiplier $1+\eta a_1(1-\rho)$ before normalization, with $a_1=(1/2-p_1)/(\kappa p_1)\approx0.059405$. Its first variation is $a_1(p_1-\rho)$. Pay for both triangle orientations and round positive counts, with ties in square order. Compare even spans nearest the leading span and nearest $\sqrt{xq}$ for $x=c(1-b/R)$, using the partial $\theta$ sum through 262,144. The last three columns use the **same** adjusted span. Listed prices are the based deficit divided by $q$, with local log factorials and sparse tree log determinants evaluated numerically.

| $n$ | Spans | Leading | Area only | Area and prescribed profile | Opposite perturbation |
|---:|:---:|---:|---:|---:|---:|
| $2^{12}$ | 10, 12 | 26.4593 | 26.5107 | 26.5820 | 27.6158 |
| $2^{16}$ | 20, 22 | 35.8471 | 35.8060 | 35.8701 | 36.5957 |
| $2^{20}$ | 38, 40 | 45.5717 | 45.3209 | 45.3282 | 46.0084 |
| $2^{22}$ | 54, 56 | 50.1770 | 50.1113 | 50.0457 | 50.7945 |
| $2^{24}$ | 74, 78 | 55.0070 | 54.8803 | 54.7738 | 55.5454 |
| $2^{26}$ | 102, 106 | 59.7980 | 59.6008 | 59.4928 | 60.2261 |
| $2^{28}$ | 142, 148 | 64.4849 | 64.3048 | 64.1728 | 64.9123 |

The prescribed profile loses at the first three tested sizes and wins at the next four. The opposite perturbation loses throughout. Neither the first winning size over every integer nor a finite optimum was searched. The archive retains the local term and tree term separately. For example $(T-\theta m^2)/m$ on the leading profiles drifts from approximately $-0.116$ to $-0.403$ in these samples. An actual lattice surface coefficient at scale $m$ is beyond all the fixed inverse-log terms above and remains undetermined.
