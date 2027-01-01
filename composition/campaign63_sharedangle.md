# Can we buy the zero once?

[Forecast](campaign63_forecasts.md) · [Single norms](campaign62_angular.md) · [Joint computation](sixtythree/sharedangle.py) · [Optima](../artifacts/campaign63/sharedangle.json) · [Tower](campaign62_atc_context.md) · [Section checks](sixtythree/carry.py) · [Finite values](../artifacts/campaign63/carry.json)

## One angular reference on two shells

A subject has the same square fraction $w$ in the Gaussian and hexagonal experiment at each of 13 and 37. The receiver knows the norm of every draw and the two exact marginal laws. Each subject has one unknown rotation, stable across both norms. Motion by at most $\epsilon$ per sample can still depend on the draw.

**The first collision still occurs at $11.45566846^\circ$.** Moreover every pair that could collide at 37 at that budget still collides. The expected gain from a second shell fails. With a fixed zero relative to the other hypothesis the threshold is instead $22.911337^\circ$ to the shown precision. Necessity follows already at 37. Sufficiency follows by taking the endpoint couplings at each norm, which need no rotation in the fixed case.

For the free zero, consider weights $x<y$. As in the single-norm proof, common displaced observations are equivalent to two feasible transport problems on the projective circle. The same interval of width $4\epsilon$ must contain all the used differences at **both** norms. Its midpoint gives the relative rotation. Every compatible pair of source points can then be moved to a common midpoint. The two transports need only share their angle and their mixture weights.

Combine both lists of projective differences at the common scale $16\cdot13\cdot37$. There are 72 labels. For each interval start add edges by increasing angle. Intersect the two lists of 1,023 subset cut inequalities with $0\le x\le y\le1$. They have integral coefficients and the successive vertices are rational. The shortest feasible interval has endpoints among the labels. Compare its cosine in $\mathbb Z[\sqrt3]$ after multiplying by the square of the common scale. There are exactly two winning intervals, reflections. One starts at zero and the other ends there. The exact error in radians is
$$
 \tfrac14\arccos\left((8003840+19209216\sqrt3)/7696^2\right).
$$
Both polygons have vertices $(0,0),(1/4,5/8),(1,1)$. Thus **an independent rotation per shell would buy nothing more at that budget**. Forgetting the 13 data bounds what that relaxation can do. The [colouring proof](campaign62_angular.md) transfers unchanged, giving a continuum of messages on real weights and $1+\lfloor3N/8\rfloor$ on the $N+1$ point uniform grid. An additional constraint can be redundant for every pair even though it has nontrivial resolving power on its own.

## A clock chosen before its carry

Translate the $N=\varphi(p^a)$ units by $B$. Suppose the low part $c=B\bmod p^a$ is known at **decoding**. The next digit $B_a$ multiplies the observed mean by $\zeta^{B_a}$ for $\zeta=e^{2\pi i/p}$. List the old units from largest to smallest. Their first $C=c-\lfloor c/p\rfloor$ positions carry. Every count $0,\ldots,N$ occurs. A lift supplies one high digit per position. In the corresponding phases $w_j\in\mu_p$ the known calibration factor is
$$
 M_C=(\zeta\sum_{j\le C}w_j+\sum_{j>C}w_j)/N .
$$
A single reactive section takes $\zeta^{-1}$ on the prefix, one elsewhere, and gets magnitude one. This requires knowing the low part **at installation**. It is necessary up to a global rotation for magnitude one by equality in the triangle inequality. If using a fixed menu and selecting its best entry after disclosure, exact magnitude one therefore costs $N$ sections, identifying counts zero and $N$. A uniform average over even just the constant shifts of one section makes the entire digit law uniform. No choice of subsequent Fourier mode recovers the missing digit from that averaged law. The section must be marked.

### For odd primes the ordinary section is minimax

For a single section chosen before $c$, the optimum of $\min_C |M_C|$ is **$\cos(\pi/p)$**. A constant section attains it since $N$ is even. To prove necessity put $s=\sin(\pi/p)$ and $b=\cos(\pi/p)$. The polygonal path from $M_0$ to $\zeta M_0$ must cross a separating ray between successive nearest-root sectors, or pass through the origin. In the latter case one endpoint of the crossing step has norm at most $s/N\le b$. In the former, in axes along and across that ray take the nearer endpoint of the step. Its distance to the intersection is at most $s/N$. A nonpositive axial projection therefore gives norm at most $s/N$.

