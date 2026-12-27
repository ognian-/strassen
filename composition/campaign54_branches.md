# Assessment during LIV · Which local agreements force a single polynomial?

[Proposed scope](campaign54_cohomology.md) · [Conductor of two points](campaign54_conductor.md) · [Independent check](liv_pilot/branches.py) · [Exact data](../artifacts/campaign54_pilot/descent.json)

**Question.** Several labelled branches meet to known orders. Does this determine the cost of interpolation? Does it determine which lists of readings can come from the same function? How far can tests on small subsets go?

The distinction matters in [Part VII of manuscript II](https://raw.githubusercontent.com/openai/math/0364b3e06d1c3b91010358658966a9ae79491f15/preprints/Synthetic-arithmetic-cohomology-II-Comparison-to-Galois-cohomology-December-25-2026/paper.pdf#page=484). Proposition 68.9 reconstructs intersection colengths on a marker from a matrix of contacts under a Gauss length hypothesis. Proposition 69.15 controls the filtration and cokernel of a Laurent branch map with disjoint synchronized supports. Here is a separate calculation for ordinary polynomial evaluation over a discrete valuation ring. It gives exact answers at every precision, with a different length convention. No functor identifying the two settings is assumed.

## A hierarchy of exact tests

Let $R$ be a discrete valuation ring with uniformizer $\pi$, and let $a_1,\ldots,a_n$ be distinct elements. Use $v(\pi)=1$, $c_{ij}=v(a_i-a_j)$ for $i\ne j$. Write $\mathcal P_d$ for the partition by equality modulo $\pi^d$, starting with one block at depth zero. For $A\subseteq [n]$ and $1\le k\le n$ put
\[
 b_k(l)=\sum_{j=0}^{l-1}\min(j,k-1),\qquad
 \Delta_k(A)=\sum_{d\ge1}\sum_{C\in\mathcal P_d} b_k(|C\cap A|).
\]
The sum stops when the blocks are singletons. In particular $\Delta_n(A)=\sum_{i<j\in A}c_{ij}$.

Let $E(A)$ be the image of $R[X]$ under evaluation on $A$. Let $E^{(k)}(A)$ consist of tuples whose restriction to every subset of at most $k$ indices is an evaluation, allowing a different polynomial on each subset. Thus $E^{(1)}=R^A$ and $E^{(n)}=E$. Define $E_N^{(k)}$ by the same local tests in $R_N=R/\pi^N$, $N\ge1$. Here is the result.
\[
\begin{aligned}
 \operatorname{length}_R R^A/E^{(k)}(A)&=\Delta_k(A),\\
 E_N^{(k)}(A)&=E^{(k)}(A)\bmod\pi^N,\\
 h_k(A,N):=\operatorname{length}_R E_N^{(k)}(A)
   &=\max_{B\subseteq A}\{N|B|-\Delta_k(B)\}.
\end{aligned}
\]
In particular, intersections of the local tests commute with truncation for this system. This need not hold for general lattices. With residue field of size $q$, the index of the jointly feasible readings in those passing all $k$-branch tests is exactly $q^{h_k-h_n}$. The least $k$ with equal lengths is the exact least sufficient test size. This is a question about simultaneous agreement on entire subsets.

### Proof over the ring

Append a new point $i$ to a list $A$ that already passes the local tests. For each $T\subseteq A$ of size $l=\min(k-1,|A|)$, the allowable values at $i$ form a coset of
\[
 \pi^{w_i(T)}R,\qquad w_i(T)=\sum_{j\in T}c_{ij}.
\]
Indeed polynomials agreeing on $T$ differ by a multiple of the monic product of its linear factors. The exact restrictions on $T$ are feasible. If two choices differ by one exchange, the union has at most $k$ points, so some polynomial on that union witnesses intersecting cosets.

Join a maximum-weight choice $T_*$ of the closest $l$ points to any other choice by replacing elements one at a time. The weights never increase, since every removed element of $T_*$ weighs at least as much as every entering one. Along the path each coset is contained in the next. Thus the entire intersection is exactly the coset for $T_*$. In particular **every partial admissible list extends**, in any order. The extra colength is the sum of the $l$ largest contacts. At each depth it counts the earlier points in the new point's block, capped at $k-1$. Summing these contributions proves the first formula.

### Why independent truncated tests still lift together

Choose $B\subseteq A$ maximizing $N|B|-\Delta_k(B)$. Write $d_i(U)=\max_{T\subseteq U,\ |T|\le k-1}w_i(T)$ for the cost of adding $i$ to $U$. Deletion gives $d_t(B\setminus t)\le N$ for every $t\in B$, and addition gives $d_i(B)\ge N$ for $i\notin B$. Here and below $B\setminus t$ removes the element $t$.

Consequently $\pi^N R^B\subseteq E^{(k)}(B)$. On each subset of at most $k$ points the Lagrange denominator for $t$ has valuation at most $N$, so each coordinate vector multiplied by $\pi^N$ is an exact evaluation there. The same fact means that a vector passing the truncated tests on $B$ has **any** of its lifts on $B$ in $E^{(k)}(B)$. Thus the allowable restriction to $B$ has length $N|B|-\Delta_k(B)$.

It remains to show that this restriction determines every outside value uniquely. For $i\notin B$, take the closest $l=\min(k-1,|B|)$ elements $T$ of $B$. For $t\in T$, let $b$ be the next largest contact with $i$ outside $T$ in $B$, or zero if none. Optimality under $t\mapsto i$ gives
\[
 d_t(B\setminus t)\le d_i(B\setminus t)
  =\sum_{j\in T\setminus t}c_{ij}+b.
\]
Also $d_t(B\setminus t)\ge\sum_{j\in T\setminus t}c_{tj}+b$, since the next point attaining $b$ meets $t$ to order at least $b$ by the ultrametric inequality. It follows that
\[
 \prod_{j\in T\setminus t}\frac{a_i-a_j}{a_t-a_j}\in R .
\]
These are precisely the Lagrange coefficients for evaluation at $i$ from $T$. The monic remainder formula differs from full evaluation by a multiple of $\prod_{j\in T}(a_i-a_j)$, zero modulo $\pi^N$. Hence the test on $T\cup\{i\}$ fixes the missing value even at the available precision. Any lifted admissible restriction on $B$ extends over $R$ by the first part, so all these uniquely determined values are attained together. This proves both remaining formulas. For $k=1$ the optimum has $B=A$ and there is no outside step.

### Computing the costs and the entire Smith profile

For each node of the contact tree keep the minimum cost of selecting $j$ leaves in it, for each $j$. Add child costs by minimizing over splits and add $b_k(j)$ for this node at a positive depth. Leaves have costs zero at zero and one. The root omits its own charge. Child cost differences are nondecreasing. To minimize the split, merge their sorted lists of differences, keeping earlier occurrences first on ties within a list. Then add $\min(j-1,k-1)$ to difference $j$ at a charged node. This proves the claimed monotonicity inductively and avoids a subset search.

Indeed the differences at the root are the Smith exponents of $E^{(k)}$. Projection to any subset $B$ gives exactly $E^{(k)}(B)$ by extension. The smallest valuation of a minor on those rows of a lattice basis is the index length $\Delta_k(B)$. Minimize over subsets of size $j$ and use determinantal ideals. Equivalently, if the exponents are $e_1\le\cdots\le e_n$, then $h_k=\sum_i(N-e_i)_+$. For $k=n$ this also follows from the Vandermonde determinant on each subset and divisibility of alternating minors by the Vandermonde product.

The least **uniform shift** allowing all vectors to be interpolated is $e_n=\max_i\sum_{j\ne i}c_{ij}$ for $k=n$. Lagrange interpolation gives sufficiency. Necessity follows by asking for the shifted coordinate vector at $i$ and imposing the other zeros exactly. The total index is half the sum of these incident costs. The two measurements already differ on a triangle of contact one.

At $N\ge\max_i\sum_{j\ne i}c_{ij}$ the logarithm to base $q$ of the excess index for $k$-branch tests simplifies to
\[
 \Delta_n-\Delta_k=\sum_{d\ge1}\sum_{C\in\mathcal P_d}
             \binom{\max(0,|C|-k+1)}2.
\]
Thus one must test as many branches together as the largest residue class contains. If all contacts equal $r\ge1$, the Smith lists are $r\min(j,k-1)$, $0\le j<n$, and the least test size at **any** precision is $\min(n,1+\lceil N/r\rceil)$. This gives the threshold where a previously sufficient repair rule ceases to be safe.

## Same contacts, different legal records

Take three points $0,\pi^r,u\pi^r$ with $u,u-1$ units. The exact image is specified by
\[
 y_2-y_1\in\pi^rR,\qquad
 y_3-y_1-u(y_2-y_1)\in\pi^{2r}R .
\]
This follows by monic interpolation in the given order. At $N\ge2r$ the image depends precisely on $u\bmod\pi^r$. In residue characteristic five take $r=1$, $u=2$ versus $3$. The vector $(0,\pi,2\pi)$ passes all pair tests in both. It is the identity polynomial's value in the first case and fails joint interpolation in the second. Both have Smith exponents $0,1,2$.

### Exactly how many labelled images are hidden by contacts?

Fix a realizable labelled contact tree over a residue field of order $q$ and $N>\max c_{ij}$, taking $N\ge1$ for a singleton. Count tuples in $R_N^n$ realizing these contacts. For a cluster $C$ at depth $d<N$, write $m_C$ for its number of children at depth $d+1$, including a single child on an unbranched step. Write $(q)_m=q(q-1)\cdots(q-m+1)$, $b=|\mathcal P_1|$, and $l$ for the number of nonsingletons in $\mathcal P_1$. Put $h=h_n([n],N)$. Then
\[
 \#\{\text{distinct embedded images}\}=
 \frac{\displaystyle\prod_{d=0}^{N-1}\prod_{C\in\mathcal P_d}(q)_{m_C}}
 {\displaystyle q^h\frac{(q)_b}{q^b}(1-1/q)^l}.
\]

The numerator assigns distinct digits to the labelled children at each step. For a fixed tuple $a$, its evaluation image is the unital subalgebra $R_N[a]$ in the product. A tuple $a'$ with these same contacts generates that image exactly when $a'\in R_N[a]$. Inclusion follows from substitution and equality follows from the common length. Every element $a'=F(a)$ has equal residues within each first-level block. To keep all contacts, the $b$ output residues must be distinct and $F'$ must be a unit at the $l$ residue points with a repeated letter. Necessity and sufficiency follow from the divided difference of a polynomial on a colliding pair. The derivative residue is intrinsic on such a pair since $N>c_{ij}$. These value and derivative residues are jointly uniform in the image. Indeed one can interpolate them independently at the distinct residue points by the Chinese remainder theorem with multiplicities one and two, and the map to them is linear over $R$. This proves the denominator.

For a sender told the contacts and required to answer **all membership queries at the current stage**, this quotient is the exact number of possible messages at zero error. Each pair of unequal images is separated by some vector, and the image itself suffices. For $n\ge2$ and all contacts equal to $r\ge1$, with $N>r$ and $N\ge r(n-1)$, the count is
\[
 (q-2)_{n-2}\,q^{\,r\binom{n-1}{2}-(n-2)}.
\]
For four branches at common depth one over residue field five there are 30 images with a single Smith profile. The normalized labellings $a_1=0,a_2=\pi$ at $N=4$ give 3,750 tuples, 125 per image.

**Adding one more branch can invalidate that state.** Before insertion $(0,\pi)$ and $(0,2\pi)$ have the same image in residue characteristic five. Append $3\pi$ to both. The contact trees still agree. Now $(0,\pi,3\pi)$ is admitted only by the first list at $N=2$. Reuse the two-point state for repeated membership queries, but charge extra memory if later labelled insertions are allowed.

## Direct checks and a prospective test

The [checker](liv_pilot/branches.py) works over $\mathbb F_p[s]/s^N$. It row reduces the actual evaluations of $s^i X^j$ over the field. For each subset separately it finds all linear conditions annihilating the local image, extends the conditions by zero and computes the joint kernel. It also compares the subset maximum with the sorted merge recurrence. The image counts use full reduced row spaces, preserving the physical order of the labels.

| $p,N,n$ | Labelled distinct tuples | Contact matrices | Distinct images | Length checks |
| --- | ---: | ---: | ---: | ---: |
| 2,3,4 | 1,680 | 27 | 27 | 840 |
| 2,3,5 | 6,720 | 75 | 75 | 840 |
| 3,2,4 | 3,024 | 13 | 13 | 1,008 |
| 3,3,3 | 17,550 | 12 | 15 | 26,325 |
| 5,2,3 | 13,800 | 5 | 7 | 13,800 |

All 42,813 length tests agreed, using one representative per permutation orbit of input tuples, every smaller precision as well as $N$, and all test sizes. The 42,774 labelled tuples test the class formula separately. The four-branch common-depth example above is an additional normalized census.

A useful next target is the **minimum state for a given number of future insertions**, using only positions that keep a prescribed contact tree. In the equal-contact case normalize two positions and vary the remaining leading residues. First compare a single public new position to an adversarial one. A witness for a current merge is an integral change of the polynomial generator. A witness against future reuse is a reading whose value at the new position fails the resulting interpolation congruence. Track the cost of disclosing the new address. Keep the tests with only current membership as the control.
