# LXI · Returning from a marked Hodge class to geometry

[Adopted scope §6](lxi_hodge/scope.md#6-reopen-the-wider-rational-hodge-program) · [Forecasts in order](sixtyone/strata.md) · [Historical sources](lxi_hodge/README.md#historical-sources) · [Independent test cases](../test_composition61_strata.py)

A purchase of twenty named surfaces suffices for either central target. A common list costs 32. Yet **every individual surface on either list fails to continue even to first order** along the selected branch. The class itself continues. On the smooth complex marking one can attain the same sharp denominator eight as at the centre, by changing the geometric construction.

The underlying question occurs at several scales. Is the information in a successful realization enough to transport it, recognize it after return, or buy its next realization? A repeated distinction in these tests is between the subspace, a chosen vector, an integral lattice and a specific representative.

## Results and arguments

| Comparison | Result |
|---|---|
| [Rational orbits and a hidden parity](campaign61_strata_planes.md) | The historical ranks 35 and 43 come from the same rank 344. All cyclic tests can miss the final bit. A nine-charge functional isolates it and one other partition supplies an explicit integral rational cycle. |
| [Readback and joint installation](campaign61_strata_octic.md) | A normalized $6\times6$ product of differences and a degree-one plane yield all 37 coordinates. The two half tests fail for different reasons. The joint installation costs 32, 40, 60 and 64 for zero through three announced losses. Free purchase after the loss costs 32 throughout. |
| [Integral join theorem](campaign61_strata_join.md) | On a split smooth fourfold of degree $d$, the product of two compact curve-charge lattices maps integrally onto the primitive classes fixed by rotating the first triple. The 1,764-dimensional system for $d=8$ contains the historical 24. Every integral Hodge class in that primitive invariant system has an integral algebraic representative over $\mathbb C$. |
| [The mixed lattice](campaign61_strata_glue.md) | The rank-380 sum of the unpermuted residuals and first plane partition has saturation quotient $(\mathbb Z/4)^2$. Rotating a pair instead of a triple identifies a point and surface construction for both missing integral classes. |
| [Continuation and graph signs](campaign61_strata_motion.md) | In the permuted rank 36, the first-order survivor dimension is 22, then 12 at order three and all orders. The straight tangent gives just ten. The historical 128 recipe improves to 64 by actual graph symmetry and 32 by cohomological signs. Division of a Jacobian homomorphism gives the sharp relative eight. |
| [The ten remaining directions](campaign61_strata_loops.md) | A second pair of quartic maps produces relative rational algebraic classes for the four directions outside the moving plane construction on the full base, alongside six paired-plane directions. Returning their span needs cover degree 16. Fixing every labelled vector needs 256. |
| [Kummer graph and section heights](campaign61_strata_kummer.md) | Six choices have one holomorphic mark. On the specified nonisogenous locus any five generate the full Mordell–Weil lattice of the alternate pencil by differences. The actual field, two reductions, rotations and a second coniveau lift are tested separately. |
| [Signed channels and octonion planes](campaign61_strata_channels.md) | A literal sign on a returning quartic map removes an apparent fixed direction. Two twisted sixfolds with one common orientation loop can carry an invariant product. The trace menu costs two precisely when both degree parameters are even. |

The historical $4096=64\cdot64$ and 128 were upper bounds in different problems. The integral join compares actual periods before either loss. Its input is a Hodge class in the specified invariant lattice. It does not construct an integral inverse to the degree-64 map on arbitrary classes. The 16 local boundary directions of order four remain a separate specialization problem.

## Cross-line controls and what to test next

* The [LIV distinction between production and measurement](campaign54_hodge.md) prompted the use of ambient charges to check the integral information lost by the internal Gram. In reverse the quarter classes show that even **two separately complete** readouts need a joint lattice check. Try this on the integral 20-coordinate menus with one charged block unavailable.
* The [price of retaining a choice](campaign61_conflicts.md) predicted cycle constraints under announced loss. Conversely the residual palette gives an exact instance where a generic single request and a joint menu have equal prices. Test that equality on signed client paths after replacing each failed pair by a minimal inconsistent family. Compare adversaries acting before and after the stock is fixed.
* The [normal reading on the two octonion planes](campaign61_spinorplanes.md) supplies a sign invisible to their common metric. The signed quartic channels return a geometric reason to inspect the whole loop. The concrete two-family test distinguishes shared from independent changes. In reverse, ask whether a common incidence support can supply the missing even-even product without dividing a trace, as the second plane partition did for the missing bit.
* Bare local continuation overpredicted the number of global marks. The simultaneous degree forecast 128 was wrong because one branch acts with **alternating displacement** around the binary roots. Test the actual deck actions before multiplying the costs of two calendars. An immediate next calculation is the integral image on the degree-256 marking, where the rational trace proof can introduce denominators.
* On the K3 comparison, ask which height probes are actually available over each intermediate field, with the six signs and origins identified before measuring. A trace equality at a second place cannot settle this. Test whether the resulting support class can be separated from its Galois mates on the same integral graph lattice.

## Reproduction

Run from the repository root with the usual campaign environment, one thread and an available scratch directory. The programs use exact arithmetic for all reported ranks, equality decisions and costs. Rounded candidate inverses of two small integer matrices are certified by exact products. The K3 sample imports the existing LVII chart implementation.

```bash
out=$(mktemp -d)
for name in strata strata_octic strata_stock strata_motion strata_join strata_glue strata_loops strata_kummer
do
  python -B -m composition.sixtyone."$name" --out "$out/$name.json"
  cmp "$out/$name.json" "artifacts/campaign61/$name.json"
done
python -B -m unittest -v test_composition61_strata
```

The eight corresponding [archives](../artifacts/campaign61/) were each produced twice and compared. The [inverse routine](sixtyone/strata_octic.py) takes 36 exact two-slot readings in row order followed by the $P_{000}$ reading. For example, on the indicated rank-37 rational span use

```python
from fractions import Fraction
from composition.sixtyone.strata_octic import readback

result = readback([0]*35 + [Fraction(-1,37)], Fraction(-5,13))
assert result == {"multiplier":481, "H":-211, "surfaces":[[0,0,13]]}
```

The result represents 481 times the input by $13[Z_{00}]-211H$. Membership in the specified span must be established separately.

## Source recovery and limits

The [source inventory from LIV](liv_pilot/README.md) records 25 unsuccessful digest matches among the late named operands. The late campaign-code paths are absent from the historical snapshot used here and the locally available history of the separate poly_complex checkout at a06cdf8. The earlier texts and saved assessments supplied equations and targets, including the [octic feedback](file:///home/ogi-agent/tmp/octic-feedback.md). This is an independent reconstruction of the stated models and verifiable numerical tests. It cannot certify identical coordinates in a missing archive. In particular the degree-128 surface ideal, linkage in Chow and the precise frozen cover and saturation computations were unavailable. The signed degree-128 recipe, normalized isogeny graph and relative homomorphism are specified explicitly to avoid relying on those bytes.

The arguments are written research proofs for review supported by finite calculations. They establish no priority or general Hodge theorem. The integral existence arguments over smooth complex varieties leave the arithmetic fields, effective presentation and singular specialization of those representatives open. Equality of Betti classes never licenses equality in Chow. The full K3 generation statement excludes rank jumps and the stated degenerate pencil. A prediction of differing finite gluing under an unchanged transcendental graph was too strong. Unimodularity forces the discriminant identifications to agree. The native 318 field conclusion keeps the indicated source hypotheses. The small computational controls test signs, ranks, costs and lattice transformations, without replacing the geometric arguments by finite-field interpolation.
