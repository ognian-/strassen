# Campaign LIV · Paying for the order of the branches

[Trace question](campaign54_branchtransmission.md) · [Window census](../artifacts/campaign54/branchcycles.json) · [Lost windows](../artifacts/campaign54/branchjumps.json) · [Every price and layout](../artifacts/campaign54/branchmenus.json)

**Seven readers have to learn three hidden symbols. Any four of their readings may be lost.** Each reader has a fixed set of paid connections to the seven input labels. At five connections each, the installer needs a menu of 120 layouts. One additional connection in the entire system cuts this to ten layouts. Two more than baseline remove the need for any choice if the extra connections can go to the same reader. A cap of six per reader changes the last price to four extras.

The question comes from [top-degree changes of colliding branches](campaign54_branchtransmission.md#arbitrary-delay-and-its-exact-quotient). It joins endpoint interpolation, the price of an early message and the geometry of a cyclic order. This note gives the general construction, a failure criterion and the finite optimality certificates.

## Order of information

Let $m$ labels have distinct slopes $a_i$ over a field. We must learn $c\bmod P_k$, where $P_k$ consists of evaluations of polynomials through degree $k$ at these slopes. Put $d=m-k-1>0$. Use individual linear readings of this quotient. Every reading must be insensitive to adding any element of $P_k$. We count connections to the coordinates of $c$ and the number of readings, separately.

1. An adviser knows the slope assignment and can choose one of $B$ predeclared layouts. The installer wires that layout, paying for every available connection. No free permutations are allowed.
2. The slopes become public. The readers can now calculate weights on their own paid supports, including zero weights. Each produces one field element. They have no access to the other readings.
3. At most $e$ readings are lost, with their positions known. The surviving values and the public assignment must determine the quotient for every $c$. They need not recover the polynomial part. No connections change after the failure.

An early message has $B$ possible values, or $\lceil\log_2 B\rceil$ fixed-length bits. Late public slopes are side information for all designs. A hardwired order is the case $B=1$. The prices do not include the separate cost of describing the public library of layouts. The archive supplies the library, installation data and use counts.

## Optimal local readings

At least $d+e$ readings are necessary by rank. At equality every $d$ must be independent. A nonzero reading needs at least $k+2$ taps, by interpolation on any $k+1$ labels. On exactly $k+2$ positions $H$ it is unique up to scale, given by
$$
          \sum_{i\in H}\frac{c_i}{\prod_{j\in H,\ j\ne i}(a_i-a_j)}.
$$
More generally let $V(X)=\prod_i(X-a_i)$. A basis-free way to choose the weights is
$$
          \lambda_i=\frac{p(a_i)}{V'(a_i)},\qquad \deg p<d.
$$
Indeed the pairing with a polynomial of degree at most $k$ is the coefficient of degree $m-1$ in a product of degree at most $m-2$, by Lagrange interpolation. This is an injective $d$-dimensional family. A minimum support omits the roots of $p$ at exactly $d-1$ labels.

### A cyclic order that works

Suppose the slopes in the disclosed order are the $m$ powers of $\zeta$ of exact order $m$. Use cyclic windows of length $k+2$. Their omitted sets are the $d-1$ consecutive roots complementary to the window. All coefficients of $p(X)=\prod_{i=0}^{d-2}(X-\zeta^i)$ are nonzero. For the elementary symmetric polynomial of order $r$ the formula is
$$
      \zeta^{r(r-1)/2}\prod_{j=1}^r
                 \frac{1-\zeta^{d-j}}{1-\zeta^j}.
$$
This follows by adding the last root and splitting subsets according to whether they contain it. Every factor is nonzero because the exponents are below $m$. Rotating the omitted set therefore gives, after row and column scaling, the Vandermonde vectors on the powers of $\zeta$. Any $d$ work. Take any $d+e$ windows for $0\le e\le k+1$. This attains both lower bounds simultaneously. Coincident one-dimensional readings count as separate devices when $d=1$.

The [literal interpolation check](fiftyfour/branchcycles.py) covers every survivor set for eligible $4\le m\le12$, $2\le k\le m-2$ over fields with 5, 7, 11, 13 and 17 elements. The root order succeeds on all **5,310** sets. A single exchange of its first two labels gives 174 failures in 13 of the 32 instances. Across all arithmetic orders $0,\ldots,m-1$ there are 577 failures on 19,573 sets. The order and even its first transposition matter at unchanged width.

### Two disjoint bases remove the need to know the order

For **any** distinct slopes with $m\ge2d$, reserve two disjoint sets of $d$ labels. Write $A,B$ for the monic polynomials with these respective root sets. Take the rows
$$
        p_z(X)=\frac{A(z)B(X)-B(z)A(X)}{X-z},
$$
using polynomial division, including at the removable diagonal. This is of degree at most $d-1$ in each variable. At the $d$ roots $z$ of $A$ the rows are nonzero multiples of $A(X)/(X-z)$, a basis by evaluation. Thus the coefficient matrix of this bivariate polynomial is invertible. **Any** $d$ distinct values of $z$ give a basis. For all $2d$ roots of $AB$ the support is minimal, and the omitted labels are known without the slopes. For every $e\le d$ select any $d+e$ of these rows. There is no order message. At larger erasure budgets use additional distinct $z$ from the other labels, paying for full support there. The [divided difference replay](fiftyfour/branchmenus.py) tests 7,020 minors, including the derivative on the diagonal.

## Why some orders fail

For $1\le e\le k+1$ keep $k+1-e$ common anchors. Arrange the other $w=d+e$ labels on a cycle with slopes $b_i$. Read each consecutive $e+1$ of them together with the anchors. This includes the full cycle without anchors at $e=k+1$. Subtract the interpolant at the anchors and divide the remaining entries by the anchor polynomial. The residual task is membership in degree below $e$ on the $w$ positions. A zero reading means that the local $e+1$ points fit such a polynomial.

Given data, let $Q_i$ interpolate on positions $i$ through $i+e-1$ cyclically. The jump to $Q_{i+1}$ vanishes at the shared $e-1$ points, so
$$
       Q_{i+1}-Q_i = u_i L_i(X),\qquad
       L_i(X)=\prod_{j=1}^{e-1}(X-b_{i+j}).
$$
A retained zero reading sets $u_i=0$. On a lost set $I$ the only compatibility is $\sum_{i\in I}u_iL_i=0$. Indeed start with zero and integrate these jumps around the cycle. Every label belongs to consecutive interpolation sets, so its value is well-defined. An arbitrary starting polynomial changes only the global polynomial part. The dimension missed by the surviving readings is **exactly the nullity of the lost jump polynomials**.

One loss is harmless for $e=1$. Any two distinct jumps are independent for $e=2$. This gives optimal installations at both budgets for arbitrary distinct slopes. At $e=3$ the missing polynomials encode the equations of chords of the parabola $y=x^2$ through the two shared slopes. Three lost readings obstruct recovery precisely for concurrent chords, including concurrence at infinity. For $0,\ldots,5$ in seven symbols, lose windows starting at $0,2,4$. The chords through $(1,2),(3,4),(5,0)$ in slope notation all contain the point $(6,2)$.

The [complementary replay](fiftyfour/branchjumps.py) compares both ranks for every deletion at $m\le10$ in the five fields. It finds **zero** defects in 1,416 tests at one or two losses and 29 in 2,491 at three. It records the higher budgets separately.

## Choosing the order on six labels

Take the last six slopes in all 720 assignments and $k=2$. A cyclic installer has 60 orders up to rotation and reversal. Of these, 31 work on the reference assignment, 26 have one bad deletion and three have two. Relabel to fix the first choice to the identity and exhaust every subset of other choices. The minimum numbers of assignments left uncovered by one, two, three and four choices are **348, 120, 24 and 0**. Thus exactly two bits are needed by cyclic windows. Every variable here is labelled. No one gets to sort for free.

Now allow arbitrary supports of four. Represent each by its **omitted pair**, an edge. With six readings tolerant of three losses the six edges must be distinct and the graph has maximum degree two, since three rows with a common omitted label lie in a two-dimensional space. Thus every degree is two. A six-cycle admits three disjoint edges. Assign their endpoints values $(0,5),(1,4),(2,3)$. Equal sums make the three normalized quadratic rows dependent. Two disjoint triangles work on all assignments by the two-basis theorem. These are exactly the ten universal labelled diagrams among 5,005 choices. On seven labels with $k=3$ a two-regular graph is a seven-cycle or contains cycles of sizes three and four. Both have three disjoint edges. The same obstruction rules out all 116,280 choices of seven minimum supports. All these claims are also checked in the [support census](fiftyfour/branchmenus.py).

## Seven labels and a fixed peak capacity

Here the slopes are all seven field elements, $k=3,d=3,e=4$. Pay for seven readings and a total of at most $35+t$ taps. Each tap connects one label to one reading. The last column is the minimum fixed bit field for the early choice.

| Maximum taps per reading | Extra $t$ | Most of 120 normalized assignments covered by one layout | Least layouts | Bits |
|---:|---:|---:|---:|---:|
| 5 | 0 | 1 | 120 | 7 |
| 6 | 1 | 12 | 10 | 4 |
| 6 | 2 | 32 | 5 | 3 |
| 6 | 3 | 72 | 3 | 2 |
| 6 | 4 | 120 | 1 | 0 |
| 7 | 2 | 120 | 1 | 0 |

At zero extras an arithmetic cycle in the order of the slopes works. The translates of a monic quadratic with two consecutive roots have all three coefficient functions independent in characteristic seven. Hence the corresponding Vandermonde matrix has every triple independent. At two extras without the peak limit the two disjoint bases and the seventh full row give the uniform construction.

Here are details of the [independent layout evaluator](fiftyfour/_branchorder.py) and [search](fiftyfour/branchmenus.py).

* Normalize the first two assigned slopes to 0 and 1 by the unique affine map. Affine change acts invertibly on quadratic rows and preserves the specified zeros. This leaves 120 assignments. In the first six-label example the slope set omitted a field element. Its search kept all 720 assignments.
* A five-tap row omits two vertices, a six-tap row one, a seven-tap row none. No three may omit the same vertex. Two repeated omitted pairs would be proportional. Thus the two-omission graph consists of simple paths, cycles and isolated vertices. Single omissions can use free endpoints, including both slots on an isolated vertex. Up to relabelling a path needs only its length in vertices and the number of single omissions at its ends. The archive uses 3 to denote a cycle. Fill unused rows with full supports when allowed. This enumerates all possible shapes, including multiple larger rows with equal installed supports.
* For every assignment enumerate the 57 projective quadratic rows over seven symbols. Include polynomials of lower degree. Restrict each reader to points with all its required zeros. Select successively, forbidding previously taken points and every line through a selected pair. Success is equivalent to independence of every triple, since the *same* weights must serve all losses. This proves the capacities in the table for each shape. Expand its successful assignments by the action of adjacent transpositions to get all labelled layouts.
* Count gives sharp bounds except in the two interior peak-six cases. With two extras a hypothetical cover of size four needs each layout to cover at least $120-3\cdot32=24$ assignments. Some member covers at least 30. Fix its shape up to relabelling. The remaining candidates give 945 different useful masks before deleting the covered assignments. At each step cover a least-frequent uncovered assignment, rejecting a candidate if even full remaining capacity cannot suffice. In sibling branches exclude only earlier choices covering this same assignment. No four cover. With three extras, fix the smaller member of a hypothetical pair up to relabelling and try every permutation of the larger one for each possible shape pair. Even the best union covers only **111**. These two strict misses overturn the cardinality forecasts.
* For attainment the archive includes actual menus, with component shape and the ordered labels replacing the canonical consecutive vertices. The evaluator selects weights again on each assigned layout, multiplies by $1/V'(a_i)$, tests all required zeros, tests annihilation of degrees zero through three and checks every physical surviving triple. The earlier order and support forecasts are in the [prospective log](fiftyfour/prospective.md#beyond-the-first-hidden-branch).

These counts concern known losses of precomputed field readings. If a source label disappears before any device measures it, varying that last digit changes the quotient while all available inputs stay fixed. No amount of repeating the remaining taps repairs this failure. Nor is the public assignment an unknown part of the data to be recovered by a decoder.
