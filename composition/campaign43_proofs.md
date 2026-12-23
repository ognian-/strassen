# Campaign XLIII · Three finite certificates

[Report](campaign43.md) · [Geometry and algorithms](campaign43_geometry.md) · [Protocol](fortythree/protocol.md)

## A line above the unknown centre

**Proposition.** In any exact rational restriction of the [four-copy equation to $X_{7,8}$](campaign28_extraction.md), a subspace of dimension four on any one matrix factor contains at most ten of the sixteen slots. This applies to left and right factors on either side. The [earlier reduction](campaign37_proofs.md#one-sided-projections-and-surviving-relations) counts a slot killed by the projection even if the matrix was already zero. The bound concerns a hypothetical restriction. It leaves the global interval **44 through 56** unchanged.

Recall the reduction. Killing eleven slots leaves $m\le5$ and identity rank $r=3$ or $4$. The number of independent coordinates with nonzero identity coefficient is at least $2r-m$. These give singletons. Their ceilings are one on side seven and two on side eight. Hence only side seven with exactly five surviving slots is possible. Removing the singleton leaves four dependent rank-one terms of both factor ranks two, with a rank-two contribution to the projected identity. The [span classification](campaign38_proofs.md#the-sixteen-slot-test) leaves two proportional pairs or a circuit with a single relation $\lambda$ of full support. [XLI](campaign41_proofs.md#two-coincident-slots) excludes observed centres and [XLII](campaign42_proofs.md#the-unobserved-paired-centre) excludes the remaining paired case, including the four rational families that pass smaller moment tests.

### Circuit reduction

Translate the singleton to zero. The four character signs form $s_y\in\{\pm1\}^4$. Map them to $\mathbb Q^4/\langle\lambda\rangle$, the span of the four matrices. Write $a$ for any lift of the required contribution. It is the same target in every slot. The [sixteen-slot lemma](campaign38_proofs.md#the-sixteen-slot-test) gives an even total on each line through this unobserved centre, with no projected point occupying more than half that line. In particular any two **different** projected observations on such a line determine a secant containing the centre.

The inverse image of the centre is an affine line. Homogenize it in five coordinates, with coordinate zero the homogenizing coordinate. Use
$$
p=(1,a)\wedge(0,\lambda),\qquad X_s=(1,s).
$$
A necessary condition on a pair of different observations in one block is
$$
p\wedge X_s\wedge X_t=0.
$$
Indeed, a point on the affine secant maps to the centre, so the two lifted projective lines meet. Each of the five coordinates of this exterior product is a **linear** equation on the same ten unknowns $p_{ij}$. For a four-set in increasing order and indices at zero-based positions $i<j$, the coefficient is $(-1)^{i+j-1}$ times the complementary two-row minor of $(X_s,X_t)$.

Two more necessary conditions are particularly useful.

* Every $p_{0i}=\lambda_i$ is nonzero for $1\le i\le4$.
* For each $k=1,\ldots,4$, some $p_{ij}$ with $0<i<j$ and $i,j\ne k$ is nonzero. Otherwise $a_i/\lambda_i$ is constant away from $k$, and the target is a multiple of the image of the $k$th coordinate vector. This is a matrix of rank at most one.

We can drop all the nonlinear conditions that would make $p$ an actual line. Even this relaxation is empty.

### Why these finite lists suffice

The four addresses are distinct and nonzero. Their binary rank is three or four. In rank three the unique parity check has weight three or four. Up to coordinate permutation the sign patterns therefore have $xyz=1$ or $xyzw=1$, each twice. Divide all multiplicities by two. Each resulting block still has no majority exceeding half. For an even block sort equal images together and pair the halves. For size $2k+1$ take one of each of the three most frequent images, leaving maximum multiplicity at most $k-1$, then pair the remainder. Thus the eight patterns are covered by pairs or by two triples and a pair. For a triple it suffices to impose the two secants from its first point. In rank four each pattern occurs once and every block is even, so the sixteen patterns admit a perfect matching. Coincident projected points cause no omission because the construction never pairs equal images.

[Integer elimination](fortythree/wires.py) adjoins rows as each part is chosen, always starting with the least unused pattern. A coordinate vanishes identically on the kernel precisely when its unit vector belongs to the row span. Stop at rank ten, a forced zero in the first test or an entirely vanishing group in the second test, in that order. Weight a stopped prefix by the number of partitions of its unused tail. For $n$ remaining patterns the recurrence is $(n-1)C_{n-2}+\binom{n-1}{2}C_{n-3}$ with the triple term omitted in rank four, $C_0=1,C_1=0$. The [archive](../artifacts/campaign43/wires.json) contains both prefix counts and weighted totals.

| Pattern | Full rank | Missing kernel coordinate | Target rank obstruction | Survive |
| --- | ---: | ---: | ---: | ---: |
| $xyz=1$ | 68 | 311 | 6 | 0 |
| $xyzw=1$ | 67 | 251 | 67 | 0 |
| Full cube | 116,190 | 1,699,650 | 211,185 | 0 |

No line block reaches a trace equation. This is a simultaneous incidence obstruction, independent of the two-factor realization of the circuit. Together with the cited reductions it proves the proposition. Applying the same argument to ten killed slots would require a new classification of the six survivors.

## A partition into Boolean intervals

Consider the [retained disclosure family](../artifacts/campaign43/harmonics.json), within each fixed panel and address. Write $R(m)$ for its set of legal single deletions. The [complete scan](fortythree/index.cpp) checks that $|R(m)|=|m|-6$, all single deletions lead to the same inherited six-input root, and $m\setminus R(m)$ is exactly that root. The scan counts 141,787,136 legal deletions. It also checks all 581,910,528 unordered pairs of legal deletions for the opposite corner. There are zero failures.

If $i\in R(m)$, every other deletion remains legal at $m-i$ by the square check. Equality of degrees gives $R(m-i)=R(m)-i$. Induction therefore gives the entire interval $[m\setminus R(m),m]$. Every winner can be extended to a maximal winner in this finite family, with root preserved. There are 116 roots and precisely one maximal winner per root. The intervals are disjoint by uniqueness of the root. Their sizes sum to
$$
10\cdot2^{15}+40\cdot2^{16}+30\cdot2^{17}+36\cdot2^{18}=16{,}318{,}464.
$$
The degree test alone would not have established the square check. The conclusion is about these winner sets, without assuming the objective directly splits over inputs.

## Prices that no six-instrument choice can improve

Use the [XLI positive purchases](../artifacts/campaign41/fox.json), the same 104 old banks, and the ratio of the fifth largest to the largest absolute reading. Allow up to two losses among the six additions. A minimum occurs with exactly four surviving additions. From any larger set, retain a maximum and delete to size four. The numerator can only decrease. An instrument already in the old bank is counted once.

The [two-point search](fortythree/fox.py) scores all 2,328 retained purchases at the origin and the XLI separator. Their best joint minimum is about 0.024639644 with 36 ties. This is an upper bound on the best guaranteed price anywhere on the full square in this purchase pool. The [full-square test](fortythree/insurance.py) uses a common denominator for the three generating directions, so each reading before taking absolute values is genuinely affine in the two coordinates.

On a convex cell, certify a reading $f$ if for one sign $s$, $s f$ is at least the target ratio times both signs of every reading at every vertex. Affinity proves the same inequalities throughout the cell. Five such readings prove the required bound. Otherwise split on a violated comparison that is strict in the other direction at another vertex. Homogeneous integer coordinates and greatest-common-divisor normalization preserve the exact intersections. A vertex below threshold is a counterexample. If no further plane can cut the cell, test its relative interior by summing homogeneous vertices. The [record](../artifacts/campaign43/insurance.json) gives the tested purchases and counts. Only a complete cover proves a uniform lower bound.

All 36 purchases fail with bank zero. The first three distinct interior points obtained by rounding the witnesses to seven decimal places defeat 18, 6 and 36 ties respectively, measured on the entire tied set each time. The [third point](../artifacts/campaign43/separator.json) is $(347/250000,7017/5000000)$. Repricing the full pool on all three constraints, origin, old separator and this point, gives 36 maximizers at approximately 0.02454584748. This is a new upper bound. Uniform attainment remains open.
