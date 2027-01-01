# Eleven hyperplanes and a common boundary on the fixed quartic

[Joint question 2](campaign63_plan.md) · [Predictions](campaign63_quartic_forecast.md) · [LXII pilot](campaign62_quartic.md) · [Ten and eleven](campaign63_quartic_lists.md) · [Phase and arithmetic](campaign63_quartic_phase.md) · [Fields](campaign63_quartic_field.md) · [Gluing](campaign63_quartic_glue.md)

**Exactly eleven hyperplanes** are needed to detect every nonzero primitive rational Hodge marking on the Fermat quartic sixfold when the list must be fixed in advance. Six active coordinates suffice and are minimal for that price. At the two vertices of the moving quadratic section the local integral classes fit together along a common rank-183 subgroup. Keeping only their sum destroys an actual marked braid reading. The same extension of constants that names those vertices also permits the optimal linear measurements.

## What is being purchased

Let $X=\{\sum_{j=0}^7x_j^4=0\}\subset\mathbf P^7_{\mathbf C}$. The request ranges over the 1107-dimensional space of primitive rational Betti Hodge classes in degree six. Each purchased hyperplane $D$ gives the whole restriction of a class to $X\cap D$, including for singular sections. The [pairing argument](campaign62_quartic.md#setup-and-detection) identifies the test with the span of the corresponding supported Hodge spaces. In the complexified dual we can work on all balanced eight-letter words in $-1,0,1$. Rationality of the support spaces guarantees that a proper span leaves an actual rational marking undetected.

Write $\zeta=e^{\pi i/4}$. A label $ab$ with phase $k$ denotes the hyperplane $x_a=\zeta i^k x_b$. Install
$$
      01\text{ at phases }0,1,2,\qquad
      02,\ 03,\ 04,\ 05,\ 12,\ 13,\ 23\text{ at phase }0,\qquad
      14\text{ at phase }1 .
$$
The first ten span 1088 directions. Adding $14$ at phase zero would leave thirteen directions invisible. Phases 1, 2 and 3 all work. The product of these eleven equations supplies a common degree-eleven section for the Hodge classes, since the support space of the union contains every summand.

| Demand | Current price |
|---|---:|
| One adaptive hyperplane test after a nonzero marking is supplied | 1 |
| A fixed universal list of hyperplanes through the [star of coordinate pairs](campaign62_quartic.md#the-star-with-center-zero-costs-exactly-15) | 15 |
| A fixed universal list of arbitrary complex hyperplanes | 11 |
| One universal section, charging polynomial degree | 5–11 |
| Carry a marking in the [specified open set](campaign62_quartic.md#the-open-set-of-hard-markings), charging degree | 5–11 |
| Contain all 26,880 named coordinate matching planes as subvarieties | 12 |

The last task has the [separate irreducible equation of degree twelve](campaign62_quartic_linear.md). It follows that a universal degree-eleven carrier necessarily misses some of those named representatives. The Hodge span suffices without carrying them all geometrically. The lower bounds of five come from the old period tests and loop obstruction. The ten-hyperplane exclusion uses linear sections throughout.

## What transfers and what breaks

* **Incidence and ordered purchase.** A list can touch every word and pass a simultaneous matching test. Nevertheless the disjoint readings force linear overlaps. Reversing the usual rank upper bound, a *lower* rank certificate on the complement of an edge charges a loss to its purchase. Keeping the two exterior signs fixed exposes a deficit of eight on an otherwise plausible ten. The [finite exclusion](campaign63_quartic_lists.md) includes non-cones using the [whole hyperplane classification](campaign62_quartic_linear.md), with arbitrary coefficients. Conversely the charge criterion screens for actual installations at eleven. No deletion from the earlier twelve gives one.
* **A marked cycle and a field.** Rewriting all but one of the remaining equations as transports on a graph reduces the successful list to at most seven parameters per charge. The gcd of the integer return exponents predicts which components survive a phase change. The last three-term rows then decide rank, including the half turn. In reverse the same transport prescribes where to rotate the geometric equation to restore the missing thirteen. [Hiding that choice](campaign63_quartic_phase.md#hidden-context-and-its-price) costs zero advice for the zero test but three messages for full reconstruction of complex arrays, even if the data are disclosed first.
* **Calibration and arithmetic.** [Counting the zero entries](campaign63_quartic_phase.md#descending-the-coefficients-without-descending-the-hyperplanes) gives one diagonal change taking all binary readings to Gaussian entries. This field is minimal for that operation on the displayed list. Still the entire stock of hyperplanes defined over $\mathbf Q(i)$ misses 71 directions. Installing five further genuine cones suffices, via a marked odd cycle. [Without $i$](campaign63_quartic_field.md) the loss rises to 197 directions and the supplementary price to six. Conversely each of the three working rotations has full rank in every odd residue characteristic, yet the half turn adds 64 binary digits to the index in the cyclotomic word lattice.
* **Integral topology and the forgotten order.** For the [moving seven-branch family](campaign62_quartic_loops.md), the circle maps at the two ends of the intervening piece are oppositely oriented over the same base. Their shared rank-183 image gives a primitive joint image of rank 1275. The old two-vector, three-vector and split four-vector local observations give joint saturation quotients $(\mathbf Z/2)^2,\mathbf Z/2,0$. Conversely the third marked meridian reads $4r$ on the difference of the two origins after subtracting the negative identity, but zero on their sum. The [gluing argument](campaign63_quartic_glue.md) gives the sign and proves $r$ is a nonzero integral radical vector. One orientation bit restores the sign on the promised two orders.
* **A limit on the comparison.** Over $\mathbf Q(i)$ the two vertices are conjugate. Adjoining $\sqrt i$ both separates them and permits the linear list above. The sign of a labelled Betti return requires a choice of orientation, even once the field is available. The [other moving strata](campaign63_strata.md) supply a reverse control. Multiplying two real sign changes can remove their visible monodromy while leaving a genuine integral cycle obstruction. Here summing the two marked vertices removes a correction, yet splitting into positive and negative eigenspaces has integral index $2^{546}$ in their joint image.

## Evidence

The [main producer](sixtythree/quartic.py) uses the [C++20 certificate](sixtythree/quartic.cpp) for the universal ten exclusion and computes the field and topological controls. The [first ledger](../artifacts/campaign63/quartic.json) retains all the final graph cases and conservative cutoff charges. The [phase producer](sixtythree/quartic_phase.py) independently reduces the successful list, computes the local filtration and compares every old deletion in the original field. Its [ledger](../artifacts/campaign63/quartic_phase.json) retains sector counts, root words and terminal equations. [First checks](../test_composition63_quartic.py) and [Gaussian checks](../test_composition63_quartic_phase.py) include a direct extreme-charge calculation, a separate binary computation at every valuation and the control at seventeen. Both ledgers reproduced byte for byte. These are deductions and finite certificates for review.

## Research omissions and constraints

### Policy restrictions

None for these assignments.

### Interrupted investigations

None. The complete exclusions and positive installations were checked. Exploratory searches at eleven needed only one construction.

### Mathematical obstacles

The minimum degree of a common equation and the degree for a generic marked class remain between five and eleven. The separate [nodal questions](campaign62_quartic_linear.md) and minimum degree for a common irreducible equation remain open. Next test a nonlinear factor together with a small number of cones. Use the thirteen remaining directions of the unrotated list to distinguish a genuine extra geometric reading from mere incidence. For the integral return, compare the measured word lattices with integral primitive classes and test whether the same pairing survives integral specialization to the common fourfold.

### Technical limitations

The finite ten proof uses characteristic-zero rank bounds. Some nine-cone calculations charged oversized rows as independent, weakening those bounds without leaving any candidate. The cyclotomic and Gaussian indices are for the declared word lattices. The common-boundary indices are in actual integral homology. The proof uses the earlier classification and topological inputs, without proof-assistant verification.

### Scope deviations

The two requested list prices and two-vertex gluing were addressed. The supplement prices, active-site minimum, diagonal descent, hidden phase and arithmetic profiles extend those tests. The construction search did not classify all successes at eleven. No identification of Galois action with the full integral reflection, or of an observation label with a geometric change of constants, is assumed.
