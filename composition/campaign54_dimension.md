# Two dimensions from the same integer jets

[Integer and 2-adic histories](campaign53_fractal.md) · [Sharp height controls](campaign54_guard.md) · [Clocks](campaign54_cuts.md) · [Finite context checks](../artifacts/campaign54/metric.json) · [Explicit interpolations](../artifacts/campaign54/perturb.json) · [Complex disks](../artifacts/campaign54/portraits.json)

## Exactly which pairs of dimensions are possible?

Let $I=[4,6]$. Use the same two strips $[4.25,4.75]$ and $[5.25,5.75]$ as in [LIII](campaign53_collatz.md#two-analytic-metrics-for-the-same-addresses). Consider entire functions real on the real axis with an increasing and a decreasing branch respectively across $I$ in these strips, uniformly expanding there. More precisely, require two specified inverse maps $L_0,L_1$ on $I$, each with derivative magnitude strictly between zero and one and image inside its strip. The real image of a binary address $b$ is the unique point of the nested intervals $L_{b_0}\cdots L_{b_{n-1}}(I)$.

For guard $C$, take the same set $K_C$ of infinite addresses throughout. On **each finite prefix**, initialize the height to 1 at the right and read backwards with maps $q\mapsto 2q$ and $q\mapsto(2q+1)/3$. Every intermediate height must be at most $C$. Write $D_C$ for the Hausdorff dimension of its real image. The binary metric and ordered addresses are fixed. The integer interpolation used as a reference is
$$
 F(z)=z+\tfrac14-(z/2+\tfrac14)\cos(\pi z).
$$

**Theorem.** Fix any finite order $m\ge0$. Require agreement with $F$ through derivative $m$ at **every** integer. One may also require $1/2$ to be a fixed point with any prescribed real derivative $\tau$. The attainable pairs are exactly
$$
             \boxed{0<D_{70}<D_{94}<1.}
$$

In particular both $(1/3,3/4)$ and pairs arbitrarily close to the diagonal from above are possible. The theorem concerns the two chosen real branches. It does not determine the global real or complex dynamics. No integer is required to remain in these strips. For any positive integer the interpolation gives the same shortcut trajectory, and the prescribed ordinary expansion of each odd shortcut is unchanged. The proof below is a project deduction. The [finite verifier](fiftyfour/metric.py) checks combinatorial inputs and a numerical choice of margins. There is no claim of a symbolic formula for the final polynomial coefficients.

### Why there must be a strict gap

Write $L_w$ for the composition named by $w$, $d_w$ for its minimum derivative magnitude and $r_w$ for the length of $L_w(I)$ divided by two. All compositions have uniformly bounded distortion. Indeed $\log|L_b'|$ is Lipschitz on $I$ and the suffix distances in a composition are bounded by $2\theta^j$ with $\theta=\max_b\|L_b'\|_\infty<1$. Summation gives a constant $H\ge1$ with $d_w\ge r_w/H$ and $\|L_w'\|_\infty\le H r_w$. Two addresses with maximal common prefix $w$ therefore have distance between fixed positive multiples of $r_w$, using the gap between the strips. At each refinement a fixed fraction of every cylinder is missing. In particular $D_{94}<1$. Explicitly the sum of level lengths decays geometrically, while the smallest relative length is at least $(\min_b d_b)^n$. These inequalities still give decay for powers slightly below one.

We will use this elementary lower bound. If a finite collection of disjoint cylinder maps has $\sum d_w^t>1$, its concatenation set has dimension strictly larger than $t$. Increase $t$ slightly while preserving the inequality and give each block probability proportional to the corresponding power of $d_w$. Products bound cylinder masses by a constant times the same power of their lengths. Stopping at the first cylinders shorter than a ball diameter, their lengths are uniformly comparable to it by distortion and finiteness. Only boundedly many disjoint such intervals meet the ball, giving the lower bound. The two words $011,0111$ concatenate within $K_{10}$ by checking the terminal height 10. For a disjoint pair use $0110111$ and $0111011$. This gives $D_{70}>0$.

Use the marker
$$
        P=000000111110,\qquad q(P)=17600/243>70.
$$
It is absent in $K_{70}$. Let $B=1^{18}P1^{18}$. Put $g=93(2/3)^{18}$. After the right padding the height is at most $1+g$ for any terminal height at most 94. The highest point in the marker is bounded by
$$
 64\bigl(1+(2/3)^5(1+2g)\bigr)<74.
$$
After the left padding the height is again at most $1+g$. For any finite $K_{70}$ word $w$, the slope of every suffix height as a function of its terminal height is bounded by its value at one, hence by 70. All its heights are at most $70(1+g)<94$. Thus arbitrary concatenations of $wB$ are in $K_{94}$. This argument for complete blocks also proves the prefix condition, since dropping their right-hand ends can only decrease earlier heights. The code $wB$ is prefix-free even for different lengths. The marker cannot appear earlier inside $w$, end in the padding, or bridge 18 ones. At its actual location there is only one possible start of the run of six zeros.

Put $t=D_{70}$. At each length $n$, sum over all distinct prefixes $w$ from $K_{70}$. We have $\sum (H r_w)^t\ge1$. Otherwise a slightly smaller exponent would still give a strict upper bound below one. By shift invariance, concatenating such covers in blocks of length $n$ would then give dimension below $t$. Therefore $\sum d_w^t\ge H^{-2t}$ independently of $n$. As $d_{wB}\ge d_w d_B$, using all lengths through a sufficiently large finite cutoff gives $\sum d_{wB}^t>1$. The disjoint lower bound proves $D_{94}>D_{70}$.

### Two disjoint families of short histories

Take the shifts of concatenations from the following two lists.

| Family | Blocks | Bound on height | Length-42 contexts | Length-43 contexts |
| --- | --- | ---: | ---: | ---: |
| A | $011,\ 0111$ | 10 | 9,540 | 11,645 |
| B | $P1^{18},\ P1^{19}$ | 74 | 54 | 55 |

For A use the calculation at ten. For B use the upper bound through $P$ above, since the right padding of each block suffices. Every 42-letter context from B contains a full marker. From any position the next marker begins at most 30 steps later. No A context even contains $00$.

Use a vertex $v$ for a window of 42 future bits. A backward edge prepends $b$ and discards the last letter, so its label is $bv$. For either family keep exactly the edges that occur inside its concatenations. Infinite chronological histories all of whose windows belong to the family are its allowed shifts. For A the gaps of ones between zeros have length two or three. For B, six zeros mark each new block. Two consecutive such starts have separation 30 or 31, with the intervening pattern specified in the table. Both starts and the intervening pattern are visible in a window of 43. The leading fragment is legal by occurrence of the first window. Equivalently, one can follow the graph backwards on a stationary path.

Let $d(v)$ be the number of possible prepended letters in its family. It is one or two. Any path of 31 family steps encounters $d=2$. In A a choice occurs when there are exactly two ones before the next zero. In B it occurs when there are 18 ones before the next six-zero start. The verifier generates the two window languages from partial blocks. Repeatedly retaining only vertices of degree one whose forced successor remained in the preceding set gives maximum forced lengths 3 and 30. The two languages have disjoint vertices. A path using only family edges stays in one family.

### Prescribing inverse slopes

Choose targets $0<a<b<1$. Use parameters $(u,v)$ varying continuously on a rectangle with
$$
   0<u_-<a<u_+<b,\qquad 0<v_-<b<v_+<1.
$$
On the edge prepending bit $i$ to a context $w$ prescribe an inverse derivative magnitude $r(i,w)$ as follows.

* On a family edge take $(1-\epsilon)d(w)^{-1/x}$ with $x=u$ for A and $x=v$ for B.
* On every other edge take a positive constant $\alpha$ much smaller than $\epsilon$.

We have $\sum_i r(i,w)\le1-\epsilon+\alpha<1$, uniformly. We first prove the four sign conditions assuming that the two inverse branches have these slopes at coded points up to uniformly small **relative** error.

On the face $u=u_-$ use exponent $a$. A $K_{70}$ history cannot traverse a B edge. Starting at a fixed future context, a length-31 path using only A edges has product of slope powers bounded above by
$$
         2^{1-a/u_-}\prod_{\text{steps}} d(w)^{-1}.
$$
The products on the right without the leading factor are path probabilities, summing to at most one. A remaining path uses at least one $\alpha$ and there are at most $2^{31}$ paths. Hence the row sum is strictly below one when $\alpha$ is small. This persists at a slightly smaller exponent and with small relative error. Repeating the blocks for every possible terminal context and using distortion gives a decaying sum of cylinder powers, proving $D_{70}<a$. On $v=v_-$ the identical argument at exponent $b$ uses $\max(u_+,v_-)<b$, since an all-family path stays in a single family. Thus $D_{94}<b$ there.

On $u=u_+$ take just A, using probabilities $1/d(w)$ in the backward chain. Over 31 steps the product of the $a$-powers divided by path probability is at least
$$
          (1-\epsilon)^{31a}2^{1-a/u_+}>1
$$
for sufficiently small $\epsilon$. Choose a stationary distribution on this finite graph and read its past in chronological order. Each terminal context gives at most one path per prescribed prepended word. Thus cylinder probabilities are bounded by a constant times the corresponding power of length, by distortion. A final incomplete block costs a bounded factor. The same strict inequality persists at a slightly larger exponent and with small relative error. The ball argument gives $D_{70}>a$. With B on $v=v_+$ it gives $D_{94}>b$.

For example, the [integer checks](../artifacts/campaign54/metric.json) take $(a,b)=(1/3,3/4)$ and parameter intervals $[1/4,1/2]$ and $[2/3,7/8]$. Use $\epsilon=1/4096,\ \alpha=2^{-128}$. The all-family upper factors are below $19/20$ and the remaining contribution below $1/100$. The lower tests even permit replacing $\epsilon$ by $2\epsilon$.

### Realizing the slopes on the specified strips

An independent choice of lengths for the $2^{42}$ cylinders could violate the parent relations. Instead assign **gap lengths** to the full binary tree. Write $k=42$. Start with $g(\varnothing)=1$. Set $g(w)=\eta^{|w|}$ through depth $k$. At greater depths use
$$
          g(iw)=r(i,w_{:k})\,g(w).
$$
Here $w_{:k}$ is the initial $k$ letters. Summing by prepending makes the total at successive depths contract by at most $1-\epsilon+\alpha$ after depth $k$. Hence the sum $S$ of all gaps is finite, uniformly over the rectangle, and can be made arbitrarily close to one by choosing $\eta>0$ small. The masses below every prefix are continuous by uniform convergence.

Take $J=[4.5,5.5]$ of length one. Give the interval $J_w$ length $S^{-1}\sum_z g(wz)$ including the empty extension. Its two closed children go at the ends with an intervening gap $g(w)/S$. Order them by the parity of the number of ones in $w$, reversing at odd parity. For $w$ of length at least $k$, the entire arrangement under $iw$ is the arrangement under $w$ scaled by $r(i,w_{:k})$ with orientation reversed exactly for $i=1$. This follows term by term in the gap sum. Thus on every depth-$k$ interval define the affine map from $J_w$ onto $J_{iw}$. Each shorter gap must map to its corresponding gap at **mean** derivative magnitude $\eta$.

Fill every shorter gap with a continuous positive derivative magnitude below one that matches the two endpoint magnitudes and has the required mean. For example, take linear ramps occupying fraction $\gamma$ at each end and a constant middle value $(\eta-\gamma(a_0+a_1)/2)/(1-\gamma)$ for endpoint magnitudes $a_0,a_1$. Choose $0<\gamma<\eta/2$ and $\eta<1/10$. Integrate with the required sign. This defines $C^1$ maps with $L_i(J)=J_i$. The shrinkage of $S-1$ ensures each $J_i$ lies close to 4.5 or 5.5 respectively. Extend monotonically to $I$ with derivative magnitude positive and below one, using a short ramp from each endpoint to a small positive constant. Keep both images strictly inside the required strips. All choices can be made uniformly and continuously in the two parameters. Each interval $J_w$ is the image of $J$ under the named inverse composition. Thus at coded points the derivative prescription holds exactly. We use this piecewise construction only as a model for approximation.

### Entire approximation and exact target selection

Invert the two maps on their images. Extend each inverse linearly at the two ends of its image to the rest of the corresponding strip. This gives a continuously parameterized $C^1$ target on the two strips with derivative magnitude uniformly greater than one and strict margins at the ends. Fix $2q>m$ positive and even. Start from the entire function
$$
 H(z)=F(z)+\sin^{2q}(\pi z)
 \left[-\tfrac14+(\tau-1-\pi/2)(z-\tfrac12)\right].
$$
It already has all required jets. Approximate the target minus $H$ divided by
$$
            J_*(z)=\sin^{2q}(\pi z)(z-1/2)^2 e^{-z^2}
$$
on the two real strips, where the divisor is nonzero. Connect the two pieces by cubic interpolation of the values and first derivatives in the intervening gap. Approximate its derivative on this whole segment by a Bernstein polynomial and integrate from the left endpoint with the desired value there. The approximation is uniform in the parameters since the derivatives are jointly continuous on a compact set. Indeed the Bernstein average samples within any fixed distance with probability tending uniformly to one by the binomial variance bound. This gives real polynomials $Q$ continuous in the parameters at one common degree, arbitrarily close in $C^1$ to the quotient. Use $H+J_* Q$.

The covering margins and inverse derivative bounds persist. Uniform $C^1$ convergence of the forward branches gives the same for their inverses by strict monotonicity and the derivative formula. With common contraction bound $\theta<1$, a uniform inverse error $\delta$ moves every coded point at most $\delta/(1-\theta)$. Joint continuity of the model derivatives and their uniform positive lower bound therefore yield the relative comparison at the **actual** coded points used above. This step only requires a finite polynomial degree for each prescribed pair and jet order. The construction provides no efficient degree bound.

For completeness the two dimensions are continuous functions of the parameters. The polynomial family has a common distortion bound by compactness, including a common positive lower bound on the gap between strips. At nearby parameters the logarithms of inverse derivative magnitudes at corresponding coded points differ uniformly by at most $\xi$ tending to zero. For codes sharing exactly $n$ initial symbols the ratio of their two real distances in the two metrics is bounded in both directions by a fixed constant times $e^{n\xi}$. Since both distances are at most $2\theta^n$, the change of coding in either direction is Hölder with exponent $1-\xi/|\log\theta|$. Applying the cover definition of dimension proves continuity for either fixed set of codes.

The [Poincaré–Miranda theorem](https://www.tandfonline.com/doi/abs/10.1080/00029890.1997.11990676) now applies to $(D_{70}-a,D_{94}-b)$ with the strict opposing signs proved above. Equivalently subtract this vector from the parameter, project to the rectangle by clipping, and take a Brouwer fixed point. Strict signs exclude boundary fixed points, so both components vanish. This proves the theorem.

## Finite analytic examples

The existence proof does not identify a low-degree polynomial for $(1/3,3/4)$. Here is an explicit separate check requiring no parameter solve. On the same strips take
$$
  F_\sigma(z)=F(z)+(\sigma/2)\sin^8(\pi z)\cos(\pi z),
                 \qquad \sigma=-1,0,1 .
$$
Each agrees with $F$ through order seven at every integer, hence along every finite integer iterate to that order. The following **outward bounds** all use the same guard graphs, addresses and derivative recipe.

| Sign | $D_{70}$ | $D_{94}$ |
| ---: | --- | --- |
| $-1$ | $[.26875853,.27101903]$ | $[.27157235,.27377883]$ |
| $0$ | $[.28010711,.28317319]$ | $[.28298151,.28605400]$ |
| $1$ | $[.29142399,.29671902]$ | $[.29435212,.29968221]$ |

Thus changing only this unobserved term moves the two values by at least 0.02040496 and 0.02057329 respectively. Compare each sign at fixed guard. The two guard intervals at a given sign can overlap at this precision. The strict comparison between guards follows from the proof.

[The strip checker](fiftyfour/perturb.py) bounds $|F_\sigma''|$ by $36+9^2\cdot10/2=441$ using the product of nine trigonometric factors. Directed evaluations on 2,048 equal intervals per strip certify the orientations and derivative magnitudes above three. Dyadic bisection at scale $2^{64}$ encloses the same inverse cylinders through depth four. [The LIII graph proof](campaign53_collatz.md#two-analytic-metrics-for-the-same-addresses) applies with height scale 128 and three remembered future bits. Integer final ratios and logarithm enclosures suffice. The zero-sign estimates contain the sharper LIII intervals.

## What changes off the real strips?

[Complex square checker](fiftyfour/portraits.py) · [Earlier boxes](campaign53_collatz.md#whole-boxes-on-the-complex-portraits)

Refine the original 126 deliberately chosen squares one further level, retaining all prior whole-box conclusions and rechecking the remaining children. At side divided by 16, of 32,256 boxes, 1,214 enter the zero trap, 2,049 the cycle trap and 1,148 the half trap. Another 3,848 cross the modulus-16 cutoff. **23,997 remain unresolved.** A cutoff is a finite observation, insufficient to prove escape.

For a separate stability test take the explicit $H$ above, without the polynomial correction, with exponents $2q=4,8,16$ and $\tau=0,2$. On each of the two historical windows use the **union** of the G0 and G2 center lists for both multipliers and all three exponents. Keep the full square and central squares shrunk by $2^8$ and $2^{24}$. The 26 half-window squares at the smallest scale give the following counts through 160 iterations.

| Exponent | Multiplier | Half | Zero | Cycle | Cutoff | Unresolved |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4 | 0 | 7 | 0 | 0 | 19 | 0 |
| 4 | 2 | 0 | 2 | 3 | 17 | 4 |
| 8 | 0 | 3 | 4 | 2 | 14 | 3 |
| 8 | 2 | 0 | 0 | 2 | 19 | 5 |
| 16 | 0 | 1 | 4 | 0 | 17 | 4 |
| 16 | 2 | 0 | 2 | 0 | 17 | 7 |

Use the same outward disk arithmetic and Taylor update as LIII. For disk center $z$ and radius $r$ write $A=|z|+r$, $E=\exp(\pi(|\Im z|+r))$. For exponent $l$ and either tested multiplier the second derivative is bounded by
$$
       (7+5A)E+\big[10 l^2(2+3A)+24 l\big]E^l.
$$
This follows by distributing two derivatives over the $l$ sine factors and one linear factor. Near an integer, $|\sin(\pi z)|\le4rE$ on the disk of radius $r$ centered at that integer. Keeping at least $l-2$ undifferentiated factors gives a bound below 160 on the three trap disks, so the prior radii and contraction estimates remain valid. Within $1/4096$ of the half, bounding the linear factor by $1/4+3/4096$ gives a second derivative bound below 1,400. Hence the zero multiplier contracts this disk and the multiplier two repels locally. The table concerns chosen neighborhoods with a one-sided certification test. It gives no basin area estimate and does not transfer a complex label to the 2-adic path.
