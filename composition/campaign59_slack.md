# LIX · How large an excess changes the early price?

[Prediction](fiftynine/covers.md) · [Pappus installation](context/driver/pappus.md) · [Parity lift](fiftynine/parity.py) · [Words and graphs](../artifacts/campaign59/parity.json) · [Weight checks](fiftynine/slack.py) · [Certificates](../artifacts/campaign59/slack.json) · [Tests](../test_composition59_slack.py)

Keep the known-request joint sender and [two dates](campaign58_rates.md) on independent boards. Require each copy to succeed at its own optimum. $E,L$ count early and complete histories. In the table $b$ counts **extra** complete histories beyond the unrestricted minimum $M$.

| At early base two | Triangle, $M=3^n$ | Pappus, $M=6^n$ |
|---|---|---|
| Exactly optimal or one extra | Impossible in the limit | Impossible in the limit |
| Exponential lower bound on $b$ | Base at least $2.9567915\ldots$ | At least a positive fraction of $M$ |
| Vanishing relative excess | Open | Impossible |
| Bounded factor | Open on all nine requests | Sufficient, with $L\le2M-4^n$ |
| Linear factor | Sufficient | Sufficient |

Thus **a positive constant relative overhead is the first possible scale on Pappus**. Its sharp constant is open. The [physical experiment](campaign59_calendar.md#the-first-excess-in-exponential-scale) allows vanishing excess at its own optimal early base for the terminal rate. The tables differ even with a common clock, common success requirement and the same notion of approximation.

## Three colors for the Pappus line requests

Use the [nine same-radius pairs and nine exceptional triples](campaign58_reverse.md#the-nine-site-comparison). A final omitted triple serves a request when it contains two of its sites. The following is a double cover in which each color contains four **disjoint responses**. Each entry gives the omitted triple. Buy the radius $beh$ first except for $beh$ and $cfi$, where we buy $adg$ instead. For each omission the remaining purchases are its complement outside the first radius. There are two occurrences of $beh$. Keep both in the design.

| Color | Omission choices |
|---|---|
| 0 | acd, agi, dfg, beh |
| 1 | adf, acg, dgi, cfi |
| 2 | beh, afi, cdi, cfg |

Every line therefore specifies one **forbidden** color. Every other color determines a valid continuation. Each possible forbidden color occurs six times. Singleton and whole-set obligations follow by extending to a line or using any nonexceptional omitted triple, as in the original reduction. This turns the simultaneous problem into meeting all lists of two allowed colors with a small collection of color words.

We use [Kuang and Wang, *Covering the ternary cube by binary subcubes*, Lemmas 2.1–2.2 and Theorem 1.2](https://arxiv.org/pdf/2608.13252). Their result supplies the color words. The double cover, physical placement, comparison below and use of the conditional expectations are our applications here. For clarity the parity argument is short.

Choose a simple graph on the $n$ coordinates. For every subset inducing all even degrees, write color zero at members, 1 at external vertices having odd adjacency into the set and 2 at the others. To avoid a specified word, remove the positions forbidding zero. On the remainder let $D$ indicate the positions forbidding 2, and $A$ be the adjacency matrix. Solve $(A+D)s=D\mathbf1$ over the two-element field. Every kernel vector $x$ is orthogonal to the right side since $x^TAx=0$ and $x^TDx=x^TD\mathbf1$. Symmetry gives consistency. The selected positions have even internal degree. At unselected positions the equations give the required outside parity. This works even when the displayed system is singular.

In a uniform random graph the probability of even degrees inside a nonempty $k$-set is $2^{1-k}$, by prescribing all but a spanning tree and completing the parities at its leaves. Hence at most $2(3/2)^n-1$ color words suffice for some choice. Allow all four installed alternatives per color in each coordinate. This gives
\[
           E\le2^n,\qquad L\le 4^n(2(3/2)^n-1).
\]
Duplicates may be deleted. In particular there is no need to identify the input type in this implementation. When the loss word is known, the graph equations also select the physical prefix before the first purchases.

In the [finite construction](fiftynine/parity.py) fix each prospective edge to the value giving smaller conditional expectation. For each subset inspect the graph of still free edges in that subset. The partial odd-degree totals must sum to zero in each component. With $c$ components including isolated vertices this condition gives conditional probability $2^{c-k}$, otherwise zero. This deterministic implementation uses exponential enumeration by design. At lengths 1 through 10 it gives
\[
             2,\ 3,\ 5,\ 8,\ 12,\ 18,\ 29,\ 45,\ 68,\ 104
\]
color words. The first six attain the iterated projection lower bound on **color words**, $t_0=1$, $t_{m+1}=\lceil 3t_m/2\rceil$. Projecting with each possible first forbidden color requires $t_m$ words and each word contributes twice. The bound concerns this intermediate problem. It cannot certify optimal physical counts since partial color classes and other menus are allowed. The tests verify every graph up to five vertices, all forbidden words on each constructed graph and the expanded physical lines through three boards.

## A positive cost even for a small fraction

Here is a quantitative refinement of the [previous entropy proof](campaign58_rates.md#a-small-relative-overhead-still-costs-exponentially-more). If $L\le (1+1/465)6^n$, then $\log_2 E/n>1.00005$. All of the following weights refer to the early **six free sites**. Use $w=3^{2/3}$ and $d=9/1000$. Give a positive weight to every line the parent can serve. The maximum sum is $6w+9d$.

* On occupancy $3,3,0$ give the six free radius pairs weight $w$ and the nine exceptional lines $d$.
* On $3,2,1$ give the three pairs on the intact radius $w$ and the extra pair $9d$. The three exceptional lines through the singleton get $2/3^{1/3}$ and the four other available lines $w/4$.
* On $2,2,2$ give each available line one. There are at most eleven.

Fix all requests but one under the independent uniform law and count the $s\ge6$ leaves serving those other requests. The mean is at most $6(1+1/465)$. At $s=6$ we have a partition into three R triples on whole radii and three T triples meeting all radii. Each T covers exceptional lines of weight product one. The mean log weight paid by the 18 requests is $\mu=(\log_2 w)/2$.

At $s=7$ at most six leaves are of type M meeting two radii since seven such triples cannot cover the nine same-radius pairs. Let $j$ be the number of M leaves under $3,3,0$. A radius pair receiving less than $w$ must come from another M, so at most $6-j$ do, all at weight at least $9d$. Of the exceptional requests at most $\min(2j,9)$ can have weight $d$ and the rest have weight at least $w/4$. These counts also allow unused children, repetitions or collinear triples. Thus, putting $a=6-j,\ c=\min(2j,9)$, the product of the 18 weights is at least
\[
        V=\min_{0\le j\le6}(9d)^a w^{9-a} d^c(w/4)^{9-c}.
\]
For $s\ge8$ every weight is at least $d$. Charge a loss of at most
\[
 \Delta=\max\left(\mu-\frac{\log_2 V}{18},\frac{\mu-\log_2 d}2\right)
\]
per leaf beyond six. Relative entropy against the normalized weights given the local parent bounds the conditional request entropy. Sum the information bounds over independent coordinates. The result is
\[
        \frac{\log_2 E}n\ \ge\
           \log_2\frac{18}{6w+9d}+\mu-\frac6{465}\Delta
           >1.00005.
\]
The [local replay](fiftynine/slack.py) checks all 84 parents and all available omissions. It certifies the strict crossing of one using rational powers. The displayed decimal margin uses the [higher precision evaluation](../test_composition59_slack.py). The small margin explains why rounding the exponent to two places would have erased the conclusion.


## Cost over the full range of exponentially small excess

For $m$ Pappus boards with $6^m+b$ leaves, at most
\[
                  (3^m+7m+3/2)b
\]
leaves need be removed so that every early history has at most $2^m$ survivors. Indeed the lost capacity relative to three requests per axis is at most $3^m b$. This pays for all deficient leaves, each losing at least $2\cdot3^{m-1}$, and separately bounds the total repeated coverage of any remaining collection. For a fixed axis the sum of the excess counts $s-6$ over outside slices is at most $3^{m-1}b$. On slices with $s>6$ there are at most $7(s-6)$ incidences. Every full leaf with M on that axis participates in $3^{m-1}$ such slices because M cannot occur in a six-partition. Remove all of these leaves over all axes. The remaining R,T letters at each parent split into the [two previous groups](campaign58_reverse.md#the-nine-site-comparison) where any two in the same group meet. For each joint parent retain just one leaf per group word. Every extra one overlaps a retained one somewhere and can be charged to a repeated incidence. This proves the bound, giving in particular
\[
                  E\ \ge\ 3^n-2^{-n}(3^n+7n+3/2)b .
\]
Thus a single extra leaf, or even excess of base strictly below two, still costs $(1-o(1))3^n$ parents.

To interpolate, suppose $b\le \beta^{n+o(n)}$, $1\le\beta<6$. Take $m/n$ slightly below $\min(1,\log_3(6/\beta))$. Fix the other $n-m$ requests uniformly. The expected excess on the inside block is at most $b/6^{n-m}$. Applying the removal argument on that block, the probability of being assigned to a removed leaf is
\[
            \le (3^m+7m+3/2)b/6^n=o(1).
\]
On surviving assignments the inside request set given the parent has size at most $2^m3^m$. Budget a flag and the discarded cases in the entropy. Thus the conditional information about the inside block given the outside requests is at least $m\log_2 3-o(n)$. On the outside coordinates the original small-excess inequality gives at least $(n-m)(2/3)\log_2 3-o(n)$ unconditionally about the outside requests. Both refer to the same early history, so add by the chain rule. Taking limits gives
\[
           \liminf E^{1/n}\ \ge\
                 3^{2/3+\min(1,\log_3(6/\beta))/3}.
\]
It ranges from three to $3^{2/3}$. At $\beta=6$ the last value still holds **if** the relative excess vanishes. A bounded nonvanishing relative excess allows the graph controller instead.

## What fails when sent back to the triangle?

Each regular omitted triple corresponds to a row or column of a three-by-three grid of requests, by the [two exact partitions](campaign59_triangles.md). With no side requests, group the row and column through each side into one parent. This is feasible because the purchased triples share two sites. Each retained request can use two of the three parents. Thus the same parity graph gives at most $2(3/2)^n-1$ parents and fewer than $2\cdot3^n$ leaves by allowing both children at every position. Each removed side, in contrast, had just **one** such parent. If its positions are known, prescribe the required parent at every one, and use only one child there. For $s$ given positions this gives at most
\[
               3^s(2(3/2)^{n-s}-1)
                   \quad\text{parents and at most }2\cdot3^n\text{ leaves}.
\]
But at the all-side mask this same assignment would require $3^n$ parents. Knowing only $s$ does not specify which graph was used. The direct reduction therefore misses the full question.

### A large excess is necessary on the full triangle

Let $L=3^n+b$ and assume $E\le2^{n+o(n)}$. Then
\[
 \liminf \max(1,b)^{1/n}\ge 3\cdot 2^{-D_2(\log_2(4/3)\,\Vert\,1/3)}
                        =2.9567915\ldots ,
\]
where $D_2$ is binary relative entropy. For the proof it suffices to work on a subsequence with $b\le3^n$.

At most $b$ leaves can lack a spoke on any axis because all spoke tuples must be covered. Under the product law giving each spoke mass $2/9$ and each side $1/9$, any leaf covers mass at most $3^{-n}$. A leaf with a spoke but no side on some axis has capacity at most $(2/3)3^{-n}$. Thus at most $3b$ other leaves can be irregular. On a regular leaf each coordinate serves exactly one spoke and one side. Under a common parent there are at most two regular choices per axis. When there are two, they have either a common side or a common spoke.

Choose a uniform $k$-subset of axes on which to require sides, spokes elsewhere. Let $k/n\to p$ strictly between $\log_2(4/3)$ and $1/2$. For a fixed parent the expected number of positions where it can show two different regular answers is at most $(1-p+o(1))n$. Its variance is $O(n)$ by sampling without replacement. Indeed it is an affine function of the selected indicators with coefficients of magnitude at most one, whose pairwise covariances have magnitude at most $1/(n-1)$. The probability of exceeding $(1-p+\epsilon)n$ is uniformly $o(1)$. On such exceptional masks charge this parent's actual number of regular leaves, summed over all parents after averaging. That contribution is $o(3^n)$. On the other masks the total is at most $E 2^{(1-p+\epsilon)n}=o(3^n)$ for small enough $\epsilon$.

So irregular leaves must supply at least $(1-o(1))3^n$ answers on average. If a leaf omits the whole side triangle at $i$ positions, its average contribution is at most
\[
                        3^i\binom{n-i}{k-i}/\binom nk.
\]
At every other position it serves at most one of each kind. The ratio of successive bounds is $3(k-i)/(n-i)$. Hence the maximum is at $i=(3k-n)/2+O(1)$. Substitution in the binomial entropy bounds gives exponent $D_2(p\Vert1/3)$, also checked by [exact ratios](../artifacts/campaign59/planes.json). Use the $4b$ bound and let $p$ decrease to the indicated endpoint.

### Linear overhead suffices even with the long lines

Use the [two earlier trials A and B](campaign58_rates.md#the-triangle). For requests with $d\le3n/8$ sides sample $2^{n-1}$ independent A parents and $\lceil16n(3/2)^n\rceil$ independent conditional children per parent. The probability of an eligible parent is $(2/3)^n2^{-d}$ and conditional success of one child is $2^{d-n}$. Their product is $3^{-n}$. The conditional number of hits in expectation tends uniformly to zero since $\log_2(3/2)<5/8$. Thus conditional probability of at least one hit is at least half the conditional expectation for large $n$. The all-parent miss probability is at most $\exp(-4n)$, enough for all $9^n$ requests together.

For types with at least $3/8$ sides there is uniform slack in **both** rates. At weight $\theta=1$ the mixture with B proportion $1/12$ improves the geometric average of the success probabilities relative to $1/3$ by at least $((1-1/24)^5(1+1/12)^3)^{1/8}>1$. This uses the spoken and long-line lower entry and the side entry of the trial table. The relative entropy bound, averaged under that input type, therefore gives strict savings near one, uniformly by continuity. Away from one the prior attainable pair $(3/2^{2/3},3)$ already has uniform slack against the weighted tests for $(2,3)$. Convex separation and the type construction now use exponentially fewer than $2^n$ parents and $3^n$ leaves on these types. Combine with the first construction.

**Next tests.** Tighten the Pappus factor using partial color classes, repeated physical words and the refined small-slice price. For the triangle the gap between the last two estimates includes the entire vanishing-relative and bounded-factor questions. Try coding the positions of forced sides jointly with the binary choices they erase. Keep every mixed mask and the real prefix pairs in the proof.
