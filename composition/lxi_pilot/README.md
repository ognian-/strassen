# LXI · Before the new experiments

[LXI](../campaign61_plan.md) · [Steering proposal](steering.md) · [Mathematical assessment](assessment.md) · [Original tetrahedral note](tetrahedral.md) · [LIX study](../lix_pilot/tetrahedral.md)

The [digests](sources.sha256) identify the files supplied or produced in discussion before LXI. The notes here preserve their status at the time. Paths and spacing were adapted for the repository. The pilot programs have been formatted. The original filenames in digest order are the discovery steering note, the tetrahedral note, the assessment of the former, its checks and the separate Pascal and Gaussian replay. Historical references to the two external studies below point to this local register.

* In the poly_complex tree `theory-17.md` §6 relates the regular constraint complex to simplex incidence after changing signs. Specializing or losing regularity changes what survives.
* In the same tree `theory-70.md` §5 gives the squarefree support calculation via reduced cohomology. It leaves products and symmetry as extra questions. Both titles and source context are retained in the [irreducibility program](../context/irreducibility_scope.md#historical-sources-and-what-to-return-to-them).

Recheck the pilot from the repository root in the [LX environment](../sixty/protocol.md).

~~~bash
PYTHONPATH=$PWD python -B composition/lxi_pilot/pilot.py
python -B composition/lxi_pilot/diagonal.py
~~~

The [steering pilot](pilot.py) includes the four-control additive comparison, three choices of endpoint windings, three through five axes, complementary edges and predicted shell weights. The [diagonal replay](diagonal.py) checks the first three angular heights and raw and Euler error intervals. These findings are baselines. Their repetition is excluded from the count of new experiments.
