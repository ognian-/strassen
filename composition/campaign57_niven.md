# Which observer agreement should the campaign try to preserve?

[Planned first-return questions](campaign57_plan.md#first-returns) · [Earlier signals](campaign56_layersignals.md) · [Joint phase and address](campaign57_logturns.md) · [Anonymous calendar](campaign57_calendar.md) · [Review protocol](lvii_pilot/niven_contract.md) · [Observer proof and parity](lvii_pilot/niven_characters.md) · [Knots, integral paths and derivatives](lvii_pilot/niven_knots.md) · [Tests](../test_composition57_niven.py)

**I recommend adopting the note under questions 4 and 5 of `first-returns`.** Keep all five current questions and all 57 recurring identifiers. The most useful extension is to determine the least observation that makes a proposed identification safe under the **next allowed operation**. The first failures supply two specific controls for the same experiment in harmonics, topology, arithmetic cohomology and information recovery.

| Source | What agrees | What recovers the missing distinction |
|---|---|---|
|24|Two arrangements of three readings have the same complete proper marginals.|Observe all three on the same address. A single changed relative address reverses parity. The resulting signed vector is the one used in the twenty-coordinate digit, Hodge and Collatz comparison.|
|30|Targets 21 and 22 agree at every primitive address even after restoring the Alexander sign.|An individual reading at the second time separates them. An observer retaining only the sum waits until the tenth time. A first angular derivative distinguishes them immediately.|
|30 and 6|The two rational pieces of the common kernel exist on an ordinary 14-vertex path.|Integral values must agree on a common residue at five. This is also the first appearance of five in the earlier centered planar derivative prices.|

This is an assessment during the pause at `cab4c7b`. The supplied note `/tmp/niven.md` provided the universal vanishing question, three-target construction, two-mark zero theorem, signed-count conjecture, retrospective board, field-degree interpretation and comparison with dyadic gain. The refinements and checks below are separate project deductions. No priority claim is intended. The user subsequently accepted the extension. The [updated plan](campaign57_plan.md#first-returns) retains the original campaign questions alongside it.

## Audit of the note

At a common origin, one primitive point of the order-$m$ polygon sees $\log|\Phi_n(\zeta_m^a)|$ for a distinct target $n$. Reflection identifies $a$ and $-a$. The *total* adds these logs over the entire primitive source. The note correctly distinguishes equality across source points, equality across targets at the same point and equality of displacement multisets. These questions remain different for the same board. In particular the [6 observing 35 versus 21 observing 10 example](campaign57_logturns.md#what-the-log-sum-has-already-forgotten) is a displacement equality by coprimality.

* Exactly **1, 2, 3, 4, 6** have the universal implication from total zero to zero at every primitive point. The reason is that they are exactly the single mirror-class orders. A rational $c=2\cos(2\pi/m)$ must be an integer in $[-2,2]$ by algebraic integrality. Conversely it is rational precisely when all its primitive conjugates agree, that is, every unit is a sign. These are also exactly the rational **squared** chords to 1. Rational chord lengths give just 1, 2, 6. The [dynamical Niven paper](https://arxiv.org/abs/2304.07823) studies the different question of allowing larger coefficient fields.
* The converse and all three proposed probes are sound. For odd $m>2$, probe 2 has squared output $2+c$ and product one since doubling permutes the points. With $m$ even and having an odd divisor above one, probe 1 has squared output $2-c$ and product $\Phi_m(1)=1$. On powers of two at least four, probe 3 has squared output $(1+c)^2$ and product one since tripling permutes. A tie $c_a+c_b=-2$ at order at least five is impossible after sending $a$ to 1 by a cyclotomic automorphism, since $c_1>0$. Thus outside the five orders there is always a zero total with the maximum number of mirror values. The proof does not use any statistical model.
* The [two-mark zero theorem](lvii_pilot/niven_characters.md#what-the-proposed-signed-counts-settle) holds exactly on its stated domain, including the direction of the strict inequality at the principal point. After treating the removable cases, the first extra **nonzero** tie is at source 30. A [character criterion](lvii_pilot/niven_characters.md#a-complete-criterion-for-arbitrary-targets) gives a complete replacement for arbitrary target layers.
* The comparison to [dyadic gain](campaign56_gainlaw.md) is valid with the fraction reduced, $|a|<2b$, $\cos\theta=a/(2b)$. Finite complex rotation requires $b=1$ and gives periods 3, 4 or 6. The binary isometry uses $v_2(b)=1$. The [same signed knot difference](lvii_pilot/niven_knots.md#the-cost-of-the-missing-derivative) has an explicit local valuation at every prime dividing $b$. Exact return of a complex rotation, integral compatibility of two charts and finite agreement on a measured record are three different tests.

The [independent calculation](lvii_pilot/niven.py) recovered 48 tied comparisons and 13 zeroes on the old board. It tested the proposed probes and the pair below by exact determinants and primitive Fourier projection through order 144. This includes the reported 1,258 primitive addresses at 3 through 64 and 5,070 fresh addresses at 65 through 144.

## A sharp two-target menu

The charge here is the number of named probes installed. The source order is available for the choice of **one** of them. A successful probe must be a distinct target, its total log must be zero and its addressed values must separate all mirror classes. Put $c=2\cos\theta$, $V_n=|\Phi_n(e^{i\theta})|^2$.

**Two targets suffice for every order. The smallest possible maximum order of such a pair is six.** The unique winning pair within the first six is $\{5,6\}$.

| Source $m$ | Choose | Squared output |
|---|---:|---|
|2, 3 or a multiple of 6|5|$(c^2+c-1)^2$|
|All others, including 1|6|$(c-1)^2$|

For 5 use the ratio of the chords at $5a$ and $a$. If $5\nmid m$ they cancel in the total. If $5\mid m$ in the selected row, both $m$ and $m/5$ are multiples of six. The chord products on both layers are one, also with all lift multiplicities. At $m=2,3,6$ the mirror condition is automatic. At $m\ge12$ the principal $c$ is at least $\sqrt3$. There $c^2+c-1>5/4$, while its minimum on $[-2,2]$ is $-5/4$ and its value at $-2$ is one. Hence no different $c$ gives the same absolute value at the principal point. Move any tie to that point to conclude.

For 6 use $(1+X^3)/(1+X)$. If $3\nmid m$ the products cancel. Otherwise $m$ in this row is odd, $m>3$, and $\Phi_m(-1)=\Phi_{m/3}(-1)=1$, so again both products are one. For a non-mirror tie, one would have $c_a+c_b=2$. Averaging over common unit multiples gives $2\mu(m)/\varphi(m)=1$ since the sum of the primitive roots is $\mu(m)$. This requires $\varphi(m)\le2$, when there is only one mirror class.

One fixed probe fails, even for arbitrarily large sources. For target $n$, at $m=2^k n$ with $k\ge1$ the polynomials have a common root modulo two, since removing powers of two gives the same odd part and raising to powers of two in characteristic two preserves the root set. Thus the product of magnitudes is an even positive integer, never one. For two probes at most five, both are one or prime powers. Choose the least common multiple of their orders, or 4 for the pair $1,2$ if restricting to $m\ge3$. Each probe then either coincides with the source or has a common root modulo the prime of the excess power. The [finite menu table](../artifacts/campaign57_pilot/niven.json) also excludes the other four pairs involving 6. If only the nonexceptional orders are required, **2 and 3 suffice**. Use 2 except when $m$ is a power of two or twice an odd prime power. In the latter cases 3 works because tripling permutes the points or $m=2\cdot3^j$ with $j\ge2$ and the two chord products are both one. The exception $m=6$ matters.

This improves one installation price. If the price is the **number of target vertices retained**, the note's three probes have four primitive vertices altogether, compared to six for the new pair. Both experiments should be retained. Without any source information a compulsory first purchase with guaranteed zero total on every order is impossible by the one-probe argument.

## An unknown order and a common origin

Suppose both magnitudes can be purchased and used, without requiring each to have zero total. Assume both are legal, for example $m\ge7$. There is an explicit inverse even for an arbitrary real angle,
\[
       c=1+\frac{V_5-(1+V_6)^2-9V_6}{6(1+V_6)} .
\]
Indeed $u=c-1$ gives $V_6=u^2$ and $V_5=(1+u^2+3u)^2$. This returns the first real harmonic. Exact knowledge of that harmonic at a rational turn determines the order and address up to reflection. The freedom to use chord magnitudes is an additional calibration beyond the [Boolean tables](campaign57_calendar.md). If the two target origins drift independently this formula no longer applies.

There is a sharp precision exponent for this **fixed panel**. With the promise $7\le m\le M$, worst-case absolute error $2^{-b}$ per log and a requirement to decide the exact rational turn up to reflection, the price is
\[
                        b=3\log_2 M+O(1).
\]
To see sufficiency, clip the squared outputs to $[0,25]$ and $[0,9]$. Converting logs by the clipped exponential costs a Lipschitz factor at most 50. The sum of the absolute partial derivatives of the inverse on this rectangle is at most six. For distinct reduced turns $s,t$ in $[0,1/2]$ with denominators at most $M$,
\[
 |c(s)-c(t)|=4|\sin\pi(s+t)\sin\pi(s-t)|\ge 8/M^3 .
\]
Their difference is at least $1/M^2$ and the distance of their sum from the nearer endpoint 0 or 1 is at least $1/(2M)$. Apply $\sin\pi u\ge2\min(u,1-u)$ on the unit interval. Nearest compatible cosine therefore suffices at the stated precision. Conversely $1/M$ and $1/(M-1)$ have cosine gap $O(M^{-3})$. Both logs are smooth functions of $c$ near 2, so a common adversarial report is possible at larger error. With $m$ already disclosed the corresponding worst-case exponent over $m\le M$ is two, using minimum spacing $1/m$ and the two primitive addresses 1 and 2 at large odd orders. These are precision costs for two real readings at a known origin. They use a different experiment from the [42-bit rotation calculation](campaign57_logturns.md).

For $m>2$ the sign of one angular derivative of the selected probe separates the two partners. Its sine factor is nonzero. The remaining factors would require a coincidence or $c=-1/2$ for the fifth probe, excluded by algebraic integrality. Every purely radial reading keeps the mirror tie. With several points at known individual cosines, a cosine of a shared difference gives the product of the two sines. For $k$ nonaxial points their relative signs therefore need a connected comparison graph. A spanning tree costs $k-1$, and fewer edges allow reflection of one component. To survive a reported erased edge one needs a bridgeless connected graph, achieved by a cycle for $k\ge3$. This is an exact count of relative observations under free pair access. The [three-point check](lvii_pilot/niven_path.py) uses the actual turns on a clock of length eleven. A point retained for both operations now resolves the additive ambiguity
\[
 c(x+y)+c(x-y)=c(x)c(y).
\]
The shared difference determines the sum. One overall orientation remains free.

## What are the new deep connections between the recurring lines that the past campaigns revealed?

1. **Knots and physical time.** Use the [exact pair of torus knots](lvii_pilot/niven_knots.md#a-different-failure-at-order-30). On the circle the centered difference is $(2\cos\theta-2)(2\cos5\theta-1)$. The fifth step puts every primitive thirtieth root on the hexagon. The two knot values agree with sign, and the same equality reaches all four mirror classes. At the fourth roots only their magnitudes agree. A single angular derivative breaks the thirtieth-root tie. Conversely the [actual branched covers](lvii_pilot/niven_knots.md#what-changes-in-the-integral-lattice) separate as $(\mathbb Z/7)^2$ versus $\mathbb Z/11$ even though both primitive operators are units.
2. **Harmonics, chart descent and search.** The [character theorem](lvii_pilot/niven_characters.md#a-complete-criterion-for-arbitrary-targets) turns the missing-address problem into the intersection of exact subgroups. A future query is safe on a merged class of addresses precisely when it takes the same value there. For a bank of ordinary readings followed by another ordinary reading on the same address this is subgroup containment. Erasing a sensor removes an intersection condition. Attach the real cost of reaching a point before applying this to physical menus.
3. **Digits, Hodge, Collatz and incidence.** The [order-24 triple](lvii_pilot/niven_characters.md#the-extra-information-in-three-simultaneous-observations) has a literal realization of the [LIV primitive coordinate](campaign54_bridge.md). Two histories agree on every proper marginal. With six actual Collatz steps, a single adjacent change in order separates their pure means by four. With the disclosed background it reproduces the $6/5$ difference and the two earlier code priors. Forgetting the shared address destroys the interaction. The [same three readings modulo powers of two](lvii_pilot/niven_characters.md#knowing-the-address-before-knowing-the-operation) recover the address at level three while leaving the operation hidden until level four. Repeating the products changes both prices by an exact law.
4. **Fold, planar algebra, arithmetic cohomology and return weights.** The [signed embedding of paths](lvii_pilot/niven_knots.md#folding-every-longer-path) distinguishes reading a promised copy from projecting all possible inputs compatibly. The latter costs $r$ for the whole copied spectrum and $2r$ for the hexagon line. The first-return log at targets $6r$ supplies **exactly the jumps in the Smith prices** of the earlier planar derivative. The first occurrence of five is the gluing obstruction just measured on the fourteen-vertex path. The identity concerns integral projection prices. A map respecting the entire planar diagram action is an open test.
5. **Quadratic dynamics, clocks and the derivative questions.** On the cosine coordinate doubling is $c\mapsto c^2-2$. In the order-30 example the aggregate remains tied forever under doubling, while a single point separates on the first step. Multiplication by five followed by doubling reveals the total as well. In the other direction the exact [second-order example](lvii_pilot/niven_knots.md#what-the-first-derivative-can-miss) defeats a blanket first-derivative prescription, including after both radial and angular derivatives have been bought. No property of the measured wave residuals follows from these deterministic returns.

## Proposed addition to the standing scope

The order of work matters. The equality and price results above are controls for further discovery.

| Priority | Prospective question | Test in the reverse direction |
|---|---|---|
|1|On an anonymous clock price the latest time to disclose whether a client needs the target, the source angle or a common continuation. Vary permission to name probes, retain the origin, double, multiply by five or take one step. Include the price of constructing the target if absent.|Start from the sharp time-two versus time-ten collision. Erase the address, then keep one bit. Require all answers to use a single physical path. Test the $6,10$ half-turn tie and $35,77$ with 15 next under their own carry rules.|
|2|Find the minimum paid list using the subgroup criterion with a transported address, one lost point and bounded error. Compare a shared point to independent samples. Allow unknown but common phase drift separately.|Replay the first lost subgroup distinction on a three-probe history. Require an actual one- or two-cursor schedule. Compare all joint truth tables and the complete proper marginals.|
|3|Identify which changes of coefficient lattice preserve the index-five gluing constraint. Seek a map from the signed path projectors to the actual planar derivative basis, with the old rotation, shared-edge and Temperley–Lieb generators kept distinct.|Transport a primitive obstruction back to an original path and to a legal reading of a knot. A denominator match without compatibility under a generator fails the stronger claim.|
|4|Ask how many derivative orders are necessary on a bounded list of targets at equal degree and equal total. Charge the radius differential, angular reference and precision independently. Test the same choices at the gain phases.|Use the equal first jets of 247 and 259 to predict the first failed continuation at a displaced address. Freeze the predicted order and sign before testing new records. Keep the failed wave controls.|

Addition to the existing `first-returns` row

> Which observer, action and retained witness are necessary before averaging? Use the exact unit-character criterion, the order-24 parity transfer and the order-30 signed knot tie. Price the first distinguishing time against the first derivative, including the lattice on which a projection must commute. In reverse translate a lost integral or angular distinction into an actual clock address, then erase it again.

## Reproduction and limits

The calculations are in the separate LVII pilot archive. Run from the repository root with assertions enabled. Use `--out DIRECTORY` for a fresh copy. The files are small, and all checks use the Python standard library. Run sequentially to keep the core count low.

```sh
for panel in niven niven_repair niven_characters niven_path niven_folds niven_precision
do
    python3 -B -S -m composition.lvii_pilot."$panel" || exit 1
done
python3 -B -S -m unittest test_composition57_niven
```

[Menu and board](../artifacts/campaign57_pilot/niven.json) · [First exceptions and clocks](../artifacts/campaign57_pilot/niven_repair.json) · [Character test](../artifacts/campaign57_pilot/niven_characters.json) · [Path and derivatives](../artifacts/campaign57_pilot/niven_path.json) · [Folds, parity and physical starts](../artifacts/campaign57_pilot/niven_folds.json) · [Integral powers](../artifacts/campaign57_pilot/niven_precision.json)

The first signed-count completeness prediction failed nine times. The expected full mirror resolution for every nonzero reading failed on 99 directed choices. The first list of absolute knot ties also missed order four. The [staged predictions](lvii_pilot/niven_contract.md) and corrected results above retain each distinction. The larger tests use exactly the stated labels, including the cases reserved for follow-up. The smallest-order statements use all possible reflected types through 30. The subgroup proof uses the classical Dirichlet nonvanishing theorem. The new path interpretation uses the earlier project theorem for the Smith profile. The assessment makes no extrapolation to unsampled waves, does not infer a rational turn from finite measurements without a height bound and leaves the physical installation and noise questions above open.
