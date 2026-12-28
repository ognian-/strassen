# Reproducing the LVI scope pilots

[Assessment of the arithmetic papers](../campaign56_cohomology.md) · [Octonions and Julia sets](../campaign56_octonions.md) · [Extended plan](../campaign56_plan.md) · [Offline viewer](../campaign56_contacts.html)

These are exploratory results on existing LV inputs and explicit new mathematical models. They precede Campaign LVI. Record future predictions separately before using a new input.

Run at the repository root with Python, NumPy and SymPy. The recorded checks used Python 3.14, NumPy 2.5.5 and SymPy 1.14.0. Assertions must be enabled.

~~~sh
python -B -m composition.lvi_pilot
python -B -m unittest discover -p 'test_lvi_*.py'
python -B -m composition.frontier
~~~

The first command recomputes all seven records and checks each against [the archive](../../artifacts/campaign56_pilot) byte for byte. To save a new set independently, append `--out /path/to/empty/directory` to that first command.

| Study | Code | Saved evidence | Test |
|---|---|---|---|
| [Return chart and overlaps](../campaign56_calibration.md) | [calibration](calibration.py) | [precision, paths and bins](../../artifacts/campaign56_pilot/calibration.json) | [direct point counts](../../test_lvi_calibration.py) |
| [Radial slopes](../campaign56_circles.md) | [circles](circles.py) | [determinants, annuli and basis changes](../../artifacts/campaign56_pilot/circles.json) | [coefficient elimination](../../test_lvi_circles.py) |
| [Guarded dynamics](../campaign56_guardlength.md) | [guardlength](guardlength.py) | [coefficient signs and content](../../artifacts/campaign56_pilot/guardlength.json) | [independent sets](../../test_lvi_guardlength.py) |
| [Quotient lengths](../campaign56_quotients.md) | [quotients](quotients.py) | [minors and routes](../../artifacts/campaign56_pilot/quotients.json) | [kernel and route replays](../../test_lvi_quotients.py) |
| [Ternary observations](../campaign56_octonions.md) | [triples](triples.py) | [all critical orbit bounds](../../artifacts/campaign56_pilot/triples.json) | [disc and escape checks](../../test_lvi_triples.py) |
| [Moving frames](../campaign56_transport.md) | [transport](transport.py) | [marked readings](../../artifacts/campaign56_pilot/transport.json) | [Octonion products and frame changes](../../test_lvi_transport.py) |
| [Parenthesized products](../campaign56_pentagon.md) | [pentagon](pentagon.py) | [prices and correction](../../artifacts/campaign56_pilot/pentagon.json) | [grade enumeration](../../test_lvi_pentagon.py) |

The [fold and measured-dimension argument](../campaign56_octfold.md) is analytic. It is separate from the seven finite panels. The [viewer](../campaign56_contacts.html) has no network dependencies. Firefox checks exercised all 55 lag and precision settings, all 439 occupied cells across those settings and widths from 320 to 1,100 pixels. Display tests supplement the exact computations.

## Limits of this assessment

* Source statements are attributed to the manuscripts. No attempt was made here to verify the whole synthetic category or to run a number-field Selmer computation. The local rings of rays, the quotient complex and ordinary cyclic matrices have explicit finite meanings.
* The ten-site results reuse the six LV prime masks. The twelve-site results use the lattice of signed differences. The precision and motion statements refer to their respective observation rules. An integral row basis does not by itself implement a journey.
* The annuli, ternary lifts, common rotation and cut maps were selected during investigation. The proofs certify what they do for the stated inputs. Exploration also found that plain reversal-invariant powers, separately pooled lags, bare octonion squaring and full frame transport remove specific signals. No statistically privileged assignment to integer positions is established.
* The Julia decisions are for periodic complex polynomials. The guarded dimension of an invariant subset and the large-time heat exponent of a measured two-edge operator measure different things. No general octonionic Julia theory or Collatz convergence result is used.
