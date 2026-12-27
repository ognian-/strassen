# LV pilot · How many independent radii can a Collatz history carry?

[LIII addresses](campaign53_fractal.md) · [LIV integer jets](campaign54_dimension.md) · [Spiral convention](campaign54_shells.md) · [Calculation](lv_pilot/radius.py) · [Exact counts](../artifacts/campaign55_pilot/radius.json) · [Independent replays](../test_lv_radius.py)

**Three steps suffice to add four dimensions to the guarded address space.** The extra coordinates are binary residues of Ulam radii at different dates, including the start. At any longer *finite* horizon, further radii add no Hausdorff dimension. The shortcut clock with a guard below two is the exceptional case with only two extra dimensions. The number four comes from the two parities of the counts of odd operations and halvings. A radius can carry useful continuation information even when it adds no dimension.

This concerns a closure of integer records followed by a guard restriction. Every set of actual integer starts is countable. The result gives no statement on the eventual fate of those starts.

## What is measured?

Use every positive integer. Place $n$ at $S(n-c)$ on the east-first anticlockwise square spiral, with centre $c=1$ unless indicated. The second test uses $c=2$ and labels $n\ge2$. On ring $r>0$ the four sides are the quarter turns $a=0,1,2,3$ of $(r,t)$, $1-r\le t\le r$. Counting along each side gives
$$
 N_a(r,t)=c+4r^2+(2a-3)r+t,\qquad
 \rho_c(n)=\left\lceil\frac{\sqrt{n-c+1}-1}{2}\right\rceil .
$$
Each corner occurs once. The centre has radius zero. On a given side the polynomial change $(r,t)\mapsto(r,N_a)$ has determinant one and an integral inverse, also modulo every power of two. This coordinate assertion alone says nothing about which *finite* side contains a chosen representative.

Write $b=n\bmod2$ and $T(n)=(3^b n+b)/2$. A shortcut counts one application of $T$. On the ordinary clock retain $3n+1$ between an odd state and its shortcut successor. In both cases the **address** is the infinite chronological sequence of shortcut departure bits. Every $k$-bit word selects one residue modulo $2^k$. Indeed the two inverse rules on the binary integers are $y\mapsto2y$ and $y\mapsto(2y-1)/3$, mapping onto disjoint parity classes and multiplying distances by $1/2$.

To test a finite word, start with height one on its right and read backwards by
$$
 q\longmapsto 2q\quad(0),\qquad q\longmapsto(2q+1)/3\quad(1).
$$
All intermediate heights must be at most $C$. The set $K_C$ requires this for every prefix. Longer words have heights at least as large at shared positions since both maps are increasing and keep $[1,\infty)$ invariant. Any passing word extends by an infinite tail of ones. Write $A_C(k)$ for the number passing at length $k$.

### A finite trace that recovers a dimension

For $C\ge1$, project the coordinate space on a whole ring onto the sites passing the $k$-step test. Its normalized trace, at **any** $r$ with $2^k\mid8r$, is
$$
 \tau_{C,k}(r)=A_C(k)/2^k,\qquad
 d_2(C)=1+\lim_{k\to\infty}\frac{\log_2\tau_{C,k}(r_k)}{k}.
