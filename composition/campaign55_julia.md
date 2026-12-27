# LV pilot · A moving spiral as a periodic complex dynamical system

[Earlier loops](campaign54_flows.md) · [Integer jets and dimensions](campaign54_dimension.md) · [Ulam radii](campaign55_radius.md) · [Exact calculation](lv_pilot/julia.py) · [Archive](../artifacts/campaign55_pilot/julia.json) · [Tests](../test_lv_julia.py)

Two placements of the same given index list have identical Fourier power. With one fixed rule for coupling the map to the geometry, the same marked point belongs to the **Fatou set** of one period return and the **Julia set** of the other. The maps preserve the shortcut Collatz rule and arbitrarily many prescribed integer derivatives in their local coordinates.

A second observation recovers order. On any based word of east, north and southwest steps, full Fourier power and **one second derivative** of a specified return recover the entire word. This includes the walks that defeated power, every winding number and even directed edge counts together in LIV.

These are proposed measurements on supplied lists. For a supplied sequence of factor centres the inputs to this model are their known index positions and parent choices. The formulas use only that geometry. They carry over unchanged to lists of other kinds. A periodic list by itself specifies neither an entire map nor the coupling to a puncture. Both a new measurement and a control with that measurement disabled are essential here.

## The chart and the clock

Place the given entries as in [LIV](campaign54_flows.md#one-switch-with-the-entire-list-fixed). The first centre is zero. For entry $i_j$ placed relative to a chosen earlier entry $i_k$ put $c_j=c_k+S(i_j-i_k)$ in the fixed compass, writing planar points as complex numbers. Use the chronological visits as chart origins. Close the list by a specified edge and repeat the resulting $p$ edges. If the walk already ends at its start, the final copy of the origin starts the next period.

Phase $j$ uses local coordinate $z=Z-c_j$ and sends the global point $Z$ to
$$
 \Phi_j(Z)=c_{j+1}+H_j(Z-c_j).
$$
The phase is part of the state. The horizontal row $c_j+\mathbb Z$ carries local integer inputs. This is a skew product with a complex line at each phase. We do not interpolate the angular coordinate at a corner or identify the complex position of a label with its integer value.

For $b=n\bmod2$ the required local step is $T(n)=(3^b n+b)/2$. Put
$$
 F(z)=z+\tfrac14-(z/2+\tfrac14)\cos(\pi z),\quad
 h=\tfrac12,\quad u=z-h,\quad K=1+\pi^2/2.
$$
Choose any positive even $s$ above the required finite jet order. With real parameters $a>0,d$, use the entire function
$$
 H_{a,d}(z)= F(z)+e^{-s u^2}\sin^s(\pi z)
 \left[-\tfrac14+(a-1-\pi/2)u+
             (ad-\pi/2-sK/4)u^2\right].
$$
The correction vanishes to order at least $s$ at every integer. Thus $H_j(n)=T(n)$ and compositions preserve the corresponding jets of $F$ along every integer trajectory. The physical clock here advances by one shortcut per phase. On the marked section,
$$
 H_{a,d}(h+u)=h+au+ad\,u^2+O(u^3).
$$
Indeed $F(h)=3/4$, $F'(h)=1+\pi/2$, $F''(h)=\pi$ and the multiplying window starts with $1-sKu^2$. The quadratic correction cancels the contribution from its constant term.

Write $R_j$ for the composition of a whole period starting at phase $j$ in global coordinates. Each $c_j+h$ is fixed by $R_j$, with multiplier $\prod_i a_i$. The centres themselves also form a periodic orbit with multiplier $2^{-p}$ since local zero is fixed. With the phase included, these orbits visit every phase before returning.

## Five edges, one switch and a change of Julia membership

Use the [signed ray observation from LIV](campaign54_flows.md) at $P=3/2+i$ and $Q=5/2+i$. For each edge count upward crossings of the rightward horizontal ray as $+1$ and downward as $-1$, with the lower endpoint included and upper excluded. Neither mark meets an edge. Set
$$
 a_j=2^{b_j(P)-b_j(Q)},\qquad d_j=0.
$$
This uses positive real weights in place of LIV's unit complex weights. On return the multiplier is $2^{w_P-w_Q}$. Reversing the traversal inverts it. The product is unchanged by subdividing an edge away from the marks.

Take $(1,2,14,28,29)$ with parents at positions $(0,0,0,3)$ or $(0,1,0,3)$, counting from zero. The visits are $0,1,x+2i,3,4$ followed by the closing edge to zero. The **four open steps** of both have autocorrelations $(14,-2,2-4i,1)$. The angular test includes the closing edge.

| $x$ | Five crossing differences | Return derivative at $h$ | Result at phase zero |
| ---: | --- | ---: | --- |
| 1 | $0,0,-1,0,0$ | $1/2$ | Attracting, Fatou |
| 3 | $0,1,0,0,0$ | $2$ | Repelling, Julia |

Both local map sequences have least period five, witnessed by the unique exceptional multiplier. A single fixed centre translation or a phase-independent local map could not yield this comparison. With all $a_j=1/2$ and $d_j=0$ instead, the translations telescope and both returns at phase zero are the same fifth iterate, with multiplier $1/32$.

Here Julia and Fatou refer to the iterates of each **entire period return**, using the [normal-family definition in Bergweiler, §1](https://analysis.math.uni-kiel.de/bergweiler/papers/96.pdf#page=1). A fixed point with derivative of modulus below one has a small contracting disk. With modulus above one the derivatives of the iterates diverge there at the fixed point. Normality would give a subsequence converging spherically near the point. Since the values there are finite and fixed, convergence would be locally ordinary on a smaller disk, contradicting Cauchy's derivative estimate. No inference from a finite escape cutoff enters the argument.

## A quadratic observation for words with identical winding

Use the other [LIV experiment](campaign54_flows.md) with steps $v_j\in\{1,i,-1-i\}$ given by successive label gaps $1,3,6$. Set $d_j=\Re v_j-\Im v_j\in\{1,-1,0\}$ and use a common $a>0$. For a closed based walk the germ of the return at the marked point has
$$
 R_0'=a^p,\qquad
 \frac{R_0''}{2R_0'}=D_v(a)=\sum_{j=0}^{p-1} d_j a^j .
$$
Indeed a running linear and quadratic coefficient pair $(A,B)$ changes to $(aA,aB+ad_j A^2)$. Dividing yields the formula. For an open word use the same local composition between the two endpoint charts. The formula requires a marked start and fixed compass. A cyclic change of start can change the second derivative.

**Recovery theorem.** For any fixed length and positive rational $a\ne1$, the ordered observation $D_v(a)$ together with all complex autocorrelations $C_k=\sum_j\bar v_j v_{j+k}$ separates every word on this alphabet. Equivalently use the full function $|\sum v_j e^{-ij\theta}|^2$, which has these Fourier coefficients. The theorem includes words that are neither closed nor balanced.

Suppose two distinct words $v,w$ agree in power. Let $\ell,r$ be the first and last differing indices and $\delta=v-w$. If $\ell=r$, the difference polynomial has one term and cannot vanish at positive $a$. Otherwise
$$
 C_k(v)-C_k(w)
   =\sum_j\bar\delta_jv_{j+k}+\sum_j\bar w_j\delta_{j+k}.
$$
The largest possible lags in these sums are respectively $p-1-\ell$ and $r$, each with a single nonzero contribution. They must agree and cancel. Hence
$$
 |\delta_\ell|\,|v_{p-1}|=|w_0|\,|\delta_r|.
$$
Step lengths are $1,\sqrt2$. Differences have length $\sqrt2$ for the east/north swap and $\sqrt5$ for either swap involving southwest. The ratio $\sqrt{5/2}$ and its reciprocal are impossible ratios of step lengths. Thus the extreme coefficients of $D_v-D_w$ have the same absolute value, either two for both or one for both.

Remove the common initial power of the variable. In a reduced positive rational root the numerator divides the constant and the denominator divides the leading coefficient. Only $1,2,1/2$ are possible. At 2 a leading coefficient of magnitude two dominates the sum of all earlier terms in magnitude, since $2\cdot2^k>2(2^k-1)$. Reverse the polynomial to exclude $1/2$. This proves the claim without any assumption about the number of partners with equal power.

### Checks and costs

Choose $a=2$. All marked returns are repelling. The two words $116631363$ and $161316633$ from the [LIV archive](../artifacts/campaign54_pilot/flows.json) have the same directed edge multiset and the same power. They give $D=-301,-371$, with $R_0'=512$ in both. Even the entire winding field agrees since it adds edge contributions. At $a=1$ the observation is zero for every balanced word.

| Copies of each step | Words | Power classes | $D(2)$ classes | Largest class of $D(2)$ | Joint |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 6 | 4 | 6 | 1 | 6 |
| 2 | 90 | 51 | 64 | 3 | 90 |
| 3 | 1,680 | 856 | 634 | 7 | 1,680 |
| 4 | 34,650 | 17,445 | 5,816 | 22 | 34,650 |

The observation is one real scalar with a precision cost. At $a=2$, $|D|\le2^p-1$, so $p+1$ fixed bits suffice as an integer. The separate power measurement is still needed for the theorem at this setting. The second derivative uses the stated translation charts. A nonlinear change of coordinates at the marked point could change this reading.

### Removing the marked start

Suppose only the multiset of $D(a)$ at all $p$ cyclic starts is given, without Fourier data. For positive rational $a$ this determines every cyclic step word **if and only if $a\notin\{1/2,1,2\}$**. The unrestricted rational-root argument already forces any collision of two based observations into those three values, since all coefficients in a difference have magnitude at most two. Outside them even a single reading with known length determines a based word.

At $a=2$ the two cyclically inequivalent balanced words $113136366$ and $113366136$ have the same phase multiset
$$
 (-292,-146,-146,-73,-73,-73,219,219,365).
$$
Reversing the words gives a collision at $1/2$, since reversal changes $D(a)$ to $a^{p-1}D(1/a)$ and permutes the cyclic starts. At one all balanced words tie. The census counts 2, 16, 188 and 2,896 cyclic words at one through four copies of each step. The phase multiset at two has 2, 16, 186 and 2,873 values respectively. This quotient allows translating the entire loop when moving the start. It does not retain absolute spatial edges.

## Guarded pieces of the Julia set

The same maps above supply a direct link to noninteger dimensions. Work with $1/2\le a\le3$ and $|d|\le1$ as in the two examples. On $[4.25,4.75]$ and $[5.25,5.75]$, $3.75\le u\le5.25$. The bracket polynomial and its derivative have magnitudes at most $200s$ and $60s$. The window and its derivative have magnitudes at most $e^{-14s}$ and $15s e^{-14s}$. Thus the sum of absolute errors in value and derivative from $F$ is below $3200s^2 e^{-14s}<1/1000$ for $s\ge2$.

At the four endpoints $F$ is respectively below 4, above 6, above 6 and below 4, with margins above $0.2$. Its derivative is $1-\cos(\pi z)/2+\pi(z/2+1/4)\sin(\pi z)$. Using $|\sin(\pi z)|\ge1/\sqrt2$ gives the increasing then decreasing branches with derivative magnitude above four even after correction. Each phase therefore has two inverse branches on $I=[4,6]$, mapping into the disjoint strips.

For each binary address compose these inverse branches in chronological phase order. Its point at phase zero has an orbit in the translated strips. The period iterates stay bounded while their derivatives grow at least as $4^{np}$ after $n$ periods. The same normal-family argument proves **every coded point belongs to the Julia set of the return**. In particular every periodic code of period dividing $mp$ gives a repelling fixed point of $R_0^m$.

Restrict to [LIV's $K_C$](campaign54_dimension.md), where reading every finite prefix backwards from one by $q\mapsto2q$ or $(2q+1)/3$ keeps all heights at most $C$. Write $D_C$ for the Hausdorff dimension of these coded points. Then
$$
 0<D_{70}<D_{94}\le1/2 .
$$
Indeed $2^n$ strips at level $n$ have lengths at most $2\cdot4^{-n}$. The [LIV strict-gap proof](campaign54_dimension.md#why-there-must-be-a-strict-gap) transfers with the following phase checks.

1. For compositions of inverse branches take a common distortion bound $H$ between largest and smallest derivative magnitudes. It exists since there are finitely many phases, the log derivatives are Lipschitz and the successive suffix diameters are at most $2\cdot4^{-j}$. For blocks of length divisible by $p$ the phase resets. Repeating each of $0110111,0111011$ exactly $p$ times gives two disjoint such blocks concatenable in $K_{10}$. Their positive minimum derivatives give a positive dimension lower bound.
2. Take $t=D_{70}$. For every length $n$ divisible by $p$ the sum of $t$ powers of maximum inverse derivative magnitudes over the $K_{70}$ words is at least one. Otherwise the same strict inequality persists at a smaller exponent. Repeating these covers is legal as an upper cover by shift invariance and phase reset, contradicting the dimension. The corresponding sum with minimum derivatives is therefore at least $H^{-t}$.
3. Put $P=000000111110$. Its backward height $17600/243$ excludes it from $K_{70}$. Use $B=1^{18}P1^{18+j}$ with $0\le j<p$ chosen so $p$ divides $48+j$. The extra right padding only lowers the starting height for the marker. [LIV's bounds](campaign54_dimension.md#why-there-must-be-a-strict-gap) still place arbitrary concatenations of $wB$ in $K_{94}$ for the words $w$ in step 2. The first marker identifies the block, so these blocks are prefix-free. Their derivative minima are bounded below by the minima for $w$ times a common positive minimum for $B$. Taking sufficiently many eligible lengths makes the sum of the $t$ powers exceed one. It stays above one at a slightly larger exponent. Assigning probabilities proportional to those powers gives the usual cylinder mass lower bound on dimension, using disjointness and bounded distortion as in LIV.

This bounds dimensions of specific subsets in the Julia set. The global Julia dimension is a different question. The coded address of an integer is generally a different point from that integer.

## Reverse direction · prescribed jets leave both dimensions adjustable

**Theorem.** Fix any period, centres, $a_j>0$, real $d_j$ and finite integer jet order $m$. Among real-on-real entire local maps with the stated integer jets, stated quadratic germs at $h$ and the [LIV strip conditions](campaign54_dimension.md#exactly-which-pairs-of-dimensions-are-possible) in every phase, the attainable pairs at phase zero are exactly
$$
                   0<D_{70}<D_{94}<1 .
$$
This allows changing the entire functions outside the prescribed data. The preceding explicit formula remains a separate example.

The strict lower bounds above need only inverse derivative magnitudes in $(0,1)$, with uniform bounds by compactness. For the upper endpoint, bounded distortion and the fixed gap between the strips remove a uniform fraction of length at every generation. The sum of lengths therefore decays geometrically. Since each length is bounded below by $2\eta^n$ for some $\eta>0$, the sum of powers still decays at some exponent below one.

For existence fix $0<A<B<1$. Use the [LIV construction with its two parameters](campaign54_dimension.md#prescribing-inverse-slopes) **before** choosing the final parameter. It gives a continuous family $G_\theta$ on a compact rectangle, all satisfying the required integer jets, all fixing $h$ with a common derivative $\tau$, and with strict opposite signs for $D_{70}-A$ and $D_{94}-B$ on the respective opposite faces. Its polynomial coefficients vary continuously, so $\kappa_\theta=G_\theta''(h)/2$ is continuous and bounded. At phase $j$ replace it by
$$
 G_\theta(z)+e^{-s u^2}\sin^s(\pi z)
        \left[(a_j-\tau)u+(a_jd_j-\kappa_\theta)u^2\right].
$$
This corrects both coefficients exactly, because the window has value one and derivative zero at $h$. For even $s>m$ it leaves all prescribed integer jets untouched. On both strips the perturbations tend to zero uniformly in $C^1$ as $s$ grows, simultaneously in every phase and parameter. The covering and derivative margins persist.

Here is why strict dimension inequalities survive this step. Inverse branches converge uniformly in $C^1$ by monotonicity and the derivative formula. With common contraction bound $\lambda<1$, an inverse error $\delta$ moves corresponding coded points by at most $\delta/(1-\lambda)$, including codes starting at every later phase. Therefore the inverse log derivatives along corresponding codes differ by at most $\xi$ tending to zero. At a shared prefix of length $n$ the ratio of corresponding distances in either direction is bounded by $C_0 e^{n\xi}$ by distortion and the fixed gap. Both distances are at most $2\lambda^n$. Thus the correspondence in both directions is Hölder with exponent $1-\xi/|\log\lambda|$. Applying the cover definition bounds the dimension ratios in both directions by the reciprocal exponent. This argument also gives continuity in $\theta$ for the perturbed family. Distortion bounds need only be finite for each chosen $s$ since $C_0$ does not affect the exponent.

Compactness gives positive margins on the four faces. Choose one large even $s$ keeping all four signs. The same [rectangle argument as in LIV](campaign54_dimension.md#entire-approximation-and-exact-target-selection) gives a parameter satisfying both equalities. The bounded-orbit derivative proof still places every coded point in the Julia set. This selects the functions for one prescribed schedule at a time. It does not impose one universal parameter across different schedules.

## What to test in return

The moving centres give a local rule for selecting a derivative. The return germ sends back a separation theorem for arbitrary lengths, beyond the [earlier finite census](campaign54_flows.md). The guarded branches identify where a dimension comparison lives in complex dynamics. A next test is to add cyclic power to the phase multisets at two and check which cyclic orders still agree. In reverse, hold one common entire family fixed across both placements and ask which dimension pairs can be prescribed simultaneously. The independent single-schedule theorem makes that a test of the common-function requirement.

Run `python -B -m composition.lv_pilot.julia` and `python -B -m unittest test_lv_julia`. The finite checks include all words through length seven without a balance constraint. Numerical Taylor tests check formula implementation. The proofs use the explicit expansions and estimates above.
