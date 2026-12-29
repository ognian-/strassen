# A gap near the largest prime visible with a bounded number of cycles

[Advance question](fiftyseven/anonymity.md) · [Earlier upper envelope and lift](lvii_pilot/loops.md) · [Independent census](campaign57_skeleton.md) · [Calendar](campaign57_calendar.md)

**It takes exactly seven independent cycles to tell 29 from 37.** This includes arbitrary lengths, signs, disconnected tests, hidden equalities and prescriptions on the other axes. The two axes must have the same supplied height. The observer sees existential feasibility. Measurements of population, time and particular addressed points are costed separately.

Here is a general explanation of the gap found in the six-cycle census. No enumeration is needed for the theorem.

## The gap theorem

In the [gate model](lvii_pilot/loops.md) let $b\ge6$ be the maximum first Betti number of a component of the bipartite graph of gates and variables. Among primes
\[
                       p>3\,2^{b-3}+1
\]
only $2^{b-1}-1$ and $2^{b-1}+1$ can divide a nonzero minor of the signed equations. Consequently **any two other primes in this range of equal height can exchange axes** with every feasibility answer preserved. Each exceptional value that is prime can be detected against any larger one in exactly $b$ cycles. The strict lower threshold is sharp whenever $3\,2^{b-3}+1$ is prime.

At $b=6$ the threshold is 25 with exceptions 31 and 33. At $b=7$ it is 49 with exceptions 63 and 65. At $b=8$ the prime 97 realizes the lower boundary. A test cannot infer the times of the other large axes even with unlimited tree extensions.

### Matchings

Choose a nonzero square minor. Discard edges belonging to no perfect matching, then treat the connected components of the surviving graph separately. The determinant is a signed product of their determinants by block decomposition. Each factor is balanced. A forced edge gives an isolated pair. Any other retained edge lies on an alternating cycle comparing two matchings. In particular every edge at a branching vertex occurs in a matching. All cycle dimensions can only decrease by deletion.

Fix a matching $D$ of a component with binary cycle space $V$ of dimension $r$. A matching difference is a vector of $V$. At each vertex forbid each pair of edges outside $D$ from being toggled together. This gives a collection of forbidden affine sets
\[
                  f=g=1,\qquad f,g\in V^* .
\]
The remaining vectors give exactly the matchings. Even parity forces the correct change of the edge in $D$. Both forms in each restriction are independent since each edge occurs in a matching and two edges there cannot be chosen together. Call the span of each such pair a plane.

