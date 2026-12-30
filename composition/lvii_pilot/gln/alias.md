# Aliases of the integrated wave

[Ordinary RH in Lean](wave.md) · [Wave normalization](covariance.md) · [Primitive return filter](delays.md) · [Feedback](flags.md) · [Calculations](alias.py) · [Record](../../../artifacts/campaign57_pilot/gln_alias.json)

The critical-line specialization used in the review has an arithmetic advantage. In a finite part of the integrated wave the amplitude carries information about **which lift of a phase** produced it. It is important to keep the multiplicity constraint when passing to an observable.

For positive frequencies let
\[
  W(t)=\sum_{\gamma\in S} w_\gamma\cos(\gamma t),\qquad |S|\le r,\qquad w_\gamma>0 .
\]
We merge repeated frequencies. Clock $P>0$ returns $W(2\pi k/P)$ for $0\le k<2r$. All clocks share the time-zero reading. All statements are about exact real values. We allow arbitrarily large frequencies.

* For the integrated weights $w_\gamma=m_\gamma/(1/4+\gamma^2)$ with positive integers $m_\gamma$, **one clock with $P=1$ and one extra reading $W(1)$ determine everything**. Neither $r$ nor the largest frequency affects the choice of the extra time. The same is true with a common known scale, for example the factor two from conjugate pairs.
* For arbitrary positive weights and $d$ rationally independent frequency periods the first ambiguous sizes are shown below. One properly chosen mixed reading raises the first failure to $2^{d-1}$, the best possible using one fixed extra time.
* After observing the separate clocks, a single **adaptive** reading suffices for arbitrary finite unit-weight sets, given two independent clocks. For unknown real weights we can quantify the remaining choice by the dimensions of explicit polytopes. Even that dimension can underestimate the cost by one.

| Independent clocks | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Smallest $r$ permitting ambiguity, clocks alone | 1 | 3 | 4 | 12 | 16 | 48 | 64 |
| With the extra mixed time specified below | 2 | 4 | 8 | 16 | 32 | 64 | 128 |

The ambiguity constructions concern possible real spectra. They do not purport to construct zeros of a zeta function. The arithmetic result applies to a finite selected part, or to differences with at most $r$ changed positive frequencies on each side and a common background. It uses no conjecture about rational relations or simplicity among actual ordinates. It does not reconstruct an arbitrary infinite spectrum from finitely many samples.

## What a clock really reports

Push the weights forward to $x=\cos(2\pi\gamma/P)$. Since $\cos(k\theta)=T_k(\cos\theta)$ and the Chebyshev polynomials through degree $2r-1$ form a basis, equality of the clock readings is exactly equality of these projected measures. For the converse use polynomial interpolation on the union of at most $2r$ nodes. In particular every later reading on the same clock is redundant once these agree.

Equivalently, put half the mass at each of $\pm\gamma$. Equality on the clock is equality of these symmetric measures modulo $P$. Indeed a cosine value is precisely a pair of conjugate phases, or a single fixed phase. This accounts also for the residues at $0$ and $P/2$. For the difference of two spectra, delete zero coefficients after merging. Then the signed coefficients in **every** residue class must sum to zero. This last assertion is the interface with incidence, folding and the digit line.

## The arithmetic advantage

