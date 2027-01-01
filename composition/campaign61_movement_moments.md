# Three numbers per job suffice

[Movement](campaign61_movement.md) · [Prediction log](sixtyone/movement.md) · [Decoder](sixtyone/movement_moments.py) · [Interval witnesses](../artifacts/campaign61/movement_moments.json) · [Checks](../test_composition61_movement_moments.py)

For each active job in [the third-omission problem](campaign61_movement_search.md), let $m$ run over the numbers of feasible triples it shares with each other active job. Give the observer the ordinary degree $d=\sum m/2$. Either of these **two further integers** per job suffices to recover the entire colored omission structure up to permutation, at every size.

* Retain the least and greatest **positive** $m$.
* Or retain $\sum m^2$ and $\sum m^3$.

The observer receives an unordered collection of triples. No names, number of parallel partners or individual pair counts are disclosed. This strengthens the histogram result. Whether the original degree list by itself always suffices remains open. The two readings are sufficient upper bounds. The failures below concern decoding a job in isolation.

## Endpoints

After contracting the chosen job and dropping loops, let $N$ be the number of partners. By the [interval contraction bound](campaign60_movement_search.md#the-third-omission-changes-the-problem) the rank-two classes have sizes $a≥b≥1$ and $t=N-a-b$ further singletons. A class of size $q$ contributes $q$ copies of $N-q$. Thus the positive counts are graph degrees in a complete multipartite graph, with $d$ edges.

Let $x,y$ be the two reported endpoints in increasing order. If $t=0$ then $x=b,y=a,d=xy$. Otherwise $x=N-a≥2$ and $y=N-1$. There are $ax$ edges touching the largest class and $\binom x2-\binom b2$ others. Therefore
$$
 xy-d=\binom x2+\binom b2>0.
$$
This distinguishes the cases. In the latter case recover $N=y+1$, then $a=N-x$ and $b$ by triangular inversion. Fill in the omitted zeros using the total number of jobs. The [line reconstruction](campaign61_movement_search.md#one-more-anonymous-observation-works-at-every-size) finishes the calculation.

## Three power sums

Here the stronger continuous assertion is useful. On the entire real region $1≤b≤a$, $t=N-a-b≥0$, the map to
$$
 P_k=a(N-a)^k+b(N-b)^k+t(N-1)^k,\qquad k=1,2,3
$$
is injective. For integers these are $2d$ and the two additional observations.

Fix $P_1$. Then
$$
 a(a-1)+b(b-1)=N(N-1)-P_1.
$$
The right side must be between zero and $(N-1)(N-2)$, giving one interval of $N≥2$. These bounds suffice, since the upper side $b=1$ allows every such right side. At fixed $N$, increasing $b$ decreases $a$ and increases $a+b$ until $a=b$ or $a+b=N$. The derivative of $P_2$ with respect to $b$ at fixed $P_1,N$ is negative in the strict interior. Indeed for $u=a-1,v=b-1$, put $s=u+v$, $p=uv$. Then
$$
 \det\frac{\partial(P_1,P_2)}{\partial(a,b)}
    =(a-b)(6p+3s+2),
$$
and divide by $\partial_a P_1=1-2a$. Thus $P_1,P_2,N$ fix both sizes.

**The possible $N$ can be disconnected.** For a fixed $P_2$ first impose only that it is at least the minimum at each $N$. The minimum first occurs at $a=b$, then at $a+b=N$, changing where $N^2=2P_1$. On the equal branch its derivative with respect to $N$ at fixed $P_1$ is
$$
 \frac{-4a^3+5a^2-2a-2a^2t-(2a-1)t^2}{2a-1}<0.
$$
On the second branch the value is $NP_1/2$, increasing. Consequently this first restriction gives an interval. Within it any open gap in feasibility is caused by the **maximum**, attained at $b=1$, dipping below the specified $P_2$. There are only finitely many gaps. The maximum is algebraic and analytic on a neighborhood of the compact interval. Unless constant its level set there is finite.

On each feasible open interval, away from these boundary points, differentiate $P_3$ holding $P_1,P_2$ fixed. The derivative is the three-by-three Jacobian in order $N,a,b$ divided by the two-by-two Jacobian above. After canceling $a-b$ the numerator is
$$
 C_0+C_1t+C_2t^2+C_3t^3,
$$
where
$$
\begin{aligned}
 C_3 &= 6p+3s+2,\\
 C_2 &= 10ps+5s^2+16p+12s+6,\\
 C_1 &= s^3+2ps^2+24p^2+32ps+10s^2+26p+15s+6,\\
 C_0 &= 2p^2s+3ps^2+s^3+8p^2+14ps+5s^2+10p+6s+2.
\end{aligned}
$$
The denominator is $C_3$, so the derivative is strictly positive. The formulas are direct polynomial identities. The ledger also checks them by interpolation in $u,v,t$ on seven values each, since each degree is at most six. Uniqueness and compactness give continuity up to the endpoints.

Finally compare the two ends of *any gap*, both at $b=1$. Put probability mass proportional to $m$ at each degree $m$, using real multiplicities. Its mean is $P_2/P_1$ and its variance is $P_3/P_1-(P_2/P_1)^2$. At these endpoints the distribution has at most two support values $N-a,N-1$. The upper increases with $N$, the lower decreases strictly since $a'=(2N-1)/(2a-1)>1$ along this boundary at fixed $P_1$. For a fixed mean $\mu$ the variance is
$$
 (\mu-(N-a))((N-1)-\mu).
$$
Hence $P_3$ increases strictly across the gap too. This argument also covers any interval lying entirely on the upper boundary. It establishes global uniqueness despite the possible breaks. For the finite decoder simply enumerate integer solutions in the proved range.

## Losing a statistic on actual intervals

With seven jobs take one marked interval $[1,4]$. In the first family add two copies of $[1,3]$, three of $[2,3]$ and one of $[4,4]$. In the second add four more of $[1,4]$ and two of $[4,4]$. The marked job sees respectively
$$
 (0,3,3,4,4,4),\qquad(2,2,2,2,5,5).
$$
Both have first sums 18 and 66. The third sums are 246 and 282. At twelve jobs even the maximum can coincide with both earlier sums, with $(N,a,b)=(9,4,4)$ versus $(11,8,3)$. Retaining the four largest counts and degree fails locally on $(10,4,1)$ versus $(10,3,3)$. Each example has deficiency three, all jobs active, and was replayed on the actual intervals. The full collections of stars are distinct.

The power sums themselves have an incidence interpretation. $P_k$ counts ordered lists of $k$ feasible omitted triples, repetitions allowed, with the marked job and a second distinguished job common to all. Count each possible second job. A reverse test for [the reservation language](campaign61_movement_fours.md) is whether counting completions of each short start by these powers can replace the identities of available fourth letters. Here the two-class guard is what makes that anonymous measurement invertible. The [actual transfer](campaign61_movement_transfer.md) prices a common instrument at six symbols, and the [whole-population test](campaign61_movement_singular.md) reconstructs from two other numbers despite an unbounded local ambiguity.
