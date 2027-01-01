# LXI · A local test, a loop and a carrying cycle

[Brief §§2 and 5.2](lxi_hodge/scope.md) · [Frozen questions](sixtyone/meridian.md) · [Partial symmetries](campaign61_meridian_rows.md) · [Higher derivatives](campaign61_meridian_higher.md) · [Loop prices](campaign61_meridian_tariff.md) · [Tests](../test_composition61_meridian.py)

The degree-33 fourfold in the brief has **no proper supporting section of degree 33 or less** for the indicated rational vector. This is a proposed proof within this campaign, combining the new [single-vector first-order calculation](campaign61_orbit.md), the higher derivatives below and a final monodromy obstruction. For a common divisor of the orbit, the first-order argument needs only termwise inequalities. Two intermediate symmetry tests show exactly where the extra arithmetic work enters. These conclusions concern the specified rational Betti summand. Together with [the first common surface construction](campaign61_scroll_support.md) they place all four prices between 34 and 396. These arguments leave degrees 34 through 395 open for each minimum. For one prescribed family of actual surfaces the [symmetry comparison](campaign61_meridian_rows.md#a-sharper-comparison-when-the-physical-surfaces-are-prescribed) has exact prices 396 and 397.

## A sign in a family with constant local Hodge data

Let $X=V(F)$, $F=\sum_{i=0}^{N-1}x_i^d$, $N$ even, $N≥4$, $d≥2$. Take
$$
      f=\sum_i \lambda_i x_i^d,\qquad
      X_s=V(F+sf),\qquad D=V_X(f).
$$
Group coordinates by equal coefficients. Assume at least two blocks so that $f$ defines a proper section. Finite singular parameters are exactly $s=-1/\lambda_B$ for nonzero coefficients. The path from the marked fiber to another smooth fiber has chart
$$
          x_i\longmapsto (1+s\lambda_i)^{-1/d}x_i
$$
continued from one. This is a family of complex isomorphisms on each simply connected chart. Every Hodge vector therefore passes every local derivative test. For the residue convention compare [Sertöz, §§4.3–4.4](https://arxiv.org/pdf/1803.08068#page=21). Here we can directly follow both the trajectory of a cycle and the marking of cohomology.

A positive meridian about block $B$ returns points with $x_i$ multiplied by $\zeta_d^{-1}$ for $i\in B$, unchanged elsewhere. Transport of cohomology via inverse pullback therefore multiplies character $a$ by
$$
                   \zeta_d^{s_B},\qquad s_B=\sum_{i\in B}a_i\bmod d .
$$
Following endpoint pullback instead reverses every sign. Every primitive character has $1≤a_i≤d-1$ and $\sum a_i=0\bmod d$. This follows from the Fermat residue basis, with the volume form adding one power per slot. The ambient class has zero phase. The missing zero coefficient block, if present, follows by the total sum, equivalently by the meridian at infinity. Replacing $f$ by $f+cF$ moves the punctures by a fractional linear change and preserves the block test.

Thus **support is equivalent to zero sum on every block for every active character**. Necessity follows because the support stays pointwise fixed. Sufficiency uses the [fixed-part theorem for the full affine pencil](campaign61_invariant.md#support-is-the-fixed-part). All its loops act by the indicated block phases. Singularities of $D$ do not invalidate this calculation. A constant-coefficient section is zero on $X$ and is excluded irrespective of the phases.

## Rulings on the sixfold

Take $N=8,d=2m$ and the map $X\to Q^6$ given by $y_i=x_i^m$ to the smooth diagonal quadric. Pull back the difference of the two maximal-plane rulings, calling the resulting primitive class $\gamma$. A sign flip of one $y_i$ interchanges the rulings. For example, pair the eight coordinates and choose the four equations $y_i=\epsilon_j\mathrm i y_k$, $\epsilon_j=\pm1$, one per pair. Planes differing by two signs lie in the same family, by a simultaneous half turn of the corresponding axes in the orthogonal group. Flipping four signs gives disjoint planes and flipping three gives one transverse intersection point. Thus the middle pairing of the rulings is zero on each individually and one across them. Their difference pairs trivially with the ambient power. The pulled difference has
$$
                     \gamma^2=-2m^7
$$
by the degree of the finite map, counted on the dense torus. This also proves nonvanishing. One primitive rotation $x_i\mapsto\zeta_{2m}x_i$ flips $y_i$. Hence the character is $(m,\ldots,m)$ and the meridian signs are $(-1)^{|B|}$.

If every block has even size, pair coordinates **inside** the blocks. Both planes just constructed lie on $\sum\lambda_i y_i^2=0$. Each inverse image is the union of $m^4$ planes, each with multiplicity one, obtained by resolving the four equations $x_i^m=\pm\mathrm i x_k^m$. They are defined over $\mathbb Q(\zeta_{4m})$, without claiming the least field. Their signed difference supports $\gamma$ on $D$. With $m=2$, this costs 16 planes on each side before cancellation and the square is $-256$. Compare the [minimum-degree problem](campaign61_ruler.md), which permits a different containing section.

For a concrete accepting instance use the four successive coordinate pairs as blocks with coefficients $1,2,3,4$. For rejection split the first pair into singletons with coefficients $1,5$. Both local tests pass. One meridian about coefficient 1 now changes $\gamma$ to $-\gamma$, ruling out support even by another choice of representative. The same negative answer follows on the cycle side by noting that the first coordinate sign interchanges the two chosen rulings while a supported image would be fixed. The [ledger](../artifacts/campaign61/meridian.json) checks all 4,140 partitions of the labelled coordinates. Exactly 378 proper partitions pass the sign test, split as 63, 210 and 105 with two, three and four blocks respectively. The one-block partition gives the excluded zero section.

For a **fixed** pair $(i,k)$ on the first marked plane, encode its slope as $\exp(\pi\mathrm i(2r+1)/(2m))$ with $r\bmod 2m$. Its label changes by $[k\in B]-[i\in B]$ under point transport. A one-coordinate meridian can therefore have three different return prices. A marked branch returns after $2m$ circuits, its signed class after two and the scalar pairing of the class with a simultaneously transported dual frame after one. Pairing with the original dual frame detects the sign. With the rotations erased from the recorder, no number of comparisons using only the co-moving scalar can repair this loss. In an even block decomposition with pairs chosen inside blocks these chosen labels themselves are fixed. A different pairing across blocks need not have this stronger property.

**Return from the [freely chosen binary charts](campaign61_spinorcharts.md).** Keep the same four coordinate pairs but choose arbitrary balanced sign lists on their $2m$ slopes. Under one block meridian, a split pair experiences a cyclic shift by one in one of the two senses. The normalized self-overlap of the transported class with the original is the product of the four normalized sign-list overlaps by the chart pairing formula. Each has absolute value at most one, with equality only if the list returns to itself up to sign. A balanced list can do that under a unit shift only by alternating, and its sign is then negative. It follows that every nonalternating pair must be inside one block and each block must split an even number of alternating pairs. These conditions also suffice by the same calculation and definiteness on primitive middle Hodge classes. For an even-block countercontrol at $m=2$, split two pairs and put $++--$ on one of them. The real overlap is now zero, whereas two split alternating pairs would pass. The local period verdict remains unchanged.

## The fourfold test and the order of its cover

Now $N=6,d=33$. Mark a nonzero rational vector in the character orbit of $a=(19,7,13,10,28,22)$. The twenty projections are all nonzero by [Galois comparison](campaign61_orbit_arithmetic.md). No two entries add to zero modulo 33 since all six are 1 modulo three. A coordinate cone $x_i=\lambda x_j$ with $\lambda^{33}=-1$ contributes only characters with $a_i+a_j=0$. One direct proof rotates $x_i,x_j$ simultaneously. On the cone this action is homotopic to the identity by scaling the two coordinates together through nonzero complex scalars, so its homological image is fixed. Each smooth hyperplane contributes only the ambient class. The [sum-of-images argument](campaign61_invariant.md) thus rejects even a finite union mixing different coordinate cone pencils and smooth members.

A proper diagonal equation must have a nonempty proper coefficient block. For such a subset to sum to zero it must have size three. The complete list of zero triples **with repetitions allowed**, as zero-based indices, is
$$
     004,\quad 011,\quad 122,\quad 233,\quad 344,\quad 555 .
$$
No block can use a coordinate twice. Hence every nonempty proper block moves every conjugate. For every proper diagonal section one nonzero coefficient meridian suffices. This remains true for a single complex component. The same six repeated triples return as the permissible cubic monomials in the [independent surface search](campaign61_scroll_surface.md). Allowing repetition there changes the result of the incidence test.

The [enumeration](sixtyone/meridian.py) gives a stronger distinction. For sums $s_B$ of the displayed character, put $h=33/\gcd(33,s_1,\ldots,s_b)$. The phase image on this character has order $h$. On all unit translates together it still has order $h$, because their phases are the same powers with exponent multiplied by the corresponding units. The stabilizer cover for the marked vector has degree $h$. The number of distinct joint phase labels is $\varphi(h)$.

| Partitions of six labelled slots | Number | Cover degree | Independent phase labels |
|---|---:|---:|---:|
| One block, excluded | 1 | 1 | 1 |
| Two blocks, isolate the last slot | 1 | 3 | 2 |
| Two triples | 10 | 11 | 10 |
| Remaining two-block partitions | 20 | 33 | 20 |
| Three to six blocks | 171 | 33 | 20 |

The values $2,10,20$ are exactly the dimensions of the partial spans derived by rotating the **first** coordinate in the [row calculation](campaign61_meridian_rows.md). Here they arise from actual moving singularities. For instance, a loop on an invertible block sum gives the full rational span by taking 20 consecutive translates. If every block sum is nonunit, a compound word can realize a generator of their subgroup by Bézout's identity. These prices for reconstructing the phase span differ from the single negative witness for support.

## Why the lower bound rises

* A support of a fixed vector would transport it as a Hodge vector along every smooth deformation $F+sfg$, $|g|=33-k$. For the full rational orbit the first-order equations separate into individual character tests. At 32 the only terms outside the repeated factor $x_5^{22}$ are fifteen specific powers. At 33 there are 95. At order eleven of the first-coordinate subgroup the row test is already identical to the full one. At subgroup order three, 105 pairs and five triples remain to check in degree 33, with the obstruction given by the Betti marking. The [partial symmetry audit](campaign61_meridian_rows.md) also compares an invariant divisor with a noninvariant one having exactly the same image. For just one input the [weighted proof](campaign61_orbit.md) is needed.
* From that point the [higher-derivative proof](campaign61_meridian_higher.md) uses all components summed **before** testing. The square panels retain all monomials of the free ideal and every Jacobian generator. At degree 33 three square passes leave twenty explicit terms and a free tail. A tail argument then allows the two cube passes with a square in between. The last tail disappears by order twelve. Only diagonal sections can pass all local equations, even with no symmetry imposed on their defining polynomial.
* The global test above excludes those remaining sections. At every smaller degree all equations have been excluded as well. In fact the worst first rejecting order over **arbitrary** lower-degree equations is $\lceil12/(33-k)\rceil$. At degree 33 the Taylor test has its final change exactly at order twelve, already on a smooth nondiagonal section. No number of local orders distinguishes an unsupported diagonal from local acceptance.

The [loop price comparison](campaign61_meridian_tariff.md) takes a further step. On cubic pencils with two coordinates per block, finding the least number of compound loop measurements is exactly the problem of separating equal-size subsets with ternary additive readings. The exact prices through sixteen blocks save one, two, three and four readings for the first time at 3, 6, 10 and 15 blocks. The next threshold is between 17 and 21. A lower bound from the subset problem returns to the loop price, and each deleted loop returns an explicit collision in a Boolean layer. For the degree-33 example it is the **repetition** rule in the same kind of incidence test that separates inadmissible blocks from admissible cubic equations.

## Checks and boundaries

Run each module with the indicated output path in a fresh directory, e.g.
~~~sh
for panel in meridian meridian_rows meridian_higher meridian_tariff meridian_four
do
  python -B -m "composition.sixtyone.$panel" --out "/tmp/$panel.json"
  cmp "/tmp/$panel.json" "artifacts/campaign61/$panel.json"
done
python -B -m unittest test_composition61_meridian
~~~
The [block code](sixtyone/meridian.py), [rows](sixtyone/meridian_rows.py), [power checks](sixtyone/meridian_higher.py), [word tariffs](sixtyone/meridian_tariff.py) and [shortening checks](sixtyone/meridian_four.py) contain the finite eliminations. The scripts do not prove the comparison of Betti and residue coefficients, global invariant cycles, or the existence of geometry above the degree cutoff. The support question for degrees above 33 needs different input. Minimum degrees of invariant, image-containing and individual supports can still differ there. The exact word-price algorithm for prime degree has a finite but potentially large subspace search, with a closed evaluation only in the regimes proved in the [tariff chapter](campaign61_meridian_tariff.md).
