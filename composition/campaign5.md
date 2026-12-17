# Gadget composition V · What can a compiler recover from marks?

**17 December 2026** · [Protocol](campaign5_plan.md) · [Prime and EML experiments](campaign5_primes.md) · [Exact composition data](../artifacts/campaign5/composition.json) · [Circuit data](../artifacts/campaign5/compiler.json) · [Reproduction](#6-reproduction)

Three results determine the next search.

* **One scalar reading excludes every five-product lift.** A binary $4\times4\times4$ tensor has rank five modulo four and six modulo eight. None of its three matrix unfoldings could give this exclusion. The reading works on eight distinct binary presentations.
* **A 23-product circuit uses 71 additions or subtractions.** In the Oh–Kim–Moon presentation, allowing a terminal difference saves two operations in output assembly. The two-slot edit of Campaign IV saves another operation on balance. The optimum here concerns a specified circuit family and fixed products.
* **Two legs can determine a whole minimum.** This happens for every invertible pair in the binary two-by-two product. A different criterion using marked rank-one matrices applies to general operations. Partial information also limits test ordering. [The other half of the campaign](campaign5_primes.md) exhibits two equal Gram matrices that require different orders.

These are results of the finite experiments and arguments below. We make no priority claim. All slot, input, and output indices start at zero. Factors are written in row-major order. Binary vectors use the first entry as the low bit.

## 1. Recovering a minimum from two-leg marks

### A criterion for any binary tensor

Suppose the minimum product count $r$ is known. At a cut, write a product as $a\otimes M$, with the other two factors combined into a nonzero rank-one matrix $M$. Write $W$ for the row space of the unfolding. A mark specifies $M$ and leaves $a$ unknown. This is less information than marking a product.

In every minimum, the $r$ companion matrices are independent. If one were a linear combination of the others, absorb its first factor into their first factors and delete it. Thus the marked set $B$ must be independent, and
$$
V=W+\langle B\rangle,\qquad \dim V\le r.
$$

**Closed case.** If $\dim V=r$, list the rank-one matrices of $V$ outside $\langle B\rangle$ in a set $D$.

1. If $B\cup D$ fails to span $V$, completion is impossible.
2. If it spans and $|D|=r-|B|$, completion is unique.
3. If it spans and $|D|>r-|B|$, there are at least two completions.

Indeed, the possible companions are exactly the bases of $V$ extending $B$ by elements of $D$. Coordinates of each row in such a basis recover all first factors. No first factor can vanish by minimality. Each element of $D$ belongs to some basis extending $B$, proving the last clause. This also distinguishes extra rank-one points **inside** the marked span, which cannot enter the basis.

**One dimension missing.** If $\dim V=r-1$, every completion uses a rank-one point outside $V$. Try one such point as an extra mark, use the closed test and deduplicate recovered recipes. More missing dimensions leave the closed test inconclusive. [marked_frames.py](marked_frames.py) checks its answers against the full [minimum-basis enumeration](search.py) on every realizable subset of marks in each of the three cuts.

The last column counts minima by the smallest number of marks that close the span and force that minimum, taking the best cut. For example, “24 at 2” means 24 different recipes each have at least one successful set of two marks.

| Basis operation | Binary rank | Minima | Smallest closed certificate |
|---|---:|---:|---|
| All 16 Boolean tables together | varies | 42 | 10 at 0, 24 at 1, 8 at 3 |
| Maximum on $0,1,2$ | 3 | 1 | 1 at 0 |
| Addition modulo 3 | 4 | 3 | 3 at 1 |
| Multiplication modulo 3 | 4 | 10 | 6 at 1, 4 at 3 |
| $\lvert((i+j)\bmod3)-i\rvert$ | 4 | 22 | 4 at 1, 18 at 3 |
| Truncated convolution, zero vector when $i+j\ge3$ | 5 | 40 | 24 at 2, 16 at 3 |
| Two-by-two matrix multiplication | 7 | 36 | 36 at 3 |

The one-dimensional extension has real value. Among 87 realized single marks across the three cuts of truncated convolution, 48 force one recipe, 36 have multiple completions and three still lack two dimensions. No single mark closes the span directly. Counts here concern marks, and a recipe can have several.

### The two-by-two improvement

Use [IV-B's three-line frame](campaign4b.md#1-completing-the-binary-two-by-two-product) with oriented maps $A^\top,B^\top,C$. For **two** adjacent invertible maps, the third is the inverse of their composite. For two rank-one maps, at the common vertex the incoming image and outgoing kernel must be different. The unobserved kernel and image each have two choices at their own vertices. Each pair of choices gives exactly one missing rank-one map and hence a minimum. The four minima are distinct by independence of the companions. Mixed ranks fail.

For each choice of missing leg there are $6^2=36$ invertible pairs and $9\cdot6=54$ compatible rank-one pairs. Of all $3\cdot15^2=675$ marked pairs, **108 force a minimum, 162 admit four, and 405 admit none**. We checked all 675. The local rule uses the special structure of the triangle and can succeed while the general span is still open.

## 2. A rank jump invisible to all cuts

The tensor is specified by this matrix of **output bit masks**. Multiple bits can be set. This example is a bilinear tensor with zero-one coefficients, more general than a table with one output per cell.

~~~
 7   7   7  14
 0   9   5   5
 9   8   9   0
 9   1   9   0
~~~

[noncut.py](noncut.py) finds it at zero-based draw 223 of a seeded rank-five sample. It packs to `655565706209847159`. The sample chose five random binary products and took the zero-one representatives of their sum. The proof uses the displayed tensor, independent of how it was found.

**Claim.** Its product ranks over $\mathbb F_2,\ \mathbb Z/4,\ \mathbb Z/8,\ \mathbb Z,\ \mathbb Z[1/3]$ are respectively $5,5,6,6,6$.

**Binary enumeration.** All cuts have rank four modulo two. In particular every cut has only four rows, so no $6\times6$ minor can exclude five products at any precision. The first cut has no rank-one basis of its row space. For rank five, enumerate the $2^{16-4}-1=4095$ nonzero cosets of that space. Each gives one five-dimensional extension. Enumerate its independent sets of five rank-one points and solve for the four row coordinates. Exactly eight unordered minima result. A second enumeration via the companion-space solver gives the same set. A five-term lift must reduce to one of these, since vanishing or dependent terms would lower the binary rank.

**First digit.** Let $F$ sum the five products, $z$ be their zero-one representatives, and $J$ the derivative with all 60 factor coordinates free, including zeros. Solve
$$
 Jh=(T-F(z))/2\pmod2.
$$
All eight systems have solutions. Four have rank 47 and four rank 46. Fixing two odd factor coordinates per product to one using unit scalings leaves respectively 8 and 16 solutions per presentation. The resulting 96 normalized lifts all fail the next digit. Four presentations have nonzero mixed terms in the projected obstruction. The JSON retains all coefficients and the [second-error implementation](second.py) specifies their coordinates.

### A short certificate using the entire first fibre

Use the single triple of covectors
$$
 u=(0,1,1,1),\qquad v=(1,2,0,0),\qquad w=(1,0,1,1).
$$
Their contraction with $T$ is **12**. For each binary minimum take one particular mod-four solution and its full affine kernel, with no unit normalization. For each product and each leg, take the gcd of 4 and its covector readings at the particular solution and its translates by each kernel generator. The reading is linear in that leg. Differences from the base value generate all variations modulo four, so this gcd divides every lift of the reading, even after arbitrary changes by multiples of four.

The following table groups all 18 different atoms across the eight minima. Each triple gives guaranteed divisors of the three scalar readings. The computed triple agrees in every occurrence of each atom.

| Divisors | Binary atoms |
|---|---|
| $(4,1,2)$ | $(1,15,14)$ |
| $(1,4,2)$ | $(2,12,5)$ |
| $(4,4,1)$ | $(6,2,1),(10,2,8),(12,2,1),(12,2,8)$ |
| $(4,2,2)$ | $(6,2,9),(10,2,9)$ |
| $(4,1,4)$ | $(6,5,9),(10,5,9)$ |
| $(2,4,1)$ | $(7,2,8),(11,2,1)$ |
| $(2,2,2)$ | $(7,2,9),(11,2,9)$ |
| $(2,1,4)$ | $(7,7,9),(11,7,9),(13,5,9),(13,7,9)$ |

Every row has product divisible by eight. Consequently every possible sum of five products lifting the first fibre reads zero modulo eight, contradicting $12\equiv4$. This proof needs only the binary minima and first linear systems. The independent quadratic computation additionally solves the next sparse linear system at each of the 96 normalized lifts.

**Upper bound.** The following six signed terms replay exactly over the integers. A dot denotes zero.

~~~
+...  ++++  +++.
.+..  ..++  +.+.
.++.  .+..  +..+
..+-  .+..  -...
..++  +.+.  +..+
+...  ...+  -..+
~~~

Reduction modulo eight also applies after inverting three. The argument gives no lower bound of six over the rationals. A useful next test is to search for a common covector certificate on other projected obstructions where the quadratic system is expensive.

## 3. A sign ambiguity on an actual product

Use the schoolbook three-by-three matrix product. For $i=0,1,2$ split the term contributing to output 0 with first factor $e_i$ and second factor $e_{3i}$. Put $d_i=e_{i+1}-e_{i+2}$ with the subscripts on $d$'s right side taken modulo three. Replace the second factor by two terms, $e_{3i}-d_i$ and $d_i$. All 30 supports are distinct. Flip the output signs of just the latter terms, at slots 1, 5 and 9.

The ordered error at output zero is $-2\sum_i e_i d_i^\top$. This skew triangle has zero row sums, six nonzero entries and squared norm 24. Both signings give the same entire square and the same first transverse reading. The [IV certificate](campaign4.md#2-a-certificate-for-integer-signs) correctly reports a gap of one and fails its chord parity check even though the large-error graph is a forest. One ordered triangle coefficient detects the change. The construction uses a deliberately split, nonminimal host. The positive results for the earlier 36 supports and five side-three hosts stand.

## 4. Compiling through cancellation

### Model and exact optimization

Retain [IV's disjoint core](campaign4.md#finite-model-and-exact-search) with free signs and fan-out. A terminal may compute a demanded signed form $s$ of weight at least two by subtracting one signed input letter from a retained demand $t$ of weight $|s|+1$, up to overall sign. Terminals cannot feed further gates in this orientation. The first implementation limited the number to two per stage. The reported search removes that cap and enumerates **every subset** of eligible demands. [cancellation.py](cancellation.py) accepts an optional cap for comparisons.

For a proposed terminal set $D$, check that each element has a parent outside $D$. Compile the remaining distinct demands once in the disjoint model and add $|D|$ gates. This gives both bounds for that choice. Each terminal requires its own gate and the core must independently realize the retained demands. Parent choices never interact because reuse is free. The empty set recovers the baseline. Take the minimum over feasible sets. A terminal already available in the core can always be retained instead. All core price intervals closed.

The third stage optimizes the **dual** output forms at width nine and reverses the chosen graph. In a live graph with $n$ inputs, $g$ binary gates and $m$ output references there are $2g+m$ uses. Reversal sums at the $n+g$ live vertices, costing $g+m-n$ additions. This count requires no unique-path argument. The chain rule for linear maps gives the transpose even with cancellation. The admissible forward output circuits here are exactly these reversals. We verify the reversed wires over the integers and check the whole edited tensor against Brent's ordered coefficients.

| Host | Original disjoint | With cancellation | Best including one edit | One-step trials | Exactly two steps |
|---|---:|---:|---:|---:|---:|
| Block-26 | 32 | 32 | 32 | 204 | outside panel |
| Courtois–Bard–Hulme | 77 | 77 | 75 | 6 | 10 |
| Laderman | 62 | 62 | 62 | 0 | 0 |
| Oh–Kim–Moon | 74 | 72 | 71 | 12 | 57 |
| Smirnov | 68 | 68 | 68 | 16 | 110 |

We used [the IV-B signed shears](campaign4b.md#compiler-comparison-before-choosing-a-winner), filtering collisions and quotienting the second layer by slot order and gauge. The two one-step gains are still slots $(8,19)$ and $(2,7)$ respectively. Of 177 new two-step endpoints, four improve on their own starting host by one. None beats the best one-step solution. The searched neighborhoods leave many other circuits open.

**Where the two extra operations went.** On Oh–Kim–Moon the dual output has 80 feasible terminal sets. The optimum uses the two signed demands `....+..-+` and `+.--..+.-`. They are produced by references $(15,-2)$ and $(21,-6)$ in the saved base circuit. Input references start at one, followed by gates. Transposition changes the stage cost from $17$ to $17+23-9=31$. The disjoint output costs 33. The edited host has stages $(22,18,31)$ against $(24,17,31)$ on the original. The [machine-readable circuits](../artifacts/campaign5/compiler.json) include gates, outputs, wire forms and signed substitutions. The checks in [test_composition5.py](../test_composition5.py) also evaluate a scalar transposed circuit.

The saved stages can multiply two row-major matrices without the host cache.
The test suite checks all 81 pairs of matrix units for each of the seven
saved presentations.

~~~python
import json
from pathlib import Path
from composition.cancellation import execute

hosts = json.loads(Path("artifacts/campaign5/compiler.json").read_text())
stages = hosts["oh-kim-moon"]["winners"][0]["stages"]
identity = (1,0,0,0,1,0,0,0,1)
assert execute(stages, identity, tuple(range(9))) == tuple(range(9))
~~~

### Geometry derived from actual wires

A component choice in IV-B was external to the circuit. Here each execution supplies, at every source address $i$, the set $C_i$ of distinct computed linear forms using that letter, including the input and identifying overall signs. A component is indexed by **both** $i$ and the form. Give every component an independent rate-one shape-one Gamma variable. In a second execution share precisely the components with matching indices. Thus
$$
\alpha_i=|C_i|,\quad \beta_i=|C'_i|,\quad \gamma_i=|C_i\cap C'_i|.
$$
This defines a coupling for the selected circuits. It depends on the basis, the chosen optimal core when several tie, and the decision to identify wires by their form. A common letter alone does not couple two different forms. Treat the two input stages and the dual output stage separately. Use the same row-major coordinate identification with the reciprocal graph in each comparison.

For each output of the before/after union, take pairs of distinct fundamental cycles. The [three-coefficient Gamma formula](gamma_geometry.py) gives their squared cosines at heights 2, 4 and 8. Among the 238 trials only Oh–Kim–Moon has such pairs. Counting each stage and trial separately gives **41 changing, 51 constant, 88 undefined** comparisons. Undefined means a zero norm, recorded as `null`. On the winning edit four comparisons are constant and eight undefined. Exact wire knowledge makes the coupling reproducible, but it already requires compilation and need not signal a gain.

For a cheaper score, restrict to distinct demanded forms before optimization. Let $d_i$ count those using letter $i$. Prefer smaller $\sum_i\binom{d_i}{2}$ summed over stages. Compare to the sum of squared factor cosines (Align) from IV-B. The figures are pairwise ranking AUC with half-credit ties.

| Host and distance | Profitable / total | Incidence | Align |
|---|---:|---:|---:|
| Courtois–Bard–Hulme, 1 | 1 / 6 | 1 | 1/5 |
| Oh–Kim–Moon, 1 | 1 / 12 | 1 | 1 |
| Courtois–Bard–Hulme, 2 | 3 / 10 | 5/6 | 17/21 |
| Oh–Kim–Moon, 2 | 1 / 57 | 11/16 | 55/56 |

The incidence score ranks both one-step gains first. Both scores miss the first position on the last row. These neighborhoods were already examined under another cost model. Treat the comparison as exploratory.

## 5. Actual rewrite histories and Work2

[exchanges.py](exchanges.py) selects four slot-disjoint legal shears of Block-26, on $(0,1),(2,5),(3,4),(6,7)$. Every ordering is installed from the same host. The 16 subsets give order-independent states, each checked against the full multiplication. A vertex of the next graph records an entire **history** of four moves. The 24 vertices all terminate at the same host. Adjacent exchanges are legal and reversible because the moves commute on these checked states. The [prime experiments](campaign5_primes.md#1-ownership-and-the-cost-of-order) realize the same graph with different semantics. There a swap can change the owner of an input and the cost of reaching a decision.

The 36 undirected exchanges have six commuting squares and eight braid hexagons. To see the surface directly, put the vectors of positions of the four labels in their affine sum hyperplane. A linear functional orders these positions. A tie between adjacent positions gives an edge, two disjoint ties give a square and a triple tie gives a hexagon. These are all proper two-faces of the convex three-dimensional permutohedron. Its boundary is a sphere.

**A chosen cellular map.** Contract the Work2 tree as [in IV-B](campaign4b.md) and a breadth-first tree of the history graph. Pair the fourteen positive Work2 chord generators in order with the fourteen coherently oriented polygons in enumeration order. Send a generator around its polygon using tree access paths, and its individual filling disk to that face. This uses the all-disks version of the Work2 attachment. We verify the original incidence and relative attachment records in the pinned checkout. The map is a choice. The shared number fourteen supplies no canonical matching.

The history graph has $36-24+1=13$ free chords. After contraction each occurs twice in the polygon boundaries with opposite signs. The computed binary rank is 13, so these 13 edges in the dual graph connect all 14 faces and form a tree. Removing a leaf successively gives integral unit pivots. Thus the induced map on graph $H_1$ is onto, and its kernel is exactly the sum of the fourteen coherently oriented generators. All graph cycles die on filling the target. Its sphere class remains in degree two. This explains the loss on the graph before passing to the filled complexes.

Ordered observations distinguish more histories **before imposing the face relations**. In the contracted target the commutator of the first two boundaries is `(-6,1,6,-1)`. Its linear coefficient vanishes, and its quadratic part is $X_1X_6-X_6X_1$ in one-based generator labels. Concatenating all fourteen oriented boundaries in the chosen order gives zero linear term and 74 nonzero degree-two coefficients. Both words become trivial after filling. These measurements are sensitive to history and chosen access paths. They cannot serve as homotopy invariants of the filled sphere.

## 6. Reproduction

Use Python 3.11 or later at the repository root. The [Campaign I cache](README.md#7-reproduce-the-campaign) holds the four verified JKU hosts. The optional evidence directory points to the pinned continuation and is only read. Without these flags the compiler uses Block-26 and the history graph uses the compact reconstruction with `verified=false`.

~~~sh
export COMPOSITION_WORK2="$HOME/poly_complex/poly_complex/evidence"
python -B -m composition.campaign5 composition --evidence "$COMPOSITION_WORK2" > composition.json
python -B -m composition.campaign5 compiler --cache "$COMPOSITION_CACHE" > compiler.json
python -B -m composition.campaign5 primes > primes.json
python -B -m composition.campaign5 execution > execution.json
for panel in composition compiler primes execution
do
    diff -u "artifacts/campaign5/$panel.json" "$panel.json"
done
python -B -m composition.campaign5 timing > timing.json
python -B -m unittest -v test_composition5
~~~

Timing is machine dependent. The remaining four reports are deterministic. For the larger cross-campaign regression include a C++17 compiler and the cache and evidence variables above.

~~~sh
COMPOSITION_PREDICTION=1 COMPOSITION_HOSTS=1 COMPOSITION_SHARED=1 COMPOSITION_QUADRATIC=1 \
  python -B -m unittest -v test_composition test_composition2 test_composition3 \
  test_composition4 test_composition4b test_composition5 test_pascal test_pascal_routes test_global_comparison
~~~

**Next experiments.** Test the common covector certificate on a larger corpus of non-lifting presentations. Allow two successive terminal differences while tracking liveness and transposition. For histories, look for a legal exchange complex with surviving first homology after its actual attaching relations. The prime results favor cheap marginal counts as the first steering baseline.