Take $P=1$. Suppose a signed frequency $\lambda$ survives with nonzero coefficient in a difference invisible on this clock. Look only at its row $\lambda+n$ with $n$ in a finite subset $A$ of the integers containing zero. For nonzero algebraic numbers $a_n$, with the factor two removed, we have
\[
   \sum_{n\in A}\frac{a_n}{(\lambda+n)^2+1/4}=0 .
\]
Multiplying through gives a nonzero polynomial in $\lambda$ over the algebraic numbers. To see it is nonzero evaluate the numerator at $i/2$. Only the term with $n=0$ survives, and its remaining factors are $n(n+i)$ for $n\ne0$. Thus **every surviving frequency is algebraic**, and so is its signed coefficient. The reading at time 1 is the sum of those coefficients times $\exp(i\lambda)$ over distinct signed frequencies. The [linear independence form of Lindemann–Weierstrass](https://isa-afp.org/entries/Hermite_Lindemann.html) forces every coefficient to vanish. This proves uniqueness. Any positive algebraic clock period and any nonzero algebraic extra time work by the same argument. The proof applies to algebraic multiplicities as well.

This is an identification theorem. With a known upper bound $M$ on integer multiplicities one can make the candidate stage finite in exact arithmetic. In any nonempty cosine class of remaining mass $a$, at least one of its at most $r$ summands has mass $\ge a/r$, hence $\gamma^2\le Mr/a-1/4$. Enumerate the finitely many lifts and multiplicities for such a summand, subtract and repeat. Without this bound, enumeration with a termination certificate is a separate problem.

A single clock can lose information even with unit multiplicities and equal cardinalities. Write $f(t)=1/(1/4+t^2)$. There is an $x$ strictly between $1/2$ and $1$ with
\[
 f(x)+f(x+2)=f(1-x)+f(x+3).
\]
The left minus right is positive at $1/2$ and negative at $1$. These four positive frequencies are distinct in that interval and all have the same cosine on clock 1. The two sides give different spectra of size two with identical complete clock histories.

### A second proof with two whole clocks

There is a way to avoid using independence of exponentials if we can choose two periods. Let $P_1=\theta$, $P_2=\theta^2$ for a fixed positive transcendental $\theta$. In a hypothetical ambiguity, the two cleared row polynomials in a surviving $\lambda$ would have a common root. Their resultant as a polynomial in the indeterminate $t$ replacing $\theta$ is **nonzero**.

Indeed, for each fixed row with period $P$, substitute $\lambda=Pz$, set $\delta=1/(2P)$ and remove the common power of $P$. The polynomial is
\[
 F_\delta(z)=\sum_{n\in A}a_n\prod_{j\in A\setminus\{n\}}\big((z+j)^2+\delta^2\big).
\]
Its value at $z=0$ tends to $a_0\prod_{j\ne0}j^2\ne0$. Its leading coefficient stays fixed. To verify the latter fact, let $k$ be the first index with $\sum a_n n^k\ne0$. Vandermonde gives $k<|A|$. The coefficient of $z^{-k-2}$ in $1/((z+n)^2+\delta^2)$ has leading term $(-1)^k(k+1)n^k$ in $n$ and lower terms of smaller degree in $n$. Thus the first nonzero coefficient of the summed Laurent series is independent of $\delta$. Clearing the monic product gives the assertion. Consequently every root has $|z|$ bounded above and away from zero as $P\to\infty$. The two rows therefore require $|\lambda|$ of orders $t$ and $t^2$ simultaneously, impossible for large real $t$. This proves the resultant claim and contradicts transcendence at $\theta$.

For rational multiplicities and fixed $r$ even an algebraic design works. With $N_i=|A_i|-1\le 4r-1$ the unscaled numerator degrees in $\lambda$ are at most $2N_i$, and their degrees in $t$ at most $2N_1$ and $4N_2$. The resultant has degree at most $12N_1N_2$. Choose positive $\theta$ of degree greater than $12(4r-1)^2$, for example the corresponding next root of 2 by Eisenstein. A nonzero constant row can simply be discarded as an immediate contradiction. In the actual two-row argument each row has at least two terms and positive degree in $\lambda$.

## What changes with arbitrary positive weights?

Write $h_j=2\pi/P_j$ for $d\ge2$ clocks with $\mathbb Q$-independent $P_j$. The first ambiguous size is
\[
  \tau(d)=
  \begin{cases}
  2^{d-2},&d\ \text{even},\\
  3\cdot 2^{d-3},&d\ \text{odd}.
  \end{cases}
\]
The lower bound holds for arbitrary real weights. Equality is attained with unit weights.

**Incidence bound.** The signed symmetric difference has at most $4r$ atoms. On each translate of $H=\sum_j\mathbb ZP_j$ identify the frequencies with a subset of $\mathbb Z^d$. Independence makes coordinates unique. The residue constraints say that all axis-parallel line sums vanish. A nonzero such array has at least $2^d$ entries. Indeed each axis has at least two active levels, and each nonzero slice is itself an array of the same kind in dimension one less. If every axis has just two levels, changing one coordinate reverses sign, so the array is a scalar times the full alternating box. Otherwise some axis has at least three levels and the size is at least $3\cdot 2^{d-1}$.

With fewer than $2^{d+1}$ entries there can be only one active translate, and it must be invariant under inversion. Choose centred coordinates by writing the translate as $\lambda_0+H$, using $2\lambda_0\in H$ and absorbing its half-integer coordinates into the lattice. Now inversion acts by negation on every coordinate. An alternating binary box is symmetric exactly for even $d$. This proves both lower bounds.

**Sharp examples.** Use signed coordinates to denote actual frequencies $\sum x_jP_j$. For even $d$ take $\prod_j(\delta_1-\delta_{-1})$ in the separate coordinates. For odd $d$ place a directed triangle on $\{-1,0,1\}$ in the first two coordinates, with coefficient $+1$ on $(-1,0),(0,1),(1,-1)$, $-1$ on their reverses and zero on the diagonal. Tensor with the binary differences on all remaining axes. Both arrays are invariant under inversion and have no atom at zero. Each has equally many plus and minus entries. Taking absolute frequencies, one per inversion pair, gives the two unit-weight lists.

For $d=3$ write $(a,b,c)=(P_1,P_2,P_3)$. An explicit pair is
\[
  \{|c-a|,|c+b|,|c+a-b|\},\qquad
  \{|c-b|,|c+a|,|c-a+b|\}.
\]
It is the same obstruction as a signed circulation whose marginals vanish, now placed on the real frequency line.

**Loss of entire clocks.** Define $\tau(1)=1$ and let $k$ be the largest $1\le k\le d$ with $\tau(k)\le r$. The minimum Hamming distance between distinct spectra, counting a whole clock as one letter, is $d-k$. For the upper bound install the construction on any $k$ of the clocks, using a single shifted frequency when $k=1$. The lower bound follows because agreement on more clocks would violate their threshold. Hence $e$ arbitrary corrupt clocks and $s$ flagged erasures admit exact worst-case correction precisely when $2e+s<d-k$. This statement presumes the separate readings including time zero are independently supplied to each clock. If a single irreplaceable common reading is itself corrupted the model changes.

## One additional mixed reading

Choose $T$ for which $x\mapsto e^{iTx}$ is injective on $H$. This is equivalent to $Tx\notin 2\pi\mathbb Z$ for every nonzero $x\in H$. There are explicit designs in which **$T=h_1+h_2$**. For example take $\theta=2^{1/(d+1)}$ and $P_j=\theta^j$. A putative relation gives
\[
 (1+\theta)\sum_{j=1}^d n_j\theta^{j-1}=m\theta .
\]
This polynomial relation of degree at most $d$ must be identical by Eisenstein. Evaluating at $-1$ forces $m=0$ and all $n_j$ vanish. The same proof works with any positive transcendental $\theta$. Independence of the $P_j$ alone is insufficient to warrant this particular choice of $T$.

**Theorem.** The separate clocks and the one number $W(T)$ identify every spectrum with $r<2^{d-1}$. No choice of one fixed extra time guarantees recovery at $r=2^{d-1}$, even on unit spectra.

**Proof.** A surviving symmetric difference below this limit has support strictly below $2^{d+1}$. We already know it is on one centred translate, and every axis has either two or three levels. If all axes are binary, its transform is a nonzero product of differences of two phases. All differences of the two levels along an axis are nonzero elements of $H$.

Otherwise take a ternary axis with levels $-v,0,v$ along its frequency direction. Let $A$ be the positive outer slice in the other $d-1$ coordinates. The negative slice is its reflection and the middle slice is minus their sum. With $W_*=2^{d-1}$, if the outer and central sizes are $m$ and $z$, then $z\ge W_*$ and $2m+z<4W_*$. Thus $m<3W_*/2$, forcing the outer slice to be a binary box by the incidence bound. The entire signed difference is therefore
\[
       B+\check B,\qquad
       B=(\delta_v-\delta_0)\otimes A,\qquad \check B(x)=B(-x).
\]
Write $b$ for the frequency at the centre of $B$. Its transform at $T$ is a nonzero real multiple of $i^d e^{iTb}$, since each factor is a phase difference. Here $2b\in H$ and $2b\ne0$, the latter because its coordinate on the chosen axis is $v$. If $B$ and its reflection cancelled at $T$, we would have $e^{2iTb}=(-1)^{d+1}$ and hence $e^{4iTb}=1$, a contradiction. This proves sufficiency without a genericity assumption on real weights.

For sharpness take all $2^d$ distinct **positive** frequencies $\xi+\sum_j \epsilon_jP_j$ with signs $\prod_j\epsilon_j$, $\epsilon_j=\pm1$ and $\xi>\sum P_j$. Each clock kills one factor. The extra reading of the difference is
\[
    \operatorname{Re}\left(e^{iT\xi}(2i)^d\prod_j\sin(TP_j)\right).
\]
For any fixed nonzero $T$ choose $\xi$ arbitrarily large to make this zero. At $T=0$ it already vanishes. The two sides have $2^{d-1}$ frequencies each.

The restriction on $T$ matters. For $P_1=\sqrt2, P_2=\sqrt3$, for instance, $(h_1+h_2)(3P_1-2P_2)=2\pi$. This exhibits failure of injectivity on $H$ even though the two periods are independent. To see an actual alias, append $P_3=\sqrt5$ and use the triangle example with $(a,b,c)=(3P_1,2P_2,P_3)$. The phases of $a$ and $b$ agree at the mixed time. Interchanging them negates the signed triangle but leaves its evaluation unchanged. The two spectra of size three survive.

## When may the last time depend on what the clocks saw?

Assume two independent periods and retain both separate histories. Each reported phase node of one clock and one of the other permit at most **two** positive lifts in common. Choose signs of the two phases. For fixed signs their real lifts agree at most once by independence of the periods. Reversing both signs yields the same absolute lift. Consequently there are at most $2r^2$ candidate frequencies. This bound uses positivity, which prevents cancellation of a node within either input spectrum.

For unit masses, or known positive integer masses up to a total bound, only finitely many candidates remain. For each pair the difference of the two cosine sums is nonzero as an analytic function. This follows, for example, by even differentiation at zero and the Vandermonde matrix on squared positive frequencies. Avoiding the zeros of finitely many such differences gives a single time distinguishing every remaining pair. We may choose even from $|n h_1+m h_2|$ with integer $n,m$, since the set is dense. This is a decision with access to exact histories, with no bound on the integer coefficients or the cost of computing the time.

For unrestricted weights, choose the remaining support in all possible ways. On each support solve the two sets of marginal equations with nonnegative weights. The result is a finite union of compact polytopes. Let $q$ denote the largest affine dimension of a nonempty member. The exact worst number of further readings **conditional on these histories** is between $q$ and $q+1$.

* On a relative interior point of a $q$-dimensional member, fewer than $q$ linear readings leave a line of indistinguishable nearby weights. This holds even along an adaptive path.
* For each affine direction space, cosine evaluation rows span its dual by the same independence argument. Pick $q$ times so the evaluations are injective on each member separately. For any one member there is a nonzero analytic minor, so finitely many such requirements hold together on an open dense set. The times may again use the dense set above. At most one candidate per member survives. One further adaptive time resolves the finite list.

**Both bounds are sharp for every $q\ge0$.** Fix $k$ columns and use the grid
\[
  \xi+iP_1+jP_2,\qquad i=0,1,\quad 0\le j<k
\]
with $\xi>0$ and $2\xi\notin H$ for the two-clock lattice. These are all the candidate frequencies once both row labels and all column labels are present. Indeed a relative sign reversal between the two clock lifts would force $2\xi\in H$. Keep each column sum 1 and the first row sum $1/2$. The first row is an arbitrary point of a simplex, the second is strictly positive in every column. For $k=q+1$ and $r=2k$ this whole simplex has dimension $q$ and $q$ measurements suffice. Take instead $k=q+2$ and $r=2k-1$. Exactly the **boundary** of a $(q+1)$-dimensional simplex is left. Its largest face has dimension $q$.

To defeat any $q$ adaptive readings on the boundary, answer as the centre of the full simplex. At every step the affine kernel through that centre retains a line. Its intersections with the boundary provide two feasible endpoints, so every history supplied to the algorithm is legal even though the centre itself is excluded. Thus $q+1$ is necessary. A dimension-only search estimate misses the extra question.

## Limits and checks

This argument distinguishes exact histories from reliable numerical decoding. For any finite fixed list of times there are arbitrarily large integer shifts whose phases are simultaneously arbitrarily close to one, by pigeonholing the vector of multiples on a torus. Thus even a one-frequency unit signal has no uniform separation margin on the unbounded line. For the integrated weight with fixed multiplicity, high frequencies themselves have arbitrarily small amplitude. The finite comparison is compatible with the [small integer-site gains](resolution.md).

The [checker](alias.py) builds the alternating boxes and triangle examples, verifies the vanishing of every marginal, and tests the small symmetric grids by individual supports. For dimensions two and three it examines 6,414 candidate supports below the mixed threshold across all choices of the number of ternary axes, up to permuting axes. It solves the eligible marginal systems over the rationals. It also checks the bad mixed time, the signs of the two-mass example and the dimensions of the simplex families. The arbitrary-size proofs, the independence theorem and the distinction between exact and stable observations are outside that computation.
