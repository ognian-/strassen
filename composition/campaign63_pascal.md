# Three adaptive visits throughout a four-height switch

[Earlier staircase](campaign62_pi.md) · [Prediction](campaign63_forecasts.md) · [Checks](sixtythree/pascal.py) · [Table](../artifacts/campaign63/pascal.json)

**In every interior blend of the Pascal staircase the unique optimal linear reader uses four moments. Three adaptive visits suffice for the very same guaranteed error. Two never do.** A single comparison of the first two reports chooses the last odd height. The third visit is indispensable on an actual run, and the two candidate heights can replace one another depending on that comparison.

The unknown is any positive measure on $[0,1]$ with $L=\int(1+t)^{-1}\,d\mu>0$. Write $w_i$ for a reported moment with $|w_i-m_i|\le\delta_i L$. The loss is relative error in $L$. For the tetrahedral Pascal law $\pi=3+2L$, and index $i$ is physical height $2i+1$. The theorem prices a worst-case guarantee over measures. The known Pascal law itself is a control.

## The rule

Use the [LXII contacts and opposing laws](campaign62_pi.md#the-opposing-laws-decide-which-height-enters) on a switch $k\ge4$ with $j=k-1,k$. Initially $\delta_i=\delta$ from that solution. Let $u=x/y$ be the blended critical point, $V$ the minimax error, $w^*$ the common record on the four tight coordinates, and $L_+,L_-$ the two opposing targets with sum one. The larger one is on $\{0,y\}$, the smaller on $\{x\}$. Define
$$
 \alpha=\frac{w_1^*}{w_0^*}=\frac{x(1+x)-\delta}{1+x+\delta},\qquad 0<\alpha<x.
$$
Only the contact law is needed to specify the threshold. For each of the two high indices take the *unblended* polynomial at the same $y$,
$$
 D_j=j-1+jy,\quad a_j=1-(1+y)/D_j,\quad
 P_j(t)=1+ya_j-t+\frac{y^{2-j}}{D_j}t^j,\quad
 (1+t)P_j(t)=1+ya_j+y^2 F_j(t/y).
$$
Here $F_j(z)=z(a_j-z)+z^j(1+yz)/D_j$. Introduce
$$
 d_j=-\frac{yF'_j(u)}{1+2x-\alpha},\qquad B_j(t)=P_j(t)+d_j(t-\alpha).
$$
The individual roots straddle $u$, hence $d_{k-1}>0>d_k$ in an interior blend. **Read 0 and 1. If $w_1\ge\alpha w_0$ read $k-1$, otherwise read $k$.** Thus $B_j\cdot w\ge P_j\cdot w$, where a polynomial acts on the reports by its coefficients.

The function $(1+t)P_j(t)$ is minimized at 0 and $y$ by the earlier shape argument. The function $(1+t)B_j(t)$ is maximized at $x$ by the check below. Both coefficient lists have signs $+,-,+$. Consequently the following are valid bounds, using $\|p\|_\delta=\sum_i\delta_i |p_i|$,
$$
 \frac{B_j\cdot w}{(1+x)B_j(x)+\|B_j\|_\delta}
 \ \le L\le\
 \frac{P_j\cdot w}{P_j(0)-\|P_j\|_\delta}.
$$
At $w^*$ the numerators agree, and the two inequalities are equalities on the respective opposing laws. They are positive there since $(1+x)B_j(x)$ bounds $B_j(0)>0$. Thus both denominators are positive. On every legal record with this choice of $j$, the upper bound divided by the lower is at most $L_+/L_-$. Return the harmonic mean of the two bounds. Its relative error is at most $(L_+-L_-)/(L_++L_-)=V$. The opposing laws still supply the matching lower bound even if given every moment.

## Why the tilted polynomial works globally

In each case $|d_j|<1$. Indeed the derivative $F'_j$ decreases through its small root, starts below 1 and exceeds $-1$ up to $1/2$. Convexity of that derivative bounds its maximum there by the endpoint values. Thus $B_j$ has the required signs. The tilted function is stationary at $x$. Its derivative is strictly convex, so to make $x$ the maximum it suffices to beat both endpoints. At zero its derivative is $ya_j+(1-\alpha)d_j$. Alternatively once the value at 1 is smaller, strict convexity forces positive derivative everywhere to the left of $x$.

For $j=k$ the tilt can only improve the comparison with 1. The [LXII endpoint bounds](campaign62_pi.md#bounds-making-the-continuation-uniform) give $F_k(u)>F_k(1/y)$, since $u$ lies between $1/3$ and the small root for $k$. For $j=k-1$ use
$$
 \frac{2+x-\alpha}{1+2x-\alpha}\le\frac{2}{1+x}.
$$
Thus the sufficient inequality is
$$
 y(1+x)(F_j(u)-F_j(1/y))> -2F'_j(u)(1-x).
$$

For $k=4,5,6$ use respectively $(b,U)=(.84,.381),(.925,.4),(.96,.415)$ with $b\le y$ and $1/3<u\le U$. Use $x\ge b/3$. Lower bound $F_j(u)$ by the smaller of $F_j(1/3),F_j(U)$ at $y=b$ and upper bound $F_j(1/y)$ at that same $b$. On this range $F_j(z)$ increases with $y$ at fixed $z$ since the derivative has numerator $z(1-z^{j-1}(j-(j-1)z))$. Also $F'_j(u)\ge F'_j(U)$ evaluated at $b$, by the derivative bounds in LXII. Direct substitution gives respective positive margins above $.020,.100,.146$.

For $k\ge7$, $y\ge15/16$, $a_j\ge1-31/170$ and $F_j(u)\ge u(a_j-u)>.15$ on $[1/3,1/2]$. LXII gives $F_j(1/y)<.08$. The larger root index gives $u\le1/2-1/(2k-1)+.01$ by bounding the correction term in $F'_k$ at $1/2$ by $.02$. Thus
$$
 -F'_j(u)\le .02+\frac{1+y}{j-1+jy}-\frac2{2k-1}<.049 .
$$
The difference is largest at $y=15/16,k=7$ by rewriting the middle term as $1/(k-1-1/(1+y))$. Now $x>5/16$ gives the strict endpoint comparison.

## Which visits really are forced?

On a pure interior step the same upper and lower argument uses $d_j=0$. On a blend or a pure step give the common reports at the tight indices and choose interior overlaps elsewhere. Consider a procedure stopping with at most two visits.

* If 0 was skipped, add mass at zero to the larger law. All retained positive moments stay unchanged and their error allowances increase.
* If 1 was skipped, shift a small quantity of the larger law's mass from $y$ to zero. This increases the target and lowers the positive high moments towards the interior of their allowed intervals. At index zero the moment is unchanged.
* If only 0 and 1 were read, move the larger law's positive atom from $y$ to $y+\epsilon$ while reducing its mass to keep the first moment and adding the removed mass at zero. This strictly increases the integral by strict convexity. Here $y<1$.

The original smaller law still fits. In every case the target ratio strictly increases, contradicting optimality on that record. For a three-visit optimum the first two arguments force both low moments, and the third one also applies if the extra address is slack by taking the perturbation small. Thus on this run a high contact is necessary. For a pure interior step away from ties its index is forced. The [pinned endpoint](campaign61_diagonal_skip.md#even-an-adaptive-reader-has-to-visit-those-three-heights) uses a separate moving-record argument. At a blend, either high address works on the equality branch of our adaptive rule. A single fixed three-address linear reader would contradict the earlier uniqueness theorem.

## Unequal precision and the date of the decision

Keep $x,y,r=(x+x^j)/(y+y^j)$ fixed and vary the common factor $c$ of the opposing laws slightly in either direction. Give the larger law mass $cr$ at $y$ and $a=1-c/(1+x)-cr/(1+y)$ at zero. Give the smaller law mass $c$ at $x$. Use allowances
$$
 \delta_0=a+cr-c,\qquad \delta_i=c(x-ry)\quad(i>0).
$$
All tight signs and high feasibility persist by scaling. The new comparison threshold is $(x(1+x)-\delta_1)/(1+x+\delta_0)$. Strict endpoint bounds persist. Thus three visits still attain the exact new error $1-2c/(1+x)$, and two still fail. The allowance at zero moves in the opposite direction from all the others.

For a concrete common-history test take horizons $k-1,k$ for $k\ge5$ and equal noise just inside the blend near its pure $k-1$ end. Removing $k$ extends the pure $k-1$ solution a little beyond this end. Indeed increase $y$ slightly with $u=u_{k-1}(y)$, dropping the sole constraint that tied at $k$. All remaining inactive inequalities are strict. Continuity and injectivity of the pure noise from LXII give a nonempty interval on the higher noise side. Thus the shorter menu has an optimal linear rule using $0,1,k-1$. Its value is strictly worse than that of the longer one by uniqueness of the four-term linear optimum on the blend. The two visits $0,1$ serve both horizons. Disclosing the menu at this point still costs just three visits. If the third must also be legal before disclosure, three cannot guarantee the better value on the longer menu, since all three lie in the shorter menu. Four visits suffice, retaining the shorter answer and buying the other high moment only where needed. This is a joint sharp decision date for a pair of genuinely different optima.
