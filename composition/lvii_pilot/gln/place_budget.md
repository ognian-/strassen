# Smallest hulls preserving a labelled interaction

[The metric](place_metric.md) · [The incidence formula](incidence.md) · [Finite affine measurements](affine.md) · [Decision covers](boundary.md)

Once the two-place profiles are known, how small can their exponent hull be? The question is about the **arithmetic size of a representative**. Take $U,V$ as in [the metric calculation](place_metric.md#2-a-complete-formula). We prescribe all the bends of a binary table and are free to choose its two sizes. For lattice data we require integer exponent coordinates in the indicated normalized formal axes. We work modulo translation and do not assume there is an intrinsic lattice on the ambient real test space.

The answer is a simultaneous family of vertex-cover tests. Allowing real vertices can save a factor arbitrarily close to **two**, and two is a universal upper bound. The sharp family uses projective-plane incidence. The classical input about maximal arcs is identified below. The passage from mixed readings to the budget comparison is the deduction here.

## 1. Which hulls are allowed?

Write $M\subseteq A\times B$ for the **absent** pairs in the incidence encoding. Require
\[
 g_{ij}(t)={\bf1}_{(i,j)\in M}\min(t,1)
\]
on all ray pairs, with $M$ containing no index $\infty$. The other profiles vanish. Sizes $U,V$ are nonnegative. For each point $(\xi,\eta)$ in a candidate hull use the slacks
\[
 X_i=h_P(r_i,0)-r_i\cdot\xi,\qquad
 Y_j=h_P(0,s_j)-s_j\cdot\eta.
\]
They are nonnegative and sum to $U,V$ on the two lists including $\infty$. They satisfy
\[
                    g_{ij}(t)=\min_P(tX_i+Y_j).                    \tag{1}
\]
Conversely take any finite list of such slack vectors whose convex hull has the required minima and in which every single coordinate attains zero. Project away the two $\infty$ coordinates. For the finite indices the new lower coordinate bounds are zero, while the maximum of the finite sums is $U$ or $V$. This reconstructs a polytope with exactly the given slacks. Lattice vertices correspond to integral slacks in both directions.

### Criterion

For each of the following demands require a **possibly different** cover of $M$ by vertex weights $0\le X_i,Y_j\le1$ at the finite labels, of total weight at most $U$ on the first list and at most $V$ on the second. A cover means $X_i+Y_j\ge1$ on every edge of $M$.

* Each single vertex must be avoidable, i.e. have weight zero in some cover.
* Every pair outside $M$ must be avoidable together.

Use real weights for real hulls. Use binary weights and integral budgets for lattice hulls. These are necessary and sufficient conditions.

**Necessity.** The cover inequalities follow at $t=1$. The required minima give the demanded zeros, at a vertex. Truncate weights above one.

**Sufficiency.** For a finite pair outside $M$, its avoiding cover gives (1) with zero. For an edge of $M$, avoiding each endpoint separately forces weights $(0,1)$ and $(1,0)$ in the two witnesses. Every cover satisfies $tX_i+Y_j\ge\min(t,1)$, proving exactness. Put unused mass in the two $\infty$ coordinates. For a required pair $(i,\infty)$ start with the cover avoiding $i$ and use the surplus of the second budget on any finite vertex of the second list instead. Do the reverse for $(\infty,j)$ and spend both surpluses on finite vertices for $(\infty,\infty)$. These extra slack vectors may have entries greater than one. They preserve all lower bounds. Take the convex hull of all witnesses. This proves the criterion.

For each demand the allowable real budgets are the upward closure of the convex hull of the allowable binary size pairs. Indeed choose a threshold $\theta$ uniformly in $(0,1)$ and select $X_i\ge\theta$ and $Y_j>1-\theta$. This covers every edge and preserves all required zeros, and the expected sizes are the given totals. Conversely average covers of one demand. Intersect the resulting regions **after** taking the separate convex hulls.

The deterministic rule $X_i\ge1/2,\ Y_j\ge1/2$ shows that any feasible real pair gives a feasible lattice pair $(\lfloor2U\rfloor,\lfloor2V\rfloor)$. This is an upper bound on the loss from demanding integral vertices. A single common cover for all demands would fail on every nonempty $M$.

## 2. A sharp family

Take points and lines of $\mathrm{PG}(2,q)$, with $n=q^2+q+1$ on each side. Let $M$ consist of the **incidences**. Both lists can be relabelled by distinct finite places in the arithmetic experiment. No field-theoretic relation between the two sets of labels is required. Minimize $s=\max(U,V)$, equivalently take a common budget $s$.

**Real optimum for every prime power.**
\[
                          s_{\mathbb R}=(q+1)^2/2 .
\]
Avoid a point $p$ and a line $l$ not through it. The $q+1$ points on $l$ and the $q+1$ lines through $p$ are forced to one. The remaining graph on $q^2-1$ unforced, nonavoided vertices per side is $q$-regular. For any remaining point, the unique line through $p$ is the only one of its lines already forced. The dual count holds for lines. Summing the cover inequalities gives combined weight at least $q^2-1$ there. Taking $1/2$ on all remaining vertices attains the bound. Every single vertex is included in some nonincident pair.

**Integral optimum.** Let $k(q)$ be the largest $k$ for which $k$ points and $k$ lines have no incidence between them. Then
\[
                         s_{\mathbb Z}=n-k(q).
\]
The complements of a binary cover form such a rectangle after trimming. Conversely projective linear maps are transitive on nonincident point-line pairs. Send a chosen pair in one largest rectangle to each demanded pair and take complements. The same covers handle the single-vertex demands.

Here is the classical incidence-free bound and its attainment, included to fix the normalization. See [De Winter, Schillewaert and Verstraëte](https://mathweb.ucsd.edu/~jverstra/incidence-free.pdf#page=1) for the antecedent in Haemers' work, and [Denniston's construction, Theorem 2.1.1 in Maes](https://cage.ugent.be/geometry/Theses/51/MaesPhD.pdf#page=31). With incidence matrix $D$ we have $DD^\top=qI+J$. Center the two indicator vectors of a $k$ by $k$ incidence-free rectangle. Their constant contribution $(q+1)k^2/n$ is cancelled by a term of absolute value at most $\sqrt q\,k(1-k/n)$. Hence
\[
                k(q)\le \frac{n\sqrt q}{q+1+\sqrt q}.
\]

For $q=2^{2t}$ let $r=\sqrt q$. Take a nondegenerate anisotropic binary quadratic form $Q$ given by the norm from $\mathbb F_{q^2}$ and an additive subgroup $H$ of order $r$ in $\mathbb F_q$. The affine points with $Q(x)\in H$ number $1+(r-1)(q+1)=r(q+1)-q$. This equals the upper bound. Every projective line meets this set in zero or $r$ points. Indeed the infinite line misses it. On an affine line the form becomes $c+bu+au^2$ with $a\ne0$. For $b=0$ the variable part is a bijection. Otherwise it is additive with kernel of order two and image of index two. In the latter case the line cannot contain the origin, because on a line through zero the linear term vanishes. Anisotropy therefore puts $c$ outside the image. Its coset intersects $H$ in zero or $r/2$ elements. Each has two preimages. Counting incidences leaves exactly $n-(r(q+1)-q)(q+1)/r=r(q+1)-q$ disjoint lines.

It follows that the two costs have the following values.

| $q$ | Labels per side | Largest balanced rectangle | Real budget | Lattice budget |
|---:|---:|---:|---:|---:|
| 4 | 21 | 6 | $25/2$ | 15 |
| 16 | 273 | 52 | $289/2$ | 221 |
| 64 | 4,161 | 456 | $4,225/2$ | 3,705 |

Thus $s_{\mathbb Z}/s_{\mathbb R}\to2$. The real witnesses have half-integral coordinates. The gap persists for rational polytopes versus lattice polytopes. It concerns a fixed coordinate lattice, the full list of mixed profiles and the common size budget. Allowing the sizes to increase on only one side gives the separate frontier in §1.

## 3. What moved between the lines

The affine incidence calculations suggested using centered point and line vectors to bound the size of a common zero set. The decision-cover distinction suggested checking a **different** cover for each legal request. The normalized place metric explains why simultaneous zero sets are precisely the missing certificates for a small representative. Conversely its dual mixed probes turn any violation of (1) into a measured geometric discrepancy. Checking the marginal widths alone misses this obstruction.