Let $m$ denote the number of these matchings. A signed determinant $d$ satisfies $|d|\le m\le 2^r$ and $d\equiv m\bmod 2$. If $m$ is odd, the planes span $V^*$, since translation along any nonzero vector in their common annihilator would pair up the allowed set. We will use the earlier bound $m\le 2^{r-1}+1$ in the odd case for $r\ge1$ [proved here](lvii_pilot/loops.md#proof-part-1-which-determinants-can-occur).

Consider a prime as in the theorem. Since the next two integers after $3\,2^{b-3}+1$ are even and divisible by three respectively, $p>3\,2^{b-3}+3$. For $r<b$ an absolute determinant divisible by $p$ would have to equal $p$, excluded by the odd bound. For $r=b$ a component of dimension at least two must have a branching vertex and hence a restriction. Even one excludes a quarter of the vectors. Thus $|d|\le3\cdot 2^{b-2}<2p$. We need consider only an odd number of matchings at full dimension.

### Two disjoint planes

Suppose two planes have zero intersection. In their four independent coordinates we have at most nine possibilities, a product of two three-point sets in binary squares. Moreover **any affine hyperplane** in any larger space of $j$ independent coordinates containing those four has at most $3\cdot2^{j-3}$ surviving assignments. If the hyperplane involves an additional bit, the fraction of all assignments is $9/32$. If it uses just one square, at most two of the three choices there survive. If it uses both, the two nonconstant bits on the two three-point sets each split as one and two, so at most five of the nine pairs survive.

Increase the dimension of the span by adding one restriction at a time until it is $r$. Ignore all other restrictions. In dimension $j\ge4$ the number of surviving assignments on this span is at most
\[
                          3\cdot 2^{j-3}+3 .
\]
This starts at nine. If a restriction brings one new bit, each old assignment has at most one extension except on an affine hyperplane where it has two. Indeed the restriction in two independent forms has a single forbidden value on the new bit on one side of that hyperplane. This adds at most $3\cdot 2^{j-3}$ by the preceding observation. If it brings two new bits, multiply the old bound by three. The new bound holds since $3\cdot2^{j-3}\ge6$. This excludes $p$ whenever two planes are disjoint.

### One shared bit

Now every two planes intersect. Because the planes span dimension greater than three, they all share one line. Indeed two distinct planes span a three-space and meet in a line. A plane missing that line but meeting both must be contained in the three-space. Any plane outside that space meeting the original two can meet the three-space only in their common line and would miss the third.

Write $h$ for the shared nonzero form. Each forbidden condition affects **one** half $h=0$ or $h=1$. Within that half it excludes a single affine hyperplane. Thus in either half the survivors are empty or an affine subspace. An odd sum of their sizes above one requires a singleton in one half. If the other half is restricted its size is at most $2^{r-2}$. The only remaining possibility is a whole affine hyperplane of matchings together with a single exceptional matching.

Here signed cancellation matters. On the full hyperplane each edge has incidence an affine bit. At a vertex the incident incidences sum to one as ordinary integers, so either one edge is constant or exactly two edges each occur half the time. The union is made of fixed pairs and disjoint alternating cycles. The choice on each cycle is an affine bit. Its change multiplies the determinant term by a fixed sign, including the permutation sign. Hence on the whole hyperplane the signed term is a constant sign times a binary character. Its sum is zero or $\pm 2^{r-1}$. With the exceptional matching included this leaves only
\[
                    |d|\in\{1,\,2^{r-1}-1,\,2^{r-1}+1\}.
\]
This proves the assertion on minors. The proof explains why replacing signed sums by counts is sharp in one case and inadequate in the other.

## From ranks to prescriptions

For completeness the two further requirements of the [lifting argument](lvii_pilot/loops.md#proof-part-2-simultaneous-nonzero-requirements) continue to hold under the new threshold. In particular $p-1>3b-2$ for $b\ge6$. After trimming and eliminating two-term rows, a connected group with $u$ three-term rows and $d$ internal nonzero constraints in a component of cycle rank $c$ has $u+d\le3c-2$. Give a coordinate basis of the solution space independent nonzero values. At most $u+d$ additional nonzero tests are needed, each failing with probability at most $1/(p-1)$. Groups can then be scaled to avoid the at most $2c$ external exclusions. Trees glue directly. The strict inequality leaves slack in both bounds. Thus coordinates capable individually of being nonzero can be nonzero together.

For a prescribed primary valuation, retain at each stage the columns whose valuations have been reached. Every new coordinate must be capable of being nonzero in the kernel modulo the prime. Necessity follows by eliminating earlier columns using a unit pivot minor and reducing the new leading values. Conversely, lift a simultaneous kernel vector for each stage using unit minors, multiply by that stage's power and add. Leading values on newly introduced coordinates persist. Since all ranks agree after restriction to **any** column subset, the individual tests agree. The independent primary choices glue on the supplied clock. These arguments also show why preserving only the full matrix rank would have been insufficient.

## Witnesses

The number of incidences at a gate is three even when an input is repeated. Realize a duplicate with a fresh equality gate using zero. Reverse a sign with a fresh variable and a zero leaf. These substitutions preserve the cycle count. For $2^{b-1}\pm1$, double a generator $b-1$ times and test its sum or difference with that generator for zero. For $3\,2^{b-3}+1$ first produce two and three, double $b-3$ times and add one. The earlier bound at $b-1$ proves optimality when these values are prime.

For 29 take $1,2,4,8,16,24,28,29$. Require all preterminal multiples on the chosen atom and the last on the identity. This is feasible at 29 and impossible at 37. Combining with the lower bound gives seven. The count concerns calibration of two given layers in the anonymous incidence model.
