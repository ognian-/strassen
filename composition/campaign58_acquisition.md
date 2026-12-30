# Geometry of information acquisition

[Interactive experiment](context/driver/acquisition.html) · [Prediction](fiftyeight/acquisition.md) · [Overlap and clock code](fiftyeight/acquisition.py) · [Exact results](../artifacts/campaign58/acquisition.json) · [Checks](../test_composition58_acquisition.py) · [Original Gamma law](campaign58_radial.md) · [Transfer to gradient queries](campaign58_encounters.md)

**Include this as a recurring question linking RDIC, Gamma and search.** The 30 December handoff `gd-gamma-rdic.md` proposed recovering the hidden law from hits and testing the price of reaching a continuation. Here is a result in the other direction. Hold fixed the geometry, the observable one-time distribution and even the spectrum of the hidden transition. A single bit must arrive **strictly earlier** under one transition. Under a related pair the ratio of the numbers of attempts can grow without bound. At the end we give two processes that agree on entire fixed-radius streams but separate on the second query if its radius can change.

These are results for a specified geometric experiment. The [Zhou, Liu and Suzuki preprint](https://arxiv.org/abs/2612.39689v1) concerns a value and gradient oracle. The [separate audit](campaign58_encounters.md) treats that stronger observer and distinguishes a distributional calculation from the worst-case theorem.

## A real chart change with a hidden sign

Use the projective charts of Theory 317 (`poly_complex/theory317-charts.md`), including the point in its saved `theory317-charts.json`. The additional unknown is a sign on the middle homogeneous coordinate. In $U_0$ let
\[
  (x,y)=(\sigma(1+i),2-i),\quad \sigma\in\{-1,1\}.
\]
The two inputs agree in the sign-blind readings $x^2,y$. They differ in $U_1$ and $U_2$,
\[
  \phi_{10}(x,y)=(1/x,y/x),\qquad \phi_{20}(x,y)=(1/y,x/y).
\]
The receiver knows these maps. Its uncertainty concerns the **input** to them. Denote the two possible $U_1$ images by $c_\sigma$. They are antipodes in chart coordinates with norm $\sqrt3$. All points in either chart-coordinate ball of radius $1/8$ around them lie in the triple overlap. The replay verifies the transition and Jacobian cocycles and pullback of the Fubini–Study metric
\[
   G(z)=\big((1+z^*z)I-zz^*\big)/(1+z^*z)^2 .
\]
The sign change comes from the unitary homogeneous map $\operatorname{diag}(1,-1,1)$. Local metric data up to this transport and unsigned lengths do not disclose the sign. A marked reading of $\Re(1/x)$ does. Transporting the labelled tangent $(0,1)$ gives $(0,1/x)$, whose real projection supplies the very same bit. Either is a single priced reading. Supplying the full coordinate array would disclose it for free.

At attempt $j$ the hidden point in $U_1$ is $c_\sigma+T_j V_j/8$, where $V_j$ is independently uniform on the **real four-dimensional unit ball** and $0<T_j\le1$. The observer chooses a ball of radius $1/16$ in this chart, and receives one bit of membership. This is a declared Euclidean measurement in a chart. No assertion identifies its probability with that of a Fubini–Study geodesic ball. A query can meet at most one patch. At a given patch the central query maximizes the conditional probability simultaneously for every scale, by the volume bound for two intersecting balls. It succeeds with probability
\[
                      q(T)=\min(1,(1/(2T))^4).
\]
The receiver can randomize, pays for each query, and must obtain a hit with probability at least $1/2$ for **each** sign. We bound the worst number of paid actions. Both laws are public.

## A candidate path proof for adaptive decisions

Consider a fresh iid scale or a single shared scale with the same marginal. For $k$ attempts assigned to the correct patch write
\[
  f(k)=(1-\mathbb E q)^k\quad\text{or}\quad
  f(k)=\mathbb E(1-q)^k,
\]
respectively. Both are decreasing and discretely convex. For $n$ total attempts, suppose $b$ have to be made before the sign is revealed. Setting $b=n$ allows no mark. The optimal guaranteed probability is
\[
  1-\tfrac12\left[f(n-\lfloor b/2\rfloor)+f(n-\lceil b/2\rceil)\right].
\]

Fix the random seed. Feed the receiver a string of misses even beyond the date when it would actually have hit. Its first $b$ candidate queries are now independent of the hidden draws and sign. On the event of no earlier hit they agree with the actual queries. After the sign is told, assign every remaining query to the correct patch. For fixed scales a missed path has probability at least the product of the corresponding central miss probabilities. A partially intersecting ball cannot improve this. Average over the scales **after** forming the product. If $a$ of the blind queries were for the positive patch, averaging also over signs now costs at least $(f(n-b+a)+f(n-a))/2$ in failure. Convexity forces the balanced split. A fair coin choosing which patch gets any extra attempt attains equality for each sign. This proves an adaptive lower bound without treating the conditional law after a miss as a fresh draw. It is the finite counterpart of the candidate-query precaution in [Appendix D.3](https://arxiv.org/pdf/2612.39689v1#page=33).

**Why the precaution matters.** With a shared scale, after a miss at the correct patch the chance of hitting there next is $(\mathbb E q-\mathbb E q^2)/(1-\mathbb E q)$. In the experiment below it is $3/16$, whereas the unconditional chance is $7/16$. A known scale alone cannot improve the one-shot centred decision. If the receiver learns the shared scale before all queries, each conditional optimum still uses the balanced blind split. Knowledge of the sign is operationally different.

## Same one-time curve and spectrum, different prices

Take two hidden fair bits $(a,b)$ initially independent. In the first chain keep $b$ and refresh $a$ at every step. In the second keep $a$ and refresh $b$. Both transition matrices are symmetric rank-two projections with eigenvalues $1,1,0,0$. In both use the same emission rule depending on $a$, with scale $13^{-1/4}$ or $1$ equally likely, hence $q=13/16$ or $1/16$. The single-time distribution, support and every one-time hit probability agree. The second chain retains the direction in function space to which the emission is sensitive. The first discards it.

The same deadlines hold for the ordinary Gamma control of the handoff, $X,E$ independent rate-one exponentials, $T^2=X/(X+E)$ uniform. Indeed for $k\ge1$ this gives
\[
  \mathbb E q^k=1/4+\frac{1/4-4^{-2k}}{2k-1}.
\]
The two-scale and continuous controls agree at orders one and two, $7/16$ and $85/256$. Their third moments are $1099/4096$ and $6143/20480$, respectively. Matching the first deadline does not identify a full law.

| Attempts, sign availability | Fresh scale | Shared scale |
|---|---:|---:|
| One, known at start | $7/16$ | $7/16$ |
| Two, known at start | $175/256$ | $139/256$ |
| Two, disclosed after one | $287/512$ | $251/512$ |
| Two, never disclosed | $7/16$ | $7/16$ |
| Three, never disclosed | $287/512$ | $251/512$ |
| Four, never disclosed | $175/256$ | $139/256$ |

Thus the cheapest unmarked attempts are **three versus four**. With only two attempts, an early mark can wait until after one attempt in the fresh system and is compulsory **before the first** in the shared one. One bit is necessary in the deterministic disclosure alphabet since a single message leaves the same problem. Charging one additional action for the mark, both can finish for three. This experiment separates one-time geometric information, the transition spectrum, and the alignment of the observed function with the persistent subspace.

**Unbounded price ratio.** Give the sign. Take two independent uniform three-state labels, and again refresh one or the other. The first label gives $T=r$ on one state and $T=1$ otherwise, at relative query radius $0<r\le1/2$. Here $q=1$ or $r^4$. At each $r$ the two systems are isospectral and have identical emissions and single-time distributions. Two fresh attempts suffice since $1-(2/3)^2>1/2$. For the shared label one needs
\[
                   \left\lceil\frac{\log(3/4)}{\log(1-r^4)}\right\rceil
\]
attempts, of order $r^{-4}$. Exact rational checks at $r=1/2,1/4,1/8$ give 5, 74 and 1179. This varies the common law **between** comparisons. It does not assert a divergent ratio for a single fixed pair of scales as the query radius vanishes.

## Can a scale reading replace a sign?

On the fresh two-scale experiment keep the sign hidden for all three attempts. A sender sees the **first two scales** before attempt two, including the scale about to be used. It sees neither the sign nor the ball samples. A single message at this time gives the following sharp guaranteed success probabilities.

| Available messages | Success |
|---:|---:|
| 1 | $287/512$ |
| 2 | $77/128$ |
| 3 | $619/1024$ |

Even a sender knowing all three scales in advance cannot do better at these alphabet sizes. For fixed central miss probabilities $a_1,a_2,a_3$ and seed, each message either assigns all three attempts to one patch or isolates one index $i$ on a patch by itself along the path of misses. Assigning all to one is dominated in the average over signs, since $1+a_i a_j a_k\ge a_i+a_j a_k$. The best success with a list of singleton indices $I$ is thus at most
\[
  \mathbb E\max_{i\in I}\left(1-\tfrac12(a_i+\prod_{j\ne i}a_j)\right).
\]
Average over the eight equally likely words in $3/16,15/16$ to obtain the table. A common fair choice of first patch realizes the average for both signs. The best isolated index minimizes $a_i$, since comparing $i,j$ has difference proportional to $(a_i-a_j)(1-a_k)$ in miss probability. With two messages use the better of the first two, keeping the first two attempts on opposite patches. With three, isolate the third if both first miss probabilities are high. Otherwise isolate a minimum among the first two. Three different uniquely best indices occur, each on a positive mass of inputs. If the sole message must wait until after two attempts, the first two have already been assigned together or apart. Even an unlimited alphabet then achieves at most the two-message value, attained by splitting them. A scale reading has a deadline of its own. On a shared scale all three choices tie.


## What if every fixed-radius stream agrees?

The [radial inverse](campaign58_radial.md) recovers the marginal, hence predicts the correlation $\mathbb E q^2-(\mathbb E q)^2$ of two hit indicators if the scale is shared and the directions are independent. Shared scale uses the same radial transform with $2m$ in place of $m$. Under unknown dependence we can instead recover the **entire joint scale law**. Write $X_i=T_i^m$ and
\[
  K(x,y)=\mathbb E\big[\min(1,x/X_1)\min(1,y/X_2)\big].
\]
The two arguments are separately chosen powers of test radii, with known correct centre. Independence of the sampled unit-ball vectors given the scales is essential. On positive arguments right derivatives exist by dominated convergence locally, including at atoms. Acting successively with $1-x\partial_{x+}$ and $1-y\partial_{y+}$ gives the joint distribution function $\Pr(X_1\le x,X_2\le y)$. The same product of one-dimensional inverses works at any finite number of times.

Even **all lengths** at each fixed radius can miss information. Use five hidden states with $1/X_i=5,4,3,2,1$ respectively (here $i$ indexes states). Set
\[
 a=(1,-1,0,0,0)^T,\quad b=(0,0,1,-2,1)^T,\quad
 D=ab^T+ba^T,\quad P_\pm=\mathbf1\mathbf1^T/5\pm D/20.
\]
Use the uniform initial law. The matrices are strictly positive, symmetric and stochastic. Swapping the first two states conjugates them. Keep the **same labelled emission vector** $q_i(x)=\min(1,x/X_i)$ in both experiments.

At fixed $x$, either $a^Tq=0$ (if $x\ge1/4$) or $b^Tq=0$ (if $x\le1/3$). The same vanishing holds for the miss vector. For any finite hit/miss word expand its probability by selecting the constant matrix or $D$ at each transition. Constant matrices split a term into products of runs. A run with an odd number of $D$ factors must vanish. Indeed the diagonal emission matrices preserve the disjoint coordinate blocks of $a,b$, while $D$ switches blocks. The two endpoints of an odd run must pair once with $a$ and once with $b$. One pairing vanishes. Thus only even powers of the sign survive, and the complete fixed-radius observation laws agree.

At consecutive fourth powers $1/5,1/2$ the two joint hit probabilities are **$539/1000$ and $541/1000$**. One observation never distinguishes the laws. Two different radii suffice at the level of exact probability laws. A single physical pair of bits cannot identify the model with certainty. This is a reason to import mixed measurements into the [return study](campaign58_visits.md) and to price repeated sampling separately from identifying a mathematical functional.

## What to keep in scope

Track the joint response to two distinct observations, the temporal relation of hidden draws and the actual cost of acquiring a mark. At a chart change, measure the earliest useful sign under the real transition rather than treating a chart name as a licence to read the whole input. In reverse, ask whether the quantitative encounter tests from the gradient proof predict a change of decision date **before** the next chart is opened. Here the control spectra concern Markov operators. Spectral growth of a Laplacian, Hausdorff dimension, trace dimension and small-ball concentration remain different questions. The finite examples do not identify those quantities.
