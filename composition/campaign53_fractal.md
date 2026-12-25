# Collatz histories in three geometries

24 December 2026 · [Accepted for LIII](campaign53_plan.md#accepted-collatz-extension) · [Interactive comparison](campaign53_fractal.html) · [Exact data](../artifacts/campaign53_fractal.json) · [Sample counts](../artifacts/campaign53_portraits.json) · [Tests](../test_collatz_fractal.py)

## Recommendation

**Include the three models under `collatz` with `rdic`.** Use the question from the supplied handoff `/tmp/collatz-fractal.md`. Which features of the continuous dynamics do the integer trajectories force, and which depend on the interpolation or the metric?

Three results make this a useful extension of the existing work.

* Every continuous **real-valued** interpolation realizes all binary itineraries on a compact subset of $[4,6]$, even though no integer stays there. The conclusion extends to arbitrarily many branches. Local attraction and repulsion still depend on the map.
* The same infinite words passing [LII's guard of 70](campaign52_readings.md#the-sharp-guard-is-70) at every depth have Hausdorff dimension between $0.86628451$ and $0.86629893$ in the 2-adic metric, and between $0.36013298$ and $0.36013883$ on the linear interpolation's two-branch set. Both intervals follow from finite rational inequalities.
* [The sharp threshold for finding any smaller synchronized start is 94](campaign53_decision.md). The threshold for a specified pair remains 70. All of LII's examples approaching 70 have four other smaller starts by shortcut nine. In the new examples approaching 94 all three smaller synchronized starts require lag three.

The interpolation controls come from the handoff. The proofs, measurements and transfer tests below are deductions for this assessment. No priority claim is intended. Keep factors and factorization excluded. Retain the original streaming versus partial-index comparison, the separate `collatz-rival` release problem and the independent RDIC bill-five test.

## 1. The clock and the three carriers

For parity $b=n\bmod2$, use $T(n)=(3^b n+b)/2$. A shortcut word $w=b_0\cdots b_{k-1}$ in **chronological order** contains $s$ odd departures, costs $k+s$ ordinary steps, and gives

$$
 T^k(n)=\frac{3^s n+B(w)}{2^k},\qquad
 B(w)=\sum_{b_i=1}2^i 3^{s-s_i-1},\qquad s_i=\sum_{j<i} b_j .
$$

Retain $3n+1$ between an odd input and its shortcut successor on the ordinary clock. LII synchronizes equal integer states with equal odd counts at the same shortcut date. First ordinary hits and visits can occur inside those steps. The [exact pilot](collatz_fractal.py) replays both clocks on the full residue panels and keeps zero as a boundary control.

| Model | Preserved | Extra choice or lost information |
| --- | --- | --- |
| Entire $F$ and perturbations | Every integer orbit | Nearby dynamics, even at some fixed integer derivative data |
| Linear interpolation $P$ between consecutive integers | Endpoint images and oriented interval chains | A specific slope on every open unit interval |
| $\mathbb C\times\mathbb Z_2$ with parity of the second input selecting both affine rules | Integer diagonal, exact parity and branch derivative $3^s/2^k$ | The 2-adic coordinate carries information unavailable from a continuous parity label on the complex plane |

The parity pieces on $\mathbb Z_2$ are both closed and open. The inverse branches $y\mapsto2y$ and $y\mapsto(2y-1)/3$ have disjoint parity images and contract distances by $1/2$. Consequently each $k$-bit word selects one residue modulo $2^k$. Infinite parity coding is an isometry for the common-prefix distance $2^{-j}$ and intertwines the map with the shift. See [Bernstein and Lagarias, 1996](https://doi.org/10.4153/CJM-1996-060-x). A forward step takes depth $k$ to $k-1$. At fixed depth the two represented successors differ in the highest retained bit. The pilot checked the refinement square, the two successors, offsets, binomial counts and inverse readings on **131,070** residues across depths 1 through 16.

## 2. What is forced on the real line?

Let $f$ be any continuous real interpolation and fix an integer $m\ge2$. Inside $I_m=[2m,3m]$ each of the $m$ unit edges has one even endpoint with image at most $3m/2$ and one odd endpoint with image at least $3m+2$. Thus **every edge covers the entire window**. The strict margins allow shrinking the edges slightly to disjoint compact intervals which still cover $I_m$ under $f$.

Every finite sequence of these intervals is realizable by taking successive preimages from the end. Compactness gives a point for each infinite sequence. On the compact set of points staying in the chosen intervals, the itinerary is continuous and onto the full one-sided $m$-symbol shift. In particular there are at least $m^k$ orbit segments separated at a fixed positive scale for $k$ steps. The entropy on these compact invariant sets is unbounded as the window changes. All integer points in $I_m$ leave immediately. The argument requires continuity on the real line with real values. Entire maps need to preserve the real line for this argument to apply.

**A metric consequence.** For the four analytic examples below and for $P$, a Lipschitz bound on $I_m$ is $C m$ with $C$ independent of $m$, by differentiation or the edge slopes. For each of these maps the set of real starting points whose orbits remain bounded and avoid every integer has Hausdorff dimension one. To see the lower bound, take the uniform probability on words of length $k$, choose one infinite continuation and a realization per word, and pass to a weak limit as $k$ increases. A prefix of length $j$ has mass $m^{-j}$. Points with different such prefixes are separated by at least the interval gap times $(Cm)^{-(j-1)}$. This gives dimension at least $\log m/\log(Cm)$ on that compact set. Let $m$ grow. This does not assert positive Lebesgue measure.

**An explicit map between the carriers.** On $[4,6]$ the linear model has inverse branches
$$
 L_0(t)=(22+t)/6,\qquad L_1(t)=(33-t)/5 .
$$
Their images are $[13/3,14/3]$ and $[27/5,29/5]$. They are disjoint, with opposite orientations. The nested intervals $L_{b_0}\cdots L_{b_{k-1}}([4,6])$ shrink to one point. Composing with parity coding identifies the 2-adic dynamics with $P$ on the set staying in $[4,6]$. It sends an integer's **itinerary** to a real point, generally changing its value. This differs from the integer diagonal in the product model. By contrast $P(x)=3-x$ throughout $[1,2]$, so that $P^2$ is the identity there.

The particular analytic maps $F,F_{2/\pi}$ also have two expanding branches across $[4,6]$. Use $[4.25,4.75]$ and $[5.25,5.75]$. Direct substitution brackets the window at both pairs of endpoints. On either interval $|\sin(\pi x)|\ge1/\sqrt2$. The derivative
$1+(\pi c-1/2)\cos(\pi x)+\pi(x/2+1/4)\sin(\pi x)$
is greater than three on the first strip and less than minus three on the second, for both choices of $c$. Their two inverse branches give another explicit coding. No equality of the resulting metrics follows.

**Signed subdivision check.** Start on $[0,16]$. If the current image is an oriented unit edge $[a,b]$, refine it into $|T(b)-T(a)|$ equal pieces with consecutive integer image endpoints in the indicated order. Each internal endpoint cancels. The checker uses rational domain endpoints and checks every join. The right boundary after four steps is $1$. The left stays at $0$.

| Iterate | Refined pieces | Outside now | First exit now | Inside now after earlier exit |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 136 | 24 | 24 | 0 |
| 2 | 1,524 | 472 | 166 | 160 |
| 3 | 21,082 | 9,654 | 1,324 | 4,060 |
| 4 | 360,875 | 220,382 | 10,918 | 79,150 |

These counts concern open pieces at the specified resolution. Individual boundary points need their own tests. The archive keeps the original integer vertices and the exact returned lengths separately. The image reaches 80. Clipping at 16 would lose genuine returns.


## 3. What determines the dimension?

At fixed odd frequency $p$, the two metrics give the following dimensions, using $h(p)=-p\log p-(1-p)\log(1-p)$ with the endpoint convention $0\log0=0$.

$$
 d_2(p)=\frac{h(p)}{\log2},\qquad
 d_P(p)=\frac{h(p)}{(1-p)\log6+p\log5}.
$$

Indeed the $\binom{k}{s}$ cylinders of weight $s$ have diameters $2^{-k}$ and $2\cdot6^{-(k-s)}5^{-s}$ respectively. For the upper bound cover the sets whose frequencies stay within $\epsilon$ of $p$ from a given depth onward, then take the countable union over starting depths and let $\epsilon$ shrink. The binomial coefficient is bounded by $\exp(kh(s/k))$. For the lower bound transport the Bernoulli measure of weight $p$. Almost surely $s/k\to p$ and the log cylinder mass divided by $k$ tends to $-h(p)$. Restrict to a positive-mass subset on which the resulting power bound holds from a common depth. The fixed gap between real branches makes the distance of two different addresses comparable to their common cylinder length. This gives the same bound on balls. At $p=0,1$ the upper bound gives zero and the constant words witness nonemptiness. This is the digit-frequency argument underlying the [Besicovitch formula](https://www.mat.uc.cl/~giommi/besico.pdf).

The full real two-branch set has dimension $d\simeq0.40799672$ solving $6^{-d}+5^{-d}=1$, by the same covers and the Bernoulli weights $6^{-d},5^{-d}$. The complex log expansion in the product model is $p\log3-\log2$. This is a different quantity again.

### The two guards define specific sets of histories

For a prefix of length $k$, start at $q_k=1$ and run
$$
 q_i=(2q_{i+1}+b_i)/3^{b_i},\qquad
 q_i=\frac{2^{k-i}+B(b_i\cdots b_{k-1})}{3^{s-s_i}} .
$$

Write $K_C$ for infinite words for which **every prefix** has $\max_i q_i\le C$. No meeting is required for membership. Multiplying the recurrence gives
$$
 \frac{3^s}{2^k}=\frac1{q_0}\prod_{b_i=1}
       \left(1+\frac1{2q_{i+1}}\right)
 \ \ge\ \frac{1}{C}\left(1+\frac1{2C}\right)^s.
$$

Consequently the lower limiting odd frequency is at least $\log2/\log(3/(1+1/(2C)))$, about $0.63504$ for $C=70$. A positive integer with such an infinite address would grow at least exponentially by the affine endpoint formula. **The dimension computation does not produce such an integer.** All positive integer addresses together are countable.

### A finite certificate in both metrics

The [graph checker](collatz_guard_dimension.py) gives outward bounds for [the pair guard](../artifacts/campaign53_fractal.json) and [the existence guard](../artifacts/campaign53_decision.json). In each pair of rows the word set is identical.

| Space | Lower bound | Upper bound |
| --- | ---: | ---: |
| 2-adic addresses in $K_{70}$ | 0.86628451 | 0.86629893 |
| Their real images in $[4,6]$ | 0.36013298 | 0.36013883 |
| 2-adic addresses in $K_{94}$ | 0.87517685 | 0.87518931 |
| Their real images in $[4,6]$ | 0.36361276 | 0.36361781 |

**Graphs.** Index $q=1+i/N$ with $N=4096$, $0\le i\le(C-1)N$. The two graphs have 282,625 and 380,929 states respectively before choosing the rounding direction. A backwards zero moves to $N+2i$, omitted if too large. A backwards one moves to $2i/3$, rounded up for the inner graph and down for the outer graph. For every valid prefix the reversed word is a path from state zero in the outer graph, by monotonicity. Conversely every segment of an inner path, read in reverse, passes the exact guard. Its starting height in backwards order is at least one, so initializing the exact test at one can only reduce the heights. This also handles all subwords.

**Rows.** For bases $(b_0,b_1)=(2,2)$ or $(6,5)$ a word has diameter proportional to the product of $b_j^{-1}$ over its letters. Let $M_d$ weight each edge by $b_j^{-d}$. We test a positive vector $v$. With integer edge weights $w_0,w_1$, write $r_i=(M_w v)_i/v_i$. On the inner graph put $r=\min_i r_i$ and take $d\le\min_j\log(r/w_j)/\log b_j$. Then $M_dv\ge v$. On the outer graph put $r=\max_i r_i$ and take $d\ge\max_j\log(r/w_j)/\log b_j$. Then $M_dv\le v$.

The weights are $(1,1)$ for binary. For real lengths use $(1000000,1067864)$ at 70 and $(1000000,1068542)$ at 94. They help choose a useful vector. Correctness requires only the final inequalities. The archive gives each extremal row and exact ratio. After 320 rounds of integer vector iteration every row is checked by cross multiplication. The logarithm enclosure uses $x=(r-1)/(r+1)$ after range reduction to $[1,2]$, summing the first 28 terms of $2\sum_{j\ge0}x^{2j+1}/(2j+1)$ and bounding the tail by a geometric series. The [tests](../test_collatz_fractal.py) rebuild edges in height coordinates.

**Why the inequalities suffice.** For the upper bound, iterating the outer inequality bounds the sum of the $d$-powers of all depth-$k$ cylinder lengths by a constant independent of $k$. For the lower bound, choose an edge $i\to j$ with probability equal to its $d$-weight times $v_j$, divided by $(M_dv)_i$. Use a stationary law of this finite chain and read its past backwards to give the chronological word. Every prefix is valid by the inner-path property. For any prescribed reversed word there is at most one path per starting state. Its probability conditional on the start is bounded by the product of the $d$-weights times $\max v/\min v$ by telescoping. This gives a probability with a uniform cylinder bound and hence the ball bound used above. Orientation of a real branch does not change its length. This argument avoids assuming irreducibility or identifying words with distinct graph paths without justification. For general background see [Mauldin and Williams on graph-directed constructions](https://sites.math.unt.edu/~mauldin/papers/no67.pdf).


## 4. Which pictures survive a change of interpolation?

Use the supplied functions
$$
 F(z)=z+\tfrac14-(z/2+\tfrac14)\cos(\pi z),\qquad
 F_c=F+c\sin(\pi z),\qquad
 G_b=F+\sin^2(\pi z)(-\tfrac14+b(z-\tfrac12)).
$$
The [review of Chamberland, entry 35](https://arxiv.org/pdf/math/0309224#page=16) gives the real interpolation. The [account of Letherman, Schleicher and Wood, entry 115](https://arxiv.org/pdf/math/0309224#page=45) treats a different family with the integers as critical points. That hypothesis fails here, so its conclusion on Fatou sets cannot be imported. The identity theorem also rules out a single entire function agreeing with the two distinct affine branches on respective open sets.

The selector formula follows from $\cos^2(\pi z/2)$ and $\sin^2(\pi z/2)$. These are exact switches at integers. They have no general probability interpretation on $\mathbb C$.

| Map in the [viewer](campaign53_fractal.html) | Integer slopes at odd, even inputs | Multiplier of $1\to2\to1$ | At $1/2$ |
| --- | --- | ---: | --- |
| $F$ | $3/2,1/2$ | $3/4$ | Goes to $3/4$ |
| $F_c$, $c=2/\pi$ | $-1/2,5/2$ | $-5/4$ | Goes to $3/4+2/\pi$ |
| G0, $b=-1-\pi/2$ | $3/2,1/2$ | $3/4$ | Fixed, derivative 0 |
| G2, $b=1-\pi/2$ | $3/2,1/2$ | $3/4$ | Fixed, derivative 2 |

The integer two-cycle can therefore attract, repel, or sit in a neutral interval. Even prescribing derivatives through **any fixed finite order** $m$ at every integer leaves the choice of stability at $1/2$. Replace $\sin^2(\pi z)$ by $\sin^{m+1}(\pi z)$ in both G maps. It still has value one and derivative zero at $1/2$. Specifying all derivatives at a single point would determine an entire function.

### Certified neighborhoods

On disks of radius $1/100$ centered at $0,1,2,1/2$, the original four maps have second derivative bounded in modulus by 160. Indeed
$$
 F''(z)=\pi\sin(\pi z)+\pi^2(z/2+1/4)\cos(\pi z).
$$
For $F_{2/\pi}$ the sine term changes sign. For the G maps add
$2\pi^2\cos(2\pi z)(-1/4+b(z-1/2))+2\pi b\sin(2\pi z)$.
Bound both trigonometric functions by $e^{2\pi/100}\le(1-2\pi/100)^{-1}$, use $|b|<3$ and $\pi<22/7$. The [rational check](collatz_fractal.py) verifies the resulting inequalities.

For $F$ and both G maps take disk radii $r_1=1/4000$ and $r_2=1/2500$ at the cycle. The Lipschitz bounds $1.54$ and $0.564$ imply $1.54r_1<r_2$ and $0.564r_2<r_1$. The return contracts by at most $10857/12500$. These maps also contract the disk of radius $1/1000$ about zero, with bound $0.66$. G0 contracts that radius at $1/2$ with bound $0.16$.

### Finite observations

The [sampling code](collatz_portraits.py) uses nested endpoint grids of $121\times61$ and $241\times121$. Windows have real center and horizontal half-width $(1.5,0.75)$ and $(0.5,0.25)$. Vertical half-height is half the horizontal half-width. A sample is near a named itinerary if the last three positions lie within $1/64$ of the corresponding alternating or fixed values. Stop at $|z|>16$ and mark a cutoff exit. This does not establish escape.

| Window and target | Map | Near at step 12 | Near at step 48 | Unresolved at step 48 |
| --- | --- | ---: | ---: | ---: |
| Cycle, $1\leftrightarrow2$ | $F$ | 1,327 | 1,813 | 2,076 |
| Cycle, $1\leftrightarrow2$ | $F_{2/\pi}$ | 85 | 6 | 3,081 |
| Half, $1/2$ | G0 | 22,635 | 22,662 | 1 |
| Half, $1/2$ | G2 | 1 | 1 | 6 |

Each row uses 29,161 points. The [archive](../artifacts/campaign53_portraits.json) includes the other targets, cutoff exits, both grids and all eight map-window pairs. There was no overflow. A deterministic subset of changing labels, neighboring disagreements and real-axis controls gave **295** comparisons at 60 and 110 decimal digits. All agreed with double precision on the two labels. This is a sensitivity test on selected points. The analytic disk statements above are independent of grid resolution.


## 5. How a derivative can remember the other end of the word

The slope of $F^{\circ k}$ and both G iterates on an integer is $3^s/2^k$. For example, $01$ and $10$ both have slope $3/4$, with offsets 2 and 1. Each returns its corresponding cycle start to itself. For any start the displacement is $((3^s-2^k)n+B)/2^k$. A first crossing also requires the earlier prefixes.

There is an exact connection to derivative observations. For $m\ge1$ construct the additional comparison
$$
 H_m(z)=F(z)+\frac{3\sin^2(\pi z/2)}{2(m+1)!}
                   \left(\frac{-\sin(\pi z)}{\pi}\right)^{m+1}.
$$
At integers it agrees with $F$ through order $m$. The one-step derivative difference at order $m+1$ divided by $F'$ is exactly the parity bit. For $k\ge1$ set
$$
 J_m(w)=2^{m(k-1)}
 \frac{(H_m^{\circ k})^{(m+1)}(n)-(F^{\circ k})^{(m+1)}(n)}
      {(F^{\circ k})'(n)}.
$$
Then
$$
 J_m(w)=\sum_{b_i=1}3^{m s_i}2^{m(k-1-i)},\qquad J_1(w)=B(\operatorname{reverse} w).
$$

**Proof.** Through step $i$ the lower derivatives agree and the first derivative is $A_i=3^{s_i}/2^i$. In the chain rule at order $m+1$ all mixed terms using lower derivatives cancel on subtraction. The previous difference is multiplied by the next first derivative. The new one-step difference contributes its value times $A_i^{m+1}$. On dividing by $A_{i+1}$, the increment is $b_i A_i^m$. Sum over $i$ and scale.

**Exact precision rule.** Fix $k$ and $0<s<k$. For distinct words of this weight the valuation $\nu_2(B-B')$ equals the common prefix length. At the first disagreement the coefficient is odd, and everything later is divisible by the next power of two. Reading backwards gives $\nu_2(J_m-J_m')$ equal to $m$ times the common suffix length. Thus the low $a$ bits of $B$ and low $r$ bits of $J_m$ recover **every** word of the given weight precisely when
$$
 a+\lceil r/m\rceil\ \ge\ k-1 .
$$
At most one undetermined position is filled by the weight. With two free positions put $01$ and $10$ there and distribute the remaining $s-1$ ones identically. At $s=0,k$ the weight already decides. These are costs for two particular exact integer readings. An arbitrary fixed-length index for the weight class needs $\lceil\log_2\binom{k}{s}\rceil$ bits. Computing, scaling and reading a derivative also has a cost.

On [LII's incoming test](campaign52_readings.md#a-linear-space-test-independent-of-the-height-of-the-candidate), starts 17 and 6 have words $1010$ and $0110$. The slopes and next bit agree. The candidate for 6 has an incoming witness and the one for 17 fails. The forward offsets are 7 and 10, separated by one low bit. The reversed offsets are 14 and 10, requiring three low bits. This supplies a priced counterexample for the atlas and a positive test of the derivative formula. It also explains why the off-lattice control of §4 and an exact recovery result can coexist.

### An exact harmonic test

Let $\chi_k(n)=(-1)^{b_{k-1}(n)}$ on residues modulo $2^k$. As a function of parity-word bits this is a single Walsh character. As a function of **input** bits its Walsh expansion has exactly $2^{k-1}$ nonzero coefficients for $k\ge3$, each congruent to 4 modulo 8 before normalization. On the cyclic group its Fourier support consists of all odd frequencies for every $k\ge1$.

Here is a proof. Translating by $2^{k-1}$ changes only the last parity bit of the word of length $k$. The sign flips. In the cyclic transform this kills all even frequencies. For odd frequencies the sum is twice the evaluation of a nonzero polynomial of degree less than $2^{k-1}$ at a primitive $2^k$-th root. Its minimal polynomial $X^{2^{k-1}}+1$ is irreducible by Eisenstein after translation.

For the Walsh transform the sign flip kills exactly the masks missing the top bit once we prove the remaining sums nonzero. Put
$A_k=\sum_{0\le n<2^{k-1}} b_{k-1}(n)\bmod2$.
Pair $n$ and $n+2^{k-2}$ in this lower half. After $k-2$ steps their states differ by $3^{s_{k-2}}$. The parity of a shortcut output is the second lowest bit of its input. Adding this odd difference changes that bit by $s_{k-2}+b_{k-2}(n)$ modulo two, including the carry. The first $k-2$ bits run through all words. Thus for $k\ge3$
$$
 A_k=A_{k-1}+(k-2)2^{k-3}\pmod2,\qquad A_2=0 .
$$
It follows that $A_k=1$ for every $k\ge3$. A Walsh mask changes an even number of signs on the lower half, so each signed sum there is 2 modulo 4. With the top bit present it doubles. At depth 16 the pilot found all 32,768 predicted coefficients with maximum absolute value 3,700. A change of coordinates can save readings while shifting the cost into the coordinate computation.


## 6. What the dynamics return to the search

The [decision proof](campaign53_decision.md) treats the guard as a constraint on words and uses the parity correspondence to recover actual positive trajectories. Each length-$k$ synchronization class is indexed by the odd count $s$ and $B\bmod 3^s$. Within a class a larger offset corresponds to a smaller start. The [replay](../artifacts/campaign53_fractal.json) confirmed the class maximum against directly enumerated minimum starts on **all 57,344** LII queries, including the 4,237 beyond 70. This enumeration also checked the 67 completion words and ten near-boundary meetings.

It is easy to miss the role of the beginning of a word. The LII examples all start with $101001100$. By shortcut nine they have exactly four smaller synchronized starts, with differences $4,5,7,9$ and last negative lag one. None exists by shortcut eight. The identical segment embedded in a longer history needs an incoming test. Applying that test proves the guard **94** for existence. Conversely a long initial block of ones restricts all possible competitors, so the sharpness construction has only three and every one needs lag three. The new guard covers 54,258 of the same queries. The largest verified example has 5,215 steps.

The [minimum-start control](campaign53_decision.md#selecting-the-actual-minimum) is a third task. At a guard of $70.1704063824\ldots$, five smaller starts have low lag, but the smallest requires lag three. The infimum of guards causing this failure lies between 70 and 70.170406383.

The two changes of viewpoint give different predictions. The operational change from prescribing a pair to finding any smaller start raises the sufficient guard from 70 to 94. This enlarges the language of histories, with a strictly positive change in the certified dimensions in §3. Changing only the metric leaves the histories fixed while changing their dimension by much more. No frequency of success on positive integers is deduced from either dimension.

## 7. Recommended LIII experiments

The aim is to make the three continuous models challenge one another using the same inputs and observables. The [RDIC comparison on a three-vertex path](../poly_complex_atg.md#7-rdic-metrics-and-spectra) already shows why maps between levels matter even when the spectra at individual levels agree. Here the transition from $k$ to $k-1$ and the two possible successors at fixed $k$ are a direct test of that distinction. Keep the existing register in [the plan](campaign53_plan.md). The following extensions add tests to its permanent identifiers.

| Lines | From this assessment to the line | Return test in the other direction |
| --- | --- | --- |
| Collatz, search and fold | Recheck the sharpness certificates for 70 and 94. Use the same words for a prescribed pair, existence and selecting the smallest start. | Determine the threshold for the third task. Replace the uniform initial block of $3Z$ ones with the shortest prefix that forces the required set of competitors. Check every additional witness. |
| RDIC and representations | Use the conjugacy on $[4,6]$, signed boundaries, returns and refinement squares as controls. Compare the binary and real dimension intervals of the same histories. | Demand a specified map and distance between any two displays. Test branch distortion on the analytic strips. Carry exact or enclosing images through refinement. Keep the independent bill-five exercise. |
| Harmonics and digits | The same parity bit has one Walsh coefficient or exponentially many, depending on coordinates. | Charge conversion, edits, questions and the cost of preserving the residue under the allowed operations. Try a middle representation with a short parity prefix and remaining raw bits. |
| Fox-H and Jones | Compare finite derivative agreement with the exact two-ended word recovery rule. Test whether a missing derivative is forced by the allowed family of equations. | Use the atlas' actual signed readouts, legal edits and fixed degree bounds to limit the perturbation class. Seek an exact separating derivative or a pair with all paid readings identical. |
| Pricing and indexing | Compare storing a word, streaming $B$, selecting a partial index and splitting precision between $B$ and $J_m$. | Freeze the same memory budget, reference data and query list. Count addresses, intermediate integer lengths, retrievals, recomputation and witness checks. Test both successful and impossible queries on each side of both guards. |
| Complex and real dynamics | Keep the disk inequalities alongside the plots. Use the two supplied perturbations as controls for claims based on appearance. | Replace selected boundary pixels by rational boxes with outward bounds under iteration. Count certified entry, cutoff crossing and unresolved boxes separately at two refinements. Recheck ordinary-clock intermediate events before transferring a first-hit statement. |

In particular the real dynamics provide a negative control for image-based conclusions. Unbounded entropy over compact invariant sets already follows from the integer endpoint constraints and the intermediate value theorem. The attraction of individual integer cycles can still change. The finite derivative result gives a positive control for a different question, namely how explicitly chosen observations recover the order of the integer steps.

### Reproduction

The supplied source was `/tmp/collatz-fractal.md`, SHA-256 `6e17ea7751338a94886eea7e8835f19f09d8f83fda5d1958aa31c41ff96a5021`. The [viewer](campaign53_fractal.html) is self-contained. Select a bit to choose the least positive representative of the edited word. Select a complex sample to compare the same point in all four maps. The real tree uses actual interval lengths, with markers for intervals below pixel resolution. The complex windows have separate coordinates. No general map of a whole complex plot onto a binary tree is assumed.

Run from repository root with Python 3.11 or later, NumPy and mpmath.

~~~sh
python -B -m composition.collatz_fractal | diff -u artifacts/campaign53_fractal.json -
python -B -m composition.collatz_decision | diff -u artifacts/campaign53_decision.json -
python -B -m composition.collatz_portraits | diff -u artifacts/campaign53_portraits.json -
python -B -m unittest -v test_collatz_fractal test_collatz_decision
python -B -m composition.frontier
~~~

## Research omissions and constraints

### Policy restrictions

None encountered within this assessment. The agreed scope excludes factors and factorization.

### Interrupted investigations

No assessment run remains outstanding. This note records the assessment and pilots preceding the full campaign.

### Mathematical obstacles

The threshold for the smallest synchronized start remains open here. The proofs use the stated equal-count deadline. They do not settle unrestricted first meetings or convergence for all positive integers. A dimension of an infinite address set is distinct from a point count, incidence degree, RDIC trace or spectral dimension. The explicit conjugacies in §2 concern the indicated invariant sets. General real interpolation only gives a map **onto** the symbolic shift, with possible multiple realizations.

### Technical limitations

The exact finite panels end at depth 16 for parity and four steps for real subdivisions. Counts of real pieces concern their interiors. The complex panels use point samples and a finite cutoff. The 295 precision rechecks leave the rest of the fine grids without higher-precision comparison. The proved disks give local trapping guarantees. Full certified box propagation, a dimension of a complex boundary and behavior after a cutoff exit remain unverified.

### Scope deviations

The pilot adds the two metrics, the decision threshold and the derivative and harmonic proofs. Early exploratory searches for short existence examples were superseded by the all-length construction. The search for a minimum-start obstruction tested a bounded set of continuations, with independent verification of the full class for the selected 65-step word. No claim of shortest examples or an optimal minimum-start bound is made. The matched-memory experiment, domain-specific transfer tests, shorter initial blocks, broader ordinary-clock comparisons and complex box checks remain in the LIII proposal. Preserve the separate rival release problem and the independent RDIC bill-five test. The two Jones studies have already been accepted in full.
