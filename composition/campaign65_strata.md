# Campaign LXV · Signed cycles, local coefficients and periods

[Plan](campaign65_plan.md) · [Prediction before testing](campaign65_strata_forecast.md) · [Earlier distinctions](campaign64_strata.md) · [Arithmetic producer](sixtyfive/strata.py) · [Ledger](../artifacts/campaign65/strata.json) · [Independent checks](../test_composition65_strata.py)

## What is the smallest change of context?

| Fixed input | Change | Result |
|---|---|---|
| Product of signed ruling classes on two moving even powers | Keep only the negative **square** parameter, over any constant field in $\mathbf C$ | [One integral copy](campaign65_strata_powers.md) over the whole resulting family. Degree two is minimal over real constants. The old construction used a negative fourth power. |
| Same construction, vertices on two moving slots | Replace an opposite-parity pair of roots by equal parity | A nonzero extra tensor survives. The signed target alone has no such outer character. |
| Original higher cycle $Z_a$ on the Kummer point | Include the multiplicative places | [Full local vanishing](campaign65_strata_kummer.md) away from the coefficient prime. At a bad coefficient place of local degree $d$ the possible space has dimension $3d$, its finite and de Rham subspaces coincide in dimension $2d$. |
| Fixed native holomorphic integral | Charge the absolute height of the second period coordinate | [No closest period](campaign65_strata_kummer.md#the-distance-to-the-holomorphic-periods-can-have-no-minimizer) for the unmultiplied cut. Height 1331 first meets vertical tolerance $10^{-3}$ at the closest horizontal coordinate. Even the unbounded-height exact period test excludes multipliers through $3\,128\,417\,266\,732\,293\,191\,499\,806\,230$. |
| Actual degree-seven correspondence | Pay integral coefficients on a fixed rational detector | [One unavoidable factor of seven](campaign65_strata_graph.md). Three settings are the sharp simultaneous maximum if any two must attain the optimal local index everywhere. With individual graph powers alone the maximum is two. |

## What are the new deep connections between the recurring lines that the past campaigns revealed?

The old clock computation showed why adding synchronized traces on the full base could not return a signed integral class. The two-cone computation kept a relative root label. Using the latter observation to design an intervention in the former gives four conjugate products whose mixed terms form the missing product of **sums**, up to a single explicit ambient class. In reverse the unwanted outer entry of the binary residue vector detects the parity of the root difference. The orientation of the quarter turn is immaterial. A twofold change of parameter suffices without assuming an orientation of either root separately. This test transfers an observation on discrete angular data to relative algebraic cycles.

The new interface to arithmetic and metric recovery also goes both ways. Knowing the exact period group gives a height problem with an odd-denominator constraint. A unimodular pair of neighbors turns that metric precision request into a two-column integer certificate. In reverse the cheap even denominator 70 would predict the wrong height if the horizontal label were dropped. At the degree-seven graph two rows with a well-controlled determinant likewise measure optimal recovery, but now the permitted column labels are the reductions of **geometric correspondences**. An integral sum of words adds the third useful point at two. No power can implement this extra setting alone.

The Kummer comparison separates three kinds of silence. At the good auxiliary places the specified projected class vanishes, even where another labelled cycle is visible. At the bad auxiliary places the entire rational local group is absent. At the bad coefficient place the group exists, leaving a separate regulator problem. The [real cut](campaign61_collapse_kummer.md) and the [signed graph probes](campaign64_strata_graph.md) supply controls on the same proposed transfer. Neither proves vanishing of the global class.

## Research omissions and constraints

### Policy restrictions

None for these studies.

### Interrupted investigations

None. The first interval script used an unrestricted denominator search and did not certify the odd-denominator cases. The parity-sensitive replacement completed both runs.

### Mathematical obstacles

The common unsplit $t$-line over the two imaginary quadratic fields without $i$ still has unrestricted multiplier one or two. The new construction works over the negative square cover. Returning its trace once more doubles it. The rational étale calculation leaves the actual coefficient-place class, its global class and any bad-model Chow residue open. Period exclusion is finite. Irrationality of the normalized strip value is unsettled.

### Technical limitations

The fixed-period computation uses the earlier verified polynomial residuals and a sharper bound on propagated error. It does not derive additional period digits independently. The continuation calculations on the degree-seven correspondence concern the stated coefficient lattice and normalization. A different integral structure on the full motivic summand could have a different index.

### Scope deviations

The even-power result decreases the necessary parameter degree over real constants and provides new nonsquare fibers. It does not change the full-base obstruction there. The coefficient-space test at a bad place determines the available dimensions and no value for the actual cycle. Integral scalar recovery on the degree-seven example is distinct from demanding a new geometric integral correspondence projector.
