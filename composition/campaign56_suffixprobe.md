# LVI · Full-tree controls for the parity-conditioned high guard

[Older exclusion](campaign55_fourrow.md) · [Normalization and width proof](campaign56_coupledrows.md) · [New direction](campaign56_facetreset.md) · [Search](fiftysix/countsuffix.cpp) · [Driver](fiftysix/suffixprobe.py) · [Evidence](../artifacts/campaign56/suffixprobe.json) · [Checks](../test_composition56_suffixprobe.py)

Replay the signed high-suffix exclusion on all leading indices 179–200 as a control. Use the actual counts and all four moments at every level. Compare the original 17 directed tests of this campaign to adding the direction suggested by the fourteen-step experiments on 220–224. In this native search it is scaled to the same precision as the original 17. Its zeros before scaling are at offsets $1,16,60$ from the highest remaining index. The earlier discovery of a six-way obstruction did not establish the performance of this approximation.

| Control | Calls | Reached form tests | Generated children |
|---|---:|---:|---:|
| Original 17 | 133,417 | 58,862 | 44,465 |
| Add fitted direction | 128,740 | 56,598 | 42,906 |

The last column counts nodes generating three children each. The new direction removes 4,677 calls, about 3.5 percent. This effect is considerably smaller than one might expect from the one-cut comparison. The extra arithmetic per call could outweigh that saving. These indices were already excluded previously. This control gives no new endpoint for the fourth optimum.

## What is certified

The leading signed coefficient is $+1$ by symmetry. At every node record its signed suffix sum in all six rows. If the remaining digits cancel this suffix, their negatives must add up to precisely that sum. Try each of the three allowed signed digits, using the matching update on its parity count. For each of the four exact moment coordinates use the unconditioned sum of the remaining entries first. Also bound each count by its remaining number of positions. Then apply the two parity maxima of each [scaled linear direction](campaign56_coupledrows.md#coupling-and-exact-scale-control), including the explicit floor error allowance. Passing every directional test is a necessary condition. It gives no sufficiency claim.

The four moment coordinates use signed 256, 128, 64 and 64 bits. The widest is stored in two 128-bit halves with a signed upper half and explicit carry. Right shift after the support guard is arithmetic, including for negative sums. The scalar checks and error allowances fit signed 64 bits as verified on the full range in [the width test](campaign56_coupledrows.md#arithmetic-and-limits). The exact column values are built by Pascal addition. The opening sign and both parity signs also enter a separate Python-integer recursion on three leading cases.

Treat every surviving node below index 89 as an unresolved collision and stop with failure. A printed row contains the leading index, calls, checks and branching nodes only **after** complete exhaustion. Every reported tree therefore has one plus three times the last count as its first count. The shorter controls exhaust both menus. They are distinct from the five much longer cases at the old upper end of the lower certificate.

## Reproduction

The ordinary `suffixprobe` panel runs the two control ranges. The following separate, expensive command runs the original 17-direction test on each of the five leading indices required for a high-end replay. Its output flushes after every completed tree.

~~~sh
python -B -c 'from composition.fiftysix.suffixprobe import native; native(220,224,stream=True)'
~~~

The interval $225\le N_4\le623$ is inherited from the earlier work. No extension is claimed here.
