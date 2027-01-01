# LXI · Integral periods predict a price in graph geometry

[Surface construction and normalization](campaign61_weave.md) · [Graph code](sixtyone/weave_net.py) · [Nonplanar certificates](../artifacts/campaign61/weave_net.json) · [Measurement and incidence tables](../artifacts/campaign61/weave.json)

Let $d\ge5$ be prime. Close the trivalent tree as in the construction. Write $G$ for the connected cubic graph, with $2p$ vertices and $3p$ edges. Work with the integral projection of $[Z]$ to $H^1(C)^{\otimes 2p}$, and all its translates by independent rotations of the curve coordinates. We will count the factors in a product of differences $1-g$ needed to isolate **one** rational orbit in this class. Each $g$ can be a simultaneous rotation. Isolating means vanishing in all other summands and nonzero in the prescribed one. Unrestricted signs and integral sums of translates are a broader operation.

The result for the planar and nonplanar families below is
\[
                        L=p(d-4)+1.
\]
At exactly this cost the cycle gives a generator of the full integral lattice of that orbit over the cyclotomic integers. Taking more translates and signed sums realizes every class of that lattice. There is also a graph where the minimum is larger, even allowing general integer sums for the synthesis problem.

## The ambient integral test

Fix a nonzero flow $\beta$ with every edge nonzero. Put $K=\mathbf Q(\zeta)$, $\mathcal O=\mathbf Z[\zeta]$, $\pi=1-\zeta$, $\sigma_t(\zeta)=\zeta^t$. One orbit means just the $d-1$ multiples by nonzero scalars. Use the rational marking
\[
    V(u)=\sum_{t=1}^{d-1}\sigma_t(u)Z_{t\beta},\qquad u\in K.
\]
These are precisely the rational vectors in the sum of those lines, since coefficients of the character projectors conjugate accordingly. Their Gram form is $(-1)^p d^{2p-2}\operatorname{Tr}(u\bar v)$ by the plane calculation. The rational orthogonal projection of the original class is $V(1)$. Its integrality is a separate issue.