For positive projection the transverse magnitude is at most $s/N$. If all $N$ terms are at the two neighboring roots the transverse sum before normalization is a multiple of $2s$, so is zero. Otherwise the projection is at most $b-(b-\cos(3\pi/p))/N=b-4s^2b/N$. Its deficit in squared projection is at least $4s^2 b^2/N\ge s^2/N^2$. The transverse coordinate cannot compensate. This upper bound allows *all* heterogeneous initial high digits. A positive magnitude gives distinct noiseless phases and guarantees nearest-phase recovery for complex error strictly below that magnitude times $s$.

### Every binary price

For $p=2$ let $k$ preset sections be available. The best guaranteed **largest** magnitude after choosing the section using $c$ is
$$
 1-\frac{2}{N}\left\lfloor\frac{\lceil N/k\rceil}{2}\right\rfloor .
$$
This includes the single-unit case. On the count circle modulo $N$, a prefix-cancelling section centered at $r$ gives $1-2\,\mathrm{dist}(C,r)/N$ in magnitude. Taking centers $\lfloor jN/k\rfloor$, $0\le j<k$, attains the formula.

Conversely, fix a positive attainable threshold $h$. For any one section the signed numerator at $C+N$ is the negative of that at $C$, and each step changes it by two in absolute increment. If it reaches $Nh$ in magnitude, traverse one full turn from that position. At least $Nh-1$ distinct intermediate positions have magnitude **strictly** below $Nh$. Thus one section covers at most $N(1-h)+1$ positions. Put $h=1-2r/N$ and require $k(2r+1)\ge N$. This proves the matching bound even if the high positions fragment. In particular one preinstalled chart fails completely at every even $N$, two guarantee $1/2$ for $N\ge4$ and one reactive chart achieves one. The menu prices refer to this scalar reading, with no free access to individual units. The finite replay enumerates every section for small odd and binary towers and verifies the circular constructions through 64 units.

### The full price for every prime

For $k$ preset sections, buy the option of using the best **one** after disclosure, without access to individual units. Put $r=\lfloor\lceil N/k\rceil/2\rfloor$. The optimum worst-case amplitude is exactly
$$
 \boxed{H_p(r)=\sqrt{1-4\sin^2(\pi/p)\,r(N-r)/N^2}} .
$$
A section cancelling the prefix at count $d$ gives $H_p(\mathrm{dist}(C,d))$ on the count circle modulo $N$. The remaining $|C-d|$ phase discrepancies all have the same sign. Taking centers $\lfloor jN/k\rfloor$ for $0\le j<k$ attains the formula by their maximum gap.

Here is a common obstruction for **all** primes that also explains the binary case. For $r=0$ the upper bound is immediate. Suppose every count could enjoy strictly more than $H_p(r)$. Among the $N$ terms of a winning section at least $N-r+1$ must then equal a single root. Indeed with counts capped at $N-r$, the sum of their squares is at most $(N-r)^2+r^2$ by concentrating as much as possible. At least $r(N-r)$ unordered pairs differ, and each costs at least $4\sin^2(\pi/p)$ in the identity $N^2(1-|M_C|^2)=\sum_{i<j}|v_i-v_j|^2$ for the current terms.

Extend a section by multiplying its entire list by $\zeta$ after each turn. The good positions repeat with period $N$. If it is ever good, one full turn later its unique majority has changed. Between two successive good positions where this happens, at least $N-2(r-1)$ single replacements are necessary. Consequently at least $N-2r+1$ positions per turn fail, leaving at most $2r-1$ good positions for that section. Yet $k(2r-1)<N$. This proves optimality even if a section has several disjoint good intervals.

For two, $H_2(r)=1-2r/N$. One preinstalled section fails completely at every even $N$, two guarantee $1/2$ for $N\ge4$ and one reactive section achieves one. For prime three and six units the best values with one, two and three sections are $1/2,\sqrt{7/12},\sqrt{7/12}$. Direct substitution gives $r=1$ for both two and three, confirming that extra sections can be redundant. The [finite replay](../artifacts/campaign63/carry.json) enumerates all initial sections on seven small towers, maximizes over unions of their threshold sets for **every** menu size and independently recovers the predicted values. This discrete obstruction explains why the zero of the angular instrument and the phase of a carry cannot simply be charged per use.

