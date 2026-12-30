# Adding one label changes the filtration experiment

[Filtered example](crystal.md) · [Middle arities](crystal_arity.md) · [Decision problem](slopes.md) · [Historical matching form](../../campaign54_hodge.md#integral-arithmetic-of-the-matching-form)

Write $K_{n,m}$ for the kernel of the unsigned incidence from $m$-sets to $(m-1)$-sets on $n\ge 2m$ labels. We work in characteristic zero and take $m\ge3$. The [earlier notation](crystal.md) used $n$ for the number of coordinates. Here that number is $b=\binom nm$. As before $F^1=K_{n,m}$, the other filtration steps are zero and the full space, the Frobenius spectrum is simple and monodromy is zero. Set $h=n-m$.

| Question | $n=2m$ | $n=2m+1$ | $n\ge 2m+2$ |
|---|---:|---:|---:|
| Smallest sufficient projection arity for filtered isomorphism | $m+1$ | $m+2$ | $h+1$ |
| Smallest sufficient intersection arity | $2^m$ | $2^m$ | $2^m$ |
| Independent rational linear readings needed to decide weak admissibility at known total, nonnegative rational slopes | $b/2-1$ | $b-1$ | $b-1$ |
| Permutations of eigenlines allowed by a monomial symmetry | Ground permutations and swaps within complements | $S_{2m+2}$ on the enlarged complement classes | Ground permutations |

For instance $20$ coordinates at $m=3$ require nine independent linear readings. On seven labels one gets $35$ coordinates and needs 34. Yet the incidence geometry on those 35 coordinates has a symmetry interchanging a ground label with an eighth, hidden label.

## 1. Integral cost of the same projector

Use the Boolean raising and lowering identity $DU-UD=(n-2k)I$ on level $k$ to get rank $b-\binom n{m-1}$ for $K_{n,m}$. With the ordinary dot product, let $P$ denote its rational orthogonal projector. For $j=|A\setminus B|$ and $t=h+1$,
\[
  P_{BA}=\frac{t-m}{t}\frac{(-1)^j}{\binom{t-1}j},
  \qquad
  \operatorname{den}(P)=\frac{\operatorname{lcm}(t-m,t-m+1,\ldots,t)}{t-m}.
\]
Indeed the diagonal follows by trace. Apply [Boolean inversion](crystal_arity.md#1-minimum-supports) to column $A$. There are $\binom hj$ interchangeable $B$ with any given intersection of size $m-j$ with $A$. This gives the formula.

For a prime $\ell$, the valuation of $t\binom{t-1}j$ is the sum over powers $d=\ell^a$, $a\ge1$, of
\[
  \lfloor t/d\rfloor-\lfloor j/d\rfloor-\lfloor(t-1-j)/d\rfloor.
\]
The term is one if $j\bmod d\ge t\bmod d$ and zero otherwise. Such a $j\le m$ exists exactly when $[t-m,t]$ contains a multiple of $d$. Take $j=t\bmod d$ for the largest qualifying power. It attains all smaller powers at once. Cancelling $t-m$ gives the denominator.

For a basis matrix $L$ of the integral kernel, $P=L(L^\top L)^{-1}L^\top$. The kernel is saturated, so $L$ has an integral left inverse. Hence the least denominator equals that of the inverse Gram matrix, exactly the **largest Smith factor**. At the middle it is $\operatorname{lcm}(1,\ldots,m+1)$. This recovers $420$ at six pairs from [the old knot and Hodge measurement](../../campaign54_hodge.md#integral-arithmetic-of-the-matching-form). One can see integrality of the noncrossing matching basis directly. In each product of differences the lexicographically first coordinate takes the left endpoints. These sets of endpoints are distinct since closing the most recent open pair is forced. The resulting triangular unit minor and the Catalan dimension give a saturated basis. Complementation acts by $(-1)^m$, so the middle intersection pairing changes the dot product only by that sign.

## 2. Why the number of slope measurements jumps

Each coordinate lies in the support of a product of differences on $m$ disjoint pairs. The [minimum-support argument](crystal_arity.md#1-minimum-supports) still works with $n$ labels. Inversion and the injection $f$ used there select $m$ distinct mates from the $h$ available. Equality still gives exactly the transversals, with no outside label used.

A given $A$ occurs in $(h)_m=h!/(h-m)!$ such supports. For $A,B$ at distance $j$, the common count is $j!(h-j)_{m-j}$. The exchanged labels must be paired across the exchange. The remaining members of $A$ take distinct mates outside $A\cup B$. Thus the fraction of these matchings also crossing $B$ is $1/\binom hj$. For $h>m$ no two coordinate functionals on $K_{n,m}$ are proportional.

In the slope problem $a_A\le1$ follows by testing the complement of a single coordinate. Average the indicators of all coordinate bases of $K_{n,m}^\vee$ containing $A$. Each is admissible by the injective projection on a basis, and every other coordinate appears in some such basis because it is independent of $A$. The resulting rational profile is positive everywhere and has $a_A=1$. Any lost direction with a nonzero component at $A$ can now cross this bound by a small signed perturbation. The panel has rational coefficients. Allowing arbitrary real coefficients would let one real number encode many rational inputs by using coefficients linearly independent over the rationals. This proves the claimed jump from the [complement totals](slopes.md#1-the-complement-totals-are-necessary-and-sufficient) to the entire slope vector.

## 3. Recovering the ground set

For $h\ge m+2$ the largest common fraction for distinct coordinates is $1/h$, attained just at $j=1$. A nonempty collection meeting no matching support in exactly one element must therefore have at least $h+1$ members. At equality the $h$ one-step swaps from a fixed $A$ give disjoint portions of the matchings through $A$. Any two swap edges must meet, since disjoint ones can be extended to a matching. In a bipartite graph they must form a star. A common added label allows only $m<h$ swaps. Thus they all remove the same element. This identifies exactly the collections of $m$-sets through one $(m-1)$-face.

These stars are also exactly the smallest projection dependencies, by the down equations and evaluation on matching vectors. Their pairwise intersections give the Johnson graph on faces. [Recovering the labels](crystal_arity.md#3-recover-the-labels) works unchanged since $n>2(m-1)$, and each coordinate is specified by its faces. Thus either sufficient panel recovers the assignment up to ground permutations.

Below both thresholds, all projection answers equal the size of the query and all intersection answers vanish. A coordinate transposition taking a minimum support to a different set, by changing just one member, gives an inequivalent assignment. Indeed distinct matching supports meet in at most $2^{m-1}$ coordinates. In the union of two matchings each alternating cycle permits two choices, and each path at most one since its endpoints are forbidden by the other matching. A doubled edge counts as one cycle. Distinct matchings have at most $m-1$ cycles. These lower examples can use the uniform slope $(t-m)/t$ with distinct units. The nonzero entries of $P$ give the [strict inequality](crystal.md#2-a-filtered-module-for-every-middle-slice) on every nonempty proper subset, hence the same local realization argument applies.

## 4. The hidden extra label

For $n=2m+1$, add $\infty$ and restrict $K_{2m+2,m+1}$ to the coordinates containing $\infty$, removing it from their names. The down equations on faces containing $\infty$ show that the image lies in $K_{2m+1,m}$. Complement parity proves injectivity and the dimensions agree. This gives one representative of every complementary class of the larger middle space.

Projection ranks are those on these representatives. Support dimensions are those on their doubled sets, including the complements. A monomial symmetry lifts to both representatives with the same multipliers. Conversely, permutations of the $2m+2$ labels act with the sign $(-1)^{m+1}$ whenever changing representatives. The [middle classification](crystal_arity.md) gives exactly this permutation group on classes, the projection bound $m+2$ and the support bound $2^m$. Indeed the doubled sets suffice to recognize every minimum support. The lower transposition argument in §3 applies here as well, since projection dependence needs at least $h+1$ members by the common fraction bound. This is the exceptional symmetry already visible in the five-vertex graph of [the six-label experiment](slopes.md#3-six-labels-give-a-five-vertex-graph).
