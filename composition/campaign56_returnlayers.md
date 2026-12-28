# First returns as observers of one another

[Predictions and prior controls](fiftysix/return_contract.md) · [Exact calculation](fiftysix/returnlayers.py) · [All edges, minimal supports and windings](../artifacts/campaign56/returnlayers.json) · [Independent checks](../test_composition56_returnlayers.py)

**On a complete board of times, the irreducible transitions for the product of all cross-layer chords are the covers of polygon inclusion.** There is also a way to recover those covers with only an addition incidence relation. A separate experiment on ten layers has no pairwise logarithmic contacts at all. Its additive closure relations include 37 minimal ones. Their sizes and multiplicities follow from a graph theorem below.

## What was already in the project

In the supplied `prime_geometry.md`, §§1–3, the observer is the common vertex, then a point free to move in a potential. Sections 4–6 put an orientation on the **list of times**. The project already had the [six-slot records](campaign55_ulam.md) and [all eighteen progressions and the nine-swap witness](campaign56_physicalodd.md#the-first-response-and-the-reverse-test). Neither result assigns an intrinsic handedness to an individual return layer. In the historical `poly_complex` tree, Claim 160.81 compares weighted divisor graphs and Claims 193.81, 193.86 and 193.87 begin with prime directions and orient their cubes. Theory 277 treats products of polygon chords. I found no previous all-pairs derivation in these files.

## The graph obtained from the chords

Use turns in $\mathbb R/\mathbb Z$. Let $R_n$ be the points $j/n$ and $E_n$ the points that occur there for the first time, including $E_1=\{0\}$. In general $E_n$ is only a subset of a regular polygon. Write $e(x)=\exp(2\pi i x)$.

For $m<n$ take each point of $E_m$ as an observer of $E_n$. Use

\[
 P(m,n)=\prod_{x\in E_m,\ y\in E_n}|e(x)-e(y)|,\qquad
 I(m,n)=\log P(m,n).
\]

Every individual chord is nonzero, so using mere presence of a chord would give a complete graph. Literal intersection of distinct $E$ sets would give the empty graph. The present arrow means $P\ne1$, directed by increasing time. By evaluating the cyclotomic polynomial of one layer on the other, the product is the absolute resultant. The classical formula is

\[
 P(m,n)=
 \begin{cases}
 p^{|E_m|} & n/m=p^a,\quad a\ge1,\quad p\text{ prime},\\
 1 & \text{otherwise}.
 \end{cases}
\]

See [Brandhorst, Theorems 3.14–3.15](https://arxiv.org/pdf/1604.08875#page=10). [Habiro's cyclotomic completion graph](https://arxiv.org/pdf/math/0209324#page=3) has precisely this adjacency over the integers, with loops and without the time direction. There is a direct connection here with the historical quantum topology work. No identification of a particular knot observable is needed.

An arrow with $a>1$ has a path through $mp$. An arrow with $a=1$ has no intermediate integer in the inclusion order. Every directed path preserves inclusion, since $R_m\subseteq R_n$ exactly when $m$ divides $n$. Conversely every strict inclusion decomposes into such arrows. Thus

\[
  \operatorname{Reach}=\text{strict polygon inclusion},\qquad
  m\longrightarrow n\text{ survives reduction}\iff n=mp
  \quad(p\text{ prime}).
\]

This proves the proposed primality criterion at the root and its relative version at **every** polygon. A complete initial interval suffices for all its internal decisions. Delete time 2 on the board through 4 and $1\to4$ spuriously looks irreducible.

The arrow weights carry a second distinction. The mean log interaction per observer along a direct arrow is $\log p$ regardless of $a$. The chain of $a$ covers has total mean weight $a\log p$. The reduction preserves reachability and can change the total price. Giving each surviving edge its mean weight makes the total along every saturated path $\log(n/m)$, since the increments telescope. A diamond coming from two different prime steps can be filled by a square, with opposite path orientations in the boundary. Its length difference vanishes. Whether a **marked reading inside the square** changes is a different test, as in [the paid path work](campaign56_cancellation.md).

| Times | Distinct pairs | Nonunit products | Surviving covers | Out of 1 |
|---|---:|---:|---:|---:|
| 1 through 40, exploratory | 780 | 84 | 60 | 12 |
| 1 through 64, extension | 2,016 | 145 | 102 | 18 |

The code computed resultants directly, found paths without a prime-ratio rule, erased earlier vertices using rational points, then compared inclusion covers and additive closure independently. The reference test checks weights using the classical formula. A separate test on the subpolygons of $R_{60}$ checks full fibres, discards the points, then reconstructs their inclusion order using just the Boolean sum table with permuted identifiers.

## What survives before multiplying the readings

The logarithm on a positive scalar is invertible. The loss is in **multiplying** the individual chord lengths, or equivalently summing their logarithms. For example, on $E_5$ the four products seen looking at $E_6$ are

\[
 |\Phi_6(e(j/5))|=|2\cos(2\pi j/5)-1|,\quad 1\le j\le4.
\]
They are $(3-\sqrt5)/2$ twice and $(3+\sqrt5)/2$ twice. Two distinguishable classes of observers have total product one.

Keep the relative displacements with their multiplicities. In additive notation write $B_n=\sum_{x\in E_n}[x]$ and $A_n=\sum_{x\in R_n}[x]$, with $[x][y]=[x+y]$. Negating all elements preserves each layer, so a difference and a sum have the same **unmarked** distribution. There are integers $M_{mn}^d\ge0$ with

\[
 B_m B_n=\sum_d M_{mn}^d B_d,\qquad
 \prod_{x,y}\big(1-u\,e(y-x)\big)
 =\prod_d\left(\prod_{z\in E_d}(1-u\,e(z))\right)^{M_{mn}^d}.
\]

Two output points of equal order in the common cyclic grid differ by multiplication by a unit of that grid. To lift a unit from the smaller order to the grid order, impose residue 1 at each additional prime by the Chinese remainder theorem. Applying this same unit to both inputs gives a bijection between the two fibres. This proves constancy of each multiplicity. For distinct inputs set $u=1$ and take absolute values. Only powers of one prime at a time contribute to the sum $\sum_{d>1}M_{mn}^d\Lambda(d)$. Entire output layers disappear.

This suggests a gadget with two input slots and an output slot for the equation $x+y=z$. With $g=\gcd(m,n)$ and $l=\mathrm{lcm}(m,n)$, Bézout's identity gives

\[
 R_m\cap R_n=R_g,\qquad R_m+R_n=R_l,\qquad
 A_m A_n=g A_l,\qquad A_n=\sum_{d\mid n} B_d.
\]

For the sum, integer combinations of $1/m,1/n$ attain $1/l$. Each output has a fibre translated from $\{(x,-x):x\in R_g\}$. Thus the multiplicity of **addition** is the size of the intersection. The last identity can be inverted by inclusion–exclusion in the inclusion order. It computes the whole product table of first returns from full-polygon incidence and counts. Forgetting the coefficients leaves the supports, suitable for a separate experiment on what incidence alone determines.

## Primality with Boolean incidence only

Allow a ternary relation $T(a,b,c)$ whenever some $x\in E_a,y\in E_b$ have $x+y\in E_c$. Repeated inputs are allowed. The preceding fibre argument guarantees that a hit on one point of $E_c$ covers the entire layer. Thus composition of supports is exact. This matters when an intermediate point has to satisfy both gates.

1. For $n>1$, **$n$ is prime exactly when the only possible outputs of $(n,n)$ lie in $\{1,n\}$.** Indeed $E_n\cup\{0\}$ is then closed under addition. It contains $1/n$, so must equal $R_n$. This says every nonidentity point generates the full polygon. Conversely this holds for a prime, including 2.
2. Recover the full polygon from the relation alone by taking the union of the supports of $E_n+E_n$ and $E_n+E_n+E_n$. For odd $n$, every residue $b$ is a sum of two units. For each prime dividing $n$, choose a residue avoiding $0,b$ and combine the choices by the Chinese remainder theorem. The same proof works for even $n$ and even $b$. For odd $b$ and even $n$, subtract 1 first. At six the vertex $1/2$ needs three summands, even if singletons are allowed. The identity layer is immediate.
3. Compare the recovered supports by inclusion and remove intermediate sets. For a direct local test at a proper inclusion $R_m\subsetneq R_n$, put $S=R_m\cup(R_m+E_n)$. The image of $E_n$ in the cyclic quotient $R_n/R_m$ consists of **all** its generators. A unit modulo the quotient order can be lifted by avoiding zero at the remaining primes. Thus $S+S\subseteq S$ exactly when the quotient has prime order. This checks every relative transition with the same operation as at the root.

The first test uses no cardinalities, logs, angles or numerical order on the labels. It does require the full relevant sum incidence. Even without $T$, full polygon inclusion with the identity marked already suffices. Disjoint first-return sets with only their pairwise intersections give no such information. These are characterizations on supplied geometric structures. The cost of supplying those structures is a separate issue.

## A family of minimal relations of unbounded order

**Choose a simple graph and assign distinct prescribed primes $p_v$ to its vertices.** Give the edge $uv$ the layer $E_{p_u p_v}$. A support is a nonempty selection of edges. On each selected edge take exactly one point of its layer. Ask whether their sum closes on the circle. Equivalently, is the identity incident to the product of those $B$'s?

All pairwise logarithmic interactions between different edges vanish. Nevertheless the inclusion-minimal closing supports are exactly the graph's simple cycles. In particular there is no universal pair or triple cutoff for this observation on an arbitrary supplied family.

**Proof.** By the direct sum of the two prime-order subgroups, each edge point is uniquely a sum of two nonzero components, one at each endpoint. Different vertex groups are independent. A vertex of degree one would have to cancel its single nonzero component. Thus every closing support contains a cycle. On any simple cycle choose at each vertex a nonzero component on one incident edge and its negative on the other. The sum closes and every proper nonempty subset has a leaf. This proves both directions. It also gives exactly $\prod_{v\text{ on cycle}}(p_v-1)$ choices on that cycle.

The count on an arbitrary selected support with degrees $d_v$ is
\[
  \prod_v \frac{(p_v-1)^{d_v}+(p_v-1)(-1)^{d_v}}{p_v}.
\]
Indeed the vertex count $L_p(d)$ starts at 1 for $d=0$ and satisfies $L_p(d+1)=(p-1)^d-L_p(d)$, since the last nonzero component is forced unless the earlier sum already vanished. This also explains a limit of the graph reading. Containing a cycle alone does not ensure the whole selection closes. For example, three incidences at label 2 can never cancel.

### Exact checks

The triangle on $2,3,5$ has $B_6 B_{10}=B_{15}$. The 2-components cancel, and every pair of nonzero 3- and 5-components occurs once. One of the eight sums is $1/6+1/10=4/15$. The whole relative distribution is supported on layer 15, with $\Lambda(15)=0$.

For the complete graph on $2,3,5,7,11$ the ten times are $6,10,14,22,15,21,33,35,55,77$. We checked all 45 resultants separately, since 77 exceeds the first board. We counted sums directly by splitting the ten inputs into two fives, tabulating all partial residues on a grid of 2,310 points and pairing opposite residues. All 1,023 nonempty subsets agreed with the vertex formula. The 37 minimal supports comprised **10 triangles, 15 quadrilaterals and 12 pentagons**. These can be used as circuit boundaries in the sense of the graphic matroid. The zero-sum predicate itself need not be upward closed.

This also gives a two-way comparison with the set-union line. For an allowed set of layers, ask if **any** nonempty subset closes. This is the union of the events of containing each minimal support, so ordinary inclusion–exclusion counts it, with intersections corresponding to unions of required edges. Conversely reducing that union to its minimal positive sets recovers the family of cycles. Counting choices that close using **all** selected edges requires the degree formula.

## Direction, orientation and time order

The arrow from an earlier time to a later one, the orientation of a polygon, and the order in which the observer visits layers are separate choices. Negation of circle coordinates pairs every unrestricted record with its mirror. An odd statistic summed over this full population must vanish.

For nonzero steps in turns, lift each into $(0,1)$ and write $W$ for their sum on a closing tuple of $k$ steps. The integer $W$ becomes $k-W$ under reflection. On a directed cycle one may also write the steps as differences of successive nonzero vertex phases, reduced to $(0,1)$. Telescoping shows that $W$ counts ascents of those phases, connecting the lift to **order**. The second verification enumerates these phases independently of the direct walk.

| Prescribed time order | All counts at $W=1,\ldots,k-1$ | First step in $(0,1/2)$ | Opposite mark |
|---|---|---|---|
| $6,15,10$ | 4, 4 | 3, 1 | 1, 3 |
| $6,15,35,77,22$ | 18, 222, 222, 18 | 17, 147, 75, 1 | 1, 75, 147, 17 |

The marked observer supplies one orientation bit. In these examples it picks $1/6$ over $5/6$. The final winding is invariant under reordering the same steps. For a test of time order keep that bit and the closing condition. Read whether the first two lifted steps cross one full turn. Of the same 240 marked pentagon records, 60 cross with time 15 second, 40 with 35, 40 with 77 and 48 with 22. This extra comparison was exploratory after observing the winding table. The pair 35 and 77 still ties. This is a concrete obligation for a continuation search. It is also a reason to store the time of a carry on a composable gadget.

## A different higher-order obstruction over the integers

Use the same clock, with a different question about observations. Can prescribed residues modulo $\Phi_d$ all come from one polynomial in $\mathbb Z[t]$? The least positive integer in $(\Phi_m,\Phi_n)$ is $p$ on a contact of ratio $p^a$ and 1 away from contacts, by [the integral Bézout identity in Theorem 3.15](https://arxiv.org/pdf/1604.08875#page=10). This is separate from the additive identity on turns.

For layers $1,2,4$ prescribe residues $(2,0,0)$. Every pair lifts, witnessed respectively by $1+t$, $1+t^2$ and $0$. A simultaneous lift would be a multiple of $(1+t)(1+t^2)$ and have value divisible by 4 at 1. The coefficient matrix of the three reductions has Smith factors $1,1,2,4$. The unique rational interpolant of degree below four is $(1+t+t^2+t^3)/2$.

For $k\ge3$ take layers $1,p,\ldots,p^{k-1}$. Prescribe $p^{k-2}$ at 1 and zero elsewhere. Any proper subfamily lifts. Omitting 1 allows zero, and omitting any other layer allows the product of all remaining nonidentity polynomials. But a complete lift must be divisible by the product of all $k-1$ nonidentity polynomials, whose value at 1 is $p^{k-1}$. Divisibility follows from rational coprimality and monicity. This proves a minimal obstruction at every arity on a **chain**, even though reachability has no missing comparisons. For the general integral decomposition see [Mahatab and Sampath](https://arxiv.org/abs/1401.7696).

These two families suggest complementary tests for arithmetic cohomology and the theory of search. For prescribed cycles the first successful additive relation can require all the inputs. For prescribed chains the first **failure** of a joint integer lift can require all inputs. Keeping only pairwise success flags is insufficient in both directions. The elementary examples do not identify a particular Selmer group.

## Recommended continuation

* Price the smallest set of time-stamped partial sums that distinguishes all marked cycle visits. Use adjacent exchanges with a fixed first mark and a paid change of mark. Require the system to explain the tie between 35 and 77. Compare against reversal, replacing turns by just their order, and forgetting the intermediate carries.
* Represent each allowed sum by an incidence table and each composition by a shared intermediate vertex. Compare exact witness counts, support and a projection retaining only the product of chords. Force a common intermediate when two future requests use it. A failure of this compatibility would specify which additional label the gadget must retain.
* Compare the integral chain example with the [branch plateau work](campaign56_plateaux.md). Vary the precision before and after quotienting, and record the cost of restoring a common lift. Keep integral gluing and geometric incidence separate in both directions.
* Include complete boards and deliberately missing intermediate times. Label a transition observed only on an incomplete board as provisional. To claim prediction of an independent integer observation would require fresh labels and matched controls. This assessment establishes structural identities on supplied configurations.

## Reproduction

Run `python -B -m composition.campaign56 returnlayers` at repository root and compare the result to the archive above. Run `python -B -m unittest -v test_composition56_returnlayers` for the independent checks. The first 40-time and triangle observations preceded the registration. The longer board contains that first interval. The first exploratory implementation looked up pairs involving 77 in a table stopping at 64. The final implementation recomputes all 45 pairs directly. No frequency or density claim is made from the chosen labels.