## A stronger reduction and the price of a common choice on two towers

The majority argument can be sharpened considerably. **Every section is dominated at every count simultaneously by one prefix section.** Indeed for even $N$ some count $c_0$ has no strict majority. Otherwise the majority would have to change at a single step on the way to its rotation, impossible when replacing just one entry. At circular distance $d$ from $c_0$ each root has multiplicity at most $N/2+d$. The squared-distance identity above bounds the amplitude there by $H_p(N/2-d)$. That is the amplitude of the prefix centered exactly opposite $c_0$ at **every** count. The one-unit case is immediate. The replacement thus works for any monotone objective on count amplitudes with uniform unit masses, varying thresholds and coupled menus, provided only amplitudes matter. It does not preserve the phase itself. For instance a constant global rotation changes every phase at identical magnitude.

Now use **one menu index** to select a section on each of two independently translated towers. Both low parts are disclosed before selection. Require amplitudes at least $H_p(r)$ and $H_q(s)$ on the two channels with $N,M$ units. The primes can agree. Each entry then covers at most a rectangle on the two count circles of lengths $a=\min(N,2r+1), b=\min(M,2s+1)$, and any such rectangle is attainable. Write $m=\lceil N/a\rceil$, $n=\lceil M/b\rceil$. The exact number of synchronized choices is
$$
 \boxed{K=\max\left(\left\lceil N n/a\right\rceil,\left\lceil M m/b\right\rceil\right)} .
$$
Each first coordinate needs at least $n$ covering rectangles and each second coordinate at least $m$. Count the two kinds of incidences for necessity.

For sufficiency set $u=\lfloor Ka/N\rfloor,\ v=\lfloor Kb/M\rfloor$. Then $u\ge n$, $v\ge m$ and $uv\ge mn\ge K$. For $i=0,\dots,K-1$ start rectangles at
$$
   (\lfloor iN/K\rfloor,\ \lfloor i v M/K\rfloor\bmod M).
$$
Any specified first coordinate lies in the first intervals of at least $u$ consecutive indices cyclically, by counting integers in a half-open interval of length $Ka/N$. Lift their second starts to integers. Consecutive gaps are at most $\lceil v M/K\rceil\le b$, and after $u$ increments the start has advanced by at least $M$. The corresponding $u$ intervals cover the second circle. This also handles duplicate starts, unequal heights and a full-circle threshold.

On two independent binary towers of eight units each require magnitude $3/4$ on both. Separate menus have three choices apiece. All nine pairs are unnecessary. **Eight suffice and are necessary**, starting at $(i,3i\bmod 8)$. Mere area would give only $\lceil64/9\rceil=8$ here. On ten by ten with intervals three by three the area bound is twelve and the product is sixteen, while the exact cost is **fourteen**. Both circles can be realized by independent translations at eleven. The second coordinate of the construction then advances four indices on the fourteen-position menu.

Thus a nonlinear search over all lifts reduces first to a pointwise replacement and then to a sharp incidence count. In the reverse direction, to disprove an alleged improvement it is enough to find a single overloaded slice. This is a joint application of the [stock constraints](campaign63_survive.md) and [geometric reading question](campaign63_plan.md) where both lower and upper bounds survive the move. The decision is taken once after both disclosures. Separate indices, coherent sums of readings and a common hidden translation across different depths give other problems.

## Where the slice bound fails

Continue at eight positions and radius one on each circle. A synchronized entry covers a translate of $\{-1,0,1\}^d$ on $(\mathbb Z/8)^d$ in count coordinates. For $d=1,2,3,4$ the respective exact prices are
$$
                       3,\quad 8,\quad 24,\quad 64 .
$$
Taking products gives the last two upper bounds. The four-dimensional lower bound follows at once from the third by slicing, $3K\ge8\cdot24$. At three, slicing alone gives only $3K\ge8\cdot8$, or $K\ge22$. Here is an obstruction from trying to synchronize equalities in **two directions**, followed by a small finite certificate.

