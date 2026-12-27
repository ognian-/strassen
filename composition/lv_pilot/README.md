# Replaying the Ulam scope assessment

[Guide](../campaign55_ulam.md) · [Waves](../campaign55_waves.md) · [Initial protocol](ulam_protocol.md) · [LV scope](../campaign55_plan.md#integer-geometry-and-ulam-observations)

Run at repository root with assertions enabled. The recorded environment used CPython 3.14.10, NumPy 2.5.5, SymPy 1.14.0 and mpmath 1.3.0. No external data or live network access is required. Each module emits its evidence to standard output. The following commands compare fresh results without overwriting the archive.

~~~sh
set -e
tempdir=$(mktemp -d)
for panel in waves sites six move waveorders scaled diagonals radius rays interactions marked crossing bending julia periodic holonomy
do
    python -B -m "composition.lv_pilot.$panel" >"$tempdir/$panel.json"
    cmp "$tempdir/$panel.json" "artifacts/campaign55_pilot/$panel.json"
done
python -B -m unittest discover -p 'test_lv_*.py'
python -B -m composition.frontier
~~~

| Module | What to check | Evidence |
| --- | --- | --- |
| [waves](waves.py) | Cumulative prime-power field and projections at two centres | [Scores and low zeros](../../artifacts/campaign55_pilot/waves.json) |
| [sites](sites.py) | Supplementary differenced comparison at centre 1 | [Site scores](../../artifacts/campaign55_pilot/sites.json) |
| [six](six.py) | Occupancy masks, matching and offset readings, integer ambiguity | [Populations](../../artifacts/campaign55_pilot/six.json) |
| [move](move.py) | Six-site residue classes, restricted rank and changed marks | [Common starts](../../artifacts/campaign55_pilot/move.json) |
| [waveorders](waveorders.py) | Exact coefficient determinants and numerical condition numbers | [Fixed orders](../../artifacts/campaign55_pilot/waveorders.json) |
| [scaled](scaled.py) | Exact limiting minors and numerical response to high zeros | [Scaled orders](../../artifacts/campaign55_pilot/scaled.json) |
| [diagonals](diagonals.py) | Parity placements and integral certificates | [Diagonal minors](../../artifacts/campaign55_pilot/diagonals.json) |
| [radius](radius.py) | Counts, two clocks, gaps and legal joins | [Radius data](../../artifacts/campaign55_pilot/radius.json) |
| [rays](rays.py) | Polynomial extension tests on rays | [Restrictions](../../artifacts/campaign55_pilot/rays.json) |
| [interactions](interactions.py) | Union, product, chart and common-centre controls | [Exact cases](../../artifacts/campaign55_pilot/interactions.json) |

The [periodic extension](../campaign55_spirals.md) adds six checks. The [marked-wave protocol](period_protocol.md) precedes its frequency comparisons. The Julia membership interval and the periodic dimension expansion are subsequent deductions.

| Module | What to check | Evidence |
| --- | --- | --- |
| [marked](marked.py) | Complex sums and normalized powers on known labels | [Frequency comparisons](../../artifacts/campaign55_pilot/marked.json) |
| [crossing](crossing.py) | Rational cubic and multiplier bounds in bands containing the first two ordinates | [Intervals](../../artifacts/campaign55_pilot/crossing.json) |
| [bending](bending.py) | Inverse-branch checks on the periodic quadratic family | [Dimension coefficients](../../artifacts/campaign55_pilot/bending.json) |
| [julia](julia.py) | Entire local maps, prescribed jets and return derivatives | [Jet checks](../../artifacts/campaign55_pilot/julia.json) |
| [periodic](periodic.py) | Geometric separation, legal histories and pressures | [Order comparisons](../../artifacts/campaign55_pilot/periodic.json) |
| [holonomy](holonomy.py) | Closed transport and the dimensions in each degree | [Periodic sections](../../artifacts/campaign55_pilot/holonomy.json) |

The two large field calculations use a running sum in NumPy extended precision, rounded to binary64 for the field, and trigonometric evaluations in binary64. The frequency and conditioning tables include numerical approximations. A last-place difference between numerical libraries or long-double formats should be inspected separately from an exact disagreement. The [small independent tests](../../test_lv_ulam.py) use elementary least common multiples for jumps, complex powers for predictions, individual integer paths for parity, explicit triple sums for Taylor and limiting determinants, and a high-precision check of the asymptotic constant.

The [interactive spiral](../campaign55_six.html) runs directly in a browser. Use radius three at centre 1 with prime marks, then compare starts two and four. Keeping labels fixed changes positions. Keeping the same first position instead changes the integers.
