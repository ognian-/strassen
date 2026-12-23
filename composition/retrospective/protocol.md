# Reproducing Campaign R

[Report](../campaignR.md) · [Plan](../campaignR_plan.md) · [Driver](../campaignR.py) · [Tests](../../test_compositionR.py) · [Records](../../artifacts/campaignR)

Run from the repository root with assertions enabled. Campaign R uses the Python standard library and local project modules. The generation host ran CPython 3.14 on Linux. No sibling checkout or installation is required for the ordinary replay.

~~~sh
python -B -m composition.campaignR
python -B -m unittest -q test_compositionR test_frontier
python -B -m composition.frontier
~~~

By default the driver compares each freshly computed record against the committed JSON byte for byte. Select records by name, for example `python -B -m composition.campaignR coherence trees`. The explicit `--write` flag replaces the selected archive files. The optional sibling comparison, on a host with the archived evidence, is read-only.

~~~sh
python -B -m composition.campaignR topology --evidence "$HOME/poly_complex/poly_complex/evidence"
~~~

The optional check verifies the two pinned SHA-256 digests and compares every face, incidence coefficient, stratum and the chord selection with the [compact reconstruction](../pascal_routes.py). Historical links use the [project source register](../../poly_complex_sources.md) and the continuation at b0b5416e2567c51dce4047d60ee34fdc2055e96f. The local baseline is cb3ba2d. The main R manuscripts are self-contained for their deductions.

## Evidence map

| Panel | Input | Replay and limits |
|---|---|---|
| [history](history.py) | Permanent plan and report tables XXII–XLVII | Stores line locations including late arrivals. Ancestry and shifts before registration are argued in the plan. A line location is not a judgment of scientific merit. |
| [coherence](coherence.py) | All four-tuples at the indicated cyclic orders | Reconstructs projected pentagon relations with and without common witnesses, compares each boundary with the formula, tests all nonconstant fixed partitions up to complement at order seven. |
| [cuts](cuts.py) | Boolean operations, sign orbits, binary seams and case 1874 from XLV | Rebuilds the XLVI graph, tests XLVII splices and computes exact successful languages by acyclic recursion. |
| [moments](moments.py) | Full small coefficient boxes and finite differences | Exact signed integer moment data, rational inverse and degree controls. The inverse assumes the stated support promise. |
| [topology](topology.py) | Native prism graph and filtered paths | All subsets of the 14 archived loops under three rules. Computes the two-column exterior norm by rational minors at three heat levels. |
| [dimension](dimension.py) | Gamma-Poisson formulas and ordinary Walsh cubes | Exact binomial and negative-binomial arithmetic and rational probability tails. Effective dimension samples use floating point. |
| [analytic](analytic.py) | Bivariate signed examples, Work 127 arithmetic | Exact rational inverse and direct factorial comparison. Small real EML trials check log domains and use tolerance. No numerical contour fit. |
| [metric](metric.py) | 100 archived XLVII stars and an independent two-interior disk | Compares eight updates from identical starts. Checks the derivative by centred differences of step $10^{-5}$. Reports rounded floats. |
| [gadgets](gadgets.py) | Existing binary minima, normalized lifts and the literal seven products in the Pascal test | Parses the fixture without running the test file. Uses the earlier lift generator. Independently reconstructs the integer measurement for each cell. |
| [trees](trees.py) | Multisets of rooted shapes, binary grafts, finite inverse odd tree | Tests full frontier lists through size ten and stops the extended scans at first collisions. The bound on halving count is eight at each edge. |
| [observations](observations.py) | Binary faces, two-bit parity products, upper triangular matrices and translated inputs | Exhaustive small controls for lost marks. |

## Wider regression

The older suites use NumPy and python-sat. See [XLVII environment](../fortyseven/protocol.md#fresh-runs). For the optional four-scheme regression set COMPOSITION_CACHE to an existing verified [external JKU cache](../README.md#7-reproduce-the-campaign).

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B -m unittest -q test_compositionR test_composition47 test_composition46 \
  test_composition45 test_composition44 test_composition43 test_frontier \
  test_composition42 test_composition34 test_killing_pilot test_geometry_pilot \
  test_pascal test_pascal_routes test_pascal_projective
~~~

The earlier campaigns' stored certificates and selected reconstructions are regression controls. This does not regenerate their full optimization searches. The older data were visible while deriving the mathematics. The new shape, fan and algebraic controls are finite. The proofs state where the results extend beyond them.