$$
Here $d_2(C)$ is the Hausdorff dimension of $K_C$ in common-prefix distance $2^{-j}$ for $j$ shared initial bits. The first equality holds because the ring consists of $8r$ consecutive labels. For the second, $K_C$ is closed and shift invariant, so prefix counts are submultiplicative. Their exponential rate in bits is the dimension [as in Simpson, §2](https://arxiv.org/pdf/1702.04394#page=3). Indeed length-$k$ covers give the upper bound. Conversely, if $s$ were below the rate but above the dimension, there would be a finite cylinder cover with $\sum_w 2^{-s|w|}<1$. This follows by replacing small sets by cylinders of comparable diameter and using compactness. Parse each address successively by cover words, stopping on reaching $k$ bits. The total weight of all such stopped strings is at most one by the branching inequality. With longest cover word of length $m$ this gives $A_C(k)\le2^{s(k+m)}$, a contradiction.

| Address bits | Ring | Passing at 70 | Passing at 94 |
| ---: | ---: | ---: | ---: |
| 8 | 32 | 247 | 251 |
| 10 | 128 | 930 | 958 |
| 12 | 512 | 3,338 | 3,561 |
| 16 | 8,192 | 41,080 | 45,242 |

Both centres give the table. At 16 bits the **next** ring gives 41,084 and 45,248 at centre 1, but 41,083 and 45,247 at centre 2. At fixed resolution even a whole ring with a partial final residue period can retain an endpoint effect. The shape of the square was unnecessary for this trace. The radius sequence below uses its quadratic ring boundaries.

## The joint closure theorem

Fix a clock and a finite $L\ge0$. For each positive start write down its address and $(\rho_c(n_0),\ldots,\rho_c(n_L))$ on that clock. Ignore starts encountering labels below $c$ by date $L$. This excludes at most finitely many starts since $n_j\ge n_0/2^j$. Take the closure in binary addresses times $\mathbb Z_2^{L+1}$. **Only now restrict the address to $K_C$.** Denote the result by $X_C(L)$. Thus each point must be approximable by genuine paths on all finite observations simultaneously. The approximants need only pass the tested finite guard prefixes.

Use the maximum of the dyadic distances on radii and a distance on addresses. Either use the binary distance above or use the real distance between the points coded by [LIV's two inverse branches](campaign54_dimension.md#exactly-which-pairs-of-dimensions-are-possible). Both give the same topology. In the latter metric each fixed prepended prefix acts by a bi-Lipschitz map since the absolute derivatives on the compact interval have a positive lower bound and an upper bound below one. Let $d(C)$ denote the dimension of $K_C$ in the chosen metric.

**Theorem.** For either centre and every $C\ge1$,
$$
 \dim_H X_C(L)=d(C)+
 \begin{cases}
 \min(L+1,2)&\text{shortcut clock and }1\le C<2,\\
 \min(L+1,4)&\text{otherwise.}
 \end{cases}
$$

In particular the [LIII binary bounds](campaign53_collatz.md#two-analytic-metrics-for-the-same-addresses) put the two dimensions at $L\ge3$ in $[4.86628451,4.86629893]$ and $[4.87517685,4.87518931]$. Replacing only the address metric, the [LIV theorem](campaign54_dimension.md) gives exactly **$4<\dim_H X_{70}(L)<\dim_H X_{94}(L)<5$**, with any prescribed finite order of agreement with the reference map at all integers. The mixed metric uses the initial real code and the dyadic radii. It puts no extra distance on the angular coordinates.

### 1. Why the number of unbounded coordinates stops growing

Fix a cylinder of $L$ shortcut bits, enough for either clock. At each date $j$ within it the integer state and the leading radius multiplier are
$$
 n_j=(3^{s_j}n+B_j)/2^{e_j},\qquad
 \alpha_j=\sqrt{3^{s_j}/2^{e_j}} .
$$
Here $s_j$ counts odd operations and $e_j$ counts halvings. Start all counters and $B$ at zero. An odd operation sends $B$ to $3B+2^e$ and adds one to $s$. A halving adds one to $e$. In particular the coefficients depend only on the prefix.

Group dates by $(e_j\bmod2,s_j\bmod2)$. In each class retain the first date $j$. For any later date $i$ in the class put $p=3^{(s_i-s_j)/2}$ and $q=2^{(e_i-e_j)/2}$. The intervening operations give
$$
 q^2 n_i=p^2 n_j+D
$$
with a fixed nonnegative **integer** $D$, by restarting the same recurrence at $j$. Set $x_i=n_i-c+1$, $D'=D+(p^2-q^2)(c-1)$. Then $q^2x_i=p^2x_j+D'$. Since $|2\rho_c(n_i)-\sqrt{x_i}|\le1$ and $|\sqrt u-\sqrt v|\le\sqrt{|u-v|}$, the integer gap satisfies
$$
 h_i=q \rho_c(n_i)-p \rho_c(n_j),\qquad 2|h_i|\le q+p+\sqrt{|D'|}.
$$
For fixed $L$ this leaves finitely many choices. Each equation remains closed in the dyadic product. For fixed gaps the omitted coordinates are Lipschitz functions of the retained ones on the compatible residue classes. Division by $q$ costs a Lipschitz constant $q$ here, even though it need not be defined on every dyadic integer.

If there are $d$ classes this gives an upper bound of $\dim_H E+d$ over any nonempty compact address subset $E$ in the cylinder. We use $\dim_H(E\times\mathbb Z_2^d)=\dim_H E+d$ in the maximum metric. For the upper bound lift each radius-$u$ cover ball using at most $(2/u)^d$ dyadic balls. For the lower bound slice a product cover by each dyadic point and integrate the resulting covers of $E$ against uniform dyadic measure. A ball of radius $u$ meets slices of measure at most $u^d$. Thus for $s<\dim_H E$ a cheap $(s+d)$-cover would give a cheap $s$-cover of $E$. Projection onto the dyadic space alone supplies the lower bound when $\dim_H E=0$.

### 2. Why all representative coordinates can be prescribed together

For any given address in the cylinder, prescribe arbitrary dyadic radii at **every first date** of a class. These include the starting radius. We show that the projection onto the address and those $d$ radii contains the full product.

Fix precision $Q=2^m$ with $m\ge L$. The address fixes one starting label modulo $Q$. Choose a starting side $a$, a representative $r_*$ of the desired initial radius modulo $Q$ and a fixed integer $t$ solving $N_a(r_*,t)$ equal to that label modulo $Q$. Vary $r=r_*+Qh$. For all sufficiently large $h$, $1-r\le t\le r$. Thus $n=N_a(r,t)$ is a genuine start with the required prefix. At each other representative date
$$
 \frac{\sqrt{n_j-c+1}}{2}
   =\alpha_j\left(r+\frac{2a-3}{8}\right)+O(1/r).
$$
The error tends to zero for this **fixed precision** and the chosen $t$. No uniform error in $m$ is required.

The other representatives give nonzero rational multiples of distinct members of $\sqrt2,\sqrt3,\sqrt6$. They are linearly independent together with 1. Indeed $\sqrt3$ cannot equal $u+v\sqrt2$ with rational $u,v$, by squaring and comparing coefficients. Now divide the displayed coordinates by $Q$. Their leading vector is a fixed translation plus $h(\alpha_j)_j$, dense modulo one by the [Fourier argument for Weyl equidistribution, §4.1](https://www.math.uni-bonn.de/ag/ana/WiSe1516/multiple_recurrence/ergodic-theory-lecture-notes.pdf#page=15). Every nonconstant integer Fourier mode averages to zero by the geometric series since its frequency is nonintegral. Approximation by trigonometric polynomials gives the uniform average for continuous functions, hence infinitely many visits to every open box.

Take the box of coordinate radii $1/(4Q)$ around the requested residues divided by $Q$. Choose a visit so late that every unscaled error is below $1/8$. The true square roots divided by two then lie within $3/8$ of integers in the requested classes. The radius rounding is unambiguous. For $d=1$ there is no box condition. Taking increasing precisions and a convergent subsequence of the remaining coordinates proves the projection assertion. It imposes no independence on the omitted dates.

### 3. Covering the full address dimension

A finite union over cylinders gives the upper bound. For the lower bound we need a cylinder with enough classes **and** full address dimension.

* Ordinary clock. Prepend $11$ to every address. It preserves any guard $C\ge1$. The first four multipliers are $1,\sqrt3,\sqrt6/2,3\sqrt2/2$.
* Shortcut clock, $C>2$. Prepend a one, a zero and $m$ ones where $2[1+(2/3)^m(C-1)]\le C$. Applying the backward updates gives that very bound at the zero and the preceding one lowers it. The shorter prefixes also pass. The first four multipliers are $1,\sqrt6/2,\sqrt3/2,3\sqrt2/4$. For $C\ge10$ the prefix $1011$ suffices.
* At $C=2$ there is at most one zero, since two zeros at any finite separation force a height above two. This countable language has dimension zero and contains $10111\ldots$. For $1\le C<2$ only the all-ones address remains, with two alternating classes on the shortcut clock.

Truncate the listed representatives for shorter horizons. Prepending preserves dimension in either metric. Partitioning a prefixed set further into the finitely many length-$L$ cylinders leaves one of the same dimension. Apply the full-product projection there. This proves the theorem.

The distinction between closure and actual starts is already essential for $C=1$. An infinite all-ones address would require $2^k\mid n+1$ for every $k$, impossible for a positive integer. Yet its ordinary radius records in the closure have dimension four at three steps.

## Integer checks and a false join

The driver checks the integer gap bound 14,439 times over all 1,024 ten-bit prefixes on the two clocks. For a separate sample through $2^{20}$ starts retain $(\lfloor n/16\rfloor,R_0,R_1,R_2,R_3)$ modulo $Q$ on starts with the indicated four-bit prefix. These are residues 9 and 15 modulo 16 respectively for $1011$ and $1111$. Here $R_j$ abbreviates the radius **at date** $j$ with centre 1.

| Shortcut prefix | Clock | Distinct at $Q=4$ | First start completing all 1,024 | Distinct at $Q=8$ of 32,768 |
| --- | --- | ---: | ---: | ---: |
| 1011 | Shortcut | 1,024 | 164,713 | 13,175 |
| 1111 | Shortcut | 1,024 | 102,847 | 10,787 |
| 1111 | Ordinary | 1,024 | 167,087 | 15,433 |

All three fill the smaller grid. The middle row can **never** fill the larger one. After two odd shortcuts $4n_2=9n+5$ and $\sqrt{9n+5}-3\sqrt n=5/(\sqrt{9n+5}+3\sqrt n)<1$. Thus $2|2R_2-3R_0|<6$ and the integer gap lies in $[-2,2]$. Every value occurs in the sample. The other two rows eventually fill every fixed grid by the projection proof. It gives no useful bound on the last required start.

### More precision at the middle site still permits impossible paths

Use centre 1. Take the chart $(a,r,t)$ modulo four, retaining the side exactly. One legal edge goes from 12 to 6. Another goes from 102 to 51. The middle charts are $(2,1,0)$ and $(2,5,-4)$ and agree at this precision. Joining would send initial radius $2\bmod4$ via two even shortcuts to a radius divisible by four.

For any even radius $r>0$ and label $n$ divisible by four on that ring, $r^2-r<n/4\le r^2+r$. This lies inside the ring of radius $r/2$. Consequently **$R_2=r/2$** and the proposed join is impossible. The driver checks 131,072 such starts. For any finer middle modulus $Q=2^k$, $k\ge2$, take $y=N_2(1+Qh,0)$ with centre 1. Its chart agrees with 6 modulo $Q$. The same one-dimensional rotation used above, now with slope $1/\sqrt2$, makes $\rho_1(y/2)$ divisible by four for arbitrarily large $h$. Thus the obstruction persists through every fixed refinement of the middle observation.

For this two-even task one more **initial** radial bit is necessary and sufficient to predict the final radius modulo $Q$ from the initial chart modulo $Q$. Sufficiency follows by halving. On side zero take $t=1$ and radii $2$ and $2+Q$. Both labels are divisible by four and their charts agree modulo $Q$, but the final radii differ by $Q/2$. This price concerns only that final radius.

## What returns to the older lines?

* **Real-dimensional incidence.** [Theories 177, 182 and 186](../poly_complex_atg.md#7-rdic-metrics-and-spectra) separate the chain degree, trace, metric and continuation data. In particular Theory 182 gives equal threshold spectra and different barcodes. [Campaign XI](campaign11_rdic_fox.md#3-rdic-gives-the-local-mass-a-real-dimension) integrated a projection trace. [R3](retrospective/dimension.md) used the heat law on random cubes. Here a sequence of projection traces recovers an address dimension through a rate. The signed integer gaps and false join supply independent tests of what can follow what. No fractional boundary map is needed.
* **Derivative preservation.** The original `/tmp/collatz-fractal.md` was unavailable on review. The [LIII assessment of the Collatz handoff](campaign53_fractal.md#4-which-pictures-survive-a-change-of-interpolation) and [LIV examples](campaign54_dimension.md#finite-analytic-examples) retain integer jets while changing dynamics between integers. If two interpolations agree to order $m$ at every integer, composing with $N_a$ gives identical mixed derivatives through total order $m$ at every integer chart point. The difference vanishes to that order after substitution since the label increment is $(8r+2a-3)\Delta r+\Delta t+4(\Delta r)^2$. Differentiating only in $t$ recovers the original derivatives. The chart assertion concerns the next integer **label**. It supplies no smooth turn across a corner.
* **Next tests in both directions.** Use the guard to predict the trace on new complete rings, with clipped arcs as a control. Return the spiral gaps to the [continuation test](campaign54_maskreplay.md) by finding the minimum history for a specified future list of radial residues on each clock. Compare the number of compatible gaps with the cost of retaining one consistent assignment. Keep the unbounded-horizon question separate. The number and size of the allowed integer gaps here depend on $L$.

Run `python -B -m composition.lv_pilot.radius` and `python -B -m unittest test_lv_radius`. The tests recover heights from endpoints, compare the charts with the original spiral, recompute the finite coverage using a table of odd squares and check the incompatible joins. These are finite checks of the arguments above.

## A weighted ring trace for the derivative-preserving examples

The ordinary fraction of passing sites sees the binary metric. There is also a direct way to obtain the **real** dimension on the same rings once the two inverse branches are supplied. Work with the separated branches $L_0,L_1$ of [LIV](campaign54_dimension.md), and put $U_w=\sup_I|L_w'|$ for their composition. Write $w_k(n)$ for the first $k$ shortcut bits at site $n$. On any ring with $2^k\mid8r$ the following weighted diagonal trace is exact for every $s\ge0$.
\[
 Z_k(s)=\frac{2^k}{8r}\sum_{n\ {\rm on\ ring}}
 1_{\{w_k(n)\ {\rm passes}\}}U_{w_k(n)}^s
 =\sum_{w\in {\rm Pref}_k(K_C)}U_w^s .
\]
The right equality uses only the residue count. One can also implement each weight as the length of an auxiliary interval, as in the [RDIC projection model](campaign11_rdic_fox.md#3-rdic-gives-the-local-mass-a-real-dimension). At $s=0$ this is the unweighted count. Using $2^{-k}$ in place of each $U_w$ recovers the binary formula.

**Claim.** $P(s)=\lim_k k^{-1}\log Z_k(s)$ exists and has unique nonnegative zero $D_C$ for the supplied real metric.

The chain rule and shift invariance give $Z_{k+l}\le Z_k Z_l$. If $0<\lambda\le|L_i'|\le\theta<1$, the change in pressure per unit increase of $s$ lies between $\log\lambda$ and $\log\theta$. Thus the limit exists, is continuous, starts nonnegative and eventually becomes negative. Negative pressure implies a vanishing Hausdorff sum by covering with all length-$k$ cylinders.

Conversely, suppose $s>\dim_H K_C$ in the real metric. By [bounded distortion and separation](campaign54_dimension.md#why-there-must-be-a-strict-gap), a set of positive diameter meeting at least two coded points fits, after restriction to the coded set, inside their longest common prefix cylinder with $U_w$ at most a fixed multiple of its diameter. Indeed take the longest prefix shared by the entire intersection. Two members then separate across the gap of the child strips. Singletons admit arbitrarily deep cylinders. Compactness gives a finite prefix cover of nonempty words with $q=\sum U_w^s<1$. Let $m$ be its maximum length. Parse each infinite address successively by cover words up to the first length at least $k$. Each stopped string has length less than $k+m$. For its length-$k$ prefix $u$, bounded distortion with constant $H$ gives $U_u\le H\lambda^{-m}\prod U_w$ along the parsing. Each stopped string has just one such prefix. Summing over the strings, including extra formal concatenations for an upper bound, gives
\[
 Z_k(s)\le (H\lambda^{-m})^s\sum_{j\ge\lceil k/m\rceil}q^j .
\]
Thus $P(s)<0$, proving the claim. The zero tests the choice of real interpolation. No unweighted finite ring observation or finite collection of integer derivatives can determine it across the LIV family. In particular at every finite $L\ge3$ the attainable mixed dimensions for 70 and 94 are exactly **all** $4<d_{70}<d_{94}<5$.

There is a useful independent check on the meaning of addition. For the [R3 random-cube law](retrospective/dimension.md) $H_{d,h}(t)=(1+(1-e^{-ht})/h)^{-d/2}$, put $\mathcal D=-e^{ht}\partial_t$. At a positive fitted dimension $d=D_C$ the four-unit increment obeys
\[
 H_{d+4,h}=H_{d,h}H_{4,h}
 =\frac{\mathcal D^2 H_{d,h}}{(d/2)(d/2+1)}.
\]
The first equality uses independence in that law. The second follows by two differentiations, each retaining the clock factor. For the actual radius system the four comes from the proved product projection and finite gaps. Identifying its heat operator with the R3 model would require an additional construction. Preserving integer derivatives of the Collatz interpolation, weighting by derivatives of its real inverse branches and differentiating a heat trace in time are three different operations.