An optimal cover of the square by eight small squares must have exactly three intervals through each first coordinate. Counting centers in three consecutive positions and subtracting adjacent counts shows that the center counts are 3-periodic, hence constant modulo eight. Similarly on the other axis. The centers are therefore the graph of a permutation. Three consecutive values of that permutation have circular gaps $2,3,3$, since intervals of length three must cover. Two consecutive values cannot be at distance two. The remaining member of a covering triple would then be unique, forcing the preceding and the following values to be the same. Hence the permutation steps by three, always in the same direction to avoid repetition. Every optimal square cover has centers
$$
                   (j,b+3e j),\qquad e=\pm1 .
$$

Suppose 23 cubes suffice, padding a smaller cover if necessary. Write $G_i$ for the number meeting slice $x=i$. Since $G_i\ge8$ and $\sum G_i=69$, at least three slices are optimal. The same holds for $y,z$. Every layer has positive multiplicity since
$$
           \#\{\text{centers at }x=i+1\}=G_i+G_{i-3}+G_{i-6}-23\ge1 .
$$
On an optimal $x=i$ slice, any contributing cube with $y$ center $t$ has $z$ center $b_i+3e_i t$. On an optimal $y=j$ slice the corresponding graph gives $c_j+3f_j s$ for $x$ center $s$. Along the intersection, the same three $z$ centers occur in both descriptions. Their middle member in the step-three progression is unique, opposite the gap of size two in the circular ordering. Consequently
$$
                b_i+3e_i j=c_j+3f_j i\pmod8 .
$$

Two optimal $x$ slices at distance one or two must have different signs. They share a cube by positivity of the overlapping layers. Equal signs would therefore imply identical intercepts, contradicting the displayed equation. This shows both signs occur on every axis. Two equal signs on different optimal slices thus require the indices to be antipodal, by subtracting at two $y$ slices of opposite signs.

Adjacent optimal slices are impossible. They share cubes in two center layers. In the first optimal slice the shared cubes have distinct $y$ centers. Since the slopes differ, their two graphs intersect at most twice and then at antipodal $y$ values. Thus these cubes meet six $y$ slices including some optimal $y=j$. A cube there with centers $(s,t,z)$ satisfies $e_i(t-j)=f_j(s-i)$ by the intersection equation. Subtract for the two adjacent $x$ slices. The left side is even and the right side odd.

It follows that any three chosen optimal slices on one axis can be translated to positions $0,2,4$, with equal slopes at 0 and 4 and opposite slope at 2. Indeed two must be antipodes and the third cannot neighbor either. The intercept at 4 differs by four from that at zero. Apply this independently to all axes.

The [finite check](sixtythree/tori.py) now uses only $2\cdot8^2=128$ possible graph lists per axis. Compare every pair at the nine crossing positions. Use the inverse permutations where the other coordinate has to be read. Exactly **16** triples of lists pass all three comparisons. For each retain every one of the 512 candidate centers agreeing with the listed graphs in all optimal slices it meets. In every case **24 distinct centers are compulsory**. For each compulsory center the [certificate](../artifacts/campaign63/tori.json) gives a grid point in its box and in no other allowed box, encoded as $64x+8y+z$. This contradicts 23. The two-dimensional construction remains sharp on every individual slice. Assembling enough sharp slices on one geometry is the obstruction.

There is also a short bound on the number of cases. Write $p,q,r$ for the signs at zero on the three axes in order, reading $z$ from $y$, $z$ from $x$, and $y$ from $x$ respectively. Let $b$ be the common first two intercepts. The third is $-3pb$. At $x=2$ the first graph has sign $-p$ and intercept $b+6q$. At $x=2,z=0$ compare the two predictions for $y$ to obtain
$$
          3p(b+6q)=-3pb+6r\pmod8,\qquad
          3b+q=3pr\pmod4 .
$$
Each of the eight sign triples permits at most two values of $b$. The other intercepts are forced by crossing at zero and the antipodal rule. This independently bounds the list by sixteen. The test checks each private point directly against the allowed centers.

Even that excess does not change the rate. For $d$ independent circles the volume bound is $(8/3)^d$. Take $\lceil (d\log8+1)(8/3)^d\rceil$ independent uniform centers. The expected number of uncovered points is below one by the exponential bound on a missed point. The asymptotic price per circle in bits is therefore $\log_2(8/3)$, while the exact small products charge more. This illustrates how conversion rates can conceal compatibility losses visible at finite block length.
