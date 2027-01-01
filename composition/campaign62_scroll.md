# LXII · Exceptional support beyond the fixed pencil

[Joint question](campaign62_plan.md#2-when-is-a-carrier-cheaper-than-naming-its-components) · [Prediction log](campaign62_scroll_forecast.md) · [Previous geometric construction](campaign61_scroll.md) · [Tests](../test_composition62_scroll.py)

On the smooth fourfold $X=\{\sum x_i^{33}=0\}\subset\mathbb P^5$ let $E_a$ be the rational summand on the twenty unit multiples of $a=(19,7,13,10,28,22)$. A class is supported on a divisor if it vanishes on the complement. We distinguish supporting a single class, supporting all classes on one divisor, and containing an externally prescribed collection of surfaces.

## The new obstructions

* [The normal tube](campaign62_scroll_tube.md) supplies necessary equations at **all** degrees 34 through 50, including singular and reducible divisors. Their order bound is $\lfloor60/(k-33)\rfloor$. For a common section of degree 34 these tests have an exact solution. Besides multiples of the six diagonal powers by linear forms, the only allowed terms are $x_i^{32}x_{i-1}^2$ on the first five axes, and their active indices must be independent on a five-cycle. Order five first detects adjacency. Order twelve is necessary to detect a last-axis control. These equations do not suffice for support, even taken together. General smooth members of every surviving template fail.
* [The six return clocks](campaign62_scroll_binomial.md) exclude unions of homogeneous binomials at **every degree**, even for a nonzero exceptional projection of a more general supported class. This uses links of singularities and a residue on a torus, independent of the normal-tube rows. The very same singular sections at 34 through 50 carry other prescribed characters. The mean is identical in both clock tests.
* [The inverse hyperplane test](campaign62_scroll_linear.md) covers all 12,540 shortest integral vectors. Any supporting hyperplane for their preimage on the cyclic cubic must use all six coordinates. Thus the cheapest simple change of Laurent clearing, which would give 45, is unavailable throughout that population. The marked degree-51 transpose examples are recovered and keep their opposite primitive signs at identical price.
* [The quadratic test](campaign62_scroll_linear.md#a-quadratic-change-of-carrier-and-why-its-second-order-matters) excludes **all** quadric carriers from the cubic for the common problem, and every combination of gradient quadrics of cleared degree below 57 for a single nonzero rational class. In particular a three-term candidate of price 43 passes the first order automatically but fails the second.
* [An actual support equivalence](campaign62_scroll_linear.md#a-converse-between-two-actual-supports) holds on any smooth cubic fourfold. A polar quadric supports a nonzero primitive rational Hodge class exactly when its center is on the cubic and the corresponding tangent section supports that class. This supplies six new polar carriers for each marked LXI scroll class, permitting a change of representative. The third-order test enforces the center condition and restriction to the two open complements proves both directions.

There is **no claim of a general lower bound of 51**. In particular, even the sharp common-section calculation at 34 leaves the problem of recognizing the special singular members, and testing just one prescribed vector allows further cancellations.

## Fixed physical data versus freely chosen representatives

* [The omission calendar](campaign62_scroll_omission.md) shows that the first deletion permitting degree 395 on the all-translate problem lies between one and nine. Any eight complete triples already admit a section at **387**. Only sixteen independent rational directions are retained. For exact rational span, two different lists of 22 surfaces work at **392**, even for arbitrary omitted phases under their respective rules. Only one design survives any single further erasure. One omission would require all 33 diagonal modes in a surviving character block and coefficient field degree divisible by three if algebraic.
* [A physical continuation test](campaign62_scroll_omission.md#why-a-pair-comparison-cannot-settle-the-first-omission) finds one actual block with nonzero intersection at every one of its 528 frequency pairs. Adding a third frequency to one pair loses at least 154 dimensions. The first-omission condition is exactly a nonzero common intersection across all 33 modes in some block.
* [The paired construction](campaign62_scroll_paired.md) gives one **real section at degree 359** supporting integral representatives of the entire integral lattice after complex base change. The unordered basis of literal surfaces and the section descend together over a real degree-sixty field. This degree is optimal for the basis from the 132 marked surfaces. Every class fixed by this conjugation has an integral cycle over that field on the same section. The linear-system estimate gains five dimensions by retaining embedded points. The best reported 358 deficit falls from 32 to 23, without implying a rank obstruction.

## What moved between the lines

The [context comparison](context/README.md) is particularly sensitive to whether the decision is a class, a surface or a section. In one direction the chronological return data give a test of vanishing on node links. In reverse a plane contained in the test section locates the failure of any test retaining only the mean. On the higher rows the geometry forces an ordinary independent-set condition. Reversing the calculation, the graph certifies every order via the disjoint pair floors. Its edges are initially invisible even to orders one through four.

For the surface lists, Gram data choose a schedule and a field involution prior to constructing the divisor. Conversely the actual intersections expose an embedded point missing from the former cost calculation, while the independent basis forces an obstruction to descending the schedule any further. Hiding the relative sign before ordering the phases still prevents the 359 certificate, whereas the real field requirement fixes the relevant sign. This is a timing comparison for those witnesses, without an assertion of optimal section degree.

Reproduce each receipt from the repository root with the indicated stem in place of NAME, using the same single-thread and thermal settings as the main study.

~~~sh
python -B -m composition.sixtytwo.scroll_NAME --out /tmp/scroll_NAME.json
cmp /tmp/scroll_NAME.json artifacts/campaign62/scroll_NAME.json
python -B -m unittest -v test_composition62_scroll
~~~

| Stem | Producer | Receipt |
|---|---|---|
|tube|[Rows](sixtytwo/scroll_tube.py)|[orders](../artifacts/campaign62/scroll_tube.json)|
|peel|[Elimination](sixtytwo/scroll_peel.py)|[witnesses](../artifacts/campaign62/scroll_peel.json)|
|clocks|[Events](sixtytwo/scroll_clocks.py)|[chambers](../artifacts/campaign62/scroll_clocks.json)|
|linear|[Hyperplane](sixtytwo/scroll_linear.py)|[null lines](../artifacts/campaign62/scroll_linear.json)|
|omission|[Calendar](sixtytwo/scroll_omission.py)|[price windows](../artifacts/campaign62/scroll_omission.json)|
|paired|[Basis](sixtytwo/scroll_paired.py)|[contacts and fields](../artifacts/campaign62/scroll_paired.json)|

## Research omissions and constraints

### Policy restrictions

None affecting this geometric study.

### Interrupted investigations

No final receipt was left incomplete. A preliminary square calculation for a single weighted vector stopped at unresolved collisions. It does not justify replacing the common hypothesis by a one-vector hypothesis.

### Mathematical obstacles

The pure one-vector price between 34 and 50 remains unresolved. Test the singular members of the surviving degree-34 families by the map from the resolution into the complement, then determine which of the weighted cancellations can be removed. The hyperplane result alone does not construct new surfaces or rule out lower-degree representatives by a different mechanism. The all-degree exclusion covers only the specified components. Recovering the remaining 23 conditions at 358 will require more than the isolated tangent cuts tested here.

### Technical limitations

The first omission remains open for general complex sections. Continue with joint restriction ranks for proportional Fourier columns and compare several omitted addresses. The balanced monomial windows and chosen overlap bounds are sufficient constructions. Failure of an inequality does not exclude other windows or prove maximal rank.

### Scope deviations

The proposed search for a cheaper hyperplane pivot led instead to the full shortest-vector obstruction. I did not carry out an exhaustive search of quadrics, of alternative rulings of the inferred determinant sections or of arbitrary singular resolutions. The extension to the return clocks gave an independent family-wide exclusion. Field minimality at 359 concerns one unordered literal basis, leaving the fields of arbitrary supporting sections open.