Use the integral projective Pham generator $T$ of curve homology. We use both generation by rotations and the pairing in [Looijenga, Corollary 2.2](https://arxiv.org/pdf/1005.1733#page=5). For a nontrivial triple $\chi$ as above the pairing of the projected generator with its conjugate is, up to convention of sign and inversion,
\[
                 d^{-2}\prod_{i=1}^3(1-\zeta^{\chi_i}).
\]
Indeed the group ring identity for all translates becomes evaluation at the character divided by the group size. Put $\lambda=\int_{T^{\times 2p}} Z_\beta$. On a pair of conjugate one-dimensional lines the product of two cross pairings is the product of the self-pairings against the conjugate, with the appropriate symmetry sign. Apply this to $Z_\beta$ and the Poincaré dual of the projected product of generators. The latter has the product form up to Künneth sign. Thus $\lambda\bar\lambda$ has $\pi$-valuation
\[
  (2p-2)(d-1)+2p(3-2(d-1)),\quad
  v_\pi(\lambda)=3p-(p+1)(d-1).
\]
Both factors are integral away from $d$ by the explicit character projectors, and their product is a unit there.

Every test on a translated product is $\operatorname{Tr}(\lambda u\zeta^j)$, and all $j$ occur by moving just one nonzero coordinate. These tests are exhaustive by integral Künneth and generation. All other Künneth summands pair to zero. The trace dual of $\mathcal O$ is $\pi^{2-d}\mathcal O$, since $\Phi_d'(\zeta)=d\zeta^{-1}/(\zeta-1)$ and the power basis is integral. Hence
\[
    V(u)\text{ integral in the entire product}\quad\Longleftrightarrow\quad
                         u\in\pi^L\mathcal O .
\]
This is a calculation of the intersection of one rational subspace with the integral lattice. It does not assert an integral direct sum over different orbits.

## Measurement and construction give different indices

A rational projection $V(1)$ needs multiplier $d^{\lceil L/(d-1)\rceil}$. The Smith factors of the pairing between bases $V(\pi^a\zeta^i)$ and $V(\pi^b\zeta^i)$, $0\le i<d-1$, are obtained from
\[
 e=(2p-2)(d-1)+a+b+d-2=q(d-1)+r,\qquad 0\le r<d-1 .
\]
They are $d^q$ repeated $d-1-r$ times and $d^{q+1}$ repeated $r$ times. Indeed the trace dual shifts the ideal by $d-2$, and the quotient by $\pi^r$ has dimension $r$ over $\mathbf F_d$ and is killed by $d$. For $a=L,b=0$ the second argument can be replaced by translates of the original integral class, since its other components are orthogonal.

| Septic surface | Smith factors with multiplicities |
|---|---|
| Two unscaled projections | $49,343^{[5]}$ |
| Integral target against original translates | $2401^{[6]}$ |
| Two bases of the integral orbit | $16807^{[5]},117649$ |

Only the latter two are here pairings on the specified integral inputs. The unscaled projection needs multiplier 49. In contrast, the coefficients relative to $V(\pi^7\zeta^i)$ are readable integrally if one has all integral dual ambient measurements by primitivity of the intersection lattice. The [checks](sixtyone/weave.py) compute Smith forms directly from the trace polynomial as a second check. These are measurement prices. They alone give no tensor wire protocol.

## A difference is a hyperplane

View edge labels as a flow over $\mathbf F_d$, oriented arbitrarily. Fix one edge label to 1. This gives affine coordinates on a $p$-space since the incidence rank is $2p-1$. The active points are the flows with no zero edge. They index rational orbits since $d$ is prime. All affine linear functions $l$ on this space occur by rotation of individual half edges, with constants supplied by the fixed edge. The operator $1-g$ multiplies the coefficient of a flow by $1-\zeta^{l}$. It kills a whole affine hyperplane. At a surviving point it gives $\pi$ times a unit. Thus any isolating product has at least $L$ factors. Conversely an isolating product of length $L$ produces a generator of $\pi^L\mathcal O$. Translations give every multiple by $\mathcal O$ using integer sums and differences. This turns the incidence solution back into integral algebraic cycles.

**Planar family.** Let the dual be a triangle, with $p-1$ further vertices added by inserting each into a triangular face and joining it to the corners. The original triangle gives a multigraph on the other side. Flows are color differences, by telescoping at faces and the dimension count modulo translation. Nonzero edges mean proper coloring. Normalize the first two colors to $0,1$. There are $(d-2)(d-3)^{p-1}$ choices. Kill every rival third color by $d-3$ differences, then every rival next color *given the target prefix* by $d-4$ differences, since the corners have three distinct colors. The total is $L$. This proves integral algebraicity throughout each of these orbits, in every dimension in the family.

**General integral lower bound for one stock.** Suppose the nonzero condition on the normalized $p$-space is the complement of $m$ distinct affine hyperplanes $l_i=0$. Repetitions and constant tests have been discarded. An arbitrary integer sum of translates acts by an exponential polynomial $A(x)$ on flows. Sum $A(x)\prod_i(1-\zeta^{l_i(x)})$ over the whole space. Expanding, each exponential sums to zero or $d^p$ times a root of unity. If one term survives, its coefficient therefore has valuation at least
\[
                        M=p(d-1)-m\ \ge L .
\]
If $d>\binom{m+1}2$, this bound is attained by a product. Through the target choose a direction meeting every wall, with all intersection times distinct. Each forbidden parallelism or collision removes one hyperplane of directions, after normalizing the forms to one at the target. Their union has size less than $d^p$. First cut to the line by spending $(p-1)(d-1)$ differences, then kill the other $d-1-m$ allowed parameters. For general graphs the full ambient conclusion follows whenever $M=L$ in this range.

**Failure for a particular carrier.** Take two pairs of vertices with two parallel edges within each pair, then match the pairs by two single edges. Across the two-edge cut the labels are equal up to sign. Normalize one to 1. Each pair now has coordinate $u$ or $v$ avoiding $0,1$ after orienting signs. The active set is a square with $m=4$, so $M=2d-6=L+1$. Two coordinate filters of length $d-3$ attain it. The stock misses an index $d$ in the full orbit lattice. Here the vertex characters cancel in opposite pairs within each doubled pair. This is a different carrier limitation from the unpaired septic switch. The calculation does not exclude other algebraic producers.

## A nonplanar prediction fails

The smallest simple nonplanar cubic example $K_{3,3}$ also attains $L=3d-11$ **for every prime $d\ge5$**. With $x=(b,c,h)$ the normalized flows are the matrices
\[
  \begin{pmatrix}
  1&b&-1-b\\
  c&h&-c-h\\
  -1-c&-b-h&1+b+c+h
  \end{pmatrix}.
\]
All eight remaining walls are distinct. At $d\ge17$ try direction $(0,1,t)$. Fix $b$ with $d-3$ factors. Fix $h-tc$ at its target with $d-1$ more. On that line the six moving entries have velocities $(1,t,-1-t)$ in one row and their negatives in the other. Avoid $t=0,-1$. Entries in the same column have different zero times since the fixed entry above them is nonzero. Across columns each of twelve coincidences excludes at most one $t$. This leaves a choice for every target. Spend $d-7$ more differences to remove the remaining rivals.

For the smaller primes [the certificate](sixtyone/weave_net.py) first tries each of the five rectangular four-edge directions avoiding the fixed entry. When the four zero times are distinct the four stationary walls cost $2(d-3)$ before the last $d-5$ cuts. To see the first cost, permute rows and columns to place the rectangle at bottom right. The original fixed entry is outside it. If needed normalize instead at the opposite corner, which is stationary and always nonzero. The four blocked values on the two remaining stationary parameters are then $0,-1$ on each. Homogenizing any new affine cut gives an allowed original one. Changing normalization preserves coincidence of moving zero times. Equivalently the stationary entries are two triples sharing a pivot and one normalized edge. First choose the ratio within the triple containing that edge, then the ratio within the other triple.

| Prime | Active | Resolved by rectangles | Then by six-edge directions | Other certificates |
|---|---:|---:|---:|---:|
| 5 | 15 | 9 | 0 | 6 |
| 7 | 85 | 75 | 10 | 0 |
| 11 | 585 | 567 | 18 | 0 |
| 13 | 1111 | 1089 | 22 | 0 |

For each residual at five, the [archive](../artifacts/campaign61/weave_net.json) gives four vectors $u$ whose hyperplanes $u\cdot(y-x)=1$ cover exactly the other active points. This verifies existence without relying on search minimality. The independent evaluation ranks of polynomials of total degree through $L-1,L$ are $14,15$ and $84,85$ at five and seven. The integral lower bound applies even before reducing the coefficients.

## When can the request arrive?

Return to the complete graph at $p=2$. There are four star and twelve path trees. Its three non-tree edge labels determine the flow by the vertex equations. Up to scalar, two labels never isolate a point at seven. For a star they partition the twenty choices into five groups of four. For a path one of the three pairs instead gives six groups with maximum size four, still with no singleton. These counts use ratios. Forgetting the labels loses the distinction even though the carrier and pairing stay fixed.

In color coordinates let $P$ consist of ordered distinct pairs from $d-2$ colors. Buy a list of differences, each usable once within a product. After a request select a sublist to isolate it. Requests are alternatives. One known request costs $2d-7$. Two distinct possible requests cost **$2d-6$**. With fewer purchases both sublists would use every purchase. For attainment put a differing coordinate first. Kill all its values except the two named values at cost $d-4$. In each remaining row there are $d-4$ unwanted points. Match them arbitrarily between the rows, kill each matched pair by its line and buy the two individual row tests. After disclosure use just one of these last tests. The same proof works for a longer stacked coloring with two possible requests. Up to the first divergence buy the ordinary filters. At divergence keep both values, saving one cut. At each subsequent step pair the two equal-size lists of unwanted colors by affine functions of the divergent coordinate. Buy two final cuts. The price is always $L+1$.

All requests in $P$ together cost **$2(d-2)$**. Buy every coordinate test. For necessity the sets of installed lines through individual points must be incomparable. A line contains at most $d-3$ active points. Indeed a larger nonvertical line would have to permute the colors while avoiding every fixed point. The only possible affine permutations preserving the two excluded values as a set are the identity and $z\mapsto1-z$, and $1/2$ is active as a color. If $s$ points have a singleton tag, its line can touch no other point. Thus $m$ installed lines must satisfy
\[
  (m-s)(d-3)\ge2((d-2)(d-3)-s).
\]
This gives the claim, including $d=5$.

At seven, restricting to coordinate tests alone makes 60 of 190 two-request menus cost ten, the other 130 still eight. For one target $(u,v)$ every test of a color outside $\{u,v\}$ on **both** axes is forced by one-coordinate changes. One further test is required to reject the swap. Either cross test suffices. Thus every successful installation contains one of the enumerated shortest sublists. For two requests with disjoint color sets, all ten tests are forced. Allowing affine tests removes this penalty. This returns the period calculation to the incidence question and identifies a specific action whose absence changes a delayed decision.
