# Three rotating intervals and one multiplication

[Joint 4](campaign62_plan.md) · [Prediction](campaign62_aperture_forecast.md) · [Instruments](sixtytwo/aperture.py) · [Data](../artifacts/campaign62/aperture.json)

**The uniform deadline for three active intervals is thirteen.** Twelve traces can agree exactly, even though the masses of the regions where one endomorphism splits the observations differ. A single bit about first-return support resolves a twelve-report tie. The construction below connects angular measurement, a trivalent graph of return times and a second flow of widths. The last sections change the target from an idempotent to a product, then charge for the missing orientation on two physical instruments.

## Only twice as many odd gaps as intervals

Use the [population trace](campaign61_aperture.md) under a circle rotation and at most $k$ disjoint active intervals. Write $L_j$ for Haar mass inactive at positions 0 through $j$, $L_{-1}=1$, $q=L_0$, $P_t=L_{t-2}-2L_{t-1}+L_t$. The observer measures $d_j=1+2L_{j-1}+5L_j$. One endomorphism must commute throughout the whole dated list. The masses of possible proper splittings on the real and complex charts at $j$ are $L_j$ and $2L_{j-1}-L_j$.

**At most $2k$ different odd first-return times have positive mass.** This improves the [all-label argument](campaign60_aperture.md#how-topology-restores-or-destroys-the-deadline). Approximate first by irrational rotations and endpoints with no two in one orbit. Each positive-mass finite return remains present under sufficiently small perturbation, since all start and intermediate tests hold strictly on a nonempty interval. It therefore suffices to prove the restriction on any finite sublist for generic placements. Accidental tangencies or a never-hit population in the original problem cause no difficulty.

Each of the $2k$ boundary points has a first backward hit in the active interior. These hits are distinct and split the active intervals into $3k$ pieces, counted with multiplicity even if some return labels agree. On either side of a cut let one branch first reach the corresponding endpoint after $a$ steps and return there on its interior side. Let $b$ be the first return time of the piece touching that endpoint on its active side. The exterior side of the cut returns after $a+b$ steps. Indeed the endpoint itself enters the active interior after $b$ forward steps, meeting no other endpoint. Those same $b$ steps therefore work from the adjacent exterior points too. This also proves local constancy away from the listed cuts, since a boundary crossing before a first return would have had one of the specified backward hits.

At each cut count its two adjacent piece ends and the active end at the associated boundary. The **three labels are $a,b,a+b$** in some order. At most two are odd. Each of the $3k$ pieces contributes exactly two ends to the full tally, including a piece meeting two boundaries. Thus at most $2k$ pieces are odd. For a finite polygon this proof transfers by the same perturbation, preserving all positive-mass labels. Simply observing the number of cuts misses their addition law.

For two widths giving the same traces through $m$, label the larger width B. Then $\Delta L_j=(-2/5)^j\Delta q$, so $\Delta P_1=-12\Delta q/5$ and $\Delta P_t=(49/25)(-2/5)^{t-2}\Delta q$ for $t\ge2$. Every odd time up to $m$ must occur in A. Consequently **$4k+1$ readings suffice**, in particular thirteen for three intervals in place of seventeen. At $4k$ readings A would already spend its whole odd allowance. Any longer odd return in A, even with arbitrarily small positive mass, rules out such a collision. In the generic saturated case each cut has exactly two odd labels, so each even time is a sum or absolute difference of two of those odd times. This gives a bounded list for the *unobserved* tail as well. If a nongeneric history already has $2k$ distinct odd labels, perturb while keeping any specified further finite return. The same restriction follows on each such return.

The estimate gives an explicit robust decoder. Start the linear recursion for $L_j$ at a trial value $x$ for $L_0$. Each odd $P_t(x)$ is affine decreasing. Take the **smallest of its roots** over odd $1\le t\le4k+1$. Every true return is nonnegative, and at least one of these odd returns vanishes, proving exactness. With individual trace errors $\le\eta$, at fixed $x$ the recursion changes each mass by at most $\eta/3$ and each return by at most $4\eta/3$. The slopes are unchanged. A first bound for the width error is $\frac43\frac{25}{49}(5/2)^{4k-1}\eta$ for $k\ge1$, even with a change of minimizing root.

The earlier ratio tests themselves fail with three intervals. At step one on 19 cells activate $0,1,4,9$. The odd first returns include 1,3,5 yet $2L_7>L_6$. At step two on 21 cells activate $0,3,4,5,12$. Even 2,4,6 occur yet $2L_7<L_6$. The checker uses actual translates and compares every discrete start against Haar lengths, keeping the three components at each test. A ratio reversal by itself is insufficient to exhibit two distinct laws with the same seven traces.

## The three-interval deadline and rounding constant are both sharp

The smallest odd root formula simplifies the proof of stability as well. If the individual trace errors are at most $\eta$, the error of $L_j$ at fixed trial width is at most $(1-\rho^j)\eta/3$ for $\rho=2/5$. For odd $t\ge3$ sum those bounds at $t-2,t-1,t$ with multiplicities 1,2,1. Dividing by the root slope bounds its error by
$$
 \left(\frac{4}{3(1+\rho)^2\rho^{t-2}}-\frac13\right)\eta .
$$
At $t=1$ the bound is $\eta/12$. The minimum operation preserves the largest bound. For three intervals use $t=13$. The decoder has **sharp width error constant $406892679/25088$** in the maximum norm, and exact recovery can require all thirteen reports. Later optical calibration and finite-sample confidence are separate questions.

Here are two independent pairs of physical histories. All endpoints are half-open in integer cells on the circle of circumference $N$. Divide both positions and measurements by $N$ to give actual rotations and Haar integrals on the unit circle. Use all starts, with no restriction to a single orbit.

| Experiment | Row | $N$ | Step | Three active arcs |
|---|---|---:|---:|---|
| Deadline | A | 17171489102 | 7239253008 | [0,844596250), [4376491586,5323613672), [7069349232,7825190508) |
| Deadline | B | 17171489102 | 8127895176 | [0,76562500), [1831083900,1908010176), [12286712641,14436642852) |
| Stability | A | 28618203522 | 12065020272 | [0,1407601878), [7293960302,8872371672), [11781947664,13041557684) |
| Stability | B | 28618203522 | 13546040376 | [0,127570716), [3051756324,3179866432), [20477168663,24060218428) |

In the first pair $N\Delta q=244140625=5^{12}$, $N\Delta d_1,\ldots,N\Delta d_{12}$ are all zero, and $N\Delta d_{13}=100352$. In the second $N\Delta q=406892679$ and the thirteen trace differences times $N$ alternate $25088,-25088,\ldots,25088$. Take their midpoint as a common rounded report to prove optimality against every decoder, using half this maximum difference as observation error. To verify either pair, cut the circle at each endpoint translated by $-j$ steps through the desired horizon. In each resulting half-open cell use the left endpoint as start, add its cell length to each surviving $NL_j$ and take $Nd_r=N+2NL_{r-1}+5NL_r$. Even through date 17 this requires at most 109 cells.

Twelve exact reports still leave **at most two** candidate widths. In an interior member of three distinct solutions every return through 12 would occur, violating the nine-piece bound. In a collision the smaller width has all six odd returns, the larger all six evens. They cannot both have the six odds, so one bit observing full odd support suffices. Interestingly both must admit a real splitting of positive measure at the twelfth date. Indeed $L_{11}$ in A is positive by its strict excess over B. Return 13 is impossible in A by saturation of the odd count. Thus $L_{12}$ in A cannot vanish, and $L_{12}$ in B is strictly larger. **Existence** at this date can therefore be known while the mass is ambiguous.

### Finding the polygons from a graph of returns

This construction uses the same local conservation law twice. The short verification by actual translates above is independent of the search and requires no completeness claim about its graphs.

1. At each cut, two pieces touch the cut and one touches the associated boundary. Orient each piece in the direction around the circle. Identify the vertex of its endpoint with the corresponding cut, including for the external endpoints. At a left boundary the two starting pieces have labels $a,b$ and the ending piece has label $a+b$. At a right boundary reverse those arrows. Thus first-return **times** form an integral flow on a trivalent graph with $2k$ vertices. Odd edges alone form cycles. In A try all six required odd labels exactly once and fit the three even transitions to make a positive flow. For B one convenient graph starts with the six distinct even weights on a tetrahedron. Replace one vertex by a triangle with three odd weights flowing around it.
2. Recover the order of the translated pieces. Give a piece $e$ of time $t$ a stack with levels $0,\ldots,t-1$. At each vertex choose which shorter piece represents $a$. Align the stack of time $a+b$ with the two successive stacks of times $a,b$. This is a true geometric neighbour rule. The first $a$ translates stay adjacent up to reaching the boundary, and the remaining $b$ translates stay adjacent to translates of the piece starting or ending there. Equate each incoming level's clockwise neighbour with its aligned outgoing level. Keep a single circular order of all levels, requiring three active components at level zero. The same choice on the tops, shifted forward once, must partition the three active components again. If a translation fails the actual cut test, reject the order.
3. For each piece record the component of departure and of arrival. Its **width** now flows on this second graph. There are two independent balance equations per polygon. A piece of width $w$ and time $t$ contributes $w(t-j-1)_+$ to $NL_j$, including $j=-1$, since its $t$ levels are disjoint. Stack lengths therefore give linear measurements even before reconstructing the step.
4. The retained times in stack order are $1,2,3,5,7,8,9,11,16$ and $2,4,6,8,10,12,15,5,17$. The two graphs and order choices are in [CHARTS](sixtytwo/aperture.py). Solve eighteen linear equations on the eighteen positive widths. Use the four component balances, equal circumference, $N\Delta q=1$ before scaling, and the twelve prescribed trace differences, either zero or alternating with absolute value $25088/406892679$. Clear denominators. In the first pair the widths in stack order are

```
A   585937500   755715836  191406250  107551276  4900000  62352500     784000     125440  838786810
B  1234231461    76562500   12250000   64312500   313600     50176  419362685   76926276  419409789
```

The [producer](sixtytwo/aperture.py) reconstructs the circumference, endpoints and step from each placement, checks every adjacency within each tower and the same component labels at departure and arrival, then verifies all return masses from scratch through time 17. This provides a concrete inverse from two sparse incidence graphs to an actual circle motion. Forgetting the ordered tower levels would leave only a flow relaxation. Conversely the physical collision certifies attainability of the odd-root decoder's worst case.

## The same boundary, the same projector, opposite products

Start from [the twelve-cell transport](campaign61_aperture_transport.md). To give **three** active intervals take the original interval of width $w/12$, $w=1,2$, and its translates by thirds. Keep the native motion $1/3$. A whole active sector now sees both extra pairs immediately, a free one never sees them. Thus $L_j=1-w/4$ at every date. For a reference and its translate the common legal sectors remain precisely those avoiding both sets of active residues modulo four. This realizes the [Niven angle table](campaign61_aperture_calendar.md#an-angular-placement-from-a-physical-probe) on every raw start. No initial position is reset.

Keep the actual real Cayley multiplication $m$, unit, metric, boundary involution $F=\mathrm{diag}(1,1,1,1,-1,-1,-1,-1)$, native edge transport $T\otimes F$, and prescribed image $H=\langle 1,e_1,e_2,e_3\rangle$. Let $S$ reverse $e_3,e_7$ and fix the other basis vectors. On the second history use
$$
      m_u(x,y)=S^u m(S^u x,S^u y),\qquad u=0,1 .
$$
This is a change of **law in the fixed ambient coordinates**. The second history's left multiplication controls use its own law. Their generator lines are simultaneous orthogonal conjugates up to sign, so every individual commutant trace is identical and the unital projector onto $H$ is unchanged. The fixed $F$ preserves both products since it commutes with $S$. On a common free sector the projector commutes for both histories, also after the same strip smoothing on the scalar algebra. The geometric spectrum in [LXI](campaign61_aperture_transport.md#equal-heat-at-every-scale-and-different-attainable-products) is literally unchanged. One may keep the binary metric parameter $\rho$, Haar energies $b^{2j}$ and trace weight $t_0$ arbitrary and fixed, giving sector trace $t_0$, base Hausdorff dimension $1+\log 2/(-\log\rho)$ and counting exponent $1+\log 2/\log b$. This is a measured family. A sharp sector still cannot be a continuous pointwise projection on a connected circle.

Require now **one product on the same parallel operands** agreeing with both installed laws. For $u=0$ the full quaternions on $H$ work. For $u=1$ the restrictions to $H$ are opposite products. For imaginary vectors the residual is twice their vector product. Any common unital real subalgebra therefore has imaginary dimension at most one, with equality attained by $1,e_1$. Around three edges every parallel vector is fixed by $F$, so leaving $H$ cannot restore the missing parallel multiplication. The checker verifies the product tensors directly. A free independent relabelling of the two operands' frames would erase this distinction. Observing the full signed generator matrices would also reveal it.

### A marked contact and its actual bilinear cost

In $\langle e_2,e_3\rangle$ left action by $\cos(t)+e_1\sin(t)$ under these laws is the ordinary rotation $R_{(-1)^u t}$. The factor $e_1$ is fixed in both. Measure against $e_3$ after starting with $e_2$. With $t=\lambda z^k+O(z^{k+1})$, $\lambda\ne0$, one common signed gain for the two histories, the first useful coefficient is at order $k$. The two coefficients are $\lambda$ and $(-1)^u\lambda$. Their ratio decides the common multiplication. Either one alone with gain of unknown sign can conceal $u$ on its whole curve. Squaring both removes the distinction at every order. A marked positive gain on the second history would suffice alone. This is a physical contact model with one unobserved scalar. It requires no general assumption that unlabelled spectral jets recover frames.

In the [three by two by three gadget](campaign58_turns.md#moving-all-nine-sites-at-once) take arbitrary matrix operands $A,B$. The zeroth coefficient is $AB$ and the calibrated first visible coefficient is $(-1)^u\lambda AJB$ for the quarter turn $J$. Their span supplies every rotation on that plane, so the exact installed cost at this deadline is the historical **24 real scalar products** for the rotation family, assuming free linear readout after calibration. Higher coefficients in this contract introduce no additional bilinear form. This reduction works both ways by evaluating two independent angles. Replacing the hidden sign by a reflection of the *input* is a different demand. Keeping rotations and that reflected family costs 36 by the full four-dimensional middle span. The checker evaluates $t=2\arctan(g z^k)$ on integer operands through orders 1, 3 and 7 with positive and negative gains, checking both leading signs against a separate rational rotation at $z=1/2$. No robustness of an ill-conditioned identification of $\lambda$ is assumed.

## One false Niven reply

Couple the hidden law to the same $u$ at the physical 55 probe. Keep the [LXI paid calendar](campaign61_aperture_calendar.md), fixed purchases and one advancing primitive point. One arbitrary false answer may occur anywhere, with location unknown. Take the earliest first act, then either allow moving sectors or require the original sector to support the optimum width later. The stronger final answer also tells whether the full quaternion multiplication works. At odd multiplicity the minima are

| Task | First date | Cost | First cheapest later date and cost |
|---|---:|---:|---:|
| Narrow sector | 5 | 10 | 7 at 9 |
| Safe through widening | 5 | 12 | 5 at 12 |
| Width and sector | 11 | 21 | 11 at 21 |
| Same with sector retained from 5 | 11 | 26 | 13 at 21 |
| Common product with relocation | 11 | 30 | 15 at 26 |
| Same with sector retained from 5 | 11 | 30 | 17 at 26 |
| Same with sector retained and a trusted late marked coefficient ratio | 10 | 22 | 13 at 18 |

Here a changed reply on a paid binary row may be replaced by the opposite physical value. An out-of-alphabet reply can be coerced to either bit. The script replays actual choices for two multiplicities, grouping all histories in each Hamming ball of radius one and requiring a **whole intersection** of the legal sector sets. Prefix safety and final feasibility are each necessary even with a common error because an arbitrary prefix error can be followed by honest replies. They suffice because the safe choice on the prefix is legal at the actual optimum width for every surviving history.

### Why the erasure prediction happens to work

More generally $e$ lies cost exactly the same count conditions as $2e$ erasures in the four tasks with no extra announcements. Write $i,j,l,d$ for numbers of $A,B,C,D$ probes. Agreement after deleting $2e$ rows is necessary for two Hamming balls to intersect. Several balls might still fail to share one centre. For the width and product goals any incompatibility is already witnessed by a pair. With fixed width the wide choices are $\{2,3\},\{3\},\{2\}$, and there is only one narrow optimum. For future safety without saying the width, the additional set $\{1,3\}$ also leaves only pair obstructions. A pair within distance $2e$ has a common received word.

The first narrow sector alone has a **triple** obstruction at phases 1,2,3. If $j+d+\min(i,l)\le2e$, hold the more frequent of $A,C$ fixed. The remaining variable observations consist of $p=j+\min(i,l)$ copies of $y$ up to complements, and $d$ copies of $D$. Phases 1,2,3 give exactly the three corners $(1,1),(0,1),(1,0)$. Take $\lceil p/2\rceil$ ones in the first block and $\lceil d/2\rceil$ in the second. Its distance from each corner is at most $\lceil(p+d)/2\rceil\le e$. Thus the whole triple really does survive a single damaged transcript. Conversely the two effective bits $y,D$, or either one alone, permit the common narrow decision, so a failed decision requires a clash on every possible source of both. Equivalently in an incompatible triple every position except possibly one of the $A,C$ groups is nonconstant. To exclude a triple directly, the histories of phases 2 and 3 differ on $y,D$ and at least one of $A,C$, giving distance at least $p+d$. This proves sufficiency without assuming that three arbitrary binary balls have the pairwise intersection property. At one lie the computation checks all 256 capped count vectors per task. Copy counts above three never change the compatible subsets.

## A bounded movement in the Gaussian shell

Use the supplied folded split angles $a_i\in(0,1/2)$ and the [rational independence](campaign61_aperture_moves.md#when-only-separate-moves-are-legal) of $1,a_1,\ldots,a_n$. Let an unknown law assign probabilities to **ordered** pairs $(i,j)$, allowing repetition. At first observe the distribution of $\cos(2\pi(a_i-a_j))$, even granting all integer harmonics of this difference. The nonconstant values identify precisely the unordered off-diagonal pairs. All diagonal masses coincide in one bin. This follows by independence from the coefficient lists $\pm(e_i-e_j)$.

Now permit one advance of the **first** angle by its own increment if $a_i\le\Delta$. The instrument carries out the threshold locally. The receiver gets only the new population distribution, in addition to the previous distribution, with no row labels and no need to match individual samples. Every moved signature $2e_i-e_j$ has coefficient sum one, so even up to sign it collides with no old signature and uniquely names its ordered pair. This charges one actual angular step on the moved rows. Independent cuts at arbitrary angles are not available.

If $m$ angles remain unaffordable, subtraction leaves exactly their old unsigned problem. With no separate marginals the kernel dimension is
$$
 \binom m2+\max(0,m-1).
$$
Hence the movement threshold is the **second largest angle**. If both marginals are known, the remaining off-diagonal perturbations are skew, and equal row and column sums force zero diagonal and divergence zero. The surviving cycle dimension is $(m-1)(m-2)/2$ for $m\ge1$, zero at $m=0$. Now the **third largest angle** suffices. A directed triangle minus its reversal on the lost sites, added in small amounts to an interior law, is the sharp obstruction. Thus a circulation is invisible after retaining both marginals and every unmarked scalar harmonic. The first accessible signed displacement of one vertex exposes it.

For all 80 split directions through norm 1,000 the instrument has 3,161 initial bins and 6,400 advanced bins with full movement. The [same integer angle enclosures](campaign61_aperture_moves.md#angular-average-and-check-on-the-supplied-prime-law) leave minimum within-list folded separations over $10^{11}$ ticks against fewer than $10^4$ ticks of uncertainty. Choosing the third-largest budget leaves two unadvanced angles, hence a two-dimensional residual without marginals and none with both. This experiment separates distributions, without deriving a statistical sample complexity or a prediction about future primes.
